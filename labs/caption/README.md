# Caption

- Source: HTB Caption, Hard / Linux, released 2024-09-14.
- Primary reference: https://0xdf.gitlab.io/2025/01/25/htb-caption.html
- Intended scope: one Linux Docker target; public services 22/tcp, 80/tcp and 8080/tcp. Copyparty, Varnish, Flask and Thrift are loopback-only.
- Hostname: `caption.ttp`; add the target IP to the player's hosts file.

## Source-first findings

| Layer | Pinned source | License | Use |
|---|---|---|---|
| GitBucket | 4.41.0 | Apache-2.0 | Public Git repository interface; disable default root:root account |
| Varnish Cache | 6.6.2 | BSD-2-Clause | Shared HTTP cache |
| HAProxy | 2.0.3 | GPL-2.0-or-later | Reverse proxy and path ACL |
| Copyparty | 1.8.1 | MIT | Real internal file service; CVE-2023-37474 fixed in 1.8.2 |
| Apache Thrift Go | 0.17.0 | Apache-2.0 | Real loopback LogService |
| Start Bootstrap Modern Business | pinned commit in Dockerfile | MIT | Local front-end template base only |

The original Caption Portal and Go LogService source repositories have not been located in public source search. These two application layers are reconstructed from the public write-up and observable behavior; they are not represented as original HTB source. The portal must use a locally vendored template and local assets, not runtime CDN resources.

## Learning path

1. Git history exposes a portal operator credential.
2. A shared Varnish response reflects an unkeyed forwarding header; the admin review browser visits the poisoned response.
3. H2C Upgrade tunneling reaches the protected Logs and Download routes through the proxy/backend boundary.
4. The portal's internal fetch reaches Copyparty 1.8.1; its encoded absolute-path traversal exposes the operator SSH key.
5. SSH port forwarding reaches a real Apache Thrift LogService. The Go service's log parser constructs a shell command using a log field.

The public write-up documents a target-side browser callback but does not establish the original trigger implementation. Any reconstructed review queue must be clearly documented as a TTP teaching addition.

## Patched-state constraints

- GitBucket repositories remain publicly readable.
- GitBucket's default root:root login must not be available.
- Both ordinary and double-slash protected routes must be denied by HAProxy.
- The intended H2C Upgrade tunnel remains available.
- Copyparty runs as margo, not root.
- Thrift listens only on 127.0.0.1:9090 and runs as root inside the target container.
- No host mount, Docker socket, privileged mode or container escape.

## Validation state

This Lab is in progress. Do not mark it validated or published until the Docker image, normal business paths, service bindings, flag initialization, Challenge answers and CI smoke checks all pass. The complete exploit chain remains manual acceptance, not a default PR gate.
