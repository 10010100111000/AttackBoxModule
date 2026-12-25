<?php
$dataset = json_decode(
    file_get_contents(__DIR__ . '/data/startup-density.json'),
    true
);
$records = $dataset['records'] ?? [];
$years = $dataset['coverage']['years'] ?? [];
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Mango Analytics</title>
    <link rel="stylesheet" href="/assets/searchbase.css">
</head>
<body class="analytics-page">
    <header class="analytics-toolbar" aria-label="Analytics toolbar">
        <div class="tool-group">
            <span class="tool-item"><b aria-hidden="true">◉</b><small>Connect</small></span>
            <span class="tool-item"><b aria-hidden="true">▱</b><small>Open</small></span>
            <span class="tool-item"><b aria-hidden="true">▣</b><small>Save</small></span>
            <span class="tool-item"><b aria-hidden="true">⇧</b><small>Export</small></span>
        </div>
        <div class="tool-group">
            <span class="tool-item"><b aria-hidden="true">▦</b><small>Grid</small></span>
            <span class="tool-item"><b aria-hidden="true">◔</b><small>Charts</small></span>
        </div>
        <div class="tool-group tool-right">
            <span class="tool-item"><b aria-hidden="true">▧</b><small>Format</small></span>
            <span class="tool-item"><b aria-hidden="true">⚙</b><small>Options</small></span>
            <span class="tool-item"><b aria-hidden="true">☷</b><small>Fields</small></span>
        </div>
    </header>

    <main class="analytics-workspace">
        <section class="pivot-grid" aria-label="Startup density pivot table">
            <table id="startup-table">
                <thead>
                    <tr>
                        <th class="row-number"></th>
                        <th>STATES</th>
                        <th>CITY</th>
                        <?php foreach ($years as $year): ?>
                            <th><?php echo htmlspecialchars($year, ENT_QUOTES, 'UTF-8'); ?></th>
                        <?php endforeach; ?>
                    </tr>
                </thead>
                <tbody id="startup-table-body"></tbody>
            </table>
        </section>

        <section class="chart-panel" aria-label="Startup density pie chart">
            <div class="chart-heading">
                <span>Average of Startup Density</span>
                <label for="chart-year">YEAR</label>
                <select id="chart-year">
                    <?php foreach ($years as $year): ?>
                        <option value="<?php echo htmlspecialchars($year, ENT_QUOTES, 'UTF-8'); ?>" <?php echo $year === '1978' ? 'selected' : ''; ?>>
                            <?php echo htmlspecialchars($year, ENT_QUOTES, 'UTF-8'); ?>
                        </option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="chart-content">
                <canvas id="startup-pie" role="img" aria-label="Average startup density by region"></canvas>
                <ul id="chart-legend" class="chart-legend"></ul>
            </div>
        </section>
    </main>

    <script id="startup-density-data" type="application/json"><?php
        echo json_encode($records, JSON_HEX_TAG | JSON_HEX_APOS | JSON_HEX_AMP | JSON_HEX_QUOT);
    ?></script>
    <script src="/assets/analytics.js" defer></script>
</body>
</html>
