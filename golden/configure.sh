#!/usr/bin/env bash
# Executed inside the freshly bootstrapped image by build.sh.
set -Eeuo pipefail
PHASE=preflight
on_error() {
  local rc=$1 line=$2 command=$3
  trap - ERR
  printf '\\n::error::golden/configure.sh failed: phase=%s line=%s exit=%s\\nCommand: %s\\n' "$PHASE" "$line" "$rc" "$command" >&2
  id >&2 || true
  df -h / /home >&2 || true
  for f in /var/log/apt/term.log /var/log/apt/history.log /var/log/dpkg.log; do
    if [[ -f $f ]]; then echo "--- tail: $f" >&2; tail -n 30 "$f" >&2 || true; fi
  done
  if [[ -f /home/box/.java/.userPrefs/burp/prefs.xml ]]; then
    python3 - <<'PY' >&2
import xml.etree.ElementTree as ET
p='/home/box/.java/.userPrefs/burp/prefs.xml'
try:
 r=ET.parse(p).getroot()
 for e in r.findall('entry'): print('Burp preference:',e.get('key'),'present=',bool(e.get('value')),'length=',len(e.get('value') or ''))
except Exception as e: print('Could not inspect Burp preference metadata:',e)
PY
  fi
  exit "$rc"
}
trap 'on_error "$?" "$LINENO" "$BASH_COMMAND"' ERR
phase() { PHASE=$1; printf '\\n========== GOLDEN CONFIGURE: %s ==========\\n' "$PHASE"; }
PAYLOAD=/tmp/attackbox-build
[[ -r "$PAYLOAD/packages.txt" && -r "$PAYLOAD/chromium-policy.json" && -r "$PAYLOAD/mate-defaults.ini" && -r "$PAYLOAD/attackbox.layout" ]] || {
  echo 'Run this script through golden/build.sh inside the build rootfs' >&2
  exit 1
}
phase 'create-box-account-and-sudo-policy'
# Let account tools enforce UID/GID uniqueness and maintain shadow/gshadow.
# Desktop defaults live in the system dconf database; each learner starts with
# a fresh user database rather than a precompiled copy that overrides them.
# Preserve the distribution's shell and application defaults. Remove only
# compiled user overrides and Burp's seed identity before creating box.
for home in /etc/skel /root; do
  rm -f "$home/.config/dconf/user"
  rm -rf "$home/.java/.userPrefs/burp" "$home/.BurpSuite" "$home/.cache"
done
groupadd --gid 1013 box
useradd --uid 1001 --gid 1013 --create-home --shell /bin/bash box
usermod -a -G wireshark box
passwd -l root
passwd -l box
install -d -m 0755 /etc/sudoers.d
printf 'box ALL=(ALL) NOPASSWD: ALL\n' > /etc/sudoers.d/attackbox
chmod 0440 /etc/sudoers.d/attackbox
visudo -cf /etc/sudoers.d/attackbox

phase 'configure-mate-desktop-layout'
# Install AttackBox layout with top launchers and bottom taskbar.
install -D -m 0644 "$PAYLOAD/attackbox.layout" /usr/share/mate-panel/layouts/attackbox.layout
install -D -m 0644 "$PAYLOAD/attackbox.layout" /usr/share/mate-panel/layouts/default.layout

# Ensure Wireshark desktop entry is discoverable at /usr/share/applications/wireshark.desktop.
if [[ ! -f /usr/share/applications/wireshark.desktop ]]; then
  for candidate in /usr/share/applications/org.wireshark.Wireshark.desktop /usr/share/applications/parrot-wireshark.desktop; do
    if [[ -f "$candidate" ]]; then
      cp "$candidate" /usr/share/applications/wireshark.desktop
      break
    fi
  done
fi

phase 'configure-dconf-and-desktop-settings'
# Keep theme settings separate from the project's authoritative panel layout.
rm -f /etc/dconf/db/local.d/parrot-skel /etc/dconf/db/local.d/htb-config
install -d /etc/dconf/db/local.d
python3 "$PAYLOAD/desktop_check.py" theme \
  /usr/lib/parrot-skel/etc/dconf/db/local.d/htb-config /etc/dconf/db/local.d/10-theme

install -d /etc/dconf/profile
printf 'user-db:user\nsystem-db:local\n' > /etc/dconf/profile/user
install -m 0644 "$PAYLOAD/mate-defaults.ini" /etc/dconf/db/local.d/zz-attackbox
dconf update
python3 "$PAYLOAD/desktop_check.py" settings

