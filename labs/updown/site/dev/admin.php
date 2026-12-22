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
  <link rel="stylesheet" href="/vendor/bootstrap.min.css">
  <link rel="stylesheet" href="stylesheet.css">
</head>
<body class="bg-light">
  <main class="container py-5">
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <header class="mb-4">
          <p class="text-uppercase text-muted small mb-1">SiteIsUp / Developer tools</p>
          <h1 class="h2">Admin panel</h1>
          <p class="text-muted">The preview deployment is maintained by the web operations team.</p>
          <a href="./">Return to batch checker</a>
        </header>
        <section class="card">
          <div class="card-body p-4">
            <h2 class="h5">Maintenance notes</h2>
            <p>The batch checker remains available while the replacement workflow is being tested.</p>
            <p class="text-muted mb-2">See changelog.txt for the current beta notes.</p>
            <a href="changelog.txt">View changelog</a>
          </div>
        </section>
      </div>
    </div>
  </main>
</body>
</html>
