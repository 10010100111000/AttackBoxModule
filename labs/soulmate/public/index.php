<?php
declare(strict_types=1);
require_once __DIR__ . '/../src/bootstrap.php';

$user = current_user();
$statement = db()->query(
    "SELECT username, name, bio, profile_pic
     FROM users
     WHERE username <> 'admin'
     ORDER BY created_at DESC
     LIMIT 6"
);
$profiles = $statement->fetchAll();
render_header('Discover');
?>
<section class="hero">
    <div class="hero-copy">
        <p class="eyebrow">A little more human, a little less scrolling</p>
        <h1>Meet someone who feels like <em>your kind of person.</em></h1>
        <p class="hero-lede">A thoughtful community for genuine introductions, shared interests and conversations that go somewhere.</p>
        <div class="hero-actions">
            <?php if ($user !== null): ?>
                <a class="button button-primary" href="/profile.php">Complete your profile</a>
            <?php else: ?>
                <a class="button button-primary" href="/register.php">Create your profile</a>
                <a class="button button-secondary" href="/login.php">I already have an account</a>
            <?php endif; ?>
        </div>
        <div class="hero-proof"><span class="proof-dot"></span><span>Real people. Real conversations. Your pace.</span></div>
    </div>
    <div class="hero-art" aria-label="Illustration of two people meeting">
        <div class="sun-orbit"></div><div class="art-card art-card-one"><span class="avatar avatar-coral">M</span><span><b>Make a connection</b><small>Start with a hello</small></span></div>
        <div class="art-card art-card-two"><span class="avatar avatar-green">J</span><span><b>Find common ground</b><small>Let curiosity lead</small></span></div>
        <div class="art-heart">♡</div>
    </div>
</section>
<section class="section-heading">
    <div><p class="eyebrow">The community</p><h2>People, not profiles.</h2></div>
    <p>Share a little about yourself and discover people with something in common.</p>
</section>
<?php if ($profiles !== []): ?>
<section class="profile-grid" aria-label="Community members">
    <?php foreach ($profiles as $profile): ?>
        <article class="profile-card">
            <?php if (!empty($profile['profile_pic'])): ?>
                <img src="/<?= h((string) $profile['profile_pic']) ?>" alt="" class="profile-photo">
            <?php else: ?>
                <div class="profile-placeholder"><?= h(strtoupper(substr((string) ($profile['name'] ?: $profile['username']), 0, 1))) ?></div>
            <?php endif; ?>
            <div class="profile-card-body"><h3><?= h((string) ($profile['name'] ?: $profile['username'])) ?></h3><p><?= h((string) ($profile['bio'] ?: 'Here to meet good people and share good stories.')) ?></p></div>
        </article>
    <?php endforeach; ?>
</section>
<?php else: ?>
<div class="empty-community"><span class="empty-icon">✦</span><h3>Your story can be the first.</h3><p>Create a profile and help this little community get started.</p></div>
<?php endif; ?>
<section class="closing-banner"><div><p class="eyebrow">A good place to begin</p><h2>Be open to a better conversation.</h2></div><a class="button button-light" href="<?= $user !== null ? '/profile.php' : '/register.php' ?>">Get started <span aria-hidden="true">→</span></a></section>
<?php render_footer(); ?>
