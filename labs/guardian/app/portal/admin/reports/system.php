<?php
$adminFlag = trim((string) file_get_contents('/var/lib/guardian/flags/admin.txt'));
echo '<h2>University System Status</h2>';
echo '<p>Student portal: Operational</p>';
echo '<p>Assignment review queue: Operational</p>';
echo '<p>Source repository service: Operational</p>';
echo '<p>Internal administration reference: ' . e($adminFlag) . '</p>';
