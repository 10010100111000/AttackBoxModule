<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

$sku = isset($_POST['sku']) && is_string($_POST['sku']) ? trim($_POST['sku']) : '';
$quantity = isset($_POST['quantity']) && is_string($_POST['quantity']) ? trim($_POST['quantity']) : '';
$error = '';
$notice = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if ($sku === '' || $quantity === '') {
        $error = 'SKU and counted quantity are required.';
    } else {
        // Intentionally vulnerable UPDATE: both the target SKU and numeric assignment
        // are concatenated into a legacy stock-reconciliation statement.
        $sql = "UPDATE inventory i
                INNER JOIN products p ON p.id = i.product_id
                SET i.quantity = " . $quantity . ",
                    i.last_counted_at = NOW()
                WHERE p.sku = '" . $sku . "'";
        try {
            $affectedRows = lab_db('inventory_write')->exec($sql);
            $notice = (int) $affectedRows . ' inventory row' . ((int) $affectedRows === 1 ? '' : 's') . ' updated.';
        } catch (Throwable $exception) {
            error_log('Inventory adjustment failed: ' . $exception->getMessage());
            $error = 'The inventory adjustment could not be completed.';
        }
    }
}

$inventory = lab_db('inventory_write')->query(
    'SELECT p.sku, p.name, i.quantity, i.reorder_point, i.last_counted_at
     FROM inventory i
     INNER JOIN products p ON p.id = i.product_id
     ORDER BY p.id'
)->fetchAll();

lab_render_header('Inventory adjustment');
?>
<div class="row">
    <div class="col-lg-8">
        <div class="card">
            <div class="card-body">
                <h1 class="h2 mb-2">Inventory adjustment</h1>
                <p class="text-secondary">Reconcile a supplier count against the current warehouse quantity.</p>
                <?php if ($error !== ''): ?>
                    <div class="alert alert-warning"><?= lab_e($error) ?></div>
                <?php endif; ?>
                <?php if ($notice !== ''): ?>
                    <div class="alert alert-success"><?= lab_e($notice) ?></div>
                <?php endif; ?>
                <form method="post" class="row g-2 align-items-end">
                    <div class="col-md-5">
                        <label class="form-label" for="sku">Product SKU</label>
                        <input class="form-control" id="sku" name="sku" value="<?= lab_e($sku) ?>" required>
                    </div>
                    <div class="col-md-5">
                        <label class="form-label" for="quantity">Counted quantity</label>
                        <input class="form-control" id="quantity" name="quantity" type="text" inputmode="numeric" value="<?= lab_e($quantity) ?>" required>
                        <div class="form-hint">Enter the quantity reported by the supplier.</div>
                    </div>
                    <div class="col-md-2">
                        <button class="btn btn-primary w-100" type="submit">Update</button>
                    </div>
                </form>
            </div>
        </div>
        <div class="card mt-3">
            <div class="table-responsive">
                <table class="table table-vcenter card-table">
                    <thead><tr><th>SKU</th><th>Product</th><th>Quantity</th><th>Reorder point</th><th>Last counted</th></tr></thead>
                    <tbody>
                    <?php foreach ($inventory as $item): ?>
                        <tr>
                            <td><?= lab_e($item['sku']) ?></td>
                            <td><?= lab_e($item['name']) ?></td>
                            <td><?= (int) $item['quantity'] ?></td>
                            <td><?= (int) $item['reorder_point'] ?></td>
                            <td><?= lab_e($item['last_counted_at'] ?: 'Not counted') ?></td>
                        </tr>
                    <?php endforeach; ?>
                    </tbody>
                </table>
            </div>
        </div>
        <div class="mt-3">
            <a class="btn btn-outline-secondary" href="/admin/products.php">Back to catalog</a>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
