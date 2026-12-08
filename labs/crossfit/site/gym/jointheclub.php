<?php
require __DIR__ . '/common.php';
$notice = '';
$error = '';
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST') {
    $email = trim($_POST['email'] ?? '');
    if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 255) {
        $error = 'Enter a valid email address.';
    } else {
        $stmt = $db->prepare('INSERT IGNORE INTO users (email) VALUES (?)');
        $stmt->bind_param('s', $email);
        $stmt->execute();
        $notice = $stmt->affected_rows === 1 ? 'You are on the club update list.' : 'That email is already on the club update list.';
    }
}
site_header('Join the club', '');
?>
<section class="page-hero"><div class="eyebrow">Membership enquiries</div><h1>Make room for progress.</h1><p>Tell us where to reach you and the front desk will share the current membership options.</p></section>
<section class="content"><form class="form-card" method="post"><h2>Get club updates</h2><?php if ($notice): ?><div class="notice" role="status"><?= h($notice) ?></div><?php endif; ?><?php if ($error): ?><div class="notice error" role="alert"><?= h($error) ?></div><?php endif; ?><div class="field"><label for="join-email">Email address</label><input id="join-email" type="email" name="email" required maxlength="255"></div><button class="button">Join the list</button></form></section>
<?php site_footer(); ?>
