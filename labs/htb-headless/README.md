# HTB Headless — Blind XSS, command injection and sudo path hijack

**Status: current audit-branch full player-path E2E passed.** [Headless full-chain Run #457](https://github.com/10010100111000/AttackBoxModule/actions/runs/49675268563) verified the independent-start Challenge/Quiz mappings, versioned Flag idempotency, real browser XSS, dashboard command injection, exact User Flag, sudo `syscheck` relative-path hijack and exact Root Flag in one uninterrupted player session. Runtime measurement: 277.6 MiB RSS and 120 PIDs under a 768 MiB limit. The older baseline was [Full E2E #46989085359](https://github.com/10010100111000/AttackBoxModule/actions/runs/46989085359). This is an independent reconstruction of the retired HTB machine's observable application and vulnerable components, not the original VM image.

## Player path

1. Enumerate the public site and discover the support form.
2. Submit a normal support request and inspect the stored report behavior.
3. Discover that request headers, including User-Agent, are inserted into the report without output encoding.
4. The real Chromium reviewer opens new reports in one persistent browser context. Its loopback visit receives the signed admin cookie, which is retained when the same browser navigates to the report.
5. Use the report's browser context to perform an authenticated POST to /dashboard.
6. Trace the date form value into the real os.popen(f"bash report.sh {date}") command construction and retrieve the User Flag as dvir.
7. Inspect sudo -l and the real /usr/bin/syscheck script. It invokes ./initdb.sh relative to its current working directory.
8. From the writable /home/dvir/app directory, provide the relative helper and use the root-authorized script to reach the Root Flag.

## Normal support business functionality

The original reconstruction only handled suspicious form submissions. An ordinary support question returned the blank support form without saving any request or showing confirmation. The public form is now backed by a genuine instance-local SQLite ticket database, with validated contact details, an unpredictable private receipt and a functional read-only status page. It does not pretend that support staff will respond or that a payment/notification service exists. The existing suspicious-message detection, deliberately unescaped User-Agent report and target-local Chromium reviewer are **unchanged**; suspicious submissions still return the original warning report. Both ordinary ticket persistence and the original attack stages are checked independently in CI. The ticket database is stored outside any static route and is discarded when the Lab instance is reset.

## Real components and source fidelity

- Debian 12 slim, Python 3.11.2, Flask 2.2.2, Werkzeug 2.2.2 and itsdangerous 2.1.2. Python/Werkzeug versions are based on public observations; the exact original Flask version was not confirmed.
- Real Chromium headless browser, controlled through its DevTools Protocol. One persistent browser process/profile preserves the signed loopback admin cookie across page navigations.
- Real OpenSSH, sudo, Bash and the original-style syscheck relative-path behavior.
- The original HTB application source is not public as a complete repository. The route behavior and vulnerable expressions are reconstructed from public source excerpts and writeups; page styling is independently authored.
- No fake browser, JavaScript interpreter, command-execution endpoint or simulated privilege-escalation interface is used.

## Challenge reuse

Three Challenges share this one Lab image and one target instance:

- Headless: integrated User and Root path.
- Report Review: blind XSS, administrator browser context and User Flag.
- Syscheck: complete independent entry path through the same Web/User stages, then focused sudo relative-path privilege escalation and Root Flag.

Every Challenge starts from a fresh initial target state. Syscheck does not require Report Review completion or any prior Challenge submission; it repeats the public support-report and dashboard path before reaching the sudo stage. The focused Challenges reuse the corresponding immutable Flags from the integrated Challenge and do not create separate target images. The Headless E2E now validates each Challenge's category, guided Question answers, Hints, Flag order, independent-start wording and release-generator idempotency; it must preserve all knowledge Questions when rotating a CI-only Flag pair.

The public portal is directly reachable at `http://<target-ip>:5000/`; no hosts mapping or port reconnaissance is required.

## Flags and release lifecycle

- User Flag: /home/dvir/user.txt, owned by dvir, mode 0400.
- Root Flag: /root/root.txt, owned by root, mode 0600.

CI generates two distinct versioned Flags and synchronizes the immutable release manifest, both image seeds and all three Challenge answers. The Dockerfile bakes the seeds into the target image. The entrypoint only verifies their presence, ownership and permissions; there is no runtime Flag environment-variable injection or per-start randomization. Re-running a release version reuses its manifest; a new release version generates a new pair.

## Build and local run

~~~sh
docker build -t ttp-headless:local -f labs/htb-headless/Dockerfile labs/htb-headless
docker run -d --name headless-lab --memory 768m --cpus 2 --pids-limit 192 \
  -p 127.0.0.1:5000:5000 -p 127.0.0.1:2222:22 ttp-headless:local
docker inspect -f '{{.State.Health.Status}}' headless-lab
~~~

The target requires Chromium's normal sandbox exception (--no-sandbox is used only inside the unprivileged dvir browser process). Do not apply Docker no-new-privileges to this target: the intended sudo stage requires a normal setuid transition inside the container. No privileged mode, host networking, Docker socket, host filesystem mount or extra Linux capability is required.

## Acceptance and deliverables

The dedicated E2E uses one target instance and a temporary non-root player on an internal-only Docker network. It submits a report with a harmless trigger field and a real User-Agent payload, lets the real Chromium reviewer execute it, uses the authenticated dashboard command-injection path to retrieve User and Root Flags, and compares the exact values with the versioned manifest. The test client is temporary and not published. Only the Headless target image is a deliverable. Worker deployment and platform grading are outside this repository-side acceptance.
