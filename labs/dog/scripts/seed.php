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
    return $node;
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

/*
 * Normal editorial inventory beyond the core walkthrough. These are real
 * published Backdrop nodes and can be searched, edited, and commented on using
 * the upstream CMS. Nothing here is an alternate authentication or API path.
 */
dog_save_content('post', 'Helping a new puppy settle in', '<p>Introduce one room at a time and leave a soft bed in a quiet corner. Keep the daily schedule predictable and give the puppy time to explore.</p><p>Short training games and calm rewards help develop confidence without overstimulation.</p>');
dog_save_content('post', 'Planning a dog-friendly weekend', '<p>Choose paths with shade and water access, then check local leash rules before leaving. Bring waste bags and make regular breaks part of the plan.</p><p>For group walks, share the meeting place and expected route ahead of time.</p>');
dog_save_content('post', 'Questions to ask before adoption', '<p>Ask about activity needs, grooming, health history, and compatibility with other animals. A good match depends on your household routine as much as appearance.</p><p>Prepare a feeding station and arrange a veterinary appointment after adoption.</p>');
dog_save_content('post', 'Indoor activities for active dogs', '<p>Try simple scent games, puzzle feeders, and short reward-based training sessions. Introduce new toys gradually and check them for wear.</p><p>Rotate a small selection of games so each remains interesting.</p>');

$faq = dog_save_content('page', 'Frequently Asked Questions',
    '<h2>Can I submit a story?</h2><p>Registered contributors can draft an article in the content editor. The editorial team reviews community submissions before publishing.</p>'
    . '<h2>How do I find a care topic?</h2><p>Use the site search to find articles about walking, adoption, and enrichment.</p>'
    . '<h2>Can I change my account details?</h2><p>Sign in and use the native account profile form. You can also request a password reset from the login screen. Reset messages are captured in the local training inbox at <a href="/mail/">/mail/</a>.</p>');
$guidelines = dog_save_content('page', 'Community Guidelines',
    '<p>Share practical experiences respectfully and avoid posting personal contact details in comments.</p>'
    . '<p>Medical concerns should be discussed with a qualified veterinarian. The blog is a community resource rather than a substitute for professional advice.</p>'
    . '<p>For editorial enquiries use support@example.invalid.</p>');

/* Link actual CMS pages into the upstream main menu. */
foreach (array('FAQ' => $faq, 'Community' => $guidelines) as $label => $page) {
    $path = 'node/' . $page->nid;
    $existing = db_query('SELECT mlid FROM {menu_links} WHERE menu_name = :menu AND link_path = :path',
        array(':menu' => 'main-menu', ':path' => $path))->fetchField();
    if (!$existing) {
        $link = array('menu_name' => 'main-menu', 'link_path' => $path, 'link_title' => $label);
        menu_link_save($link);
    }
}
if (module_exists('search')) {
    user_role_grant_permissions(BACKDROP_ANONYMOUS_ROLE, array('search content'));
    user_role_grant_permissions(BACKDROP_AUTHENTICATED_ROLE, array('search content'));
}
backdrop_flush_all_caches();
if (module_exists('search')) {
    search_cron();
}
print "Native blog content seeded.\n";
