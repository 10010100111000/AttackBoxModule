<?php
$pages = [
    'rules' => [
        'title' => 'Tournament Rules',
        'intro' => 'The November qualifiers are individual events. Read the event rules before checking your eligibility.',
        'sections' => [
            'Player names' => 'Use the same player name throughout a qualifier. A name that already appears on the qualified-player list cannot enter another qualifying round.',
            'Fair play' => 'Each entry belongs to one player. Do not share competition answers or interfere with another player’s session.',
            'During a round' => 'Read the task and submit your own result. A successful eligibility check starts registration. The qualifier task determines your entry result.',
            'Results' => 'The event team reviews completed individual entries before announcing standings.',
        ],
    ],
    'schedule' => [
        'title' => 'Event Schedule',
        'intro' => 'The qualifiers run in stages. Review the event order before checking your player entry.',
        'sections' => [
            'Before the round' => 'Review the rules and check whether your player name is eligible for the November event.',
            'Qualification' => 'Eligible players continue with the qualifier task. Keep the same browser session while completing your entry.',
            'Review' => 'The event team checks completed entries and prepares the next round. Do not submit another entry under a different name.',
            'Announcements' => 'Any scheduling changes are posted on the Updates page. Please review those notices before starting a new session.',
        ],
    ],
    'updates' => [
        'title' => 'Tournament Updates',
        'intro' => 'Notices from the November event team.',
        'sections' => [
            'November registration is open' => 'The player eligibility desk is available. Use your usual player name when checking your entry.',
            'Rules reminder' => 'Previously qualified players cannot register for another qualifier. Consult the Rules page if your entry is not eligible.',
            'Website support' => 'If a page fails to load, return to the eligibility desk and try again in the same session. The event team will post service updates here.',
        ],
    ],
];
$pageName = $_GET['page'] ?? 'rules';
if (!is_string($pageName) || !isset($pages[$pageName])) {
    http_response_code(404);
    $page = [
        'title' => 'Notice Not Found',
        'intro' => 'That tournament information page is not available. Use the navigation to return to the eligibility desk or an event notice.',
        'sections' => [],
    ];
} else {
    $page = $pages[$pageName];
}
function escapeTournamentText(string $text): string {
    return htmlspecialchars($text, ENT_QUOTES, 'UTF-8');
}
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>UHC November Qualifiers | <?= escapeTournamentText($page['title']) ?></title>
  <link href="/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
<?php require __DIR__ . '/navigation.php'; ?>
<main class="container py-5">
  <h1><?= escapeTournamentText($page['title']) ?></h1>
  <p class="lead"><?= escapeTournamentText($page['intro']) ?></p>
  <?php foreach ($page['sections'] as $heading => $text): ?>
    <section class="my-4">
      <h2 class="h4"><?= escapeTournamentText($heading) ?></h2>
      <p><?= escapeTournamentText($text) ?></p>
    </section>
  <?php endforeach; ?>
  <a class="btn btn-primary" href="/">Return to Eligibility</a>
</main>
</body>
</html>
