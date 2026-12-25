UPDATE version SET cacti='1.2.26';
UPDATE settings SET value='1' WHERE name='auth_method';
UPDATE user_auth
SET password='$2y$10$tjPSsSP6UovL3OTNeam4Oe24TSRuSRRApmqf5vPinSer3mDuyG90G',
    email_address='marcus@monitorsthree.ttp',
    must_change_password='',
    password_change='',
    show_tree='on', show_list='on', show_preview='on', graph_settings='on',
    enabled='on',
    reset_perms=436423766
WHERE username='admin';

UPDATE user_auth
SET password='$2y$10$SO8woUvjSFMr1CDo8O3cz.S6uJoqLaTe6/mvIcUuXzKsATo77nLHu',
    email_address='guest@monitorsthree.ttp',
    must_change_password='', password_change='',
    show_tree='on', show_list='on', show_preview='on', graph_settings='',
    login_opts=1, policy_graphs=1, policy_trees=1, policy_hosts=1,
    policy_graph_templates=1, enabled='', reset_perms=3774379591
WHERE username='guest';

INSERT INTO user_auth (
 id, username, password, realm, full_name, email_address,
 must_change_password, password_change, show_tree, show_list, show_preview,
 graph_settings, login_opts, policy_graphs, policy_trees, policy_hosts,
 policy_graph_templates, enabled, lastchange, lastlogin, password_history,
 locked, failed_attempts, lastfail, reset_perms
) VALUES (
 4, 'marcus',
 '$2y$10$Fq8wGXvlM3Le.5LIzmM9weFs9s6W2i1FLg3yrdNGmkIaxo79IBjtK',
 0, 'Marcus', 'marcus@monitorsthree.ttp',
 '', 'on', 'on', 'on', 'on', 'on', 1, 1, 1, 1, 1, 'on',
 -1, -1, '-1', '', 0, 0, 1677427318
)
ON DUPLICATE KEY UPDATE
 password=VALUES(password), full_name=VALUES(full_name),
 email_address=VALUES(email_address), must_change_password='',
 password_change='on', show_tree='on', show_list='on', show_preview='on',
 graph_settings='on', enabled='on', reset_perms=1677427318;

FLUSH PRIVILEGES;
