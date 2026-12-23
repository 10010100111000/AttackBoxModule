---
category: Linux Fundamentals
tags:
  - LaTeX Injection
  - Credential Reuse
  - SSH
summary: 数学系的开发站点与主机维护账户由同一团队管理。请核对两套认证边界是否真正独立。
level: easy
lab: topology
---

一台用于维护数学系网站的 Linux 主机即将交接。现有资料只提供了公开主页和公式渲染工具，你需要自行检查站点之间的关系，找到能够验证主机账户身份的凭据。

**初始 hosts 映射：** 将靶机 IP 映射到 `topology.ttp` 和 `latex.topology.ttp`。

**访问入口：** `http://topology.ttp:80/`。

~~~quiz
title: vdaisley 用户 Flag
kind: flag
prompt: |
  使用从站点交接资料中恢复的凭据登录 SSH，提交 vdaisley 主目录中的完整 User Flag。
answer: "TTP{u5r2m7c4d6p3t7ab}"
match: trim
hint: |
  公式渲染服务可以接触到服务器文件。检查开发站点的认证配置，并确认恢复的凭据是否只用于 HTTP。
~~~
