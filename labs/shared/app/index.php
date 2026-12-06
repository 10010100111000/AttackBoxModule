<?php
require __DIR__ . '/bootstrap.php';

session_name('shared_store');
session_set_cookie_params([
    'lifetime' => 0,
    'path' => '/',
    'domain' => 'shared.trytopwn.test',
    'secure' => true,
    'httponly' => true,
    'samesite' => 'Lax'
]);
session_start();

$controller = $_GET['controller'] ?? 'home';
$action = $_GET['action'] ?? '';

if ($controller === 'cart' && $action === 'add' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $id = (int)($_POST['id_product'] ?? 0);
    $quantity = max(1, min(20, (int)($_POST['quantity'] ?? 1)));
    if (!fetch_product($id)) {
        http_response_code(404);
        exit('商品不存在');
    }
    $_SESSION['cart'][$id] = min(99, (int)($_SESSION['cart'][$id] ?? 0) + $quantity);
    set_checkout_cookie();
    header('Location: /index.php?controller=cart&notice=added');
    exit;
}

if ($controller === 'cart' && $action === 'update' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    foreach (($_POST['quantity'] ?? []) as $id => $quantity) {
        $id = (int)$id;
        $quantity = (int)$quantity;
        if ($quantity <= 0) {
            unset($_SESSION['cart'][$id]);
        } elseif (fetch_product($id)) {
            $_SESSION['cart'][$id] = min(99, $quantity);
        }
    }
    set_checkout_cookie();
    header('Location: /index.php?controller=cart&notice=updated');
    exit;
}

if ($controller === 'cart' && $action === 'remove') {
    unset($_SESSION['cart'][(int)($_GET['id_product'] ?? 0)]);
    set_checkout_cookie();
    header('Location: /index.php?controller=cart&notice=removed');
    exit;
}

