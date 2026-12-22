<?php
if (!defined("DIRECTACCESS") || DIRECTACCESS) {
    die("Access Denied");
}
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SiteIsUp developer panel</title>
  <link rel="stylesheet" href="stylesheet.css">
</head>
<body>
  <main class="developer-shell">
    <header>
      <p class="eyebrow">SITEISUP / DEVELOPER TOOLS</p>
      <h1>Admin panel</h1>
      <p>The preview deployment is maintained by the web operations team.</p>
      <a href="./">Return to batch checker</a>
    </header>
    <section class="card">
      <h2>Maintenance notes</h2>
      <p>The batch checker remains available while the replacement workflow is being tested.</p>
      <p class="muted">See changelog.txt for the current beta notes.</p>
      <a href="changelog.txt">View changelog</a>
    </section>
  </main>
</body>
</html>
