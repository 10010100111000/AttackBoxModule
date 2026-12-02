# PG Pebbles — reconstruction and acceptance record

> The Lab uses genuine historical components and a single-container Docker layout. The original OffSec PG image and private homepage source are not available; the homepage is an explicit behavioral reconstruction. Do not describe it as an official image or an exact source replica.

## Original service surface

| Port | Service | Player-visible role |
|---|---|---|
| 21 | vsftpd | FTP enumeration |
| 22 | OpenSSH | SSH fingerprint / enumeration |
| 80 | Apache 2.4.18 + PHP 7.0 | Pebbles landing/login page |
| 3305 | Apache 2.4.18 + PHP 7.0 | Default Apache page and unlinked `/zm/` |
| 8080 | Apache 2.4.18 + PHP 7.0, proxying genuine Tomcat 9.0.30 from `127.0.0.1:18080` | Tomcat homepage and discoverable `/zm/` |
| 3306 | MySQL 5.7 | Loopback only |
| 8009 | Tomcat AJP | Loopback only |

The target retains Ubuntu 16.04 userspace, ZoneMinder `1.29.0+dfsg-1ubuntu2`, MySQL 5.7, PHP 7.0, Apache, Tomcat, vsftpd and OpenSSH. The public ZoneMinder application and vulnerable PHP source come from the original upstream package. Apache exposes `/zm/` on 80, 3305 and 8080, while the genuine Tomcat 9.0.30 homepage is reverse-proxied at the 8080 root. Port 18080 is loopback-only. The Pebbles landing page is not claimed to be original source.

## Intended player path

1. Enumerate the visible services and browse the normal pages.
2. Discover the unlinked ZoneMinder installation under `/zm/`.
3. Identify ZoneMinder 1.29.0 and the vulnerable log query parameter.
4. Exploit the genuine `limit` SQL injection to write a PHP command endpoint through MySQL `INTO OUTFILE`.
5. Obtain command execution as `www-data`.
6. Host the MySQL 5.7 UDF shared library on the attacker's HTTP service and download it into the target through the acquired command execution.
7. Use the same SQL injection with `LOAD_FILE` and `INTO DUMPFILE` to place the library in MySQL's actual `plugin_dir`.
8. Register and invoke the real MySQL UDF. MySQL runs as container UID 0 in this deliberately vulnerable target, so the UDF command runs as container root.
9. Read the original final target `/root/proof.txt`. Pebbles has one Root Flag and no invented User Flag.

## Docker and safety boundary

- One target image, one target container, one independent attacker container.
- All target services run inside the target container; no nested containers.
- MySQL listens only on container loopback. Tomcat AJP also remains loopback-only.
- No privileged container, host filesystem mount, Docker socket or host-root access.
- The UDF helper source and binary exist only in the CI attacker image. The production target image does not contain the test UDF.
- The attacker delivers the UDF through HTTP. The test must never use host-side `docker cp` to place the UDF into the target.

## Flag lifecycle

CI generates a versioned Root Flag using `scripts/generate_pebbles_release.py`. The same value is written to `labs/pebbles/flags/root.txt`, the release Manifest and the Challenge answer. The Docker build bakes the file into `/root/proof.txt` with root ownership and mode 0600. Entrypoint checks the baked file; it does not generate or inject flags.

Same-version rebuilds reuse the Manifest. A new release version produces a new Flag. No runtime randomization is used.

## Web-surface fidelity note (2026-12-03)

Independent original-machine observations show port 8080 exposing an Apache fingerprint, Tomcat homepage and `/zm/`. The prior revision bound Tomcat directly to 8080 and omitted that discovery path. The new Apache reverse-proxy restores the observable behavior while retaining the genuine Tomcat server and genuine ZoneMinder package. The port-80 Pebbles login remains an approximation because original assets are not available; do not describe it as pixel-perfect.

## Acceptance

Historical evidence:

- [Original-stack SQLi/UDF CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/44943603262)
- [Optimized image comparison](https://github.com/10010100111000/AttackBoxModule/actions/runs/44946865137)

Current unified E2E passed in [run 46185866158](https://github.com/10010100111000/AttackBoxModule/actions/runs/46185866158) on one fresh target instance. It proved:

- visible service enumeration and discovery of the real ZoneMinder page;
- SQLi-created PHP execution as `www-data`;
- direct access to `/root/proof.txt` denied to `www-data`;
- UDF downloaded from the independent attacker's HTTP server;
- SQLi file operations place the UDF in the real MySQL plugin directory;
- MySQL UDF executes as UID 0 and returns the exact generated Root Flag;
- Manifest, baked file and Challenge answer are identical.

Until that workflow passes, keep the catalog E2E status as pending. A historical helper copied into a test container is not evidence that the player can deliver the UDF.
