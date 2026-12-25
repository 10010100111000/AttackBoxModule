(function () {
    "use strict";

    var dataNode = document.getElementById("startup-density-data");
    var tableBody = document.getElementById("startup-table-body");
    var yearSelect = document.getElementById("chart-year");
    var canvas = document.getElementById("startup-pie");
    var legend = document.getElementById("chart-legend");

    if (!dataNode || !tableBody || !yearSelect || !canvas || !legend) {
        return;
    }

    var records;
    try {
        records = JSON.parse(dataNode.textContent || "[]");
    } catch (error) {
        tableBody.textContent = "Analytics data is unavailable.";
        return;
    }

    var years = Array.prototype.map.call(
        yearSelect.options,
        function (option) { return option.value; }
    );
    var palette = [
        "#e92738", "#4c91c7", "#f39a18", "#52b95d", "#d9429c",
        "#54b7aa", "#a66acb", "#e9bf16", "#25b7d1", "#7c8caa"
    ];

    var groups = new Map();
    records.forEach(function (record) {
        var key = record.STATES + "|" + record.CITY;
        if (!groups.has(key)) {
            groups.set(key, {
                states: record.STATES,
                city: record.CITY,
                values: Object.create(null)
            });
        }
        groups.get(key).values[String(record.YEAR)] = Number(record["Startup Density"]);
    });

    function renderTable() {
        tableBody.textContent = "";
        var index = 0;

        groups.forEach(function (group) {
            index += 1;
            var row = document.createElement("tr");
            var number = document.createElement("td");
            number.className = "row-number";
            number.textContent = String(index);
            row.appendChild(number);

            var states = document.createElement("td");
            states.className = "region-name";
            states.textContent = group.states;
            row.appendChild(states);

            var city = document.createElement("td");
            city.className = "city-name";
            city.textContent = group.city;
            row.appendChild(city);

            years.forEach(function (year) {
                var cell = document.createElement("td");
                cell.textContent = Object.prototype.hasOwnProperty.call(group.values, year)
                    ? String(group.values[year])
                    : "";
                row.appendChild(cell);
            });

            tableBody.appendChild(row);
        });
    }

    function renderLegend(entries) {
        legend.textContent = "";
        entries.forEach(function (entry, index) {
            var item = document.createElement("li");
            var swatch = document.createElement("span");
            swatch.className = "legend-swatch";
            swatch.style.backgroundColor = palette[index % palette.length];

            var label = document.createElement("span");
            label.textContent = entry.states + " (" + entry.value + ")";

            item.appendChild(swatch);
            item.appendChild(label);
            legend.appendChild(item);
        });
    }

    function renderChart() {
        var year = String(yearSelect.value);
        var entries = [];

        groups.forEach(function (group) {
            if (Object.prototype.hasOwnProperty.call(group.values, year)) {
                entries.push({
                    states: group.states,
                    value: group.values[year]
                });
            }
        });

        var bounds = canvas.getBoundingClientRect();
        var width = Math.max(320, Math.floor(bounds.width));
        var height = Math.max(280, Math.floor(bounds.height));
        var ratio = window.devicePixelRatio || 1;
        canvas.width = width * ratio;
        canvas.height = height * ratio;

        var context = canvas.getContext("2d");
        context.setTransform(ratio, 0, 0, ratio, 0, 0);
        context.clearRect(0, 0, width, height);

        var total = entries.reduce(function (sum, entry) {
            return sum + entry.value;
        }, 0);

        if (!entries.length || total <= 0) {
            context.fillStyle = "#777";
            context.font = "13px Arial";
            context.textAlign = "center";
            context.fillText("No values for " + year, width / 2, height / 2);
            renderLegend([]);
            return;
        }

        var radius = Math.min(width * 0.34, height * 0.39, 170);
        var centerX = Math.min(width * 0.48, radius + 36);
        var centerY = height * 0.52;
        var angle = -Math.PI / 2;

        entries.forEach(function (entry, index) {
            var sweep = entry.value / total * Math.PI * 2;
            context.beginPath();
            context.moveTo(centerX, centerY);
            context.arc(centerX, centerY, radius, angle, angle + sweep);
            context.closePath();
            context.fillStyle = palette[index % palette.length];
            context.fill();
            context.strokeStyle = "#fff";
            context.lineWidth = 1.5;
            context.stroke();
            angle += sweep;
        });

        context.fillStyle = "#666";
        context.font = "12px Arial";
        context.textAlign = "center";
        context.fillText("Startup Density — " + year, centerX, 22);

        canvas.setAttribute(
            "aria-label",
            "Startup density pie chart for " + year + ", " +
            entries.length + " regions"
        );
        renderLegend(entries);
    }

    renderTable();
    yearSelect.addEventListener("change", renderChart);

    var resizeTimer = null;
    window.addEventListener("resize", function () {
        window.clearTimeout(resizeTimer);
        resizeTimer = window.setTimeout(renderChart, 100);
    });

    renderChart();
}());
