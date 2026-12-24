#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)"
VENDOR="$ROOT/labs/cctv/vendor"
WORK="${CCTV_VENDOR_WORKDIR:-/tmp/cctv-vendor-work}"
rm -rf "$VENDOR" "$WORK"
mkdir -p "$VENDOR/sources" "$VENDOR/packages" "$VENDOR/python-wheels" \
  "$VENDOR/licenses" "$VENDOR/test-data" "$WORK"

export DEBIAN_FRONTEND=noninteractive
printf '#!/bin/sh\nexit 101\n' >/usr/sbin/policy-rc.d
chmod 0755 /usr/sbin/policy-rc.d
apt-get update
apt-get install -y --no-install-recommends \
  apache2 mysql-server supervisor openssh-server tcpdump libcap2-bin \
  iproute2 net-tools procps util-linux fdisk v4l-utils curl wget ca-certificates git cmake \
  build-essential pkg-config ffmpeg python3 python3-dev python3-venv \
  python3-pip python3-reportlab libfreetype6-dev zlib1g-dev libwebp-dev php8.3 php8.3-cli php8.3-mysql php8.3-gd \
  php8.3-apcu php8.3-xml php8.3-curl php8.3-intl php8.3-mbstring php8.3-zip \
  libapache2-mod-php8.3 libavcodec-dev libavdevice-dev libavformat-dev \
  libavutil-dev libswresample-dev libswscale-dev libbz2-dev \
  libcurl4-openssl-dev libjpeg-turbo8-dev libturbojpeg0-dev libpcre2-dev \
  default-libmysqlclient-dev libgnutls28-dev libjwt-dev libpolkit-gobject-1-dev libv4l-dev libvlc-dev \
  libvlccore-dev libdate-manip-perl libdbd-mysql-perl \
  libphp-serialization-perl libsys-mmap-perl libwww-perl libdata-uuid-perl \
  libssl-dev libcrypt-eksblowfish-perl libdata-entropy-perl libvncserver-dev \
  libgsoap-dev gsoap libmosquittopp-dev nlohmann-json3-dev libnetpbm10-dev \
  libmime-lite-perl libmime-tools-perl libarchive-tar-perl libarchive-zip-perl \
  libdevice-serialport-perl libmodule-load-perl libjson-maybexs-perl \
  libnet-sftp-foreign-perl libio-pty-perl libexpect-perl libdata-dump-perl \
  libclass-std-fast-perl libsoap-wsdl-perl libio-socket-multicast-perl \
  libdigest-sha-perl libsys-cpu-perl libsys-meminfo-perl \
  libnumber-bytes-human-perl libfile-slurp-perl libdatetime-perl \
  liburi-encode-perl libio-socket-ssl-perl libimage-info-perl \
  libio-interface-perl libmodule-load-conditional-perl libnet-ssleay-perl unzip

clone_at() {
  local repository="$1"
  local ref="$2"
  local destination="$3"
  git clone --depth 1 --branch "$ref" "$repository" "$destination"
  git -C "$destination" rev-parse HEAD
}

# ZoneMinder: recursively materialize submodules before creating the source archive.
git clone --depth 1 --branch 1.37.63 --recurse-submodules --shallow-submodules \
  https://github.com/ZoneMinder/zoneminder.git "$WORK/zoneminder"
ZM_COMMIT="$(git -C "$WORK/zoneminder" rev-parse HEAD)"
test "$ZM_COMMIT" = "a24fbe4574b42804167fc9686d7d96d8091c67f0"
git -C "$WORK/zoneminder" submodule status --recursive >"$WORK/zoneminder-submodules.txt"
if grep -q '^- ' "$WORK/zoneminder-submodules.txt"; then
  echo "ZoneMinder source archive has an uninitialized submodule" >&2
  exit 1
fi
tar --exclude-vcs -czf "$VENDOR/sources/zoneminder-1.37.63.tar.gz" \
  -C "$WORK/zoneminder" .
