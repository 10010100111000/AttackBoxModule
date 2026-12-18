#!/bin/sh
set -eu

# The release Flag is baked into the image. Startup must never accept a
# runtime override or generate a replacement value.
test -s /home/ruby/user.txt
test "$(stat -c '%U:%G:%a' /home/ruby/user.txt)" = "ruby:ruby:400"

cd /app
exec su -s /bin/sh ruby -c 'exec ruby /app/app.rb'
