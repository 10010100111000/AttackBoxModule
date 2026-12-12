# Devvortex — Validation Record

## Reviewed scope

- Lab: `devvortex`
- PR: [#273](https://github.com/10010100111000/AttackBoxModule/pull/273)
- Main snapshot synchronized: `584e5c12e45c1a33af5006ecc98d18cb527549e4` (merged into the review branch by merge commit `27862e60a36bf8d18656698dbd2dd2a0127673ca`; the four intervening main commits were AD book/SVG-only changes).
- Runtime implementation E2E commit: `64e59596390f16d53d8f6447e5ad33ac2c5f3a84`

## Dedicated Devvortex E2E

**PASS** — [workflow run #48984685713](https://github.com/10010100111000/AttackBoxModule/actions/runs/48984685713), on commit `64e59596390f16d53d8f6447e5ad33ac2c5f3a84`.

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

## Challenge metadata and Guided Mode review

**PASS** — one independent Web Security Challenge is bound to `lab: devvortex`.

- Tags: `Authentication Bypass` and `Credential Reuse`.
- `Authentication Bypass` identifies the actual CVE behavior: the client-controlled `public` query value overrides the server-side route default and causes the API authentication check to be skipped.
- `Credential Reuse` identifies the second independently observable link: the disclosed database credential is reused by the Joomla Super User account.
- The former `Information Disclosure` tag described the result of the exploit rather than its root vulnerability, so it was replaced. Configuration disclosure remains explicitly mapped in the Lab skill catalog.
- Eight Guided Questions have exact, player-discoverable answers and concrete hints; one separate Web Flag is retained. The Challenge does not disclose the hidden hostname, API route, credentials, payload or Flag location.
- The Challenge-specific Chinese Writeup starts from the initial target IP and includes the complete HTTP Host discovery, Joomla version identification, API request, source-level CVE explanation, credential reuse, administrator UI steps, template edit, execution identity check and exact Flag-read operation.

## Curriculum consistency

**PASS** — [workflow run #48984554175](https://github.com/10010100111000/AttackBoxModule/actions/runs/48984554175), on final PR head `addb41f4fbebb36512a9a25ee9c1209c5a789337`. The validator accepted the merged catalog, Lab inventory, generated Lab-to-Skill coverage report, Challenge metadata, and curriculum consistency rules.

## Image build and publication boundary

**PASS** — [Lab image build/startup run #48984685751](https://github.com/10010100111000/AttackBoxModule/actions/runs/48984685751). The shared image workflow built and started `labs/devvortex` successfully on the PR.

Image publication is skipped for pull-request events. No GHCR image was published, no Worker deployment was performed, and no production rollout was attempted.

## Flag lifecycle correction

- The main-branch `.github/workflows/devvortex-release.yml` auto-write workflow was removed. `labs/devvortex/release.json` remains only as the current version pointer; it no longer triggers any main-branch Flag mutation.
- `scripts/generate_devvortex_release.py` remains a PR-stage generator. The pointer, version Manifest, target seed and Challenge answer are committed together.
- The PR E2E first verifies the committed release set, then creates a separate ephemeral `0.0.0-ci.*` Flag for isolated runtime testing. The final check passed on #48984685713. CI does not commit or rewrite Flags on `main`.
- The shared `lab-images.yml` workflow only builds/publishes the already-validated image.

## Scope and remaining repository-wide checks

- The delivered Lab remains Web-only with one Web Flag. SSH, Apport and Root stages are intentionally excluded.

- The PR-wide catalog update also triggered unrelated Lab workflows. Shared and OverGraph preflight jobs failed because their own files `labs/shared/writeup-challenges.json` and `labs/overgraph/writeup-challenges.json` were absent. Those Labs are outside this PR and were not modified. Devvortex E2E, curriculum validation and Devvortex image build/startup all passed.
- PR #273 remains open and unmerged. No merge or Worker deployment was performed.

## Source and player-content consistency

**PASS** — source and player-content consistency checked against commit `d8d6483eea5b79ec343c01a6e4cff5224279e2b8`.

The review covered Joomla 4.2.6 source/version references, Docker/Nginx/PHP-FPM configuration and permissions, the versioned Flag lifecycle, Challenge metadata and Tags, all eight Guided Questions and Hints, the single Web Flag, and the independent Chinese Challenge Writeup. The dedicated IP-only E2E, curriculum validation and image build/startup are linked above as supporting runtime/automation evidence.

This source/content check is part of the repository task, not an additional sign-off gate. It does not claim Worker deployment or production rollout.


## Latest-main synchronization rerun

After synchronizing the review branch with main `9dceb11c3cf5fbd8d1b4a2720e09d483dbd32539`, the dedicated Devvortex E2E was rerun on merge commit `27862e60a36bf8d18656698dbd2dd2a0127673ca` and completed successfully: [workflow run #48986834470](https://github.com/10010100111000/AttackBoxModule/actions/runs/48986834470). The intervening main changes were limited to Active Directory book text and SVG diagrams; no Devvortex runtime source was changed by the synchronization.


## Automated acceptance-policy synchronization

The branch now includes the current main snapshot `d69686098922beaf6b1acba47a2defcbcb2e3f4f`; compare reports `behind_by: 0`. The curriculum validator no longer checks any manual reviewer/status fields, and the catalog no longer contains `manual_validation`. The post-sync curriculum CI passed: [#48989964866](https://github.com/10010100111000/AttackBoxModule/actions/runs/48989964866). The dedicated Devvortex E2E completed successfully on merge commit `eca316a62b54c1dedf3b1a46bbb4199cd98071ba`: [#48989964868](https://github.com/10010100111000/AttackBoxModule/actions/runs/48989964868).