# Web 开发路线 — 已整合

请从 [**Web 靶机全套设计与开发计划：滚动开发路线与知识缺口**](WEB_LAB_DESIGN.md#滚动开发路线与知识缺口) 阅读。旧版静态“17 台机器”快照不得代替最新状态。

当前机器、后续需求与候选的唯一可更新来源：[web-curriculum.json](../catalog/web-curriculum.json)。


## HTB Delivery — implementation and player E2E verified; image optimization pending (2026-12-04)

- **Lab:** `labs/delivery/`; one Linux target image and one target instance.
- **Reference:** HTB Delivery. Public landing/HelpDesk and Mattermost services; local SMTP-to-osTicket integration reconstructs the observed ticket-alias email trust boundary.
- **Challenges:** Email Identity (Web Security), SSH Foothold (Linux Fundamentals), Root Access (Linux Privilege Escalation). The latter two cumulatively reuse earlier Flag answers.
- **Implementation:** genuine osTicket source pinned to upstream commit `f1e9e88a1d159ce0e9531c4984aa5ac7257e3820`, Mattermost Team Edition 5.30.0, MariaDB, Postfix, Nginx/PHP-FPM and OpenSSH. Exact original osTicket patch version is not known from the source evidence.
- **Verified:** one-target build/health, public entry points, dynamic Postfix recipient map, real SMTP-to-osTicket verification email, Mattermost registration and open-team membership, Web Flag, SSH User Flag, offline bcrypt recovery, real `su` Root Flag, and ticket/account persistence after container restart.
- **Evidence:** [Delivery E2E run](https://github.com/10010100111000/AttackBoxModule/actions/runs/47196300734), commit `9db1dd421bb605d04b5f183043de1059ff093027`. This evidence predates the final documentation/Flag-generator changes and will be refreshed on the final PR head.
- **Remaining engineering gate:** image size was `1,410,430,894` bytes (~1.41 GB); diagnose layer footprint and reduce unnecessary runtime content without removing genuine application features. Do not merge until the optimized final image passes the same complete E2E and restart test.
- **No Worker deployment or platform changes** are included.
