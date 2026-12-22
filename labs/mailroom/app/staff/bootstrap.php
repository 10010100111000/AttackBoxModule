<?php
declare(strict_types=1);

require_once '/opt/mailroom/app/vendor/autoload.php';

function staff_db(): MongoDB\Database
{
    static $database = null;
    if ($database === null) {
        $client = new MongoDB\Client('mongodb://127.0.0.1:27017');
        $database = $client->selectDatabase('backend_panel');
    }
    return $database;
}

function staff_page(string $title, string $body): void
{
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8">';
    echo '<meta name="viewport" content="width=device-width, initial-scale=1">';
    echo '<title>' . htmlspecialchars($title, ENT_QUOTES, 'UTF-8') . ' - Staff Review Panel</title>';
    echo '<style>
      body{font:16px/1.5 system-ui,sans-serif;background:#f2f4f6;margin:0;color:#17212b}
      nav{background:#1c3040;color:white;padding:18px 5%}
      main{max-width:900px;margin:34px auto;padding:0 20px}
      .card{background:white;padding:24px;border:1px solid #dce3e8;border-radius:6px;margin:18px 0}
      input{display:block;width:100%;box-sizing:border-box;padding:10px;margin:8px 0 16px}
      button{padding:10px 18px;background:#1b6680;color:white;border:0}
      pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f6f8;padding:14px}
    </style></head><body><nav><strong>Mailroom Staff Review Panel</strong></nav><main>' . $body . '</main></body></html>';
}
