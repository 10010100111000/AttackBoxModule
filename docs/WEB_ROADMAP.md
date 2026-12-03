# Web 开发路线 — 已整合

请从 [**Web 靶机全套设计与开发计划：滚动开发路线与知识缺口**](WEB_LAB_DESIGN.md#滚动开发路线与知识缺口) 阅读。旧版静态“17 台机器”快照不得代替最新状态。

当前机器、后续需求与候选的唯一可更新来源：[web-curriculum.json](../catalog/web-curriculum.json)。


## HTB Delivery — full-chain E2E passed; PR #203 ready for final repository checks (2026-12-04)

- **Lab:** `labs/delivery/`; one Linux target image and one target instance.
- **Reference:** HTB Delivery. Public landing/HelpDesk and Mattermost services; local SMTP-to-osTicket integration reconstructs the observed ticket-alias email trust boundary.
- **Challenges:** Email Identity (Web Security), SSH Foothold (Linux Fundamentals), Root Access (Linux Privilege Escalation). The standalone Web Flag / Email Identity Challenge is a TryToPwn teaching extension; original HTB objectives are User and Root. The latter two cumulatively reuse earlier Flag answers.
- **Implementation:** genuine osTicket source pinned to upstream commit `f1e9e88a1d159ce0e9531c4984aa5ac7257e3820`, Mattermost Team Edition 5.30.0, MariaDB, Postfix, Nginx/PHP-FPM and OpenSSH. Exact original osTicket patch version is not known from the source evidence.
- **Verified:** one-target build/health, public entry points, dynamic Postfix recipient map, real SMTP-to-osTicket verification email, Mattermost registration and open-team membership, Web Flag, SSH User Flag, offline bcrypt recovery, real `su` Root Flag, and ticket/account persistence after container restart.
- **Evidence:** [final PR-head E2E run](https://github.com/10010100111000/AttackBoxModule/actions/runs/47203155375), commit `09507aa99b8ba35e32cf1aa059d8cebab45ca376`. Immutable release, generated Challenge writeups, full player-side Web→User→Root chain, negative auth cases and restart persistence all pass.
- **Resources:** optimized image `849,055,778` bytes (~809.7 MiB), runtime `198.4 MiB / 67 PIDs` under 2 vCPU / 2 GiB CI limit.
- **Remaining:** repository-wide PR checks and final merge; no GHCR publication or Worker deployment is included.
