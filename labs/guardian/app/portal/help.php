<?php
require_once __DIR__ . '/includes/layout.php';
renderHeader('Student Guide');
?>
<section class="panel narrow">
  <p class="eyebrow">STUDENT SUPPORT</p><h1>Guardian University Portal Guide</h1>
  <p>The portal provides course information, assignment submission, grades, lecturer messaging and university announcements.</p>
  <h2>First-time access</h2>
  <p>New student accounts are provisioned with the initial password <strong>GU1234</strong>. You will be asked to update your password after your first successful sign in.</p>
  <h2>Need help?</h2><p>Contact <a href="mailto:support@guardian.htb">support@guardian.htb</a> and include your university ID.</p>
  <p><a href="/login.php">Return to portal login</a></p>
</section>
<?php renderFooter(); ?>
