# HTB Sau — Request Baskets SSRF to Maltrail User Flag

> **Scope: User stage only.** This Lab intentionally ends at the `puma` user and `/home/puma/user.txt`. It does not implement or claim the original systemd/Pager Root stage.

**AttackBox Challenge:** [回调转发审查](../../challenges/sau-user-foothold/Callback Forwarder.md)（Web Security）

## Player path

1. Enumerate the exposed Request Baskets service on TCP/55555.
2. Use the genuine basket create/configure/forward behavior to access the Maltrail HTTP application bound to loopback TCP/80.
3. Inspect the real Maltrail login and dashboard behavior.
4. Trigger the unescaped username-to-shell command path in Maltrail's failed-login logger call.
5. Obtain command execution as the real `puma` service account and read `/home/puma/user.txt`.

The challenge does not name Request Baskets, Maltrail, either CVE, the internal port or the exploit parameter.

## Included target services

| Service | Listener | Purpose |
|---|---|---|
| OpenSSH | TCP/22 | Original host service surface and SSH banner |
| Request Baskets 1.2.1 | TCP/55555 on all target interfaces | Real HTTP request collection, basket management and forwarding |
| Maltrail historical 0.53 source snapshot | TCP/80 on loopback only | Real monitoring UI, authentication and vulnerable login handling |
| User Flag | `/home/puma/user.txt` | Readable as the `puma` service account after the intended command-injection stage |

Maltrail is run as the unprivileged `puma` account. The Python interpreter has only the file capability needed to bind the original low TCP port 80. Request Baskets runs as a separate unprivileged account and uses its native Bolt database. The target does not require privileged container mode or `CAP_SYS_ADMIN`.

## Real source and vulnerability provenance

- **Request Baskets 1.2.1** is built from upstream commit `a36e2ae402204050ce42a78d750785b4b10e7958`, resolved from the annotated `v1.2.1` tag. The commit signature is verified by GitHub; the tag object itself is unsigned. Its source is MIT licensed. The Lab uses a pinned Go builder rather than the upstream floating `golang:latest` Dockerfile.
- **Maltrail** uses the historical `stamparm-maltrail-0.53_GH0.tar.gz` source archive recorded by FreeBSD ports. The build verifies both its exact size (7,061,555 bytes) and SHA-256 (`065b00e6d8f851439c7b004ea5bf1ed8035f457740d44b7ec266bd54252e4d09`) before extraction. The source is MIT licensed and its license is retained in the image.
- The historical archive's package version is 0.53, while its internal `core/settings.py` version constant and rendered footer say 0.52. This upstream metadata mismatch is preserved rather than silently patching the application to claim a different source version.
- The actual Maltrail login implementation interpolates the submitted username into a `subprocess.check_output(..., shell=True)` logger command. The Lab uses that original code path; it does not replace the login handler, match a payload string, or provide a command-execution API.
- The two intended vulnerability stages are Request Baskets SSRF (CVE-2023-27163) and Maltrail unauthenticated OS command injection (CVE-2025-34073).

## Normal application behavior

The image includes the original Request Baskets UI and API, including native basket creation, token authorization, configuration, HTTP forwarding, proxy-response mode, request history and deletion. It uses Bolt storage so basket state survives a service restart within the target instance.

The image includes the original Maltrail web assets, login/session handling, dashboard routes, trail definitions and server code. During image build, the upstream trail updater is run in offline mode against the packaged static trail sources to create the real `trails.csv` database. The login configuration retains the upstream sample `admin` account/password hash so the ordinary login path can be tested as well as the vulnerable failed-login path. No synthetic command endpoint or fake Maltrail page is added. The network-capture sensor is not started; this Lab reproduces the server-side web application and the original attack path, not a live IDS deployment with a packet-capture feed.

The historical Maltrail frontend assumes it is mounted at the web root, but the real application is reached through Request Baskets' `/frontend-review/` path. The image therefore applies narrow URL-resolution compatibility edits to the original frontend: root-relative API URLs and the Papa Parse worker URL are made basket-prefix-relative, and the post-login redirect remains inside the forwarded path. The Maltrail server routes, login handler, vulnerable shell invocation, and data flow are not replaced or simulated.

