<?php
declare(strict_types=1);
require_once dirname(__DIR__) . '/bootstrap.php';
if (empty($_SESSION['auth'])) {
    header('Location: /login.php', true, 302);
    exit;
}

if (!isset($_GET['page']) || $_GET['page'] === '') {
    header('Location: /?page=home', true, 302);
    exit;
}

require __DIR__ . '/header.php';
$page = (string)$_GET['page'];
/*
 * Intentional original-style include boundary:
 * the page name is concatenated with a PHP suffix and passed to include().
 * This is the PHP stream-filter inclusion surface reproduced by the Lab.
 */
include($page . '.php');
require __DIR__ . '/footer.php';