phase 'generate-locales'
printf 'en_US.UTF-8 UTF-8\nzh_CN.UTF-8 UTF-8\n' > /etc/locale.gen
locale-gen
update-locale LANG=en_US.UTF-8
# Fail the build if the requested locales were not actually generated.
for language in en_US.UTF-8 zh_CN.UTF-8; do
  env -i PATH=/usr/bin:/bin LANG="$language" LC_ALL="$language" \
    python3 -c 'import locale; locale.setlocale(locale.LC_ALL, "")'
done
printf 'LANG=en_US.UTF-8\n' > /etc/default/locale
printf 'LANG=en_US.UTF-8\n' > /etc/environment

phase 'install-launchers-and-user-defaults'
install -D -m 0755 "$PAYLOAD/bin/burpsuite" /usr/local/bin/burpsuite
install -D -m 0644 "$PAYLOAD/applications/burpsuite.desktop" /usr/share/applications/burpsuite.desktop
python3 "$PAYLOAD/impacket_wrappers.py"

python3 "$PAYLOAD/desktop_defaults.py" /etc/skel /usr/share/applications
python3 "$PAYLOAD/desktop_defaults.py" /home/box /usr/share/applications
install -D -m 0644 "$PAYLOAD/chromium-flags.sh" /etc/chromium.d/attackbox
chown -R 1001:1013 /home/box

printf 'attackbox\n' > /etc/hostname
printf '127.0.0.1 localhost\n127.0.1.1 attackbox trytopwn\n::1 localhost ip6-localhost\n' > /etc/hosts

phase 'initialize-burp-and-export-ca'
install -d /usr/share/attackbox
install -m 0644 "$PAYLOAD/burp-user-config.json" /usr/share/attackbox/burp-user-config.json
python3 "$PAYLOAD/desktop_check.py" static /
# The repository owner authorizes accepting Burp Community terms during CI.
runuser -u box -- /usr/bin/env HOME=/home/box LANG=en_US.UTF-8 \
  python3 "$PAYLOAD/burp_ca.py" initialize
install -m 0644 /home/box/.local/share/attackbox/burp-ca.der /usr/share/attackbox/burp-ca.der
phase 'configure-chromium-ca-policy'
# Embed Burp CA in managed policy so every Chromium profile trusts it immediately.
python3 "$PAYLOAD/browser_seed.py" policy \
  "$PAYLOAD/chromium-policy.json" \
  /usr/share/attackbox/burp-ca.der \
  /etc/chromium/policies/managed/attackbox.json
phase 'seed-nss-trust-stores'
# Seed both the XDG NSS database and the legacy ~/.pki/nssdb path in case
# another tool creates ~/.pki/nssdb later and Chromium switches back to it.
for nssdir in /home/box/.local/share/pki/nssdb /home/box/.pki/nssdb; do
  install -d -m 0700 -o 1001 -g 1013 "$(dirname "$nssdir")" "$nssdir"
  runuser -u box -- certutil -N -d "sql:$nssdir" --empty-password
  runuser -u box -- certutil -A -d "sql:$nssdir" \
    -n AttackBox-Burp -t 'C,,' -i /usr/share/attackbox/burp-ca.der
done
phase 'install-system-ca-and-foxyproxy'
# Install Burp CA into the system trust store for curl, Python, and CLI tools.
openssl x509 -inform DER -in /usr/share/attackbox/burp-ca.der \
  -out /usr/local/share/ca-certificates/attackbox-burp.crt
chmod 0644 /usr/local/share/ca-certificates/attackbox-burp.crt
update-ca-certificates
# Seed user-editable FoxyProxy local storage with Burp (127.0.0.1:8080).
runuser -u box -- /usr/bin/env HOME=/home/box \
  python3 "$PAYLOAD/browser_seed.py" foxyproxy /home/box
phase 'write-image-inventory-and-finalize'
install -m 0644 "$PAYLOAD/packages.txt" "$PAYLOAD/desktop-packages.txt" "$PAYLOAD/remove-packages.txt" /usr/share/attackbox/
LC_ALL=C getcap -r /usr | LC_ALL=C sort > /usr/share/attackbox/file-capabilities.txt
dpkg-query -W -f='${binary:Package}\t${Version}\t${Installed-Size}\n' > /usr/share/attackbox/packages.tsv
printf '{"format":1,"uid":1001,"gid":1013}\n' > /etc/.attackbox_golden_ready
chmod 0444 /etc/.attackbox_golden_ready
apt-get clean
