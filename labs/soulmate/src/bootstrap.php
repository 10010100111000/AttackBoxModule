<?php
declare(strict_types=1);

const SOULMATE_ROOT = '/var/www/soulmate.htb';
const SOULMATE_DB = SOULMATE_ROOT . '/data/soulmate.db';

if (session_status() !== PHP_SESSION_ACTIVE) {
    session_name('PHPSESSID');
    session_set_cookie_params([
        'lifetime' => 0,
        'path' => '/',
        'secure' => false,
        'httponly' => true,
        'samesite' => 'Lax',
    ]);
    session_start();
}

function db(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) {
        return $pdo;
    }
    $pdo = new PDO('sqlite:' . SOULMATE_DB, null, null, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
    ]);
    $pdo->exec('PRAGMA foreign_keys = ON');
    return $pdo;
}

function h(?string $value): string
{
    return htmlspecialchars($value ?? '', ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function csrf_token(): string
{
    if (!isset($_SESSION['csrf_token'])) {
        $_SESSION['csrf_token'] = bin2hex(random_bytes(32));
    }
    return (string) $_SESSION['csrf_token'];
}

function csrf_valid(): bool
{
    $sent = $_POST['csrf_token'] ?? '';
    return is_string($sent)
        && isset($_SESSION['csrf_token'])
        && hash_equals((string) $_SESSION['csrf_token'], $sent);
}

function current_user(): ?array
{
    $id = $_SESSION['user_id'] ?? null;
    if (!is_int($id) && !ctype_digit((string) $id)) {
        return null;
    }
    $statement = db()->prepare(
        'SELECT id, username, is_admin, name, bio, interests, phone, profile_pic, last_login, created_at
         FROM users WHERE id = :id LIMIT 1'
    );
    $statement->execute([':id' => (int) $id]);
    $user = $statement->fetch();
    return $user ?: null;
}

function require_login(): array
{
    $user = current_user();
    if ($user === null) {
        header('Location: /login');
        exit;
    }
    return $user;
}

function flash(string $message, string $kind = 'info'): void
{
    $_SESSION['flash'] = ['message' => $message, 'kind' => $kind];
}

function consume_flash(): ?array
{
    $message = $_SESSION['flash'] ?? null;
    unset($_SESSION['flash']);
    return is_array($message) ? $message : null;
}

function render_header(string $title): void
{
    $user = current_user();
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8">';
    echo '<meta name="viewport" content="width=device-width, initial-scale=1">';
    echo '<title>' . h($title) . ' · Soulmate</title>';
    echo '<link rel="stylesheet" href="/assets/style.css"></head><body>';
    echo '<header class="site-header"><a class="brand" href="/"><span class="brand-mark">S</span><span>Soulmate</span></a>';
    echo '<nav aria-label="Main navigation"><a href="/">Discover</a>';
    if ($user !== null) {
        echo '<a href="/dashboard.php">Dashboard</a><a href="/profile.php">My profile</a>';
        echo '<form class="nav-form" method="post" action="/logout.php"><input type="hidden" name="csrf_token" value="' . h(csrf_token()) . '"><button class="nav-link" type="submit">Sign out</button></form>';
    } else {
        echo '<a href="/login">Sign in</a><a class="nav-cta" href="/register.php">Create account</a>';
    }
    echo '</nav></header><main class="page-shell">';
    $notice = consume_flash();
    if ($notice !== null) {
        echo '<div class="notice notice-' . h((string) ($notice['kind'] ?? 'info')) . '">' . h((string) ($notice['message'] ?? '')) . '</div>';
    }
}

function render_footer(): void
{
    echo '</main><footer class="site-footer"><span>Good conversations start somewhere.</span><span><a href="mailto:hello@soulmate.trytopwn.test">hello@soulmate.trytopwn.test</a> · Soulmate community</span></footer></body></html>';
}