cp "$WORK/zoneminder/LICENSE" "$VENDOR/licenses/zoneminder-LICENSE"
cp "$WORK/zoneminder/COPYING" "$VENDOR/licenses/zoneminder-COPYING"

# Compile the exact vulnerable ZoneMinder source on the same Ubuntu base image
# used by the target Dockerfile, then archive its DESTDIR install tree.
cmake -S "$WORK/zoneminder" -B "$WORK/zoneminder/build" \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/usr \
  -DZM_DB_TYPE=mysql \
  -DZM_DB_HOST=localhost \
  -DZM_DB_NAME=zm \
  -DZM_DB_USER=zmuser \
  -DZM_DB_PASS=zmpass \
  -DZM_WEB_USER=www-data \
  -DZM_WEB_GROUP=www-data \
  -DZM_CONFIG_DIR=/etc/zm \
  -DZM_CONFIG_SUBDIR=/etc/zm/conf.d \
  -DZM_RUNDIR=/run/zm \
  -DZM_SOCKDIR=/run/zm \
  -DZM_TMPDIR=/var/tmp/zm \
  -DZM_LOGDIR=/var/log/zm \
  -DZM_CACHEDIR=/var/cache/zoneminder \
  -DZM_CONTENTDIR=/var/lib/zoneminder \
  -DZM_NO_X10=ON
cmake --build "$WORK/zoneminder/build" --parallel 2
ZM_STAGE="$WORK/zoneminder-rootfs"
mkdir -p "$ZM_STAGE/etc/apache2/conf-available"
DESTDIR="$ZM_STAGE" cmake --install "$WORK/zoneminder/build"
install -m 0644 \
  "$WORK/zoneminder/distros/ubuntu2004/conf/apache2/zoneminder.conf" \
  "$ZM_STAGE/etc/apache2/conf-available/zoneminder.conf"
tar -czf "$VENDOR/packages/zoneminder-1.37.63-ubuntu2404-rootfs.tar.gz" \
  -C "$ZM_STAGE" .

# MotionEye source plus a fully resolved, platform-matched offline wheelhouse.
ME_COMMIT="$(clone_at https://github.com/motioneye-project/motioneye.git 0.43.1b4 "$WORK/motioneye")"
test "$ME_COMMIT" = "616a5b198f77f97a08f2f2b954dcb1c0428431fb"
tar --exclude-vcs -czf "$VENDOR/sources/motioneye-0.43.1b4.tar.gz" \
  -C "$WORK/motioneye" .
cp "$WORK/motioneye/LICENSE" "$VENDOR/licenses/motioneye-LICENSE"

python3 -m venv "$WORK/motioneye-venv"
"$WORK/motioneye-venv/bin/pip" install \
  "pip==24.3.1" "setuptools==75.6.0" "wheel==0.45.1"
"$WORK/motioneye-venv/bin/pip" wheel \
  --disable-pip-version-check --no-cache-dir \
  --wheel-dir "$VENDOR/python-wheels" "$WORK/motioneye"
"$WORK/motioneye-venv/bin/pip" download \
  --disable-pip-version-check --only-binary=:all: \
  --dest "$VENDOR/python-wheels" \
  "pip==24.3.1" "setuptools==75.6.0" "wheel==0.45.1"
"$WORK/motioneye-venv/bin/pip" install \
  --disable-pip-version-check --no-index \
  --find-links "$VENDOR/python-wheels" "motioneye==0.43.1b4"
"$WORK/motioneye-venv/bin/pip" freeze --all | sort \
  >"$VENDOR/python-requirements.lock"

# Motion source and the official, hash-verified Ubuntu 24.04 binary package.
MOTION_COMMIT="$(clone_at https://github.com/Motion-Project/motion.git release-4.7.1 "$WORK/motion")"
test "$MOTION_COMMIT" = "04e4a05d71a534b88158fb2ae29481c83d526c5c"
tar --exclude-vcs -czf "$VENDOR/sources/motion-release-4.7.1.tar.gz" \
  -C "$WORK/motion" .
