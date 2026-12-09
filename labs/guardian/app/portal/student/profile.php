<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
$user = requireRole(['student','lecturer','admin']);
$stmt = $pdo->prepare('SELECT username,full_name,email,dob,address,user_role,status FROM users WHERE user_id=?');
$stmt->execute([$user['user_id']]);
$profile = $stmt->fetch();
renderHeader('My Profile');
?>
<div class="page-heading"><p class="eyebrow">ACCOUNT</p><h1>My Profile</h1></div>
<section class="panel narrow"><dl class="details">
<?php foreach ($profile as $key=>$value): ?><dt><?= e(ucwords(str_replace('_',' ',$key))) ?></dt><dd><?= e($value) ?></dd><?php endforeach; ?>
</dl></section>
<?php renderFooter(); ?>
