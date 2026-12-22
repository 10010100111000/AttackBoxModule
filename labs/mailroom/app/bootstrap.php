<?php
declare(strict_types=1);
require_once '/opt/mailroom/app/vendor/autoload.php';

function mailroom_db(): MongoDB\Database
{
    static $database = null;
    if ($database === null) {
        $client = new MongoDB\Client('mongodb://127.0.0.1:27017');
        $database = $client->selectDatabase('mailroom');
    }
    return $database;
}
function mailroom_h($value): string
{
    return htmlspecialchars((string)$value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
function mailroom_layout(string $title, string $body): void
{
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">';
    echo '<title>' . mailroom_h($title) . ' - Mailroom</title>';
    echo '<style>
      body{margin:0;background:#f4f6f8;color:#202833;font:16px/1.55 system-ui,sans-serif}
      header{background:#172b3a;color:#fff;padding:20px 5%;display:flex;justify-content:space-between;align-items:center}
      header a{color:#d9e8f1;text-decoration:none;margin-left:20px}
      main{max-width:980px;margin:36px auto;padding:0 22px}
      .card{background:#fff;border:1px solid #e0e6eb;border-radius:7px;padding:24px;margin:18px 0}
      .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
      input,textarea{display:block;width:100%;box-sizing:border-box;padding:11px;margin:8px 0 16px;border:1px solid #bfcbd4;border-radius:4px}
      button{background:#176b87;color:white;border:0;border-radius:4px;padding:11px 18px;cursor:pointer}
      .muted{color:#687985;font-size:.92rem}
      footer{text-align:center;color:#6b7780;padding:32px}
    </style></head><body>';
    echo '<header><div><strong>Mailroom</strong> <span class="muted">Enterprise Mail Services</span></div>';
    echo '<nav><a href="/">Home</a><a href="/services.php">Services</a><a href="/about.php">About</a><a href="/status.php">Status</a><a href="/contact.php">Contact</a></nav></header>';
    echo '<main>' . $body . '</main><footer>Mailroom Communications Ltd. · mailroom.trytopwn.test</footer></body></html>';
}
