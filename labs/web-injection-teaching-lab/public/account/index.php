<?php
require __DIR__ . '/../../app/bootstrap.php';

$customerId = isset($_SESSION['customer_id']) ? (int) $_SESSION['customer_id'] : 0;
if ($customerId < 1) {
    header('Location: /account/login.php', true, 302);
    exit;
}

$statement = lab_db('customer_orders')->prepare(
    'SELECT order_number, status, total, placed_at
     FROM orders
     WHERE customer_id = :customer_id
     ORDER BY placed_at DESC'
);
$statement->execute([':customer_id' => $customerId]);
$orders = $statement->fetchAll();

lab_render_header('Your account');
?>
<div class="d-flex align-items-center justify-content-between mb-4">
    <div>
        <h1 class="h2 mb-1">Hello, <?= lab_e($_SESSION['customer_name'] ?? 'Customer') ?></h1>
        <p class="text-secondary mb-0">Your recent Northstar orders.</p>
    </div>
    <div class="d-flex gap-2">
        <a class="btn btn-outline-secondary" href="/account/preferences.php">Preferences and backups</a>
        <a class="btn btn-outline-secondary" href="/account/logout.php">Sign out</a>
    </div>
</div>
<div class="card">
    <div class="table-responsive">
        <table class="table table-vcenter card-table">
            <thead>
                <tr><th>Order</th><th>Status</th><th>Placed</th><th class="text-end">Total</th></tr>
            </thead>
            <tbody>
                <?php foreach ($orders as $order): ?>
                    <tr>
                        <td><a href="/account/order-detail.php?order=<?= rawurlencode((string) $order['order_number']) ?>"><?= lab_e($order['order_number']) ?></a></td>
                        <td><?= lab_e($order['status']) ?></td>
                        <td><?= lab_e($order['placed_at']) ?></td>
                        <td class="text-end"><?= lab_money($order['total']) ?></td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
</div>
<?php lab_render_footer(); ?>
