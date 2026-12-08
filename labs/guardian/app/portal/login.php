<?php
declare(strict_types=1);
require_once __DIR__ . '/includes/auth.php';
require_once __DIR__ . '/includes/layout.php';
require_once __DIR__ . '/config/db.php';
if (isAuthenticated()) redirectToDashboard();
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim((string) ($_POST['username'] ?? ''));
    $password = (string) ($_POST['password'] ?? '');
    $stmt = $pdo->prepare("SELECT user_id, username, password_hash, full_name, user_role, status FROM users WHERE username = ? LIMIT 1");
    $stmt->execute([$username]);
    $user = $stmt->fetch();
    $config = require __DIR__ . '/config/config.php';
    $candidate = hash('sha256', $password . $config['salt']);
    if ($user && $user['status'] === 'active' && hash_equals($user['password_hash'], $candidate)) {
        session_regenerate_id(true);
        $_SESSION['user_id'] = (int) $user['user_id'];
        $_SESSION['username'] = $user['username'];
        $_SESSION['full_name'] = $user['full_name'];
        $_SESSION['user_role'] = $user['user_role'];
        redirectToDashboard();
    }
    $error = 'The supplied ID or password could not be verified.';
}
renderHeader('Student Portal Login');
?>
<section class="auth-grid">
  <div class="panel auth-panel">
    <p class="eyebrow">GUARDIAN UNIVERSITY</p><h1>Student Portal</h1>
    <p class="muted">Sign in to view courses, assignments, grades and campus services.</p>
    <?php if ($error !== ''): ?><?php notice($error, 'error'); ?><?php endif; ?>
    <form method="post" action="/login.php">
      <label>University ID or username<input name="username" autocomplete="username" required></label>
      <label>Password<input type="password" name="password" autocomplete="current-password" required></label>
      <button type="submit">Sign in</button>
    </form>
    <div class="auth-links"><a href="/forgot.php">Forgot password?</a><a href="/help.php">Student guide</a></div>
  </div>
  <aside class="panel side-panel"><h2>Welcome to Guardian</h2><p>Access your academic information and communicate with teaching staff from one place.</p>
    <ul><li>Course registration and schedules</li><li>Assignment submissions</li><li>Grades and lecturer feedback</li><li>Student support and announcements</li></ul>
    <p class="muted">For account assistance contact support@guardian.trytopwn.test.</p>
  </aside>
</section>
<?php renderFooter(); ?>
