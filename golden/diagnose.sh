#!/usr/bin/env bash
# Collect non-secret host and rootfs diagnostics for failed golden builds.
set -Eeuo pipefail
ROOT=${1:-}
OUT=${2:-golden-diagnostics}
mkdir -p "$OUT"
exec > >(tee "$OUT/diagnostics.log") 2>&1
on_error() {
  local rc=$1 line=$2 command=$3
  trap - ERR
  echo "::error::diagnose.sh failed at line $line (exit $rc): $command"
  exit "$rc"
}
trap 'on_error "$?" "$LINENO" "$BASH_COMMAND"' ERR
echo "===== GOLDEN FAILURE DIAGNOSTICS ====="
date -u
uname -a
id
echo "ROOTFS=${ROOT:-unset}"
echo "OUTPUT=$OUT"
echo "===== HOST STORAGE ====="
df -h
df -i
findmnt -R /mnt/golden || true
btrfs filesystem show /mnt/golden || true
btrfs filesystem usage -T /mnt/golden || true
if [[ -n "$ROOT" && -d "$ROOT" ]]; then
  echo "===== ROOTFS METADATA ====="
  btrfs subvolume show "$ROOT" || true
  btrfs property get "$ROOT" ro || true
  for rel in etc/.attackbox_golden_ready etc/apt/sources.list usr/share/attackbox/packages.tsv usr/share/attackbox/file-capabilities.txt usr/share/attackbox/burp-ca.der usr/share/attackbox/burp-user-config.json usr/share/applications/burpsuite.desktop home/box/.java/.userPrefs/burp/prefs.xml; do
    if [[ -e "$ROOT/$rel" ]]; then stat -c '%A %U:%G %s bytes %n' "$ROOT/$rel"; else echo "MISSING $rel"; fi
  done
  echo "===== PACKAGE VERSIONS ====="
  if [[ -x "$ROOT/usr/bin/dpkg-query" ]]; then
    chroot "$ROOT" /usr/bin/dpkg-query -W -f='${binary:Package}\t${Version}\t${db:Status-Status}\n' \
      burpsuite chromium chromium-common mate-panel desktop-file-utils libnss3-tools 2>&1 || true
  fi
  echo "===== APT / DPKG LOG TAILS ====="
  for rel in var/log/apt/term.log var/log/apt/history.log var/log/dpkg.log; do
    if [[ -f "$ROOT/$rel" ]]; then echo "--- $rel"; tail -n 100 "$ROOT/$rel"; fi
  done
  echo "===== BURP PREFERENCE METADATA (VALUES REDACTED) ====="
  if [[ -f "$ROOT/home/box/.java/.userPrefs/burp/prefs.xml" ]]; then
    python3 - "$ROOT/home/box/.java/.userPrefs/burp/prefs.xml" <<'PY'
import sys, xml.etree.ElementTree as ET
from pathlib import Path
p=Path(sys.argv[1])
try:
    for e in ET.parse(p).getroot().findall('entry'):
        print(f"{e.get('key')} present={bool(e.get('value'))} length={len(e.get('value') or '')}")
except Exception as exc:
    print(f"Could not parse preferences: {exc}")
PY
  fi
  echo "===== STATIC VALIDATORS ====="
  if [[ -x "$ROOT/usr/bin/desktop-file-validate" && -f "$ROOT/usr/share/applications/burpsuite.desktop" ]]; then
    chroot "$ROOT" desktop-file-validate /usr/share/applications/burpsuite.desktop || true
  fi
  if [[ -f "$ROOT/usr/share/attackbox/cleanup-report.json" ]]; then
    cp "$ROOT/usr/share/attackbox/cleanup-report.json" "$OUT/" || true
  fi
  if [[ -f "$ROOT/usr/share/attackbox/packages.tsv" ]]; then
    cp "$ROOT/usr/share/attackbox/packages.tsv" "$OUT/" || true
  fi
else
  echo "ROOTFS is absent; build.sh may have removed its incomplete subvolume."
fi
echo "===== END DIAGNOSTICS ====="
