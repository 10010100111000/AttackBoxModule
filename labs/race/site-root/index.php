<?php
declare(strict_types=1);

// Match the original Race landing behavior: JavaScript redirects to /racers/.
header('Content-Type: text/html; charset=UTF-8');
?><!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Race</title></head>
<body><script>window.location.replace('/racers/');</script><noscript><a href="/racers/">Continue to Race</a></noscript></body>
</html>
