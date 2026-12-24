<?php
declare(strict_types=1);

require '/var/www/html/app/bootstrap.php';

$reader = lab_db('catalog_read');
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

try {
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

    // AUTO_INCREMENT on the dedicated allocator gives distinct IDs without MAX(id)+1 races.
    $maxProductId = (int) $reader->query('SELECT COALESCE(MAX(id), 0) FROM products')->fetchColumn();
    $reservedOne = lab_allocate_product_id();
    $reservedTwo = lab_allocate_product_id();
    if ($reservedOne <= $maxProductId || $reservedTwo <= $maxProductId || $reservedOne === $reservedTwo) {
        throw new RuntimeException('The product ID sequence did not allocate distinct IDs above the seeded catalog.');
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
    @unlink($committedPath);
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

echo "Catalog sequence, row transaction, committed journal, and crash-recovery preparation checks passed.\n";
