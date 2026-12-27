<?php
require __DIR__ . '/../app/bootstrap.php';

$orderNumber = isset($_GET['order']) && is_string($_GET['order']) ? trim($_GET['order']) : '';
$email = isset($_GET['email']) && is_string($_GET['email']) ? trim($_GET['email']) : '';
$order = null;

if ($orderNumber !== '' && $email !== '') {
    // Intentionally vulnerable: both guest-supplied lookup values are concatenated into SQL.
    $sql = "SELECT o.order_number, o.status, o.total, o.placed_at, c.display_name
            FROM orders o
            INNER JOIN customer_accounts c ON c.id = o.customer_id
            WHERE o.order_number = '" . $orderNumber . "'
              AND c.email = '" . $email . "'
            ORDER BY o.id ASC
            LIMIT 1";
    $order = lab_db('order_lookup')->query($sql)->fetch();
}

lab_render_header('Track an order');
?>
<div class="row justify-content-center">
    <div class="col-md-7 col-lg-6">
        <div class="card">
            <div class="card-body">
                <h1 class="h2 mb-2">Track an order</h1>
                <p class="text-secondary">Enter the order number and email address used at checkout.</p>
                <form method="get">
                    <div class="mb-3">
                        <label class="form-label" for="order">Order number</label>
                        <input class="form-control" id="order" name="order" value="<?= lab_e($orderNumber) ?>" required>
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="email">Email address</label>
                        <input class="form-control" id="email" name="email" type="text" inputmode="email" autocomplete="email" value="<?= lab_e($email) ?>" required>
                    </div>
                    <button class="btn btn-primary" type="submit">Find order</button>
                </form>
            </div>
        </div>
        <?php if ($order): ?>
            <div class="card mt-3">
                <div class="card-body">
                    <div class="text-secondary small">Order <?= lab_e($order['order_number']) ?></div>
                    <h2 class="h3 mt-1"><?= lab_e($order['status']) ?></h2>
                    <p class="mb-1">Customer: <?= lab_e($order['display_name']) ?></p>
                    <p class="mb-1">Placed: <?= lab_e($order['placed_at']) ?></p>
                    <p class="mb-0">Total: <strong><?= lab_money($order['total']) ?></strong></p>
                </div>
            </div>
        <?php elseif ($orderNumber !== '' && $email !== ''): ?>
            <div class="alert alert-warning mt-3">No matching order was found for <?= $orderNumber ?>.</div>
        <?php endif; ?>
    </div>
</div>
<?php lab_render_footer(); ?>
