# CI Trigger Matrix

Last audited: 2026-12-19  
Repository: `10010100111000/AttackBoxModule`  
Branch: `main`  
Workflow inventory: **181 files** under `.github/workflows/`.

This document records the trigger contract for the repository. The `on:` blocks in each workflow remain the executable source of truth; this matrix defines how those path filters must be divided.

## 1. Change-to-workflow matrix

| Change type | Required checks | Must not trigger |
|---|---|---|
| Lab runtime, Dockerfile, application, configuration, service setup, entrypoint or healthcheck | The affected Lab's runtime E2E / Smoke / Player Acceptance workflow(s) | Unrelated Labs' E2E workflows |
| Flag seed, baked Flag file, release manifest or runtime Flag wiring | The affected Lab's runtime E2E plus its Flag/Challenge content contract | Unrelated Labs' E2E workflows |
| Root-level Flag generator used by a Lab | The corresponding runtime workflow and its content contract; generator path must be in both push and PR filters | No-op because only `labs/<slug>/**` was watched |
| Challenge body, Summary, Quiz, Hint, front matter, Tag, display name or other player-facing copy | The corresponding `*-content` / content-contract workflow | Full player E2E, Docker build, browser acceptance or release generation |
| Challenge Flag answer or Manifest mapping | The corresponding content contract; runtime E2E only if the actual Flag seed or runtime input also changed | Full E2E for copy-only changes |
| Workflow YAML change | Workflow/curriculum/static validation when applicable | That workflow's own expensive E2E or release job solely because its YAML changed |
| Shared catalog, shared script or common image metadata | Only the global checks that consume that shared input | Every Lab's player E2E |
| Manual versioned release | Explicit `workflow_dispatch` | Automatic release caused only by Challenge document edits |
| Frontend review artifact | The designated review branch or explicit manual run | Implicit production gate unless the workflow is explicitly configured as one |

## 2. Runtime acceptance rules

- Runtime acceptance workflows must listen to direct `main` pushes as well as relevant pull requests targeting `main`.
- Their path filters must include the actual runtime inputs: Lab source, Docker/build context, Flag seeds, test clients, and any root-level `scripts/generate_<lab>_release.py` dependency used by that workflow.
- Challenge document directories are not runtime inputs. They belong to content-contract workflows.
- A workflow must not include its own `.github/workflows/<workflow>.yml` path as a reason to start an expensive player E2E.
- Multiple checks for one Lab are allowed only when they cover distinct responsibilities, such as normal application business behavior, browser UI behavior, and the full player chain.

## 3. Content-contract rules

Content validators are separate from player E2E. They run on `main` and relevant pull requests when Challenge documents, Quiz/Hint metadata, Flag answers, release manifests, or their validation scripts change.

Examples of the dedicated contracts include:

- `artificial-content.yml`, `artificial-validation.yml`
- `base-content.yml`, `bashed-content.yml`, `boardlight-content.yml`
- `caption-content.yml`, `code-content.yml`, `codify-content.yml`
- `conversor-content.yml`, `cronos-content.yml`, `crossfit-content.yml`
- `cursed-stale-policy-content.yml`, `delivery-content.yml`, `django-debug-xss-content.yml`
- `dog-content.yml`, `editorial-content.yml`, `expressway-content.yml`
- `health-content.yml`, `horizontall-content.yml`, `inject-content.yml`
- `intense-content.yml`, `nibbles-content.yml`, `nocturnal-content.yml`, `nodeblog-content.yml`
- `perfection-content.yml`, `photobomb-content.yml`, `pollution-content.yml`, `precious-content.yml`
- `previous-content.yml`, `shocker-content.yml`, `strutted-content.yml`, `titanic-content.yml`
- `trick-content.yml`, `union-content.yml`, `usage-challenge-content.yml`, `variatype-content.yml`, `wondercms-content.yml`
- `pebbles-challenge-contract.yml` and `challenge-progressive-content.yml`

