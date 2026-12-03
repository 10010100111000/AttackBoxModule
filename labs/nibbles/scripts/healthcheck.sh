#!/bin/sh
set -eu
test -s /var/www/localhost/htdocs/nibbleblog/content/private/users.xml
test -s /home/nibbler/user.txt
test -s /root/root.txt
base=http://127.0.0.1
cms="$base/nibbleblog"
get() { wget -q -T 3 -O - "$1"; }
root=$(get "$base/")
case "$root" in *"Hello world!"*) : ;; *) exit 1 ;; esac
blog=$(get "$cms/")
case "$blog" in *"Nibbleblog"*) : ;; *) exit 1 ;; esac
case "$blog" in *"nibbles.trytopwn.test/nibbleblog/"*) : ;; *) exit 1 ;; esac
case "$blog" in *"127.0.0.1"*) exit 1 ;; *) : ;; esac
case "$blog" in *"nibbles.trytopwn.test/nibbleblog/"*) : ;; *) exit 1 ;; esac
case "$blog" in *"127.0.0.1"*) exit 1 ;; *) : ;; esac
case "$blog" in *"Music"*) : ;; *) exit 1 ;; esac
case "$blog" in *"Videos"*) : ;; *) exit 1 ;; esac
category=$(get "$cms/index.php?controller=blog&action=view&category=music")
case "$category" in *"There are no posts"*) : ;; *) exit 1 ;; esac
css=$(get "$cms/themes/simpler/css/main.css")
case "$css" in *"blog-head"*) : ;; *) exit 1 ;; esac
js=$(get "$cms/admin/js/jquery/jquery.js")
case "$js" in *"jQuery v2.1.0"*) : ;; *) exit 1 ;; esac
feed=$(get "$cms/feed.php")
case "$feed" in *"<feed"*) : ;; *) exit 1 ;; esac
case "$feed" in *"nibbles.trytopwn.test"*) : ;; *) exit 1 ;; esac
case "$feed" in *"nibbles.trytopwn.test"*) : ;; *) exit 1 ;; esac
sitemap=$(get "$cms/sitemap.php")
case "$sitemap" in *"<urlset"*) : ;; *) exit 1 ;; esac
case "$sitemap" in *"nibbles.trytopwn.test"*) : ;; *) exit 1 ;; esac
case "$sitemap" in *"nibbles.trytopwn.test"*) : ;; *) exit 1 ;; esac
page=$(get "$cms/admin.php")
case "$page" in *Nibbleblog*) : ;; *) exit 1 ;; esac
pidof sshd >/dev/null
