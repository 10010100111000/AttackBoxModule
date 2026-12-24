<?php
declare(strict_types=1);

define('APP_ROOT', __DIR__);
define('PUBLIC_ROOT', dirname(__DIR__) . '/public');
define('LAB_DATA_DIR', getenv('LAB_DATA_DIR') ?: '/var/lib/web-injection-lab');
define('LAB_UPLOAD_DIR', getenv('LAB_UPLOAD_DIR') ?: LAB_DATA_DIR . '/uploads');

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
    return lab_db('catalog_read')->query(
        'SELECT id, name, sku, category, price, description, image, spec_file, original_image, legacy_preview, row_version
         FROM products ORDER BY id'
    )->fetchAll();
}

function lab_save_product(array $product, bool $isNew, int $expectedVersion = 0): string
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

function lab_journal_file_change(string $path, array &$journal, string $journalDirectory): bool
{
    foreach ($journal as $change) {
        if ($change['path'] === $path) {
            return true;
        }
    }

    $backup = null;
    if (is_file($path)) {
        if (!is_dir($journalDirectory) && !mkdir($journalDirectory, 0700, true) && !is_dir($journalDirectory)) {
            return false;
        }

        $backup = $journalDirectory . '/' . count($journal) . '.bak';
        if (!copy($path, $backup)) {
            return false;
        }
    }

    $journal[] = ['path' => $path, 'backup' => $backup];
    return true;
}

function lab_rollback_file_changes(array $journal): void
{
    $restored = true;
    foreach (array_reverse($journal) as $change) {
        if ($change['backup'] !== null && is_file($change['backup'])) {
            if (!@copy($change['backup'], $change['path'])) {
                error_log('Catalog file rollback failed for: ' . $change['path']);
                $restored = false;
                continue;
            }
        } else {
            @unlink($change['path']);
        }

        if ($change['backup'] !== null) {
            @unlink($change['backup']);
        }
    }

    if ($restored && $journal) {
        foreach ($journal as $change) {
            if ($change['backup'] !== null) {
                $directory = dirname($change['backup']);
                if (is_dir($directory)) {
                    @rmdir($directory);
                }
                break;
            }
        }
    }
}

function lab_commit_file_changes(array $journal): void
{
    foreach ($journal as $change) {
        if ($change['backup'] !== null) {
            @unlink($change['backup']);
        }
    }

    if ($journal) {
        foreach ($journal as $change) {
            if ($change['backup'] !== null) {
                $directory = dirname($change['backup']);
                if (is_dir($directory)) {
                    @rmdir($directory);
                }
                break;
            }
        }
    }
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

function lab_render_header(string $title): void
{
    $pageTitle = $title;
    require APP_ROOT . '/views/header.php';
}

function lab_render_footer(): void
{
    require APP_ROOT . '/views/footer.php';
}
