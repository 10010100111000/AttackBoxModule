# Cap — IDOR / FTP PCAP / Python cap_setuid (test lab)

> Retired HTB Cap reconstruction. CI must pass before release. This is not an official HTB image.

## Player discovery path

1. Recon identifies FTP/21, SSH/22 and HTTP/80. The web application is a security dashboard showing the logged-in service user Nathan.
2. Browse Security Snapshot. It performs a real five-second `tcpdump` capture and redirects to `/data/<id>`, with a corresponding `/download/<id>` PCAP endpoint.
3. The numeric capture ID is an IDOR. `/download/0` is accessible without authentication or ownership checks and exposes a seeded capture from another user's session.
4. The seeded PCAP is generated during Docker build by capturing a real `USER nathan` / `PASS ...` exchange against a local vsftpd server. It is not a Scapy-crafted or hand-written packet file. Extract the cleartext FTP password and reuse it on the actual FTP/SSH services.
5. As Nathan, inspect Linux file capabilities. `/usr/bin/python3.8` has `cap_setuid,cap_net_bind_service+eip`; Python `os.setuid(0)` provides a real root UID and access to `/root/root.txt`.

## Normal monitoring business functionality

The reconstructed Flask Web app already used genuine `ifconfig`, `netstat`, `tcpdump` and downloadable PCAP files, but its dashboard claimed “Security Events: 1”, “Failed Login Attempts: 0” and “Active Sessions: 1” through constants with no backing data. The dashboard now reports actual live-capture counts, packets in the latest PCAP and network-interface count, and lists up to eight real recent captures with working View and Download links. It shows a meaningful empty state before a new capture is recorded. The historical build-time `0.pcap` belongs to another capture session and is deliberately not listed as part of the current user's recent monitoring history. The **original unauthenticated `/data/<id>` and `/download/<id>` IDOR routes and real FTP credential PCAP remain unchanged**, preserving the intended discovery and exploitation path. The existing network-only E2E checks the empty state, live capture, dynamic listing, lack of direct seeded-ID disclosure, and the original User/Root stages.

## Web surface and exploration

The public application is intentionally a compact monitoring dashboard. The source-backed navigation is Dashboard, Security Snapshot, IP Config and Network Status; the top-right Nathan menu is a visual mockup with no account-management actions, matching public observations. There is no evidence for separate About, Blog or account pages, so this reconstruction does not invent unrelated sections.

| Entry | Expected behavior |
|---|---|
| Dashboard | Live counts from local capture files, latest PCAP packet count, interface count and recent capture links |
| Security Snapshot | Runs a real five-second tcpdump capture and redirects to its capture report |
| IP Config | Displays actual interface configuration from the system |
| Network Status | Displays actual connection state from netstat |
| Capture report | Shows a real summary for the selected PCAP |
| Download PCAP | Serves the selected PCAP file |

The recurring healthcheck verifies the dashboard, visible navigation, IP Config, Network Status, capture report, PCAP download route and shared stylesheet without starting a new capture. The independent E2E verifies that the Security Snapshot action creates a live capture and updates the dashboard. A small responsive layout keeps the sidebar navigation usable on narrow screens.

## Original source and reconstruction notes

- Original writeup and observed route behavior: https://0xdf.gitlab.io/2021/10/02/htb-cap.html ; https://ch3sh.github.io/hackthebox/HTB-Cap/ ; IppSec video: https://www.youtube.com/watch?v=O_z6o2xuvlw
- Official retired machine: https://www.hackthebox.com/machines/cap
- Original Flask `app.py` is not publicly released. This lab independently reconstructs the observed routes and behavior; it does not claim to contain HTB's original application source. The seed PCAP is captured from a real vsftpd login session during the build, and live `/capture` requests invoke real tcpdump.
- Runtime uses Alpine + Python 3.8, vsftpd, OpenSSH, tcpdump and Gunicorn. The original machine used Ubuntu 20.04, vsftpd 3.0.3 and OpenSSH 8.2. The web behavior and Python capability path are preserved; package fingerprints may differ.

## Build

```bash
docker build -f labs/cap/Dockerfile -t ttp-cap:dev labs/cap
docker run --rm -d --name cap --network none ttp-cap:dev
docker inspect -f '{{.State.Health.Status}}' cap
```

Dedicated single-instance E2E uses a separate non-root attacker container and verifies the complete path over real network interfaces: unauthenticated PCAP IDOR, credentials parsed from the actual FTP control stream, FTP retrieval of the exact per-instance User Flag, SSH password reuse, the real Python file capability and exact Root Flag retrieval after os.setuid(0). It also checks the live five-second tcpdump capture. The CI generates one random User/Root Flag pair for its one target instance; it does not start a second target instance. The versioned release workflow remains the source of stable Challenge answer values.

Resource target: **<= 120 MiB image, <= 128 MiB memory, <= 128 PIDs**. CI reports measured values; these are targets, not estimates. The Python file capability is essential; do not apply `no-new-privileges` or remove `CAP_SETUID` from the target's capability bounding set. The container does not require `--privileged` or host networking.

The trytopwn Challenges are `Packet Drop` (Web IDOR/PCAP/FTP, 1 Flag) and `Setuid Surprise` (full chain, User + Root Flags). Versioned Flags are generated by `scripts/generate_cap_release.py` and `.github/workflows/cap-release.yml`; the same release version reuses its Manifest, while a new version generates new values. The generated target files and Challenge answers are committed together. For private production instances, inject `CAP_STATIC_USER_FLAG`, `CAP_STATIC_ROOT_FLAG`, and `CAP_REQUIRE_PRIVATE_FLAGS=1` rather than relying on repository demo values.
