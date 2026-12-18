<?php
declare(strict_types=1);
require __DIR__ . '/config.php';

function h(string $value): string { return htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }
function redirect_to(string $path): never { header('Location: ' . $path, true, 303); exit; }

$error = '';
$notice = '';
$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
if ($path === '/set/role/admin') {
    require __DIR__ . '/set_role_admin.php';
    exit;
}
if ($path === '/api') {
    require __DIR__ . '/api.php';
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = (string)($_POST['action'] ?? '');
    if ($action === 'register') {
        $username = trim((string)($_POST['username'] ?? ''));
        $password = (string)($_POST['password'] ?? '');
        $display = trim((string)($_POST['display_name'] ?? $username));
        if (!preg_match('/^[a-zA-Z0-9_.-]{3,32}$/', $username) || strlen($password) < 10) {
            $error = 'Choose a 3–32 character username and a password of at least 10 characters.';
        } else {
            try {
                $hash = password_hash($password, PASSWORD_DEFAULT);
                $stmt = collect_db()->prepare('INSERT INTO users (username,password_hash,display_name) VALUES (?,?,?)');
                $stmt->bind_param('sss', $username, $hash, $display);
                $stmt->execute();
                $notice = 'Account created. You can now sign in.';
            } catch (mysqli_sql_exception $e) {
                $error = $e->getCode() === 1062 ? 'That username is already registered.' : 'The account could not be created.';
            }
        }
    } elseif ($action === 'login') {
        $username = trim((string)($_POST['username'] ?? ''));
        $password = (string)($_POST['password'] ?? '');
        $stmt = collect_db()->prepare('SELECT id,username,password_hash,role FROM users WHERE username=? LIMIT 1');
        $stmt->bind_param('s', $username);
        $stmt->execute();
        $user = $stmt->get_result()->fetch_assoc();
        if ($user && password_verify($password, $user['password_hash'])) {
            session_regenerate_id(true);
            $_SESSION['user_id'] = (int)$user['id'];
            $_SESSION['username'] = $user['username'];
            $_SESSION['role'] = $user['role'];
            redirect_to('/home');
        }
        $error = 'The username or password was not accepted.';
    } elseif ($action === 'contact') {
        $name = trim((string)($_POST['name'] ?? ''));
        $email = trim((string)($_POST['email'] ?? ''));
        $message = trim((string)($_POST['message'] ?? ''));
        if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || $message === '') {
            $error = 'Please complete all contact fields.';
        } else {
            $stmt = collect_db()->prepare('INSERT INTO contact_messages (name,email,message) VALUES (?,?,?)');
            $stmt->bind_param('sss', $name, $email, $message);
            $stmt->execute();
            $notice = 'Your message has been recorded.';
        }
    }
}
if ($path === '/logout') {
    $_SESSION = [];
    session_destroy();
    redirect_to('/');
}

$user = null;
if (!empty($_SESSION['user_id'])) {
    $user = ['id' => (int)$_SESSION['user_id'], 'username' => (string)$_SESSION['username'], 'role' => (string)($_SESSION['role'] ?? 'user')];
}
$page = (string)($_GET['page'] ?? 'home');
$allowedPages = ['home', 'about', 'services', 'contact', 'dashboard', 'admin', 'account'];
if (!in_array($page, $allowedPages, true)) $page = 'not-found';

