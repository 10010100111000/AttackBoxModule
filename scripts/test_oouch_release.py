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
    "oouch-user": ("challenges/oouch-user/Oouch User.md", ("user",)),
    "oouch-root": ("challenges/oouch-root/Oouch Root.md", ("root",)),
}
WRITEUP_MAPPING = {
    "oouch-web": ["web-flag"],
    "oouch-user": ["web-flag", "user-flag"],
    "oouch-root": ["web-flag", "user-flag", "root-flag"],
}


def fail(message):
    raise SystemExit("Oouch release validation failed: " + message)


def validate_standalone_brief(slug, text):
    parts = text.split("---", 2)
    if len(parts) != 3:
        fail(slug + " has invalid YAML frontmatter")
    frontmatter, body = parts[1], parts[2]
    summary_match = re.search(r"(?m)^summary:\\s*(.+)$", frontmatter)
    if summary_match is None:
        fail(slug + " is missing summary")
    brief = body.split("~~~quiz", 1)[0]
    hidden_details = re.compile(
        r"https?://|\\.oouch\\.test|\\b(?:5000|8000|2222)\\b|"
        r"\\b(?:OAuth|SSH|uWSGI|D-Bus|Flask|Django)\\b|"
        r"/etc/hosts|hosts(?:\\s|文件)|前一阶段|上一题|先完成",
        re.IGNORECASE,
    )
    if hidden_details.search(summary_match.group(1) + "\\n" + brief):
        fail(slug + " exposes reconnaissance results or a prior-Challenge dependency")
    if "独立" not in brief:
        fail(slug + " must state that the player investigates this target independently")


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
        if re.search(r"(?m)^hint:", text):
            fail(slug + " must not define a hint")
        if slug in ("oouch-user", "oouch-root"):
            validate_standalone_brief(slug, text)
        flag_answers = []
        in_quiz = False
        body_lines = []
        for line in text.splitlines():
            if not in_quiz and line.strip() == "~~~quiz":
                in_quiz = True
                body_lines = []
            elif in_quiz and line.strip() == "~~~":
                body = "\n".join(body_lines)
                kinds = [item.strip() for item in body_lines if item.strip().startswith("kind:")]
                answers = re.findall(r'(?m)^answer: "([^"]+)"', body)
                if kinds == ["kind: flag"]:
                    if len(answers) != 1:
                        fail(slug + " Flag quiz must contain exactly one answer")
                    flag_answers.append(answers[0])
                elif kinds == ["kind: question"]:
                    if len(answers) != 1:
                        fail(slug + " question quiz must contain exactly one answer")
                else:
                    fail(slug + " contains a quiz with an unsupported or missing kind")
                in_quiz = False
                body_lines = []
            elif in_quiz:
                body_lines.append(line)
        if in_quiz:
            fail(slug + " contains an unterminated quiz block")

        expected = [flags[name] for name in names]
        if flag_answers != expected:
            fail(slug + " Flag answers do not match the ordered release Flags")

    mapping_path = LAB / "writeup-challenges.json"
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    if mapping.get("schema_version") != 1 or mapping.get("challenges") != WRITEUP_MAPPING:
        fail("writeup stage mapping does not match the Challenge layout")

    print("PASS: Oouch 0.1.0 manifest, three baked Flags, three Challenge answer sets and writeup mapping are consistent.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