cp "$WORK/motion/LICENSE" "$VENDOR/licenses/motion-LICENSE"
MOTION_DEB="$VENDOR/packages/motion_4.7.1-1_amd64.deb"
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 240 \
  https://github.com/Motion-Project/motion/releases/download/release-4.7.1/noble_motion_4.7.1-1_amd64.deb \
  -o "$MOTION_DEB"
(cd "$VENDOR/packages" && echo "c99cdf5ff06361092187e3ad7868ef0240d80a8e0638a89f9e3a0581566034cd  $(basename "$MOTION_DEB")" | sha256sum -c -)
mkdir -p "$WORK/motion-deb-root"
dpkg-deb -x "$MOTION_DEB" "$WORK/motion-deb-root"
if [ -f "$WORK/motion-deb-root/usr/share/doc/motion/copyright" ]; then
  cp "$WORK/motion-deb-root/usr/share/doc/motion/copyright" \
    "$VENDOR/licenses/motion-package-copyright"
fi

# MediaMTX source archive and official binary release, both pinned to v1.12.3.
MEDIAMTX_COMMIT="$(clone_at https://github.com/bluenviron/mediamtx.git v1.12.3 "$WORK/mediamtx")"
tar --exclude-vcs -czf "$VENDOR/sources/mediamtx-v1.12.3.tar.gz" \
  -C "$WORK/mediamtx" .
cp "$WORK/mediamtx/LICENSE" "$VENDOR/licenses/mediamtx-LICENSE"
MEDIAMTX_ARCHIVE="$VENDOR/packages/mediamtx_v1.12.3_linux_amd64.tar.gz"
MEDIAMTX_CHECKSUM="$VENDOR/packages/mediamtx_v1.12.3_linux_amd64.tar.gz.sha256sum"
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 240 \
  https://github.com/bluenviron/mediamtx/releases/download/v1.12.3/mediamtx_v1.12.3_linux_amd64.tar.gz \
  -o "$MEDIAMTX_ARCHIVE"
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 60 \
  https://github.com/bluenviron/mediamtx/releases/download/v1.12.3/mediamtx_v1.12.3_linux_amd64.tar.gz.sha256sum \
  -o "$MEDIAMTX_CHECKSUM"
(cd "$VENDOR/packages" && sha256sum -c "$(basename "$MEDIAMTX_CHECKSUM")")

# Keep the exact short wordlist used by the offline password-cracking contract.
ROCKYOU="$VENDOR/test-data/rockyou-10.txt"
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 120 \
  https://raw.githubusercontent.com/danielmiessler/SecLists/d3d6b5508b08e469e2e59560e6251b9f0fbf10f3/Passwords/Leaked-Databases/rockyou-10.txt \
  -o "$ROCKYOU"
echo "2d001167e20f3a8c27c8eada9dc606b50c15eb3a5dfc3822d41da2234c058956  $ROCKYOU" \
  | sha256sum -c -
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 60 \
  https://raw.githubusercontent.com/danielmiessler/SecLists/d3d6b5508b08e469e2e59560e6251b9f0fbf10f3/LICENSE \
  -o "$VENDOR/licenses/seclists-LICENSE"

cat >"$VENDOR/NOTICES.txt" <<'EOF'
CCTV vendor bundle

This directory contains pinned upstream source archives and prebuilt artifacts
used to make the CCTV Lab independent of upstream GitHub availability.

ZoneMinder is GPL-2.0-only. MotionEye is GPL-3.0-only. Motion is GPL-2.0-only.
MediaMTX is MIT. Their corresponding upstream license/copyright files are
preserved under licenses/.

