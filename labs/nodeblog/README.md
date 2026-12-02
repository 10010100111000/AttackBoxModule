# NodeBlog — Web-only authentic attack-chain reconstruction

**Status:** the three-Challenge / three-Flag Web-only implementation is in place. The dedicated single-instance E2E is the current acceptance gate. This is an independent reconstruction, not an official Hack The Box image. Do not deploy to the public Internet.

## Scope and source fidelity

This reproduces the observable **Web** sequence documented for the retired HTB NodeBlog machine, created by ippsec (2022):

1. Discover a simple Express blog and its login form.
2. Send structured JSON to the form endpoint; native **MongoDB** interprets an injected query operator, bypassing the account password check.
3. The signed account cookie unlocks a blog article editor and **XML upload**.
4. The real **libxml2** parser, called with `noent: true`, resolves an external entity and discloses `/opt/blog/server.js`.
5. Source reveals `node-serialize@0.0.4`, which executes an IIFE during deserialization of an untrusted `auth` cookie **before** verifying its signature (CVE-2017-5941).
6. The Web process runs as `nodeblog` and can obtain `/home/nodeblog/user.txt` through actual OS command execution.

**No** SSH, sudo, Linux root, privileged containers, or container escape. This is deliberate: the training objective is Web exploitation.

**Differences from the retired machine:** The original private application sources were not released; HTML/EJS and app glue are reconstructed from public writeups, not an asserted byte-identical copy. Original writeups show a `libxmljs` binding and MongoDB of its era; this build uses real `libxmljs2 0.37.0` libxml2 bindings and the officially packaged MongoDB 8 server. The intentional `node-serialize 0.0.4` vulnerable implementation is the actual upstream package. No fake MongoDB, XXE regex, mock file-read route, or hand-written deserializer is used.

Original references:
- https://www.hackthebox.com/machines/nodeblog
- https://0xdf.gitlab.io/2022/01/10/htb-nodeblog.html
- https://7rocky.github.io/en/htb/nodeblog/
- https://github.com/advisories/GHSA-q4v7-4rhw-9hqm

## Normal blog functionality

The original reconstruction already stored articles in real MongoDB and supported authentication, article creation and XML imports, but its visible **Edit** link returned a new-article form that posted to `POST /articles`; saving changes created another article instead of changing the selected document. This version uses the existing slug and adds `POST /articles/:slug/edit` to update the same MongoDB document while preserving its identity and access setting. It also adds real cookie-clearing `POST /logout` with a working interface. No dead links were introduced. The normal article edit and logout are tested through a logged-in user session in the existing HTTP client, separately from the XXE/deserialization assertions. The vulnerable native MongoDB operator, libxml2 XXE and upstream `node-serialize` package are unchanged.

## Build and local start

```bash
docker build -t ttp-nodeblog:local -f labs/nodeblog/Dockerfile labs/nodeblog
docker run -d --name nodeblog-local \
  --cap-drop ALL --security-opt no-new-privileges \
  --memory 1024m --cpus 1.5 --pids-limit 192 \
  -p 127.0.0.1:5000:5000 ttp-nodeblog:local
docker inspect -f '{{.State.Health.Status}}' nodeblog-local
```

The container bundles genuine `mongod`, bound to `127.0.0.1:27017` **inside the same network namespace**. Only TCP 5000 is exposed. The process and database run as UID 10001; no Docker capabilities are requested. The runtime image is Debian Bookworm-based, not Ubuntu. Build/download stages and C++ toolchain remain outside the final image.

MongoDB 8 has x86-64 CPU requirements and a nontrivial memory footprint. Actual image bytes and RSS must be measured by CI. Do not assume suitability for a VPS smaller than the tested limit. A service-start healthcheck verifies the HTTP service **and** native MongoDB ping.

## Flag and reset

CI generates three short random Flags per NodeBlog release version and writes the versioned manifest plus the matching Challenge Markdown. Re-running the same version reuses the existing manifest; a new version receives a new set. Flag 01 is seeded into a genuinely private MongoDB article. Its seed file remains in the container so a normal container restart can re-run the idempotent seed step; it is not treated as a security boundary, and the training design does not require strict anti-shortcut isolation. Flag 02 is stored in a local challenge-data file and retrieved through the real XXE parser. Flag 03 remains the service-account Web goal at /home/nodeblog/user.txt and is retrieved through the real deserialization execution path. The target image contains the three baked Flag values and their intended retrieval paths. The Web backend syncs the generated Challenge answers and performs grading. This repository CI validates the target and Challenge content; platform deployment is outside its scope.

The three Flag values are generated once per semantic version and stored in `flags/releases/<version>.json`. Re-running the generator for the same version reuses the manifest; selecting a new version creates a new set. The image contains the corresponding files and seeded article. Resetting a target instance resets MongoDB and application state but does not rotate the image's Flags.

## Independent full-chain testing

`.github/workflows/nodeblog-e2e.yml` runs on relevant PRs and main pushes. It generates a temporary PR Flag set or reuses the committed release, builds one target image on an ephemeral GitHub-hosted runner, and uses a disposable HTTP-only test client on an internal Docker network. The test client uses the upstream Python base image directly; no custom attacker image is built or published. `.github/workflows/nodeblog-dev-acceptance.yml` remains a manual-only workflow for intentionally creating and committing a new versioned Flag release. The attacker must prove *actual native MongoDB* NoSQLi, XML entity substitution, OS command execution through the vulnerable npm package, and unique per-instance Flag retrieval across two rebuilt instances.

```bash
# Launch a disposable HTTP-only test client on the same isolated network:
docker run --rm --network nodeblog-ci --user 65534:65534 \
  --mount "type=bind,src=$PWD/labs/nodeblog/tests/attack.py,dst=/tmp/attack.py,readonly" \
  -e TARGET_URL=http://nodeblog-target:5000 \
  -e EXPECTED_FLAG_01='TTP{example_flag_01}' \
  -e EXPECTED_FLAG_02='TTP{example_flag_02}' \
  -e EXPECTED_FLAG_03='TTP{example_flag_03}' \
  python:3.12-alpine python3 /tmp/attack.py
```

The dedicated E2E validates all three Challenge Flags over HTTP: NoSQL authentication bypass and protected article access; native libxml2 XXE and the local challenge-data Flag; node-serialize 0.0.4 command execution and the final Web Flag. No Docker socket or target-side exec is available to the test client. It also checks that rerunning the same version does not change the manifest or answers.

**Measured resources:** target image **165,215,162 bytes** (~157.6 MiB), memory **136.2 MiB** and **135.4 MiB** respectively during the two CI runs, ~65 PIDs. Both instances used `--cap-drop ALL` and `--security-opt no-new-privileges`; no privileged mode, extra Linux capabilities, or volume mounts.

**Delivery boundary:** only the NodeBlog target image is a deliverable. The HTTP test client is temporary CI infrastructure and is never published or included in the Lab. Worker deployment and platform judging are not part of this repository-side acceptance.
