<?php
require_once '/opt/mailroom/app/bootstrap.php';
mailroom_layout('About Mailroom', '
  <section class="card"><h1>Our Team</h1>
    <p>Our collection, processing and customer support teams work together to keep business mail moving.</p>
    <div class="grid">
      <div><h2>Tristan</h2><p class="muted">Operations and Systems</p></div>
      <div><h2>Matthew</h2><p class="muted">Systems Administrator</p></div>
      <div><h2>Elena</h2><p class="muted">Customer Services</p></div>
    </div>
  </section>
');
