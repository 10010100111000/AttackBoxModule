<?php
require_once __DIR__ . '/includes/db.php';
$pdo->query('SELECT 1');
if (!extension_loaded('runkit7') || !function_exists('runkit_function_add')) { http_response_code(503); exit('runkit unavailable'); }
echo 'ok';
