<?php
declare(strict_types=1);

if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}

$directory = '/var/www/soulmate.htb/data';
if (!is_dir($directory) && !mkdir($directory, 0750, true) && !is_dir($directory)) {
    throw new RuntimeException('Unable to create application data directory');
}

$pdo = new PDO('sqlite:' . $directory . '/soulmate.db');
$pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
$pdo->exec('PRAGMA journal_mode = WAL');
$pdo->exec('PRAGMA foreign_keys = ON');
$pdo->exec(
    'CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        is_admin INTEGER DEFAULT 0,
        name TEXT,
        bio TEXT,
        interests TEXT,
        phone TEXT,
        profile_pic TEXT,
        last_login DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )'
);
$pdo->exec(
    'CREATE TABLE IF NOT EXISTS app_settings (
        setting_key TEXT PRIMARY KEY,
        setting_value TEXT NOT NULL
    )'
);

$webFlag = getenv('SOULMATE_WEB_FLAG');
if ($webFlag !== false && $webFlag !== '') {
    $webFlag = trim($webFlag);
    if (!preg_match('/^TTP\{[a-z2-7]{16}\}$/D', $webFlag)) {
        throw new RuntimeException('SOULMATE_WEB_FLAG is not a valid release Flag');
    }
    $setting = $pdo->prepare(
        'INSERT OR IGNORE INTO app_settings (setting_key, setting_value)
         VALUES (:key, :value)'
    );
    $setting->execute([':key' => 'web_flag', ':value' => $webFlag]);
}

// The original public write-up records this non-cracked bcrypt admin entry.
$adminHash = '$2y$12$u0AC6fpQu0MJt7uJ80tM.Oh4lEmCMgvBs3PwNNZIR7lor05ING3v2';
$insert = $pdo->prepare(
    'INSERT OR IGNORE INTO users (username, password, is_admin, name, bio)
     VALUES (:username, :password, 1, :name, :bio)'
);
$insert->execute([
    ':username' => 'admin',
    ':password' => $adminHash,
    ':name' => 'Administrator',
    ':bio' => 'Keeping the community welcoming and safe.',
]);

$pdo->exec('CREATE INDEX IF NOT EXISTS idx_users_created_at ON users(created_at)');
chmod($directory . '/soulmate.db', 0640);
echo "Soulmate SQLite schema ready\n";
