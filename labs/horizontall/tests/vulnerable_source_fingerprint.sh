#!/bin/sh
set -eu

container="${1:-horizontall-ci}"

docker exec "$container" sh -eu -c '
  strapi="/opt/strapi/myapi/node_modules/strapi-admin"

  # Keep the original, affected Strapi handlers. Do not replace them with a
  # custom reset or command-execution route.
  grep -F "findOne({ resetPasswordToken: code })" "$strapi/controllers/Auth.js"
  grep -F "await execa(\x27npm\x27, [\x27run\x27, \x27strapi\x27, \x27--\x27, \x27install\x27, plugin]);" "$strapi/controllers/Admin.js"
  ! grep -F "Invalid plugin name" "$strapi/controllers/Admin.js"

  # Confirm the actual vulnerable Ignition solution implementation and locked
  # dependency are in the Laravel application, not a look-alike route.
  grep -F "class MakeViewVariableOptionalSolution" /home/developer/myproject/vendor/facade/ignition/src/Solutions/MakeViewVariableOptionalSolution.php
  grep -F "file_put_contents(\$parameters[\x27viewFile\x27], \$output)" /home/developer/myproject/vendor/facade/ignition/src/Solutions/MakeViewVariableOptionalSolution.php
  grep -A2 "\x22name\x22: \x22facade/ignition\x22" /home/developer/myproject/composer.lock | grep -F "\x22version\x22: \x222.5.1\x22"
'

echo "Original Strapi vulnerable handlers and Ignition 2.5.1 implementation fingerprints passed."
