#!/usr/bin/env python3
"""Validate Oouch's immutable release manifest, baked seeds and Challenge answers."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs" / "oouch"
VERSION = "0.1.0"
NAMES = ("web", "user", "root")
FLAG_RE = re.compile(r"^TTP\{[0-9a-f]{16}\}$")
CHALLENGES = {
    "oouch-web": ("challenges/oouch-web/Oouch Web.md", ("web",)),
    "oouch-user": ("challenges/oouch-user/Oouch User.md", ("web", "user")),
    "oouch-root": ("challenges/oouch-root/Oouch Root.md", NAMES),
}
WRITEUP_MAPPING = {
    "oouch-web": ["web-flag"],
    "oouch-user": ["web-flag", "user-flag"],
    "oouch-root": ["web-flag", "user-flag", "root-flag"],
}


def fail(message):
    raise SystemExit("Oouch release validation failed: " + message)


def main():
    manifest_path = LAB / "flags" / "releases" / (VERSION + ".json")
    if not manifest_path.is_file():
        fail("missing versioned release manifest")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    flags = manifest.get("flags", {})
    if manifest.get("lab") != "oouch" or manifest.get("version") != VERSION:
        fail("manifest Lab/version mismatch")
    if set(flags) != set(NAMES):
        fail("manifest must contain exactly web, user and root Flags")
    if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
        fail("manifest contains an invalid Flag format")
    if len(set(flags.values())) != len(NAMES):
        fail("manifest Flags are not distinct")

    for name in NAMES:
        path = LAB / "flags" / (name + ".txt")
        if not path.is_file() or path.read_text(encoding="utf-8").strip() != flags[name]:
            fail("baked " + name + " Flag does not match the manifest")

    for slug, (relative_path, names) in CHALLENGES.items():
        path = ROOT / relative_path
        if not path.is_file():
            fail("missing Challenge " + slug)
        text = path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^lab: oouch$", text):
            fail(slug + " is not bound to lab: oouch")
        quiz_blocks = re.findall(r"(?ms)^~~~quiz\s*\n(.*?)^~~~\s*$", text)
        flag_answers = []
        for index, block in enumerate(quiz_blocks, start=1):
            kind_match = re.search(r"(?m)^kind: (question|flag)$", block)
            title_match = re.search(r"(?m)^title: .+$", block)
            prompt_match = re.search(r"(?m)^prompt: \|$", block)
            answer_match = re.search(r'(?m)^answer: "([^"]+)"$', block)
            if not kind_match or not title_match or not prompt_match or not answer_match:
                fail(f"{slug} Quiz {index} is missing a supported kind, title, prompt or answer")
            if re.search(r"(?m)^hint:", block):
                fail(slug + " Quiz items must not define a hint")
            if kind_match.group(1) == "flag":
                flag_answers.append(answer_match.group(1))

        expected = [flags[name] for name in names]
        if flag_answers != expected:
            fail(slug + " Flag Quiz answers do not match the ordered release Flags")

    mapping_path = LAB / "writeup-challenges.json"
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    if mapping.get("schema_version") != 1 or mapping.get("challenges") != WRITEUP_MAPPING:
        fail("writeup stage mapping does not match the Challenge layout")

    print("PASS: Oouch 0.1.0 manifest, three baked Flags, three Challenge answer sets and writeup mapping are consistent.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
, block)
            if not kind_match or not title_match or not prompt_match or not answer_match:
                fail(f"{slug} Quiz {index} is missing a supported kind, title, prompt or answer")
            if re.search(r"(?m)^hint:", block):
                fail(slug + " Quiz items must not define a hint")
            if kind_match.group(1) == "flag":
                flag_answers.append(answer_match.group(1))

        expected = [flags[name] for name in names]
        if flag_answers != expected:
            fail(slug + " Flag Quiz answers do not match the ordered release Flags")

    mapping_path = LAB / "writeup-challenges.json"
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    if mapping.get("schema_version") != 1 or mapping.get("challenges") != WRITEUP_MAPPING:
        fail("writeup stage mapping does not match the Challenge layout")

    print("PASS: Oouch 0.1.0 manifest, three baked Flags, three Challenge answer sets and writeup mapping are consistent.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
