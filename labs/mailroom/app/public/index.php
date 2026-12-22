<?php
require_once '/opt/mailroom/app/bootstrap.php';
mailroom_layout('Mailroom', '
  <section class="card"><h1>Mail and parcel services for local businesses</h1>
    <p>Mailroom Inc. helps teams manage incoming correspondence, scheduled collections and day-to-day parcel dispatch.</p>
    <p class="muted">Our operations staff review customer enquiries and coordinate requests with the appropriate team.</p>
  </section>
  <section class="grid">
    <article class="card"><h2>Mail Collection</h2><p>Scheduled collection, sorting and secure handling of business correspondence.</p></article>
    <article class="card"><h2>Parcel Handling</h2><p>Receiving, processing and dispatching parcels for offices and partner businesses.</p></article>
    <article class="card"><h2>Document Dispatch</h2><p>Reliable handling of important documents, delivery requests and return mail.</p></article>
  </section>
');
