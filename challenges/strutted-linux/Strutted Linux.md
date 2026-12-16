---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 主机维护账户获准使用网络抓包工具，请检查这项授权的实际执行权限。
level: medium
lab: strutted
---

请从全新靶机实例的公开入口开始，独立完成取得主机账户所需的路径，再审查本地维护授权，取得目标容器的 Root Flag。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标容器内 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{n4v6s2h5k7c3p6rd}"
match: trim
hint: |
  登录 james 后检查 sudo 授权的程序及其参数。再了解 tcpdump 对抓包文件轮转后处理程序的支持，重点核对该处理程序的运行身份。
~~~
