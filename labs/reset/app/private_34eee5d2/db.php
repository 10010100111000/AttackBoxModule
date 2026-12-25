<?php
declare(strict_types=1);
function reset_db(): SQLite3 {
 static $db = null;
 if ($db instanceof SQLite3) return $db;
 $db = new SQLite3(__DIR__ . '/db.sqlite', SQLITE3_OPEN_READWRITE);
 $db->enableExceptions(true);
 return $db;
}
