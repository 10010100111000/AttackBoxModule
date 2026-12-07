#!/usr/bin/env bash
set -euo pipefail
/usr/bin/mysql --protocol=tcp -h127.0.0.1 -uchef -p3wDo7gSRZIwIHRxZ! yummy_db < /data/scripts/sqlappointments.sql
