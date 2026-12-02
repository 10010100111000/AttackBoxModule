<?php
declare(strict_types=1);
session_start();
require_once __DIR__.'/shop/functions.php';
$pdo = pdo_connect_mysql();
$token = (string)($_GET['receipt'] ?? '');
if (!preg_match('/^[0-9a-f]{32}$/', $token)) {
    http_response_code(404);
    exit('Order not found.');
}
$lookup = $pdo->prepare('SELECT id,receipt_token,customer_name,created_at,state FROM orders WHERE receipt_token = ?');
$lookup->execute([$token]);
$order = $lookup->fetch();
if (!$order) {
    http_response_code(404);
    exit('Order not found.');
}
$line = $pdo->prepare('SELECT p.name,oi.quantity,oi.unit_price FROM order_items oi JOIN products p ON p.id=oi.product_id WHERE oi.order_id = ? ORDER BY oi.id');
$line->execute([$order['id']]);
$items = $line->fetchAll();
$total = 0.0;
foreach ($items as $row) $total += (int)$row['quantity']*(float)$row['unit_price'];
shop_header('Order Receipt');
?>
<section class="wrap store-page">
<h1>Order received</h1>
<p>Your request is saved. No payment has been processed; the order is awaiting review.</p>
<div class="order-receipt"><p>Receipt: <code><?= htmlspecialchars($order['receipt_token']) ?></code></p>
<p>Customer: <?= htmlspecialchars($order['customer_name'], ENT_QUOTES, 'UTF-8') ?></p>
<p>Status: <strong><?= htmlspecialchars(ucfirst($order['state']), ENT_QUOTES, 'UTF-8') ?></strong></p>
<p>Submitted: <?= htmlspecialchars($order['created_at'], ENT_QUOTES, 'UTF-8') ?></p></div>
<table class="cart-table"><thead><tr><th>Watch</th><th>Qty</th><th>Unit</th><th>Amount</th></tr></thead><tbody>
<?php foreach ($items as $item): ?><tr><td><?= htmlspecialchars($item['name'],ENT_QUOTES,'UTF-8') ?></td><td><?= (int)$item['quantity'] ?></td><td>$<?= number_format((float)$item['unit_price'],2) ?></td><td>$<?= number_format((int)$item['quantity']*(float)$item['unit_price'],2) ?></td></tr><?php endforeach; ?>
</tbody></table><p class="total">Order total: <strong>$<?= number_format($total,2) ?></strong></p>
<p><a href="/shop/">Continue shopping</a> · <a href="/cart.php">Your cart</a></p>
</section>
<?php shop_footer(); ?>
