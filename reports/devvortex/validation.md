# Devvortex — Validation Record

## Reviewed scope

- Lab: `devvortex`
- PR: [#273](https://github.com/10010100111000/AttackBoxModule/pull/273)
- E2E-validated code commit: `0cfb38173e5c9c4df14fe2702ed46ad5413aa693`
- Current PR head at this record: `1792f5676ba15f6ac4b61934226b8bff6c8ff9e7`
- Current main snapshot: `94e0bcd7b6a312bc512871b404b85434a13910dd`

The commits after the E2E-validated code commit only update the curriculum catalog and its generated coverage/inventory documents. They do not change the target image, Challenge, Writeup, exploit client, or Lab workflow.

## PR checks

### Dedicated Devvortex E2E

<badge>PASS</badge> [Workflow run #48670560395](https://github.com/10010100111000/AttackBoxModule/actions/runs/48670560395)

Verified on commit `0cfb38173e5c9c4df14fe2702ed46ad5413aa693`:

1. Generate a fresh random TTP Flag and match the version Manifest, seed and Challenge answer.
2. Validate eight guided Questions, one Flag, exactly one Challenge bound to `lab: devvortex`, and the Challenge-specific Chinese Writeup.
3. Confirm the player-visible Challenge does not disclose either hostname, URL, hosts-file setup or the actual Flag.
4. Build the official Joomla 4.2.6 target.
5. Start the target on an isolated internal Docker network and pass its health check.
6. Read the public contact page, derive the base domain, and discover `dev.devvortex.test` by HTTP Host enumeration.
7. Pass the five-page public business/navigation/form smoke test.
8. From an independent HTTP attacker container, retrieve the real Joomla configuration, authenticate to the administrator UI, save PHP through the genuine Cassiopeia template editor, verify `www-data`, and retrieve the exact random Web Flag.

The image size reported by this E2E was 155,945,731 bytes. The attacker did not mount the target filesystem, use the Docker socket, or use `docker exec` to retrieve the Flag.

### Lab image build and startup

<badge>PASS</badge> [Workflow run #48670560320](https://github.com/10010100111000/AttackBoxModule/actions/runs/48670560320)

The Devvortex image build and startup/health check passed. Image publication was skipped because this was a pull-request run; no claim is made that a new image was published.

### Curriculum consistency

<badge>PASS</badge> [Workflow run #48670560466](https://github.com/10010100111000/AttackBoxModule/actions/runs/48670560466)

The curriculum validation passed for the E2E-validated commit. The Devvortex catalog entry now records the vhost-recon and information-disclosure skills, the single Web Challenge, category mapping and E2E evidence. The inventory and skill-coverage documents were regenerated from the catalog.

## Current PR state

A later automated curriculum commit `1792f5676ba15f6ac4b61934226b8bff6c8ff9e7` updated only:

- `docs/EXISTING_WEB_LAB_INVENTORY.md`
- `docs/LAB_SKILL_COVERAGE.md`

The associated new workflow runs currently report `action_required` and expose no jobs. This is recorded as an unresolved GitHub Actions state, not as a test failure and not as a pass. The target implementation itself remains covered by the passing E2E and image-build runs above.

The PR remains open and unmerged. No Worker deployment or production rollout was performed.
