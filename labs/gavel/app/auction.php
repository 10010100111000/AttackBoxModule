<?php
require_once __DIR__ . '/includes/db.php';
$id = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT);
$stmt = $pdo->prepare('SELECT id,item_name,item_description,current_price,highest_bidder,ends_at,status FROM auctions WHERE id=?');
$stmt->execute([$id ?: 0]);
$lot = $stmt->fetch();
if (!$lot) http_response_code(404);
$bids = [];
if ($lot) {
    $stmt = $pdo->prepare('SELECT b.amount,b.placed_at,u.username FROM bids b JOIN users u ON u.id=b.user_id WHERE b.auction_id=? ORDER BY b.id DESC LIMIT 12');
    $stmt->execute([(int)$lot['id']]);
    $bids = $stmt->fetchAll();
}
$live = $lot && $lot['status'] === 'active' && strtotime($lot['ends_at']) > time();
$balance = null;
if (isset($_SESSION['user'])) {
    $stmt = $pdo->prepare('SELECT money FROM users WHERE id=?');
    $stmt->execute([(int)$_SESSION['user']['id']]);
    $balance = (int)$stmt->fetchColumn();
}
function esc($value): string { return htmlspecialchars((string)$value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title><?=esc($lot['item_name'] ?? 'Lot not found')?> - Gavel</title><link rel="stylesheet" href="assets/site.css"></head><body>
<header><h1><a class="brand-link" href="index.php">Gavel Auction</a></h1><nav><a href="index.php">Home</a><a href="bidding.php">Browse auctions</a><a href="about.php">How it works</a><?php if(isset($_SESSION['user'])): ?><a href="inventory.php">Inventory</a><a href="account.php">My account</a><a href="logout.php">Logout</a><?php else: ?><a href="login.php">Login</a><a href="register.php">Register</a><?php endif; ?></nav></header>
<main><p><a href="bidding.php">← Back to live auctions</a></p>
<?php if (!$lot): ?>
<section class="empty-inventory"><h2>That lot could not be found.</h2><p>It may have been removed or the link may be incorrect.</p><a href="bidding.php">Browse auctions</a></section>
<?php else: ?>
<div class="lot-detail"><section><p class="lot-kicker">LOT #<?=(int)$lot['id']?> · <?=$live?'LIVE':'CLOSED'?></p><h2><?=esc($lot['item_name'])?></h2><p class="lot-description"><?=esc($lot['item_description'])?></p><dl class="lot-facts"><dt>Closes (UTC)</dt><dd><?=esc($lot['ends_at'])?></dd><dt>Leading bidder</dt><dd><?=esc($lot['highest_bidder'] ?: 'No bids yet')?></dd></dl>
<h3>Recent offers</h3>
<?php if (!$bids): ?><p>No bids have been placed on this lot yet.</p>
<?php else: ?><div class="table-scroll"><table><thead><tr><th>Bidder</th><th>Offer</th><th>Placed (UTC)</th></tr></thead><tbody><?php foreach($bids as $bid): ?><tr><td><?=esc($bid['username'])?></td><td><?=(int)$bid['amount']?> coins</td><td><?=esc($bid['placed_at'])?></td></tr><?php endforeach; ?></tbody></table></div><?php endif; ?>
</section><aside class="bid-sidebar"><p>Current price</p><p class="lot-price"><strong class="current-price"><?=(int)$lot['current_price']?></strong> coins</p>
<?php if($live && $balance!==null): ?><p>Your balance: <strong id="coin-balance"><?=$balance?></strong> coins</p>
<form class="bid-form" method="post" action="includes/bid_handler.php"><input type="hidden" name="auction_id" value="<?=(int)$lot['id']?>"><label>Bid amount<input type="number" name="bid_amount" min="<?=(int)$lot['current_price']+5?>" step="1" required></label><button type="submit">Place bid</button></form><p class="bid-result" role="status" aria-live="polite"></p><p class="lot-note">Offers must be at least five coins higher than the current bid. Each accepted bid extends the closing time by two minutes (anti-sniping protection). Refresh for updated history.</p>
<?php elseif($live): ?><p><a href="login.php">Sign in</a> to place an offer.</p>
<?php else: ?><p>This auction is no longer accepting bids.</p><?php endif; ?>
</aside></div>
<?php endif; ?></main>
<script>
document.querySelectorAll('.bid-form').forEach(form => {
 form.addEventListener('submit', async event => {
  event.preventDefault();
  const message=form.nextElementSibling, button=form.querySelector('button');
  button.disabled=true; message.classList.remove('error'); message.textContent='Submitting bid...';
  try {
   const response=await fetch(form.action,{method:'POST',body:new FormData(form),credentials:'same-origin',headers:{'Accept':'application/json'}});
   const result=await response.json();
   message.textContent=result.message||(result.success?'Bid accepted.':'Bid rejected.');
   message.classList.toggle('error',!result.success);
   if(result.success){
    const price=document.querySelector('.current-price');
    if(price) price.textContent=String(result.current_price);
    form.querySelector('[name="bid_amount"]').min=String(Number(result.current_price)+5);
    const balance=document.getElementById('coin-balance');
    if(balance) balance.textContent=String(result.balance);
   }
  }catch(_){message.textContent='Could not place this bid. Try again.';message.classList.add('error');}
  finally{button.disabled=false;}
 });
});
</script></body></html>
