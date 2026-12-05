#!/usr/bin/env php
<?php
/**
 * Install Chamilo through its own v1.11.24 installer functions, then seed one
 * learner and one real course through UserManager and CourseManager.
 *
 * This script is run once during container first boot, after MariaDB is ready.
 */

ini_set('display_errors', '1');
ini_set('log_errors', '1');
ini_set('memory_limit', '1024M');
set_time_limit(0);
error_reporting(E_ALL);

function permx_fail($message)
{
    fwrite(STDERR, "[permx-bootstrap] ".$message."\n");
    exit(1);
}

$root = realpath(getenv('CHAMILO_ROOT') ? getenv('CHAMILO_ROOT') : '/var/www/chamilo');
if (!$root || !is_dir($root)) {
    permx_fail('Chamilo source directory is missing.');
}
$root = rtrim($root, DIRECTORY_SEPARATOR).DIRECTORY_SEPARATOR;

$credentialPath = getenv('PERMX_CREDENTIALS_FILE') ? getenv('PERMX_CREDENTIALS_FILE') : '/opt/permx/credentials.json';
if (!is_file($credentialPath) || !is_readable($credentialPath)) {
    permx_fail('The root-only credential manifest is missing.');
}
$credentials = json_decode(file_get_contents($credentialPath), true);
if (!is_array($credentials) || !isset($credentials['database'], $credentials['administrator'], $credentials['learner'], $credentials['course'])) {
    permx_fail('The credential manifest is invalid.');
}

$db = $credentials['database'];
$admin = $credentials['administrator'];
$learner = $credentials['learner'];
$course = $credentials['course'];

foreach ([$db['name'], $db['user'], $db['password'], $admin['username'], $admin['password'], $learner['username'], $learner['password'], $course['code']] as $value) {
    if (!is_string($value) || $value === '') {
        permx_fail('The credential manifest contains an empty required value.');
    }
}

$_SERVER['DOCUMENT_ROOT'] = $root;
$_SERVER['SCRIPT_NAME'] = '/main/install/index.php';
$_SERVER['PHP_SELF'] = '/main/install/index.php';
$_SERVER['SCRIPT_FILENAME'] = $root.'main/install/index.php';
$_SERVER['REQUEST_URI'] = '/main/install/index.php';
$_SERVER['HTTP_HOST'] = 'lms.permx.test';
$_SERVER['SERVER_NAME'] = 'lms.permx.test';
$_SERVER['SERVER_ADMIN'] = 'admin@permx.test';
$_SERVER['SERVER_PORT'] = '80';
$_SERVER['REMOTE_ADDR'] = '127.0.0.1';
$_SERVER['REQUEST_METHOD'] = 'CLI';
$_SERVER['HTTPS'] = 'off';

chdir($root.'main/install');

require_once $root.'vendor/autoload.php';

define('SYSTEM_INSTALLATION', 1);
define('INSTALL_TYPE_UPDATE', 'update');
define('FORM_FIELD_DISPLAY_LENGTH', 40);
define('DATABASE_FORM_FIELD_DISPLAY_LENGTH', 25);
define('MAX_FORM_FIELD_LENGTH', 80);

require_once $root.'main/inc/lib/api.lib.php';
require_once $root.'main/inc/lib/text.lib.php';

api_check_php_version('../inc/');
ob_implicit_flush(true);
if (session_status() !== PHP_SESSION_ACTIVE) {
    session_start();
}

require_once api_get_path(LIBRARY_PATH).'database.constants.inc.php';
require_once api_get_path(LIBRARY_PATH).'fileManage.lib.php';
require_once api_get_path(LIBRARY_PATH).'text.lib.php';
require_once api_get_path(LIBRARY_PATH).'banner.lib.php';
require_once $root.'main/install/install.lib.php';

$_setting = [
    'platform_charset' => 'UTF-8',
    'server_type' => 'production',
    'permissions_for_new_directories' => '0770',
    'permissions_for_new_files' => '0660',
    'stylesheets' => 'chamilo',
];

$install_language = 'english';
$_SESSION['install_language'] = $install_language;
ChamiloSession::write('install_language', $install_language);
$language_interface = $install_language;
$language_interface_initial_value = $install_language;
$charset = 'UTF-8';

require api_get_path(SYS_LANG_PATH).'english/trad4all.inc.php';
\Patchwork\Utf8\Bootup::initAll();

require_once $root.'main/install/version.php';

$session_lifetime = 360000;
$dbHostForm = 'localhost';
$dbUsernameForm = $db['user'];
$dbPassForm = $db['password'];
$dbNameForm = preg_replace('/[^a-zA-Z0-9_\-]/', '', $db['name']);
$dbPortForm = 3306;
$urlAppendPath = '';
$urlForm = 'http://lms.permx.test/';
$pathForm = $root;
$languageForm = 'english';
$encryptPassForm = 'bcrypt';

