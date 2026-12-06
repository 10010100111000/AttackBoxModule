<?php
require __DIR__ . '/bootstrap.php';

$cart = [];
$items = [];
$total = 0.0;
$cartError = false;
$cookieValue = $_COOKIE['custom_cart'] ?? '';
if ($cookieValue !== '') {
    $decoded = json_decode($cookieValue, true);
    if (is_array($decoded)) $cart = $decoded;
}

foreach ($cart as $code => $quantity) {
    $code = (string)$code;
    $quantity = max(1, min(99, (int)$quantity));

    // Intentional reproduction: the original checkout trusts product codes
    // from custom_cart and interpolates the key into a three-column SQL query.
    $sql = "SELECT id, code, price FROM product WHERE code = '" . $code . "'";
    try {
        $result = checkout_db()->query($sql);
        while ($row = $result->fetch_assoc()) {
            $row['quantity'] = $quantity;
            $items[] = $row;
            $total += (float)$row['price'] * $quantity;
        }
    } catch (Throwable $error) {
        $cartError = true;
    }
}

$orderMessage = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $name = trim($_POST['customer_name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $card = preg_replace('/\D+/', '', $_POST['card_number'] ?? '');
    $cvv = preg_replace('/\D+/', '', $_POST['cvv'] ?? '');
    if (!$items) {
        $orderMessage = '购物车为空，请返回商店添加商品。';
    } elseif ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($card) < 12 || strlen($cvv) < 3) {
        $orderMessage = '请检查姓名、邮箱与测试支付信息。';
    } else {
        $connection = db();
        $connection->begin_transaction();
        try {
            $last4 = substr($card, -4);
            $stmt = $connection->prepare('INSERT INTO orders (customer_name,email,card_last4,total) VALUES (?,?,?,?)');
            $stmt->bind_param('sssd', $name, $email, $last4, $total);
            $stmt->execute();
            $orderId = $connection->insert_id;
            $itemStmt = $connection->prepare('INSERT INTO order_items (order_id,product_id,product_name,quantity,unit_price) VALUES (?,?,?,?,?)');
            foreach ($items as $item) {
                $productId = (int)$item['id'];
                $productName = (string)$item['code'];
                $itemQuantity = (int)$item['quantity'];
                $unitPrice = (float)$item['price'];
                $itemStmt->bind_param('iisid', $orderId, $productId, $productName, $itemQuantity, $unitPrice);
                $itemStmt->execute();
            }
            $connection->commit();
            setcookie('custom_cart', '', time() - 3600, '/', '.shared.trytopwn.test', true, true);
            $orderMessage = '订单已提交，订单编号 #' . $orderId . '。这是本地测试订单，不会产生真实扣款。';
            $items = [];
        } catch (Throwable $error) {
            $connection->rollback();
            $orderMessage = '订单暂时无法提交，请返回购物车重试。';
        }
    }
}

?><!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>订单结算 - Shared Market</title><link rel="stylesheet" href="/style.css"></head>
<body class="checkout-page">
<header class="checkout-header"><a class="brand" href="https://shared.trytopwn.test/"><span class="brand-mark">S</span><span>Shared Market<small>SECURE CHECKOUT</small></span></a><a href="https://shared.trytopwn.test/index.php?controller=cart">返回购物车</a></header>
<main class="container checkout-layout">
<section><p class="eyebrow">CHECKOUT / ORDER REVIEW</p><h1>确认订单</h1><p class="muted">请核对商品与数量。结算服务由独立子站提供。</p>
<?php if ($orderMessage !== ''): ?><div class="notice"><?= h($orderMessage) ?></div><?php endif; ?>
<?php if ($cartError): ?><div class="notice notice-error">部分购物车商品无法加载，请返回商店重新添加。</div><?php endif; ?>
<?php if (!$items): ?><div class="empty-state"><h2>当前没有可结算的商品</h2><p>返回商店添加商品后，再来完成结算。</p><a class="button" href="https://shared.trytopwn.test/">返回商店</a></div>
<?php else: ?>
<div class="cart-table checkout-items"><div class="cart-row cart-head"><span>商品货号</span><span>数量</span><span>单价</span></div>
<?php foreach ($items as $item): ?><div class="cart-row"><span><strong><?= h($item['code']) ?></strong></span><span><?= (int)$item['quantity'] ?></span><span><?= money($item['price']) ?></span></div><?php endforeach; ?>
</div><div class="checkout-total"><span>订单总额</span><strong><?= money($total) ?></strong></div>
<form method="post" class="payment-form"><h2>收货与支付信息</h2>
<label>收货人<input name="customer_name" required maxlength="120" placeholder="请输入姓名"></label>
<label>电子邮箱<input name="email" type="email" required placeholder="name@example.test"></label>
<label>测试卡号<input name="card_number" inputmode="numeric" required placeholder="4111 1111 1111 1111"></label>
<div class="form-row"><label>有效期<input name="expiry" placeholder="12/30"></label><label>CVV<input name="cvv" inputmode="numeric" required placeholder="123"></label></div>
<p class="muted small">仅接受演示数据。不会连接真实支付网关，不会保存完整卡号或 CVV。</p><button class="button" type="submit">提交测试订单</button></form>
<?php endif; ?></section>
<aside class="checkout-aside"><p class="eyebrow">ORDER SUPPORT</p><h2>需要帮助？</h2><p>查看帮助中心了解购物车、订单与演示支付说明。</p><a class="small-link" href="https://shared.trytopwn.test/index.php?controller=help">打开帮助中心 →</a><hr><p class="muted small">订单数据保存在本地数据库，不连接真实支付服务。</p></aside>
</main></body></html>
