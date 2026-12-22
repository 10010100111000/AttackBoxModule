#!/usr/bin/env python3
"""Validate Networked's versioned flags, Challenge binding and source contract."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs" / "networked"
MANIFEST = LAB / "flags" / "releases" / "0.1.0.json"
CHALLENGE = ROOT / "challenges" / "networked" / "Networked.md"
FLAG_PATTERN = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def require(condition, message):
    if not condition:
        raise SystemExit(message)


manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
flags = manifest.get("flags", {})
require(manifest.get("version") == "0.1.0", "Unexpected Networked release version")
require(set(flags) == {"web", "user", "root"}, "Manifest must define Web, User and Root flags")

for name, value in flags.items():
    require(bool(FLAG_PATTERN.fullmatch(value)), f"Invalid {name} flag format")
    actual = (LAB / "flags" / f"{name}.txt").read_text(encoding="utf-8").strip()
    require(actual == value, f"{name}.txt does not match the release Manifest")

challenge = CHALLENGE.read_text(encoding="utf-8")
require("lab: networked" in challenge, "Challenge is not bound to the networked Lab")
require("category: Linux Privilege Escalation" in challenge, "Unexpected Challenge category")
require("level: easy" in challenge, "Unexpected Challenge difficulty")

blocks = re.findall(r"~~~quiz\s*\n(.*?)\n~~~", challenge, flags=re.S)
flag_answers = []
for block in blocks:
    kind = re.search(r"^kind:\s*(\w+)\s*$", block, flags=re.M)
    answer = re.search(r'^answer:\s*"([^"]+)"\s*$', block, flags=re.M)
    require(kind is not None and answer is not None, "Malformed Quiz block")
    if kind.group(1) == "flag":
        flag_answers.append(answer.group(1))

require(flag_answers == [flags["web"], flags["user"], flags["root"]],
        "Challenge Web/User/Root Flag answers do not match the Manifest in order")

dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
require("COPY flags/releases/0.1.0.json /etc/networked/release.json" in dockerfile,
        "Dockerfile is not bound to the versioned release Manifest")
require("COPY config/php-legacy-handler.conf /etc/httpd/conf.d/zz-networked-php-handler.conf" in dockerfile,
        "The original Networked PHP handler override is not installed")
php_handler = (LAB / "config" / "php-legacy-handler.conf").read_text(encoding="utf-8")
require("AddHandler php5-script .php" in php_handler,
        "The original unanchored PHP handler behavior is missing")
require("AddType text/html .php" in php_handler,
        "The original PHP MIME handler is missing")
require("COPY config/php.conf" not in dockerfile,
        "Do not replace the package PHP module configuration")

checker = (LAB / "system" / "check_attack.php").read_text(encoding="utf-8")
require('exec("nohup /bin/rm -f $path$value > /dev/null 2>&1 &");' in checker,
        "The original cron filename handling behavior is missing")

change = (LAB / "system" / "changename.sh").read_text(encoding="utf-8")
require("/sbin/ifup guly0" in change, "The original network-scripts path is missing")
require("NAME PROXY_METHOD BROWSER_ONLY BOOTPROTO" in change,
        "The expected changename input sequence is missing")

print("PASS: Networked Manifest, Challenge flags, original PHP handler, cron checker and ifup script contract")
