<?php
require_once __DIR__ . '/bootstrap.php';
session_start();

if (empty($_SESSION['user'])) {
    staff_page('Panel Login', '
      <section class="card"><h1>Panel Login</h1>
        <form method="post" action="/auth.php">
          <label>Email</label><input type="text" name="email" required>
          <label>Password</label><input type="password" name="password" required>
          <button type="submit">Log In</button>
        </form>
      </section>
    ');
    exit;
}

staff_page('Dashboard', '<section class="card"><h1>Administrator Inquiry Status Dashboard</h1><p>Signed in as ' .
    htmlspecialchars((string)$_SESSION['user']['email'], ENT_QUOTES, 'UTF-8') .
    '</p><p><a href="/inspect.php">Read Inquiries / Check Status</a></p></section>');
