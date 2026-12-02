# Legacy branch archive — 2026-12-03

> Historical material only. These snapshots are **not** current Lab requirements, an approved production backlog, or proof of a successfully built image. The canonical current sources remain [machine research](../../catalog/machine-research.json), [Lab status](../../catalog/web-curriculum.json), [skill objectives](../../catalog/web-competencies.json), and [production playbook](../LAB_PRODUCTION_PLAYBOOK.md). Do not overwrite current main with the old branch versions.

## Source branches and what was retained

| Original branch (frozen commit) | Retained materials | Decision |
|---|---|---|
| `docs/web-lab-research-portfolio` (`434f74e3040cff2ec9050a1e5861f0d5aa2d0d12`; draft [#109](https://github.com/10010100111000/AttackBoxModule/pull/109)) | [Historical research-selection overview](2026-12-03/WEB_MACHINE_SELECTION_HISTORICAL.md). The larger HTB/PG index, candidate catalog, proposal set and research log already have **newer maintained versions on main**: `docs/HTB_PG_LINUX_MASTER_INDEX.md`, `docs/WEB_MACHINE_CANDIDATE_CATALOG.md`, `docs/WEB_LAB_COMPOSITION_PROPOSALS.md`, `docs/WEB_RESEARCH_LOG.md`. | Superseded by [PR #110](https://github.com/10010100111000/AttackBoxModule/pull/110); archive its selection context only, do not remerge its outdated statistics. |
| `docs/single-machine-replication-plan` (`8bbd2164896ab3f7d61d97ac19318a755d5316a8`) | Its changed files are already represented by maintained files on main: `docs/NEXT_WEB_LABS_PLAN.md`, `docs/BROWSED_LAB_PLAN.md`, `docs/LAB_PRODUCTION_PLAYBOOK.md`, `docs/EXISTING_WEB_LAB_INVENTORY.md`, `docs/WEB_LAB_DESIGN.md`, and the canonical catalog. | Old counts and "next Lab" decisions are superseded; no older file is copied over current main. Branch's original commit is recorded for provenance. |
| `feat/impresscms-shared-target-multi-challenge` (`e4633bf49d9fb5bf447da1c497296934d7866d45`) | [Full source audit](2026-12-03/IMPRESSCMS_SOURCE_AUDIT.md), [historical implementation README](2026-12-03/IMPRESSCMS_IMPLEMENTATION_NOTES.md), and **complete old source tree** retained in [`archive/impresscms-unfinished-20261203`](https://github.com/10010100111000/AttackBoxModule/tree/archive/impresscms-unfinished-20261203), an archival branch pointing to the exact original commit. | Incomplete prototype, with unresolved upstream Content add-on provenance and no claimed passing image CI. **Do not restore it as a current Lab** unless independently resumed and reverified. |
| `research/impresscms-composite-xss-sqli-authz` (`782586d272176fbb328dd037c30c1ead5c991ee9`) | [Historical multi-Challenge design excerpt](2026-12-03/IMPRESSCMS_MULTI_CHALLENGE_RESEARCH.md). The source branch's 2026-11-25 catalog and design snapshots predate current taxonomy, CI scope, and 35-Lab inventory. | Retain the research rationale, not stale catalog/status overwrites. |

## Archive boundaries

- These are **historical, unmerged** materials. Archiving does not mean the proposed challenges, application vulnerabilities, installer or Docker image have been validated.
- The ImpressCMS prototype remains out of the active `labs/` directory on main. Its full files can be recovered with `git show archive/impresscms-unfinished-20261203:labs/impresscms/Dockerfile` or `git switch --detach archive/impresscms-unfinished-20261203`.
- The old replication/design branch contains outdated assumptions. In particular its old curriculum status and E2E policy do **not** replace the active playbook or published scope of Conversor.
- The old research snapshots exist only for provenance; candidate ranking and recent PR/CI status must come from current main and Actions.
- For permanent preservation of the **full Git histories** of the other three deleted branches, create Git tags at their frozen SHAs before remote branch deletion (see the cleanup instructions provided with this archive). Git commits that only exist on deleted branches are not guaranteed to remain retrievable forever without another ref.

## Related open work — do not prune

- [Down PR #129](https://github.com/10010100111000/AttackBoxModule/pull/129): active single-target build; inspect latest head CI before merge.
- [Artificial PR #115](https://github.com/10010100111000/AttackBoxModule/pull/115): standalone machine not accepted.
- [Zipping PR #32](https://github.com/10010100111000/AttackBoxModule/pull/32): confirmed ZIP-symlink shortcut and pending decision.
- [Lab reuse design PR #31](https://github.com/10010100111000/AttackBoxModule/pull/31): review for any unique content before closing.
- [Research PR #37](https://github.com/10010100111000/AttackBoxModule/pull/37): draft research; rebase or close explicitly rather than deleting its head.

This archive intentionally does not replicate large, already maintained HTB/PG catalogs or reintroduce abandoned implementations into the production build matrix.
