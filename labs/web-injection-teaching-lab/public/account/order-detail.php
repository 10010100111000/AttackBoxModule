<?php
require __DIR__ . '/../../app/bootstrap.php';

$customerId = isset($_SESSION['customer_id']) ? (int) $_SESSION['customer_id'] : 0;
if ($customerId < 1) {
    header('Location: /account/login.php', true, 302);
    exit;
}

$orderNumber = isset($_GET['order']) && is_string($_GET['order'])
    ? trim($_GET['order'])
    : '';
$order = null;
if ($orderNumber !== '') {
    // Legacy order-detail lookup: authenticates the portal session, but does
    // not enforce the order's customer_id against the signed-in customer.
    $statement = lab_db('order_lookup')->prepare(
        'SELECT o.order_number, o.status, o.total, o.placed_at, c.display_name
         FROM orders o
         INNER JOIN customer_accounts c ON c.id = o.customer_id
         WHERE o.order_number = :order_number
         LIMIT 1'
    );
    $statement->execute([':order_number' => $orderNumber]);
    $order = $statement->fetch();
}
if (!$order) {
    http_response_code(404);
}
lab_render_header('Order details');
?>
<div class="row justify-content-center">
    <div class="col-md-8">
        <div class="card">
            <div class="card-header"><h3 class="card-title mb-0">Order details</h3></div>
            <div class="card-body">
                <?php if ($order): ?>
                    <dl class="row mb-0">
                        <dt class="col-4">Order number</dt><dd class="col-8"><?= lab_e($order['order_number']) ?></dd>
                        <dt class="col-4">Customer</dt><dd class="col-8"><?= lab_e($order['display_name']) ?></dd>
                        <dt class="col-4">Status</dt><dd class="col-8"><?= lab_e($order['status']) ?></dd>
                        <dt class="col-4">Placed</dt><dd class="col-8"><?= lab_e($order['placed_at']) ?></dd>
                        <dt class="col-4">Total</dt><dd class="col-8"><?= lab_money($order['total']) ?></dd>
                    </dl>
                <?php else: ?>
                    <div class="alert alert-warning">The requested order was not found.</div>
                <?php endif; ?>
                <a class="btn btn-outline-secondary mt-3" href="/account/index.php">Back to your orders</a>
            </div>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
