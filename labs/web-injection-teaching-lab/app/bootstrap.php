<?php
declare(strict_types=1);

define('APP_ROOT', __DIR__);
define('PUBLIC_ROOT', dirname(__DIR__) . '/public');
define('LAB_DATA_DIR', getenv('LAB_DATA_DIR') ?: '/var/lib/web-injection-lab');
define('LAB_UPLOAD_DIR', getenv('LAB_UPLOAD_DIR') ?: LAB_DATA_DIR . '/uploads');

final class LabOrderPreview
{
    private $internalNote;

    public function __construct(string $internalNote)
    {
        $this->internalNote = $internalNote;
    }

    public function getInternalNote(): string
    {
        return $this->internalNote;
    }

    public function __toString(): string
    {
        return $this->internalNote;
    }
}

final class DashboardPreferences
{
    public $theme;
    public $widgets;

    public function __construct(string $theme, array $widgets)
    {
        $this->theme = $theme;
        $this->widgets = $widgets;
    }

    // The restore hook is intentionally limited to the current session.
    public function __wakeup(): void
    {
        $_SESSION['dashboard_preferences'] = [
            'theme' => $this->theme,
            'widgets' => $this->widgets,
        ];
    }
}

require_once __DIR__ . '/database.php';

if (session_status() !== PHP_SESSION_ACTIVE) {
    session_start();
}

function lab_read_json(string $name): array
{
    $path = LAB_DATA_DIR . '/' . $name;
    if (!is_file($path)) {
        return [];
    }

    $decoded = json_decode((string) file_get_contents($path), true);
    return is_array($decoded) ? $decoded : [];
}

function lab_write_json(string $name, array $data): bool
{
    $path = LAB_DATA_DIR . '/' . $name;
    $temporary = $path . '.' . getmypid() . '.tmp';
    $json = json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES);

    if ($json === false || file_put_contents($temporary, $json . PHP_EOL, LOCK_EX) === false) {
        return false;
    }

    return rename($temporary, $path);
}

function lab_products(): array
{
    return lab_db('catalog_write')->query(
        'SELECT id, name, sku, category, price, description, image, spec_file, original_image, legacy_preview, row_version
         FROM products ORDER BY id'
    )->fetchAll();
}

function lab_allocate_product_id(): int
{
    $connection = lab_db('catalog_write');
    $statement = $connection->prepare(
        'UPDATE product_id_allocator
         SET last_id = LAST_INSERT_ID(last_id + 1)
         WHERE allocator_id = 1'
    );
    $statement->execute();

    if ($statement->rowCount() !== 1) {
        throw new RuntimeException('The catalog product ID allocator is not initialized.');
    }

    $id = (int) $connection->query('SELECT LAST_INSERT_ID()')->fetchColumn();
    if ($id < 1) {
        throw new RuntimeException('The catalog product ID allocator returned an invalid ID.');
    }

    return $id;
}

function lab_catalog_product_lock_name(int $productId): string
{
    if ($productId < 1) {
        throw new InvalidArgumentException('A catalog product lock requires a positive product ID.');
    }
    return 'webinj-catalog-product-' . $productId;
}

function lab_acquire_catalog_product_lock(int $productId, int $timeoutSeconds = 15): bool
{
    try {
        $statement = lab_db('catalog_write')->prepare('SELECT GET_LOCK(:lock_name, :timeout)');
        $statement->bindValue(':lock_name', lab_catalog_product_lock_name($productId), PDO::PARAM_STR);
        $statement->bindValue(':timeout', max(0, min(60, $timeoutSeconds)), PDO::PARAM_INT);
        $statement->execute();
        return (int) $statement->fetchColumn() === 1;
    } catch (Throwable $error) {
        error_log('Catalog product lock acquisition failed: ' . $error->getMessage());
        return false;
    }
}

function lab_release_catalog_product_lock(int $productId): bool
{
    try {
        $statement = lab_db('catalog_write')->prepare('SELECT RELEASE_LOCK(:lock_name)');
        $statement->execute([':lock_name' => lab_catalog_product_lock_name($productId)]);
        return (int) $statement->fetchColumn() === 1;
    } catch (Throwable $error) {
        error_log('Catalog product lock release failed: ' . $error->getMessage());
        return false;
    }
}

