#!/usr/bin/env bash
set -u
cd /opt/app/static/assets/images
: > metadata.log
for image in *.jpg; do
    /usr/bin/magick identify "$image" >> metadata.log 2>&1
done
