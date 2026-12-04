<?php
require_once __DIR__ . '/includes/db.php';
$auctions=$pdo->query("SELECT id,item_name,item_description,current_price,ends_at FROM auctions WHERE status='active' AND ends_at > UTC_TIMESTAMP() ORDER BY id")->fetchAll();
$balance=null;
if(isset($_SESSION['user'])){ $stmt=$pdo->prepare('SELECT money FROM users WHERE id=?'); $stmt->execute([(int)$_SESSION['user']['id']]); $balance=(int)$stmt->fetchColumn(); }
?><!doctype html><html lang="en"><head><meta charset="utf-8"><title>Bidding - Gavel</title><link rel="stylesheet" href="assets/site.css"></head><body><header><h1>Gavel Auction</h1><nav><a href="index.php">Home</a> <a href="inventory.php">Inventory</a> <a href="account.php">My account</a> <a href="about.php">How it works</a></nav></header><main><h2>Open bidding</h2><?php if($balance!==null):?><p>Your balance: <strong id="coin-balance"><?= $balance ?></strong> coins</p><?php endif;?><?php foreach($auctions as $a): ?><article><h3><a href="auction.php?id=<?=(int)$a['id']?>"><?=htmlspecialchars($a['item_name'])?></a></h3><p><?=htmlspecialchars($a['item_description'])?></p><p><a href="auction.php?id=<?=(int)$a['id']?>">Details and bid history</a></p><p>Current price: <strong class="current-price"><?=(int)$a['current_price']?></strong></p><?php if(isset($_SESSION['user'])): ?><form class="bid-form" method="post" action="includes/bid_handler.php"><input type="hidden" name="auction_id" value="<?=(int)$a['id']?>"><label>Bid amount <input type="number" name="bid_amount" min="<?=(int)$a['current_price']+5?>" required></label><button type="submit">Place bid</button></form><p class="bid-result" role="status" aria-live="polite"></p><?php else: ?><a href="login.php">Login to bid</a><?php endif; ?></article><?php endforeach; ?></main><script>
document.querySelectorAll('.bid-form').forEach(form => {
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const message = form.nextElementSibling;
    const button = form.querySelector('button');
    button.disabled = true;
    message.textContent = 'Submitting bid...';
    try {
      const response = await fetch(form.action, {
        method: 'POST', body: new FormData(form),
        credentials: 'same-origin', headers: { 'Accept': 'application/json' }
      });
      const result = await response.json();
      message.textContent = result.message || (result.success ? 'Bid accepted' : 'Bid rejected');
      message.classList.toggle('error', !result.success);
      if (result.success) {
        const amount = Number(form.querySelector('[name="bid_amount"]').value);
        form.closest('article').querySelector('.current-price').textContent = amount;
        form.querySelector('[name="bid_amount"]').min = amount + 5;
        const balance = document.getElementById('coin-balance');
        if (balance) balance.textContent = Math.max(0, Number(balance.textContent) - amount);
      }
    } catch (_) {
      message.textContent = 'Could not complete the bid. Refresh and try again.';
      message.classList.add('error');
    } finally {
      button.disabled = false;
    }
  });
});
</script></body></html>
