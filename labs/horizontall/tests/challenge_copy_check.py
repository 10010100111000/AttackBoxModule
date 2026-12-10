#!/usr/bin/env python3
"""Guard public Challenge copy and validate its versioned Flag mapping."""
from __future__ import annotations

import json
import re
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = LAB_ROOT.parents[1]
MANIFEST = json.loads((LAB_ROOT / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
MAPPING = json.loads((LAB_ROOT / "writeup-challenges.json").read_text(encoding="utf-8"))

CHALLENGES = {
    "horizontall-stage-one": REPO_ROOT / "challenges/horizontall-stage-one/Horizontall.md",
    "horizontall-stage-two": REPO_ROOT / "challenges/horizontall-stage-two/Follow-up Assessment.md",
}
FLAG_IDS = {
    "user-flag": MANIFEST["flags"]["user"],
    "root-flag": MANIFEST["flags"]["root"],
}
EXPECTED_HINTS = {
    "horizontall-stage-one": [
        "提示：先从公开站点及其加载的资源入手，留意页面与服务端之间的联系。",
    ],
    "horizontall-stage-two": [
        "提示：已有账户权限并不意味着主机检查已经结束；留意只能从本机访问的服务。",
        "提示：内部应用返回的调试信息，可能包含比页面本身更多的环境线索。",
    ],
}
# These are approved taxonomy terms and may appear in the public Tag field.
APPROVED_TAGS = {
    "authentication bypass",
    "command injection",
    "insecure deserialization",
}
FORBIDDEN = (
    "strapi", "laravel", "ignition", "cve-", "ssh", "port forwarding",
    "command injection", "deserialization", "phar", "password reset",
    "plugin install", "api-prod", "authorized_keys", "127.0.0.1",
    "user.txt", "root.txt", "service account", "administrator",
)


def split_frontmatter(text: str, path: Path) -> tuple[str, str]:
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", text, flags=re.S)
    if match is None:
        raise SystemExit(f"{path}: missing or malformed YAML frontmatter")
    return match.group(1), match.group(2)


def remove_tag_field(frontmatter: str, path: Path) -> tuple[str, list[str]]:
    kept = []
    tags = []
    in_tags = False

    for line in frontmatter.splitlines():
        if not in_tags and line.strip() == "tags:":
            in_tags = True
            continue

        if in_tags:
            tag_match = re.fullmatch(r"\s+-\s+(.+?)\s*", line)
            if tag_match:
                tags.append(tag_match.group(1))
                continue
            if not line.strip():
                continue
            in_tags = False

        kept.append(line)

    normalized = [tag.casefold() for tag in tags]
    if not 1 <= len(tags) <= 8:
        raise SystemExit(f"{path}: expected 1-8 public taxonomy tags")
    if len(set(normalized)) != len(normalized):
        raise SystemExit(f"{path}: duplicate public taxonomy tags")
    if any(not 1 <= len(tag) <= 32 for tag in tags):
        raise SystemExit(f"{path}: Tag length must be 1-32 characters")
    unsupported = [tag for tag in normalized if tag not in APPROVED_TAGS]
    if unsupported:
        raise SystemExit(
            f"{path}: tags are not approved for this lab: {', '.join(unsupported)}"
        )

    return "\n".join(kept), tags


def main() -> None:
    declared = MAPPING["challenges"]

    for challenge_id, path in CHALLENGES.items():
        text = path.read_text(encoding="utf-8")
        frontmatter, body = split_frontmatter(text, path)
        searchable_frontmatter, _ = remove_tag_field(frontmatter, path)
        public_copy = searchable_frontmatter + "\n" + body
        lowered = public_copy.casefold()
        leaked = [term for term in FORBIDDEN if term.casefold() in lowered]
        if leaked:
            raise SystemExit(
                f"{path}: public copy contains solution-path terms: {', '.join(leaked)}"
            )

        quiz_blocks = re.findall(r"~~~quiz\s*\n(.*?)\n~~~", text, flags=re.S)
        expected_ids = declared.get(challenge_id)
        expected_hints = EXPECTED_HINTS[challenge_id]

        if expected_ids is None:
            raise SystemExit(f"Missing flag mapping for {challenge_id}")
        if len(quiz_blocks) != len(expected_ids):
            raise SystemExit(
                f"{path}: expected {len(expected_ids)} quiz blocks, found {len(quiz_blocks)}"
            )
        if len(quiz_blocks) != len(expected_hints):
            raise SystemExit(
                f"{path}: expected {len(expected_hints)} approved hints, found {len(quiz_blocks)} quiz blocks"
            )

        answers = []
        for index, block in enumerate(quiz_blocks):
            prompt_match = re.search(
                r"(?ms)^prompt:\s*\|\s*\n(.*?)(?=^answer:)",
                block,
            )
            answer_line = next(
                (line for line in block.splitlines() if line.startswith("answer:")),
                None,
            )
            answer_match = (
                re.fullmatch(r'answer:\s*"([^"]+)"\s*', answer_line)
                if answer_line is not None
                else None
            )

            if prompt_match is None or answer_match is None:
                raise SystemExit(f"{path}: malformed flag quiz")

            expected_prompt = "提交本阶段要求的 Flag。\n  " + expected_hints[index]
            if prompt_match.group(1).strip() != expected_prompt:
                raise SystemExit(
                    f"{path}: quiz {index + 1} is missing its approved subtle hint "
                    "or contains extra solution detail"
                )
            if re.search(r"(?m)^hint\s*:", block):
                raise SystemExit(f"{path}: new Challenges must not use a separate hint field")

            answers.append(answer_match.group(1))

        expected_answers = [FLAG_IDS[name] for name in expected_ids]
        if answers != expected_answers:
            raise SystemExit(
                f"{path}: quiz answers do not match the declared Flag mapping"
            )

    print("Challenge copy is neutral; approved taxonomy tags and Flag mappings passed.")
    

if __name__ == "__main__":
    main()
