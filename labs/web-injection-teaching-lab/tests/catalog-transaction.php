<?php
declare(strict_types=1);

require '/var/www/html/app/bootstrap.php';

$reader = lab_db('catalog_write');
$writer = lab_db('catalog_write');

function fetch_product_for_transaction_test(PDO $connection, int $id): array
{
    $statement = $connection->prepare(
        'SELECT id, name, sku, category, price, description, image, spec_file, original_image, legacy_preview, row_version
         FROM products WHERE id = :id'
    );
    $statement->execute([':id' => $id]);
    $product = $statement->fetch();
    if (!$product) {
        throw new RuntimeException('Missing seeded product ' . $id);
    }
    return $product;
}

$originalOne = fetch_product_for_transaction_test($reader, 1);
$originalTwo = fetch_product_for_transaction_test($reader, 2);
$originalThree = fetch_product_for_transaction_test($reader, 3);
$markerTwo = 'TXN-CONCURRENT-' . bin2hex(random_bytes(4));
$markerOne = 'TXN-STALE-' . bin2hex(random_bytes(4));
$committedPath = LAB_UPLOAD_DIR . '/source/catalog-recovery-committed.bin';
$sequenceHighWaterPath = LAB_DATA_DIR . '/catalog-sequence-highwater.txt';

