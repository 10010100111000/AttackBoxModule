---
category: Web Security
tags:
  - Info Disclosure
  - CMS
summary: 一座研发门户表面平静，真正的秘密却藏在尚未公开的站点里。
level: intermediate
lab: devvortex
---

Devvortex 对外提供技术门户与内容管理服务。面向访客的主页和内部使用的开发站点位于同一 HTTP 服务后面，但展示的内容并不相同。

**访问方式：** 启动靶机后，通过 HTTP 80 访问目标。该 Lab 当前真实使用 `devvortex.htb` 和 `dev.devvortex.htb` 两个虚拟主机。请在攻击机的 `/etc/hosts` 中加入：

```text
<靶机IP> devvortex.htb dev.devvortex.htb
```

然后打开 `http://devvortex.htb/`。这两个名称只用于本地靶机解析，不需要公网 DNS。

```quiz
title: 获取 Web 服务账户 /home/www-data/user.txt 中的 Flag
kind: flag
prompt: |
  目标 Flag 位于 Web 服务账户 www-data 的 /home/www-data/user.txt 中。请通过目标 Web 服务取得文件内容，并提交完整 Flag。本 Challenge 不要求 SSH 登录或系统提权。
answer: "TTP{ijxgfqrlht3dvvgu}"
match: trim
```
