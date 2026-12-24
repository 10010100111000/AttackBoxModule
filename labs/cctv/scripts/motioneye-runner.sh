#!/usr/bin/env bash
set -euo pipefail

RTSP_URL="rtsp://127.0.0.1:8554/cctv"

# MotionEye starts Motion asynchronously. Do not start it until the publisher
# is serving an actual decodable frame; an open TCP port is not sufficient.
for attempt in $(seq 1 45); do
  if timeout 3 ffmpeg -hide_banner -loglevel error -rtsp_transport tcp \
      -i "$RTSP_URL" -frames:v 1 -f null - >/dev/null 2>&1; then
    echo "MotionEye: RTSP camera source is ready"
    exec /opt/motioneye-venv/bin/meyectl startserver -c /etc/motioneye/motioneye.conf
  fi
  sleep 1
done

echo "MotionEye: RTSP camera source did not produce a frame within 45 attempts" >&2
exit 1
