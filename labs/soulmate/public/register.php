<?php
declare(strict_types=1);
require_once __DIR__ . '/../src/bootstrap.php';

if (current_user() !== null) {
    header('Location: /profile.php');
    exit;
}

$errors = [];
$username = '';
$name = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!csrf_valid()) {
        $errors[] = 'Your form session expired. Please try again.';
    }
    $username = trim((string) ($_POST['username'] ?? ''));
    $name = trim((string) ($_POST['name'] ?? ''));
    $password = (string) ($_POST['password'] ?? '');
    if (!preg_match('/^[A-Za-z0-9_.-]{3,24}$/', $username)) {
        $errors[] = 'Choose a username between 3 and 24 characters using letters, numbers, dots, dashes or underscores.';
    }
    if (strlen($password) < 12) {
        $errors[] = 'Use a password with at least 12 characters.';
    }
    if (strlen($name) > 60) {
        $errors[] = 'Your display name must be 60 characters or fewer.';
    }

    if ($errors === []) {
        try {
            $statement = db()->prepare(
                'INSERT INTO users (username, password, name) VALUES (:username, :password, :name)'
            );
            $statement->execute([
                ':username' => $username,
                ':password' => password_hash($password, PASSWORD_BCRYPT),
                ':name' => $name !== '' ? $name : $username,
            ]);
            session_regenerate_id(true);
            $_SESSION['user_id'] = (int) db()->lastInsertId();
            flash('Your profile is ready. Add a little more about yourself.', 'success');
            header('Location: /profile.php');
            exit;
        } catch (PDOException $exception) {
            if (str_contains(strtolower($exception->getMessage()), 'unique')) {
                $errors[] = 'That username is already taken.';
            } else {
                throw $exception;
            }
        }
    }
}

render_header('Create account');
?>
<section class="form-layout">
    <div class="form-intro"><p class="eyebrow">A fresh start</p><h1>Make room for a good connection.</h1><p>Your profile is yours. Share only what you feel comfortable sharing.</p><div class="form-decoration">♡</div></div>
    <form class="form-card" method="post" action="/register.php">
        <h2>Create your account</h2><p class="form-subtitle">It only takes a moment to get started.</p>
        <?php foreach ($errors as $error): ?><div class="field-error"><?= h($error) ?></div><?php endforeach; ?>
        <input type="hidden" name="csrf_token" value="<?= h(csrf_token()) ?>">
        <label>Username<input name="username" autocomplete="username" required minlength="3" maxlength="24" value="<?= h($username) ?>"></label>
        <label>Display name<input name="name" autocomplete="name" maxlength="60" value="<?= h($name) ?>"></label>
        <label>Password<input type="password" name="password" autocomplete="new-password" required minlength="12"></label>
        <p class="field-help">Use at least 12 characters.</p>
        <button class="button button-primary button-wide" type="submit">Create account</button>
        <p class="form-footnote">Already a member? <a href="/login.php">Sign in</a>.</p>
    </form>
</section>
<?php render_footer(); ?>
