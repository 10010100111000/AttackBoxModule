---
category: Linux Privilege Escalation
tags:
  - LaTeX Injection
  - File Read
  - Credential Reuse
  - SSH
  - Cron
  - Gnuplot
summary: 数学系的公开网站、开发站点和统计服务共用一台 Linux 主机。请检查从 Web 服务到系统维护任务的权限边界。
level: easy
lab: topology
---

Miskatonic University 的数学系正在整理一台旧服务器。公开公式工具、开发站点和统计页面仍在运行，但维护记录并不能说明它们是否正确隔离。请从公开入口开始，逐步核对 Web 服务、主机账户与后台维护任务的权限关系。

**初始 hosts 映射：** 将靶机 IP 映射到 `topology.ttp` 和 `latex.topology.ttp`。其余站点名称需要自行发现。

**访问入口：** `http://topology.ttp:80/`。

~~~quiz
title: 开发站点 Web Flag
kind: flag
prompt: |
  通过开发站点的访问控制后，提交验证记录中的完整 Web Flag。
answer: "TTP{w3b7k2m5q6r4t2vd}"
match: trim
hint: |
  从公式渲染服务入手，检查它如何处理用户提供的数学表达式，以及服务端能够读取的文件。
~~~

~~~quiz
title: vdaisley 用户 Flag
kind: flag
prompt: |
  取得 vdaisley 的 SSH 访问权限后，提交其主目录中的完整 User Flag。
answer: "TTP{u5r2m7c4d6p3t7ab}"
match: trim
hint: |
  核对开发站点的认证资料，并检查同一组凭据是否被其他服务重复使用。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{r4o7t2p5n6c3v7xd}"
match: trim
hint: |
  登录普通账户后，检查系统定时任务如何处理统计服务的绘图文件，以及这些文件所在目录的访问权限。
~~~
