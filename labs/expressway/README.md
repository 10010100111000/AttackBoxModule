# HTB Expressway — TryToPwn reconstruction

**Status:** merged into `main` via PR #245 (commit `47023e4871c2f9b4bb713b260dbc11b70b565ae4`); independent player-path E2E, service smoke and writeup consistency passed. GHCR latest and immutable image tags are published. This is a Linux network-services target, not a Web application. Do not invent a website or add a mock HTTP service.

## Source and fidelity

- Official machine: https://www.hackthebox.com/machines/expressway
- Primary technical walkthrough: https://0xdf.gitlab.io/2026/03/07/htb-expressway.html
- Expressway is a retired HTB Linux machine. This is an authorized educational reconstruction, not an official HTB image.
- Public observations: Debian 14-family host, Linux kernel 6.16.7+deb14-amd64, OpenSSH 10.0p2 Debian-8, UDP/500 IKEv1, UDP/69 TFTP.
- The IKE service accepts IKEv1 Aggressive Mode using a PSK and exposes the peer identity and an offline-verifiable PSK hash.
- The recovered PSK is reused as the Linux `ike` account password for OpenSSH.
- A readable TFTP file named `ciscortr.cfg` contains a Cisco IOS router configuration. TFTP is an additional service-enumeration path, not a separate Flag stage.
- Two real sudo binaries are present in the source machine: `/usr/bin/sudo` 1.9.13p3 and `/usr/local/bin/sudo` 1.9.17.
- The source-backed root paths are CVE-2025-32462 (host option policy evaluation) and CVE-2025-32463 (chroot/NSS loading). Both paths lead to the same Root Flag. The sudoers policy preserves the source Host_Alias definitions `SERVERS` and `PROD`, the `ike SERVERS, !PROD = NOPASSWD:ALL` rule, and the redundant explicit `offramp.expressway.trytopwn.test` rule.
- A Squid installation is present but not running; its historical access log contains the `offramp.expressway.trytopwn.test` host clue used by the host-based sudo path.

## Runtime services

| Service | Exposure | Implementation |
|---|---|---|
| OpenSSH | TCP/22 | Debian Trixie OpenSSH 10.0p1-7+deb13u4; only the `ike` account is allowed (source observed 10.0p2 Debian-8) |
| IKEv1/IPsec | UDP/500 | Real strongSwan 6.0.1-6+deb13u7 responder configured for Aggressive Mode, XAUTH and DPD; NAT-T on UDP/4500 is enabled as a reconstruction detail, not confirmed by the original UDP scan |
| TFTP | UDP/69 | Real `tftpd-hpa` 5.2+20240610-3 serving the Cisco configuration file |
| Squid | Not listening | Real Squid 6.13-2+deb13u4 installed but disabled; historical access log retained as a discovery artifact |

The target does not need to establish an IPsec tunnel for the original foothold: the IKE Aggressive Mode exchange is sufficient to recover the PSK hash, and the same credential authenticates to SSH. The strongSwan responder is a documented reconstruction choice. strongSwan disables IKEv1 Aggressive Mode with PSK by default, so this isolated Lab explicitly enables its documented unsafe compatibility option; never reuse this setting on a production VPN. The public evidence reviewed here establishes the IKE protocol behavior and XAUTH/DPD vendor IDs, not the exact original IKE daemon implementation. The Cisco file is a compact reconstruction of the public `ciscortr.cfg` excerpt; the upstream writeup redacts the enable, local-user, console and VTY passwords, so those values remain masked rather than guessed.

## Intended learning path

1. Enumerate UDP services instead of assuming a TCP-only target. Identify IKE on UDP/500.
2. Compare IKEv1 Main Mode and Aggressive Mode; identify the exposed peer identity and capture the PSK hash.
3. Recover the PSK offline and verify the credential reuse against the real OpenSSH service.
4. Read the User Flag as the real `ike` Linux account.
5. Explore the TFTP service and retrieve the Cisco router configuration as an additional service-enumeration exercise.
6. Enumerate the two separate sudo binaries and distinguish their exact versions.
7. Use the host-option authorization flaw (CVE-2025-32462): the `ike` account has a passwordless rule only for `offramp.expressway.trytopwn.test`, not the current `expressway.trytopwn.test` host. Supplying the discovered remote hostname with `sudo -h` makes the vulnerable sudo evaluate the other host's rule while executing locally. Alternatively, use the chroot/NSS flaw (CVE-2025-32463). Both are alternative paths to the same Root Flag.

## Version and reconstruction boundaries

