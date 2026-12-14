# Caption

- Source: HTB Caption, Hard / Linux, released 2024-09-14.
- Primary reference: https://0xdf.gitlab.io/2025/01/25/htb-caption.html
- Intended scope: one Linux Docker target; public services 22/tcp, 80/tcp and 8080/tcp. Copyparty, Varnish, Flask and Thrift are loopback-only.
- Hostname: `caption.ttp`; add the target IP to the player's hosts file.

## Source-first findings

| Layer | Pinned source | License | Use |
|---|---|---|---|
| GitBucket | 4.40.0 | Apache-2.0 | GitBucket with original `root:root` default credentials and two private repositories |
| Varnish Cache | 6.6.2 | BSD-2-Clause | Shared HTTP cache with a 120-second `/firewalls` object |
| HAProxy | 2.0.3 | GPL-2.0-or-later | Reverse proxy, protected paths and H2C Upgrade forwarding |
| Copyparty | 1.8.1 | MIT | Real affected file service for CVE-2023-37474; fixed in 1.8.2 |
| Apache Thrift Go | 0.17.0 | Apache-2.0 | Real loopback LogService |
| Start Bootstrap SB Admin | 7.0.7, pinned commit in Dockerfile | MIT | Locally served layout/CSS base; no runtime CDN dependencies |

The original Caption Portal and Go Logservice application repositories were not published as complete source. The public GitBucket repositories expose configuration and the Thrift IDL/server source; the Flask portal's business routes and ordinary records are reconstructed from the public write-up. Reconstructed application code is not represented as original HTB source.

## Learning path

1. Log in to GitBucket with its original `root:root` default credentials and inspect the two private repositories.
2. Recover Margo's portal password from the first Caption-Portal commit.
3. Poison the shared 120-second Varnish `/firewalls` response through the unkeyed `X-Forwarded-Host` header; the internal admin browser visits the same URL and exposes its JWT.
4. Use H2C Upgrade tunneling through HAProxy to reach the protected Logs and Download routes.
5. Use the server-side download feature to reach Copyparty 1.8.1; CVE-2023-37474 exposes Margo's ECDSA private key.
6. SSH as Margo, forward loopback TCP/9090, and exploit the root-owned Apache Thrift log parser to create a root-owned SUID Bash copy. The Root Challenge repeats this complete path from the public portal; it does not require the player to complete another Challenge first.

The internal admin browser is a TTP reconstruction of the original target-side admin visit. Web and Proxy are additional TTP checkpoint Flags stored in the portal audit record and SSH audit log; they are not original HTB flags. User and Root are the normal Linux account boundaries.

## Runtime topology

- One Ubuntu 22.04 Docker image with separate build stages for HAProxy, Varnish and Go Thrift.
- Player-facing ports: SSH 22, Portal 80 and GitBucket 8080.
- Varnish 6081/6082, Flask 8000, Copyparty 3923 and Thrift 9090 bind to loopback only.
- GitBucket keeps the original default `root:root` credentials. The two seeded repositories are private and require those credentials.
- Each container instance generates its own Portal JWT signing key, administrator password, Varnish secret and Margo SSH key at first startup. These values are not baked into the shared image and remain stable only within that instance's writable container layer. Persist the instance's writable state if restart/recreation continuity is required.
- The Margo portal password remains the intentionally recoverable value in the first GitBucket history commit, matching the learning path; it is not an administrator credential.
- Copyparty runs as Margo with a read-only `/home/margo/logs` volume.
- Thrift runs as root and listens only on 127.0.0.1:9090.
- No host mount, Docker socket, privileged mode, nested virtualization or container escape.

## Local build

From the repository root:

    docker build --pull -t ttp-caption:local -f labs/caption/Dockerfile labs/caption
    docker run --rm -d --name caption \
      --add-host=caption.ttp:127.0.0.1 \
      -p 127.0.0.1:22:22 -p 127.0.0.1:80:80 -p 127.0.0.1:8080:8080 \
      ttp-caption:local

For a local browser test, add `127.0.0.1 caption.ttp` to the host's hosts file. When deployed remotely, add the target's reachable IP and `caption.ttp` to the player's hosts file. The internal `--add-host` entry is required for the target's own administrator browser.

Run the in-container normal-business and proxy checks with:

    docker exec caption /opt/caption/scripts/smoke-test.sh

## Independent desktop browser review

`.github/workflows/caption-frontend-review.yml` builds the same target image and runs a separate Chromium client at a 1440×1000 desktop viewport. It covers portal login, operator and supervisor navigation, firewall/router filtering, support-ticket creation and persistence, role boundaries, GitBucket login and both private repository pages. It uses synthetic support data and does not execute vulnerability payloads or read Flag values.

Final run [#47789104378](https://github.com/10010100111000/AttackBoxModule/actions/runs/47789104378) passed all 79 checks. Screenshots and the check report were uploaded; login, operator/supervisor dashboards, firewall inventory and the support-ticket detail screenshots were inspected.

The Varnish 6.6.2 build now downloads from the release archive path and verifies the published SHA-256 before compiling. This keeps the real pinned Varnish version; it does not replace the cache component.

## Validation state

**Validated on `lab/htb-caption`**

The dedicated Caption Lab Acceptance workflow passed on commit `262811e5eead0b5dcc7dec38570fe04b7ca42326`:

- [Full CI run #47694247574](https://github.com/10010100111000/AttackBoxModule/actions/runs/47700382224)
- Independent player-path E2E recovered the GitBucket history credential, executed shared-cache poisoning in the administrator's real Chromium browser, used H2C to reach protected routes, recovered Margo's SSH key through Copyparty CVE-2023-37474, and completed the SSH-to-Thrift-to-root chain.
- All four versioned Flags (Web, Proxy, User and Root) matched the release manifest.
- Two independent containers had distinct Margo SSH keys, Portal JWT secrets and administrator passwords; the same instance retained those credentials across a restart.
- Normal business, proxy boundaries, player-facing port exposure and restart recovery passed.
- Cross-instance isolation CI starts two independent containers and asserts distinct Margo SSH public keys, Portal JWT secrets and administrator passwords.
- The test client used only the published HTTP, GitBucket and SSH entry points; no `docker exec` or target filesystem access was used to retrieve Flags.

Measured CI footprint: image 2,245,553,287 bytes; steady-state memory 376.3 MiB; 335 PIDs.

This branch has not yet been merged into `main` or published to GHCR. The original-source and reconstruction boundaries above remain applicable.
