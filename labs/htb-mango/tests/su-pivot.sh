#!/bin/bash
set -euo pipefail

actual="$(printf '%s\n' 't9KcS3>!0B#2' | runuser -u mango -- script -q -e -c "su - admin -c 'id -u'" /dev/null | tail -n1)"
test "$actual" = "4000000000"
echo "Mango to admin su pivot passed"
