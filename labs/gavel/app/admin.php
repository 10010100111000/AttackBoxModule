<?php
require_once __DIR__ . '/includes/db.php';
require_once __DIR__ . '/includes/session.php';
if(($_SESSION['user']['role'] ?? '')!=='auctioneer'){header('Location: index.php');exit;}
$message='';
if($_SERVER['REQUEST_METHOD']==='POST'){
 $id=(int)($_POST['auction_id'] ?? 0); $rule=trim((string)($_POST['rule'] ?? '')); $msg=trim((string)($_POST['message'] ?? ''));
 if($id>0 && $rule!=='' && $msg!==''){ $stmt=$pdo->prepare('UPDATE auctions SET rule=?,message=? WHERE id=?'); $stmt->execute([$rule,$msg,$id]); $message='Rule and message updated successfully!'; }
}
$auctions=$pdo->query('SELECT id,item_name,rule,message FROM auctions ORDER BY id')->fetchAll();
?><!doctype html><html lang="en"><head><meta charset="utf-8"><title>Admin - Gavel</title><link rel="stylesheet" href="assets/site.css"></head><body><header><h1>Gavel Auction</h1><nav><a href="index.php">Home</a> <a href="bidding.php">Auctions</a> <a href="account.php">My account</a></nav></header><main><h2>Admin Panel</h2><p><?=htmlspecialchars($message)?></p><?php foreach($auctions as $a): ?><article><h3><?=htmlspecialchars($a['item_name'])?></h3><form method="post"><input type="hidden" name="auction_id" value="<?=(int)$a['id']?>"><label>PHP rule<textarea name="rule" rows="4"><?=htmlspecialchars($a['rule'])?></textarea></label><label>Message<input name="message" value="<?=htmlspecialchars($a['message'])?>"></label><button>Save rule</button></form></article><?php endforeach; ?></main></body></html>
