#!/bin/bash
set -euo pipefail

mysqladmin ping --silent >/dev/null 2>&1
curl -kfsS --max-time 5 https://127.0.0.1:8081/login.php | grep -qi 'rConfig Version 3.9.4'
curl -fsS --max-time 5 http://127.0.0.1/ | grep -Eiq 'Testing 123|Apache HTTP Server'

for port in 21 22 80 111 139 445 3306 8081; do
    timeout 2 bash -c ":</dev/tcp/127.0.0.1/$port" >/dev/null 2>&1
done

rpcinfo -p 127.0.0.1 >/dev/null 2>&1