$adminFirstName = $admin['first_name'];
$adminLastName = $admin['last_name'];
$loginForm = $admin['username'];
$passForm = $admin['password'];
$emailForm = $admin['email'];
$adminPhoneForm = '';
$institutionForm = 'PermX Online Campus';
$institutionUrlForm = 'http://permx.test/';
$campusForm = 'PermX Online Campus';
$allowSelfReg = 'approval';
$allowSelfRegProf = 1;
$installationProfile = 'open';
$firstExpirationDelay = 365 * 24 * 60 * 60;

$_SESSION['permissions_for_new_directories'] = '0770';
$_SESSION['permissions_for_new_files'] = '0660';

set_file_folder_permissions();

$manager = connectToDatabase(
    $dbHostForm,
    $dbUsernameForm,
    $dbPassForm,
    null,
    $dbPortForm
);
$manager->getConnection()->getSchemaManager()->dropAndCreateDatabase($dbNameForm);

$manager = connectToDatabase(
    $dbHostForm,
    $dbUsernameForm,
    $dbPassForm,
    $dbNameForm,
    $dbPortForm
);
$manager->getConnection()->executeQuery(getVersionTable());

$metadataList = $manager->getMetadataFactory()->getAllMetadata();
$tool = new \Doctrine\ORM\Tools\SchemaTool($manager);
$tool->createSchema($metadataList);

$sysPath = api_get_path(SYS_PATH);
finishInstallation(
    $manager,
    $sysPath,
    $encryptPassForm,
    $passForm,
    $adminLastName,
    $adminFirstName,
    $loginForm,
    $emailForm,
    $adminPhoneForm,
    $languageForm,
    $institutionForm,
    $institutionUrlForm,
    $campusForm,
    $allowSelfReg,
    $allowSelfRegProf,
    $installationProfile
);

include $root.'main/install/install_files.inc.php';

if (!is_file($root.'app/config/configuration.php')) {
    permx_fail('Chamilo installer did not create app/config/configuration.php.');
}

// Switch from installer context to the normal runtime bootstrap.
$_SERVER['SCRIPT_NAME'] = '/index.php';
$_SERVER['PHP_SELF'] = '/index.php';
$_SERVER['SCRIPT_FILENAME'] = $root.'index.php';
$_SERVER['REQUEST_URI'] = '/';
require_once $root.'main/inc/global.inc.php';
require_once $root.'main/inc/lib/usermanager.lib.php';
require_once $root.'main/inc/lib/course.lib.php';
require_once $root.'main/inc/lib/add_course.lib.inc.php';

$adminId = (int) UserManager::get_user_id_from_username($admin['username']);
if ($adminId <= 0) {
    permx_fail('The native installer did not create the configured administrator.');
}
$adminInfo = api_get_user_info($adminId);
if (empty($adminInfo)) {
    permx_fail('The administrator record cannot be loaded.');
}
ChamiloSession::write('_user', $adminInfo);

$studentId = (int) UserManager::get_user_id_from_username($learner['username']);
if ($studentId <= 0) {
    $studentId = (int) UserManager::create_user(
        $learner['first_name'],
        $learner['last_name'],
        STUDENT,
        $learner['email'],
        $learner['username'],
        $learner['password'],
        'STUDENT',
        'english',
        '',
        '',
        PLATFORM_AUTH_SOURCE,
        '',
        1,
        0,
        [],
        '',
        false,
        false
    );
}
if ($studentId <= 0) {
    permx_fail('The native UserManager could not create the learner account.');
}

$courseInfo = api_get_course_info($course['code']);
if (empty($courseInfo)) {
    $courseParams = [
        'title' => $course['title'],
        'wanted_code' => $course['code'],
        'course_language' => $course['language'],
        'visibility' => (int) $course['visibility'],
        'subscribe' => 1,
        'unsubscribe' => 0,
        'exemplary_content' => true,
        'user_id' => $adminId,
        'add_user_as_teacher' => true,
        'department_name' => 'PermX Online Campus',
        'department_url' => 'http://permx.test',
    ];
    $courseInfo = CourseManager::create_course($courseParams, $adminId);
}
if (empty($courseInfo) || empty($courseInfo['code'])) {
    permx_fail('The native CourseManager could not create the sample course.');
}

$subscribed = CourseManager::subscribeUser(
    $studentId,
    $courseInfo['code'],
    STUDENT,
    0,
    0,
    false,
    false
);
if (!$subscribed && !CourseManager::is_user_subscribed_in_course($studentId, $courseInfo['code'])) {
    permx_fail('The learner could not be enrolled in the sample course.');
}

$checkCourse = api_get_course_info($courseInfo['code']);
if (empty($checkCourse)) {
    permx_fail('The sample course cannot be loaded after creation.');
}

ChamiloSession::write('_user', null);
if (session_status() === PHP_SESSION_ACTIVE) {
    session_write_close();
}

@chmod($root.'app/config/configuration.php', 0640);
fwrite(STDOUT, "[permx-bootstrap] Chamilo 1.11.24 installed; admin, learner and sample course created through native APIs.\n");