try {
    // Image writes for one product serialize, while different products remain independent.
    $lockDsn = sprintf(
        'mysql:host=%s;port=%d;dbname=%s;charset=utf8mb4',
        getenv('LAB_DB_HOST') ?: '127.0.0.1',
        (int) (getenv('LAB_DB_PORT') ?: 3306),
        getenv('LAB_DB_NAME') ?: 'northstar'
    );
    $lockProbe = new PDO(
        $lockDsn,
        getenv('LAB_DB_CATALOG_WRITE_USER') ?: 'northstar_catalog_write',
        getenv('LAB_DB_CATALOG_WRITE_PASSWORD') ?: 'northstar-catalog-write-74',
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]
    );
    $productThreeLock = lab_catalog_product_lock_name(3);
    $productFourLock = lab_catalog_product_lock_name(4);
    $heldProductLock = false;
    $probeHeldProductLock = false;
    $probeGetLock = function (string $name) use ($lockProbe): int {
        $statement = $lockProbe->prepare('SELECT GET_LOCK(:lock_name, 0)');
        $statement->execute([':lock_name' => $name]);
        $value = $statement->fetchColumn();
        return $value === null ? -1 : (int) $value;
    };
    $probeReleaseLock = function (string $name) use ($lockProbe): int {
        $statement = $lockProbe->prepare('SELECT RELEASE_LOCK(:lock_name)');
        $statement->execute([':lock_name' => $name]);
        $value = $statement->fetchColumn();
        return $value === null ? -1 : (int) $value;
    };

    try {
        if (!lab_acquire_catalog_product_lock(3, 0)) {
            throw new RuntimeException('Unable to acquire the product 3 image lock.');
        }
        $heldProductLock = true;
        if ($probeGetLock($productThreeLock) !== 0) {
            throw new RuntimeException('A second connection acquired an already-held product image lock.');
        }
        if ($probeGetLock($productFourLock) !== 1) {
            throw new RuntimeException('An image lock for a different product was blocked.');
        }
        if ($probeReleaseLock($productFourLock) !== 1) {
            throw new RuntimeException('Unable to release the independent product image lock.');
        }
        if (!lab_release_catalog_product_lock(3)) {
            throw new RuntimeException('Unable to release the product 3 image lock.');
        }
        $heldProductLock = false;
        if ($probeGetLock($productThreeLock) !== 1) {
            throw new RuntimeException('The product image lock was not released for the next request.');
        }
        $probeHeldProductLock = true;
        if ($probeReleaseLock($productThreeLock) !== 1) {
            throw new RuntimeException('Unable to release the product 3 probe lock.');
        }
        $probeHeldProductLock = false;
    } finally {
        if ($probeHeldProductLock) {
            $probeReleaseLock($productThreeLock);
        }
        if ($heldProductLock) {
            lab_release_catalog_product_lock(3);
        }
    }

    // A later edit repairs a prepared multi-file journal before writing. If one
    // backup is corrupt, preflight must leave every current file untouched.
    $productRecoveryPath = LAB_UPLOAD_DIR . '/source/catalog-recovery-product-4.bin';
    $productRecoverySecondPath = LAB_UPLOAD_DIR . '/source/catalog-recovery-product-4-preview.bin';
    $productRecoveryOriginal = 'product-recovery-original-' . bin2hex(random_bytes(4));
    $productRecoverySecondOriginal = 'product-recovery-second-original-' . bin2hex(random_bytes(4));
    $productRecoveryReplacement = 'product-recovery-replacement-' . bin2hex(random_bytes(4));
    $productRecoverySecondReplacement = 'product-recovery-second-replacement-' . bin2hex(random_bytes(4));
    file_put_contents($productRecoveryPath, $productRecoveryOriginal);
    file_put_contents($productRecoverySecondPath, $productRecoverySecondOriginal);
    $productRecoveryJournal = lab_prepare_file_operation(
        4,
        [$productRecoveryPath, $productRecoverySecondPath]
    );
    if ($productRecoveryJournal === null) {
        throw new RuntimeException('Unable to prepare the per-product recovery test journal.');
    }
    file_put_contents($productRecoveryPath, $productRecoveryReplacement);
    file_put_contents($productRecoverySecondPath, $productRecoverySecondReplacement);
    $productRecoveryBackup = $productRecoveryJournal['directory'] . '/' . $productRecoveryJournal['changes'][0]['backup'];
    file_put_contents($productRecoveryBackup, 'corrupted-backup-content');
    if (lab_recover_catalog_file_operations_for_product(4)) {
        throw new RuntimeException('Per-product recovery accepted a corrupted backup file.');
    }
    if (
        file_get_contents($productRecoveryPath) !== $productRecoveryReplacement
        || file_get_contents($productRecoverySecondPath) !== $productRecoverySecondReplacement
    ) {
        throw new RuntimeException('A failed multi-file recovery modified one of the current product files.');
    }
    file_put_contents($productRecoveryBackup, $productRecoveryOriginal);
    if (!lab_recover_catalog_file_operations_for_product(4)) {
        throw new RuntimeException('A product edit could not recover its pending file journal after backup repair.');
    }
    if (
        file_get_contents($productRecoveryPath) !== $productRecoveryOriginal
        || file_get_contents($productRecoverySecondPath) !== $productRecoverySecondOriginal
    ) {
        throw new RuntimeException('Per-product recovery did not restore every previous image file.');
    }
    $productRecoveryCount = $writer->prepare(
        'SELECT COUNT(*) FROM catalog_file_operations WHERE operation_id = :operation_id'
    );
    $productRecoveryCount->execute([':operation_id' => $productRecoveryJournal['operation_id']]);
    if ((int) $productRecoveryCount->fetchColumn() !== 0) {
        throw new RuntimeException('Per-product recovery left a stale file operation journal.');
    }
    @unlink($productRecoveryPath);
    @unlink($productRecoverySecondPath);

    // A valid-looking target beneath a symlinked parent must be rejected.
    $symlinkProbeId = bin2hex(random_bytes(4));
    $symlinkProbeTarget = LAB_UPLOAD_DIR . '/source/catalog-symlink-target-' . $symlinkProbeId;
    $symlinkProbeLink = LAB_UPLOAD_DIR . '/source/catalog-symlink-link-' . $symlinkProbeId;
    if (!mkdir($symlinkProbeTarget, 0700) || !symlink($symlinkProbeTarget, $symlinkProbeLink)) {
        throw new RuntimeException('Unable to prepare the catalog symlink path test.');
    }
    if (lab_catalog_file_path_allowed($symlinkProbeLink . '/outside.bin')) {
        throw new RuntimeException('Catalog file path validation accepted a symlinked parent directory.');
    }
    if (!unlink($symlinkProbeLink) || !rmdir($symlinkProbeTarget)) {
        throw new RuntimeException('Unable to clean up the catalog symlink path test.');
    }

    // A pre-existing hard link at the deterministic recovery temp path must be unlinked
    // before copying a backup, otherwise the unrelated linked file could be overwritten.
    $hardlinkRecoveryPath = LAB_UPLOAD_DIR . '/source/catalog-hardlink-recovery.bin';
    $hardlinkMarkerPath = LAB_UPLOAD_DIR . '/source/catalog-hardlink-marker.bin';
    $hardlinkOriginal = 'hardlink-recovery-original-' . bin2hex(random_bytes(4));
    $hardlinkReplacement = 'hardlink-recovery-replacement-' . bin2hex(random_bytes(4));
    $hardlinkMarker = 'unrelated-hardlink-marker-' . bin2hex(random_bytes(4));
    file_put_contents($hardlinkRecoveryPath, $hardlinkOriginal);
    file_put_contents($hardlinkMarkerPath, $hardlinkMarker);
    $hardlinkJournal = lab_prepare_file_operation(4, [$hardlinkRecoveryPath]);
    if ($hardlinkJournal === null) {
        throw new RuntimeException('Unable to prepare the hard-link recovery test journal.');
    }
    file_put_contents($hardlinkRecoveryPath, $hardlinkReplacement);
    $hardlinkTemporaryPath = $hardlinkRecoveryPath . '.recover-' . $hardlinkJournal['operation_id'];
    if (!link($hardlinkMarkerPath, $hardlinkTemporaryPath)) {
        throw new RuntimeException('Unable to prepare the hard-link recovery test target.');
    }
    if (!lab_recover_catalog_file_operations_for_product(4)) {
        throw new RuntimeException('Catalog recovery failed with a pre-existing hard-link temp target.');
    }
    if (
        file_get_contents($hardlinkRecoveryPath) !== $hardlinkOriginal
        || file_get_contents($hardlinkMarkerPath) !== $hardlinkMarker
    ) {
        throw new RuntimeException('Catalog recovery modified an unrelated file through a hard link.');
    }
    @unlink($hardlinkRecoveryPath);
    @unlink($hardlinkMarkerPath);

    // Unknown entries in the transaction root must remain visible and block startup.
    $unknownBackupEntry = LAB_UPLOAD_DIR . '/.transactions/unexpected-entry.txt';
    if (file_put_contents($unknownBackupEntry, 'unrecognized transaction artifact') === false) {
        throw new RuntimeException('Unable to create the unknown transaction-root test entry.');
    }
    $unknownEntryRejected = false;
    try {
        lab_recover_catalog_file_operations();
    } catch (RuntimeException $error) {
        $unknownEntryRejected = true;
    }
    if (!$unknownEntryRejected || !is_file($unknownBackupEntry)) {
        throw new RuntimeException('Catalog recovery did not report and preserve an unrecognized transaction-root entry.');
    }
    if (!unlink($unknownBackupEntry)) {
        throw new RuntimeException('Unable to remove the unknown transaction-root test entry.');
    }
    $cleanRecoverySummary = lab_recover_catalog_file_operations();
    if (
        $cleanRecoverySummary['journal_rows_remaining'] !== 0
        || $cleanRecoverySummary['backup_directories_remaining'] !== 0
        || $cleanRecoverySummary['unexpected_backup_entries_remaining'] !== 0
    ) {
        throw new RuntimeException('Catalog recovery did not return to a clean state after removing the unknown entry.');
    }

    // Simulate another administrator changing product 2 after this request read product 1.
    $writer->prepare(
        'UPDATE products SET name = :name, row_version = row_version + 1 WHERE id = 2'
    )->execute([':name' => $markerTwo]);

    $saveResult = lab_save_product($originalOne, false, (int) $originalOne['row_version']);
    if ($saveResult !== 'saved') {
        throw new RuntimeException('Single-row save unexpectedly failed: ' . $saveResult);
    }

    $productTwoAfter = fetch_product_for_transaction_test($reader, 2);
    if ($productTwoAfter['name'] !== $markerTwo) {
        throw new RuntimeException('Saving product 1 overwrote a concurrent product 2 edit.');
    }

    // A stale form for the same product must not overwrite a newer row version.
    $staleOne = fetch_product_for_transaction_test($reader, 1);
    $writer->prepare(
        'UPDATE products SET name = :name, row_version = row_version + 1 WHERE id = 1'
    )->execute([':name' => $markerOne]);

    $staleResult = lab_save_product($staleOne, false, (int) $staleOne['row_version']);
    if ($staleResult !== 'conflict') {
        throw new RuntimeException('A stale same-product edit was not rejected.');
    }

    $productOneAfter = fetch_product_for_transaction_test($reader, 1);
    if ($productOneAfter['name'] !== $markerOne) {
        throw new RuntimeException('The stale edit overwrote the newer product 1 value.');
    }

    // A single InnoDB row provides atomic, bounded ID allocation without MAX(id)+1 races.
    $maxProductId = (int) $reader->query('SELECT COALESCE(MAX(id), 0) FROM products')->fetchColumn();
    $allocatorRows = (int) $writer->query('SELECT COUNT(*) FROM product_id_allocator')->fetchColumn();
    $allocatorBefore = (int) $writer->query(
        'SELECT last_id FROM product_id_allocator WHERE allocator_id = 1'
    )->fetchColumn();
    if ($allocatorRows !== 1 || $allocatorBefore < $maxProductId) {
        throw new RuntimeException('The product ID allocator is not synchronized with the catalog.');
    }
    $reservedOne = lab_allocate_product_id();
    $reservedTwo = lab_allocate_product_id();
    if ($reservedOne <= $maxProductId || $reservedTwo <= $reservedOne) {
        throw new RuntimeException('The product ID allocator did not return strictly increasing IDs.');
    }
    $allocatorAfter = (int) $writer->query(
        'SELECT last_id FROM product_id_allocator WHERE allocator_id = 1'
    )->fetchColumn();
    if ($allocatorAfter !== $reservedTwo) {
        throw new RuntimeException('The product ID allocator high-water value did not match the last reservation.');
    }
    if (file_put_contents($sequenceHighWaterPath, $reservedTwo . PHP_EOL) === false) {
        throw new RuntimeException('Unable to persist the product ID allocator high-water test marker.');
    }

    // A committed journal must keep the replacement file and only discard its backup.
    $committedOriginal = 'committed-original-' . bin2hex(random_bytes(4));
    $committedReplacement = 'committed-replacement-' . bin2hex(random_bytes(4));
    file_put_contents($committedPath, $committedOriginal);
    $committedJournal = lab_prepare_file_operation(3, [$committedPath]);
    if ($committedJournal === null) {
        throw new RuntimeException('Unable to prepare committed recovery test journal.');
    }
    file_put_contents($committedPath, $committedReplacement);
    $commitResult = lab_save_product(
        $originalThree,
        false,
        (int) $originalThree['row_version'],
        $committedJournal['operation_id']
    );
    if ($commitResult !== 'saved') {
        throw new RuntimeException('Committed catalog file operation did not save.');
    }
    $committedState = $writer->prepare(
        'SELECT state FROM catalog_file_operations WHERE operation_id = :operation_id'
    );
    $committedState->execute([':operation_id' => $committedJournal['operation_id']]);
    if ($committedState->fetchColumn() !== 'committed') {
        throw new RuntimeException('The file journal was not committed atomically with the product row.');
    }
    if (file_get_contents($committedPath) !== $committedReplacement) {
        throw new RuntimeException('Committed file replacement was not present before restart.');
    }
    file_put_contents(LAB_DATA_DIR . '/catalog-recovery-committed-expected.txt', $committedReplacement . PHP_EOL);
    file_put_contents(LAB_DATA_DIR . '/catalog-recovery-committed-operation.txt', $committedJournal['operation_id'] . PHP_EOL);
} finally {
    $restore = $writer->prepare(
        'UPDATE products SET name = :name, row_version = :row_version WHERE id = :id'
    );
    $restore->execute([
        ':name' => $originalOne['name'],
        ':row_version' => (int) $originalOne['row_version'],
        ':id' => 1,
    ]);
    $restore->execute([
        ':name' => $originalTwo['name'],
        ':row_version' => (int) $originalTwo['row_version'],
        ':id' => 2,
    ]);
    $restore->execute([
        ':name' => $originalThree['name'],
        ':row_version' => (int) $originalThree['row_version'],
        ':id' => 3,
    ]);
}

