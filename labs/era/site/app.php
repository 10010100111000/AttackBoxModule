<?php
declare(strict_types=1);
session_start();
chdir('/var/www/file');
$db = new SQLite3('/var/lib/era/filedb.sqlite');
$db->enableExceptions(true);

function esc(string $s): string {
    return htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
function redirect_to(string $path): never {
    header('Location: ' . $path);
    exit;
}
function account(SQLite3 $db): ?array {
    if (!isset($_SESSION['erauser'])) return null;
    $st = $db->prepare('SELECT user_id,user_name FROM users WHERE user_id=:uid');
    $st->bindValue(':uid', (int) $_SESSION['erauser'], SQLITE3_INTEGER);
    return $st->execute()->fetchArray(SQLITE3_ASSOC) ?: null;
}
function page(string $title, string $body): never {
    $signedIn = !empty($_SESSION['erauser']);
    $nav = $signedIn
        ? '<a href="/">Home</a><a href="/manage.php">Manage Files</a><a href="/upload.php">Upload Files</a>'
          .'<a href="/reset.php">Update Security Questions</a><a href="/logout.php">Sign Out</a>'
        : '<a href="/">Home</a><a href="/login.php">Sign In</a><a href="/register.php">Create Account</a>'
          .'<a href="/security_login.php">Security Questions</a>';
    echo '<!DOCTYPE HTML><!-- Adapted from Identity by HTML5 UP. Licensed CC BY 3.0. https://html5up.net/identity -->'
        .'<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        .'<title>'.esc($title).' | Era Storage</title>'
        .'<link rel="stylesheet" href="/assets/identity.css">'
        .'<link rel="stylesheet" href="/assets/era.css">'
        .'</head><body class="is-preload"><div id="wrapper"><section id="main">'
        .'<header><h1>'.esc($title).'</h1><p>Secure, simple and smart file storage</p></header>'
        .'<nav class="era-menu" aria-label="File storage navigation">'.$nav.'</nav>'
        .'<div class="era-content">'.$body.'</div></section>'
        .'<footer id="footer"><ul class="copyright"><li>Era Storage</li>'
        .'<li>Design: <a href="https://html5up.net">HTML5 UP</a></li></ul></footer></div>'
        .'<script>window.addEventListener("load",function(){document.body.classList.remove("is-preload");});</script>'
        .'</body></html>';
    exit;
}

function require_login(?array $user): array {
    if (!$user) redirect_to('/login.php');
    return $user;
}

$route = basename(parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/');
$user = account($db);
$error = '';
$notice = '';
if ($route === 'logout.php') {
    $_SESSION = [];
    session_destroy();
    redirect_to('/login.php');
}
if ($route === 'register.php') {
    if ($_SERVER['REQUEST_METHOD'] === 'POST') {
        $name = trim((string) ($_POST['username'] ?? ''));
        $pass = (string) ($_POST['password'] ?? '');
        if (!preg_match('/^[a-zA-Z][a-zA-Z0-9_]{2,30}$/', $name) || strlen($pass) < 6) {
            $error = 'Use a username of 3-31 letters/digits and a password of at least 6 characters.';
        } else {
            $exists = $db->prepare('SELECT 1 FROM users WHERE user_name=:name');
            $exists->bindValue(':name', $name, SQLITE3_TEXT);
            if ($exists->execute()->fetchArray()) {
                $error = 'This username is already taken.';
            } else {
                $st = $db->prepare('INSERT INTO users (user_name,user_password,security_answer1,security_answer2,security_answer3) VALUES (:name,:pw,"","","")');
                $st->bindValue(':name', $name, SQLITE3_TEXT);
                $st->bindValue(':pw', password_hash($pass, PASSWORD_BCRYPT), SQLITE3_TEXT);
                $st->execute();
                redirect_to('/login.php?registered=1');
            }
        }
    }
    page('Create an account', '<p class="error">'.esc($error).'</p><form method="post"><label>Username<input name="username" required></label>'
        . '<label>Password<input type="password" name="password" required></label><button>Register</button></form>'
        . '<p><a href="/login.php">Already a member?</a></p>');
}
if ($route === '' || $route === 'app.php' || $route === 'index.php') {
    $intro = '<p class="lead">Secure, simple and smart file storage for the ERA team.</p>';
    if ($user) {
        $intro .= '<div class="actions"><a class="action" href="/manage.php">Manage Files</a>'
            .'<a class="action" href="/upload.php">Upload Files</a>'
            .'<a class="action" href="/reset.php">Update Security Questions</a></div>';
    } else {
        $intro .= '<div class="actions"><a class="action" href="/register.php">Create an account</a>'
            .'<a class="action" href="/login.php">Sign In</a>'
            .'<a class="action" href="/security_login.php">Security Questions</a></div>';
    }
    page('Welcome to Era Storage!', $intro);
}

if ($route === 'login.php') {
    if ($_SERVER['REQUEST_METHOD'] === 'POST') {
        $st = $db->prepare('SELECT user_id,user_password FROM users WHERE user_name=:name');
        $st->bindValue(':name', trim((string) ($_POST['username'] ?? '')), SQLITE3_TEXT);
        $record = $st->execute()->fetchArray(SQLITE3_ASSOC);
        if ($record && password_verify((string) ($_POST['password'] ?? ''), $record['user_password'])) {
            session_regenerate_id(true);
            $_SESSION['erauser'] = (int) $record['user_id'];
            redirect_to('/manage.php');
        }
        $error = 'Invalid username or password.';
    }
    $registered = ($_GET['registered'] ?? '') === '1'
        ? '<p class="note" role="status">Your account has been created. Sign in to continue. After signing in, set your three security answers under Update Security Questions before using recovery login.</p>'
        : '';
    page('Sign in', '<p>Access your company file storage.</p>'.$registered.'<p class="error">'.esc($error).'</p>'
        . '<form method="post"><label>Username<input name="username"></label>'
        . '<label>Password<input name="password" type="password"></label><button>Sign in</button></form>'
        . '<p><a href="/register.php">Create an account</a></p>'
        . '<p><a href="/security_login.php">Login using security questions</a></p>');
}
if ($route === 'security_login.php') {
    if ($_SERVER['REQUEST_METHOD'] === 'POST') {
        $st = $db->prepare('SELECT user_id,security_answer1,security_answer2,security_answer3 FROM users WHERE user_name=:name');
        $st->bindValue(':name', trim((string) ($_POST['username'] ?? '')), SQLITE3_TEXT);
        $record = $st->execute()->fetchArray(SQLITE3_ASSOC);
        if (!$record) {
            $error = 'User not found.';
        } elseif ($record['security_answer1'] !== '' &&
                  hash_equals($record['security_answer1'], (string) ($_POST['answer1'] ?? '')) &&
                  hash_equals($record['security_answer2'], (string) ($_POST['answer2'] ?? '')) &&
                  hash_equals($record['security_answer3'], (string) ($_POST['answer3'] ?? ''))) {
            session_regenerate_id(true);
            $_SESSION['erauser'] = (int) $record['user_id'];
            redirect_to('/manage.php');
        } else {
            $error = 'Security answers did not match.';
        }
    }
    page('Sign in with security questions', '<p class="error">'.esc($error).'</p><form method="post">'
        . '<label>Username<input name="username"></label><label>First school<input name="answer1"></label>'
        . '<label>First pet<input name="answer2"></label><label>City<input name="answer3"></label>'
        . '<button>Sign in</button></form><p><a href="/login.php">Password login</a></p>'
        . '<p><a href="/register.php">Create an account</a></p>');
}
$user = require_login($user);
if ($route === 'reset.php') {
    if ($_SERVER['REQUEST_METHOD'] === 'POST') {
        // Original-style authorization defect: the supplied target name is used
        // instead of the account identity from the authenticated session.
        $name = trim((string) ($_POST['username'] ?? ''));
        $answers = [
            trim((string) ($_POST['new_answer1'] ?? '')),
            trim((string) ($_POST['new_answer2'] ?? '')),
            trim((string) ($_POST['new_answer3'] ?? ''))
        ];
        if ($name === '' || in_array('', $answers, true)) {
            $error = 'All fields are required.';
        } else {
            $st = $db->prepare('UPDATE users SET security_answer1=:a,security_answer2=:b,security_answer3=:c WHERE user_name=:name');
            foreach ([':a',':b',':c'] as $i => $p) $st->bindValue($p, $answers[$i], SQLITE3_TEXT);
            $st->bindValue(':name', $name, SQLITE3_TEXT);
            $st->execute();
            $notice = $db->changes() ? 'Security questions updated.' : 'User not found.';
        }
    }
    page('Update security questions', '<p>Update the recovery answers for an account.</p><p class="error">'.esc($error).'</p>'
        . '<p class="note">'.esc($notice).'</p><form method="post">'
        . '<label>Username<input name="username" value="'.esc($user['user_name']).'"></label>'
        . '<label>First school<input name="new_answer1"></label>'
        . '<label>First pet<input name="new_answer2"></label>'
        . '<label>City<input name="new_answer3"></label><button>Save answers</button></form>');
}
if ($route === 'upload.php') {
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['uploaded_file'])) {
        $upload = $_FILES['uploaded_file'];
        if ($upload['error'] === UPLOAD_ERR_OK && $upload['size'] > 0 && $upload['size'] < 2 * 1024 * 1024) {
            $display = basename((string) $upload['name']);
            $ext = strtolower(pathinfo($display, PATHINFO_EXTENSION));
            if (in_array($ext, ['txt','png','jpg','pdf','zip'], true)) {
                $name = 'upload-'.bin2hex(random_bytes(8)).'.'.$ext;
                if (move_uploaded_file($upload['tmp_name'], '/var/www/file/files/'.$name)) {
                    $st=$db->prepare('INSERT INTO files(path,user_id,created_at) VALUES (:path,:uid,:ts)');
                    $st->bindValue(':path','files/'.$name,SQLITE3_TEXT);
                    $st->bindValue(':uid',(int)$user['user_id'],SQLITE3_INTEGER);
                    $st->bindValue(':ts',time(),SQLITE3_INTEGER);
                    $st->execute();
                    $notice='Upload saved with file ID '.$db->lastInsertRowID();
                } else $error='Upload failed.';
            } else $error='File extension not supported.';
        } else $error='Invalid file or file too large.';
    }
    page('Upload files', '<p class="note">'.esc($notice).'</p><p class="error">'.esc($error).'</p>'
        . '<form method="post" enctype="multipart/form-data"><input type="file" name="uploaded_file" required>'
        . '<button>Upload</button></form><p><a href="/manage.php">Manage files</a></p>');
}
if ($route === 'download.php') {
    $id = filter_var($_GET['id'] ?? null, FILTER_VALIDATE_INT);
    $st = $db->prepare('SELECT file_id,path FROM files WHERE file_id=:id');
    $st->bindValue(':id', $id ?: 0, SQLITE3_INTEGER);
    $record = $st->execute()->fetchArray(SQLITE3_ASSOC);
    if (!$record) {
        http_response_code(404);
        page('File Not Found', '<p>The file you requested does not exist.</p>');
    }
    // Missing owner check is intentional: the queried ID is not scoped to user_id.
    $file = $record['path'];
    $real = realpath('/var/www/file/'.$file);
    if (!$real || !str_starts_with($real, '/var/www/file/files/') || !is_file($real)) {
        http_response_code(404);
        page('File Not Found', '<p>Storage entry unavailable.</p>');
    }
    if (($_GET['dl'] ?? '') === 'true') {
        header('Content-Type: application/octet-stream');
        header('Content-Disposition: attachment; filename="'.basename($real).'"');
        readfile($real);
        exit;
    }
    if (($_GET['show'] ?? '') === 'true' && (int)$user['user_id'] === 1) {
        $format = (string)($_GET['format'] ?? '');
        $wrapper = str_contains($format, '://') ? $format : '';
        // The preview is intentionally built from a PHP stream URI.
        // With a wrapper enabled by a real PHP extension, this can become a
        // different protocol than the expected local-file viewer.
        $stream = @fopen($wrapper.$file, 'rb');
        if (!$stream) { http_response_code(502); page('Preview failed', '<p>Unable to open the file preview.</p>'); }
        header('Content-Type: application/octet-stream');
        echo 'Opening: ', esc($wrapper.$file), "\n";
        // Original PHP stream preview is blind: opening the stream triggers
        // its protocol side effect; it does not relay a command's stdout.
        echo (string) $stream;
        fclose($stream);
        exit;
    }
    page('Your download is ready', '<p>'.esc(basename($file)).'</p><p><a href="/download.php?id='.(int)$record['file_id'].'&dl=true">Download file</a></p>');
}
if ($route === 'manage.php') {
    // Ordinary file discovery remains scoped to the signed-in owner. The
    // intentionally unscoped download endpoint is a separate lab behavior.
    $query = trim((string) ($_GET['q'] ?? ''));
    $query = substr($query, 0, 100);
    $st=$db->prepare('SELECT file_id,path,created_at FROM files WHERE user_id=:uid ORDER BY file_id DESC');
    $st->bindValue(':uid',(int)$user['user_id'],SQLITE3_INTEGER);
    $rows=$st->execute();
    $list='<form class="era-search" method="get" action="/manage.php"><label for="file-search">Search your files</label>'
        .'<input id="file-search" name="q" type="search" maxlength="100" value="'.esc($query).'" placeholder="File name">'
        .'<button type="submit">Search</button></form><div class="era-files">';
    $count=0;
    while ($r=$rows->fetchArray(SQLITE3_ASSOC)) {
        $filename=basename($r['path']);
        if ($query !== '' && stripos($filename, $query) === false) continue;
        $absolute=realpath('/var/www/file/'.$r['path']);
        $size=($absolute && str_starts_with($absolute, '/var/www/file/files/') && is_file($absolute))
            ? number_format(filesize($absolute)).' bytes' : 'Unavailable';
        $when=gmdate('Y-m-d H:i', (int)$r['created_at']).' UTC';
        $list.='<article class="era-file"><div><a href="/download.php?id='.(int)$r['file_id'].'">'
            .esc($filename).'</a><small>File #'.(int)$r['file_id'].' · '.esc($size).' · '.esc($when)
            .'</small></div><a href="/download.php?id='.(int)$r['file_id'].'&amp;dl=true">Download</a></article>';
        $count++;
    }
    if ($count === 0) $list.='<p>No files found. Try another search or upload a file.</p>';
    $list.='</div>';
    $panel=(int)$user['user_id']===1
        ? '<section><h2>Administration audit</h2><p>Review token: <code>'.esc(trim(file_get_contents('/opt/era/private/identity.txt'))).'</code></p>'
            .'<p>Internal file preview is available from the file detail page.</p></section>'
        : '';
    page('Manage files', '<p>Signed in as '.esc($user['user_name']).'.</p>'.$list.$panel
        .'<p><a href="/upload.php">Upload files</a> · <a href="/reset.php">Update security questions</a></p>');
}
http_response_code(404);
page('Page not found', '<p>The requested page does not exist.</p>');
