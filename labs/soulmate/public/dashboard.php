<?php
declare(strict_types=1);
require_once __DIR__ . '/../src/bootstrap.php';

$user = require_login();
$created = new DateTimeImmutable((string) $user['created_at']);
$lastLogin = $user['last_login'] !== null
    ? new DateTimeImmutable((string) $user['last_login'])
    : null;

render_header('Your dashboard');
?>
<section class="form-layout">
    <div class="form-intro">
        <p class="eyebrow">Your space</p>
        <h1>Welcome back, <em><?= h((string) ($user['name'] ?: $user['username'])) ?>.</em></h1>
        <p>Keep your details current and make it easier for a good conversation to find its way to you.</p>
    </div>
    <div class="form-card">
        <h2>Account overview</h2>
        <p class="form-subtitle">A few details about your Soulmate account.</p>
        <div class="profile-details">
            <div><span>Username</span><strong><?= h((string) $user['username']) ?></strong></div>
            <div><span>Member since</span><strong><?= h($created->format('M j, Y')) ?></strong></div>
            <div><span>Last sign in</span><strong><?= h($lastLogin?->format('M j, Y H:i') ?? 'First visit') ?></strong></div>
            <div><span>Profile photo</span><strong><?= !empty($user['profile_pic']) ? 'Added' : 'Not added yet' ?></strong></div>
        </div>
        <a class="button button-primary button-wide" href="/profile.php">View and edit your profile</a>
    </div>
</section>
<?php render_footer(); ?>
