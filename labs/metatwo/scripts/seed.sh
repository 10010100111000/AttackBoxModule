#!/bin/sh
set -eu
WP=/var/www/metapress.htb/blog
STATE=/var/lib/metatwo
SECRET_DIR=/run/metatwo-secrets
METATWO_FTP_USER="$(cat "$SECRET_DIR/ftp-user")"
METATWO_FTP_PASSWORD="$(cat "$SECRET_DIR/ftp-password")"
METATWO_WP_ADMIN_PASSWORD="$(cat "$SECRET_DIR/wp-admin-password")"
METATWO_WP_MANAGER_PASSWORD="$(cat "$SECRET_DIR/wp-manager-password")"
mkdir -p "$STATE"
rm -f "$STATE/wordpress-ready"
i=0
until mysqladmin ping --silent >/dev/null 2>&1; do
  i=$((i+1))
  [ "$i" -lt 90 ] || { echo 'MariaDB not ready' >&2; exit 1; }
  sleep 1
done
if [ -f "$STATE/seeded" ]; then
  touch "$STATE/wordpress-ready"
  if ! /usr/local/sbin/metatwo-runtime-checks; then
    rm -f "$STATE/wordpress-ready"
    exit 1
  fi
  exit 0
fi
mysql -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS blog CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'blog'@'localhost' IDENTIFIED BY '635Aq@TdqrCwXFUZ';
CREATE USER IF NOT EXISTS 'blog'@'127.0.0.1' IDENTIFIED BY '635Aq@TdqrCwXFUZ';
GRANT ALL PRIVILEGES ON blog.* TO 'blog'@'localhost';
GRANT ALL PRIVILEGES ON blog.* TO 'blog'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
if [ ! -f "$WP/wp-config.php" ]; then
  cp "$WP/wp-config-sample.php" "$WP/wp-config.php"
  sed -i -e 's/database_name_here/blog/g' -e 's/username_here/blog/g' -e 's/password_here/635Aq@TdqrCwXFUZ/g' "$WP/wp-config.php"
  chown www-data:www-data "$WP/wp-config.php"
  chmod 0640 "$WP/wp-config.php"
fi
wp_cmd() { runuser -u www-data -- wp --path="$WP" "$@"; }
# The PHP-FPM image and Debian MariaDB package do not share a guaranteed Unix socket path.
# Use loopback TCP for the database connection while preserving the original DB/schema.
wp_cmd config set DB_HOST 127.0.0.1 --type=constant
# Keep the credentials disclosed by the intended wp-config.php file-read path
# synchronized with the actual FTP service account on every boot. WP-CLI
# safely quotes these values as PHP strings; never interpolate into PHP code.
: "${METATWO_FTP_USER:?FTP user is required}"
: "${METATWO_FTP_PASSWORD:?FTP password is required}"
wp_cmd config set FS_METHOD ftpext --type=constant
wp_cmd config set FTP_USER "$METATWO_FTP_USER" --type=constant
wp_cmd config set FTP_PASS "$METATWO_FTP_PASSWORD" --type=constant >/dev/null
wp_cmd config set FTP_HOST ftp.metapress.htb --type=constant
# The FTP account is jailed at /var/www/metapress.htb; WordPress lives in blog/.
wp_cmd config set FTP_BASE 'blog/' --type=constant
wp_cmd config set FTP_SSL false --raw --type=constant
if ! wp_cmd core is-installed >/dev/null 2>&1; then
  : "${METATWO_WP_ADMIN_PASSWORD:?First boot requires METATWO_WP_ADMIN_PASSWORD}"
  # Pass the first-boot secret without WP-CLI's interactive prompt, which
  # otherwise echoes the password into Supervisor/Docker logs.
  wp_cmd core install \
    --url="http://${METATWO_HOST:-127.0.0.1}" \
    --title="MetaTwo Booking" --admin_user=admin \
    --admin_password="$METATWO_WP_ADMIN_PASSWORD" \
    --admin_email=admin@metatwo.local --skip-email --quiet
