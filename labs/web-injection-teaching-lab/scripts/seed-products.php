<?php
declare(strict_types=1);

require '/var/www/html/app/database.php';

$seedPath = '/opt/web-injection-lab/seed/products.json';
$products = json_decode((string) file_get_contents($seedPath), true);
if (!is_array($products)) {
    fwrite(STDERR, "Product seed JSON is invalid.\n");
    exit(1);
}

$pdo = lab_db('catalog_write');
$statement = $pdo->prepare(
    'INSERT INTO products
        (id, name, sku, category, price, description, image, spec_file, original_image, legacy_preview)
     VALUES
        (:id, :name, :sku, :category, :price, :description, :image, :spec_file, :original_image, :legacy_preview)
     ON DUPLICATE KEY UPDATE
        name = VALUES(name),
        sku = VALUES(sku),
        category = VALUES(category),
        price = VALUES(price),
        description = VALUES(description),
        image = VALUES(image),
        spec_file = VALUES(spec_file),
        original_image = VALUES(original_image),
        legacy_preview = VALUES(legacy_preview)'
);

$pdo->beginTransaction();
try {
    foreach ($products as $product) {
        $statement->execute([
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
        ]);
    }
    $pdo->commit();
    $maxProductId = (int) $pdo->query('SELECT COALESCE(MAX(id), 0) FROM products')->fetchColumn();
    $syncSequence = $pdo->prepare(
        'UPDATE product_id_allocator
         SET last_id = GREATEST(last_id, :max_id)
         WHERE allocator_id = 1'
    );
    $syncSequence->execute([':max_id' => $maxProductId]);
    $sequenceHighWater = $pdo->query(
        'SELECT last_id FROM product_id_allocator WHERE allocator_id = 1'
    )->fetchColumn();
    if ($sequenceHighWater === false || (int) $sequenceHighWater < $maxProductId) {
        throw new RuntimeException('The product ID allocator could not be synchronized with the seeded catalog.');
    }
} catch (Throwable $error) {
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }
    throw $error;
}
