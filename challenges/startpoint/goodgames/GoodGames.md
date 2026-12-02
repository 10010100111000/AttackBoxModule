---
category: Web Security
tags:
  - Web Application
summary: 在这里，游戏输赢只是表面；真正的秘密属于掌控规则的人。
level: intermediate
lab: goodgames
---

GoodGames 提供游戏资讯、社区和会员功能，同时使用另一套界面管理内部账户。公开会员业务与管理系统并存，请从正常的游戏门户开始了解它们。

**访问方式：** 启动靶机后，通过 HTTP 5000 访问 Web 服务。站点使用 `goodgames.htb` 作为公开入口，请先将其映射到靶机 IP：

```text
<靶机IP> goodgames.htb
```

在浏览器打开 `http://goodgames.htb:5000/`。调查过程中如发现其他虚拟主机，可自行添加 hosts 记录。这些域名只用于本地访问，无需公网 DNS；本题不包含 Linux Root 提权。

```quiz
title: 获取 GoodGames 管理系统的 Flag
kind: flag
prompt: |
  从 GoodGames 的站点业务入手，取得其管理系统相关服务中的 Flag 并提交完整内容。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
```