?><!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Collect — API Integration Platform</title><link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<header class="topbar"><a class="brand" href="/"><span class="brand-mark">C</span><span>collect<span class="brand-dot">.</span><small>API INTEGRATION PLATFORM</small></span></a>
<nav><a href="/?page=about">About</a><a href="/?page=services">Services</a><a href="/?page=contact">Contact</a><?php if ($user): ?><a href="/home">Dashboard</a><?php if ($user["role"] === "admin"): ?><a href="/admin">Admin</a><?php endif; ?><?php endif; ?></nav>
<div class="account"><?php if ($user): ?><span><?=h($user['username'])?></span><a class="button button-small" href="/logout">Sign out</a><?php else: ?><a href="/login">Sign in</a><a href="/register">Register</a><?php endif; ?></div></header>
<main class="container">
<?php if ($error !== ''): ?><div class="notice notice-error"><?=h($error)?></div><?php endif; ?>
<?php if ($notice !== ''): ?><div class="notice"><?=h($notice)?></div><?php endif; ?>
<?php if ($page === 'home'): ?>
<section class="hero"><div><p class="eyebrow">CONNECTED WORKFLOWS / API MANAGEMENT</p><h1>Make every integration<br><em>work together.</em></h1><p class="lead">Collect brings internal services, account workflows and API integrations into one workspace.</p><div class="actions"><a class="button" href="/?page=services">Explore services</a><a class="text-link" href="/?page=about">How it works →</a></div></div><div class="hero-panel"><div class="panel-top"><span class="dot"></span> Integration health <strong>Operational</strong></div><div class="metric-grid"><div><small>Connected services</small><b>12</b></div><div><small>API requests today</small><b>8,421</b></div><div><small>Active workspaces</small><b>04</b></div><div><small>Uptime</small><b>99.98%</b></div></div><div class="activity"><span>Latest activity</span><b>Production API · token refreshed</b><small>Today, 09:42 UTC</small></div></div></section>
<section class="section"><div><p class="eyebrow">PLATFORM OVERVIEW</p><h2>One place to manage<br>your connected services.</h2></div><div class="feature-grid"><article><span>01</span><h3>API workspace</h3><p>Review endpoints, integrations and request history across internal services.</p></article><article><span>02</span><h3>Account workflows</h3><p>Manage team access and keep service identities connected to their owners.</p></article><article><span>03</span><h3>Operational insight</h3><p>Track deployment references and integration status from a shared dashboard.</p></article></div></section>
<?php elseif ($page === 'about'): ?>
<section class="page-head"><p class="eyebrow">ABOUT COLLECT</p><h1>Built for teams<br><em>that connect systems.</em></h1><p class="lead">Collect is an internal integration workspace for teams that need a clear view of services, ownership and operational changes.</p></section>
<section class="section"><h2>How we work</h2><div class="feature-grid"><article><h3>Traceable changes</h3><p>Every integration change is associated with an account and an audit record.</p></article><article><h3>Clear ownership</h3><p>Service owners can review their connected applications and release references.</p></article><article><h3>Reliable access</h3><p>Authentication and role assignments protect administrative workflows.</p></article></div></section>
<?php elseif ($page === 'services'): ?>
<section class="page-head"><p class="eyebrow">OUR SERVICES</p><h1>Integration services<br><em>for production teams.</em></h1></section><div class="feature-grid"><article><span>API</span><h3>API Management</h3><p>Register, inspect and manage internal API clients.</p></article><article><span>IAM</span><h3>Identity Services</h3><p>Connect user identities with service permissions.</p></article><article><span>OPS</span><h3>Release Operations</h3><p>Keep deployment references and integration status together.</p></article></div>
<?php elseif ($page === 'contact'): ?>
<section class="page-head"><p class="eyebrow">CONTACT</p><h1>Talk to the<br><em>integration team.</em></h1><p class="lead">For support, email <a href="mailto:support@collect.trytopwn.test">support@collect.trytopwn.test</a>.</p></section><form class="form-card" method="post"><input type="hidden" name="action" value="contact"><label>Name<input name="name" required></label><label>Email<input name="email" type="email" required></label><label>Message<textarea name="message" rows="5" required></textarea></label><button class="button">Send message</button></form>
<?php elseif ($page === 'dashboard' && $user): ?>
<section class="page-head"><p class="eyebrow">ACCOUNT WORKSPACE</p><h1>Welcome back,<br><em><?=h($user['username'])?>.</em></h1><p class="lead">Your account is active with the <?=h($user['role'])?> role.</p></section><div class="feature-grid"><article><h3>Account profile</h3><p>Username: <?=h($user['username'])?></p><p>Role: <?=h($user['role'])?></p></article><article><h3>Connected services</h3><p>API workspace and release operations are available to authorized users.</p></article><article><h3>Need help?</h3><p>Contact the integration team for access or service questions.</p><a href="/?page=contact">Open contact form →</a></article></div>
<?php elseif ($page === 'admin' && $user && $user['role'] === 'admin'): ?>
<section class="page-head"><p class="eyebrow">ADMINISTRATION</p><h1>API integration<br><em>management.</em></h1><p class="lead">Review API requests and manage integration workflows.</p></section>
<div class="admin-grid"><article class="form-card"><h2>Manage API</h2><form method="post" action="/api"><label>XML request<textarea name="manage_api" rows="10" placeholder="Paste an API request document"></textarea></label><button class="button">Submit request</button></form></article><article class="form-card"><h2>API documentation</h2><p>POST /api accepts an XML request containing a method, URI and optional user fields.</p><p>Available operations include account registration, authentication and message management.</p><a href="http://developers.collect.trytopwn.test/" rel="noreferrer">Developer portal →</a></article></div>
<?php elseif ($page === 'admin' && $user && $user['role'] !== 'admin'): ?>
<section class="page-head"><p class="eyebrow">ACCESS RESTRICTED</p><h1>Administrator access<br><em>is required.</em></h1><p class="lead">Your account is signed in, but it does not have permission to manage API integrations.</p><a href="/home">Return to dashboard →</a></section>
<?php elseif ($page === 'not-found'): ?>
<section class="page-head"><p class="eyebrow">NOT FOUND</p><h1>This page is<br><em>not available.</em></h1><a href="/">Return home →</a></section>
<?php else: ?>
<section class="page-head"><p class="eyebrow">MEMBER ACCESS</p><h1>Sign in to<br><em>your workspace.</em></h1></section>
<div class="auth-grid" id="account"><form class="form-card" method="post"><h2>Sign in</h2><input type="hidden" name="action" value="login"><label>Username<input name="username" autocomplete="username" required></label><label>Password<input name="password" type="password" autocomplete="current-password" required></label><button class="button">Sign in</button></form><form class="form-card" method="post"><h2>Create account</h2><input type="hidden" name="action" value="register"><label>Display name<input name="display_name"></label><label>Username<input name="username" required></label><label>Password<input name="password" type="password" minlength="10" required></label><button class="button button-secondary">Create account</button></form></div>
<?php endif; ?>
</main><footer><span>© 2022 Collect Integration Services</span><span>API · Identity · Operations</span></footer>
</body></html>
