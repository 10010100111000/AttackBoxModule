---
category: Web Security
tags:
  - CMS
summary: 一座研发门户安静地迎接访客，却没人能保证每道入口都通向同一个世界。
level: intermediate
lab: devvortex
---

Devvortex 对外提供技术门户。看似普通的页面背后，还有一套支撑站点运营的内容管理系统。

**访问方式：** 启动靶机后，通过 HTTP 80 访问站点。当前环境的公开入口使用 `devvortex.htb`，请先在攻击机的 `/etc/hosts` 中添加：

```text
<靶机IP> devvortex.htb
```

然后打开 `http://devvortex.htb/`。若调查中发现其他虚拟主机名称，可自行添加到 hosts；无需公网 DNS。

```quiz
title: 获取 Devvortex 站点服务端的 Flag
kind: flag
prompt: |
  取得 Devvortex 站点服务端持有的 Flag，并提交完整内容。本题不要求 Linux 提权。
answer: "TTP{ijxgfqrlht3dvvgu}"
match: trim
```
