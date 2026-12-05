<?php
declare(strict_types=1);

$configPath = '/var/www/forum/inc/config.php';
if (!is_file($configPath)) {
    fwrite(STDERR, "MyBB config not found\n");
    exit(1);
}
require $configPath;
$dbConfig = $config['database'];
$db = new mysqli(
    $dbConfig['hostname'],
    $dbConfig['username'],
    $dbConfig['password'],
    $dbConfig['database']
);
$db->set_charset('utf8mb4');

$exists = $db->query("SELECT tid FROM mybb_threads WHERE subject='API proxy history — role endpoint investigation' LIMIT 1");
if ($exists && $exists->num_rows > 0) {
    echo "MyBB forum seed: already present\n";
    exit(0);
}

$now = time();
$token = base64_decode('ZGRhYzYyYTI4MjU0NTYxMDAxMjc3NzI3Y2IzOTdiYWY=');
$request = "POST /set/role/admin HTTP/1.1\r\n"
    . "Host: collect.htb\r\n"
    . "Content-Type: application/x-www-form-urlencoded\r\n"
    . "User-Agent: Burp Suite Professional\r\n"
    . "Connection: close\r\n\r\n"
    . "token=" . $token;
$burp = '<?xml version="1.0"?>' . "\n"
    . '<items burpVersion="2022.10" exportTime="2022-12-02T16:18:24Z">' . "\n"
    . '  <item>' . "\n"
    . '    <time>' . $now . '</time>' . "\n"
    . '    <url><![CDATA[http://collect.htb/set/role/admin]]></url>' . "\n"
    . '    <host ip="10.10.11.192">collect.htb</host>' . "\n"
    . '    <port>80</port><protocol>http</protocol><method>POST</method>' . "\n"
    . '    <path>/set/role/admin</path>' . "\n"
    . '    <request base64="true">' . base64_encode($request) . '</request>' . "\n"
    . '    <response base64="true">' . base64_encode("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n{\"status\":\"role updated\"}") . '</response>' . "\n"
    . '  </item>' . "\n"
    . '</items>' . "\n";
file_put_contents('/var/www/forum/uploads/proxy_history.txt', $burp);
chmod('/var/www/forum/uploads/proxy_history.txt', 0644);

$subject = 'API proxy history — role endpoint investigation';
$message = "Hi team,\n\nI attached the Burp proxy history from the internal API integration test. The capture includes the request Victor used while troubleshooting the role-management endpoint. Please review the sequence before we rotate the integration token.\n\n[attachment=1]\n\n— Victor";
$uid = 1;
$username = 'forumadmin';
$forumId = 2;

$stmt = $db->prepare("INSERT INTO mybb_threads (fid,subject,uid,username,dateline,firstpost,lastpost,lastposter,lastposteruid,visible,attachmentcount) VALUES (?,?,?,?,?,?,?,?,?,1,1)");
$zero = 0;
$stmt->bind_param('isisiiisi', $forumId, $subject, $uid, $username, $now, $zero, $now, $username, $uid);
$stmt->execute();
$tid = $db->insert_id;

$stmt = $db->prepare("INSERT INTO mybb_posts (tid,replyto,fid,subject,uid,username,dateline,message,visible) VALUES (?,0,?,?,?,?,?,?,1)");
$stmt->bind_param('iisisis', $tid, $forumId, $subject, $uid, $username, $now, $message);
$stmt->execute();
$pid = $db->insert_id;
$db->query("UPDATE mybb_threads SET firstpost=" . (int)$pid . " WHERE tid=" . (int)$tid);

$filename = 'proxy_history.txt';
$filetype = 'text/plain';
$filesize = strlen($burp);
$attachname = 'proxy_history.txt';
$stmt = $db->prepare("INSERT INTO mybb_attachments (pid,posthash,uid,filename,filetype,filesize,attachname,downloads,dateuploaded,visible) VALUES (?,'',?,?,?,?,?,0,?,1)");
$stmt->bind_param('iissisi', $pid, $uid, $filename, $filetype, $filesize, $attachname, $now);
$stmt->execute();
$aid = $db->insert_id;

$db->query("UPDATE mybb_posts SET message=REPLACE(message,'[attachment=1]','[attachment=" . (int)$aid . "]') WHERE pid=" . (int)$pid);
$db->query("UPDATE mybb_threads SET attachmentcount=1 WHERE tid=" . (int)$tid);
$stmt = $db->prepare("UPDATE mybb_forums SET threads=threads+1,posts=posts+1,lastpost=?,lastposter=?,lastposteruid=?,lastposttid=?,lastpostsubject=? WHERE fid=?");
$stmt->bind_param('isiisi', $now, $username, $uid, $tid, $subject, $forumId);
$stmt->execute();
$db->query("UPDATE mybb_users SET threadnum=threadnum+1,postnum=postnum+1,lastpost=" . (int)$now . " WHERE uid=1");

echo "MyBB forum thread and Burp attachment seed: PASS (thread {$tid}, post {$pid}, attachment {$aid})\n";
