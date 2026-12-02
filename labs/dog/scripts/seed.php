<?php
// Use the upstream content API; no alternative routes or mock persistence.
define('BACKDROP_ROOT', '/var/www/html');
chdir(BACKDROP_ROOT);
$_SERVER['HTTP_HOST'] = 'localhost';
$_SERVER['REQUEST_URI'] = '/';
$_SERVER['SCRIPT_NAME'] = '/index.php';
$_SERVER['REMOTE_ADDR'] = '127.0.0.1';
require_once BACKDROP_ROOT . '/core/includes/bootstrap.inc';
backdrop_bootstrap(BACKDROP_BOOTSTRAP_FULL);

function dog_save_content($type, $title, $body, $existing = null) {
    $node = $existing ?: new Node(array('type' => $type, 'uid' => 1));
    $node->title = $title;
    $node->status = 1;
    $node->promote = $type === 'post' ? 1 : 0;
    $node->body = array(LANGUAGE_NONE => array(array(
        'value' => $body,
        'format' => 'filtered_html',
    )));
    $node->save();
}
function dog_find_content($type) {
    $nid = db_query('SELECT nid FROM {node} WHERE type = :type ORDER BY nid ASC', array(':type' => $type))->fetchField();
    return $nid ? node_load($nid) : null;
}
dog_save_content('post', 'A guide to daily dog walks', '<p>Choose a comfortable route and bring fresh water. Short walks are often a better starting point for young dogs.</p><p>Keep a regular schedule, allow time for sniffing, and adjust your route in hot weather.</p>', dog_find_content('post'));
dog_save_content('post', 'Preparing a home for a rescue dog', '<p>Set aside a quiet resting area before your new companion arrives. Introduce the household slowly and keep the first few days predictable.</p>');
dog_save_content('post', 'Simple enrichment for rainy afternoons', '<p>Hide treats in a folded towel, practice familiar cues, or rotate safe toys to keep indoor time interesting.</p>');
dog_save_content('post', 'Choosing a comfortable harness', '<p>Check the fit around the chest and shoulders, and inspect the straps regularly for wear.</p>');
dog_save_content('page', 'About', '<p>Dog Blog is a small community for people who enjoy life with dogs. We share everyday care tips and practical ideas for new owners.</p><p>Contact the editorial team at support@example.invalid.</p>', dog_find_content('page'));
if (module_exists('search')) {
    user_role_grant_permissions(BACKDROP_ANONYMOUS_ROLE, array('search content'));
    user_role_grant_permissions(BACKDROP_AUTHENTICATED_ROLE, array('search content'));
}
backdrop_flush_all_caches();
if (module_exists('search')) {
    search_cron();
}
print "Native blog content seeded.\n";
