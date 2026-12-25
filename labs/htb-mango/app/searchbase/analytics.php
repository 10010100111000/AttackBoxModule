<?php
$dataset = json_decode(
    file_get_contents(__DIR__ . '/data/startup-density.json'),
    true
);
$records = $dataset['records'] ?? [];
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Mango Analytics</title>
    <link rel="stylesheet" href="/assets/searchbase.css">
    <link rel="stylesheet" href="https://cdn.flexmonster.com/2.7.17/theme/default/flexmonster.min.css">
    <script src="https://cdn.flexmonster.com/2.7.17/flexmonster.js"></script>
</head>
<body class="analytics-page">
    <main id="pivot-container" aria-label="Mango startup density analytics">
        Loading analytics...
    </main>

    <script>
    (function () {
        var records = <?php echo json_encode($records, JSON_HEX_TAG | JSON_HEX_APOS | JSON_HEX_AMP | JSON_HEX_QUOT); ?>;

        new Flexmonster({
            container: "pivot-container",
            componentFolder: "https://cdn.flexmonster.com/2.7.17/",
            licenseFilePath: "https://cdn.flexmonster.com/codepen.key",
            width: "100%",
            height: "100%",
            toolbar: true,
            report: {
                dataSource: {
                    data: records,
                    mapping: {
                        "STATES": { "type": "string" },
                        "CITY": { "type": "string" },
                        "YEAR": { "type": "string" },
                        "Startup Density": { "type": "number" }
                    }
                },
                slice: {
                    rows: [
                        { "uniqueName": "STATES" },
                        { "uniqueName": "CITY" }
                    ],
                    columns: [
                        { "uniqueName": "YEAR" }
                    ],
                    measures: [
                        {
                            "uniqueName": "Startup Density",
                            "aggregation": "average"
                        }
                    ]
                },
                options: {
                    "viewType": "grid_charts",
                    "grid": {
                        "type": "classic"
                    },
                    "chart": {
                        "type": "pie",
                        "position": "bottom",
                        "pieDataIndex": "1",
                        "showDataLabels": true,
                        "showAllLabels": true,
                        "showLegend": true,
                        "showOneMeasureSelection": true
                    }
                }
            }
        });
    }());
    </script>
</body>
</html>
