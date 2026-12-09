<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
requireRole(['admin']);
$report = (string) ($_POST['report'] ?? $_GET['report'] ?? (__DIR__ . '/reports/system.php'));
renderHeader('University Reports');
?>
<div class="page-heading"><p class="eyebrow">ADMINISTRATION</p><h1>Reports</h1><p>Academic performance, enrollment and university systems.</p></div>
<div class="report-nav">
<a href="/admin/reports.php?report=<?= urlencode(__DIR__ . '/reports/academic.php') ?>">Academic</a>
<a href="/admin/reports.php?report=<?= urlencode(__DIR__ . '/reports/enrollment.php') ?>">Enrollment</a>
<a href="/admin/reports.php?report=<?= urlencode(__DIR__ . '/reports/system.php') ?>">System</a>
</div>
<section class="panel">
<?php
// The report selector intentionally retains the original include boundary.
// Do not replace this with a mocked response or a test-only command handler.
include($report);
?>
</section>
<?php renderFooter(); ?>
