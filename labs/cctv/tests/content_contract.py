#!/usr/bin/env python3
"""Static source, Flag, Challenge and runtime-contract checks for CCTV."""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs/cctv"

FLAGS = {
    "web": "TTP{cctv_web_monitor_notes_8e4d6f2a}",
    "user": "TTP{cctv_sa_mark_user_39a7b5c1}",
    "root": "TTP{cctv_motion_root_6d2f9a41}",
}

CHALLENGES = {
    "challenges/cctv-web/Monitoring Console.md": {
        "category": "Web Security",
        "level": "easy",
        "tags": ["SQLi"],
        "answers": ["1.37.63", FLAGS["web"]],
        "flag_answers": [FLAGS["web"]],
    },
    "challenges/cctv-user/Staff Access.md": {
        "category": "Linux Fundamentals",
        "level": "easy",
        "tags": ["PCAP Analysis", "Credential Reuse", "SQLi", "Password Cracking", "SSH"],
        "answers": ["password1", "sa_mark", FLAGS["user"]],
        "flag_answers": [FLAGS["user"]],
    },
    "challenges/cctv/Control Room.md": {
        "category": "Linux Privilege Escalation",
        "level": "easy",
        "tags": ["Command Injection", "SQLi", "Password Cracking", "PCAP Analysis", "Credential Reuse", "SSH"],
        "answers": [FLAGS["web"], FLAGS["user"], FLAGS["root"]],
        "flag_answers": [FLAGS["web"], FLAGS["user"], FLAGS["root"]],
    },
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"CCTV contract failed: {message}")


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def main() -> None:
    for source_path in (
        "labs/cctv/tests/zoneminder-sqli-smoke.py",
        "labs/cctv/tests/motioneye-cve-smoke.py",
        "labs/cctv/tests/motion-control-root-smoke.py",
    ):
        ast.parse(read(source_path), filename=source_path)

    manifest = json.loads((LAB / "flags/releases/1.0.0.json").read_text(encoding="utf-8"))
    require(manifest["lab"] == "cctv" and manifest["version"] == "1.0.0", "Flag manifest identity")
    manifest_flags = {item["id"]: item["value"] for item in manifest["flags"]}
    require(manifest_flags == FLAGS, "Flag manifest values")
    require(len(set(FLAGS.values())) == 3, "Flags must be unique")

    for name in ("user", "root"):
        value = FLAGS[name]
        path = LAB / "flags" / f"{name}.txt"
        require(path.read_text(encoding="utf-8").strip() == value, f"{name} Flag file")
        require(re.fullmatch(r"TTP\{[a-z0-9_]{16,40}\}", value) is not None, f"{name} Flag format")
    require(re.fullmatch(r"TTP\{[a-z0-9_]{16,40}\}", FLAGS["web"]) is not None, "web Flag format")

    for relative, expected in CHALLENGES.items():
        content = read(relative)
        front = re.match(r"(?s)^---\s*\n(.*?)\n---\s*\n", content)
        require(front is not None, f"{relative}: front matter")
        meta = front.group(1)
        require(re.search(r"(?m)^lab:\s*cctv\s*$", meta) is not None, f"{relative}: lab")
        require(re.search(r"(?m)^category:\s*" + re.escape(expected["category"]) + r"\s*$", meta) is not None, f"{relative}: category")
        require(re.search(r"(?m)^level:\s*" + re.escape(expected["level"]) + r"\s*$", meta) is not None, f"{relative}: level")
        tags = re.findall(r"(?m)^  - (.+?)\s*$", meta)
        require(bool(tags), f"{relative}: tags block")
        require(tags == expected["tags"], f"{relative}: tags {tags!r}")

        quiz_blocks = re.findall(r"(?ms)^~~~quiz\s*\n(.*?)^~~~\s*$", content)
        require(len(quiz_blocks) == len(expected["answers"]), f"{relative}: quiz count")
        answers = []
        flag_answers = []
        for block in quiz_blocks:
            answer = re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', block)
            kind = re.search(r"(?m)^kind:\s*(question|flag)\s*$", block)
            require(answer is not None and kind is not None, f"{relative}: quiz answer/kind")
            require(re.search(r"(?m)^hint:\s*\|\s*$", block) is not None, f"{relative}: multiline hint")
            require(re.search(r"(?m)^[ \t]{2,}\S", block) is not None, f"{relative}: hint body")
            require(re.search(r"(?m)^match:\s*trim\s*$", block) is not None, f"{relative}: answer matching")
            answers.append(answer.group(1))
            if kind.group(1) == "flag":
                flag_answers.append(answer.group(1))
        require(answers == expected["answers"], f"{relative}: answers")
        require(flag_answers == expected["flag_answers"], f"{relative}: Flag objectives")

        require("cctv.ttp" in content and "hosts 文件" in content, f"{relative}: initial hostname mapping")
        if relative == "challenges/cctv-web/Monitoring Console.md":
            require("http://cctv.ttp/" in content, "Web Challenge exposes its direct application entry")

    dockerfile = read("labs/cctv/Dockerfile")
    require("FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09" in dockerfile, "Ubuntu 24.04 base image digest")
    require("ZM_TAG=1.37.63" in dockerfile and "MOTIONEYE_TAG=0.43.1b4" in dockerfile, "vulnerable application versions")
    require("MOTION_TAG=release-4.7.1" in dockerfile, "Motion version")
    require("setcap cap_net_raw=eip /usr/bin/tcpdump" in dockerfile, "tcpdump capability")
    require("fdisk v4l-utils" in dockerfile, "MotionEye runtime utilities")
    require("cctv-zoneminder-runner" in dockerfile, "database-gated ZoneMinder startup")
    require("EXPOSE 22 80" in dockerfile, "public service boundary")
    build_script = read("labs/cctv/scripts/build-components.sh")
    vendor_script = read("labs/cctv/scripts/vendor-upstream.sh")
    require("-DZM_DB_HOST=localhost" in vendor_script, "ZoneMinder vendor build uses the original MySQL Unix socket")
    require("passwd" in dockerfile and "command -v usermod" in dockerfile and "usermod -aG mysql www-data" in dockerfile, "www-data can be added to the MySQL socket group")
    require('VENDOR_DIR="${CCTV_VENDOR_DIR:-/tmp/cctv-vendor}"' in build_script and "sha256sum -c SHA256SUMS" in build_script and "zoneminder-1.37.63-ubuntu2404-rootfs.tar.gz" in build_script, "vendor mount expands locally and ZoneMinder uses the verified compiled rootfs")
    require("--no-index" in build_script and "--find-links" in build_script and "python-requirements.lock" in build_script, "MotionEye installs only the committed offline wheelhouse")
    require("motion_4.7.1-1_amd64.deb" in build_script and "dpkg-query -W" in build_script and "mediamtx_v1.12.3_linux_amd64.tar.gz" in build_script, "Motion and MediaMTX install from local archived packages and verify installed version")
    require("git clone" not in build_script and "curl " not in build_script, "application build has no live GitHub or PyPI dependency")
    require("timeout 900 apt-get update" in dockerfile and "timeout 30m docker build" in read(".github/workflows/cctv-build-smoke.yml"), "bounded image build and package operations")
    require("RUN --mount=type=bind,source=vendor,target=/tmp/cctv-vendor,ro" in dockerfile, "vendor archives are mounted read-only and excluded from image layers")
    mysql_runner = read("labs/cctv/scripts/mysql-runner.sh")
    require("zmuser'@'localhost" in mysql_runner and "GRANT ALL PRIVILEGES ON zm.* TO 'zmuser'@'localhost'" in mysql_runner and "zmuser'@'127.0.0.1" not in mysql_runner, "ZoneMinder local socket database account")
    require('test ! -e /opt/zoneminder' in build_script and 'test ! -e /opt/motioneye-src' in build_script, "application sources are not copied into the target image")
    require("apt-get purge -y" in dockerfile and "apt-get autoremove --purge -y" in dockerfile, "build dependency cleanup")
    require("groupadd --gid 2000 mark" in dockerfile and "useradd --uid 2000 --gid 2000" in dockerfile, "mark account ID")
    require("groupadd --gid 2001 sa_mark" in dockerfile and "useradd --uid 2001 --gid 2001" in dockerfile, "sa_mark account ID")
    require("groupadd --gid 2005 video-service" in dockerfile and "useradd --uid 2005 --gid 2005" in dockerfile, "video service account ID")
    for path in ("COPY config/", "COPY scripts/", "COPY flags/"):
        require(path in dockerfile, f"Docker build context {path}")
    require("COPY site/ /var/www/securevision/" in dockerfile, "first-party SecureVision page is copied into the web root")

    seed_sql = read("labs/cctv/scripts/seed-zone-minder.sql")
    require("$2y$10$t5z8uIT.n9uCdHCNidcLf.39T1Ui9nrlCkdXrzJMnJgkTiAvRUM6m" in seed_sql, "original admin hash")
    require("$2y$10$p2Jdv7dSPbPertKqT.yLN.UR3TiRvvVj4I6moa9AFUyFenRr3/0cG" in seed_sql, "original mark hash")
    require("$2y$10$cmytVWFRnt1XfqsItsJRVe/ApxWxcIFQcURnm5N.rhlULwM0jrtbm" in seed_sql, "original superadmin hash")
    require(FLAGS["web"] in seed_sql, "Web Flag database seed")
    require("Archived maintenance review" in seed_sql and "Migration Review" in seed_sql, "archived and visible event fixtures")
    require("INSERT INTO Events_Tags" in seed_sql, "removetag SQLi tag fixture")
    require("INSERT INTO Event_Data" in seed_sql, "hidden event-data Web Flag")
    require("VALUES (999999, 1, 1" in seed_sql, "orphan Event_Data Web Flag")
    user_seed = seed_sql.split("INSERT INTO Users", 1)[1].split("INSERT INTO Monitors", 1)[0]
    require(user_seed.count("  0,\n  0,\n  ''") == 2, "API disabled for added users")
    require("`APIEnabled` = 0" in seed_sql, "API disabled for admin")
    require("`Groups` = 'Edit'" in seed_sql, "quoted MySQL reserved user column")
    require("`Monitors`, `Groups`, `Devices`" in seed_sql, "quoted user insert columns")

    seed_motion = read("labs/cctv/scripts/seed-motioneye.py")
    require('"picture_output": False' in seed_motion and '"picture_output_motion": False' in seed_motion and '"@manual_snapshots": True' in seed_motion, "manual snapshot mode")
    require('"framerate": 5' in seed_motion, "Motion camera framerate matches the RTSP publisher")
    motion_conf = read("labs/cctv/config/motion.conf")
    require("log_file /var/log/motioneye/motion.log" in motion_conf, "Motion runtime diagnostics are persisted")
    require('"snapshot_filename": "%Y-%m-%d-%H-%M-%S"' in seed_motion and '"picture_filename": ""' in seed_motion, "manual snapshot filename")
    require('"@admin_password": "989c5a8ee87a0e9521ec81a79187d162109282f0"' in seed_motion, "MotionEye admin signing hash")

    zm_sqli_test = read("labs/cctv/tests/zoneminder-sqli-smoke.py")
    require("ZMSESSID" in zm_sqli_test and "removetag" in zm_sqli_test and "SLEEP(2)" in zm_sqli_test, "live CVE-2024-51482 SQL injection test")
    require('BASE = os.environ.get("CCTV_BASE_URL"' in zm_sqli_test and 'CCTV_BASE_URL="$BASE_URL" python3' in read("labs/cctv/tests/smoke.sh"), "SQLi verification uses the external HTTP player entry")
    require(
        "0 UNION SELECT 1,2,NOW(),4" in zm_sqli_test
        and "0 UNION SELECT 1,2,3,4" not in zm_sqli_test
        and "AssignedDate (column 3) is TIMESTAMP" in zm_sqli_test
        and "Event_Data" in zm_sqli_test
        and FLAGS["web"] in zm_sqli_test,
        "live boolean SQLi uses a type-correct four-column Events_Tags UNION",
    )
    require(
        "def response_for_tid(tid: str) -> tuple[int, bytes]:" in zm_sqli_test
        and "status, body = response_for_tid(" in zm_sqli_test
        and 'if "response" not in payload:' in zm_sqli_test
        and 'if payload.get("response") == 0:' in zm_sqli_test
        and "true_status != 1 or false_status != 0" in zm_sqli_test
        and "true_status != 200 or false_status != 500" not in zm_sqli_test,
        "ZoneMinder boolean SQLi oracle distinguishes JSON response bodies, not HTTP status codes",
    )
    require("def extract_sql_value(expression: str" in zm_sqli_test and "LENGTH({expression}) > {middle}" in zm_sqli_test and "ASCII(SUBSTRING({expression},{position},1)) > {middle}" in zm_sqli_test, "boolean SQLi extracts the Web Flag length and each character")
    require("extracted_web_flag = extract_sql_value(FLAG_QUERY)" in zm_sqli_test and "extracted_web_flag != WEB_FLAG" in zm_sqli_test and "WEB_FLAG=" in zm_sqli_test and "flag_status = boolean_status" not in zm_sqli_test, "character-by-character Web Flag extraction is compared with the Flag Manifest")
    require("assert_orphan_flag_not_exposed" in zm_sqli_test and "view=events" in zm_sqli_test and "/zm/api/events.json" in zm_sqli_test, "orphan Event_Data Web Flag is checked against the normal Events UI and API before SQLi")
    require("api_status not in (200, 401, 403)" in zm_sqli_test and "api_status not in (200, 401, 403, 404)" not in zm_sqli_test, "Events API visibility check rejects a missing or incorrect endpoint")
    require("hash_expression = " in zm_sqli_test and "ASCII(SUBSTRING" in zm_sqli_test and "MARK_BCRYPT_HASH=" in zm_sqli_test, "authenticated SQLi extracts mark bcrypt hash through the boolean oracle")
    require('"Host": "cctv.ttp"' in zm_sqli_test and "login_status" in zm_sqli_test and "body_excerpt" in zm_sqli_test, "ZoneMinder login host and failure diagnostics")
    motioneye_test = read("labs/cctv/tests/motioneye-cve-smoke.py")
    motioneye_tree = ast.parse(
        motioneye_test,
        filename="labs/cctv/tests/motioneye-cve-smoke.py",
    )
    motioneye_functions = {
        node.name: node
        for node in motioneye_tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    require(
        "compute_signature" in motioneye_functions,
        "motionEye signature helper is defined at module scope",
    )
    require(
        "signed_request" in motioneye_functions,
        "motionEye signed-request helper is defined at module scope",
    )
    signature_calls = [
        node
        for node in ast.walk(motioneye_functions["signed_request"])
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "compute_signature"
    ]
    require(
        bool(signature_calls),
        "motionEye signed requests call the module-level signature helper",
    )
    require(
        "compute_signature" in motioneye_test
        and "image_file_name" in motioneye_test
        and "/config/0/set/" in motioneye_test
        and '"capture_mode": "interval-snapshots"' in motioneye_test
        and '"snapshot_interval": 10' in motioneye_test
        and '"manual_snapshots": False' in motioneye_test
        and ".%Y-%m-%d-%H-%M-%S" in motioneye_test
        and "/action/{camera_id}/snapshot/" not in motioneye_test
        and "seq 1 70" in motioneye_test
        and "cctv-cve-2025-60787" in motioneye_test,
        "CVE-2025-60787 follows the public 10-second interval-snapshot trigger path",
    )
    require('ADMIN_PASSWORD = os.environ.get("CCTV_CAPTURED_PASSWORD", "")' in motioneye_test and "hashlib.sha1(ADMIN_PASSWORD.encode" in motioneye_test and "MOTION_CONFIG" not in motioneye_test, "motionEye test derives admin signing key from captured sa_mark password")
    require('CCTV_MOTIONEYE_BASE_URL' in motioneye_test and 'parsed_base.port != 18765' in motioneye_test, "motionEye exploit is sent through the runner SSH-forwarded endpoint")
    require('["sshpass", "-p", MARK_PASSWORD, "ssh"' in motioneye_test and "camera-" in motioneye_test and "stat -c %u" in motioneye_test, "motionEye test uses mark SSH to verify persisted config and root execution")
    require(
        "expected_root_flag" in motioneye_test
        and "cat /root/root.txt" in motioneye_test
        and "chmod 0644 {MARKER}" in motioneye_test
        and "stat -c %a {MARKER}" in motioneye_test
        and "actual_root_flag != root_flag" in motioneye_test
        and "touch {MARKER}" not in motioneye_test,
        "motionEye exploit retrieves and compares the exact Root Flag"
    )
    require("retrieved and matched the exact Root Flag" in motioneye_test, "motionEye runtime result reports exact Root Flag comparison")
    require("docker exec" not in motioneye_test and "docker cp" not in motioneye_test, "motionEye test runs on the external player side")
    motion_control_test = read("labs/cctv/tests/motion-control-root-smoke.py")
    require("127.0.0.1:7999" in motion_control_test and "picture_filename" in motion_control_test and "emulate_motion" in motion_control_test and "cctv-motion-control-2026" in motion_control_test, "live unauthenticated Motion control alternate root path")
    require("urllib.parse.quote(value, safe=\"/()\")" in motion_control_test, "Motion 4.7.1 URI encoding preserves parentheses and path separators")
    require('["sshpass", "-p", MARK_PASSWORD, "ssh"' in motion_control_test and "curl -fsS" in motion_control_test, "Motion Beyond Root requests originate from mark SSH session")
    require("docker exec" not in motion_control_test and "docker cp" not in motion_control_test, "Motion Beyond Root test runs from the external player side")

    require('"GET", f"/config/{camera_id}/get/"' not in motioneye_test and "build_exploit_config" in motioneye_test, "CVE-2025-60787 test follows upstream set-config request flow")

    smoke = read("labs/cctv/tests/smoke.sh")
    require("MARK_BCRYPT_HASH=" in smoke and "CCTV_ROCKYOU_WORDLIST" in smoke and "john --format=bcrypt" in smoke and "RockYou-10 offline bcrypt cracking: PASS" in smoke, "player path cracks the SQLi-recovered bcrypt hash with John and the pinned RockYou wordlist")
    require('mark_password="$(cat /tmp/cctv-mark-password)"' in smoke and 'mark_password="opensesame"' not in smoke, "SSH mark login uses the recovered dictionary password, not a hardcoded value")
    require('tcpdump -ni lo -A -l -s0 "tcp dst port 5000"' in smoke and "AUTH sa_mark" in smoke and "captured_password" in smoke, "live plaintext maintenance credential capture")
    require("zoneminder-sqli-smoke.py" in smoke and "motioneye-cve-smoke.py" in smoke and "motion-control-root-smoke.py" not in smoke, "intended player chain excludes the separate Motion Beyond Root path")
    require("http://127.0.0.1:9081/" in smoke and "cctv-motion-frame.jpg" in smoke, "Motion camera produces a live MJPEG frame before exploit validation")

    require('capture_output="$(timeout 50 sshpass -p "$mark_password" ssh' in smoke and 'CCTV_CAPTURED_PASSWORD="$captured_password"' in smoke and 'cat /home/sa_mark/user.txt' in smoke and 'test "$user_flag" = "TTP{cctv_sa_mark_user_39a7b5c1}"' in smoke, "SSH mark captures the live maintenance password and SSH sa_mark retrieves the User Flag")
    require('/tmp/cctv-captured-password' in smoke and 'chmod 0600 /tmp/cctv-captured-password' in smoke, "captured sa_mark password is persisted securely for the following SSH verification step")
    require("18765:127.0.0.1:8765" in smoke and 'CCTV_MOTIONEYE_BASE_URL="http://127.0.0.1:18765"' in smoke and "motioneye-cve-smoke.py" in smoke, "motionEye exploit is sent from the runner through the SSH local forward")
    require("SSH-forwarded motionEye exact Root Flag retrieval: PASS" in smoke, "intended player path summary reports exact Root Flag retrieval, not only command execution")
    require("test -r /etc/motioneye/motion.conf" in smoke and "test ! -r /etc/supervisor/conf.d/cctv.conf" in smoke and "/proc/$protocol_client_pid/environ" in smoke, "mark can read vulnerable MotionEye config but not protected service bootstrap metadata")

    supervisor = read("labs/cctv/config/supervisord.conf")
    require('PROTOCOL_PASSWORD="X1l9fx1ZjS7RZb"' in supervisor, "live maintenance protocol credential")
    require("[program:protocol-server]" in supervisor and "[program:protocol-client]" in supervisor, "live protocol peers")
    protocol_server = read("labs/cctv/scripts/protocol_server.py")
    protocol_client = read("labs/cctv/scripts/protocol_client.py")
    require('Server(("127.0.0.1", 5000)' in protocol_server, "single-container maintenance server binds loopback TCP")
    require('HOST = os.environ.get("PROTOCOL_HOST", "127.0.0.1")' in protocol_client and 'socket.create_connection((HOST, PORT)' in protocol_client, "separate maintenance client connects over real loopback TCP")
    require("user=video" in supervisor and 'PROTOCOL_HOST="127.0.0.1"' in supervisor, "maintenance peers run as the restricted video service account in the same target")
    require('tcpdump -ni lo -A -l -s0 "tcp dst port 5000"' in read("labs/cctv/tests/smoke.sh"), "mark captures the live same-container loopback packet exchange")
    require("[program:motioneye]" in supervisor and "[program:camera-publisher]" in supervisor, "live camera services")
    require("cctv-motioneye-runner" in supervisor, "MotionEye waits for the local RTSP publisher")
    require("-g 10 -keyint_min 10 -sc_threshold 0" in supervisor and "-rtsp_transport tcp" in supervisor, "RTSP publisher sends decodable H.264 keyframes every two seconds over TCP")
    mediamtx = read("labs/cctv/config/mediamtx.yml")
    require("rtspTransports: [tcp]" in mediamtx, "MediaMTX and the local RTSP publisher use TCP")
    motioneye_runner = read("labs/cctv/scripts/motioneye-runner.sh")
    require("seq 1 45" in motioneye_runner and "timeout 10 ffprobe" in motioneye_runner and "select_streams v:0" in motioneye_runner, "MotionEye waits for the RTSP publisher path before decoding")
    require("timeout 15 ffmpeg" in motioneye_runner and "-map 0:v:0 -frames:v 1" in motioneye_runner and "rtsp://127.0.0.1:8554/cctv" in motioneye_runner and "meyectl startserver" in motioneye_runner, "MotionEye requires one decoded RTSP video frame")
    require("mktemp /tmp/cctv-rtsp-probe" in motioneye_runner and 'cat "$PROBE_LOG"' in motioneye_runner, "RTSP readiness failures preserve decoder diagnostics")
    require("cctv-zoneminder-runner" in supervisor, "ZoneMinder waits for database initialization")
    healthcheck = read("labs/cctv/scripts/healthcheck.sh")
    require("db-initialized" in healthcheck and "zm.Users" in healthcheck, "database seed health gate")
    require("runuser -u www-data" in healthcheck and "protocol=socket" in healthcheck and "mysqld.sock" in healthcheck and "MYSQL_PWD=zmpass" in healthcheck, "ZoneMinder runtime account database socket access")
    require("http://127.0.0.1:9081/" in healthcheck and "timeout 8 ffmpeg" in healthcheck and "-f mpjpeg" in healthcheck, "container health decodes a live multipart Motion MJPEG frame")

    source = json.loads((LAB / "source-lock.json").read_text(encoding="utf-8"))
    g35 = source["g35_review"]
    require(g35["status"] == "PASS" and g35["e2e_authorized"] is True, "G3.5 static review passed and runtime validation is authorized")
    workflow = read(".github/workflows/cctv-build-smoke.yml")
    require("g35_passed" in workflow and "inputs.g35_passed == true" in workflow, "player E2E workflow requires explicit G3.5 approval")
    require('captured_password="$(cat /tmp/cctv-captured-password)"' in workflow and 'sshpass -p "$captured_password"' in workflow and "sshpass -p 'X1l9fx1ZjS7RZb'" not in workflow, "sa_mark SSH verification reuses the password recovered from live packet capture")
    require("/tmp/cctv-captured-password" in workflow.split("      - name: Cleanup", 1)[-1], "captured sa_mark password is removed by the final workflow cleanup")
    topology = source["ttp_reconstruction"]["network_topology_adaptation"]
    require(topology["status"] == "accepted_by_user" and topology["target_runtime"] == "one Linux target container and one network namespace", "single-container topology is the approved TTP design")
    require(topology["capture_interface"] == "loopback" and "real TCP" in topology["fidelity_statement"], "single-container adaptation preserves live packet capture")
    require("separate Docker Bridge peer address" in topology["not_reproduced"], "original bridge topology difference is explicit")
    password_cracking = source["ttp_reconstruction"]["password_cracking"]
    require(password_cracking["target_password"] == "password1", "TTP mark password is the selected RockYou candidate")
    require(password_cracking["wordlist"]["repository"] == "danielmiessler/SecLists" and password_cracking["wordlist"]["commit"] == "d3d6b5508b08e469e2e59560e6251b9f0fbf10f3", "RockYou wordlist source is pinned")
    require(password_cracking["wordlist"]["path"] == "Passwords/Leaked-Databases/rockyou-10.txt" and password_cracking["wordlist"]["sha256"] == "2d001167e20f3a8c27c8eada9dc606b50c15eb3a5dfc3822d41da2234c058956", "RockYou wordlist path and SHA-256 are locked")
    require(password_cracking["wordlist"]["target_password_position"] == 27, "mark password is present in the pinned RockYou-10 list")
    require(source["components"]["zoneminder"]["version"] == "1.37.63", "ZoneMinder source lock")
    require(source["components"]["motioneye"]["version"] == "0.43.1b4", "MotionEye source lock")
    require(source["components"]["motion"]["version"] == "4.7.1", "Motion source lock")
    require(source["ttp_reconstruction"]["host_mapping"]["ttp"] == "cctv.ttp", "TTP hostname mapping")
    require(source["ttp_reconstruction"]["host_mapping"]["required"] is True, "hosts mapping requirement")
    require(source["ttp_reconstruction"]["account_ids"] == {"mark": {"uid": 2000, "gid": 2000}, "sa_mark": {"uid": 2001, "gid": 2001}, "video": {"uid": 2005, "gid": 2005}}, "TTP account IDs")
    require(source["ttp_reconstruction"]["flag_contract"]["web"]["selector"].endswith("EventId=999999, MonitorId=1, FrameId=1 (orphan row; no matching Events record)"), "orphan Web Flag selector")
    require(source["ttp_reconstruction"]["zone_minder_api_access"]["per_user"] == {"admin": 0, "mark": 0, "superadmin": 0}, "ZoneMinder API access boundary")
    require(source["ttp_reconstruction"]["flag_locations"]["web"].startswith("ZoneMinder zm.Event_Data.Data"), "Web Flag location matches the orphan Event_Data row")
    require(source["ttp_reconstruction"]["seeded_monitoring_data"]["visible_events"] == ["Front Entrance Motion Review", "Reception Activity"], "visible event names match SQL seed")
    motioneye_paths = source["ttp_reconstruction"]["motioneye_auth_paths"]
    require(motioneye_paths["intended"]["sha1_of_sa_mark_password"] == "989c5a8ee87a0e9521ec81a79187d162109282f0", "intended sa_mark password reuse hash")
    history = source["components"]["motioneye"]["additional_security_history"]
    require("CVE-2026-32315" in history and "CVE-2026-46488" in history, "post-release motionEye alternate vulnerabilities documented")

    site_source = source["ttp_reconstruction"]["securevision_site"]["template_source"]
    require(site_source["repository"] == "10010100111000/AttackBoxModule", "SecureVision is first-party repository content")
    require(site_source["source_page"] == "labs/cctv/site/index.html" and site_source["source_stylesheet"] == "labs/cctv/site/styles.css", "SecureVision page and stylesheet are local")
    require(site_source["external_assets"] == [], "SecureVision has no third-party runtime assets")
    site_html = read("labs/cctv/site/index.html")
    site_css = read("labs/cctv/site/styles.css")
    for fragment in ("SecureVision", "A clearer view of what matters.", "Staff Login", 'href="/zm/"', 'id="services"', 'id="about"', 'id="contact"'):
        require(fragment in site_html, f"first-party SecureVision page: {fragment}")
    require('href="/styles.css"' in site_html and "--ink:" in site_css and "@media" not in site_css, "local desktop-only SecureVision stylesheet without mobile layout rules")
    require("eyefortress" not in site_html.lower() and "evolvedgamerr" not in site_html.lower(), "no unlicensed upstream website branding")
    require("COPY site/ /var/www/securevision/" in dockerfile, "first-party SecureVision page is copied from the repository")
    require("evolvedgamerr/EYEFORTRESS-CCTV-WEBSITE" not in build_script and "git clone" not in build_script, "Docker build has no third-party website clone")
    vendor_manifest = json.loads(read("labs/cctv/vendor/manifest.json"))
    require(vendor_manifest["components"]["zoneminder"]["commit"] == source["components"]["zoneminder"]["commit"], "ZoneMinder vendor source commit matches the source lock")
    require(vendor_manifest["components"]["motioneye"]["commit"] == source["components"]["motioneye"]["commit"], "MotionEye vendor source commit matches the source lock")
    require(vendor_manifest["components"]["motion"]["commit"] == source["components"]["motion"]["commit"], "Motion vendor source commit matches the source lock")
    require(vendor_manifest["components"]["mediamtx"]["version"] == source["components"]["mediamtx"]["version"], "MediaMTX vendor version matches the source lock")
    require("labs/cctv/vendor/SHA256SUMS" in source["vendor_bundle"]["checksums"], "vendor checksum manifest is source-locked")
    require("rockyou-10.txt" in read("labs/cctv/vendor/SHA256SUMS"), "RockYou-10 is committed with the vendor bundle")
    require(vendor_manifest["test_data"]["rockyou_10"]["license_file"] == "licenses/seclists-LICENSE" and "licenses/seclists-LICENSE" in read("labs/cctv/vendor/SHA256SUMS") and "MIT License" in read("labs/cctv/vendor/licenses/seclists-LICENSE"), "SecLists test data license is committed and checksummed")
    require("cctv-motioneye-runner" in read("labs/cctv/Dockerfile"), "MotionEye RTSP readiness runner is installed in the image")
    require("timeout 15 ffmpeg" in read("labs/cctv/tests/smoke.sh") and "-f mpjpeg -i http://127.0.0.1:9081/" in read("labs/cctv/tests/smoke.sh"), "player-service smoke decodes the multipart Motion MJPEG endpoint")
    catalog = json.loads(read("catalog/lab-images.json"))
    entries = [item for item in catalog["images"] if item["slug"] == "cctv"]
    require(len(entries) == 1, "image catalog record")
    require(entries[0]["status"] == "unpublished", "image must remain unpublished before acceptance")

    print("CCTV static source, account, service, Flag, Challenge and taxonomy contracts: PASS")


if __name__ == "__main__":
    main()
