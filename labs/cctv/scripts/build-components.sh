#!/usr/bin/env bash
set -euo pipefail

VENDOR_DIR="${CCTV_VENDOR_DIR:-/tmp/cctv-vendor}"
echo "CCTV vendor bundle mount: $VENDOR_DIR"
if [ ! -d "$VENDOR_DIR" ]; then
  echo "Required read-only vendor mount is missing" >&2
  exit 1
fi
find "$VENDOR_DIR" -maxdepth 2 -type f -printf '%P %s bytes\n' | sort | head -n 30
(
  cd "$VENDOR_DIR"
  sha256sum -c SHA256SUMS
)

# ZoneMinder was compiled from the pinned source and its recursively
# materialized submodules in the vendor workflow. Install that exact rootfs.
tar -xzf "$VENDOR_DIR/packages/zoneminder-1.37.63-ubuntu2404-rootfs.tar.gz" -C /
test -x /usr/bin/zmpkg.pl
test -f /etc/apache2/conf-available/zoneminder.conf
test -f /etc/zm/zm.conf

# Install the official Ubuntu 24.04 Motion package from the local archive.
MOTION_DEB="$VENDOR_DIR/packages/motion_4.7.1-1_amd64.deb"
echo "c99cdf5ff06361092187e3ad7868ef0240d80a8e0638a89f9e3a0581566034cd  $MOTION_DEB" | sha256sum -c -
apt-get install -y --no-install-recommends "$MOTION_DEB"
test "$(dpkg-query -W -f='${Version}' motion)" = "4.7.1-1"

# Install the exact MotionEye wheel and every locked dependency without
# consulting PyPI or building from an unpinned dependency resolution.
python3 -m venv /opt/motioneye-venv
PIP_DISABLE_PIP_VERSION_CHECK=1 /opt/motioneye-venv/bin/pip install \
  --no-index \
  --find-links "$VENDOR_DIR/python-wheels" \
  -r "$VENDOR_DIR/python-requirements.lock"
PIP_DISABLE_PIP_VERSION_CHECK=1 /opt/motioneye-venv/bin/pip check
/opt/motioneye-venv/bin/python -c \
  'import motioneye; assert motioneye.VERSION == "0.43.1b4", motioneye.VERSION'
install -d -o root -g root -m 0755 /etc/motioneye /var/lib/motioneye /var/log/motioneye /run/motioneye

# Install the pinned MediaMTX release and verify it against the archived
# upstream checksum file; no GitHub release request is made during image build.
MEDIAMTX_ARCHIVE="$VENDOR_DIR/packages/mediamtx_v1.12.3_linux_amd64.tar.gz"
(
  cd "$VENDOR_DIR/packages"
  sha256sum -c mediamtx_v1.12.3_linux_amd64.tar.gz.sha256sum
)
MEDIAMTX_TMP="$(mktemp -d /tmp/cctv-mediamtx.XXXXXX)"
tar -xzf "$MEDIAMTX_ARCHIVE" -C "$MEDIAMTX_TMP" mediamtx
install -m 0755 "$MEDIAMTX_TMP/mediamtx" /usr/local/bin/mediamtx
rm -rf "$MEDIAMTX_TMP"

# Source archives, wheelhouse and package files remain in the repository only.
test ! -e /opt/zoneminder
test ! -e /opt/motioneye-src
test ! -e /opt/cctv/vendor
