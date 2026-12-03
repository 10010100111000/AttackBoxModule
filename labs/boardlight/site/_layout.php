<?php
function boardlight_start($title, $active = '') {
    $nav = [
        'index.php' => 'Home',
        'about.php' => 'About Us',
        'do.php' => 'What We Do',
        'contact.php' => 'Contact',
    ];
    $safe = htmlspecialchars($title, ENT_QUOTES, 'UTF-8');
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">';
    echo '<title>'.$safe.' | BoardLight</title><meta name="description" content="BoardLight cyber security consulting and managed security services">';
    echo '<link rel="stylesheet" href="/assets/style.css"></head><body><header class="site-header"><div class="frame nav">';
    echo '<a class="brand" href="/index.php"><span class="brand-mark">B</span><span>Board<span class="accent">Light</span></span></a>';
    echo '<nav aria-label="Main menu">';
    foreach ($nav as $url => $label) {
        echo '<a'.($url === $active ? ' class="active"' : '').' href="/'.$url.'">'.htmlspecialchars($label).'</a>';
    }
    echo '</nav></div></header><main>';
}
function boardlight_end() {
    echo '</main><footer class="site-footer"><div class="frame foot">';
    echo '<span><strong>BoardLight</strong> — Cyber Security Solutions</span>';
    echo '<span>© 2024 BoardLight. All rights reserved.</span>';
    echo '<a href="/contact.php">Contact us</a></div></footer></body></html>';
}
