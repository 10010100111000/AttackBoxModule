---
category: Web Security
tags:
  - SQLi
  - SSTI
summary: 游戏门户的排行榜热闹非凡，后台却还保留着不该被玩家掌握的另一套规则。
level: intermediate
lab: goodgames
---

GoodGames 提供游戏资讯、社区和会员功能，同时使用另一套界面管理内部账户。公开会员业务与管理系统并存，请从正常的游戏门户开始了解它们。

**访问方式：** 启动靶机后，通过 HTTP 5000 访问 Web 服务。当前 Lab 的前台与后台按 Host 名区分，请将以下两项映射到靶机 IP：

```text
<靶机IP> goodgames.htb internal-administration.goodgames.htb
```

在浏览器打开 `http://goodgames.htb:5000/`。上述域名仅用于本地虚拟主机访问，无需公网 DNS。此题仅考察 Web 攻击目标，不包含 Linux Root 提权。

```quiz
title: 获取 Web 服务账户 /home/augustus/user.txt 中的 Flag
kind: flag
prompt: |
  目标 Flag 位于 GoodGames 的 Web 服务账户 augustus 家目录 /home/augustus/user.txt 中。请通过应用取得文件内容，并提交完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
```
