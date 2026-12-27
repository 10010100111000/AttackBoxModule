<?php
require __DIR__ . '/../../app/bootstrap.php';

$email = isset($_POST['email']) && is_string($_POST['email']) ? trim($_POST['email']) : '';
$password = isset($_POST['password']) && is_string($_POST['password']) ? trim($_POST['password']) : '';
$error = '';
// Legacy return-to flow: the supplied destination is preserved without
// checking whether it belongs to the customer portal's own origin.
$returnTo = isset($_POST['next']) && is_string($_POST['next'])
    ? trim($_POST['next'])
    : (isset($_GET['next']) && is_string($_GET['next']) ? trim($_GET['next']) : '');
if ($returnTo === '') {
    $returnTo = '/account/index.php';
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // Legacy customer portal: credentials are checked inside a concatenated SQL expression.
    $sql = "SELECT id, email, display_name, status
            FROM customer_accounts
            WHERE email = '" . $email . "'
              AND northstar.verify_customer_password(email, '" . $password . "') = 1
              AND status = 'active'
            ORDER BY id ASC
            LIMIT 1";
    $account = lab_db('customer_auth')->query($sql)->fetch();

    if ($account) {
        session_regenerate_id(true);
        $_SESSION['customer_id'] = (int) $account['id'];
        $_SESSION['customer_name'] = (string) $account['display_name'];
        header('Location: ' . $returnTo, true, 302);
        exit;
    }

    $error = 'The email address or password was not accepted.';
}

lab_render_header('Customer sign in');
?>
<div class="row justify-content-center">
    <div class="col-md-6 col-lg-5">
        <div class="card">
            <div class="card-body">
                <h1 class="h2 mb-2">Customer sign in</h1>
                <p class="text-secondary">Access your Northstar orders and account details.</p>
                <?php if ($error !== ''): ?>
                    <div class="alert alert-warning"><?= lab_e($error) ?></div>
                <?php endif; ?>
                <form method="post">
                        <input type="hidden" name="next" value="<?= lab_e($returnTo) ?>">
                    <div class="mb-3">
                        <label class="form-label" for="email">Email address</label>
                        <input class="form-control" id="email" name="email" type="email" value="<?= lab_e($email) ?>" required>
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="password">Password</label>
                        <input class="form-control" id="password" name="password" type="password" required>
                    </div>
                    <button class="btn btn-primary w-100" type="submit">Sign in</button>
                </form>
            </div>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
