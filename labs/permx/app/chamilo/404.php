<?php
require __DIR__ . '/main/inc/portal.lib.php';

http_response_code(404);
$user = permx_current_user();
portal_header('Page not found', $user);
?>
<section class="page-head">
  <div class="wrap">
    <p class="eyebrow">404</p>
    <h1>Page not found</h1>
    <p class="lead-small">The page you requested is not available on this campus portal.</p>
    <p><a class="button" href="/index.php">Return to campus home</a></p>
  </div>
</section>
<?php portal_footer(); ?>
