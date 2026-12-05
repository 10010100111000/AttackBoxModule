<?php
declare(strict_types=1);
require_once dirname(__DIR__) . '/bootstrap.php';
require __DIR__ . '/header.php';

if (empty($_SESSION['auth'])) {
    header('Location: /login.php', true, 302);
    exit;
}

$page = (string)($_GET['page'] ?? 'home');
/*
 * Intentional original-style include boundary:
 * the page name is concatenated with a PHP suffix and passed to include().
 * This is the PHP stream-filter inclusion surface reproduced by the Lab.
 */
include($page . '.php');
require __DIR__ . '/footer.php';
