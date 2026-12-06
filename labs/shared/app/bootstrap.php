<?php
mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);

function db(): mysqli {
    static $connection = null;
    if ($connection === null) {
        $connection = new mysqli('localhost', 'storefront_app', 'storefront-app-pass', 'storefront');
        if (!$connection->set_charset('utf8mb4')) { throw new RuntimeException('Unable to set MySQL connection charset'); }
        $connection->query("SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci");
        $connection->query("SET character_set_results = utf8mb4");
    }
    return $connection;
}

function checkout_db(): mysqli {
    static $connection = null;
    if ($connection === null) {
        $connection = new mysqli('localhost', 'checkout_app', 'checkout-app-pass', 'checkout');
        if (!$connection->set_charset('utf8mb4')) { throw new RuntimeException('Unable to set checkout connection charset'); }
        $connection->query("SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci");
        $connection->query("SET character_set_results = utf8mb4");
    }
    return $connection;
}

function h($value): string {
    return htmlspecialchars((string)$value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function money($value): string {
    return '$' . number_format((float)$value, 2);
}

function fetch_product(int $id): ?array {
    $stmt = db()->prepare('SELECT * FROM product WHERE id = ?');
    $stmt->bind_param('i', $id);
    $stmt->execute();
    $row = $stmt->get_result()->fetch_assoc();
    return $row ?: null;
}

function set_checkout_cookie(): void {
    $refs = [];
    foreach (($_SESSION['cart'] ?? []) as $id => $quantity) {
        $product = fetch_product((int)$id);
        if ($product) {
            $refs[$product['code']] = (string)max(1, (int)$quantity);
        }
    }
    setcookie('custom_cart', json_encode($refs), [
        'expires' => time() + 86400,
        'path' => '/',
        'domain' => '.shared.trytopwn.test',
        'secure' => true,
        'httponly' => true,
        'samesite' => 'Lax'
    ]);
}

function render_header(string $title): void {
    $count = 0;
    foreach (($_SESSION['cart'] ?? []) as $quantity) {
        $count += (int)$quantity;
    }
    echo '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">';
    echo '<meta name="viewport" content="width=device-width,initial-scale=1">';
    echo '<title>' . h($title) . ' - Shared Market</title>';
    echo '<link rel="stylesheet" href="/style.css"></head><body>';
    echo '<header class="site-header"><div class="header-inner">';
    echo '<a class="brand" href="/index.php"><span class="brand-mark">S</span><span>Shared Market<small>EVERYDAY GOODS</small></span></a>';
    echo '<form class="search" action="/index.php" method="get"><input type="hidden" name="controller" value="category"><input name="q" placeholder="搜索商品、型号或关键词" aria-label="搜索商品"><button type="submit">搜索</button></form>';
    echo '<a class="cart-link" href="/index.php?controller=cart">购物车 <b>' . $count . '</b></a>';
    echo '</div><nav class="main-nav"><a href="/index.php">首页</a><a href="/index.php?controller=category&id_category=1">数码配件</a><a href="/index.php?controller=category&id_category=2">家居用品</a><a href="/index.php?controller=category&id_category=3">户外出行</a><a href="/index.php?controller=help">帮助中心</a><a href="/index.php?controller=about">关于我们</a><a href="/index.php?controller=contact">联系我们</a></nav></header><main class="container">';
}

function render_footer(): void {
    echo '</main><footer class="site-footer"><div class="container footer-inner">';
    echo '<span>Shared Market · Everyday goods</span><span>安全训练环境 / 演示订单不会产生真实扣款</span>';
    echo '</div></footer></body></html>';
}

function render_product_card(array $product): void {
    echo '<article class="product-card"><a class="product-visual visual-' . (int)$product['category_id'] . '" href="/index.php?controller=product&id_product=' . (int)$product['id'] . '"><span>' . h($product['category_name']) . '</span></a>';
    echo '<div class="product-body"><p class="eyebrow">' . h($product['code']) . '</p><h3><a href="/index.php?controller=product&id_product=' . (int)$product['id'] . '">' . h($product['name']) . '</a></h3>';
    echo '<p class="muted">' . h($product['description']) . '</p><div class="product-bottom"><strong>' . money($product['price']) . '</strong><a class="small-link" href="/index.php?controller=product&id_product=' . (int)$product['id'] . '">查看详情</a></div></div></article>';
}
