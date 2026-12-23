<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';

if (!empty($_SESSION['admin_user'])) {
    header('Location: /admin/products.php');
    exit;
}

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = isset($_POST['username']) && is_string($_POST['username']) ? trim($_POST['username']) : '';
    $password = isset($_POST['password']) && is_string($_POST['password']) ? $_POST['password'] : '';
    $users = lab_read_json('users.json');
    $manager = $users['manager'] ?? [];

    if ($username === ($manager['username'] ?? '') && password_verify($password, (string) ($manager['password_hash'] ?? ''))) {
        session_regenerate_id(true);
        $_SESSION['admin_user'] = $username;
        header('Location: /admin/products.php');
        exit;
    }

    $error = 'The username or password was not recognized.';
}

lab_render_header('Catalog Admin');
?>
<div class="row justify-content-center">
    <div class="col-sm-8 col-md-5 col-lg-4">
        <div class="card">
            <div class="card-body">
                <h3 class="card-title">Sign in</h3>
                <?php if ($error !== ''): ?><div class="alert alert-warning"><?= lab_e($error) ?></div><?php endif; ?>
                <form method="post">
                    <div class="mb-3">
                        <label class="form-label" for="username">Username</label>
                        <input class="form-control" id="username" name="username" autocomplete="username" required>
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="password">Password</label>
                        <input class="form-control" type="password" id="password" name="password" autocomplete="current-password" required>
                    </div>
                    <button class="btn btn-primary w-100" type="submit">Sign in</button>
                </form>
            </div>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