fi
wp_cmd config set WP_AUTO_UPDATE_CORE false --raw --type=constant
wp_cmd config set AUTOMATIC_UPDATER_DISABLED true --raw --type=constant
wp_cmd config set DISALLOW_FILE_EDIT true --raw --type=constant
wp_cmd theme activate twentytwentyone
wp_cmd option update timezone_string 'UTC'
wp_cmd plugin activate bookingpress-appointment-booking
wp_cmd plugin is-active bookingpress-appointment-booking >/dev/null
# BookingPress creates its default thank-you page during activation and stores
# its absolute permalink. Activation runs under WP-CLI, where HTTP_HOST is
# absent, so that value would be frozen as http://127.0.0.1/ and break clients
# reaching the target through a mapped IP:port. Keep the redirect same-origin.
wp_cmd eval '
global $BookingPress;
if (!is_object($BookingPress) || !method_exists($BookingPress, "bookingpress_update_settings")) {
  fwrite(STDERR, "BookingPress settings API is unavailable\\n");
  exit(1);
}
$BookingPress->bookingpress_update_settings("redirect_url_after_booking_approved", "general_setting", "/thank-you/");
$BookingPress->bookingpress_update_settings("redirect_url_after_booking_pending", "general_setting", "/thank-you/");
'
# The activation-created confirmation page also embeds an absolute plugin
# asset URL based on the CLI fallback host. Make internal page assets relative
# so the confirmation view works through the actual target IP:port.
wp_cmd eval '
$pages = get_posts(array("post_type" => "page", "post_status" => "any", "numberposts" => -1));
foreach ($pages as $page) {
  $content = get_post_field("post_content", $page->ID);
  $fixed = str_replace("http://127.0.0.1/", "/", $content);
  if ($fixed !== $content) {
    wp_update_post(array("ID" => $page->ID, "post_content" => $fixed));
  }
}
'
install -d -o www-data -g www-data -m 0755 "$WP/wp-content/uploads"
# BookingPress activation creates the tables, but it does not create a usable
# public appointment catalog. Seed one real category, one service, and weekly
# availability through the plugin's own schema.
wp_cmd db query "INSERT INTO wp_bookingpress_categories (bookingpress_category_name, bookingpress_category_position, bookingpress_categorydate_created)
  SELECT 'Startup sessions', 1, UTC_TIMESTAMP()
  WHERE NOT EXISTS (SELECT 1 FROM wp_bookingpress_categories WHERE bookingpress_category_name = 'Startup sessions');"
wp_cmd db query "INSERT INTO wp_bookingpress_services
  (bookingpress_category_id, bookingpress_service_name, bookingpress_service_price,
   bookingpress_service_duration_val, bookingpress_service_duration_unit,
   bookingpress_service_description, bookingpress_service_position, bookingpress_servicedate_created)
  SELECT c.bookingpress_category_id, 'Startup meeting', 0, 30, 'm',
         'Join us, we will celebrate our startup!', 1, UTC_TIMESTAMP()
  FROM wp_bookingpress_categories c
  WHERE c.bookingpress_category_name = 'Startup sessions'
    AND NOT EXISTS (SELECT 1 FROM wp_bookingpress_services WHERE bookingpress_service_name = 'Startup meeting');"
# BookingPress hides disabled services from the public wizard. Older
# releases use a service-enabled column; populate it explicitly rather
# than relying on a database default when inserting a service with SQL.
if wp_cmd db query "SHOW COLUMNS FROM wp_bookingpress_services LIKE 'bookingpress_service_enabled';" --skip-column-names | grep -q 'bookingpress_service_enabled'; then
  wp_cmd db query "UPDATE wp_bookingpress_services SET bookingpress_service_enabled = 1 WHERE bookingpress_service_name = 'Startup meeting';"
fi
for day in monday tuesday wednesday thursday friday; do
  wp_cmd db query "INSERT INTO wp_bookingpress_default_workhours
    (bookingpress_workday_key, bookingpress_start_time, bookingpress_end_time, bookingpress_is_break)
    SELECT '$day', '09:00:00', '17:00:00', 0
    WHERE NOT EXISTS (SELECT 1 FROM wp_bookingpress_default_workhours
      WHERE bookingpress_workday_key = '$day' AND bookingpress_is_break = 0);"
done
[ "$(wp_cmd db query "SELECT COUNT(*) FROM wp_bookingpress_services WHERE bookingpress_service_name = 'Startup meeting';" --skip-column-names)" -ge 1 ] || { echo 'BookingPress service seed failed' >&2; exit 1; }
: "${METATWO_WP_MANAGER_PASSWORD:?First boot requires METATWO_WP_MANAGER_PASSWORD}"
if ! wp_cmd user get manager --field=ID >/dev/null 2>&1; then
  wp_cmd user create manager manager@metatwo.local --role=author --user_pass="$METATWO_WP_MANAGER_PASSWORD" >/dev/null
fi
wp_cmd option update users_can_register 0
wp_cmd option update permalink_structure '/%postname%/'
events_content='<h2>Startup meeting</h2><p>Book a 30-minute startup meeting with the MetaPress team. Appointments are available Monday through Friday, 09:00–17:00 UTC.</p>[bookingpress_form]'
page_id=$(wp_cmd post list --post_type=page --post_status=any --name=events --field=ID | head -n 1)
if [ -z "$page_id" ]; then
  page_id=$(wp_cmd post create --post_type=page --post_status=publish \
    --post_title='Events' --post_name=events \
    --post_content="$events_content" --porcelain)
else
  wp_cmd post update "$page_id" --post_status=publish --post_content="$events_content" >/dev/null
