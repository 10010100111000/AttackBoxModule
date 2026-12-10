#!/usr/bin/env python3
"""Validate Horizontall-specific Challenge copy, knowledge checks and Flag mapping."""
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
EXPECTED_QUIZZES = {
    "horizontall-stage-one": [
        ("question", "识别公开评价数据的来源", "提交首页加载评价数据时使用的主机名。", "api-prod.horizontall.test"),
        ("question", "确认管理端版本", "提交管理初始化信息报告的版本号。", "3.0.0-beta.17.4"),
        ("flag", "获取 Horizontall 用户账户的 Flag", "提交本阶段取得的完整用户级 Flag。", "user-flag"),
    ],
    "horizontall-stage-two": [
        ("question", "确认内部 Web 应用的监听端口", "提交通过现有服务访问内部 Web 应用时对应的 TCP 端口号。", "8000"),
        ("flag", "获取 Horizontall 用户账户的 Flag", "提交上一阶段取得的完整用户级 Flag。", "user-flag"),
        ("flag", "获取 Horizontall 系统级访问的 Flag", "提交本阶段取得的完整系统级 Flag。", "root-flag"),
    ],
}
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


def parse_quiz(block: str, path: Path, index: int) -> tuple[str, str, str, str]:
    def scalar(name: str) -> str:
        match = re.search(rf"(?m)^{name}:\s*(.+?)\s*$", block)
        if not match:
            raise SystemExit(f"{path}: quiz {index} is missing {name}")
        value = match.group(1).strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1]
        return value

    prompt_match = re.search(r"(?ms)^prompt:\s*\|\s*\n(.*?)(?=^answer:)", block)
    if prompt_match is None:
        raise SystemExit(f"{path}: quiz {index} has a malformed prompt")
    if re.search(r"(?m)^hint\s*:", block):
        raise SystemExit(f"{path}: do not add hints to these Challenge checks")
    return scalar("kind"), scalar("title"), prompt_match.group(1).strip(), scalar("answer")


def main() -> None:
    declared = MAPPING["challenges"]
    for challenge_id, path in CHALLENGES.items():
        text = path.read_text(encoding="utf-8")
        frontmatter, _ = split_frontmatter(text, path)
        searchable_frontmatter, _ = remove_tag_field(frontmatter, path)

        # Quiz answers are server-side grading data and are not rendered to players.
        # Exclude them from the public-copy leak scan while validating them below.
        public_copy = searchable_frontmatter + "\n" + re.sub(
            r'(?m)^answer:\s*.*$', "answer: [hidden]", text.split("---", 2)[-1]
        )
        leaked = [term for term in FORBIDDEN if term.casefold() in public_copy.casefold()]
        if leaked:
            raise SystemExit(
                f"{path}: public copy contains solution-path terms: {', '.join(leaked)}"
            )

        quiz_blocks = re.findall(r"~~~quiz\s*\n(.*?)\n~~~", text, flags=re.S)
        expected = EXPECTED_QUIZZES[challenge_id]
        if len(quiz_blocks) != len(expected):
            raise SystemExit(
                f"{path}: expected {len(expected)} ordered question/Flag quizzes, found {len(quiz_blocks)}"
            )

        answers = []
        for index, (block, expected_item) in enumerate(zip(quiz_blocks, expected), 1):
            actual = parse_quiz(block, path, index)
            if actual[:3] != expected_item[:3]:
                raise SystemExit(
                    f"{path}: quiz {index} differs from its approved kind/title/prompt"
                )
            expected_answer = (
                FLAG_IDS[expected_item[3]]
                if expected_item[0] == "flag"
                else expected_item[3]
            )
            if actual[3] != expected_answer:
                raise SystemExit(f"{path}: quiz {index} answer does not match its expected value")
            if not re.search(r"(?m)^match:\s*trim\s*$", block):
                raise SystemExit(f"{path}: quiz {index} must use match: trim")
            if expected_item[0] == "flag":
                answers.append(actual[3])

        expected_ids = declared.get(challenge_id)
        if expected_ids is None:
            raise SystemExit(f"Missing Flag mapping for {challenge_id}")
        expected_flag_answers = [FLAG_IDS[name] for name in expected_ids]
        if answers != expected_flag_answers:
            raise SystemExit(f"{path}: Flag answers do not match the declared Flag mapping")

    print("PASS: Horizontall question quizzes, Flag order, public copy and versioned answers passed.")


if __name__ == "__main__":
    main()
