<?php
/**
 * Seed the authentic upstream WonderCMS file database and private per-instance
 * challenge material. The vulnerable upstream index.php is not modified.
 */
declare(strict_types=1);
$admin = getenv('WONDERCMS_ADMIN_PASSWORD') ?: '';
$strict = getenv('WONDERCMS_REQUIRE_PRIVATE_FLAGS') === '1';
$flagSeed = '/opt/wcms-seed/user.txt';
if ($strict && $admin === '') {
    fwrite(STDERR, "WonderCMS: an instance admin password is required\n");
    exit(1);
}
if ($admin === '') $admin = bin2hex(random_bytes(16));
if (!is_file($flagSeed) || !is_readable($flagSeed)) {
    fwrite(STDERR, "WonderCMS: baked release Flag seed is missing or unreadable\n");
    exit(1);
}
$flag = trim((string)file_get_contents($flagSeed));
if (!preg_match('/^TTP\{[a-z2-7]{16}\}$/', $flag) || strlen($admin) < 12) {
    fwrite(STDERR, "WonderCMS: invalid instance values\n");
    exit(1);
}

$path = '/srv/wcms/data/database.js';
if (!file_exists($path)) {
    define('PHPUNIT_TESTING', true);
    $_SERVER['SERVER_PORT'] = '80';
    $_SERVER['SERVER_NAME'] = 'localhost';
    $_SERVER['HTTP_HOST'] = 'localhost';
    $_SERVER['SCRIPT_NAME'] = '/index.php';
    require '/srv/wcms/index.php';
    new Wcms();
}
$db = json_decode(file_get_contents($path));
if (!is_object($db) || !isset($db->config, $db->pages)) {
    fwrite(STDERR, "WonderCMS: upstream initialisation failed\n");
    exit(1);
}
$db->config->password = password_hash($admin, PASSWORD_DEFAULT);
$db->config->siteTitle = 'Northbound Press';
$db->config->lastModulesSync = time();
$db->config->menuItems = (object)[
    '0' => (object)['name' => 'Home', 'slug' => 'home', 'visibility' => 'show', 'subpages' => new stdClass()],
    '1' => (object)['name' => 'About', 'slug' => 'about', 'visibility' => 'show', 'subpages' => new stdClass()],
    '2' => (object)['name' => 'Submission guidelines', 'slug' => 'submissions', 'visibility' => 'show', 'subpages' => new stdClass()],
    '3' => (object)['name' => 'Contact', 'slug' => 'contact', 'visibility' => 'show', 'subpages' => new stdClass()],
];

$db->pages->home->title = 'Northbound Press';
$db->pages->home->description = 'Independent publishing, thoughtful writing and new voices.';
$db->pages->home->content = '<h1>Stories worth discovering.</h1>
<p>Northbound Press is an independent publisher working with new writers and thoughtful ideas.</p>
<p>We are interested in original work, fresh perspectives and people who care about the stories they tell.</p>
<p><a href="/about">Meet Northbound Press</a> · <a href="/submissions">Read our submission guidelines</a> · <a href="/contact">Contact the editorial team</a></p>';

$db->pages->about = (object)[
    'title' => 'About Northbound Press',
    'keywords' => 'Northbound Press, independent publishing, editorial team',
    'description' => 'Learn about Northbound Press and our editorial approach.',
    'content' => '<h1>About Northbound Press</h1>
<p>Northbound Press is an independent publishing house built around curious people, thoughtful writing and distinctive voices.</p>
<p>Our small editorial team works with writers at different stages, helping good ideas find the right readers.</p>
<p>We value clear communication, original work and a careful review process.</p>
<p><a href="/submissions">How to submit your work</a> · <a href="/contact">Get in touch</a></p>',
    'subpages' => new stdClass(),
];

$db->pages->submissions = (object)[
    'title' => 'Submission Guidelines',
    'keywords' => 'submission guidelines, writers, manuscripts',
    'description' => 'Information for writers who want to work with Northbound Press.',
    'content' => '<h1>Submission guidelines</h1>
<p>We welcome proposals from new and established writers. Before contacting us, please prepare a short description of your project and a link to your work or portfolio.</p>
<h2>What to include</h2>
<ul><li>A short introduction and your preferred contact details.</li><li>A brief description of the project.</li><li>A website or portfolio link where our editorial team can learn more.</li></ul>
<h2>What happens next?</h2>
<p>Our editorial team reviews submissions and follows up when there is a potential fit. Please allow time for a response.</p>
<p><a href="/contact">Contact the editorial team</a> to send your details.</p>',
    'subpages' => new stdClass(),
];

$db->pages->contact = (object)[
    'title' => 'Contact',
    'keywords' => 'contact, Northbound Press, editorial',
    'description' => 'Contact the Northbound Press editorial team.',
    'content' => '<h1>Contact the editorial team</h1>
<p>Have a question about our publishing work or submission process? We would be glad to hear from you.</p>
<p>Use the contact form to introduce yourself and share a link to your website.</p>
<p><a href="/contact.php" class="button">Open the contact form</a></p>',
    'subpages' => new stdClass(),
];

unset($db->pages->{'how-to'});
if (isset($db->blocks->subside)) {
    $db->blocks->subside->content = '<p><strong>Northbound Press</strong> · Independent publishing and thoughtful writing.</p><p><a href="/about">About</a> · <a href="/submissions">Submission guidelines</a> · <a href="/contact">Contact</a></p>';
}
if (isset($db->blocks->footer)) {
    $db->blocks->footer->content = '&copy; ' . date('Y') . ' Northbound Press · <a href="/about">About</a> · <a href="/contact">Contact</a>';
}
if (file_put_contents($path, json_encode($db, JSON_FORCE_OBJECT | JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE), LOCK_EX) === false) {
    fwrite(STDERR, "WonderCMS: cannot write native database\n");
    exit(1);
}
chmod($path, 0600);
@chown($path, 'www-data');
@chgrp($path, 'www-data');

$flagPath = '/run/wcms/review.flag';
file_put_contents($flagPath, $flag . "\n", LOCK_EX);
chmod($flagPath, 0600);
chown($flagPath, 'www-data');
chgrp($flagPath, 'www-data');

$botConfig = '/run/wcms/bot-config.json';
file_put_contents($botConfig, json_encode(['admin_password' => $admin], JSON_THROW_ON_ERROR), LOCK_EX);
chmod($botConfig, 0600);
chown($botConfig, 'wcmsbot');
chgrp($botConfig, 'wcmsbot');

@mkdir('/run/wcms/reports', 0770, true);
chown('/run/wcms/reports', 'www-data');
chgrp('/run/wcms/reports', 'wcmsbot');
chmod('/run/wcms/reports', 02770);

fwrite(STDOUT, "WonderCMS 3.4.2 and private admin-review configuration initialised\n");
