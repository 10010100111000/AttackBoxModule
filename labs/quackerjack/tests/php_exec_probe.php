<?php
// Temporary CI-only probe. This file is copied into the isolated container,
// requested over the normal HTTPS listener, then removed before job cleanup.
$output = array();
$status = 1;
exec('/usr/bin/id', $output, $status);
header('Content-Type: text/plain; charset=utf-8');
echo implode("\n", $output), "\n";
if ($status !== 0) {
    http_response_code(500);
}
