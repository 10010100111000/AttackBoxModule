<?php
require __DIR__ . '/main/inc/portal.lib.php';

unset($_SESSION['user_id']);
session_regenerate_id(true);
permx_flash('success', 'You have been signed out.');
header('Location: /index.php', true, 303);
exit;
