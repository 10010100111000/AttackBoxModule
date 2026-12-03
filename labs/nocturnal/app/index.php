<?php
require_once __DIR__ . '/ui.php';
$user = current_user();
site_head('Home', $user, 'home');
?>
<section class="hero">
  <span class="eyebrow">TEAM COLLABORATION</span>
  <h1>Documents, available when you need them.</h1>
  <p class="lead">Nocturnal is our shared workspace for reports, office files and project material. Sign in to upload and access your documents.</p>
  <div class="actions">
    <?php if ($user): ?>
    <a class="button" href="/upload.php">Open my documents</a>
    <?php else: ?>
    <a class="button" href="/register.php">Create your account</a>
    <a class="button secondary" href="/login.php">Member sign in</a>
    <?php endif; ?>
  </div>
</section>
<div class="features">
  <div class="feature"><h3>Share documents</h3><p>Upload PDF, Word, Excel and OpenDocument files to your workspace.</p></div>
  <div class="feature"><h3>Keep files organized</h3><p>Review your uploaded documents, update an existing file and remove old copies.</p></div>
  <div class="feature"><h3>Stay connected</h3><p>Open document links from your workspace when collaborating with teammates.</p></div>
</div>
<?php site_foot(); ?>