fi
wp_cmd option update show_on_front posts
wp_cmd option update blogname 'MetaPress'
wp_cmd option update blogdescription 'MetaPress — news and events'
wp_cmd option update default_comment_status open
# WordPress ships a sample post; replace it with a believable editorial homepage.
sample_id=$(wp_cmd post list --post_type=post --post_status=any --name=hello-world --field=ID | head -n 1)
if [ -n "$sample_id" ]; then
  wp_cmd post delete "$sample_id" --force >/dev/null
fi
create_post() {
  slug=$1
  title=$2
  body=$3
  existing=$(wp_cmd post list --post_type=post --post_status=any --name="$slug" --field=ID | head -n 1)
  if [ -z "$existing" ]; then
    wp_cmd post create --post_type=post --post_status=publish --post_name="$slug" \
      --post_title="$title" --post_content="$body" >/dev/null
  fi
}
create_post 'welcome-to-metapress' 'Welcome to MetaPress' \
  '<p>Welcome to MetaPress, a space for community updates, news, and upcoming events.</p><p>Looking to join us? Check the <a href="/events/">events page</a> for available appointments.</p>'
create_post 'upcoming-community-events' 'Upcoming community events' \
  '<p>Our calendar is open for upcoming community sessions. We welcome new visitors and returning members.</p><p>Reserve an available time through the <a href="/events/">booking form</a>. You will receive a confirmation when your appointment is submitted.</p>'
create_post 'a-note-from-our-team' 'A note from our team' \
  '<p>We are preparing a new season of activities and keeping the schedule up to date. Visit this blog for announcements and event information.</p><p>If you need to change an appointment, please contact the organizer using the details supplied with your booking.</p>'
about_id=$(wp_cmd post list --post_type=page --post_status=any --name=about --field=ID | head -n 1)
if [ -z "$about_id" ]; then
  about_id=$(wp_cmd post create --post_type=page --post_status=publish --post_name=about \
    --post_title='About' --post_content='<p>MetaPress shares news and hosts community events. Browse the latest posts or book a place at an upcoming session.</p>' --porcelain)
fi
menu_id=$(wp_cmd menu list --fields=term_id,name --format=csv | awk -F, '$2=="Primary" {print $1; exit}')
if [ -z "$menu_id" ]; then
  menu_id=$(wp_cmd menu create 'Primary' --porcelain)
fi
if ! wp_cmd menu item list "$menu_id" --fields=title --format=csv | grep -qx 'Events'; then
  wp_cmd menu item add-post "$menu_id" "$page_id" --title=Events >/dev/null
fi
if ! wp_cmd menu item list "$menu_id" --fields=title --format=csv | grep -qx 'About'; then
  wp_cmd menu item add-post "$menu_id" "$about_id" --title=About >/dev/null
fi
wp_cmd menu location assign "$menu_id" primary >/dev/null
wp_cmd rewrite flush --hard >/dev/null
# Fail the seed if the public business surface was not actually rendered.
rendered_events=$(wp_cmd post get "$page_id" --field=post_content)
echo "$rendered_events" | grep -Fq '[bookingpress_form]'
wp_cmd option get blogname | grep -Fxq 'MetaPress'
# Use the lab's incoming IP/hostname for browser links and login redirects.
# WP-CLI has no HTTP_HOST, so keep a loopback fallback for maintenance.
wp_cmd config set WP_HOME "'http://' . (\$_SERVER['HTTP_HOST'] ?? '127.0.0.1')" --raw --type=constant
wp_cmd config set WP_SITEURL "'http://' . (\$_SERVER['HTTP_HOST'] ?? '127.0.0.1')" --raw --type=constant
# Preserve the real wp-config.php values while keeping the base64 XXE callback
# below libxml's practical external-URI length limit.
php -r '
$path = $argv[1];
$tokens = token_get_all(file_get_contents($path));
$compact = "";
foreach ($tokens as $token) {
    if (is_array($token)) {
        if ($token[0] === T_COMMENT || $token[0] === T_DOC_COMMENT) {
            $compact .= str_repeat("\n", substr_count($token[1], "\n"));
        } else {
            $compact .= $token[1];
        }
    } else {
        $compact .= $token;
    }
}
file_put_contents($path, $compact);
' "$WP/wp-config.php"
chown www-data:www-data "$WP/wp-config.php"
chmod 0640 "$WP/wp-config.php"
php -l "$WP/wp-config.php" >/dev/null
config_bytes=$(wc -c < "$WP/wp-config.php")
[ "$config_bytes" -le 2800 ] || { echo "wp-config.php too large for XXE callback: $config_bytes bytes" >&2; exit 1; }
touch "$STATE/wordpress-ready"
echo 'MetaTwo WordPress booking site initialized'
if ! /usr/local/sbin/metatwo-runtime-checks; then
  rm -f "$STATE/wordpress-ready"
  exit 1
fi
touch "$STATE/seeded"