// Leave a prepared journal and modified files behind. The smoke runner restarts the
// container, and the real entrypoint must restore the original file and remove the new one.
$pendingSource = LAB_UPLOAD_DIR . '/source/catalog-recovery-pending.bin';
$pendingNewFile = PUBLIC_ROOT . '/uploads/previews/catalog-recovery-pending.preview';
$pendingOriginal = 'pending-original-' . bin2hex(random_bytes(4));
$pendingReplacement = 'pending-replacement-' . bin2hex(random_bytes(4));
@unlink($pendingSource);
@unlink($pendingNewFile);
file_put_contents($pendingSource, $pendingOriginal);
$pendingJournal = lab_prepare_file_operation(0, [$pendingSource, $pendingNewFile]);
if ($pendingJournal === null) {
    throw new RuntimeException('Unable to prepare interrupted catalog file operation.');
}
file_put_contents($pendingSource, $pendingReplacement);
file_put_contents($pendingNewFile, 'new-file-from-interrupted-operation');
file_put_contents(LAB_DATA_DIR . '/catalog-recovery-expected.txt', $pendingOriginal . PHP_EOL);

// An operation directory without a database row represents interruption before journal INSERT.
$orphanOperationId = bin2hex(random_bytes(16));
$orphanDirectory = LAB_UPLOAD_DIR . '/.transactions/' . $orphanOperationId;
if (!is_dir(dirname($orphanDirectory)) && !mkdir(dirname($orphanDirectory), 0700, true) && !is_dir(dirname($orphanDirectory))) {
    throw new RuntimeException('Unable to create orphan journal test root.');
}
if (!mkdir($orphanDirectory, 0700)) {
    throw new RuntimeException('Unable to create orphan journal test directory.');
}
file_put_contents($orphanDirectory . '/orphan.bak', 'orphan-backup');
file_put_contents(LAB_DATA_DIR . '/catalog-recovery-orphan-operation.txt', $orphanOperationId . PHP_EOL);

echo "Catalog lock isolation, bounded ID allocation, row transaction, committed journal, and crash-recovery preparation checks passed.\n";
