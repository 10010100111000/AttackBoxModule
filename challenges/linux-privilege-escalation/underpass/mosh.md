---
summary: 真实 sudo mosh-server 授权与加密 UDP 终端中的 Linux 权限提升。
level: easy
lab: underpass
---

# Underpass — Mosh 提权

~~~quiz
title: Root Flag
kind: flag
prompt: |
  在已获得的 svcMosh 会话中审计 sudo 权限，通过真实 mosh-server 和 mosh-client 会话取得 root Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: SSH 用于登录，Mosh 通过独立 UDP 会话建立终端。
~~~
