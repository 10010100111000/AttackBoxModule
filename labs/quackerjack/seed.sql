UPDATE users
SET password = 'dc40b85276a1f4d7cb35f154236aa1b2',
    email = 'admin@quackerjack.local',
    status = 1
WHERE username = 'admin';

UPDATE settings
SET fileLocation = '/home/rconfig/data/',
    timeZone = 'UTC'
WHERE id = 1;

DELETE FROM snippets
WHERE snippetName = 'Legacy interface maintenance';

INSERT INTO snippets (snippetName, snippetDesc, snippet)
VALUES (
    'Legacy interface maintenance',
    'Archived network configuration excerpt from the migration window',
    CONCAT(
        '! Legacy network configuration fragment\n',
        'interface Vlan12\n',
        ' description Warehouse management network\n',
        ' ip address 192.0.2.12 255.255.255.0\n',
        ' no shutdown\n',
        '!\n',
        '! Archived maintenance token: __WEB_FLAG__\n'
    )
);
