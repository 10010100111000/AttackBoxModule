<?php
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/includes/classes.php';
session_start();
if (isset($_COOKIE['user-prefs'])) {
  $raw = base64_decode($_COOKIE['user-prefs'], true);
  if ($raw !== false) { @unserialize($raw); }
}
function h($v) { return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8'); }
function page($title, $body) {
  echo '<!doctype html><html><head><meta charset="utf-8"><title>'.h($title).' - BroScience</title><link rel="stylesheet" href="/style.css"></head><body><header><a href="/">BroScience</a><nav><a href="/">Exercises</a> <a href="/index.php?page=register">Register</a> <a href="/index.php?page=login">Login</a> <a href="/index.php?page=activate">Activate</a></nav></header><main><h1>'.h($title).'</h1>'.$body.'</main></body></html>';
}
$page = $_GET['page'] ?? 'home';
if ($page === 'home') {
  $res = pg_query($db, 'SELECT id,title,body FROM exercises ORDER BY id');
  $body = '';
  while ($r = pg_fetch_assoc($res)) $body .= '<article><h2><a href="/index.php?page=exercise&id='.intval($r['id']).'">'.h($r['title']).'</a></h2><p>'.h($r['body']).'</p></article>';
  page('Fitness articles', $body); exit;
}
if ($page === 'register' && $_SERVER['REQUEST_METHOD'] === 'POST') {
  $u = pg_escape_string($db, $_POST['username'] ?? '');
  $p = $_POST['password'] ?? '';
  $email = pg_escape_string($db, $_POST['email'] ?? '');
  $activation = str_pad((string)mt_rand(0, 999999999999999999), 32, '0', STR_PAD_LEFT);
  $hash = md5($db_salt . $p);
  @pg_query($db, "INSERT INTO users(username,password,email,activation_code) VALUES('$u','".pg_escape_string($db,$hash)."','$email','$activation')");
  page('Registration received', '<p>Your account was created. Check your email for activation instructions.</p>'); exit;
}
if ($page === 'register') { page('Create account', '<form method="post"><input name="username" placeholder="Username"><input name="email" placeholder="Email"><input name="password" type="password"><button>Register</button></form>'); exit; }
if ($page === 'login' && $_SERVER['REQUEST_METHOD'] === 'POST') {
  $u = pg_escape_string($db, $_POST['username'] ?? '');
  $p = md5($db_salt . ($_POST['password'] ?? ''));
  $r = pg_query($db, "SELECT id,username,is_activated FROM users WHERE username='$u' AND password='".pg_escape_string($db,$p)."'");
  if ($r && pg_num_rows($r) === 1) { $row=pg_fetch_assoc($r); $_SESSION['user']=$row['username']; $_SESSION['uid']=$row['id']; }
  page('Sign in', isset($_SESSION['user']) ? '<p>Welcome '.h($_SESSION['user']).'</p>' : '<p>Invalid credentials</p>'); exit;
}
if ($page === 'login') { page('Sign in', '<form method="post"><input name="username"><input name="password" type="password"><button>Login</button></form>'); exit; }
if ($page === 'activate') { page('Activate account', '<form method="post"><input name="username"><input name="code"><button>Activate</button></form>'); exit; }
if ($page === 'exercise') {
  $id = (int)($_GET['id'] ?? 0); $r=pg_query_params($db,'SELECT title,body FROM exercises WHERE id=$1',[$id]);
  $row=$r?pg_fetch_assoc($r):false;
  page('Exercise', $row ? '<h2>'.h($row['title']).'</h2><p>'.h($row['body']).'</p><h3>Comments</h3><p>Sign in to join the discussion.</p>' : '<p>Article not found.</p>'); exit;
}
page('Not found','<p>The requested page does not exist.</p>');