function lab_save_product(array $product, bool $isNew, int $expectedVersion = 0, ?string $operationId = null): string
{
    $connection = null;
    try {
        $connection = lab_db('catalog_write');
        $values = [
            ':id' => (int) $product['id'],
            ':name' => (string) $product['name'],
            ':sku' => (string) $product['sku'],
            ':category' => (string) $product['category'],
            ':price' => (float) $product['price'],
            ':description' => (string) $product['description'],
            ':image' => (string) $product['image'],
            ':spec_file' => isset($product['spec_file']) ? (string) $product['spec_file'] : null,
            ':original_image' => isset($product['original_image']) ? (string) $product['original_image'] : null,
            ':legacy_preview' => isset($product['legacy_preview']) ? (string) $product['legacy_preview'] : null,
        ];

        $connection->beginTransaction();
        if ($isNew) {
            $statement = $connection->prepare(
                'INSERT INTO products
                    (id, name, sku, category, price, description, image, spec_file, original_image, legacy_preview)
                 VALUES
                    (:id, :name, :sku, :category, :price, :description, :image, :spec_file, :original_image, :legacy_preview)'
            );
            $statement->execute($values);
        } else {
            $lock = $connection->prepare('SELECT row_version FROM products WHERE id = :id FOR UPDATE');
            $lock->execute([':id' => (int) $product['id']]);
            $currentVersion = $lock->fetchColumn();

            if ($currentVersion === false || (int) $currentVersion !== $expectedVersion) {
                $connection->rollBack();
                return 'conflict';
            }

            $statement = $connection->prepare(
                'UPDATE products
                 SET name = :name,
                     sku = :sku,
                     category = :category,
                     price = :price,
                     description = :description,
                     image = :image,
                     spec_file = :spec_file,
                     original_image = :original_image,
                     legacy_preview = :legacy_preview,
                     row_version = row_version + 1
                 WHERE id = :id AND row_version = :expected_version'
            );
            $values[':expected_version'] = $expectedVersion;
            $statement->execute($values);

            if ($statement->rowCount() !== 1) {
                $connection->rollBack();
                return 'conflict';
            }
        }

        if ($operationId !== null) {
            $mark = $connection->prepare(
                "UPDATE catalog_file_operations
                 SET state = 'committed'
                 WHERE operation_id = :operation_id AND state = 'prepared'"
            );
            $mark->execute([':operation_id' => $operationId]);
            if ($mark->rowCount() !== 1) {
                throw new RuntimeException('The catalog file operation journal could not be committed.');
            }
        }

        $connection->commit();
        return 'saved';
    } catch (Throwable $error) {
        if ($connection instanceof PDO && $connection->inTransaction()) {
            $connection->rollBack();
        }
        error_log('Catalog database save failed: ' . $error->getMessage());
        return 'failed';
    }
}

function lab_catalog_operation_directory(string $operationId): string
{
    if (!preg_match('/^[a-f0-9]{32}$/D', $operationId)) {
        throw new InvalidArgumentException('Invalid catalog file operation ID.');
    }
    return LAB_UPLOAD_DIR . '/.transactions/' . $operationId;
}

function lab_catalog_path_has_symlink_component(string $path): bool
{
    if ($path === '' || $path[0] !== '/') {
        return true;
    }

    $current = '';
    foreach (explode('/', trim($path, '/')) as $component) {
        if ($component === '' || $component === '.') {
            continue;
        }
        $current .= '/' . $component;
        if (is_link($current)) {
            return true;
        }
    }

    return false;
}

function lab_catalog_file_path_allowed(string $path): bool
{
    if ($path === '' || strpos($path, "\0") !== false || preg_match('#(^|/)\.\.?(/|$)#', $path)) {
        return false;
    }
    if (lab_catalog_path_has_symlink_component(dirname($path))) {
        return false;
    }

    $prefixes = [
        LAB_UPLOAD_DIR . '/source/',
        PUBLIC_ROOT . '/uploads/previews/',
        PUBLIC_ROOT . '/uploads/thumbs/',
    ];
    foreach ($prefixes as $prefix) {
        if (strpos($path, $prefix) === 0) {
            return true;
        }
    }
    return false;
}

