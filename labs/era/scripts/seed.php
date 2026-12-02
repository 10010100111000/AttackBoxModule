<?php
// Build-time initialization: real SQLite database and genuinely downloadable
// source/key backups. The generated Flag seeds are copied only by docker build.
$dbPath = '/var/lib/era/filedb.sqlite';
@unlink($dbPath);
$db = new SQLite3($dbPath);
$db->exec('CREATE TABLE users (user_id INTEGER PRIMARY KEY, user_name TEXT UNIQUE NOT NULL, user_password TEXT NOT NULL, security_answer1 TEXT, security_answer2 TEXT, security_answer3 TEXT)');
$db->exec('CREATE TABLE files (file_id INTEGER PRIMARY KEY AUTOINCREMENT, path TEXT NOT NULL, user_id INTEGER NOT NULL, created_at INTEGER NOT NULL)');
$users = [
  [1, 'admin_ef01cab31aa', 'administration-only', 'Maria', 'Oliver', 'Ottawa'],
  [2, 'eric', 'america', '', '', ''],
  [3, 'yuri', 'mustang', '', '', ''],
  [4, 'veronica', 'indigo-2024', '', '', ''],
];
$stmt = $db->prepare('INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)');
foreach ($users as $u) {
    $stmt->bindValue(1, $u[0], SQLITE3_INTEGER);
    $stmt->bindValue(2, $u[1], SQLITE3_TEXT);
    $stmt->bindValue(3, password_hash($u[2], PASSWORD_BCRYPT), SQLITE3_TEXT);
    for ($i=3; $i<6; $i++) $stmt->bindValue($i+1, $u[$i], SQLITE3_TEXT);
    $stmt->execute();
}
$archive = trim(file_get_contents('/opt/era/flags/archive.txt'));
$identity = trim(file_get_contents('/opt/era/flags/identity.txt'));
$ftp = trim(file_get_contents('/opt/era/flags/ftp.txt'));
file_put_contents('/opt/era/private/identity.txt', $identity . "\n");
file_put_contents('/srv/era-ftp/eric/ops/transfer.txt', "Migration confirmation: " . $ftp . "\n");
// Create two real ZIP files. The source backup includes code and a real
// SQLite snapshot, so students must examine the application and credentials.
$base = '/var/www/file/files';
$work = '/tmp/era-source-' . getmypid();
mkdir($work . '/ops', 0700, true);
copy('/var/www/file/app.php', $work . '/app.php');
copy($dbPath, $work . '/filedb.sqlite');
file_put_contents($work . '/ops/transfer-audit.txt', "Legacy file-store export: " . $archive . "\n");
$zip = new ZipArchive();
if ($zip->open($base . '/site-backup-30-08-24.zip', ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) exit(2);
$zip->addFile($work . '/app.php', 'app.php');
$zip->addFile($work . '/filedb.sqlite', 'filedb.sqlite');
$zip->addFile($work . '/ops/transfer-audit.txt', 'ops/transfer-audit.txt');
$zip->close();
$zip = new ZipArchive();
if ($zip->open($base . '/signing.zip', ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) exit(3);
$zip->addFile('/opt/era/private/key.pem', 'key.pem');
$zip->addFile('/opt/era/private/cert.pem', 'cert.pem');
$zip->addFromString('x509.genkey', "[ req ]\ndefault_bits = 2048\nprompt = no\ndistinguished_name = dn\n[ dn ]\nO = Era Inc.\nCN = ELF verification\n");
$zip->close();
$db->exec("INSERT INTO files (file_id,path,user_id,created_at) VALUES (54,'files/site-backup-30-08-24.zip',1,1725044282),(150,'files/signing.zip',1,1725044283)");
$db->close();
// The snapshot must include the file records as in the original.
$db = new SQLite3($dbPath);
$zip = new ZipArchive();
$zip->open($base . '/site-backup-30-08-24.zip');
$zip->addFile($dbPath, 'filedb.sqlite');
$zip->close();
$db->close();
copy($dbPath, '/opt/era/template.sqlite');
echo "Era source/database archives initialized\n";
