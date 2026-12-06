#!/bin/sh
set -eu

mkdir -p /run/sshd /run/nginx
if [ "${TTP_E2E:-0}" = "1" ]; then
  printf '\nSetEnv TF_CLI_ARGS_apply=-auto-approve\n' >> /etc/ssh/sshd_config
fi
ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd

su -s /bin/sh -c '
  cd /home/jeremy/docker/previous
  export DOCS_FLAG="$(cat /opt/previous/flags/web.txt)"
  export NEXTAUTH_URL="http://previous.test"
  export NEXTAUTH_URL_INTERNAL="http://127.0.0.1:3000"
  export NEXTAUTH_SECRET="previousjs-session-secret-for-local-training"
  export NODE_ENV="production"
  export PORT="3000"
  export HOSTNAME="127.0.0.1"
  exec node server.js
' www-data &

exec nginx -g "daemon off;"
