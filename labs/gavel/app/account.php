<?php
require_once __DIR__ . '/includes/db.php';
require_once __DIR__ . '/includes/session.php';
$id = (int)$_SESSION['user']['id'];
$stmt = $pdo->prepare('SELECT username,money,created_at FROM users WHERE id=?');
$stmt->execute([$id]);
$user = $stmt->fetch();
if (!$user) { unset($_SESSION['user']); header('Location: login.php'); exit; }
$stmt = $pdo->prepare('SELECT b.amount,b.placed_at,a.id AS auction_id,a.item_name,a.current_price,a.highest_bidder FROM bids b JOIN auctions a ON a.id=b.auction_id WHERE b.user_id=? ORDER BY b.id DESC LIMIT 30');
$stmt->execute([$id]);
$bids = $stmt->fetchAll();
function esc($value): string { return htmlspecialchars((string)$value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>My account - Gavel</title><link rel="stylesheet" href="assets/site.css"></head><body>
<header><h1><a class="brand-link" href="index.php">Gavel Auction</a></h1><nav><a href="index.php">Home</a><a href="bidding.php">Browse auctions</a><a href="inventory.php">Inventory</a><a href="about.php">How it works</a><a href="logout.php">Logout</a></nav></header>
<main><p class="lot-kicker">MY ACCOUNT</p><h2>Welcome back, <?=esc($user['username'])?></h2><div class="account-stats"><article><small>Available balance</small><strong><?=(int)$user['money']?> coins</strong></article><article><small>Recent offers</small><strong><?=count($bids)?></strong></article><article><small>Member since</small><strong><?=esc(substr($user['created_at'],0,10))?></strong></article></div>
<h3>Your bidding activity</h3>
<?php if(!$bids): ?><p class="empty-inventory">You haven't placed a bid yet. <a href="bidding.php">Explore available lots</a>.</p>
<?php else: ?><div class="table-scroll"><table><thead><tr><th>Lot</th><th>Your offer</th><th>Current price</th><th>Position</th><th>Placed (UTC)</th></tr></thead><tbody><?php foreach($bids as $b): ?><tr><td><a href="auction.php?id=<?=(int)$b['auction_id']?>"><?=esc($b['item_name'])?></a></td><td><?=(int)$b['amount']?> coins</td><td><?=(int)$b['current_price']?> coins</td><td><?=esc($b['highest_bidder']===$user['username']?'Leading':'Outbid')?></td><td><?=esc($b['placed_at'])?></td></tr><?php endforeach; ?></tbody></table></div><?php endif; ?>
<p><a href="inventory.php">View your inventory</a> · <a href="bidding.php">Find more auctions</a></p>
</main></body></html>
