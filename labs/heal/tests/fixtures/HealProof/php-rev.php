<?php
header('Content-Type: application/json; charset=utf-8');

$configPath = '/var/www/limesurvey/application/config/config.php';
$flagPath = '/var/lib/ttp/heal/web.txt';

$result = array(
    'effective_uid' => function_exists('posix_geteuid') ? posix_geteuid() : -1,
    'web_flag' => is_readable($flagPath) ? trim((string) file_get_contents($flagPath)) : null,
    'config' => is_readable($configPath) ? file_get_contents($configPath) : null,
);

echo json_encode($result, JSON_UNESCAPED_SLASHES);
