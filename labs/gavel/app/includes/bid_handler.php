<?php
require_once __DIR__ . '/config.php'; require_once __DIR__ . '/db.php';
header('Content-Type: application/json');
if(!isset($_SESSION['user'])){http_response_code(401);echo json_encode(['success'=>false,'message'=>'You must be logged in.']);exit;}
$auctionId=(int)($_POST['auction_id'] ?? 0); $bidAmount=(int)($_POST['bid_amount'] ?? 0);
$userId=(int)($_SESSION['user']['id'] ?? 0); $username=(string)($_SESSION['user']['username'] ?? '');
$stmt=$pdo->prepare('SELECT * FROM auctions WHERE id=?'); $stmt->execute([$auctionId]); $auction=$stmt->fetch();
if(!$auction || $auction['status']!=='active' || strtotime($auction['ends_at'])<=time()){echo json_encode(['success'=>false,'message'=>'Auction has ended.']);exit;}
if($bidAmount<=0){echo json_encode(['success'=>false,'message'=>'Invalid bid.']);exit;}
$stmt=$pdo->prepare('SELECT money FROM users WHERE id=?');$stmt->execute([$userId]);$user=$stmt->fetch();
if(!$user || $user['money']<$bidAmount){echo json_encode(['success'=>false,'message'=>'Insufficient funds.']);exit;}
$current_bid=$bidAmount; $previous_bid=(int)$auction['current_price']; $bidder=$username;
$rule=(string)$auction['rule']; $ruleMessage=(string)$auction['message']; $allowed=false;
try {
 if(function_exists('ruleCheck')){runkit_function_remove('ruleCheck');}
 runkit_function_add('ruleCheck','$current_bid, $previous_bid, $bidder',$rule);
 error_log('Rule: '.$rule); $allowed=ruleCheck($current_bid,$previous_bid,$bidder);
} catch(Throwable $e){error_log('Rule error: '.$e->getMessage());$allowed=false;}
if(!$allowed){echo json_encode(['success'=>false,'message'=>$ruleMessage]);exit;}
$pdo->beginTransaction();
try {
 $stmt=$pdo->prepare('UPDATE auctions SET current_price=?,highest_bidder=?,ends_at=? WHERE id=?');
 $stmt->execute([$bidAmount,$username,date('Y-m-d H:i:s',time()+120),$auctionId]);
 $stmt=$pdo->prepare('UPDATE users SET money=money-? WHERE id=?');$stmt->execute([$bidAmount,$userId]);
 $stmt=$pdo->prepare('INSERT INTO bids (auction_id,user_id,amount) VALUES (?,?,?)');$stmt->execute([$auctionId,$userId,$bidAmount]);$pdo->commit();
} catch(Throwable $e){$pdo->rollBack();echo json_encode(['success'=>false,'message'=>'Transaction failed.']);exit;}
echo json_encode(['success'=>true,'message'=>'Bid placed successfully!','current_price'=>$bidAmount,'balance'=>(int)$user['money']-$bidAmount]);
