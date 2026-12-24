<?php
require __DIR__ . '/../../app/bootstrap.php';
unset($_SESSION['customer_id'], $_SESSION['customer_name']);
header('Location: /account/login.php', true, 302);
exit;