$contactMessage = '';
if ($controller === 'contact' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $name = trim($_POST['name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $message = trim($_POST['message'] ?? '');
    if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || $message === '') {
        $contactMessage = '请填写姓名、有效邮箱和留言内容。';
    } else {
        $stmt = db()->prepare('INSERT INTO contact_messages (sender_name,email,message) VALUES (?,?,?)');
        $stmt->bind_param('sss', $name, $email, $message);
        $stmt->execute();
        $contactMessage = '留言已提交，感谢联系 Shared Market。';
    }
}

render_header('Shared Market');

if ($controller === 'home') {
    echo '<section class="hero"><div><p class="eyebrow light">SHARED MARKET / 精选好物</p><h1>把日常用品，<br>选得简单一点。</h1><p>从桌面配件到居家用品，挑选实用、耐用的日常好物。</p><a class="button button-light" href="/index.php?controller=category">浏览全部商品</a></div><div class="hero-art"><span>SM</span><small>CURATED DAILY GOODS</small></div></section>';
    echo '<section class="section-heading"><div><p class="eyebrow">SHOP BY CATEGORY</p><h2>按分类选购</h2></div><a href="/index.php?controller=category">全部商品 →</a></section><div class="category-grid">';
    $categories = db()->query('SELECT DISTINCT category_id,category_name FROM product ORDER BY category_id');
    while ($category = $categories->fetch_assoc()) {
        echo '<a class="category-tile" href="/index.php?controller=category&id_category=' . (int)$category['category_id'] . '"><span>0' . (int)$category['category_id'] . '</span><strong>' . h($category['category_name']) . '</strong><small>浏览本分类商品 →</small></a>';
    }
    echo '</div><section class="section-heading"><div><p class="eyebrow">POPULAR ITEMS</p><h2>本周精选</h2></div><span class="muted">为工作与生活挑选</span></section><div class="product-grid">';
    $result = db()->query('SELECT * FROM product ORDER BY id LIMIT 6');
    while ($product = $result->fetch_assoc()) render_product_card($product);
    echo '</div>';
} elseif ($controller === 'category') {
    $categoryId = (int)($_GET['id_category'] ?? 0);
    $query = trim($_GET['q'] ?? '');
    echo '<section class="page-heading"><p class="eyebrow">PRODUCT CATALOG</p><h1>' . ($query !== '' ? '搜索结果' : '全部商品') . '</h1>';
    if ($query !== '') echo '<p>关键词：' . h($query) . '</p>';
    echo '</section>';
    if ($query !== '') {
        $like = '%' . $query . '%';
        $stmt = db()->prepare('SELECT * FROM product WHERE name LIKE ? OR code LIKE ? OR description LIKE ? ORDER BY id');
        $stmt->bind_param('sss', $like, $like, $like);
    } elseif ($categoryId > 0) {
        $stmt = db()->prepare('SELECT * FROM product WHERE category_id = ? ORDER BY id');
        $stmt->bind_param('i', $categoryId);
    } else {
        $stmt = db()->prepare('SELECT * FROM product ORDER BY id');
    }
    $stmt->execute();
    $result = $stmt->get_result();
    if ($result->num_rows === 0) {
        echo '<div class="empty-state"><h2>没有找到匹配的商品</h2><p>试试其他关键词，或返回全部商品。</p><a class="button" href="/index.php?controller=category">浏览全部商品</a></div>';
    } else {
        echo '<div class="product-grid">';
        while ($product = $result->fetch_assoc()) render_product_card($product);
        echo '</div>';
    }
} elseif ($controller === 'product') {
    $product = fetch_product((int)($_GET['id_product'] ?? 0));
    if (!$product) {
        http_response_code(404);
        echo '<div class="empty-state"><h1>商品不存在</h1><a href="/index.php?controller=category">返回商品目录</a></div>';
    } else {
        echo '<section class="product-detail"><div class="detail-visual visual-' . (int)$product['category_id'] . '"><span>' . h($product['category_name']) . '</span></div><div class="detail-copy"><p class="eyebrow">' . h($product['code']) . '</p><h1>' . h($product['name']) . '</h1><p class="detail-price">' . money($product['price']) . '</p><p>' . h($product['description']) . '</p><p class="stock">库存：' . (int)$product['stock'] . ' 件</p><form method="post" action="/index.php?controller=cart&action=add" class="add-form"><label>数量<input type="number" name="quantity" value="1" min="1" max="20"></label><input type="hidden" name="id_product" value="' . (int)$product['id'] . '"><button class="button" type="submit">加入购物车</button></form><a class="small-link" href="/index.php?controller=category&id_category=' . (int)$product['category_id'] . '">← 返回 ' . h($product['category_name']) . '</a></div></section>';
    }
} elseif ($controller === 'cart') {
    echo '<section class="page-heading"><p class="eyebrow">YOUR CART</p><h1>购物车</h1><p>确认商品与数量后，继续前往独立结算页面。</p></section>';
    if (isset($_GET['notice'])) {
        $notices = ['added' => '商品已加入购物车。', 'updated' => '购物车已更新。', 'removed' => '商品已移除。'];
        echo '<p class="notice">' . h($notices[$_GET['notice']] ?? '') . '</p>';
    }
    $items = [];
    $total = 0.0;
    foreach (($_SESSION['cart'] ?? []) as $id => $quantity) {
        $product = fetch_product((int)$id);
        if ($product) {
            $product['quantity'] = (int)$quantity;
            $items[] = $product;
            $total += (float)$product['price'] * (int)$quantity;
        }
    }
    if (!$items) {
        echo '<div class="empty-state"><h2>购物车还是空的</h2><p>去商品目录看看有没有合适的东西。</p><a class="button" href="/index.php?controller=category">继续选购</a></div>';
    } else {
        echo '<form method="post" action="/index.php?controller=cart&action=update"><div class="cart-table"><div class="cart-row cart-head"><span>商品</span><span>单价</span><span>数量</span><span>小计</span><span></span></div>';
        foreach ($items as $item) {
            echo '<div class="cart-row"><span><strong>' . h($item['name']) . '</strong><small>' . h($item['code']) . '</small></span><span>' . money($item['price']) . '</span><span><input class="qty-input" type="number" min="0" max="99" name="quantity[' . (int)$item['id'] . ']" value="' . (int)$item['quantity'] . '"></span><span>' . money((float)$item['price'] * (int)$item['quantity']) . '</span><span><a class="remove-link" href="/index.php?controller=cart&action=remove&id_product=' . (int)$item['id'] . '">移除</a></span></div>';
        }
        echo '</div><div class="cart-summary"><button class="button button-secondary" type="submit">更新购物车</button><div><span>商品总额</span><strong>' . money($total) . '</strong><a class="button" href="https://checkout.shared.trytopwn.test/">前往结算</a></div></div></form>';
    }
} elseif ($controller === 'help') {
    echo '<section class="page-heading"><p class="eyebrow">HELP CENTER</p><h1>帮助中心</h1><p>关于购物、订单与演示支付的常见问题。</p></section><div class="content-panel"><h2>如何下单？</h2><p>在商品详情页选择数量并加入购物车，然后进入独立结算站填写订单信息。</p><h2>可以修改购物车吗？</h2><p>可以。打开购物车后修改数量，输入 0 可移除对应商品。</p><h2>支付会真实扣款吗？</h2><p>不会。本网站是安全训练环境，结算表单仅用于演示订单流程。</p><h2>如何联系商店？</h2><p>可以通过联系我们页面提交留言。</p></div>';
} elseif ($controller === 'about') {
    echo '<section class="page-heading"><p class="eyebrow">ABOUT SHARED MARKET</p><h1>关于我们</h1><p>让日常采购更直接。</p></section><div class="content-panel"><h2>Shared Market</h2><p>我们整理办公、家居与出行场景中常用的实用商品。商品信息、库存与测试订单由本地业务系统维护。</p><p>本训练站点使用虚构商品与测试订单，不连接外部支付服务，也不会收集完整银行卡信息。</p><a class="button" href="/index.php?controller=category">查看商品</a></div>';
} elseif ($controller === 'contact') {
    echo '<section class="page-heading"><p class="eyebrow">CONTACT</p><h1>联系我们</h1><p>提交留言后，系统会保存到本地订单支持记录。</p></section>';
    if ($contactMessage !== '') echo '<p class="notice">' . h($contactMessage) . '</p>';
    echo '<form class="contact-form" method="post"><label>姓名<input name="name" required maxlength="120"></label><label>邮箱<input name="email" type="email" required></label><label>留言<textarea name="message" required rows="5"></textarea></label><button class="button" type="submit">提交留言</button></form>';
} else {
    http_response_code(404);
    echo '<div class="empty-state"><h1>页面不存在</h1><a href="/index.php">返回首页</a></div>';
}

render_footer();