function lab_prepare_file_operation(int $productId, array $paths): ?array
{
    $operationId = bin2hex(random_bytes(16));
    $root = LAB_UPLOAD_DIR . '/.transactions';
    $directory = lab_catalog_operation_directory($operationId);

    try {
        if (lab_catalog_path_has_symlink_component($root) || (!is_dir($root) && !mkdir($root, 0700, true) && !is_dir($root))) {
            throw new RuntimeException('Unable to create a safe catalog transaction directory.');
        }
        if (is_link($directory) || !mkdir($directory, 0700)) {
            throw new RuntimeException('Unable to create catalog operation backup directory.');
        }

        $changes = [];
        foreach (array_values(array_unique($paths)) as $path) {
            if (!lab_catalog_file_path_allowed($path) || is_link($path) || is_dir($path)) {
                throw new RuntimeException('Catalog file operation contains an invalid target path.');
            }

            $existed = is_file($path);
            $backupName = null;
            $backupSha256 = null;
            $mode = null;
            $uid = null;
            $gid = null;
            if ($existed) {
                $backupName = count($changes) . '.bak';
                $sourceSha256 = hash_file('sha256', $path);
                if ($sourceSha256 === false || !copy($path, $directory . '/' . $backupName)) {
                    throw new RuntimeException('Unable to back up an existing catalog file.');
                }
                $backupSha256 = hash_file('sha256', $directory . '/' . $backupName);
                if ($backupSha256 === false || !hash_equals($sourceSha256, $backupSha256)) {
                    throw new RuntimeException('Catalog file backup failed its integrity check.');
                }
                $mode = fileperms($path) & 0777;
                $uid = fileowner($path);
                $gid = filegroup($path);
            }

            $changes[] = [
                'path' => $path,
                'existed' => $existed,
                'backup' => $backupName,
                'backup_sha256' => $backupSha256,
                'mode' => $mode,
                'uid' => $uid,
                'gid' => $gid,
            ];
        }

        $manifest = json_encode($changes, JSON_UNESCAPED_SLASHES);
        if ($manifest === false) {
            throw new RuntimeException('Unable to serialize catalog file operation manifest.');
        }

        $statement = lab_db('catalog_write')->prepare(
            "INSERT INTO catalog_file_operations (operation_id, product_id, state, manifest)
             VALUES (:operation_id, :product_id, 'prepared', :manifest)"
        );
        $statement->execute([
            ':operation_id' => $operationId,
            ':product_id' => $productId,
            ':manifest' => $manifest,
        ]);

        return ['operation_id' => $operationId, 'directory' => $directory, 'changes' => $changes];
    } catch (Throwable $error) {
        error_log('Catalog file journal preparation failed: ' . $error->getMessage());
        if (is_dir($directory)) {
            foreach (glob($directory . '/*') ?: [] as $file) {
                if (is_file($file) || is_link($file)) {
                    @unlink($file);
                }
            }
            @rmdir($directory);
        }
        return null;
    }
}

