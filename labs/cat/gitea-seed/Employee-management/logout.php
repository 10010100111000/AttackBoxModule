<?php
// HTTP Basic Authentication is managed by the browser. Returning a fresh
// challenge asks the client to discard the current credentials.
header('WWW-Authenticate: Basic realm="Employee Management"');
header('HTTP/1.0 401 Unauthorized');
header('Cache-Control: no-store');
exit;
