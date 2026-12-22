<?php
require_once __DIR__ . '/global.inc.php';

function permx_h(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function permx_config(): array
{
    global $_configuration;
    return isset($_configuration) && is_array($_configuration) ? $_configuration : [];
}

function permx_db(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) {
        return $pdo;
    }
    $config = permx_config();
    $dsn = 'mysql:host=127.0.0.1;port=3306;dbname=' . ($config['main_database'] ?? 'chamilo') . ';charset=utf8mb4';
    $pdo = new PDO(
        $dsn,
        (string) ($config['db_user'] ?? ''),
        (string) ($config['db_password'] ?? ''),
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        ]
    );
    return $pdo;
}

function permx_current_user(): ?array
{
    if (empty($_SESSION['user_id'])) {
        return null;
    }
    $statement = permx_db()->prepare('SELECT id, username, first_name, last_name, email, role FROM users WHERE id = ? AND status = 1');
    $statement->execute([(int) $_SESSION['user_id']]);
    $user = $statement->fetch();
    return $user ?: null;
}

function permx_setting(string $name, string $default = ''): string
{
    try {
        $statement = permx_db()->prepare('SELECT value FROM settings WHERE name = ?');
        $statement->execute([$name]);
        $value = $statement->fetchColumn();
        return $value === false ? $default : (string) $value;
    } catch (Throwable $error) {
        return $default;
    }
}

function permx_flash(string $type, string $message): void
{
    $_SESSION['flash_' . $type] = $message;
}

function permx_take_flash(string $type): ?string
{
    $key = 'flash_' . $type;
    if (!isset($_SESSION[$key])) {
        return null;
    }
    $message = (string) $_SESSION[$key];
    unset($_SESSION[$key]);
    return $message;
}

function portal_header(string $title, ?array $user): void
{
    $siteName = permx_setting('site_name', 'PermX Online Campus');
    $success = permx_take_flash('success');
    $error = permx_take_flash('error');
    ?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title><?= permx_h($title) ?> · <?= permx_h($siteName) ?></title>
  <link rel="icon" href="/assets/img/logo.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/css/portal.css">
  <script defer src="/assets/js/portal.js"></script>
</head>
<body>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="/index.php" aria-label="PermX Online Campus home">
        <span class="brand-mark">P</span>
        <span><strong>PermX</strong><small>Online Campus</small></span>
      </a>
      <nav class="site-nav" aria-label="Main navigation">
        <a href="/index.php">Home</a>
        <a href="/courses.php">Courses</a>
        <a href="/search.php">Search</a>
        <a href="/documentation/changelog.html">Help</a>
        <?php if ($user): ?>
          <span class="signed-in"><?= permx_h($user['first_name'] . ' ' . $user['last_name']) ?></span>
          <a class="button button-small" href="/logout.php">Sign out</a>
        <?php else: ?>
          <a class="button button-small" href="/index.php#login">Sign in</a>
        <?php endif; ?>
      </nav>
    </div>
  </header>
  <main>
    <?php if ($success): ?>
      <div class="wrap flash flash-success" role="status"><?= permx_h($success) ?></div>
    <?php endif; ?>
    <?php if ($error): ?>
      <div class="wrap flash flash-error" role="alert"><?= permx_h($error) ?></div>
    <?php endif; ?>
<?php
}

function portal_footer(): void
{
    $supportName = permx_setting('support_name', 'Davis Miller');
    $supportEmail = permx_setting('support_email', 'admin@permx.trytopwn.test');
    $version = permx_setting('platform_version', '1.11.24');
    ?>
  </main>
  <footer class="site-footer">
    <div class="wrap footer-inner">
      <div>
        <strong>PermX Online Campus</strong>
        <p>Practical online learning for technology and security professionals.</p>
      </div>
      <div>
        <strong>Campus administration</strong>
        <p><?= permx_h($supportName) ?> · <a href="mailto:<?= permx_h($supportEmail) ?>"><?= permx_h($supportEmail) ?></a></p>
      </div>
      <div class="footer-meta">
        <strong>Learning platform</strong>
        <p>Chamilo <?= permx_h($version) ?> · PermX LMS</p>
      </div>
    </div>
    <div class="wrap footer-bottom">© PermX Online Campus. This training portal stores account and course data locally.</div>
  </footer>
</body>
</html>
<?php
}
