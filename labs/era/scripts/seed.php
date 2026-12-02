<?php
declare(strict_types=1);
// Run at image build. This is an actual SQLite file embedded in a real ZIP.
$dbPath = '/var/lib/era/filedb.sqlite';
@unlink($dbPath);
$db = new SQLite3($dbPath);
$db->enableExceptions(true);
$db->exec('CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_name TEXT NOT NULL UNIQUE,
    user_password TEXT NOT NULL,
    security_answer1 TEXT NOT NULL DEFAULT "",
    security_answer2 TEXT NOT NULL DEFAULT "",
    security_answer3 TEXT NOT NULL DEFAULT ""
)');
$db->exec('CREATE TABLE files (
    file_id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT NOT NULL,
    user_id INTEGER NOT NULL,
    created_at INTEGER NOT NULL
)');
$users = [
    [1, 'admin_ef01cab31aa', 'unpublished-admin-password', 'Maria', 'Oliver', 'Ottawa'],
    [2, 'eric', 'america', '', '', ''],
    [3, 'veronica', 'another-long-password', '', '', ''],
    [4, 'yuri', 'mustang', '', '', ''],
];
$st = $db->prepare('INSERT INTO users (user_id,user_name,user_password,security_answer1,security_answer2,security_answer3)
 VALUES (:id,:name,:password,:a,:b,:c)');
foreach ($users as $user) {
    $st->bindValue(':id', $user[0], SQLITE3_INTEGER);
    $st->bindValue(':name', $user[1], SQLITE3_TEXT);
    $st->bindValue(':password', password_hash($user[2], PASSWORD_BCRYPT), SQLITE3_TEXT);
    foreach ([':a',':b',':c'] as $i=>$key) $st->bindValue($key, $user[3+$i], SQLITE3_TEXT);
    $st->execute();
}
$db->exec("INSERT INTO files (file_id,path,user_id,created_at) VALUES
    (54,'files/site-backup-30-08-24.zip',1,1725044282),
    (150,'files/signing.zip',1,1725044283)");
$db->close();

$archive = trim(file_get_contents('/opt/era/flags/archive.txt'));
$identity = trim(file_get_contents('/opt/era/flags/identity.txt'));
$ftp = trim(file_get_contents('/opt/era/flags/ftp.txt'));
file_put_contents('/opt/era/private/identity.txt', $identity . "\n");
file_put_contents('/srv/era-ftp/yuri/deployment/transfer-audit.txt',
    "ERA migration audit\nProtocol: FTP\nReference: " . $ftp . "\n");
$base = '/var/www/file/files';
$zip = new ZipArchive();
if ($zip->open($base . '/site-backup-30-08-24.zip', ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true)
    throw new RuntimeException('Cannot create site backup');
foreach (glob('/var/www/file/*.php') as $sourceFile) {
    $zip->addFile($sourceFile, basename($sourceFile));
}
$zip->addFile('/var/www/file/assets/era.css', 'assets/era.css');
$zip->addFile('/var/www/file/assets/identity.css', 'assets/identity.css');
$zip->addFile('/var/www/file/assets/identity-license.txt', 'assets/identity-license.txt');
$zip->addFile($dbPath, 'filedb.sqlite');
$zip->addFromString('ops/archive-audit.txt', "Archived release review: " . $archive . "\n");
$zip->addFromString('README.txt', "ERA file service backup\nIncludes source and the SQLite snapshot.\n");
$zip->close();
$zip = new ZipArchive();
if ($zip->open($base . '/signing.zip', ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true)
    throw new RuntimeException('Cannot create signing backup');
$zip->addFile('/opt/era/private/key.pem', 'key.pem');
$zip->addFile('/opt/era/private/cert.pem', 'cert.pem');
$zip->addFromString('x509.genkey', "[ req ]\ndefault_bits = 2048\nprompt = no\ndistinguished_name = dn\n[ dn ]\nO = Era Inc.\nCN = ELF verification\n");
$zip->close();
if (!copy($dbPath, '/opt/era/template.sqlite')) throw new RuntimeException('Database snapshot failed');
echo "Era: generated SQLite snapshot and source/signing ZIP files\n";
