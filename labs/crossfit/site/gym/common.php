<?php
require_once __DIR__ . '/db.php';

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && preg_match('~^https?://[a-z0-9-]+\.trytopwn\.test$~i', $origin)) {
    header('Access-Control-Allow-Origin: ' . $origin);
    header('Access-Control-Allow-Credentials: true');
    header('Vary: Origin');
}
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'OPTIONS') {
    header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
    header('Access-Control-Allow-Headers: Content-Type');
    http_response_code(204);
    exit;
}

function h($value): string
{
    return htmlspecialchars((string)$value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function site_header(string $title, string $active = ''): void
{
    $links = [
        'Home' => ['index.php', 'home'],
        'About' => ['about.php', 'about'],
        'Classes' => ['classes.php', 'classes'],
        'Schedule' => ['schedule.php', 'schedule'],
        'Trainers' => ['trainers.php', 'trainers'],
        'Journal' => ['blog.php', 'journal'],
        'Gallery' => ['gallery.php', 'gallery'],
        'Contact' => ['contact.php', 'contact']
    ];
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">';
    echo '<title>' . h($title) . ' | IronPulse</title><meta name="description" content="IronPulse Performance Club — strength, conditioning and coached training.">';
    echo '<link rel="stylesheet" href="/assets/site.css"></head><body>';
    echo '<header class="site-header"><a class="brand" href="/"><span class="brand-mark">IP</span><span>IRONPULSE<small>PERFORMANCE CLUB</small></span></a>';
    echo '<nav class="main-nav" aria-label="Main navigation">';
    foreach ($links as $label => $item) {
        $class = $active === $item[1] ? ' class="active"' : '';
        echo '<a' . $class . ' href="/' . h($item[0]) . '">' . h($label) . '</a>';
    }
    echo '</nav><a class="nav-cta" href="/jointheclub.php">Join the club</a></header><main>';
}

function site_footer(): void
{
    echo '</main><footer class="site-footer"><div><strong>IRONPULSE</strong><p>Train with intent. Measure what matters.</p></div>';
    echo '<div><span>Opening hours</span><p>Mon–Fri 06:00–22:00<br>Sat–Sun 08:00–18:00</p></div>';
    echo '<div><span>Contact</span><p>hello@ironpulse.trytopwn.test<br>18 Foundry Lane</p></div>';
    echo '<div class="footer-bottom">IronPulse Performance Club · Training is a practice.</div></footer></body></html>';
}
