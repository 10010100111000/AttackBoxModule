# Devvortex — Validation Record

## Reviewed scope

- Lab: `devvortex`
- PR: [#273](https://github.com/10010100111000/AttackBoxModule/pull/273)
- Final source and player-content E2E commit: `9eb7bdc165df9b48264b2d821e34712377ddb2e3`
- Final dedicated E2E: [#48673589045](https://github.com/10010100111000/AttackBoxModule/actions/runs/48673589045)
- Current main snapshot at review start: `94e0bcd7b6a312bc512871b404b85434a13910dd`

## Dedicated Devvortex E2E

**PASS** — Workflow run [#48673589045](https://github.com/10010100111000/AttackBoxModule/actions/runs/48673589045), on commit `9eb7bdc165df9b48264b2d821e34712377ddb2e3`.

The run completed every step successfully:

1. Generate a fresh random TTP Flag and match the version Manifest, target seed and Challenge answer.
2. Validate eight guided Questions, one Flag, exactly one Challenge bound to `lab: devvortex`, and the Chinese Challenge-specific Writeup.
3. Confirm that player-visible Challenge text does not disclose either hostname, URL, hosts-file setup or the actual Flag.
4. Syntax-check the independent players and release generator.
5. Build the official Joomla 4.2.6 target image.
6. Start the target on an isolated internal Docker network and pass its health check.
7. Read the public Contact page and derive the base domain.
8. Discover `dev.devvortex.test` by sending HTTP Host candidates from an independent unprivileged attacker container.
9. Pass the five-page public business/navigation/form smoke test.
10. From an independent HTTP attacker container, identify Joomla 4.2.6, read the real Joomla robots.txt, exploit the unauthenticated configuration disclosure, authenticate to the real administrator UI, save PHP through the genuine Cassiopeia template editor, verify `www-data`, and retrieve the exact random Web Flag.

Both attacker containers run as UID 65534 with all Linux capabilities dropped, `no-new-privileges`, memory/CPU/PID limits, and read-only mounted client scripts. The attacker does not mount the target filesystem, use the Docker socket, or use `docker exec` to retrieve the Flag.

The final E2E image size was **155,945,941 bytes** (approximately 148.7 MiB).

## Curriculum consistency

**PASS** — Workflow run [#48673588916](https://github.com/10010100111000/AttackBoxModule/actions/runs/48673588916).

The validator passed Academy taxonomy, Challenge binding, versioned Flag generator/answer consistency and the existing Lab inventory checks. The Devvortex catalog entry records one Web Challenge and the verified skills:

- `http_host.host-recon`
- `information_disclosure.config-leak`
- `information_disclosure.chain-credential`

## Image build and publication boundary

The dedicated E2E above rebuilt the real Joomla target and passed startup/health checks. The separate Lab image build/startup workflow also passed on the immediately preceding code commit: [#48672603237](https://github.com/10010100111000/AttackBoxModule/actions/runs/48672603237).

Image publication is skipped for pull-request events. This PR has not published a new GHCR image, changed Worker deployment, or performed a production rollout.

## Scope and merge state

- The Challenge is Web-only and has one Web Flag.
- No SSH, Linux user pivot, Apport or Root Flag was added.
- The player Challenge and Writeup do not describe relationships to other Challenges.
- Lab implementation/research notes remain under `reports/devvortex/`.
- The PR remains open and unmerged pending the repository owner's merge decision.