function lab_catalog_restore_manifest(string $operationId, array $changes): bool
{
    $directory = lab_catalog_operation_directory($operationId);
    $root = dirname($directory);

    if (lab_catalog_path_has_symlink_component($root) || is_link($directory)) {
        error_log('Catalog recovery rejected a symbolic-link backup directory.');
        return false;
    }

    // Preflight every target and backup before changing any file. A corrupt later
    // backup must never leave earlier files in a multi-file operation half-restored.
    $validatedChanges = [];
    foreach (array_reverse($changes) as $change) {
        if (
            !is_array($change)
            || !isset($change['path'])
            || !is_string($change['path'])
            || !lab_catalog_file_path_allowed($change['path'])
            || !array_key_exists('existed', $change)
            || !is_bool($change['existed'])
        ) {
            error_log('Catalog recovery rejected an invalid manifest entry.');
            return false;
        }

        $path = $change['path'];
        $parent = dirname($path);
        if (is_link($parent) || (file_exists($parent) && !is_dir($parent))) {
            error_log('Catalog recovery rejected an unsafe target parent directory: ' . $parent);
            return false;
        }

        $temporaryPath = $path . '.recover-' . $operationId;
        if (
            is_link($temporaryPath)
            || is_dir($temporaryPath)
            || (file_exists($temporaryPath) && !is_file($temporaryPath))
        ) {
            error_log('Catalog recovery rejected an unsafe temporary target: ' . $temporaryPath);
            return false;
        }

        $backupPath = null;
        if ($change['existed']) {
            $backupName = $change['backup'] ?? null;
            if (!is_string($backupName) || !preg_match('/^[0-9]+\\.bak$/D', $backupName)) {
                error_log('Catalog recovery rejected an invalid backup name.');
                return false;
            }

            $backupPath = $directory . '/' . $backupName;
            if (is_link($backupPath) || !is_file($backupPath)) {
                error_log('Catalog recovery backup is missing or unsafe: ' . $backupPath);
                return false;
            }

            $actualBackupSha256 = hash_file('sha256', $backupPath);
            if ($actualBackupSha256 === false) {
                error_log('Catalog recovery backup could not be hashed: ' . $backupPath);
                return false;
            }
            if (array_key_exists('backup_sha256', $change)) {
                $expectedBackupSha256 = $change['backup_sha256'];
                if (
                    !is_string($expectedBackupSha256)
                    || !preg_match('/^[a-f0-9]{64}$/D', $expectedBackupSha256)
                    || !hash_equals($expectedBackupSha256, $actualBackupSha256)
                ) {
                    error_log('Catalog recovery backup failed its integrity check: ' . $backupPath);
                    return false;
                }
            }

            foreach (['mode', 'uid', 'gid'] as $metadataKey) {
                if (isset($change[$metadataKey]) && !is_int($change[$metadataKey])) {
                    error_log('Catalog recovery rejected invalid file metadata: ' . $metadataKey);
                    return false;
                }
            }
        } elseif (is_dir($path) && !is_link($path)) {
            error_log('Catalog recovery expected a file but found a directory: ' . $path);
            return false;
        }

        $validatedChanges[] = [
            'path' => $path,
            'change' => $change,
            'backup_path' => $backupPath,
            'temporary_path' => $temporaryPath,
        ];
    }

    // All backups and destinations passed validation; now apply the restoration.
    foreach ($validatedChanges as $entry) {
        $path = $entry['path'];
        $change = $entry['change'];

        if ($change['existed']) {
            $parent = dirname($path);
            if (!is_dir($parent) && !mkdir($parent, 0755, true) && !is_dir($parent)) {
                return false;
            }

            $temporaryPath = $entry['temporary_path'];
            // Remove any previous regular file first so a pre-planted hard link
            // cannot redirect copy() writes into another file's inode.
            if (is_file($temporaryPath) && !@unlink($temporaryPath)) {
                return false;
            }
            if (!copy($entry['backup_path'], $temporaryPath)) {
                return false;
            }

            if (isset($change['mode'])) {
                @chmod($temporaryPath, $change['mode']);
            }
            if (isset($change['uid']) && fileowner($temporaryPath) !== $change['uid']) {
                if (!@chown($temporaryPath, $change['uid']) || fileowner($temporaryPath) !== $change['uid']) {
                    @unlink($temporaryPath);
                    return false;
                }
            }
            if (isset($change['gid']) && filegroup($temporaryPath) !== $change['gid']) {
                if (!@chgrp($temporaryPath, $change['gid']) || filegroup($temporaryPath) !== $change['gid']) {
                    @unlink($temporaryPath);
                    return false;
                }
            }

            if (!@rename($temporaryPath, $path)) {
                @unlink($temporaryPath);
                return false;
            }
        } else {
            if ((is_file($path) || is_link($path)) && !@unlink($path)) {
                return false;
            }
        }
    }

    return true;
}

function lab_catalog_cleanup_operation_directory(string $operationId): bool
{
    $directory = lab_catalog_operation_directory($operationId);
    if (is_link($directory)) {
        return false;
    }
    if (!is_dir($directory)) {
        return !file_exists($directory);
    }

    foreach (scandir($directory) ?: [] as $entry) {
        if ($entry === '.' || $entry === '..') {
            continue;
        }
        $path = $directory . '/' . $entry;
        if (is_file($path) || is_link($path)) {
            if (!@unlink($path)) {
                return false;
            }
        } else {
            error_log('Catalog operation directory contains an unexpected nested directory.');
            return false;
        }
    }

    return @rmdir($directory);
}

