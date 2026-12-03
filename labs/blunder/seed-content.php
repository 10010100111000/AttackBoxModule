<?php
// Seed authentic Bludit flat-file content using its 3.9.2 installer data schema.
// This script is never exposed through Apache.
if (PHP_SAPI !== 'cli') { exit(1); }
$root = '/var/www/html/bl-content/';
$marker = $root.'.blunder-content-v1';
if (file_exists($marker)) { exit(0); }
$header = "<?php defined('BLUDIT') or die('Bludit CMS.'); ?>".PHP_EOL;
function loadDatabase($path) {
    $raw = file_get_contents($path);
    if ($raw === false) { throw new RuntimeException("Missing Bludit database $path"); }
    $break = strpos($raw, "\n");
    if ($break === false) { throw new RuntimeException("Invalid Bludit database $path"); }
    return json_decode(substr($raw, $break + 1), true, 512, JSON_THROW_ON_ERROR);
}
function saveDatabase($path, $data) {
    global $header;
    $bytes = file_put_contents($path, $header.json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE), LOCK_EX);
    if ($bytes === false) { throw new RuntimeException("Unable to save $path"); }
}
$articles = [
    ['three-hearts', 'Three Hearts, One Octopus', 'Nature', 'Marine biology', 'An octopus has three hearts. Two pump blood to the gills while the third circulates blood to the rest of its body. The systemic heart pauses during swimming, which helps explain why an octopus often prefers crawling.'],
    ['the-day-on-venus', 'A Day Longer Than a Year', 'Space', 'Planetary science', 'Venus rotates extraordinarily slowly. One sidereal rotation lasts about 243 Earth days, while one orbit around the Sun takes roughly 225 Earth days. The length of its solar day is different again.'],
    ['silent-snow', 'Why Fresh Snow Sounds Quiet', 'Nature', 'Everyday physics', 'Fresh snow has air pockets between its crystals. That porous structure absorbs some sound waves, making a newly snow-covered street feel unusually quiet until the snow compacts.'],
    ['oldest-message', 'Messages Before the Telephone', 'History', 'Communication', 'People sent information over distance long before electric telephones. Postal relays, flags, and optical semaphore towers each solved different problems of speed, reach, and reliability.'],
    ['the-number-zero', 'A History of Zero', 'History', 'Mathematics', 'Zero is both a number and a placeholder in positional notation. Its written symbols and arithmetic rules developed through several mathematical traditions over centuries.'],
    ['blue-sky', 'Why the Sky Looks Blue', 'Science', 'Light and atmosphere', 'Molecules in the atmosphere scatter short-wavelength visible light more efficiently than long-wavelength light. That process, known as Rayleigh scattering, contributes to the familiar blue daytime sky.'],
    ['honeycomb-pattern', 'The Geometry of Honeycomb', 'Science', 'Natural structures', 'A hexagon tiles a plane without leaving gaps. Honeybees build wax combs with approximately hexagonal cells, a structure that provides strong and efficient storage.'],
    ['about', 'About Blunder', 'History', 'Editorial notes', 'Blunder is an independent collection of odd facts, history, science, and stories. Our editors update the archive as time permits. Browse by category or explore our most recent articles.'],
];
$pages = [];
$categories = [];
$base = strtotime('2020-05-28 09:00:00 UTC');
foreach ($articles as $index => $article) {
    [$slug, $title, $category, $description, $body] = $article;
    $categoryKey = strtolower($category);
    $categoryKey = preg_replace('/[^a-z0-9-]/', '-', $categoryKey);
    if (!isset($categories[$categoryKey])) {
        $categories[$categoryKey] = ['name' => $category, 'description' => '', 'template' => '', 'list' => []];
    }
    $categories[$categoryKey]['list'][] = $slug;
    $pages[$slug] = [
        'title' => $title,
        'description' => $description,
        'username' => 'admin',
        'tags' => [],
        'type' => $slug === 'about' ? 'static' : 'published',
        'date' => gmdate('Y-m-d H:i:s', $base - $index * 7200),
        'dateModified' => '',
        'allowComments' => true,
        'position' => 1,
        'coverImage' => '',
        'md5file' => '',
        'category' => $categoryKey,
        'uuid' => md5($slug.'-boardlight-independent-blunder-site'),
        'parent' => '',
        'template' => '',
        'noindex' => false,
        'nofollow' => false,
        'noarchive' => false,
    ];
    $dir = $root.'pages/'.$slug;
    if (!is_dir($dir) && !mkdir($dir, 0755, true)) { throw new RuntimeException("Cannot create page $slug"); }
    if (file_put_contents($dir.'/index.txt', $body."\n") === false) { throw new RuntimeException("Cannot write page $slug"); }
}
$site = loadDatabase($root.'databases/site.php');
$site['title'] = 'Blunder';
$site['slogan'] = 'A blunder of interesting facts';
$site['description'] = 'An independent blog about curious facts, science, history and everyday discoveries.';
$site['itemsPerPage'] = 6;
$site['theme'] = 'alternative';
saveDatabase($root.'databases/site.php', $site);
saveDatabase($root.'databases/pages.php', $pages);
saveDatabase($root.'databases/categories.php', $categories);
saveDatabase($root.'databases/tags.php', []);
if (file_put_contents($marker, "content-v1\n") === false) { throw new RuntimeException('Cannot write seeding marker'); }
echo "Blunder real CMS content seeded with ".count($articles)." pages.\n";
