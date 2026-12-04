<?php
$config = [];

$config['db_dsnw'] = 'mysql://roundcube:RCDBPass2025@localhost/roundcube';
$config['imap_host'] = '127.0.0.1:143';
$config['smtp_host'] = '127.0.0.1:587';
$config['smtp_user'] = '%u';
$config['smtp_pass'] = '%p';
$config['support_url'] = 'mailto:helpdesk@outbound.test';
$config['product_name'] = 'Outbound Mail';
$config['des_key'] = 'rcmail-!24ByteDESkey*Str';
$config['plugins'] = [
    'archive',
    'zipdownload',
];
$config['skin'] = 'elastic';
$config['default_host'] = '127.0.0.1';
$config['smtp_server'] = '127.0.0.1';
$config['mail_domain'] = 'outbound.test';
$config['session_lifetime'] = 525600;
$config['temp_dir'] = '/var/www/roundcube/temp/';
$config['log_dir'] = '/var/www/roundcube/logs/';
$config['log_driver'] = 'file';
$config['enable_installer'] = false;
$config['auto_create_user'] = true;
$config['language'] = 'en_US';
