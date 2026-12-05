<?php
declare(strict_types=1);
require_once __DIR__ . '/../src/bootstrap.php';

if (current_user() !== null) {
    header('Location: /profile.php');
    exit;
}

$error = '';
$username = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim((string) ($_POST['username'] ?? ''));
    $password = (string) ($_POST['password'] ?? '');
    if (!csrf_valid()) {
        $error = 'Your form session expired. Please try again.';
    } else {
        $statement = db()->prepare('SELECT id, password FROM users WHERE username = :username LIMIT 1');
        $statement->execute([':username' => $username]);
        $record = $statement->fetch();
        if ($record && password_verify($password, (string) $record['password'])) {
            session_regenerate_id(true);
            $_SESSION['user_id'] = (int) $record['id'];
            db()->prepare('UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = :id')
                ->execute([':id' => (int) $record['id']]);
            flash('Welcome back.', 'success');
            header('Location: /profile.php');
            exit;
        }
        $error = 'The username or password was not recognised.';
    }
}

render_header('Sign in');
?>
<section class="form-layout">
    <div class="form-intro"><p class="eyebrow">Welcome back</p><h1>Good to see you again.</h1><p>Pick up where you left off and keep the conversation going.</p><div class="form-decoration">✦</div></div>
    <form class="form-card" method="post" action="/login.php">
        <h2>Sign in</h2><p class="form-subtitle">Enter your account details below.</p>
        <?php if ($error !== ''): ?><div class="field-error"><?= h($error) ?></div><?php endif; ?>
        <input type="hidden" name="csrf_token" value="<?= h(csrf_token()) ?>">
        <label>Username<input name="username" autocomplete="username" required value="<?= h($username) ?>"></label>
        <label>Password<input type="password" name="password" autocomplete="current-password" required></label>
        <button class="button button-primary button-wide" type="submit">Sign in</button>
        <p class="form-footnote">New here? <a href="/register.php">Create an account</a>.</p>
    </form>
</section>
<?php render_footer(); ?>
