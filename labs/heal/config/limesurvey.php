<?php

return array(
    'components' => array(
        'db' => array(
            'connectionString' => 'pgsql:host=127.0.0.1;port=5432;user=db_user;password=AdmiDi0_pA$$w0rd;dbname=survey;',
            'emulatePrepare' => true,
            'username' => 'db_user',
            'password' => 'AdmiDi0_pA$$w0rd',
            'charset' => 'utf8',
            'tablePrefix' => 'lime_',
        ),
        'session' => array(
            'sessionName' => 'LS-ZNIDJBOXUNKXWTIP',
        ),
        'urlManager' => array(
            'urlFormat' => 'path',
            'rules' => require('routes.php'),
            'showScriptName' => true,
        ),
    ),
    'config' => array(
        'rootdir' => '/var/www/limesurvey',
        'uploaddir' => '/var/www/limesurvey/upload',
        'tempdir' => '/var/www/limesurvey/tmp',
        'debug' => 0,
        'debugsql' => 0,
        'publicurl' => 'http://take-survey.heal.ttp',
        'adminEmail' => 'ralph@heal.ttp',
        'sitename' => 'Heal Feedback Survey',
        'defaultlang' => 'en',
        'RPCInterface' => 'json',
        'rpc_publish_api' => true,
        'disablePluginUpload' => false,
        'usePluginWhitelist' => false,
    ),
);
