<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

$products = lab_products();
lab_render_header('Catalog Management');
?>
<div class="d-flex justify-content-between align-items-center mb-3">
    <div class="text-secondary small"><?= count($products) ?> catalog items</div>
    <div class="d-flex gap-2">
        <a class="btn btn-outline-primary" href="/admin/email-preview.php">Preview email templates</a>
        <a class="btn btn-outline-primary" href="/admin/supplier-feed-preview.php">Preview supplier feed</a>
        <a class="btn btn-outline-secondary" href="/admin/import-order.php">Import supplier XML</a>
        <a class="btn btn-outline-secondary" href="/admin/staff-directory.php">Staff directory</a>
        <a class="btn btn-outline-secondary" href="/admin/import-report-settings.php">Import report settings</a>
        <a class="btn btn-outline-secondary" href="/admin/sales-report.php">Sales report</a>
        <a class="btn btn-outline-secondary" href="/admin/support-queue.php">Support queue</a>
        <a class="btn btn-outline-secondary" href="/admin/inventory-adjustment.php">Inventory adjustment</a>
        <a class="btn btn-primary" href="/admin/product-edit.php">Add product</a>
    </div>
</div>
<div class="card">
    <div class="table-responsive">
        <table class="table table-vcenter card-table">
            <thead><tr><th>Product</th><th>SKU</th><th>Category</th><th>Price</th><th></th></tr></thead>
            <tbody>
            <?php foreach ($products as $product): ?>
                <tr>
                    <td>
                        <div class="d-flex align-items-center">
                            <span class="avatar avatar-md me-3"><img src="<?= lab_e($product['image']) ?>" alt=""></span>
                            <div>
                                <div class="font-weight-medium"><?= lab_e($product['name']) ?></div>
                                <div class="text-secondary small">#<?= (int) $product['id'] ?></div>
                            </div>
                        </div>
                    </td>
                    <td><?= lab_e($product['sku']) ?></td>
                    <td><?= lab_e($product['category']) ?></td>
                    <td><?= lab_money($product['price']) ?></td>
                    <td class="text-end"><a class="btn btn-sm btn-outline-primary" href="/admin/product-edit.php?id=<?= (int) $product['id'] ?>">Edit</a></td>
                </tr>
            <?php endforeach; ?>
            </tbody>
        </table>
    </div>
</div>
<div class="mt-3 d-flex justify-content-between">
    <a href="/" class="btn btn-outline-secondary">View storefront</a>
    <a href="/admin/logout.php" class="btn btn-link text-secondary">Sign out</a>
</div>
<?php lab_render_footer(); ?>
