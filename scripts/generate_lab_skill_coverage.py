#!/usr/bin/env python3
"""Generate the Lab-centric Web skill coverage report and inventory summary."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INVENTORY = ROOT / "docs/EXISTING_WEB_LAB_INVENTORY.md"
REPORT = ROOT / "docs/LAB_SKILL_COVERAGE.md"
BEGIN = "<!-- BEGIN GENERATED WEB COVERAGE SUMMARY -->"
END = "<!-- END GENERATED WEB COVERAGE SUMMARY -->"
BT = chr(96)
SUPPLEMENTAL_PREFIXES = ("cms_vulnerability.", "exposed_interface.", "service_pivot.", "graph_query_injection.", "http_protocol.", "sandbox_escape.")


def load_json(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def inline_ids(values: list[str]) -> str:
    return "<br>".join(f"{BT}{value}{BT}" for value in values) if values else "—"


def build_outputs() -> tuple[str, str]:
    competencies = load_json("catalog/web-competencies.json")
    catalog = load_json("catalog/web-curriculum.json")
    topics = competencies["topics"]
    machines = catalog["machines"]
    skill_index = {
        skill["id"]: (topic, skill)
        for topic in topics
        for skill in topic["skills"]
    }

    lab_skill_map: dict[str, list[dict]] = {}
    for machine in machines:
        for skill_id in machine.get("validated_skills", []):
            if skill_id in skill_index:
                lab_skill_map.setdefault(skill_id, []).append(machine)

    verified_by_skill = {
        skill_id: [machine for machine in labs if machine.get("e2e_ci_status") == "passed"]
        for skill_id, labs in lab_skill_map.items()
    }
    verified_by_skill = {key: value for key, value in verified_by_skill.items() if value}
    verified_skill_ids = set(verified_by_skill)
    total_skills = sum(len(topic["skills"]) for topic in topics)
    total_mappings = sum(len(labs) for labs in verified_by_skill.values())
    topics_with_coverage = sum(
        any(skill["id"] in verified_skill_ids for skill in topic["skills"])
        for topic in topics
    )
    web_machines = [machine for machine in machines if machine.get("track") == "web"]
    non_web_machines = [machine for machine in machines if machine.get("track") != "web"]
    labs_with_declared_skills = sum(bool(machine.get("validated_skills")) for machine in web_machines)
    labs_without_declared_skills = len(web_machines) - labs_with_declared_skills

    topic_rows = []
    for topic in topics:
        covered = [skill for skill in topic["skills"] if skill["id"] in verified_skill_ids]
        related_labs = sorted({
            machine["id"]
            for skill in covered
            for machine in verified_by_skill[skill["id"]]
        })
        related_text = "、".join(f"{BT}{name}{BT}" for name in related_labs) if related_labs else "—"
        topic_rows.append(
            f"| {topic['name']} ({BT}{topic['id']}{BT}) | {len(covered)} / {len(topic['skills'])} | {related_text} |"
        )

    lab_rows = []
    for machine in machines:
        validated = machine.get("validated_skills", [])
        implemented_only = [
            skill for skill in machine.get("implemented_skills", [])
            if skill not in validated
        ]
        category = ", ".join([machine["primary_category"], *machine.get("secondary_categories", [])])
        focus = machine.get("variant_profile", {}).get("incremental_learning_value")
        if not focus:
            focus = "目录未提供简要学习目标；请查看 Lab README/writeup 与关联 Challenges。"
        status = machine.get("e2e_ci_status", "pending")
        status_label = {
            "passed": "E2E 通过",
            "configured": "E2E 已配置",
            "pending": "待验收",
            "failed": "E2E 失败",
        }.get(status, status)
        if status != "passed" and machine.get("staged_flag_e2e", {}).get("status") == "passed":
            status_label = "分阶段 Flag 已验证（全链未验收）"
        lab_rows.append(
            f"| **{machine['id']}** | {category} | {focus} | "
            f"{inline_ids(validated)} | {inline_ids(implemented_only)} | {status_label} |"
        )

    supplemental = sorted({
        skill
        for machine in machines
        for skill in [*machine.get("validated_skills", []), *machine.get("implemented_skills", [])]
        if skill not in skill_index and skill.startswith(SUPPLEMENTAL_PREFIXES)
    })
    supplemental_prefixes = sorted({item.rsplit(".", 1)[0] for item in supplemental})
    supplemental_lines = "\n".join(f"- {BT}{prefix}.*{BT}" for prefix in supplemental_prefixes)
    if not supplemental_lines:
        supplemental_lines = "- 当前没有额外标签。"

    report = f"""# Lab-centric Web Skill Coverage

