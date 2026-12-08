<?php
require __DIR__ . '/common.php';
site_header('Weekly schedule', 'schedule');
$rows = [
['Monday','06:30 Strength Foundations','12:15 Open Floor','18:00 Engine'],
['Tuesday','07:00 Engine','17:30 Strength Foundations','19:00 Team Session'],
['Wednesday','06:30 Strength Foundations','12:15 Open Floor','18:00 Engine'],
['Thursday','07:00 Engine','17:30 Strength Foundations','19:00 Team Session'],
['Friday','06:30 Strength Foundations','12:15 Open Floor','18:00 Community WOD'],
['Saturday','09:00 Team Session','10:30 Open Floor','—'],
['Sunday','09:30 Mobility','11:00 Open Floor','—']
];
?>
<section class="page-hero"><div class="eyebrow">Plan your week</div><h1>Consistency beats intensity.</h1><p>Book a place through the front desk. Class sizes are capped so coaches can keep the session personal.</p></section>
<section class="section"><div class="table-wrap"><table class="schedule"><thead><tr><th>Day</th><th>Morning</th><th>Midday</th><th>Evening</th></tr></thead><tbody>
<?php foreach ($rows as $row): ?><tr><?php foreach ($row as $cell): ?><td><?= h($cell) ?></td><?php endforeach; ?></tr><?php endforeach; ?>
</tbody></table></div></section>
<?php site_footer(); ?>
