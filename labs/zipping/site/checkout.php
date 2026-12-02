<?php
declare(strict_types=1);
session_start();
require_once __DIR__.'/shop/functions.php';
$pdo = pdo_connect_mysql();
$cart = $_SESSION['cart'] ?? [];
if (!$cart || !is_array($cart)) {
    header('Location: /cart.php', true, 302);
    exit;
}
$items = [];
$total = 0.0;
$ids = array_keys($cart);
$stmt = $pdo->prepare('SELECT id,name,price,quantity FROM products WHERE id IN ('.implode(',',array_fill(0,count($ids),'?')).')');
$stmt->execute($ids);
foreach ($stmt->fetchAll() as $product) {
    $id = (int)$product['id'];
    $qty = (int)($cart[$id] ?? 0);
    if ($qty < 1 || $qty > 25 || $qty > (int)$product['quantity']) {
        http_response_code(409);
        exit('Cart quantities have changed. Return to your cart.');
    }
    $items[] = ['id'=>$id, 'name'=>$product['name'], 'price'=>(float)$product['price'], 'quantity'=>$qty];
    $total += (float)$product['price'] * $qty;
}
if (count($items) !== count($cart) || !$items) {
    http_response_code(409);
    exit('Please review the contents of your cart.');
}
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $name = trim((string)($_POST['name'] ?? ''));
    $email = trim((string)($_POST['email'] ?? ''));
    $address = trim((string)($_POST['address'] ?? ''));
    if ($name === '' || strlen($name)>120 || !filter_var($email, FILTER_VALIDATE_EMAIL) ||
        strlen($email)>190 || strlen($address)<8 || strlen($address)>500) {
        $error = 'Please provide a valid name, email address and delivery address.';
        http_response_code(422);
    } else {
        $receipt = bin2hex(random_bytes(16));
        try {
            $pdo->beginTransaction();
            $s = $pdo->prepare('INSERT INTO orders (receipt_token,customer_name,customer_email,shipping_address) VALUES (?,?,?,?)');
            $s->execute([$receipt,$name,$email,$address]);
            $orderId = (int)$pdo->lastInsertId();
            $line = $pdo->prepare('INSERT INTO order_items (order_id,product_id,quantity,unit_price) VALUES (?,?,?,?)');
            foreach ($items as $item) {
                $line->execute([$orderId,$item['id'],$item['quantity'],$item['price']]);
            }
            $pdo->commit();
        } catch (Throwable $exc) {
            if ($pdo->inTransaction()) $pdo->rollBack();
            http_response_code(503);
            exit('Order service temporarily unavailable.');
        }
        $_SESSION['cart'] = [];
        $_SESSION['recent_receipts'] = array_slice(
            array_merge([$receipt], $_SESSION['recent_receipts'] ?? []), 0, 5
        );
        header('Location: /order.php?receipt='.$receipt, true, 303);
        exit;
    }
}
shop_header('Checkout');
?>
<section class="wrap store-page">
<h1>Request your order</h1>
<p>Review your selections and register your order. No payment is processed by this training storefront.</p>
<?php if ($error): ?><p class="message" role="alert"><?= htmlspecialchars($error) ?></p><?php endif; ?>
<ul class="checkout-summary">
<?php foreach ($items as $item): ?><li><?= htmlspecialchars($item['name'], ENT_QUOTES, 'UTF-8') ?> × <?= $item['quantity'] ?> — $<?= number_format($item['price']*$item['quantity'], 2) ?></li><?php endforeach; ?>
</ul><p class="total">Total: <strong>$<?= number_format($total,2) ?></strong></p>
<form class="checkout-form" action="/checkout.php" method="post">
<label for="customer-name">Name</label><input id="customer-name" name="name" maxlength="120" required value="<?= htmlspecialchars((string)($_POST['name'] ?? ''),ENT_QUOTES,'UTF-8') ?>">
<label for="customer-email">Email</label><input id="customer-email" type="email" name="email" maxlength="190" required value="<?= htmlspecialchars((string)($_POST['email'] ?? ''),ENT_QUOTES,'UTF-8') ?>">
<label for="shipping-address">Delivery address</label><textarea id="shipping-address" name="address" maxlength="500" required><?= htmlspecialchars((string)($_POST['address'] ?? ''),ENT_QUOTES,'UTF-8') ?></textarea>
<button class="button" type="submit">Place order request</button>
</form>
<p><a href="/cart.php">Return to cart</a></p>
</section>
<?php shop_footer(); ?>
