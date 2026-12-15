#!/bin/sh
set -eu

php -r '
$archives = [
    "/tmp/race-backup-first.zip",
    "/tmp/race-backup-second.zip",
];
foreach ($archives as $archive) {
    if (!is_file($archive) || filesize($archive) < 100) {
        fwrite(STDERR, "player-downloaded Grav backup is missing or empty: " . $archive . "\\n");
        exit(1);
    }
    $zip = new ZipArchive();
    if ($zip->open($archive) !== true) {
        fwrite(STDERR, "player-downloaded backup is not a valid ZIP: " . $archive . "\\n");
        exit(1);
    }
    $yaml = $zip->getFromName("user/accounts/patrick.yaml");
    $zip->close();
    if ($yaml === false) {
        fwrite(STDERR, "Patrick account is missing from downloaded backup: " . $archive . "\\n");
        exit(1);
    }
    if ($archive === $archives[1]) {
        if (!preg_match("/^reset:\\s*[\\x27\\x22]?([a-f0-9]{32})::([0-9]+)/m", $yaml, $m)) {
            fwrite(STDERR, "Patrick reset token missing from second downloaded backup\\n");
            exit(1);
        }
        $expiryDelta = (int)$m[2] - time();
        if ($m[1] === "553e7719d2674ae2bfb29eb0aaa806d0" || $expiryDelta <= 0 || $expiryDelta > 604800) {
            fwrite(STDERR, "Patrick reset token is stale or outside the native seven-day window (expiry delta: " . $expiryDelta . " seconds)\\n");
            exit(1);
        }
        file_put_contents("/tmp/race-ci-patrick-reset-token", $m[1]);
    }
}
$mailSearchBody = @file_get_contents("http://127.0.0.1:8025/api/v1/search?query=to%3Apatrick%40race.vl");
$mailSearch = $mailSearchBody !== false ? json_decode($mailSearchBody, true) : null;
if (!is_array($mailSearch) || empty($mailSearch["messages"][0]["ID"])) {
    fwrite(STDERR, "Patrick reset email was not captured by the local SMTP service\\n");
    exit(1);
}
echo "PASS: first and second Grav archives were downloaded through the authenticated Admin link\\n";
echo "PASS: second player-downloaded archive contains a fresh Patrick reset token\\n";
echo "PASS: real Grav password-reset email captured by the local SMTP service\\n";
'
