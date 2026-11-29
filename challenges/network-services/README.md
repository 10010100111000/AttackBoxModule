# 网络协议与企业服务

> 已有可运行挑战：Union 的 Hidden Credentials，复用 labs/union，考察 MariaDB FILE / LOAD_FILE、配置凭据发现、凭据复用与 OpenSSH 登录。

规划重点：SMTP、FTP、SMB、SNMP、数据库、消息队列及跨服务凭据。

## 题目准入

每道题须有明确的首次可见入口、**主要技术关口**、后续转折、可复现性和独立的学习价值；不因为凑数量而重复同一利用方式。

实际工程放在 `labs/<challenge-slug>/`；学员题面放在本专题的 `<challenge-slug>/`。Union 的 SQLi、SSH 与 HTTP Header 题目共用一个目标镜像，分别维护独立答案。README.md 用于专题索引，不会作为挑战导入。
