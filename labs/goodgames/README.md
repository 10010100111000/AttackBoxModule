# GoodGames Lab

## Runtime

- Runtime: Python 3.11-slim
- Web framework: Flask 3.0.3
- WSGI server: Gunicorn 22.0.0
- Database: SQLite at `/data/goodgames.sqlite3`
- Public frontend: Game Warrior static HTML/CSS/JS
- Administration UI: Volt Flask/Jinja templates, pinned to upstream commit `53c8718aeade16f0058c8bcaac2bc1bee1dbffbf`
- Container user: `augustus` (UID/GID 1000)
- Internal HTTP listener: TCP/5000
- Web Flag: `/home/augustus/user.txt`, owned by `augustus`, mode `0400`

The Lab intentionally retains the public login SQL Injection and the stored Jinja2 SSTI in the internal administration profile. It stops at the unprivileged Web service account. There is no Root Flag, Docker socket, host mount or container-escape stage. This is an intentional platform scope reduction from the original HTB machine, whose published chain continues from a root-in-container shell into a host escape.

## Build and isolated local run

From the repository root:

~~~bash
$ docker build --pull -t goodgames-lab -f labs/goodgames/Dockerfile labs/goodgames
$ docker network create --internal goodgames-lab
$ docker run -d --name goodgames-lab \
  --network goodgames-lab \
  --read-only \
  --tmpfs /tmp:rw,size=32m \
  --tmpfs /data:rw,uid=1000,gid=1000,mode=0750,size=32m \
  --memory 700m --cpus 2 --pids-limit 160 --cap-drop ALL \
  --security-opt no-new-privileges \
  -p 127.0.0.1:8080:5000 \
  goodgames-lab
$ docker inspect --format '{{.State.Health.Status}}' goodgames-lab
~~~

The container is not privileged and does not receive the Docker socket or host filesystem mounts. Do not publish the vulnerable service directly to the public Internet.

Browse the public portal directly at `http://127.0.0.1:8080/`; no workstation hosts entry or Docker network alias is required. The recovered administrator account page contains the internal administration link, matching the original GoodGames discovery path. Inspect the link or page source to recover `internal-administration.goodgames.trytopwn.test`, then map that hostname to the target IP for browser access (or send it as the HTTP `Host` header). The application routes the internal dashboard by that Host value.

## Health and diagnostics

~~~bash
$ curl -fsS http://127.0.0.1:8080/healthz
$ docker inspect --format '{{.State.Health.Status}}' goodgames-lab
$ docker logs --tail=100 goodgames-lab
$ bash labs/goodgames/tests/smoke.sh
~~~

The health endpoint checks Flask and SQLite. The database and per-container Flask signing key are stored under the writable `/data` tmpfs and reset when the container is recreated.

## Versioned Flag

The active Flag is stored in:

- `flags/user.txt`
- `flags/releases/0.1.0.json`
- `challenges/goodgames/GoodGames.md` (the `kind: flag` Quiz answer)

To prepare a new release, run `python3 scripts/generate_goodgames_release.py --version <version>` on the review branch. Commit the Manifest, image seed and synchronized Flag Quiz answer in the same PR. The generator updates only the `kind: flag` Quiz answer; it preserves all Question answers. PR CI verifies the committed values and never generates or pushes Flag artifacts. The main image workflow only builds and publishes the reviewed image.

## Sources and notices

- Game Warrior frontend template attribution is retained in the source HTML.
- Volt Flask/Jinja UI source is pinned to the original commit and its attribution notices are retained. The build fetches the preserved public fork at that exact commit; the build host needs outbound access to GitHub.
- Original player-path reference: [0xdf — HTB GoodGames](https://0xdf.gitlab.io/2022/02/23/htb-goodgames.html). The original chain continues from a root-in-container shell through the mounted host home directory to host root. TryToPwn intentionally excludes that container-escape stage; this reconstruction runs the SSTI as unprivileged `augustus` and ends at the Web Flag.
- Latest audit-branch independent attacker Full E2E: [run #49447397604](https://github.com/10010100111000/AttackBoxModule/actions/runs/49447397604), final audited commit `0ed3b7e858a59cf047de0ac85d222ae4d1f443a2`. It verifies the final Challenge and Writeup checks, Flag Manifest and generator idempotency, normal member/contact/comment flows, SQLi admin discovery, reading the internal-host link from the recovered admin account page, hash recovery, internal login, stored Jinja2 evaluation, command execution as `augustus`, and exact Web Flag retrieval. The final public-entry wording explicitly states that no port reconnaissance or public-site hosts mapping is required. Image size: 56,798,652 bytes.
- See `LICENSE-NOTICES.txt` for bundled asset notices.
