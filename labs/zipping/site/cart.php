<?php
declare(strict_types=1);
session_start();
require_once __DIR__.'/shop/functions.php';
$pdo = pdo_connect_mysql();
if (!isset($_SESSION['cart']) || !is_array($_SESSION['cart'])) $_SESSION['cart'] = [];
$cart = &$_SESSION['cart'];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = (string)($_POST['action'] ?? '');
    $idText = (string)($_POST['product_id'] ?? '');
    if (!ctype_digit($idText) || (int)$idText < 1) {
        http_response_code(400);
        exit('Unknown product.');
    }
    $id = (int)$idText;
    if ($action === 'remove') {
        unset($cart[$id]);
    } elseif ($action === 'add' || $action === 'update') {
        $qtext = (string)($_POST['quantity'] ?? '');
        if (!ctype_digit($qtext) || (int)$qtext < 1 || (int)$qtext > 25) {
            http_response_code(422);
            exit('Choose a quantity from 1 to 25.');
        }
        $stmt = $pdo->prepare('SELECT quantity FROM products WHERE id = ?');
        $stmt->execute([$id]);
        $stock = $stmt->fetchColumn();
        if ($stock === false || (int)$stock < 1) {
            http_response_code(404);
            exit('This product is not available.');
        }
        $wanted = $action === 'add'
            ? (int)($cart[$id] ?? 0) + (int)$qtext : (int)$qtext;
        $cart[$id] = min((int)$stock, $wanted);
    } else {
        http_response_code(400);
        exit('Unknown cart operation.');
    }
    header('Location: /cart.php', true, 303);
    exit;
}

$items = [];
$total = 0.0;
if ($cart) {
    $ids = array_keys($cart);
    $placeholders = implode(',', array_fill(0, count($ids), '?'));
    $stmt = $pdo->prepare('SELECT id,name,price,quantity FROM products WHERE id IN ('.$placeholders.') ORDER BY id');
    $stmt->execute($ids);
    foreach ($stmt->fetchAll() as $product) {
        $qty = min((int)$cart[(int)$product['id']], (int)$product['quantity']);
        if ($qty < 1) continue;
        $price = (float)$product['price'];
        $total += $qty * $price;
        $items[] = ['id'=>(int)$product['id'], 'name'=>$product['name'], 'quantity'=>$qty, 'price'=>$price];
    }
}
shop_header('Your Cart');
?>
<section class="wrap store-page">
<h1>Your shopping cart</h1>
<?php if (!$items): ?>
<p>Your cart is empty. <a href="/shop/">Browse the collection</a>.</p>
<?php else: ?>
<table class="cart-table"><thead><tr><th>Watch</th><th>Unit price</th><th>Quantity</th><th>Subtotal</th><th></th></tr></thead><tbody>
<?php foreach ($items as $item): ?>
<tr><td><?= htmlspecialchars($item['name'], ENT_QUOTES, 'UTF-8') ?></td>
<td>$<?= number_format($item['price'],2) ?></td>
<td><form class="cart-action" method="post" action="/cart.php"><input type="hidden" name="action" value="update"><input type="hidden" name="product_id" value="<?= $item['id'] ?>"><input type="number" name="quantity" min="1" max="25" value="<?= $item['quantity'] ?>"><button type="submit">Update</button></form></td>
<td>$<?= number_format($item['price']*$item['quantity'],2) ?></td>
<td><form class="cart-action" method="post" action="/cart.php"><input type="hidden" name="action" value="remove"><input type="hidden" name="product_id" value="<?= $item['id'] ?>"><button type="submit">Remove</button></form></td>
</tr>
<?php endforeach; ?>
</tbody></table>
<p class="total">Cart total: <strong>$<?= number_format($total,2) ?></strong></p>
<a class="button" href="/checkout.php">Proceed to checkout</a>
<?php endif; ?>
</section>
<?php shop_footer(); ?>
