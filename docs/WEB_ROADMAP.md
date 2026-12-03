# Web 开发路线 — 已整合

请从 [**Web 靶机全套设计与开发计划：滚动开发路线与知识缺口**](WEB_LAB_DESIGN.md#滚动开发路线与知识缺口) 阅读。旧版静态“17 台机器”快照不得代替最新状态。

当前机器、后续需求与候选的唯一可更新来源：[web-curriculum.json](../catalog/web-curriculum.json)。


## HTB Delivery — in progress (2026-12-04)

- **Lab:** `labs/delivery/`; one Linux target image and one target instance.
- **Reference:** HTB Delivery. Public landing/HelpDesk and Mattermost services; local SMTP-to-osTicket integration reconstructs the observed ticket-alias email trust boundary.
- **Planned Challenges:** Email Identity (Web Security), SSH Foothold (Linux Fundamentals), Root Access (Linux Privilege Escalation). The later Challenges cumulatively reuse earlier Flag answers.
- **Implementation:** real osTicket 1.14.1 candidate, Mattermost Team Edition 5.30.0, MariaDB, Postfix, Nginx/PHP-FPM and OpenSSH. Exact original osTicket patch version is not known from the source evidence.
- **Current gate:** Postfix dynamic recipient validation and real mail-to-ticket delivery. Earlier CI built and started the image but failed when Mattermost's verification email was rejected as an unknown local recipient.
- **Acceptance:** one-target business checks, genuine SMTP and osTicket pipe delivery, real Mattermost email verification and channel access, SSH foothold, offline bcrypt recovery, real `su` Root stage, restart persistence and Manifest/Challenge synchronization.
- **Status:** implementation in progress; do not count as completed or E2E-verified until the final branch commit has green evidence for all open stages.