- Both sudo versions are built from the upstream sudo-project source at immutable Git commit IDs. `/usr/bin/sudo` 1.9.13p3 is vulnerable to CVE-2025-32462 but predates the vulnerable chroot handling in CVE-2025-32463; `/usr/local/bin/sudo` 1.9.17 is vulnerable to both. Do not replace either with the current Debian sudo package or a patched version.
- The source machine's two sudo installations are preserved as separate binaries with independent plugin trees: `/usr/libexec/sudo` for 1.9.13p3 and `/usr/local/libexec/sudo` for 1.9.17. Both intentionally read the same `/etc/sudoers` policy. Both builds must use `--sysconfdir=/etc`; allowing the `/usr/local` prefix to redirect the second binary to `/usr/local/etc/sudoers` makes it ignore the intended host rules and breaks the real attack path.
- The container base is Debian 13 Trixie. The original host was Debian 14-family and reported OpenSSH 10.0p2 Debian-8; this reconstruction uses the Trixie `openssh-server` package 1:10.0p1-7+deb13u4. SSH is only the credential-reuse foothold, not a vulnerability target. The source host's exact kernel is not reproduced; neither sudo CVE depends on that kernel version.
- The IKE responder uses a pinned Debian strongSwan package. The responder must produce a real IKEv1 Aggressive Mode exchange that can be captured by `ike-scan`; a fake UDP response or precomputed hash is not acceptable.
- TFTP is a real daemon. The Cisco configuration is a static service artifact and does not create a new attack path or Flag.
- Squid is not started. Its log is retained as a historical host-discovery artifact, consistent with the original machine's inactive proxy service.
- Container root is not host root. Do not add Docker socket access, privileged mode, host mounts, or container-escape mechanics.

## Flags

The immutable release manifest is `flags/releases/0.1.0.json` and contains only two Flags:

- User: `/home/ike/user.txt`, owned by root:ike and readable by the `ike` account.
- Root: `/root/root.txt`, readable only by container root.

Both sudo root paths must retrieve the same Root Flag. Do not create an additional Flag for TFTP, the PSK hash, or the alternate sudo path.

## Build and local smoke check

All hostnames used by this reconstruction belong to TryToPwn's reserved `trytopwn.test` namespace: the target is `expressway.trytopwn.test`, and the discovered sudo policy alias is `offramp.expressway.trytopwn.test`. Players can connect to IKE, TFTP and SSH directly by target IP; no attacker-side hosts mapping is required for the intended path. The target's `expressway.trytopwn.test` name is part of its local identity. The `offramp` name is a host-policy clue discovered from the Squid log and passed to `sudo -h`; it is not a second network service and must not be mapped to another target.

```sh
python3 labs/expressway/scripts/generate_release.py --version 0.1.0 --check
docker build -t ttp-expressway:local -f labs/expressway/Dockerfile labs/expressway
docker run -d --name expressway --hostname expressway.trytopwn.test --cap-add=NET_ADMIN ttp-expressway:local
docker inspect --format '{{.State.Health.Status}}' expressway
```

The player and target must share a private training network. The target requires only the `NET_ADMIN` capability inside its isolated container network namespace so strongSwan can install IPsec kernel policies; it does not use `--privileged`, host networking, host mounts or host-level network administration. Do not publish UDP/500, UDP/4500, UDP/69 or TCP/22 directly to the public Internet.

## Challenges and writeups

The Lab uses one image and two independent focused Challenges. Both begin from the initial IKE network entry; the Root Challenge does not require another Challenge's completion state:

| Challenge | Category | Tags | Flag scope |
|---|---|---|---|
| `expressway-user` — Expressway VPN Access | Linux Fundamentals | Password Cracking, Credential Reuse, SSH | User Flag |
| `expressway-root` — Expressway Root Access | Linux Privilege Escalation | Sudo | User + Root Flags; independently repeats the IKE/SSH foothold from the target IP |

The two Challenges share this Lab and one target image. The User Challenge starts from the initial network entry and submits the User Flag. The Root Challenge starts from the same fresh network entry, independently repeats the IKE/SSH foothold, and cumulatively submits both the User Flag and Root Flag.

## Verification evidence

The following checks passed on the final integration branch after PR #245. Its Docker target, attack scripts, fixed Flag files and Challenge content are byte-for-byte identical to the merged PR tree; only CI branch filters and release/catalog documentation differ:

- [Service smoke acceptance](https://github.com/10010100111000/AttackBoxModule/actions/runs/47683502552): image build, container health, both exact sudo versions and setuid installation, fixed Flag file permissions, IKE UDP reachability and TFTP transfer.
- [Independent player-path validation](https://github.com/10010100111000/AttackBoxModule/actions/runs/47683010661): real IKEv1 Aggressive Mode capture, Hashcat offline recovery, SSH credential reuse, User Flag read, TFTP retrieval, both sudo binaries exploiting CVE-2025-32462, and the sudo 1.9.17 CVE-2025-32463 NSS/chroot path. Both Root paths read the same Root Flag; sudo 1.9.13p3 is used as the negative control for CVE-2025-32463.
- [Writeup consistency](https://github.com/10010100111000/AttackBoxModule/actions/runs/47683010617): stage extraction tests and generated Challenge writeup consistency passed.

PR #245 is merged. The post-merge branch verification used commit `968cec257aec782fe5bbeb22b14231fa5762d06a`; the merged PR tree and that verified tree have identical executable Lab and Challenge files. GHCR images: `ghcr.io/10010100111000/attackbox-labs:expressway-latest` and `ghcr.io/10010100111000/attackbox-labs:expressway-sha-b788d5e199ea`. Both point to digest `sha256:09b3849a386dc69864d973c654ebaf643ea6ce65f3df285aab8ac07d81b2f9be`. [Latest main-branch image publication](https://github.com/10010100111000/AttackBoxModule/actions/runs/47683502460) succeeded. Worker deployment is outside this repository task.
