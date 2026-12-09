#!/bin/sh
set -eu

strapi="/opt/strapi/myapi/node_modules/strapi-admin"

# Keep the original affected Strapi handlers; no imitation API is accepted.
grep -F "findOne({ resetPasswordToken: code })" "$strapi/controllers/Auth.js"
grep -F "await execa('npm', ['run', 'strapi', '--', 'install', plugin]);" "$strapi/controllers/Admin.js"
! grep -F "Invalid plugin name" "$strapi/controllers/Admin.js"

# Confirm the actual Ignition solution implementation and exact locked package.
ignition="/home/developer/myproject/vendor/facade/ignition/src/Solutions/MakeViewVariableOptionalSolution.php"
grep -F "class MakeViewVariableOptionalSolution" "$ignition"
grep -F "file_put_contents(\$parameters['viewFile'], \$output)" "$ignition"
grep -A2 '"name": "facade/ignition"' /home/developer/myproject/composer.lock | grep -F '"version": "2.5.1"'

echo "Original Strapi vulnerable handlers and Ignition 2.5.1 implementation fingerprints passed."
