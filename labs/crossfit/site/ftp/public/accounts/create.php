<?php
require __DIR__ . '/../bootstrap.php';
portal_header('Create FTP account');
?>
<h1>Create a file-hosting account</h1>
<p class="muted">Choose a username and password for the club's file service.</p>
<form method="post" action="/accounts">
  <input type="hidden" name="_token" value="<?= htmlspecialchars(csrf_token(), ENT_QUOTES, 'UTF-8') ?>">
  <label for="username">Username<input id="username" name="username" required maxlength="32" pattern="[A-Za-z0-9_-]+"></label>
  <label for="pass">Password<input id="pass" type="password" name="pass" required minlength="8" maxlength="72"></label>
  <button type="submit">Create account</button>
</form>
<a href="/accounts">Back to accounts</a>
<?php portal_footer(); ?>
