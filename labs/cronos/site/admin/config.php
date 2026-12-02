<?php
// Local, real MariaDB connection. Do not replace with a mock query.
define('DB_SERVER', 'localhost');
define('DB_USERNAME', 'cronos_app');
define('DB_PASSWORD', 'cronos-Lab-DB-2026');
define('DB_DATABASE', 'admin');
$db = mysqli_connect(DB_SERVER, DB_USERNAME, DB_PASSWORD, DB_DATABASE);
if (!$db) { http_response_code(503); exit('Database unavailable'); }
