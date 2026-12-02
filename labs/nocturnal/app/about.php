<?php
require_once __DIR__ . '/ui.php';
site_head('About', current_user(), 'about');
?>
<div class="page-heading"><div><span class="eyebrow">ABOUT US</span><h1>About Nocturnal</h1>
<p>A simple document sharing service for the Nocturnal team.</p></div></div>
<div class="about-sections">
 <section class="page-panel"><h2>Our workspace</h2><p>Nocturnal helps team members upload reports, forms and other office documents without mailing attachments around.</p><p>Documents remain available through their shared file links.</p></section>
 <section class="page-panel"><h2>Supported files</h2><p>PDF, DOC, DOCX, XLS, XLSX and ODT documents are accepted. Members can list and manage their own uploaded files.</p><p>Need an account? <a href="/register.php">Get started</a>.</p></section>
</div>
<?php site_foot(); ?>
