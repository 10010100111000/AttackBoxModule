#!/usr/bin/env python3
"""Validate the Web curriculum and granular topic matrix using Python stdlib."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read_json(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def need(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    challenge_bodies = [
        path for path in (ROOT / "challenges").rglob("*.md")
        if path.name.lower() not in {"readme.md", "writeup.md"}
    ]
    challenge_slugs: set[str] = set()
    for path in sorted(challenge_bodies):
        relative = path.relative_to(ROOT / "challenges")
        need(len(relative.parts) == 2,
             f"Challenge must use challenges/<slug>/<title>.md: {relative}")
        slug = relative.parts[0]
        need(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) is not None,
             f"invalid Challenge directory slug: {slug}")
        need(slug not in challenge_slugs,
             f"multiple Challenge bodies share directory slug: {slug}")
        challenge_slugs.add(slug)

    matrix = read_json("catalog/web-competencies.json")
    catalog = read_json("catalog/web-curriculum.json")

    groups = Counter(t["academy_group"] for t in matrix["topics"])
    topic_names = [t["id"] for t in matrix["topics"]]
    need(len(topic_names) == len(set(topic_names)), "duplicate Academy topic ID")
    need(groups == matrix["topic_counts"], "incorrect Academy group totals")
    need(len(topic_names) == 31, "expected snapshot of 31 Academy topics")

    levels = {"beginner", "intermediate", "advanced"}
    skill_ids: set[str] = set()
    for topic in matrix["topics"]:
        need(topic.get("source_url", "").startswith("https://portswigger.net/"),
             f"missing official source for {topic['id']}")
        for skill in topic["skills"]:
            name = skill["id"]
            need(name.startswith(topic["id"] + "."), f"invalid prefix: {name}")
            need(name not in skill_ids, f"duplicate skill ID: {name}")
            need(skill["first_target_level"] in levels, f"invalid level for {name}")
            skill_ids.add(name)

    need(catalog["schema_version"] >= 2, "outdated machine catalog schema")
    need(catalog["skills_catalog"] == "catalog/web-competencies.json",
         "machine catalog points to the wrong skill matrix")
    need(catalog["academy_index"]["official_topics"] == len(topic_names),
         "catalog topic count mismatch")
    need(catalog["academy_index"]["learning_objectives"] == len(skill_ids),
         "catalog skill count mismatch")
    need(set(catalog["academy_index"]["topic_ids"]) == set(topic_names),
         "catalog Academy topic ID mismatch")

    policy = catalog.get("verification_policy", {})
    need(policy.get("automation") == "build_startup_health_structure_and_lab_specific_e2e",
         "CI policy must include per-Lab end-to-end acceptance")
    need(policy.get("automated_exploitation") is True,
         "per-Lab CI must exercise the real intended vulnerability path")
    need(policy.get("full_flow") == "per_lab_automated_acceptance",
         "full lab flow must be covered by a Lab-specific automated player")
    need(policy.get("end_to_end_acceptance") == "isolated_network_client_real_vulnerable_component_and_exact_flag",
         "end-to-end acceptance must use an isolated network client and verify the exact Flag")

    category_ids = {x["id"] for x in catalog["categories"]}
    need(set(topic_names) <= category_ids, "missing Academy topic from machine categories")
    machine_ids: set[str] = set()
    supplemental_prefixes = ("cms_vulnerability.", "exposed_interface.", "service_pivot.", "http_protocol.", "sandbox_escape.")
    for machine in catalog["machines"]:
        for skill_id in machine.get("validated_skills", []) + machine.get("implemented_skills", []):
            need(skill_id in skill_ids or skill_id.startswith(supplemental_prefixes),
                 f"{machine['id']}: unknown skill/tag {skill_id}")
        name = machine["id"]
        need(name not in machine_ids, f"duplicate machine: {name}")
        machine_ids.add(name)
        manual = machine.get("manual_validation", {})
        need(manual.get("status") in {"not_reviewed", "in_progress", "passed", "failed"},
             f"{name}: invalid manual acceptance status")
        if manual["status"] == "passed":
            need(all(manual.get(k) for k in ("commit", "reviewer", "reviewed_at", "scope", "evidence")),
                 f"{name}: manual pass needs actual acceptance evidence")
        if manual["status"] == "failed":
            need(bool(manual.get("failure_reason")),
                 f"{name}: failed manual acceptance needs a reason")
        need(machine["primary_category"] in category_ids,
             f"{name}: unknown primary category")
        need(all(c in category_ids for c in machine["secondary_categories"]),
             f"{name}: unknown secondary category")
        need(machine.get("variant_profile", {}).get("incremental_learning_value"),
             f"{name}: missing scenario difference description")
        need((ROOT / machine["path"] / "Dockerfile").is_file(),
             f"{name}: no Dockerfile at declared path")
        need(machine["lab_ci_status"] in {"full_chain_ci", "partial", "unverified"},
             f"{name}: invalid CI status")
        e2e_status = machine.get("e2e_ci_status", "pending")
        need(e2e_status in {"pending", "configured", "passed", "failed"},
             f"{name}: invalid end-to-end CI status")
        e2e_workflow = machine.get("e2e_ci_workflow")
        if e2e_status in {"configured", "passed"}:
            need(isinstance(e2e_workflow, str) and e2e_workflow.startswith(".github/workflows/"),
                 f"{name}: configured end-to-end CI needs a workflow path")
            need((ROOT / e2e_workflow).is_file(),
                 f"{name}: configured end-to-end workflow does not exist")
        if e2e_status == "passed":
            need(machine.get("e2e_ci_evidence", "").startswith("https://github.com/"),
                 f"{name}: passed end-to-end CI needs a run URL")
            need(bool(machine.get("e2e_ci_commit")),
                 f"{name}: passed end-to-end CI needs a commit SHA")
        if e2e_status == "failed":
            need(bool(machine.get("e2e_ci_failure_reason")),
                 f"{name}: failed end-to-end CI needs a failure reason")

    all_lab_dirs = {
        p.name for p in (ROOT / "labs").iterdir()
        if p.is_dir() and (p / "Dockerfile").is_file()
    }
    # This catalog is specifically the Web curriculum. The repository also
    # contains non-Web Labs (for example, network-services targets) that have
    # Dockerfiles but must not be forced into the Web machine catalog.
    need(machine_ids <= all_lab_dirs,
         f"Web curriculum machines lack Dockerfiles: {machine_ids - all_lab_dirs}")

    # Validate the concise human-readable inventory without requiring a duplicate
    # per-machine CI index. The catalog remains the sole structured status source.
    inventory_path = ROOT / "docs/EXISTING_WEB_LAB_INVENTORY.md"
    need(inventory_path.is_file(), "missing current main Lab inventory")
    inventory = inventory_path.read_text(encoding="utf-8")
    need(f"**{len(machine_ids)} 台 Lab**" in inventory,
         "inventory Lab total does not match catalog")

    counts = Counter(machine["lab_ci_status"] for machine in catalog["machines"])
    count_summary = (
        f"- 旧字段 `lab_ci_status`：{counts['full_chain_ci']} 台 `full_chain_ci`、"
        f"{counts['partial']} 台 `partial`、{counts['unverified']} 台 `unverified`"
    )
    need(count_summary in inventory,
         "inventory historical CI totals do not match catalog")

    passed = [m for m in catalog["machines"] if m.get("e2e_ci_status") == "passed"]
    dedicated = [m for m in passed if m.get("e2e_ci_type") == "dedicated_lab_full_chain"]
    segmented = [m for m in passed if m.get("e2e_ci_type") == "dedicated_lab_segmented"]
    standard = [m for m in passed if m.get("e2e_ci_type") not in {"dedicated_lab_full_chain", "dedicated_lab_segmented"}]
    pending = [m for m in catalog["machines"] if m.get("e2e_ci_status", "pending") not in {"passed", "failed"}]
    need(f"- **{len(standard)} 台统一 E2E 通过**" in inventory,
         "inventory standard E2E total does not match catalog")
    need(f"- **{len(dedicated)} 台专用完整攻击链 CI 通过**" in inventory,
         "inventory dedicated full-chain CI total does not match catalog")
    need(f"- **{len(segmented)} 台专用分段利用 E2E 通过**" in inventory,
         "inventory dedicated segmented E2E total does not match catalog")
    need(f"- **{len(pending)} 台待完成**" in inventory,
         "inventory pending E2E total does not match catalog")
    need(f"- **{sum(m.get('e2e_ci_status') == 'failed' for m in catalog['machines'])} 台当前 E2E 失败**" in inventory,
         "inventory failed E2E total does not match catalog")

    completed_section = inventory.split("## 已通过 E2E（统一或 Lab 专用）", 1)[1].split("\n## 其余 main Lab", 1)[0]
    completed_rows = [
        line for line in completed_section.splitlines()
        if line.startswith("|") and "github.com/" in line and "/actions/runs/" in line
    ]
    need(len(completed_rows) == len(passed),
         "inventory completed-Lab list does not match catalog E2E passes")
    for machine in passed:
        evidence = machine.get("e2e_ci_evidence", "")
        urls = evidence if isinstance(evidence, list) else str(evidence).split(";")
        need(any(url.strip() and url.strip() in inventory for url in urls),
             f"inventory is missing E2E evidence for {machine['id']}")

    pending_section = inventory.split("## 其余 main Lab", 1)[1].split("\n## 状态定义", 1)[0]
    pending_rows = [
        line for line in pending_section.splitlines()
        if line.startswith("|") and ("| pending |" in line or "| configured |" in line or "| failed |" in line)
    ]
    need(len(pending_rows) == len(pending) + sum(m.get("e2e_ci_status") == "failed" for m in catalog["machines"]),
         "inventory pending-Lab list does not match catalog")

    candidates = catalog["candidate_shortlist"]
    candidates_by_id = {c["id"] for c in candidates}
    need(len(candidates) == len(candidates_by_id), "duplicate source candidate")
    for candidate in candidates:
        need(candidate["review_status"] in {"research_required", "source_verified",
             "feasible", "in_progress", "lab_ci_verified"},
             f"invalid candidate status: {candidate['id']}")
        need(all(skill in skill_ids for skill in candidate["skills"]),
             f"unknown granular skill in source candidate {candidate['id']}")
        need(candidate["url"].startswith("https://"), "candidate missing HTTPS source")

    requirement_ids: set[str] = set()
    priorities: set[int] = set()
    for item in catalog["backlog"]:
        name = item["id"]
        need(name not in requirement_ids, f"duplicate backlog entry: {name}")
        requirement_ids.add(name)
        need(item["difficulty"] in levels, f"invalid difficulty: {name}")
        need(item["primary_category"] in category_ids,
             f"unknown requirement category: {name}")
        need(all(skill in skill_ids for skill in item["required_skill_coverage"]),
             f"unknown skill in backlog requirement: {name}")
        need(item["priority"] not in priorities, f"duplicate priority: {item['priority']}")
        priorities.add(item["priority"])
        need(item["status"] in {"planned", "in_progress", "done", "blocked"},
             f"invalid backlog status: {name}")
        for option in item.get("candidate_options", []):
            if isinstance(option, str):
                candidate_id = option
            elif isinstance(option, dict):
                candidate_id = option.get("machine_id") or option.get("id")
                need(isinstance(candidate_id, str),
                     f"{name}: structured candidate option needs machine_id")
                option_status = option.get("status")
                if option_status is not None:
                    need(option_status in {
                        "research_required", "research_ready", "source_verified",
                        "feasible", "in_progress", "lab_ci_verified",
                    }, f"{name}: invalid candidate option status for {candidate_id}")
                need(all(skill in skill_ids for skill in option.get("skills", [])),
                     f"{name}: unknown skill in candidate option {candidate_id}")
            else:
                raise ValueError(f"{name}: candidate option must be a string or object")
            need(candidate_id in candidates_by_id or candidate_id in machine_ids,
                 f"{name}: unknown candidate reference {candidate_id}")

    for skill, associations in matrix.get("legacy_associations", {}).items():
        need(skill in skill_ids, f"unknown legacy skill: {skill}")
        need(all(a["lab"] in machine_ids for a in associations),
             f"missing machine in legacy associations for {skill}")
        need(all(a["skill_assertion_status"] == "requires_independent_audit"
                 for a in associations),
             f"legacy evidence wrongly marked as independently verified: {skill}")

    for path in ("README.md", "docs/WEB_LAB_DESIGN.md", "docs/EXISTING_WEB_LAB_INVENTORY.md"):
        need((ROOT / path).is_file(), f"missing curriculum documentation: {path}")

    subprocess.run(
        [sys.executable, str(ROOT / "scripts/generate_lab_skill_coverage.py"), "--check"],
        cwd=ROOT,
        check=True,
    )

    print(f"PASS: {len(topic_names)} topics, {len(skill_ids)} skill objectives, "
          f"{len(machine_ids)} lab directories, {len(requirement_ids)} backlog requirements, "
          f"{len(candidates)} documented source candidates")
    print("PASS: category IDs, machine paths, skills, requirements, source refs and "
          "status separation are consistent")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError) as exc:
        print(f"CURRICULUM VALIDATION FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