<!-- GENERATED FILE: edit the source JSON, then run scripts/generate_lab_skill_coverage.py -->

**Snapshot:** {catalog.get('updated_on', 'unknown')}  
**Source of truth:** `catalog/web-curriculum.json` and `catalog/web-competencies.json`

本文以 **Lab 为统计单位**：打开一台 Lab，即可查看它明确考察的细分技能、仅实现但未专项映射的技能，以及对应的 E2E 状态。不要把“技术在攻击链中出现”自动等同于独立考察点。

## Overall coverage

- **{len(machines)}** Labs in the current catalog: **{len(web_machines)} Web Labs** and **{len(non_web_machines)} non-Web/service Labs**.
- **{labs_with_declared_skills} / {len(web_machines)}** Web Labs declare `validated_skills`; **{labs_without_declared_skills}** Web Labs have no granular validated-skill mapping recorded.
- Non-Web/service Labs are intentionally excluded from the 31-topic Web Academy mapping audit.
- **{len(verified_skill_ids)} / {total_skills}** Academy granular skills map to at least one Lab with a passing scoped E2E (full-chain or independently verified stages).
- **{total_mappings}** passing Lab-to-skill mappings across those {len(verified_skill_ids)} skills.
- **{topics_with_coverage} / {len(topics)}** Academy topics currently have at least one verified skill mapping.
- `implemented_skills` not present in `validated_skills` are shown separately and are not counted as verified coverage.
- E2E success validates the Lab's declared scope, which may be a complete chain or independently verified stages. It does not prove every possible skill variant or Worker deployment.

## Coverage by Academy topic

| Topic | Verified skills | Labs containing verified skills |
|---|---:|---|
{chr(10).join(topic_rows)}

## Lab-to-skill matrix

**Validated skills** are taken from each Lab's `validated_skills`. **Implemented but not individually mapped** are present in `implemented_skills` but absent from `validated_skills`; they are audit leads, not verified coverage.

| Lab | Category | Learning focus | Validated skill IDs | Implemented, not individually mapped | E2E |
|---|---|---|---|---|---|
{chr(10).join(lab_rows)}

## Supplemental tags outside the 31 Academy topics

The following tags are cross-cutting catalog labels, not part of the {total_skills} Academy skill denominator:

{supplemental_lines}

## Interpretation rules

1. A Lab can cover multiple skills; a skill can be covered by multiple Labs.
2. One Lab may back multiple Challenges. This table describes Lab-level coverage; Challenge-level learning objectives remain in their Challenge files.
3. Only a Lab's `validated_skills` plus a passing E2E count as verified mapping.
4. `implemented_skills` without an explicit validated mapping remain audit leads.
5. Never infer adjacent skills (for example UNION column-count/type probing, CSRF, CORS, JWT, API authorization, or business-logic race) without an explicit Lab mapping and evidence.
6. Update `catalog/web-curriculum.json` when a Lab's actual learning objectives change. This report is generated; do not edit it manually.
"""

    passed = [m for m in machines if m.get("e2e_ci_status") == "passed"]
    dedicated = [m for m in passed if m.get("e2e_ci_type") == "dedicated_lab_full_chain"]
    segmented = [m for m in passed if m.get("e2e_ci_type") == "dedicated_lab_segmented"]
    standard = [m for m in passed if m.get("e2e_ci_type") not in {"dedicated_lab_full_chain", "dedicated_lab_segmented"}]
    pending = [m for m in machines if m.get("e2e_ci_status", "pending") not in {"passed", "failed"}]
    failed = [m for m in machines if m.get("e2e_ci_status") == "failed"]
    legacy = Counter(m.get("lab_ci_status", "unverified") for m in machines)
    backlog = catalog.get("backlog", [])
    backlog_counts = Counter(item.get("status", "planned") for item in backlog)

    summary = f"""{BEGIN}
