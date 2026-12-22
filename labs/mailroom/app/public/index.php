<?php
require_once __DIR__ . '/../bootstrap.php';
mailroom_layout('Mailroom', '
  <section class="card"><h1>Reliable enterprise mail routing</h1>
    <p>Mailroom provides managed SMTP relay, spam filtering and internal correspondence archiving for distributed teams.</p>
    <p class="muted">Our operations team reviews external inquiries before they are routed to the appropriate department.</p>
  </section>
  <section class="grid">
    <article class="card"><h2>SMTP Relay</h2><p>Dedicated outbound queues with DKIM/SPF signing and delivery telemetry.</p></article>
    <article class="card"><h2>Header Inspection</h2><p>Automated diagnostics help staff verify MX records and mail routing paths.</p></article>
    <article class="card"><h2>Correspondence Archive</h2><p>Customer inquiries are retained for compliance and service quality review.</p></article>
  </section>
');