CI exercises the native basket create/configure/forward/history/delete workflow, normal Maltrail page and asset loading, successful login/session identification, the real static trails database, and the authenticated `/trails`, `/counts` and `/events` dashboard APIs. It then verifies the genuine SSRF-mediated failed-login command injection. The final stage test verifies that the injected command runs as `puma` and retrieves the exact immutable User Flag.

## Independent desktop browser review

`.github/workflows/sau-frontend-review.yml` builds the same real target image on an isolated network and runs `tests/browser_acceptance.py` in a separate Chromium container at a 1440×1000 desktop viewport. The browser review covers Request Baskets creation, configuration, forwarding, request history and deletion, plus the real Maltrail login and dashboard through the basket's native forwarding path. It uses the normal sample account and does not execute the command-injection payload or retrieve the User Flag. Screenshots and a check report are uploaded as a workflow artifact. The final run [#47753840162](https://github.com/10010100111000/AttackBoxModule/actions/runs/47753840162) passed all 47 checks, including post-login API/asset status, the rendered dashboard, native request history and successful request deletion (HTTP 204).

## Flag and release lifecycle

- One Flag only: `/home/puma/user.txt`, owned by `puma`, mode `0400`.
- Immutable release manifest: `flags/releases/0.1.0.json`.
- Run `python3 labs/sau/scripts/generate_sau_release.py --version 0.1.0` to generate a new release or synchronize the image seed and Challenge answer.
- Run `python3 labs/sau/scripts/generate_sau_release.py --version 0.1.0 --check` to verify manifest, seed and Challenge answer consistency.
- Startup verifies the baked Flag file and its ownership/mode; it never generates or injects a new Flag.
- There is deliberately no `root.txt`, Root Flag manifest entry, sudo rule, systemd service or Root Challenge in this scoped Lab.

## Build and local run

```sh
docker build -t sau:local -f labs/sau/Dockerfile labs/sau
docker run -d --name sau --memory 512m --cpus 1 --pids-limit 128 \
  -p 55555:55555 -p 2222:22 sau:local
docker inspect -f '{{.State.Health.Status}}' sau
```

Maltrail listens only on target loopback TCP/80. Do not publish port 80; Request Baskets reaches it internally through `127.0.0.1:80`.

## Acceptance evidence

The dedicated workflow is [Sau User-stage acceptance](https://github.com/10010100111000/AttackBoxModule/actions/workflows/sau-user-stage.yml). It builds the target image, starts it with an isolated callback receiver and runs an independent HTTP client through the actual player-facing Request Baskets endpoint. It does not use a simulated Maltrail endpoint or read the Flag through a Docker exec shortcut.

The latest User-stage acceptance workflow passed on 2026-12-05:

- Run: [#47486336627](https://github.com/10010100111000/AttackBoxModule/actions/runs/47486336627)
- Immutable User Flag manifest and generated Challenge writeup checks: passed
- Normal Request Baskets business flow, loopback isolation, Maltrail page/assets/login/session, static trails database, dashboard APIs, SSRF forwarding, real failed-login command injection and User Flag hash/identity check: passed
- Final measured image size: 193,099,402 bytes (about 184.1 MiB). Latest runtime sample: 33.86 MiB memory and 15 PIDs.

The independent callback receiver confirmed the injected command ran as `puma` and read the exact immutable User Flag. The test compares the Flag hash and execution identity; it does not print the Flag value.

**Status:** the scoped User stage is E2E accepted. This is deliberately a partial reconstruction of HTB Sau, not a full reproduction of the original machine, because the Root stage is out of scope. The cited December 5 acceptance and frontend review are historical evidence from their own runs; they do not replace the current audit-branch revalidation. The audit branch now has a dedicated push trigger for the User-stage acceptance workflow, and the current result must be checked before this lab is marked complete in the release audit.


## Published image

The merged main build published:

- Mutable tag: `ghcr.io/10010100111000/attackbox-labs:sau-latest`
- Immutable tag: `ghcr.io/10010100111000/attackbox-labs:sau-sha-14a2b7a68c67`
- Manifest digest: `sha256:0f69f342928542e38ff39a3026a0d3f3e376dee085b2ee0d7798e32793ba3301`
- Main publication workflow: [CI #47487812472](https://github.com/10010100111000/AttackBoxModule/actions/runs/47487812472)

The image is published for the User-only scope described above; no Root-stage behavior is included.
