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

利用备份中发现的账户信息访问目标的 FTP 服务（TCP 21），读取 FTP 路径 `/deployment/transfer-audit.txt`，提交其中 **Reference** 字段的值，即 **FTP Flag**。其他服务的 Flag 不计入本题。

**判题范围：** 只提交上述指定位置的 Flag。它与同一靶机中的其他 Flag 分开判定，阶段之间不要求连续完成。

~~~quiz
title: Credential Discovery Flag
kind: flag
prompt: |
  利用备份中发现的账户信息访问目标的 FTP 服务（TCP 21），读取 FTP 路径 `/deployment/transfer-audit.txt`，提交其中 **Reference** 字段的值，即 **FTP Flag**。其他服务的 Flag 不计入本题。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: 留意数据库内 bcrypt 摘要与系统服务登录之间的关系；FTP 并不允许每个 Web 账户登录。
~~~
