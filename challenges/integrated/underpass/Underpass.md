---
summary: 枚举 UDP/SNMP，调查真实的 RADIUS 管理系统，通过 SSH 和 Mosh 完成提权。
level: easy
lab: underpass
---

# Underpass

TCP 扫描只展示部分服务。请调查目标的 UDP 服务、真实 RADIUS 运维管理界面和本地账户权限。同一靶机包含两枚独立提交的 Flag，不要求顺序解锁。

~~~quiz
title: SSH User Flag
kind: flag
prompt: |
  从目标的网络服务与真实 RADIUS 用户管理数据中寻找线索，登录 Linux 普通用户，提交其 User Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 检查 SNMP 的系统信息，以及 RADIUS 数据中密码摘要的存储方式。
~~~

~~~quiz
title: Mosh Root Flag
kind: flag
prompt: |
  检查普通用户的 sudo 授权，使用真实的 Mosh UDP 终端会话取得 root 权限并提交 Root Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: sudo -l 与 UDP 60000–61000 的关系值得调查。
~~~
