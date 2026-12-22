<?php
session_start();
if(!empty($_SESSION['logged_in'])){header('Location: upload.php');exit;}
$errorMessage='';
if($_SERVER['REQUEST_METHOD']==='POST'){
 require_once __DIR__.'/db.php5';
 $username=isset($_POST['username'])?$_POST['username']:'';
 $password=isset($_POST['password'])?$_POST['password']:'';
 try {
  $database=Database::connect();
  $query="SELECT * FROM login WHERE username = '".$username."' AND password = '".$password."'";
  $statement=$database->query($query);
  $user=$statement?$statement->fetch(PDO::FETCH_ASSOC):false;
  if($user){$_SESSION['logged_in']=true;$_SESSION['username']=$user['username'];header('Location: upload.php');exit;}
  $errorMessage='The username or password was not recognised.';
 } catch(PDOException $e){$errorMessage='The archive is temporarily unavailable.';}
}
?><!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Magic — Sign in</title><link rel="stylesheet" href="assets/css/main.css"><link rel="stylesheet" href="assets/css/magic.css"></head><body><div id="wrapper"><header id="header"><div class="inner"><a href="index.php" class="logo">MAGIC</a><nav><ul><li><a href="index.php">Gallery</a></li></ul></nav></div></header><main id="main"><div class="inner"><header class="major"><p class="eyebrow">MEMBERS AREA</p><h1>Sign in</h1><p>Only archive members can add photographs.</p></header><section class="form-panel"><?php if($errorMessage!==''): ?><p class="notice error"><?=htmlspecialchars($errorMessage,ENT_QUOTES,'UTF-8')?></p><?php endif; ?><form method="post"><div class="fields"><div class="field"><label for="username">Username</label><input id="username" name="username" autocomplete="username" required></div><div class="field"><label for="password">Password</label><input id="password" type="password" name="password" autocomplete="current-password" required></div></div><ul class="actions"><li><button class="primary" type="submit">Sign in</button></li><li><a class="button" href="index.php">Back to gallery</a></li></ul></form></section></div></main></div></body></html>