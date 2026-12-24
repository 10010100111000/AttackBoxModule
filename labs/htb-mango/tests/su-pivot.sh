#!/bin/bash
set -euo pipefail

actual="$(printf '%s\n' 't9KcS3>!0B#2' | runuser -u mango -- script -q -c "su - admin -c 'id -u'" /dev/null | grep -oE '4000000000$' | tail -n1)"
test "$actual" = "4000000000"
echo "Mango to admin su pivot passed"
