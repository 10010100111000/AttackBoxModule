# Devvortex — Validation Record

## Reviewed scope

- Lab: `devvortex`
- PR: [#273](https://github.com/10010100111000/AttackBoxModule/pull/273)
- Main snapshot synchronized: `aa83e5c58c22c725d6e6ceb87631534909b97de4`
- PR head used for final E2E: `12d7113f5d8257a9937c3f6d399a6ac3157037d2`

## Dedicated Devvortex E2E

**PASS** — [workflow run #48935419528](https://github.com/10010100111000/AttackBoxModule/actions/runs/48935419528), on commit `12d7113f5d8257a9937c3f6d399a6ac3157037d2`.

The complete workflow passed:

1. Verify the committed `release.json` version pointer, version Manifest, target Flag seed and Challenge Flag answer match; then generate a separate fresh random CI Flag for the isolated runtime test.
2. Validate eight Guided Questions, one Flag, exactly one Challenge bound to `lab: devvortex`, the Challenge-specific Chinese Writeup, and no hidden hostname, URL or Flag leakage in the visible Challenge body.
3. Syntax-check the independent discovery client, exploit client and Flag generator.
4. Verify the short-hostname contract: `devvortex.test` and `dev.devvortex.test`; no old long hostnames remain in the Lab or player Challenge.
5. Build the official Joomla 4.2.6 target image and start it on an isolated internal Docker network without preconfigured DNS aliases.
6. Obtain the target IP from the Docker network and pass only that IP as the attacker’s initial locator.
7. From that IP, request the default public site, extract `devvortex.test` from the Contact email, then enumerate HTTP Host candidates and discover `dev.devvortex.test`.
8. Pass the normal five-page public site, navigation, assets, contact/newsletter form persistence and invalid-input rejection checks.
9. From the same target IP, use the discovered Host to read Joomla robots.txt/version metadata, exploit CVE-2023-23752, authenticate to the real administrator UI, save PHP through the genuine Cassiopeia template editor, verify execution as `www-data`, and retrieve the exact random Web Flag.

Both attacker containers run as UID 65534 with all Linux capabilities dropped, `no-new-privileges`, and resource limits. The attacker does not mount the target filesystem, use the Docker socket, or use `docker exec` to retrieve the Flag.

The E2E image size was **155,945,805 bytes** (approximately 148.7 MiB).

## Curriculum consistency

**PASS** — [workflow run #48934520470](https://github.com/10010100111000/AttackBoxModule/actions/runs/48934520470), on the synchronized PR branch. The validator accepted the merged catalog, Lab inventory, generated Lab-to-Skill coverage report, Challenge metadata, and curriculum consistency rules.

## Image build and publication boundary

**PASS** — [Lab image build/startup run #48934520456](https://github.com/10010100111000/AttackBoxModule/actions/runs/48934520456). The shared image workflow built and started `labs/devvortex` successfully on the PR.

Image publication is skipped for pull-request events. No GHCR image was published, no Worker deployment was performed, and no production rollout was attempted.

## Flag lifecycle correction

- The main-branch `.github/workflows/devvortex-release.yml` auto-write workflow was removed. `labs/devvortex/release.json` remains only as the current version pointer; it no longer triggers any main-branch Flag mutation.
- `scripts/generate_devvortex_release.py` remains a PR-stage generator. The pointer, version Manifest, target seed and Challenge answer are committed together.
- The PR E2E first verifies the committed release set, then creates a separate ephemeral `0.0.0-ci.*` Flag for isolated runtime testing. The final check passed on #48935419528. CI does not commit or rewrite Flags on `main`.
- The shared `lab-images.yml` workflow only builds/publishes the already-validated image.

## Scope and remaining repository-wide checks

- The delivered Lab remains Web-only with one Web Flag. SSH, Apport and Root stages are intentionally excluded.
- The manual-validation catalog field remains `in_progress`; this report records source review and automated acceptance, not a separate human-operated production check.
- The PR-wide catalog update also triggered unrelated Lab workflows. Shared and OverGraph preflight jobs failed because their own files `labs/shared/writeup-challenges.json` and `labs/overgraph/writeup-challenges.json` were absent. Those Labs are outside this PR and were not modified. Devvortex E2E, curriculum validation and Devvortex image build/startup all passed.
- PR #273 remains open and unmerged. No merge or Worker deployment was performed.
