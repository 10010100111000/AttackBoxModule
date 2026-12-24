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
$markerTwo = 'TXN-CONCURRENT-' . bin2hex(random_bytes(4));
$markerOne = 'TXN-STALE-' . bin2hex(random_bytes(4));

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
}

echo "Catalog single-row transaction and stale-edit checks passed.\n";
