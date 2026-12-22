<?php
$db_host = '127.0.0.1';
$db_name = 'broscience';
$db_user = 'broscience';
$db_pass = 'broscience-local-db';
$db_salt = 'TTP-broscience-training-salt';
$db = pg_connect("host=$db_host dbname=$db_name user=$db_user password=$db_pass");
if (!$db) { http_response_code(503); exit('Database unavailable'); }
