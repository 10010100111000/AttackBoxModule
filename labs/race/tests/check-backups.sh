#!/bin/sh
set -eu
php -r '
$dir = "/var/www/html/racers/backup";
$files = glob($dir . "/*.zip");
if (count($files) < 2) {
    fwrite(STDERR, "expected two Grav backup archives, found " . count($files) . "\n");
    exit(1);
}
usort($files, static fn($a, $b) => filemtime($b) <=> filemtime($a));
$zip = new ZipArchive();
if ($zip->open($files[0]) !== true) {
    fwrite(STDERR, "could not open newest Grav backup\n");
    exit(1);
}
$yaml = $zip->getFromName("user/accounts/patrick.yaml");
$zip->close();
if ($yaml === false || !preg_match("/^reset:\\s*[\\x27\\x22]?([a-f0-9]{32})::([0-9]+)/m", $yaml, $m)) {
    fwrite(STDERR, "Patrick reset token missing from latest backup\n");
    exit(1);
}
$expiryDelta = (int)$m[2] - time();
if ($m[1] === "553e7719d2674ae2bfb29eb0aaa806d0" || $expiryDelta <= 0 || $expiryDelta > 604800) {
    fwrite(STDERR, "Patrick reset token is stale or outside the native seven-day window (expiry delta: " . $expiryDelta . " seconds)\\n");
    exit(1);
}
file_put_contents("/tmp/race-ci-patrick-reset-token", $m[1]);
echo "PASS: " . count($files) . " native Grav backups; latest archive contains a fresh Patrick reset token\n";
'
