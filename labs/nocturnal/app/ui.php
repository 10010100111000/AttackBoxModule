<?php
declare(strict_types=1);
require_once __DIR__ . '/bootstrap.php';

/* Shared layout for the actual file-sharing workflows. No simulated API. */
function site_head(string $title, ?array $user = null, string $active = 'home'): void {
    $titleText = h($title);
    $username = $user ? h((string)$user['username']) : '';
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="description" content="Nocturnal team document sharing">
  <title><?= $titleText ?> · Nocturnal</title>
  <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<header class="site-header">
  <div class="container header-inner">
    <a class="site-brand" href="/"><span class="brand-icon">N</span><span>Nocturnal<span class="brand-caption"> / DOCUMENTS</span></span></a>
    <nav class="nav-links" aria-label="Site navigation">
      <a href="/" <?= $active === 'home' ? 'aria-current="page"' : '' ?>>Home</a>
      <a href="/about.php" <?= $active === 'about' ? 'aria-current="page"' : '' ?>>About</a>
      <?php if ($user): ?>
      <a href="/upload.php" <?= $active === 'files' ? 'aria-current="page"' : '' ?>>My files</a>
      <?php if ($user['role'] === 'admin'): ?><a href="/admin.php" <?= $active === 'admin' ? 'aria-current="page"' : '' ?>>Administration</a><?php endif; ?>
      <a href="/logout.php">Sign out</a>
      <?php else: ?>
      <a href="/login.php" <?= $active === 'login' ? 'aria-current="page"' : '' ?>>Sign in</a>
      <a class="nav-register" href="/register.php" <?= $active === 'register' ? 'aria-current="page"' : '' ?>>Create account</a>
      <?php endif; ?>
    </nav>
  </div>
</header>
<?php if ($user): ?><div class="member-banner"><div class="container">Workspace: <strong><?= $username ?></strong><span class="member-status">Private document area</span></div></div><?php endif; ?>
<main class="container content">
<?php
}

function site_foot(): void {
?>
</main>
<footer class="site-footer"><div class="container"><strong>Nocturnal</strong><span>Simple document sharing for our team</span></div></footer>
</body>
</html>
<?php
}
