#!/bin/sh
set -eu
cd /opt/strapi
exec /usr/local/bin/node /opt/strapi/node_modules/strapi/bin/strapi.js start
