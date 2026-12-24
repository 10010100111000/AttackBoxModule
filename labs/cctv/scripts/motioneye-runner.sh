#!/usr/bin/env bash
set -euo pipefail

RTSP_URL="rtsp://127.0.0.1:8554/cctv"
PROBE_LOG="$(mktemp /tmp/cctv-rtsp-probe.XXXXXX)"
READY=0

# Supervisor starts MediaMTX and the publisher concurrently. Wait for the
# publisher to register path cctv before attempting the more expensive decode.
for attempt in $(seq 1 45); do
  if timeout 10 ffprobe -v error -rtsp_transport tcp \
      -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 \
      "$RTSP_URL" >"$PROBE_LOG" 2>&1 && test -s "$PROBE_LOG"; then
    READY=1
    break
  fi
  sleep 1
done

if [ "$READY" != 1 ]; then
  echo "MotionEye: RTSP path cctv did not become available within 45 seconds" >&2
  cat "$PROBE_LOG" >&2 || true
  rm -f "$PROBE_LOG"
  exit 1
fi

# Allow H.264 probing and an IDR frame, then require one actual decoded frame.
if timeout 15 ffmpeg -hide_banner -loglevel warning -rtsp_transport tcp \
    -i "$RTSP_URL" -map 0:v:0 -frames:v 1 -f null - \
    >/dev/null 2>"$PROBE_LOG"; then
  rm -f "$PROBE_LOG"
  echo "MotionEye: RTSP camera source delivered a decodable video frame"
  exec /opt/motioneye-venv/bin/meyectl startserver -c /etc/motioneye/motioneye.conf
fi

echo "MotionEye: RTSP path became available but did not deliver a decodable frame within 15 seconds" >&2
cat "$PROBE_LOG" >&2 || true
rm -f "$PROBE_LOG"
exit 1
