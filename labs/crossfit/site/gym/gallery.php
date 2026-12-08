<?php
require __DIR__ . '/common.php';
site_header('Gallery', 'gallery');
$moments = [
    ['01', 'Strength floor', 'A focused space for the main lifts.'],
    ['02', 'Conditioning lane', 'Room to move, pace and recover.'],
    ['03', 'Small-group coaching', 'A coach in the room, not just a plan on the wall.'],
    ['04', 'Open floor', 'Practice time for members following their own programme.'],
    ['05', 'Community sessions', 'Training is better when people show up together.'],
    ['06', 'Recovery corner', 'Take the time to prepare for the next session.']
];
?>
<section class="page-hero"><div class="eyebrow">Inside IronPulse</div><h1>A room to do the work.</h1><p>A look at the spaces and sessions that make up a normal week at the club.</p></section>
<section class="section"><div class="gallery-grid"><?php foreach ($moments as $moment): ?><article class="gallery-card"><span><?= h($moment[0]) ?></span><h2><?= h($moment[1]) ?></h2><p><?= h($moment[2]) ?></p></article><?php endforeach; ?></div></section>
<?php site_footer(); ?>
