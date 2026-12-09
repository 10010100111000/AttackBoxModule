#!/bin/sh
set -eu
cd /opt/strapi/myapi
exec /usr/local/bin/node /opt/strapi/myapi/node_modules/strapi/bin/strapi.js start
