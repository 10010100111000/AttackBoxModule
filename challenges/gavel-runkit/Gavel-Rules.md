---
category: Web Security
tags:
  - PHP
  - RCE
  - Runkit
  - Business Logic
summary: 竞拍管理页面允许拍卖管理员维护出价规则，请检查规则保存与执行之间的信任边界。
level: medium
lab: gavel
---

# Gavel — Auction Rules

Gavel 的拍卖管理员可以调整竞拍规则。请从靶机初始状态开始，检查管理功能如何保存规则，以及普通出价请求如何触发规则执行，取得库存审计记录和竞拍应用服务账户的 Flag。

**访问入口：** `http://<靶机 IP>:80/`。Apache 只有一个 HTTP 虚拟主机，直接通过目标 IP 访问即可，无需配置 hosts 或额外域名。

~~~quiz
title: 定位规则执行函数
kind: question
prompt: |
  竞拍程序使用哪个 Runkit 函数，将数据库中的规则动态定义为 PHP 函数？
answer: "runkit_function_add"
match: trim
hint: |
  检查 includes/bid_handler.php，寻找把数据库字段传入动态函数创建 API 的位置。
~~~

~~~quiz
title: 触发竞拍规则
kind: question
prompt: |
  玩家提交出价时，哪个 PHP 端点会读取并执行当前拍卖规则？
answer: "/includes/bid_handler.php"
match: trim
hint: |
  从正常出价表单追踪请求，找到服务端处理 bid 的脚本，并确认规则检查发生在出价事务之前。
~~~

~~~quiz
title: 确认 Web 执行身份
kind: question
prompt: |
  Apache/PHP 处理竞拍请求时，规则代码以哪个 Linux 用户身份执行？
answer: "www-data"
match: ignore-case
hint: |
  在规则中执行无害的身份查询，并结合 Apache 的运行账户确认执行上下文。
~~~

~~~quiz
title: 获取库存审计记录的 Flag
kind: flag
prompt: |
  提交竞拍库存审计记录中的完整 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  从靶机初始状态开始，先通过库存查询取得审计记录。
~~~

~~~quiz
title: 获取竞拍应用服务的 Flag
kind: flag
prompt: |
  提交竞拍网站运行账户持有的完整 Flag。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: |
  取得 auctioneer 管理权限后，修改拍卖规则并触发一次真实出价；确认规则代码的执行身份，再读取该身份可访问的 Flag。
~~~
