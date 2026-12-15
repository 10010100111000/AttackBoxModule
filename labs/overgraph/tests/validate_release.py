#!/usr/bin/env python3
"""Validate OverGraph's release manifest, baked Flags, Challenge answers and tags."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs/overgraph"
MANIFEST = json.loads((LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
FLAGS = MANIFEST["flags"]
EXPECTED = {"account", "admin_console", "user", "root"}
STAGES = {"account": "account", "admin": "admin_console", "user": "user", "root": "root"}
SOURCE_LOCK = json.loads((LAB / "source-lock.json").read_text(encoding="utf-8"))
PACKAGE = json.loads((LAB / "package.json").read_text(encoding="utf-8"))
FFMPEG = next(item for item in SOURCE_LOCK["components"] if item["name"] == "FFmpeg")

assert MANIFEST["version"] == "0.1.0"
assert set(FLAGS) == EXPECTED
assert len(set(FLAGS.values())) == len(EXPECTED)
for name, value in FLAGS.items():
    assert re.fullmatch(r"TTP\{[a-z2-7]{16}\}", value), name
    assert (LAB / "flags" / f"{name}.txt").read_text(encoding="utf-8").strip() == value, name

expected_challenges = {
    "overgraph-account": ["account"],
    "overgraph-operations-review": ["account", "admin"],
    "overgraph-media-processing": ["account", "admin", "user"],
    "overgraph-system-integrity": ["account", "admin", "user", "root"],
}

allowed_tags = {
    "NoSQLi", "Authentication Bypass", "IDOR", "Open Redirect", "XSS", "CSRF",
    "SSRF", "Memory Corruption", "OTP Bypass", "GraphQL",
    "AngularJS CSTI", "HLS", "Local File Read", "SSH", "SUID"
}
for challenge, stage_ids in expected_challenges.items():
    files = [p for p in (ROOT / "challenges" / challenge).glob("*.md") if p.name != "writeup.md"]
    assert len(files) == 1, challenge
    path = files[0]
    content = path.read_text(encoding="utf-8")
    front = re.match(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", content, re.S)
    assert front, f"{challenge}: frontmatter missing"
    frontmatter, body = front.groups()
    assert re.search(r"(?m)^lab: overgraph$", frontmatter), challenge
    for field in ("category:", "tags:", "summary:", "level:"):
        assert field in frontmatter, f"{challenge}: missing {field} metadata"
    brief = body.split("~~~quiz", 1)[0]
    assert "http://graph.trytopwn.test/" in brief, f"{challenge}: direct public entry missing"
    assert "graph.trytopwn.test" in brief and "internal.graph.trytopwn.test" in brief and "internal-api.graph.trytopwn.test" in brief, f"{challenge}: hosts mapping incomplete"
    assert "将靶机 IP 映射到" in brief, f"{challenge}: hosts mapping instructions missing"
    assert not re.search(r"继续从上一|前一阶段|previous stage|same target and the access established|Continue from the previous", brief, re.I), f"{challenge}: depends on previous Challenge state"
    quiz_blocks = re.findall(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$", body)
    assert len(quiz_blocks) == len(stage_ids), f"{challenge}: quiz block count mismatch"
    for index, quiz in enumerate(quiz_blocks, 1):
        assert re.search(r"(?m)^kind:\s*flag\s*$", quiz), f"{challenge}: quiz {index} is not a Flag"
        assert re.search(r"(?m)^prompt:\s*\|\s*$", quiz), f"{challenge}: quiz {index} prompt missing"
        assert re.search(r"(?m)^match:\s*trim\s*$", quiz), f"{challenge}: quiz {index} match mode missing"
        assert re.search(r"(?m)^hint:\s*\|\s*$", quiz), f"{challenge}: quiz {index} Hint missing"
    answers = [line.split('"', 2)[1] for line in content.splitlines() if line.startswith('answer: "')]
    assert answers == expected, challenge

    tag_block = re.search(r"(?ms)^tags:\s*\n((?:\s+-\s+[^\n]+\n)+)", content)
    assert tag_block, f"{challenge}: tags missing"
    tags = re.findall(r"(?m)^\s+-\s+(.+)$", tag_block.group(1))
    assert 1 <= len(tags) <= 8, challenge
    assert len(tags) == len(set(tags)), challenge
    assert set(tags) <= allowed_tags, (challenge, tags)

# The media parser is a real, upstream-signed vulnerable release, not a patched or local fork.
assert PACKAGE["engines"]["node"] == ">=26 <27"
assert PACKAGE["dependencies"]["express"] == "4.22.3"
assert PACKAGE["dependencies"]["graphql"] == "16.15.0"
assert PACKAGE["dependencies"]["mongodb"] == "6.22.0"
assert PACKAGE["dependencies"]["multer"] == "2.5.0"
assert PACKAGE["dependencies"]["playwright-core"] == "1.65.1"
assert PACKAGE["dependencies"]["bcryptjs"] == "3.0.3"
assert PACKAGE["dependencies"]["jsonwebtoken"] == "9.0.3"
assert FFMPEG["version"] == "2.8.4"
assert FFMPEG["commit"] == "644179e0d4155ae8f5ddd5c3f6bd003e2e13cf94"
assert FFMPEG["signature"]["signing_key_fingerprint"] == "FCF986EA15E6E293A5644F10B4322F04D67658D8"
assert set(FFMPEG["affected_vulnerabilities"]["ids"]) == {"CVE-2016-1897", "CVE-2016-1898"}
dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
assert "gpg --batch --verify ffmpeg-2.8.4.tar.xz.asc ffmpeg-2.8.4.tar.xz" in dockerfile
assert FFMPEG["signature"]["signing_key_fingerprint"] in dockerfile
assert "node:26.14.0-bookworm-slim" in dockerfile
assert "rm -f /etc/ssh/ssh_host_*_key" in dockerfile
entrypoint = (LAB / "scripts/entrypoint.sh").read_text(encoding="utf-8")
assert "ssh-keygen -A" in entrypoint
assert "chown -R overgraph-web:overgraph-web /var/lib/overgraph/mongo /var/lib/overgraph/uploads /var/lib/overgraph/processed" in entrypoint
assert "chown -R overgraph-web:overgraph-web /var/lib/overgraph /var/log/overgraph" not in entrypoint
bot_source = (LAB / "bot.js").read_text(encoding="utf-8")
assert "target.port !== ''" in bot_source
assert "target.username || target.password" in bot_source
assert "! grep -q 'only http(s) & file are allowed' libavformat/hls.c" in dockerfile

# Keep player-facing materials free of unrelated source-platform branding and implementation spoilers.
user_facing = [
    LAB / "README.md",
    LAB / "writeup.md",
    *sorted((ROOT / "challenges").glob("overgraph-*/*.md")),
]
for path in user_facing:
    text = path.read_text(encoding="utf-8")
    assert not re.search(r"htb|hackthebox", text, re.IGNORECASE), str(path)
for challenge in expected_challenges:
    body = next(p for p in (ROOT / "challenges" / challenge).glob("*.md") if p.name != "writeup.md").read_text(encoding="utf-8")
    assert "GraphQL Playground" not in body
    assert "FFmpeg" not in body
    assert "adminToken" not in body
    assert "Nreport" not in body

machine_catalog = json.loads((ROOT / "catalog/machine-research.json").read_text(encoding="utf-8"))
overgraph_record = next(item for item in machine_catalog["inventories"]["htb_linux"] if item["id"] == "overgraph")
assert "platform" not in overgraph_record
assert "writeup_url" not in overgraph_record
assert not re.search(r"htb|hackthebox", json.dumps(overgraph_record), re.IGNORECASE)
assert not re.search(r"htb|hackthebox", machine_catalog["production_queue"]["note"], re.IGNORECASE)

print("PASS: OverGraph release, progressive Challenge answers/tags, signed FFmpeg source, container identities and player-facing materials")
, content)
    expected = [FLAGS[STAGES[s]] for s in stage_ids]
    assert answers == expected, challenge

    tag_block = re.search(r"(?ms)^tags:\s*\n((?:\s+-\s+[^\n]+\n)+)", content)
    assert tag_block, f"{challenge}: tags missing"
    tags = re.findall(r"(?m)^\s+-\s+(.+)$", tag_block.group(1))
    assert 1 <= len(tags) <= 8, challenge
    assert len(tags) == len(set(tags)), challenge
    assert set(tags) <= allowed_tags, (challenge, tags)

# The media parser is a real, upstream-signed vulnerable release, not a patched or local fork.
assert PACKAGE["engines"]["node"] == ">=26 <27"
assert PACKAGE["dependencies"]["express"] == "4.22.3"
assert PACKAGE["dependencies"]["graphql"] == "16.15.0"
assert PACKAGE["dependencies"]["mongodb"] == "6.22.0"
assert PACKAGE["dependencies"]["multer"] == "2.5.0"
assert PACKAGE["dependencies"]["playwright-core"] == "1.65.1"
assert PACKAGE["dependencies"]["bcryptjs"] == "3.0.3"
assert PACKAGE["dependencies"]["jsonwebtoken"] == "9.0.3"
assert FFMPEG["version"] == "2.8.4"
assert FFMPEG["commit"] == "644179e0d4155ae8f5ddd5c3f6bd003e2e13cf94"
assert FFMPEG["signature"]["signing_key_fingerprint"] == "FCF986EA15E6E293A5644F10B4322F04D67658D8"
assert set(FFMPEG["affected_vulnerabilities"]["ids"]) == {"CVE-2016-1897", "CVE-2016-1898"}
dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
assert "gpg --batch --verify ffmpeg-2.8.4.tar.xz.asc ffmpeg-2.8.4.tar.xz" in dockerfile
assert FFMPEG["signature"]["signing_key_fingerprint"] in dockerfile
assert "node:26.14.0-bookworm-slim" in dockerfile
assert "rm -f /etc/ssh/ssh_host_*_key" in dockerfile
entrypoint = (LAB / "scripts/entrypoint.sh").read_text(encoding="utf-8")
assert "ssh-keygen -A" in entrypoint
assert "chown -R overgraph-web:overgraph-web /var/lib/overgraph/mongo /var/lib/overgraph/uploads /var/lib/overgraph/processed" in entrypoint
assert "chown -R overgraph-web:overgraph-web /var/lib/overgraph /var/log/overgraph" not in entrypoint
bot_source = (LAB / "bot.js").read_text(encoding="utf-8")
assert "target.port !== ''" in bot_source
assert "target.username || target.password" in bot_source
assert "! grep -q 'only http(s) & file are allowed' libavformat/hls.c" in dockerfile

# Keep player-facing materials free of unrelated source-platform branding and implementation spoilers.
user_facing = [
    LAB / "README.md",
    LAB / "writeup.md",
    *sorted((ROOT / "challenges").glob("overgraph-*/*.md")),
]
for path in user_facing:
    text = path.read_text(encoding="utf-8")
    assert not re.search(r"htb|hackthebox", text, re.IGNORECASE), str(path)
for challenge in expected_challenges:
    body = next(p for p in (ROOT / "challenges" / challenge).glob("*.md") if p.name != "writeup.md").read_text(encoding="utf-8")
    assert "GraphQL Playground" not in body
    assert "FFmpeg" not in body
    assert "adminToken" not in body
    assert "Nreport" not in body

machine_catalog = json.loads((ROOT / "catalog/machine-research.json").read_text(encoding="utf-8"))
overgraph_record = next(item for item in machine_catalog["inventories"]["htb_linux"] if item["id"] == "overgraph")
assert "platform" not in overgraph_record
assert "writeup_url" not in overgraph_record
assert not re.search(r"htb|hackthebox", json.dumps(overgraph_record), re.IGNORECASE)
assert not re.search(r"htb|hackthebox", machine_catalog["production_queue"]["note"], re.IGNORECASE)

print("PASS: OverGraph release, progressive Challenge answers/tags, signed FFmpeg source, container identities and player-facing materials")
, content)
    expected = [FLAGS[STAGES[s]] for s in stage_ids]
    assert answers == expected, challenge

    tag_block = re.search(r"(?ms)^tags:\s*\n((?:\s+-\s+[^\n]+\n)+)", content)
    assert tag_block, f"{challenge}: tags missing"
    tags = re.findall(r"(?m)^\s+-\s+(.+)$", tag_block.group(1))
    assert 1 <= len(tags) <= 8, challenge
    assert len(tags) == len(set(tags)), challenge
    assert set(tags) <= allowed_tags, (challenge, tags)

# The media parser is a real, upstream-signed vulnerable release, not a patched or local fork.
assert PACKAGE["engines"]["node"] == ">=26 <27"
assert PACKAGE["dependencies"]["express"] == "4.22.3"
assert PACKAGE["dependencies"]["graphql"] == "16.15.0"
assert PACKAGE["dependencies"]["mongodb"] == "6.22.0"
assert PACKAGE["dependencies"]["multer"] == "2.5.0"
assert PACKAGE["dependencies"]["playwright-core"] == "1.65.1"
assert PACKAGE["dependencies"]["bcryptjs"] == "3.0.3"
assert PACKAGE["dependencies"]["jsonwebtoken"] == "9.0.3"
assert FFMPEG["version"] == "2.8.4"
assert FFMPEG["commit"] == "644179e0d4155ae8f5ddd5c3f6bd003e2e13cf94"
assert FFMPEG["signature"]["signing_key_fingerprint"] == "FCF986EA15E6E293A5644F10B4322F04D67658D8"
assert set(FFMPEG["affected_vulnerabilities"]["ids"]) == {"CVE-2016-1897", "CVE-2016-1898"}
dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
assert "gpg --batch --verify ffmpeg-2.8.4.tar.xz.asc ffmpeg-2.8.4.tar.xz" in dockerfile
assert FFMPEG["signature"]["signing_key_fingerprint"] in dockerfile
assert "node:26.14.0-bookworm-slim" in dockerfile
assert "rm -f /etc/ssh/ssh_host_*_key" in dockerfile
entrypoint = (LAB / "scripts/entrypoint.sh").read_text(encoding="utf-8")
assert "ssh-keygen -A" in entrypoint
assert "chown -R overgraph-web:overgraph-web /var/lib/overgraph/mongo /var/lib/overgraph/uploads /var/lib/overgraph/processed" in entrypoint
assert "chown -R overgraph-web:overgraph-web /var/lib/overgraph /var/log/overgraph" not in entrypoint
bot_source = (LAB / "bot.js").read_text(encoding="utf-8")
assert "target.port !== ''" in bot_source
assert "target.username || target.password" in bot_source
assert "! grep -q 'only http(s) & file are allowed' libavformat/hls.c" in dockerfile

# Keep player-facing materials free of unrelated source-platform branding and implementation spoilers.
user_facing = [
    LAB / "README.md",
    LAB / "writeup.md",
    *sorted((ROOT / "challenges").glob("overgraph-*/*.md")),
]
for path in user_facing:
    text = path.read_text(encoding="utf-8")
    assert not re.search(r"htb|hackthebox", text, re.IGNORECASE), str(path)
for challenge in expected_challenges:
    body = next(p for p in (ROOT / "challenges" / challenge).glob("*.md") if p.name != "writeup.md").read_text(encoding="utf-8")
    assert "GraphQL Playground" not in body
    assert "FFmpeg" not in body
    assert "adminToken" not in body
    assert "Nreport" not in body

machine_catalog = json.loads((ROOT / "catalog/machine-research.json").read_text(encoding="utf-8"))
overgraph_record = next(item for item in machine_catalog["inventories"]["htb_linux"] if item["id"] == "overgraph")
assert "platform" not in overgraph_record
assert "writeup_url" not in overgraph_record
assert not re.search(r"htb|hackthebox", json.dumps(overgraph_record), re.IGNORECASE)
assert not re.search(r"htb|hackthebox", machine_catalog["production_queue"]["note"], re.IGNORECASE)

print("PASS: OverGraph release, progressive Challenge answers/tags, signed FFmpeg source, container identities and player-facing materials")
, content)
    expected = [FLAGS[STAGES[s]] for s in stage_ids]
    assert answers == expected, challenge

    tag_block = re.search(r"(?ms)^tags:\s*\n((?:\s+-\s+[^\n]+\n)+)", content)
    assert tag_block, f"{challenge}: tags missing"
    tags = re.findall(r"(?m)^\s+-\s+(.+)$", tag_block.group(1))
    assert 1 <= len(tags) <= 8, challenge
    assert len(tags) == len(set(tags)), challenge
    assert set(tags) <= allowed_tags, (challenge, tags)

# The media parser is a real, upstream-signed vulnerable release, not a patched or local fork.
assert PACKAGE["engines"]["node"] == ">=26 <27"
assert PACKAGE["dependencies"]["express"] == "4.22.3"
assert PACKAGE["dependencies"]["graphql"] == "16.15.0"
assert PACKAGE["dependencies"]["mongodb"] == "6.22.0"
assert PACKAGE["dependencies"]["multer"] == "2.5.0"
assert PACKAGE["dependencies"]["playwright-core"] == "1.65.1"
assert PACKAGE["dependencies"]["bcryptjs"] == "3.0.3"
assert PACKAGE["dependencies"]["jsonwebtoken"] == "9.0.3"
assert FFMPEG["version"] == "2.8.4"
assert FFMPEG["commit"] == "644179e0d4155ae8f5ddd5c3f6bd003e2e13cf94"
assert FFMPEG["signature"]["signing_key_fingerprint"] == "FCF986EA15E6E293A5644F10B4322F04D67658D8"
assert set(FFMPEG["affected_vulnerabilities"]["ids"]) == {"CVE-2016-1897", "CVE-2016-1898"}
dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
assert "gpg --batch --verify ffmpeg-2.8.4.tar.xz.asc ffmpeg-2.8.4.tar.xz" in dockerfile
assert FFMPEG["signature"]["signing_key_fingerprint"] in dockerfile
assert "node:26.14.0-bookworm-slim" in dockerfile
assert "rm -f /etc/ssh/ssh_host_*_key" in dockerfile
entrypoint = (LAB / "scripts/entrypoint.sh").read_text(encoding="utf-8")
assert "ssh-keygen -A" in entrypoint
assert "chown -R overgraph-web:overgraph-web /var/lib/overgraph/mongo /var/lib/overgraph/uploads /var/lib/overgraph/processed" in entrypoint
assert "chown -R overgraph-web:overgraph-web /var/lib/overgraph /var/log/overgraph" not in entrypoint
bot_source = (LAB / "bot.js").read_text(encoding="utf-8")
assert "target.port !== ''" in bot_source
assert "target.username || target.password" in bot_source
assert "! grep -q 'only http(s) & file are allowed' libavformat/hls.c" in dockerfile

# Keep player-facing materials free of unrelated source-platform branding and implementation spoilers.
user_facing = [
    LAB / "README.md",
    LAB / "writeup.md",
    *sorted((ROOT / "challenges").glob("overgraph-*/*.md")),
]
for path in user_facing:
    text = path.read_text(encoding="utf-8")
    assert not re.search(r"htb|hackthebox", text, re.IGNORECASE), str(path)
for challenge in expected_challenges:
    body = next(p for p in (ROOT / "challenges" / challenge).glob("*.md") if p.name != "writeup.md").read_text(encoding="utf-8")
    assert "GraphQL Playground" not in body
    assert "FFmpeg" not in body
    assert "adminToken" not in body
    assert "Nreport" not in body

machine_catalog = json.loads((ROOT / "catalog/machine-research.json").read_text(encoding="utf-8"))
overgraph_record = next(item for item in machine_catalog["inventories"]["htb_linux"] if item["id"] == "overgraph")
assert "platform" not in overgraph_record
assert "writeup_url" not in overgraph_record
assert not re.search(r"htb|hackthebox", json.dumps(overgraph_record), re.IGNORECASE)
assert not re.search(r"htb|hackthebox", machine_catalog["production_queue"]["note"], re.IGNORECASE)

print("PASS: OverGraph release, progressive Challenge answers/tags, signed FFmpeg source, container identities and player-facing materials")
