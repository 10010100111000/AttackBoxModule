#!/usr/bin/env python3
import sys

from motioneye import config, meyectl

sys.argv = [
    "meyectl",
    "startserver",
    "-c",
    "/etc/motioneye/motioneye.conf",
]
meyectl.load_settings()

main = config.get_main()
main.update({
    "@admin_username": "admin",
    "@normal_username": "user",
    "@admin_password": "989c5a8ee87a0e9521ec81a79187d162109282f0",
    "@lang": "en",
    "@enabled": True,
    "setup_mode": False,
    "webcontrol_port": 7999,
    "webcontrol_interface": 1,
    "webcontrol_localhost": True,
    "webcontrol_parms": 2,
})
config.set_main(main)

camera_ids = config.get_camera_ids()
if camera_ids:
    camera_id = camera_ids[0]
    camera = config.get_camera(camera_id)
else:
    camera = config.add_camera({
        "proto": "netcam",
        "host": "127.0.0.1",
        "port": 8554,
        "scheme": "rtsp",
        "path": "/cctv",
        "username": "",
        "password": "",
    })
    camera_id = camera.get("@id", 1)
    camera = config.get_camera(camera_id)

camera.update({
    "camera_name": "CAM 01",
    "still_images": True,
    "picture_output": True,
    "picture_filename": "%Y-%m-%d-%H-%M-%S",
    "capture_mode": "manual",
    "manual_snapshots": True,
    "streaming_port": "9081",
    "streaming_auth_mode": "disabled",
    "stream_localhost": True,
    "webcontrol_port": 7999,
    "webcontrol_interface": 1,
    "webcontrol_localhost": True,
    "webcontrol_parms": 2,
    "resolution": "640x480",
})
config.set_camera(camera_id, camera)
