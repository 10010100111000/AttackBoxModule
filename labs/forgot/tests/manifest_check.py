#!/usr/bin/env python3
import json
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
REPO = LAB.parents[1]
RELEASE = json.loads((LAB / "flags/releases/0.1.0.json").read_text())
FLAGS = RELEASE["flags"]

assert RELEASE["lab"] == "forgot"
assert RELEASE["version"] == "0.1.0"
assert set(FLAGS) == {"web", "user", "root"}
assert len(set(FLAGS.values())) == 3

for stage in ("web", "user", "root"):
    value = FLAGS[stage]
    assert re.fullmatch(r"TTP\{[a-z0-9]{16}\}", value)
    if stage in ("user", "root"):
        assert (LAB / "flags" / f"{stage}.txt").read_text().strip() == value


def challenge(path):
    source = path.read_text(encoding="utf-8")
    frontmatter = re.match(r"^---\n(.*?)\n---\n", source, flags=re.S)
    assert frontmatter, f"Missing YAML frontmatter: {path}"
    metadata = frontmatter.group(1)
    assert re.search(r"(?m)^lab:\s*forgot$", metadata), path
    assert re.search(r"(?m)^level:\s*(easy|medium|hard)$", metadata), path
    quizzes = []
    for block in re.findall(r"~~~quiz\n(.*?)\n~~~", source, flags=re.S):
        title = re.search(r"(?m)^title:\s*(.+)$", block)
        kind = re.search(r"(?m)^kind:\s*(question|flag)$", block)
        answer = re.search(r'^answer:\s*"([^"]+)"$', block, flags=re.M)
        assert title and kind and answer, f"Malformed Quiz block in {path}"
        assert re.search(r"(?m)^prompt:\s*\|$", block), f"Missing prompt in {path}"
        assert re.search(r"(?m)^hint:\s*\|$", block), f"Missing Hint in {path}"
        quizzes.append((kind.group(1), title.group(1), answer.group(1)))
    return metadata, source, quizzes


web_path = REPO / "challenges/forgot-web/Forgot Helpdesk.md"
root_path = REPO / "challenges/forgot-root/System Review.md"
web_meta, web_source, web_quizzes = challenge(web_path)
root_meta, root_source, root_quizzes = challenge(root_path)

assert re.search(r"(?m)^category:\s*Web Security$", web_meta)
assert re.search(r"(?m)^category:\s*Linux Privilege Escalation$", root_meta)
assert "- HTTP Host Header" in web_meta and "- Web Cache Deception" in web_meta
assert "- HTTP Host Header" in root_meta and "- Web Cache Deception" in root_meta
assert "Access Control" not in web_meta
assert "Python" not in root_meta
assert "**访问入口：** `http://<靶机 IP>:80/`" in web_source
assert "Varnish 与 Flask" not in web_source and "hosts" not in web_source
assert "访问入口" not in root_source and "http://" not in root_source

assert [item[0] for item in web_quizzes] == [
    "question", "question", "question", "question", "flag"
]
assert [item[2] for item in web_quizzes] == [
    "Host", "GET", "/static", "Web Cache Deception", FLAGS["web"]
]
assert [item[0] for item in root_quizzes] == [
    "question", "question", "question", "question", "flag",
    "question", "flag", "question", "question", "flag"
]
assert [item[2] for item in root_quizzes] == [
    "Host", "GET", "/static", "Web Cache Deception", FLAGS["web"],
    "diego", FLAGS["user"], "preprocess_input_exprs_arg_string",
    "CVE-2022-29216", FLAGS["root"]
]

catalog = json.loads((REPO / "catalog/machine-research.json").read_text())
# Current production_queue describes planning, not per-Lab inventory items.
assert isinstance(catalog["production_queue"], dict)
research_inventory = next(item for item in catalog["inventories"]["htb_linux"] if item["id"] == "forgot")
assert research_inventory["status"] in {"completed", "merged_main_ghcr_published"}
assert research_inventory["existing_lab_id"] == "forgot"

root_probe = (LAB / "tests/root_probe.txt").read_text(encoding="utf-8")
assert "TTP_ROOT_FLAG_VALUE" in root_probe and "open('/root/root.txt')" in root_probe
initializer = (LAB / "app/init_db.py").read_text(encoding="utf-8")
assert "os.urandom(32).hex()" in initializer
assert "not-known-to-player" not in initializer

print("Forgot Manifest, Flag seeds, Challenge metadata, Quiz order and cumulative Flag mappings are consistent.")