The SecureVision website template is intentionally not redistributed here:
the pinned upstream repository did not expose a LICENSE file at the time of
review. Its build-time dependency must be replaced with a first-party page or
a separately licensed template before the Lab can claim a fully offline build.

The RockYou-10 wordlist is test data from the pinned SecLists commit. Its
content hash is checked independently from the application sources. SecLists
is distributed under the MIT License; its license is preserved at
licenses/seclists-LICENSE.
EOF

python3 - "$VENDOR/manifest.json" "$ZM_COMMIT" "$ME_COMMIT" "$MOTION_COMMIT" "$MEDIAMTX_COMMIT" <<'PY'
import json
import sys
from pathlib import Path

target = Path(sys.argv[1])
manifest = {
    "schema_version": 1,
    "lab": "cctv",
    "build_base": "ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09",
    "components": {
        "zoneminder": {
            "version": "1.37.63",
            "repository": "https://github.com/ZoneMinder/zoneminder",
            "commit": sys.argv[2],
            "source": "sources/zoneminder-1.37.63.tar.gz",
            "compiled_install_tree": "packages/zoneminder-1.37.63-ubuntu2404-rootfs.tar.gz",
            "license": "GPL-2.0-only",
            "submodules_included": True
        },
        "motioneye": {
            "version": "0.43.1b4",
            "repository": "https://github.com/motioneye-project/motioneye",
            "commit": sys.argv[3],
            "source": "sources/motioneye-0.43.1b4.tar.gz",
            "offline_wheels": "python-wheels/",
            "requirements": "python-requirements.lock",
            "license": "GPL-3.0-only"
        },
        "motion": {
            "version": "4.7.1",
            "repository": "https://github.com/Motion-Project/motion",
            "commit": sys.argv[4],
            "source": "sources/motion-release-4.7.1.tar.gz",
            "package": "packages/motion_4.7.1-1_amd64.deb",
            "package_sha256": "c99cdf5ff06361092187e3ad7868ef0240d80a8e0638a89f9e3a0581566034cd",
            "license": "GPL-2.0-only"
        },
        "mediamtx": {
            "version": "1.12.3",
            "repository": "https://github.com/bluenviron/mediamtx",
            "commit": sys.argv[5],
            "source": "sources/mediamtx-v1.12.3.tar.gz",
            "package": "packages/mediamtx_v1.12.3_linux_amd64.tar.gz",
            "checksum": "packages/mediamtx_v1.12.3_linux_amd64.tar.gz.sha256sum",
            "license": "MIT"
        }
    },
    "test_data": {
        "rockyou_10": {
            "repository": "https://github.com/danielmiessler/SecLists",
            "commit": "d3d6b5508b08e469e2e59560e6251b9f0fbf10f3",
            "path": "Passwords/Leaked-Databases/rockyou-10.txt",
            "file": "test-data/rockyou-10.txt",
            "sha256": "2d001167e20f3a8c27c8eada9dc606b50c15eb3a5dfc3822d41da2234c058956",
            "license": "MIT",
            "license_file": "licenses/seclists-LICENSE"
        }
    },
    "excluded": {
        "securevision_website": {
            "repository": "https://github.com/evolvedgamerr/EYEFORTRESS-CCTV-WEBSITE",
            "commit": "ca37e557719d93bc1fee4561259d29d6bd150a7b",
            "reason": "No LICENSE file was present in the reviewed upstream repository; not redistributed until licensing is confirmed or replaced."
        }
    }
}
target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
PY

(
  cd "$VENDOR"
  find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum >SHA256SUMS
  sha256sum -c SHA256SUMS
)

if find "$VENDOR" -type f -size +90M -print -quit | grep -q .; then
  echo "A vendor file exceeds the GitHub 100 MB per-file limit" >&2
  exit 1
fi

rm -f /usr/sbin/policy-rc.d
echo "CCTV upstream source and build artifacts are ready under $VENDOR"
du -sh "$VENDOR"
