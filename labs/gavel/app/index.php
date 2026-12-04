<?php
require_once __DIR__ . '/includes/db.php';
$auctions = $pdo->query("SELECT id,item_name,item_description,current_price,ends_at FROM auctions WHERE status='active' AND ends_at > UTC_TIMESTAMP() ORDER BY id")->fetchAll();
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Gavel Auction</title><link rel="stylesheet" href="assets/site.css"></head><body>
<header><h1>Gavel Auction</h1><nav><a href="index.php">Home</a> <a href="bidding.php">Bidding</a> <a href="about.php">How it works</a>
<?php if (isset($_SESSION['user'])): ?><a href="inventory.php">Inventory</a> <a href="account.php">My account</a> <a href="logout.php">Logout</a><?php else: ?><a href="login.php">Login</a> <a href="register.php">Register</a><?php endif; ?>
<?php if (($_SESSION['user']['role'] ?? '') === 'auctioneer'): ?> <a href="admin.php">Admin Panel</a><?php endif; ?></nav></header>
<main><h2>Live auctions</h2><?php foreach ($auctions as $a): ?><article><h3><?=htmlspecialchars($a['item_name'])?></h3><p><?=htmlspecialchars($a['item_description'])?></p><p>Current bid: <?=(int)$a['current_price']?> coins</p><a href="auction.php?id=<?=(int)$a['id']?>">View auction</a></article><?php endforeach; ?></main></body></html>