function lab_recover_catalog_file_operation(string $operationId): bool
{
    try {
        $connection = lab_db('catalog_write');
        $statement = $connection->prepare(
            'SELECT state, manifest FROM catalog_file_operations WHERE operation_id = :operation_id'
        );
        $statement->execute([':operation_id' => $operationId]);
        $operation = $statement->fetch();

        if (!$operation) {
            return true;
        }

        $state = (string) $operation['state'];
        if ($state === 'prepared') {
            $changes = json_decode((string) $operation['manifest'], true);
            if (!is_array($changes) || !lab_catalog_restore_manifest($operationId, $changes)) {
                return false;
            }

            $mark = $connection->prepare(
                "UPDATE catalog_file_operations SET state = 'rolled_back'
                 WHERE operation_id = :operation_id AND state = 'prepared'"
            );
            $mark->execute([':operation_id' => $operationId]);
            $state = 'rolled_back';
        }

        if (!in_array($state, ['committed', 'rolled_back'], true)) {
            error_log('Catalog recovery encountered an unknown journal state.');
            return false;
        }

        if (!lab_catalog_cleanup_operation_directory($operationId)) {
            return false;
        }

        $delete = $connection->prepare(
            'DELETE FROM catalog_file_operations WHERE operation_id = :operation_id AND state = :state'
        );
        $delete->execute([':operation_id' => $operationId, ':state' => $state]);
        return true;
    } catch (Throwable $error) {
        error_log('Catalog file operation recovery failed: ' . $error->getMessage());
        return false;
    }
}

function lab_recover_catalog_file_operations_for_product(int $productId): bool
{
    if ($productId < 1) {
        throw new InvalidArgumentException('Product recovery requires a positive product ID.');
    }

    try {
        $connection = lab_db('catalog_write');
        $statement = $connection->prepare(
            'SELECT operation_id FROM catalog_file_operations
             WHERE product_id = :product_id
             ORDER BY created_at, operation_id'
        );
        $statement->execute([':product_id' => $productId]);

        foreach ($statement->fetchAll(PDO::FETCH_COLUMN) as $operationId) {
            if (!lab_recover_catalog_file_operation((string) $operationId)) {
                error_log('Unable to recover pending catalog file operation for product ' . $productId);
                return false;
            }
        }

        return true;
    } catch (Throwable $error) {
        error_log('Product catalog file recovery failed: ' . $error->getMessage());
        return false;
    }
}

