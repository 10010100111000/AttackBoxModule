<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
require_once __DIR__ . '/../config/csrf-tokens.php';
$user = requireRole(['admin']);
$config = require __DIR__ . '/../config/config.php';
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!is_valid_token((string) ($_POST['csrf_token'] ?? ''))) {
        http_response_code(403);
        exit('Invalid CSRF token');
    }
    $username = trim((string) ($_POST['username'] ?? ''));
    $password = (string) ($_POST['password'] ?? '');
    $fullName = trim((string) ($_POST['full_name'] ?? ''));
    $email = trim((string) ($_POST['email'] ?? ''));
    $role = (string) ($_POST['user_role'] ?? 'student');
    if ($username === '' || $password === '' || $fullName === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || !in_array($role, ['student','lecturer','admin'], true)) {
        $error = 'Complete all fields with a valid email and role.';
    } else {
        $stmt = $pdo->prepare('INSERT INTO users (username,password_hash,full_name,email,user_role,status) VALUES (?,?,?,?,?,?)');
        try {
            $stmt->execute([$username,hash('sha256',$password.$config['salt']),$fullName,$email,$role,'active']);
            header('Location: /admin/users.php?created=true');
            exit;
        } catch (PDOException $exception) {
            $error = 'The account could not be created. Check the username and try again.';
        }
    }
}
$token = bin2hex(random_bytes(16));
add_token_to_pool($token);
renderHeader('Create User');
?>
<div class="page-heading"><p class="eyebrow">ACCOUNT ADMINISTRATION</p><h1>Create User</h1></div>
<section class="panel narrow">
<?php if ($error !== ''): ?><?php notice($error,'error'); ?><?php endif; ?>
<form method="post">
<input type="hidden" name="csrf_token" value="<?= e($token) ?>">
<label>Username<input name="username" required></label>
<label>Password<input type="password" name="password" required></label>
<label>Full name<input name="full_name" required></label>
<label>Email<input type="email" name="email" required></label>
<label>Role<select name="user_role"><option value="student">Student</option><option value="lecturer">Lecturer</option><option value="admin">Administrator</option></select></label>
<button type="submit">Create account</button>
</form>
</section>
<?php renderFooter(); ?>
