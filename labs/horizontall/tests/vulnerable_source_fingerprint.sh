#!/bin/sh
set -eu

strapi="/opt/strapi/myapi/node_modules/strapi-admin"
strapi_cli="/opt/strapi/myapi/node_modules/strapi/lib/commands/install.js"
strapi_bootstrap="/opt/strapi/myapi/config/functions/bootstrap.js"

# Keep the original reset flaw and avoid seeding a predictable recovery code.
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

echo "Original Strapi vulnerable handlers and Ignition 2.5.1 implementation fingerprints passed."