function lab_recover_catalog_file_operations(): array
{
    $startedAt = microtime(true);
    $connection = lab_db('catalog_write');
    $operations = $connection->query(
        'SELECT operation_id, state FROM catalog_file_operations ORDER BY created_at, operation_id'
    )->fetchAll();
    $summary = [
        'journal_rows_seen' => count($operations),
        'prepared_rolled_back' => 0,
        'committed_finalized' => 0,
        'rolled_back_finalized' => 0,
        'orphan_directories_removed' => 0,
    ];

    $known = [];
    foreach ($operations as $operation) {
        $operationId = (string) $operation['operation_id'];
        $state = (string) $operation['state'];
        $known[$operationId] = true;

        if (!lab_recover_catalog_file_operation($operationId)) {
            error_log('Catalog startup recovery failed for operation ' . $operationId . ' in state ' . $state);
            throw new RuntimeException('Unable to recover catalog file operation ' . $operationId);
        }

        if ($state === 'prepared') {
            $summary['prepared_rolled_back']++;
        } elseif ($state === 'committed') {
            $summary['committed_finalized']++;
        } elseif ($state === 'rolled_back') {
            $summary['rolled_back_finalized']++;
        }
    }

    $root = LAB_UPLOAD_DIR . '/.transactions';
    if (lab_catalog_path_has_symlink_component($root)) {
        throw new RuntimeException('Catalog transaction root must not contain symbolic-link path components.');
    }
    if (file_exists($root) && !is_dir($root)) {
        throw new RuntimeException('Catalog transaction root exists but is not a directory.');
    }
    if (is_dir($root)) {
        foreach (scandir($root) ?: [] as $entry) {
            if ($entry === '.' || $entry === '..') {
                continue;
            }
            if (!preg_match('/^[a-f0-9]{32}$/D', $entry)) {
                error_log('Catalog transaction root contains an unrecognized entry: ' . $entry);
                continue;
            }
            if (!isset($known[$entry])) {
                if (!lab_catalog_cleanup_operation_directory($entry)) {
                    throw new RuntimeException('Unable to remove orphan catalog backup entry ' . $entry);
                }
                $summary['orphan_directories_removed']++;
            }
        }
    }

    $summary['journal_rows_remaining'] = (int) $connection->query(
        'SELECT COUNT(*) FROM catalog_file_operations'
    )->fetchColumn();
    $summary['backup_directories_remaining'] = 0;
    $summary['unexpected_backup_entries_remaining'] = 0;
    if (is_dir($root)) {
        foreach (scandir($root) ?: [] as $entry) {
            if ($entry === '.' || $entry === '..') {
                continue;
            }
            if (!preg_match('/^[a-f0-9]{32}$/D', $entry)) {
                $summary['unexpected_backup_entries_remaining']++;
                continue;
            }
            $entryPath = $root . '/' . $entry;
            if (is_dir($entryPath) && !is_link($entryPath)) {
                $summary['backup_directories_remaining']++;
            } elseif (file_exists($entryPath) || is_link($entryPath)) {
                $summary['unexpected_backup_entries_remaining']++;
            }
        }
    }
    $summary['duration_ms'] = max(0, (int) round((microtime(true) - $startedAt) * 1000));

    if (
        $summary['journal_rows_remaining'] !== 0
        || $summary['backup_directories_remaining'] !== 0
        || $summary['unexpected_backup_entries_remaining'] !== 0
    ) {
        error_log('Catalog recovery completed with residual state: ' . json_encode($summary));
        throw new RuntimeException('Catalog recovery completed with pending journals or backup entries.');
    }

    return $summary;
}

function lab_finalize_file_operation(string $operationId): bool
{
    return lab_recover_catalog_file_operation($operationId);
}

function lab_product_by_id(int $id): ?array
{
    foreach (lab_products() as $product) {
        if ((int) ($product['id'] ?? 0) === $id) {
            return $product;
        }
    }

    return null;
}

function lab_e($value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES, 'UTF-8');
}

function lab_money($value): string
{
    return '$' . number_format((float) $value, 2);
}

function lab_require_admin(): void
{
    if (empty($_SESSION['admin_user'])) {
        header('Location: /admin/login.php');
        exit;
    }
}

function lab_twig(): \Twig\Environment
{
    require_once dirname(APP_ROOT) . '/vendor/autoload.php';

    static $environment = null;
    if ($environment instanceof \Twig\Environment) {
        return $environment;
    }

    $loader = new \Twig\Loader\FilesystemLoader(APP_ROOT . '/views/email');
    $environment = new \Twig\Environment($loader, [
        'autoescape' => 'html',
        'cache' => false,
        'strict_variables' => true,
    ]);

    return $environment;
}

function lab_twig_sandbox(): \Twig\Environment
{
    require_once dirname(APP_ROOT) . '/vendor/autoload.php';

    static $environment = null;
    if ($environment instanceof \Twig\Environment) {
        return $environment;
    }

    $loader = new \Twig\Loader\FilesystemLoader(APP_ROOT . '/views/email');
    $environment = new \Twig\Environment($loader, [
        'autoescape' => 'html',
        'cache' => false,
        'strict_variables' => true,
    ]);

    $policy = new \Twig\Sandbox\SecurityPolicy(
        ['if', 'for', 'set'],
        ['escape', 'e', 'upper', 'lower', 'default', 'date', 'format', 'join', 'length', 'capitalize'],
        [],
        [],
        []
    );
    $environment->addExtension(new \Twig\Extension\SandboxExtension($policy, true));

    return $environment;
}

function lab_render_header(string $title): void
{
    $pageTitle = $title;
    require APP_ROOT . '/views/header.php';
}

function lab_render_footer(): void
{
    require APP_ROOT . '/views/footer.php';
}
