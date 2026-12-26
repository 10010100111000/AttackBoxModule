#!/usr/bin/env bash
# Adapted from Parrot's debootstrap recipe, revision recorded in README.md.
set -Eeuo pipefail
PHASE=bootstrap
on_error() {
  local rc=$1 line=$2 command=$3
  trap - ERR
  printf '\n::error::golden/build.sh failed: phase=%s line=%s exit=%s\n' "$PHASE" "$line" "$rc" >&2
  printf 'Command: %s\nTarget: %s\n' "$command" "${TARGET:-unset}" >&2
  df -h >&2 || true
  mount | grep -E 'golden|btrfs' >&2 || true
  if [[ -n ${TARGET:-} && -d ${TARGET:-} ]]; then
    btrfs subvolume show "$TARGET" >&2 || true
    for f in "$TARGET/var/log/apt/term.log" "$TARGET/var/log/apt/history.log" "$TARGET/var/log/dpkg.log"; do
      if [[ -f $f ]]; then echo "--- tail: $f" >&2; tail -n 35 "$f" >&2 || true; fi
    done
  fi
  exit "$rc"
}
trap 'on_error "$?" "$LINENO" "$BASH_COMMAND"' ERR
phase() { PHASE=$1; printf '\n========== GOLDEN BUILD: %s ==========\n' "$PHASE"; }
SOURCE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[[ $EUID == 0 ]] || { echo 'Run as root' >&2; exit 1; }
if [[ ${ATTACKBOX_GOLDEN_NAMESPACE:-} != 1 ]]; then
  exec unshare --mount --propagation private env ATTACKBOX_GOLDEN_NAMESPACE=1 bash "$0" "$@"
