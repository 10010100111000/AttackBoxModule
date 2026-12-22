<?php
declare(strict_types=1);

header('Content-Type: text/plain; charset=utf-8');
if (PHP_VERSION_ID < 70400 || !function_exists('exec') ||
    !is_executable('/usr/bin/jruby') ||
    !is_executable('/usr/bin/javac') ||
    !is_file('/opt/json_project/classpath/jackson-databind-2.9.8.jar') ||
    !is_file('/opt/json_project/classpath/logback-core-1.3.0-alpha5.jar') ||
    !is_file('/opt/json_project/classpath/h2-1.4.199.jar')) {
    http_response_code(503);
    echo "unhealthy\n";
    exit;
}
echo "ok\n";
