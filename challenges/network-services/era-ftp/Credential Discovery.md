---
summary: 从真实 SQLite 口令摘要与 FTP 服务入手，调查凭据复用及部署记录。
level: medium
lab: era
---

# Credential Discovery

## 实验访问

使用实验环境分配的目标 IP，在攻击盒子 `/etc/hosts` 中添加 `<目标IP> era.test file.era.test`。访问 Web 入口 `http://era.test/` 和文件平台 `http://file.era.test/`；FTP 位于同一目标的 TCP 21 端口。这是仅供实验使用的域名，不需要查询公网 DNS。

## 场景

ERA 的 FTP 服务不允许匿名访问；开发团队曾把服务账户信息保存在应用数据库里。

## 任务

分析公开备份中的账户信息，通过真实 FTP 服务找到迁移审计文件并提交 FTP Flag。

~~~quiz
title: Credential Discovery Flag
kind: flag
prompt: |
  分析公开备份中的账户信息，通过真实 FTP 服务找到迁移审计文件并提交 FTP Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: 留意数据库内 bcrypt 摘要与系统服务登录之间的关系；FTP 并不允许每个 Web 账户登录。
~~~
