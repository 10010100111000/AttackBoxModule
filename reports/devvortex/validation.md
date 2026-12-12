# Devvortex — Validation Record

## Reviewed scope

- Lab: `devvortex`
- PR: [#273](https://github.com/10010100111000/AttackBoxModule/pull/273)
- Latest pre-IP-only E2E commit: `63d440568fc3705cddc7f1eaea10cc072b6d9f9c`
- Final dedicated E2E: [#48675086424](https://github.com/10010100111000/AttackBoxModule/actions/runs/48675086424)
- Current main snapshot after synchronization: `aa83e5c58c22c725d6e6ceb87631534909b97de4`

## Dedicated Devvortex E2E

**PASS** — Workflow run [#48673589045](https://github.com/10010100111000/AttackBoxModule/actions/runs/48673589045), on commit `63d440568fc3705cddc7f1eaea10cc072b6d9f9c`.

The latest pre-repair run completed every step successfully. It validated the complete HTTP-to-Web-Flag chain, but its discovery harness started from the already-resolved public hostname. This PR corrects that gap by giving the attacker only the target IP and requiring it to derive the base domain from the Contact page before Host enumeration. The IP-only run is pending on the updated PR head.

The earlier run completed these steps successfully:

1. Generate a fresh random TTP Flag and match the version Manifest, target seed and Challenge answer.
2. Validate eight guided Questions, one Flag, exactly one Challenge bound to `lab: devvortex`, and the Chinese Challenge-specific Writeup.
3. Confirm that player-visible Challenge text does not disclose either hostname, URL, hosts-file setup or the actual Flag.
4. Syntax-check the independent players and release generator.
5. Build the official Joomla 4.2.6 target image.
6. Start the target on an isolated internal Docker network and pass its health check.
7. Read the public Contact page and confirm the base domain (the earlier harness URL was already the public hostname).
8. Discover `dev.devvortex.test` by sending HTTP Host candidates from an independent unprivileged attacker container; the current repair changes the initial locator to the target IP.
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
- The PR remains open and unmerged. The current repair will be accepted only after the IP-only discovery path and full Web-to-Flag workflow pass on the updated PR head.
