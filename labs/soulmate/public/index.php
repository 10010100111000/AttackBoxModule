<?php
declare(strict_types=1);
require_once __DIR__ . '/../src/bootstrap.php';

$user = current_user();
render_header('Discover');
?>
<section class="hero">
    <div class="hero-copy">
        <p class="eyebrow">A little more human, a little less scrolling</p>
        <h1>Meet someone who feels like <em>your kind of person.</em></h1>
        <p class="hero-lede">A thoughtful place for genuine introductions, shared interests and conversations that go somewhere.</p>
        <div class="hero-actions">
            <?php if ($user !== null): ?>
                <a class="button button-primary" href="/dashboard.php">Open your dashboard</a>
                <a class="button button-secondary" href="/profile.php">Edit your profile</a>
            <?php else: ?>
                <a class="button button-primary" href="/register.php">Create your profile</a>
                <a class="button button-secondary" href="/login">I already have an account</a>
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
    <div><p class="eyebrow">A thoughtful beginning</p><h2>People, not checklists.</h2></div>
    <p>Share a little about yourself, be clear about what matters to you, and let conversations develop naturally.</p>
</section>
<section class="profile-grid" aria-label="Ways to connect">
    <article class="profile-card">
        <div class="profile-placeholder">♡</div>
        <div class="profile-card-body"><h3>Start with a story</h3><p>A few honest details make it easier for someone to find a reason to say hello.</p></div>
    </article>
    <article class="profile-card">
        <div class="profile-placeholder">✦</div>
        <div class="profile-card-body"><h3>Share common ground</h3><p>Talk about your interests and the things you enjoy doing in your own time.</p></div>
    </article>
    <article class="profile-card">
        <div class="profile-placeholder">☼</div>
        <div class="profile-card-body"><h3>Take it at your pace</h3><p>Keep your profile up to date and choose what you want to share with others.</p></div>
    </article>
</section>
<section class="closing-banner"><div><p class="eyebrow">A good place to begin</p><h2>Be open to a better conversation.</h2></div><a class="button button-light" href="<?= $user !== null ? '/profile.php' : '/register.php' ?>">Get started <span aria-hidden="true">→</span></a></section>
<?php render_footer(); ?>
