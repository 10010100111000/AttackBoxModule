#!/usr/bin/env bash
set -euo pipefail

: "${ZM_TAG:=1.37.63}"
: "${ZM_COMMIT:=a24fbe4574b42804167fc9686d7d96d8091c67f0}"
: "${MOTION_TAG:=release-4.7.1}"
: "${MOTION_SHA256:=c99cdf5ff06361092187e3ad7868ef0240d80a8e0638a89f9e3a0581566034cd}"
: "${MOTIONEYE_TAG:=0.43.1b4}"
: "${MOTIONEYE_COMMIT:=616a5b198f77f97a08f2f2b954dcb1c0428431fb}"
: "${MEDIAMTX_VERSION:=v1.12.3}"

: "${SECUREVISION_TEMPLATE_COMMIT:=ca37e557719d93bc1fee4561259d29d6bd150a7b}"

# Import the complete upstream CCTV website at a fixed source revision.
SECUREVISION_TEMPLATE_DIR=/opt/securevision-template
mkdir -p "${SECUREVISION_TEMPLATE_DIR}"
git -C "${SECUREVISION_TEMPLATE_DIR}" init
git -C "${SECUREVISION_TEMPLATE_DIR}" remote add origin https://github.com/evolvedgamerr/EYEFORTRESS-CCTV-WEBSITE.git
timeout 300 git -C "${SECUREVISION_TEMPLATE_DIR}" -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=30 fetch --depth 1 origin "${SECUREVISION_TEMPLATE_COMMIT}"
git -C "${SECUREVISION_TEMPLATE_DIR}" checkout --detach FETCH_HEAD
test "$(git -C "${SECUREVISION_TEMPLATE_DIR}" rev-parse HEAD)" = "${SECUREVISION_TEMPLATE_COMMIT}"
python3 /opt/cctv/scripts/adapt-securevision-template.py "${SECUREVISION_TEMPLATE_DIR}" /var/www/securevision
rm -rf "${SECUREVISION_TEMPLATE_DIR}"


timeout 300 git -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=30 clone --depth 1 --branch "${ZM_TAG}" --recurse-submodules https://github.com/ZoneMinder/zoneminder.git /opt/zoneminder
test "$(git -C /opt/zoneminder rev-parse HEAD)" = "${ZM_COMMIT}"

cmake -S /opt/zoneminder -B /opt/zoneminder/build \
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

timeout 1200 cmake --build /opt/zoneminder/build --parallel 2
cmake --install /opt/zoneminder/build
cp /opt/zoneminder/distros/ubuntu2004/conf/apache2/zoneminder.conf /etc/apache2/conf-available/zoneminder.conf
rm -rf /opt/zoneminder

curl -fsSL --retry 3 --retry-all-errors --connect-timeout 15 --max-time 180 "https://github.com/Motion-Project/motion/releases/download/${MOTION_TAG}/noble_motion_4.7.1-1_amd64.deb" -o /tmp/motion.deb
echo "${MOTION_SHA256}  /tmp/motion.deb" | sha256sum -c -
timeout 300 apt-get install -y --no-install-recommends /tmp/motion.deb
rm -f /tmp/motion.deb

timeout 300 git -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=30 clone --depth 1 --branch "${MOTIONEYE_TAG}" https://github.com/motioneye-project/motioneye.git /opt/motioneye-src
test "$(git -C /opt/motioneye-src rev-parse HEAD)" = "${MOTIONEYE_COMMIT}"
python3 -m venv /opt/motioneye-venv
timeout 300 /opt/motioneye-venv/bin/pip --timeout 60 install --no-cache-dir --upgrade pip setuptools wheel
timeout 300 /opt/motioneye-venv/bin/pip --timeout 60 install --no-cache-dir /opt/motioneye-src
rm -rf /opt/motioneye-src
install -d -o root -g root -m 0755 /etc/motioneye /var/lib/motioneye /var/log/motioneye /run/motioneye

curl -fsSL --retry 3 --retry-all-errors --connect-timeout 15 --max-time 180 "https://github.com/bluenviron/mediamtx/releases/download/${MEDIAMTX_VERSION}/mediamtx_${MEDIAMTX_VERSION}_linux_amd64.tar.gz" -o "/tmp/mediamtx_${MEDIAMTX_VERSION}_linux_amd64.tar.gz"
curl -fsSL --retry 3 --retry-all-errors --connect-timeout 15 --max-time 60 "https://github.com/bluenviron/mediamtx/releases/download/${MEDIAMTX_VERSION}/mediamtx_${MEDIAMTX_VERSION}_linux_amd64.tar.gz.sha256sum" -o "/tmp/mediamtx_${MEDIAMTX_VERSION}_linux_amd64.tar.gz.sha256sum"
cd /tmp
sha256sum -c "mediamtx_${MEDIAMTX_VERSION}_linux_amd64.tar.gz.sha256sum"
tar -xzf "mediamtx_${MEDIAMTX_VERSION}_linux_amd64.tar.gz" mediamtx
install -m 0755 mediamtx /usr/local/bin/mediamtx
rm -f "/tmp/mediamtx_${MEDIAMTX_VERSION}_linux_amd64.tar.gz" "/tmp/mediamtx_${MEDIAMTX_VERSION}_linux_amd64.tar.gz.sha256sum" /tmp/mediamtx
