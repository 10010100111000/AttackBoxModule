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


def fail(message):
    raise SystemExit("Oouch release validation failed: " + message)


def validate_standalone_brief(slug, text):
    parts = text.split("---", 2)
    if len(parts) != 3:
        fail(slug + " has invalid YAML frontmatter")
    frontmatter, body = parts[1], parts[2]
    summary_match = re.search(r"(?m)^summary:\s*(.+)$", frontmatter)
    if summary_match is None:
        fail(slug + " is missing summary")
    brief = body.split("~~~quiz", 1)[0]
    hidden_details = re.compile(
        r"(?:consumer|auth)\.oouch\.test|/oauth/connect/token|/api/get_ssh/|"
        r"/tmp/uwsgi\.socket|htb\.oouch\.Block|127\.0\.0\.1:2222|"
        r"/etc/hosts|hosts(?:\s|文件)|前一阶段|上一题|先完成",
        re.IGNORECASE,
    )
    if hidden_details.search(summary_match.group(1) + "\n" + brief):
        fail(slug + " exposes a discovered internal endpoint or a prior-Challenge dependency")
    if "独立" not in brief:
        fail(slug + " must state that the player investigates this target independently")
    if "http://<靶机IP>:5000/" not in brief:
        fail(slug + " must provide the direct public Web entry")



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
                if len(answers) != 1:
                    fail(slug + " quiz must contain exactly one answer")
                if not re.search(r"(?m)^hint:\s*\|\s*$", body):
                    fail(slug + " quiz is missing a progressive Hint")
                if kinds == ["kind: flag"]:
                    flag_answers.append(answers[0])
                elif kinds != ["kind: question"]:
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

    print("PASS: Oouch 0.1.0 manifest, three baked Flags and three Challenge answer sets are consistent.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
