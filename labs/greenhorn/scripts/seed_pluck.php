<?php
declare(strict_types=1);

define('IN_PLUCK', true);
chdir('/var/www/html/pluck');

$_SERVER['DOCUMENT_ROOT'] = '/var/www/html/pluck';
$_SERVER['SCRIPT_FILENAME'] = '/var/www/html/pluck/index.php';
$_SERVER['SCRIPT_NAME'] = '/index.php';
$_SERVER['REQUEST_URI'] = '/';
$_SERVER['HTTP_HOST'] = 'greenhorn.ttp';
$_SERVER['REMOTE_ADDR'] = '127.0.0.1';

session_start();

require_once 'data/inc/security.php';
require_once 'data/inc/functions.modules.php';
require_once 'data/inc/functions.all.php';
require_once 'data/inc/functions.admin.php';

save_options('GreenHorn', 'admin@greenhorn.ttp');
save_theme('default');

require_once 'data/inc/variables.all.php';

save_page(
    'Welcome to GreenHorn',
    '<h2>Welcome to GreenHorn</h2><p>GreenHorn is a small site maintained by the internal web team.</p><p>We publish service notes and project updates here.</p>',
    'no'
);

save_page(
    'A New Developer Joins the Team',
    '<h2>Team update</h2><p>A junior developer recently joined the GreenHorn team.</p><p>The site and its supporting project services are maintained separately.</p>',
    'no'
);

install_done();

$seeded_pages = read_dir_contents(PAGE_DIR, 'files');
if (!is_array($seeded_pages) || count($seeded_pages) < 2) {
    throw new RuntimeException('Pluck seed did not create both expected public pages');
}
if (!is_file('data/settings/install.dat') || !is_file('data/settings/pass.php')) {
    throw new RuntimeException('Pluck installation marker or password record is missing');
}
