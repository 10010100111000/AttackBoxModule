#!/usr/bin/env bash
# Offline image checks. Worker lifecycle acceptance is performed by the platform.
set -Eeuo pipefail
CHECK_STAGE=preflight
on_error() {
  local rc=$1 line=$2 command=$3
  trap - ERR
  printf '\n::error::golden/check.sh failed: stage=%s line=%s exit=%s\nCommand: %s\nRootfs: %s\n' "$CHECK_STAGE" "$line" "$rc" "$command" "${ROOT:-unset}" >&2
  df -h >&2 || true
  if [[ -n ${ROOT:-} && -d ${ROOT:-} ]]; then
    btrfs property get "$ROOT" ro >&2 || true
    stat -c 'rootfs mode=%A owner=%U:%G size=%n' "$ROOT" >&2 || true
    for f in etc/.attackbox_golden_ready usr/share/attackbox/burp-ca.der usr/share/attackbox/packages.tsv usr/share/attackbox/file-capabilities.txt home/box/.java/.userPrefs/burp/prefs.xml; do
      if [[ -e "$ROOT/$f" ]]; then stat -c '%A %U:%G %s %n' "$ROOT/$f" >&2; else echo "MISSING: $ROOT/$f" >&2; fi
    done
  fi
  exit "$rc"
}
trap 'on_error "$?" "$LINENO" "$BASH_COMMAND"' ERR
stage() { CHECK_STAGE=$1; printf '\n========== GOLDEN CHECK: %s ==========\n' "$CHECK_STAGE"; }
[[ $# == 1 ]] || { echo 'Usage: check.sh ROOTFS' >&2; exit 1; }
SOURCE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(realpath "$1")"
stage 'desktop-layout-static-validation'
python3 "$SOURCE/desktop_check.py" static "$ROOT"
echo '[PASS] desktop layout static validation'
stage 'btrfs-read-only-property'
[[ $(btrfs property get "$ROOT" ro) == ro=true ]] || { echo 'Golden must be read-only' >&2; exit 1; }
echo '[PASS] Btrfs rootfs is read-only'
stage 'rootfs-structure-and-browser-seed'
python3 - "$ROOT" <<'PY'
import base64, json, sys
from pathlib import Path
root = Path(sys.argv[1])

def require(condition, label):
    if not condition:
        print(f"[FAIL] {label}", file=sys.stderr, flush=True)
        raise SystemExit(1)
    print(f"[PASS] {label}", flush=True)

def file(rel):
    path = root / rel
    require(path.is_file(), f"required file exists: {rel}")
    return path

def directory(rel):
    path = root / rel
    require(path.is_dir(), f"required directory exists: {rel}")
    return path

ready = json.loads(file('etc/.attackbox_golden_ready').read_text())
require(ready == {'format': 1, 'uid': 1001, 'gid': 1013}, 'golden ready manifest has expected identity')
require('box:x:1001:1013:' in file('etc/passwd').read_text(), 'box account UID/GID')
require(not (root / 'etc/resolv.conf').is_symlink(), 'resolv.conf is not a host symlink')
for name in ['etc/machine-id', 'var/lib/dbus/machine-id']:
    require(file(name).read_text() == '', f'{name} is reset for cloning')
for rel in ['boot', 'usr/lib/modules', 'usr/lib/firmware']:
    require(not any(directory(rel).iterdir()), f'{rel} contains no host-specific boot/kernel payload')
for rel in ['usr/share/mate-panel/layouts/default.layout',
            'usr/share/mate-panel/layouts/attackbox.layout',
            'usr/share/applications/burpsuite.desktop',
            'home/box/Desktop/chromium.desktop',
            'home/box/Desktop/mate-terminal.desktop']:
    file(rel)
require(file('home/box/.config/user-dirs.locale').read_text().strip() == 'en_US',
        'user directory locale is en_US')
directory('home/box/Public')
burp_root = root / 'usr/share/burpsuite'
require((burp_root / 'BurpSuite').is_file() or (burp_root / 'BurpSuiteCommunity').is_file(),
        'Parrot Burp native launcher installed')
require((burp_root / '.install4j/BurpSuite.png').is_file() or
        (burp_root / '.install4j/BurpSuiteCommunity.png').is_file(),
        'Burp application icon installed')
require(file('usr/local/bin/burpsuite').stat().st_mode & 0o111,
        'AttackBox Burp wrapper is executable')
ca_der = file('usr/share/attackbox/burp-ca.der').read_bytes()
require(len(ca_der) > 0, 'Burp CA DER is non-empty')
prefs = file('home/box/.java/.userPrefs/burp/prefs.xml')
require(prefs.stat().st_mode & 0o077 == 0, 'Burp Java preferences are private')
file('home/box/.local/share/pki/nssdb/cert9.db')
file('home/box/.pki/nssdb/cert9.db')
burp_pem = file('usr/local/share/ca-certificates/attackbox-burp.crt').read_text().strip()
require(burp_pem in file('etc/ssl/certs/ca-certificates.crt').read_text(),
        'Burp CA installed in system trust bundle')
policy = json.loads(file('etc/chromium/policies/managed/attackbox.json').read_text())
require(policy['BackgroundModeEnabled'] is False, 'Chromium background mode disabled')
require(len(policy['ExtensionInstallForcelist']) == 3, 'three managed Chromium extensions configured')
require(policy['CACertificates'] == [base64.b64encode(ca_der).decode('ascii')],
        'Chromium managed CA matches generated Burp CA')
require(policy['ExtensionSettings']['gcknhkkoolaabfmlnjonogaaifnjlfnp']['toolbar_pin'] == 'default_pinned',
        'FoxyProxy toolbar pin policy')
foxy_store = directory('home/box/.config/chromium/Default/Local Extension Settings/gcknhkkoolaabfmlnjonogaaifnjlfnp')
for name in ['CURRENT', 'MANIFEST-000001', '000003.log']:
    path = file(str(foxy_store.relative_to(root) / name))
    stat_info = path.stat()
    require(stat_info.st_size > 0, f'FoxyProxy LevelDB file {name} is non-empty')
    require(stat_info.st_uid == 1001 and stat_info.st_gid == 1013,
            f'FoxyProxy LevelDB file {name} owned by box')
PY
echo '[PASS] rootfs metadata, Burp CA, Chromium policy and FoxyProxy seed'
stage 'package-inventory'
source "$SOURCE/packages.sh"
declare -a required=() removed=()
inventory="$(chroot "$ROOT" /usr/bin/dpkg-query -W -f='${binary:Package}\t${db:Status-Status}\n')"
declare -A installed=()
while IFS=$'\t' read -r package status; do
  if [[ $status == installed ]]; then installed[${package%%:*}]=1; fi
done <<< "$inventory"
for list in packages desktop-packages; do
  read_packages "$ROOT/usr/share/attackbox/$list.txt" required
  for package in "${required[@]}"; do
    [[ ${installed[$package]:-} == 1 ]] || { echo "Required package missing: $package" >&2; exit 1; }
  done
done
echo '[PASS] required package inventory'
read_packages "$ROOT/usr/share/attackbox/remove-packages.txt" removed
for package in "${removed[@]}"; do
  [[ ${installed[$package]:-} != 1 ]] || { echo "Removed package still installed: $package" >&2; exit 1; }
done
echo '[PASS] removed package inventory'
stage 'cli-command-and-desktop-entry-smoke-tests'
chroot "$ROOT" /usr/bin/env -i PATH=/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin /bin/bash -euxc '
desktop-file-validate /usr/share/applications/burpsuite.desktop
for command in bash sudo nmap python3 Xtigervnc vncconfig mate-session mate-panel marco caja chromium dbus-run-session burpsuite msfconsole xfreerdp3 mate-screenshot mate-search-tool mate-calc eom engrampa geany xdg-open xdg-mime gio xclip desktop-file-validate enum4linux enum4linux-ng secretsdump.py secretsdump impacket-secretsdump psexec.py psexec GetNPUsers.py GetNPUsers; do
  command -v "$command" >/dev/null
done
test "$(command -v ping)" = /usr/bin/ping
test "$(command -v smbclient)" = /usr/bin/smbclient
echo '[CHECK] Impacket secretsdump.py -h'
secretsdump.py -h >/dev/null
echo '[PASS] secretsdump.py help'
echo '[CHECK] Impacket secretsdump -h'
secretsdump -h >/dev/null
echo '[PASS] secretsdump help'
enum4linux_path="$(command -v enum4linux)"
enum4linux_script=/usr/share/enum4linux/enum4linux.pl
echo "[CHECK] enum4linux launcher: $enum4linux_path"
file "$enum4linux_path"
test -f "$enum4linux_script"
echo "[CHECK] legacy enum4linux Perl source: $enum4linux_script"
file "$enum4linux_script"
perl -c "$enum4linux_script" || {
  rc=$?
  echo "[FAIL] Perl syntax check failed for $enum4linux_script (exit $rc)" >&2
  head -n 35 "$enum4linux_script" >&2 || true
  exit "$rc"
}
echo '[PASS] legacy enum4linux Perl source syntax'
echo '[CHECK] enum4linux actual CLI help'
enum4linux -h 2>&1 | tee /tmp/enum4linux-help.txt
grep -F 'Usage:' /tmp/enum4linux-help.txt >/dev/null
echo '[PASS] enum4linux CLI help'
for backend in /usr/libexec/gvfsd-sftp /usr/libexec/gvfsd-smb; do
  test -x "$backend"
done'
echo '[PASS] CLI commands and desktop entry validation'
stage 'dconf-schema-validation'
chroot "$ROOT" /usr/bin/python3 - settings < "$SOURCE/desktop_check.py"
echo '[PASS] dconf settings against installed schemas'
stage 'locale-validation'
for language in en_US.UTF-8 zh_CN.UTF-8; do
  chroot "$ROOT" /usr/bin/env -i PATH=/usr/bin:/bin LANG="$language" LC_ALL="$language" \
    python3 -c 'import locale; locale.setlocale(locale.LC_ALL, "")'
done
echo '[PASS] en_US.UTF-8 and zh_CN.UTF-8 locales'
stage 'file-capability-inventory'
expected_caps="$(cat "$ROOT/usr/share/attackbox/file-capabilities.txt")"
actual_caps="$(chroot "$ROOT" /usr/bin/env LC_ALL=C /usr/sbin/getcap -r /usr | LC_ALL=C sort)"
[[ $expected_caps == "$actual_caps" ]] || { echo 'File capabilities differ from recorded image inventory' >&2; diff -u <(printf '%s\n' "$expected_caps") <(printf '%s\n' "$actual_caps") >&2 || true; exit 1; }
echo '[PASS] file capabilities match recorded inventory'
stage 'nss-ca-and-cli-version-checks'
chroot "$ROOT" /usr/sbin/runuser -u box -- certutil -L -d sql:/home/box/.local/share/pki/nssdb -n AttackBox-Burp > /dev/null
chroot "$ROOT" /usr/sbin/runuser -u box -- certutil -L -d sql:/home/box/.pki/nssdb -n AttackBox-Burp > /dev/null
chroot "$ROOT" /usr/bin/nmap --version
chroot "$ROOT" /usr/bin/python3 --version
chroot "$ROOT" /usr/sbin/visudo -cf /etc/sudoers.d/attackbox
echo '[PASS] NSS trust stores, nmap, Python and sudoers'
echo 'Golden image structure, package binaries and CLI checks passed'