fi
[[ $# == 2 && $1 == --target && -n $2 ]] || { echo 'Usage: build.sh --target BTRFS_SUBVOLUME' >&2; exit 1; }
TARGET="$(realpath -m "$2")"
[[ ! -e "$TARGET" && ! -L "$TARGET" ]] || { echo 'Target already exists' >&2; exit 1; }
mkdir -p "$(dirname "$TARGET")"
[[ $(stat -f -c %T "$(dirname "$TARGET")") == btrfs ]] || { echo 'Target must reside on Btrfs' >&2; exit 1; }
source "$SOURCE/mounts.sh"
CACHE="$(mktemp -d)"
CREATED=0
SUCCESS=0
capture_rootfs_diagnostics() {
  local out=${ATTACKBOX_DIAG_DIR:-$CACHE/diagnostics}
  mkdir -p "$out"
  printf 'phase=%s\ntarget=%s\n' "$PHASE" "$TARGET" > "$out/build-failure.txt"
  for f in var/log/apt/term.log var/log/apt/history.log var/log/dpkg.log etc/apt/sources.list; do
    if [[ -f "$TARGET/$f" ]]; then mkdir -p "$out/$(dirname "$f")"; cp "$TARGET/$f" "$out/$f"; fi
  done
  if [[ -f "$TARGET/usr/share/attackbox/packages.tsv" ]]; then cp "$TARGET/usr/share/attackbox/packages.tsv" "$out/"; fi
  if [[ -f "$TARGET/home/box/.java/.userPrefs/burp/prefs.xml" ]]; then
    python3 - "$TARGET/home/box/.java/.userPrefs/burp/prefs.xml" "$out/burp-preferences-summary.txt" <<'PY'
import sys, xml.etree.ElementTree as ET
from pathlib import Path
p=Path(sys.argv[1]); root=ET.parse(p).getroot()
Path(sys.argv[2]).write_text('\\n'.join(f"{e.get('key')} present={bool(e.get('value'))} length={len(e.get('value') or '')}" for e in root.findall('entry'))+'\\n')
PY
  fi
}
cleanup() {
  local code=$? safe=1
  unmount_image || { safe=0; code=1; echo 'Unmount failed; image retained for inspection' >&2; }
  if ((code != 0 && CREATED)); then
    echo 'Capturing rootfs diagnostics before cleanup' >&2
    capture_rootfs_diagnostics || echo 'Warning: rootfs diagnostic capture failed' >&2
  fi
  if ((safe && CREATED && !SUCCESS)); then
    btrfs subvolume delete "$TARGET" || code=1
  fi
  rm -rf -- "$CACHE"
  exit "$code"
}
trap cleanup EXIT

phase 'authenticate-parrot-archive'
# This keyring authenticates debootstrap's Release metadata and all APT packages.
curl --fail --location --retry 3 --max-time 120 \
  https://deb.parrot.sh/parrot/misc/parrotsec.gpg -o "$CACHE/parrot.asc"
printf '%s  %s\n' 8b7d58471a91e03f9e62d9f07d13304be7b84f288c1ca7d548ffaf5f27ad35f4 "$CACHE/parrot.asc" | sha256sum -c -
gpg --homedir "$CACHE" --batch --dearmor --output "$CACHE/parrot.gpg" "$CACHE/parrot.asc"
phase 'create-btrfs-subvolume'
btrfs subvolume create "$TARGET"
CREATED=1
# Ubuntu's debootstrap has no echo alias. Use its standard Debian suite script
# explicitly, with Parrot's suite, mirror and authenticated archive keyring.
phase 'debootstrap-parrot-echo'
debootstrap --arch=amd64 --variant=minbase --merged-usr \
  --components=main,contrib,non-free,non-free-firmware \
  --include=gnupg,ca-certificates,parrot-archive-keyring --exclude=parrot-core \
  --keyring="$CACHE/parrot.gpg" echo "$TARGET" https://deb.parrot.sh/parrot \
  /usr/share/debootstrap/scripts/sid

cat > "$TARGET/etc/apt/sources.list" <<'APT'
deb [signed-by=/usr/share/keyrings/parrot-archive-keyring.gpg] https://deb.parrot.sh/parrot echo main contrib non-free non-free-firmware
deb [signed-by=/usr/share/keyrings/parrot-archive-keyring.gpg] https://deb.parrot.sh/parrot echo-security main contrib non-free non-free-firmware
deb [signed-by=/usr/share/keyrings/parrot-archive-keyring.gpg] https://deb.parrot.sh/parrot echo-backports main contrib non-free non-free-firmware
APT
rm -f "$TARGET/etc/resolv.conf"
printf 'nameserver 1.1.1.1\nnameserver 8.8.8.8\n' > "$TARGET/etc/resolv.conf"
printf '#!/bin/sh\nexit 101\n' > "$TARGET/usr/sbin/policy-rc.d"
chmod 0755 "$TARGET/usr/sbin/policy-rc.d"
install -d "$TARGET/tmp/attackbox-build" "$TARGET/proc" "$TARGET/sys" "$TARGET/dev" "$TARGET/run"
install -m 0644 "$SOURCE/packages.txt" "$SOURCE/desktop-packages.txt" "$SOURCE/remove-packages.txt" "$SOURCE/packages.sh" "$SOURCE/install-packages.sh" "$SOURCE/configure.sh" "$SOURCE/desktop_defaults.py" "$SOURCE/desktop_check.py" "$SOURCE/chromium-policy.json" "$SOURCE/chromium-flags.sh" "$SOURCE/mate-defaults.ini" "$SOURCE/attackbox.layout" "$SOURCE/burp_ca.py" "$SOURCE/burp-user-config.json" "$SOURCE/impacket_wrappers.py" "$SOURCE/browser_seed.py" "$TARGET/tmp/attackbox-build/"

cp -a "$SOURCE/bin" "$SOURCE/applications" "$TARGET/tmp/attackbox-build/"

phase 'mount-rootfs-and-install-packages'
mount_rootfs "$TARGET"
chroot "$TARGET" /usr/bin/env -i HOME=/root PATH=/usr/sbin:/usr/bin:/sbin:/bin \
  LANG=C.UTF-8 LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC \
  /bin/bash /tmp/attackbox-build/install-packages.sh
chroot "$TARGET" /usr/bin/env -i HOME=/root PATH=/usr/sbin:/usr/bin:/sbin:/bin \
  LANG=C.UTF-8 LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC \
  /bin/bash /tmp/attackbox-build/configure.sh
phase 'cleanup-and-freeze-rootfs'
unmount_image
rm "$TARGET/usr/sbin/policy-rc.d"
python3 "$SOURCE/cleanup.py" "$TARGET"
btrfs property set "$TARGET" ro true
SUCCESS=1
echo "Golden rootfs ready: $TARGET"
