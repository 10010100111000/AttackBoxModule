#!/bin/sh
set -eu
cd /portal/public
git init -q -b master
git config user.name "VariaType Dev Team"
git config user.email "dev@variatype.test"

cp auth.php /tmp/auth.php.final
cp index.php /tmp/index.php.final
sed 's/password_verify(\$password, \$USERS\[\$username\])/hash_equals(\$USERS[\$username], \$password)/' /tmp/index.php.final > index.php

cat > auth.php <<'PHP'
<?php
session_start();
$USERS = [];
function require_login() {
    if (!isset($_SESSION['user'])) {
        header('Location: /');
        exit();
    }
}
function logout() {
    session_destroy();
    header('Location: /');
    exit();
}
?>
PHP
git add auth.php index.php dashboard.php files.php download.php logout.php view.php styles.css
GIT_AUTHOR_DATE="2025-12-05T14:00:00-05:00" GIT_COMMITTER_DATE="2025-12-05T14:00:00-05:00" git commit -q -m "feat: initial validation portal"

cat > auth.php <<'PHP'
<?php
session_start();
$USERS = [
    'gitbot' => 'MossyHarborSilverJuniperOrbitQuartz'
];
function require_login() {
    if (!isset($_SESSION['user'])) {
        header('Location: /');
        exit();
    }
}
function logout() {
    session_destroy();
    header('Location: /');
    exit();
}
?>
PHP
git add auth.php
GIT_AUTHOR_DATE="2025-12-05T14:05:00-05:00" GIT_COMMITTER_DATE="2025-12-05T14:05:00-05:00" git commit -q -m "feat: add gitbot validation account"

cp /tmp/auth.php.final auth.php
cp /tmp/index.php.final index.php
git add auth.php index.php
GIT_AUTHOR_DATE="2025-12-05T14:10:00-05:00" GIT_COMMITTER_DATE="2025-12-05T14:10:00-05:00" git commit -q -m "fix: move portal credentials to protected configuration"
git update-server-info
