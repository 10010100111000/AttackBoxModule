#!/usr/bin/env python3
"""Validate Magic's versioned Flag manifest, baked seed inputs and Challenge answers."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
MANIFEST = ROOT / "labs/magic/flags/releases" / f"{VERSION}.json"
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
CHALLENGES = {
    "challenges/magic-web/Magic Web.md": ("Web Security", ["web"]),
    "challenges/magic/Magic.md": ("Linux Privilege Escalation", ["web", "user", "root"]),
}

def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest.get("schema_version") == 1
    assert manifest.get("lab") == "magic" and manifest.get("version") == VERSION
    flags = manifest.get("flags", {})
    assert set(flags) == {"web", "user", "root"}
    assert len(set(flags.values())) == 3
    for name, value in flags.items():
        assert FLAG_RE.fullmatch(value), f"invalid {name} Flag"
        assert (ROOT / "labs/magic/flags" / f"{name}.txt").read_text().strip() == value
    for filename, (category, stages) in CHALLENGES.items():
        path = ROOT / filename
        content = path.read_text(encoding="utf-8")
        assert re.search(r"(?m)^category:\s*" + re.escape(category) + r"$", content)
        assert re.search(r"(?m)^level:\s*medium$", content)
        assert re.search(r"(?m)^lab:\s*magic$", content)
        assert re.search(r"(?m)^summary:\s*\S", content)
        answers = re.findall(r'(?m)^answer: "([^"]+)"$', content)
        assert answers == [flags[name] for name in stages], filename
        blocks = re.findall(r"(?ms)^~~~quiz\s*\n(.*?)^~~~\s*$", content)
        assert len(blocks) == len(stages), filename
        for block in blocks:
            assert re.search(r"(?m)^kind:\s*flag$", block)
            assert re.search(r"(?m)^hint:\s*\|", block)
        assert not re.search(r"(?i)writeup|完整利用步骤|答案在", content)
    print("PASS: Magic 0.1.0 manifest, three Flag files and cumulative Challenge answers are synchronized.")

if __name__ == "__main__":
    main()
