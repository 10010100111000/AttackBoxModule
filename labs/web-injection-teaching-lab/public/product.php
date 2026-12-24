<?php
require __DIR__ . '/../app/bootstrap.php';

// Intentionally vulnerable numeric SQL context for the catalog detail lookup.
$id = isset($_GET['id']) && is_string($_GET['id']) ? $_GET['id'] : '0';
$sql = 'SELECT id, name, sku, category, price, description, image, spec_file, original_image, legacy_preview
        FROM products WHERE id = ' . $id . ' LIMIT 1';
$product = lab_db('catalog_read')->query($sql)->fetch();

if (!$product) {
    http_response_code(404);
    lab_render_header('Product not found');
    echo '<div class="alert alert-warning">The requested product is not available.</div>';
    lab_render_footer();
    exit;
}

lab_render_header($product['name']);
?>
<div class="row g-4">
    <div class="col-md-6">
        <div class="card product-detail-image">
            <img src="<?= lab_e($product['image'] ?: '/assets/product-placeholder.svg') ?>" alt="<?= lab_e($product['name']) ?>">
        </div>
    </div>
    <div class="col-md-6">
        <div class="text-secondary small mb-2"><?= lab_e($product['category']) ?> · SKU <?= lab_e($product['sku']) ?></div>
        <h1 class="product-detail-title"><?= lab_e($product['name']) ?></h1>
        <div class="h2 mt-3"><?= lab_money($product['price']) ?></div>
        <p class="text-secondary mt-3"><?= lab_e($product['description']) ?></p>
        <div class="product-actions mt-4">
            <a class="btn btn-primary" href="/coupon.php">Apply a promotion</a>
            <a class="btn btn-outline-secondary" href="/">Back to products</a>
            <a class="btn btn-outline-secondary" href="/supplier-stock/<?= rawurlencode($product['sku']) ?>">Check supplier availability</a>
            <?php if (!empty($product['spec_file'])): ?>
                <a class="btn btn-outline-secondary" href="<?= lab_e($product['spec_file']) ?>">Download technical specification</a>
            <?php endif; ?>
        </div>
        <div class="border-top mt-4 pt-3 text-secondary small">
            Product images are resized automatically when a catalog editor uploads a replacement.
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