These checks may verify the cumulative Flag answers against the committed Manifest. They do not substitute for runtime E2E, and runtime E2E does not substitute for Challenge authoring checks.

## 4. Release and shared workflow rules

Release workflows that generate or commit versioned artifacts are triggered by their runtime/Flag generator inputs or by an explicit manual release. Challenge-only document edits do not require a new release. In particular, the automatic release triggers for Cap, Environment, Nocturnal, Race and Usage are scoped to their Lab/runtime/Flag inputs rather than Challenge document directories.

Global workflows are intentionally separate:

- `web-curriculum.yml`: curriculum, competency, inventory and related shared metadata validation.
- `lab-images.yml`: shared Lab image catalog, Docker build inputs and image migration/release checks.
- `golden-image.yml`: manual golden-image operation.
- Shared feasibility/release workflows: only their shared Lab and shared release inputs.

## 5. Review-only workflows

Workflows named `*-frontend-review.yml` are review workflows, not a substitute for the production runtime gate. Those intentionally scoped to `audit/main-frontend-review` remain review-branch workflows. Workflows explicitly configured for `main` remain main checks.

## 6. Distinct checks that must remain distinct

| Lab | Separate responsibilities |
|---|---|
| Code | `code-e2e.yml` player chain; `code-business.yml` native editor/business behavior; `code-content.yml` Challenge and Flag mapping |
| Dog | `dog-stages.yml` player stages; `dog-business.yml` ordinary CMS business behavior; `dog-content.yml` Challenge contract |
| Usage | `usage-e2e.yml` player chain; `usage-business.yml` ordinary blog/member behavior; `usage-browser.yml` browser UI; `usage-challenge-content.yml` Challenge contract |
| Expressway | `expressway-acceptance.yml` service acceptance; `expressway-player-path.yml` player path; `expressway-content.yml` Challenge contract |
| Pollution | `pollution-e2e.yml` smoke; `pollution-player-path.yml` player path; `pollution-content.yml` Challenge contract |
| HackNet | `hacknet-build-smoke.yml` build/business smoke; `hacknet-player-path.yml` independent player path |

## 7. Change control

- This matrix is about CI routing only. It does not certify Lab quality, Challenge quality, Flag correctness, or historical E2E evidence.
- Trigger-only changes are not permission to re-audit Labs or rerun player E2E.
- A failed content contract is recorded as a content-check failure; it must not be relabeled as a runtime E2E failure.
- Any future workflow added for a Lab must be assigned to one of the responsibilities above and must declare its actual input paths explicitly.
## 8. Latest repository-wide audit

- Audit baseline: `main` at `9d842e64f501ee0e75fc18dacd6b05c1e75d4584`.
- Inventory checked: all **181** workflow files under `.github/workflows/`.
- Trigger/workflow definitions changed since that baseline: **98** workflow files. The cumulative change set contains only CI workflow definitions plus this matrix document; no Lab runtime, Docker, Flag or Challenge implementation files were changed.
- Latest CI-only commit: `85d108dbeeb9b07305463b741c82fc12bce3aa05`.
- The latest commit itself started **zero** Actions workflows.
- The trigger audit now checks both root-level `scripts/generate_<lab>_release.py` files and Lab-local generators such as `labs/<slug>/scripts/generate_release.py`.
- Missing generator dependencies were added to Caption, Codify Root Stage, Race release, Lab Images, and the shared Web Curriculum validation paths.
- Fourteen expensive Frontend Review workflows had their own workflow YAML removed from their path filters, preventing a workflow edit from starting that same browser review.
- Lab Images no longer watches its own workflow YAML. Its earlier run on the preceding commit completed successfully; the image build and publish jobs were skipped because no Lab image inputs changed.
- The Web Curriculum consistency run on the preceding commit completed successfully. It is a static consistency check, not a player E2E.

This is a trigger-configuration audit, not a claim that every workflow's underlying test suite is green. Historical content-contract failures remain separate from the trigger-scope result. No player E2E was rerun as part of this continuation.
