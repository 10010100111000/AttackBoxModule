<?php
require_once __DIR__ . '/includes/db.php';
require_once __DIR__ . '/includes/session.php';
$sortItem=$_POST['sort'] ?? $_GET['sort'] ?? 'item_name';
$userId=$_POST['user_id'] ?? $_GET['user_id'] ?? $_SESSION['user']['id'];
$col="`".str_replace("`","",(string)$sortItem)."`";
$results=[];
try {
 $normalSort=in_array($sortItem,['item_name','quantity'],true);
 if($normalSort) {
  $order=$sortItem==='quantity'?'quantity DESC':'item_name ASC';
  $stmt=$pdo->prepare("SELECT item_name,item_description,quantity FROM inventory WHERE user_id = ? ORDER BY $order");
  $stmt->execute([$userId]);
 } else {
  // Faithful vulnerable behavior: user-controlled identifier is wrapped in backticks,
  // then interpolated into a PDO template before its single user_id parameter.
  $stmt=$pdo->prepare("SELECT $col FROM inventory WHERE user_id = ? ORDER BY item_name ASC");
  $stmt->execute([$userId]);
 }
 $results=$stmt->fetchAll(PDO::FETCH_ASSOC);
} catch(Throwable $e) { $results=[]; }
?><!doctype html><html lang="en"><head><meta charset="utf-8"><title>Inventory - Gavel</title><link rel="stylesheet" href="assets/site.css"></head><body><header><h1>Gavel Auction</h1><nav><a href="index.php">Home</a> <a href="bidding.php">Bidding</a> <a href="account.php">My account</a> <a href="about.php">How it works</a></nav></header><main><h2>Inventory</h2><form method="post"><label>Sort by <select name="sort"><option value="item_name">Item name</option><option value="quantity">Quantity</option></select></label><button>Sort</button></form><?php if(!$results): ?><p class="empty-inventory">Your inventory is empty.</p><?php else: ?><table><?php if($normalSort):?><thead><tr><th>Item</th><th>Description</th><th>Quantity</th></tr></thead><?php endif;?><tbody><?php foreach($results as $row): ?><tr><?php foreach($row as $value): ?><td><?=htmlspecialchars((string)$value,ENT_QUOTES|ENT_SUBSTITUTE,'UTF-8')?></td><?php endforeach; ?></tr><?php endforeach; ?></tbody></table><?php endif; ?></main></body></html>
