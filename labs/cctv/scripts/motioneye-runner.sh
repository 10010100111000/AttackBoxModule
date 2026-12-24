#!/usr/bin/env bash
set -euo pipefail

RTSP_URL="rtsp://127.0.0.1:8554/cctv"
PROBE_LOG="$(mktemp /tmp/cctv-rtsp-probe.XXXXXX)"

# Supervisor starts MediaMTX and the publisher before this program. FFmpeg
# still needs time to probe H.264, wait for an IDR, and decode its first frame.
# A 3-second kill deadline interrupted that initialization and created a new
# RTSP reader session every few seconds without ever testing a complete frame.
if timeout 15 ffmpeg -hide_banner -loglevel warning -rtsp_transport tcp \
    -i "$RTSP_URL" -map 0:v:0 -frames:v 1 -f null - \
    >/dev/null 2>"$PROBE_LOG"; then
  rm -f "$PROBE_LOG"
  echo "MotionEye: RTSP camera source delivered a decodable video frame"
  exec /opt/motioneye-venv/bin/meyectl startserver -c /etc/motioneye/motioneye.conf
fi

echo "MotionEye: RTSP source did not deliver a decodable frame within 15 seconds" >&2
cat "$PROBE_LOG" >&2 || true
rm -f "$PROBE_LOG"
exit 1
