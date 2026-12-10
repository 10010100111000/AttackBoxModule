#!/bin/sh
set -eu

strapi="/opt/strapi/myapi/node_modules/strapi-admin"
strapi_cli="/opt/strapi/myapi/node_modules/strapi/lib/commands/install.js"
strapi_bootstrap="/opt/strapi/myapi/config/functions/bootstrap.js"
bookshelf_sync="/opt/strapi/myapi/node_modules/bookshelf/lib/sync.js"

# Preserve the actual Bookshelf object-filter behavior and no seeded reset code.
grep -F '"version": "0.15.2"' /opt/strapi/myapi/node_modules/bookshelf/package.json
grep -F 'const whereAttributes = _.omitBy(attributes, _.isPlainObject);' "$bookshelf_sync"
! grep -E "resetPasswordToken|tokenField" "$strapi_bootstrap"
grep -F "findOne({ resetPasswordToken: code })" "$strapi/controllers/Auth.js"
grep -F "await execa('npm', ['run', 'strapi', '--', 'install', plugin]);" "$strapi/controllers/Admin.js"
! grep -F "Invalid plugin name" "$strapi/controllers/Admin.js"
grep -F 'const pluginArgs = plugins.map(name => `strapi-plugin-${name}@${version}`);' "$strapi_cli"
grep -F "await execa('npm', ['install', '--save', ...pluginArgs]);" "$strapi_cli"

# Confirm the actual Ignition solution implementation and exact locked package.
ignition="/home/developer/myproject/vendor/facade/ignition/src/Solutions/MakeViewVariableOptionalSolution.php"
grep -F "class MakeViewVariableOptionalSolution" "$ignition"
grep -F "file_put_contents(\$parameters['viewFile'], \$output)" "$ignition"
grep -A2 '"name": "facade/ignition"' /home/developer/myproject/composer.lock | grep -F '"version": "2.5.1"'

# Confirm the actual Monolog gadget classes and PHP PHAR stream wrapper are present.
monolog_handlers="/home/developer/myproject/vendor/monolog/monolog/src/Monolog/Handler"
test -f "$monolog_handlers/SyslogUdpHandler.php"
test -f "$monolog_handlers/BufferHandler.php"
grep -F 'class SyslogUdpHandler' "$monolog_handlers/SyslogUdpHandler.php"
grep -F 'class BufferHandler' "$monolog_handlers/BufferHandler.php"
php -r 'if (!in_array("phar", stream_get_wrappers(), true)) { exit(1); }'

echo "Original Strapi vulnerable handlers, Ignition 2.5.1, Monolog gadget prerequisites and PHP PHAR support fingerprints passed."

echo "Original Strapi vulnerable handlers and Ignition 2.5.1 implementation fingerprints passed."