## Current snapshot

- **{len(machines)} 台 Lab**
- **{len(standard)} 台统一 E2E 通过**
- **{len(dedicated)} 台专用完整攻击链 CI 通过**
- **{len(segmented)} 台专用分段利用 E2E 通过**
- **{len(pending)} 台待完成**
- **{len(failed)} 台当前 E2E 失败**
- **{len(backlog)} 个精选知识点/场景变体：{backlog_counts['done']} 个已完成、{backlog_counts['in_progress']} 个进行中、{backlog_counts['planned']} 个计划中、{backlog_counts['blocked']} 个阻塞**
- 旧字段 `lab_ci_status`：{legacy['full_chain_ci']} 台 `full_chain_ci`、{legacy['partial']} 台 `partial`、{legacy['unverified']} 台 `unverified`

### Full Web skill coverage

- **{len(topics)} 个 Academy 主题、{total_skills} 个细分技能**，以 Lab 为单位统计。
- **{labs_with_declared_skills} / {len(web_machines)} 台 Web Lab** 已声明细分技能；{labs_without_declared_skills} 台 Web Lab 仍需映射审计。
- 另有 **{len(non_web_machines)} 台非 Web/网络服务 Lab**，不纳入 Web 技能映射缺口。
- **{len(verified_skill_ids)} / {total_skills} 个细分技能**至少有一台 Lab 通过对应范围的 E2E。
- **{total_mappings} 条通过对应范围 E2E 的 Lab-to-Skill 映射**，覆盖 {topics_with_coverage} / {len(topics)} 个主题。
- 只实现但未明确映射的技能不计入已验证覆盖。

完整逐台考察点见 [Lab-to-Skill 覆盖矩阵](LAB_SKILL_COVERAGE.md)。
{END}"""
    inventory = INVENTORY.read_text(encoding="utf-8")
    heading = "## 当前总览\n"
    end_heading = "\n## 已通过 E2E（统一或 Lab 专用）"
    if heading not in inventory or end_heading not in inventory:
        raise ValueError("inventory is missing generated-summary boundary headings")
    before, rest = inventory.split(heading, 1)
    _, after = rest.split(end_heading, 1)
    inventory = before + heading + "\n" + summary + "\n" + end_heading + after
    return report, inventory


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if generated files are stale")
    args = parser.parse_args()
    report, inventory = build_outputs()
    if args.check:
        stale = []
        if not REPORT.exists() or REPORT.read_text(encoding="utf-8") != report:
            stale.append(str(REPORT.relative_to(ROOT)))
        if not INVENTORY.exists() or INVENTORY.read_text(encoding="utf-8") != inventory:
            stale.append(str(INVENTORY.relative_to(ROOT)))
        if stale:
            print("Generated curriculum files are stale: " + ", ".join(stale), file=sys.stderr)
            print("Run: python3 scripts/generate_lab_skill_coverage.py", file=sys.stderr)
            return 1
        print("PASS: Lab skill coverage report and inventory summary are up to date")
        return 0
    REPORT.write_text(report, encoding="utf-8")
    INVENTORY.write_text(inventory, encoding="utf-8")
    print(f"Generated {REPORT.relative_to(ROOT)} and refreshed {INVENTORY.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
