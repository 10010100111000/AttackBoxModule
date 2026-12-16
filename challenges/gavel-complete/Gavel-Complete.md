---
category: Linux Privilege Escalation
tags:
  - Unix Socket
  - Linux Groups
  - PHP Configuration
  - Privilege Escalation
summary: 竞拍维护工具通过本地 Unix Socket 请求特权守护进程处理 YAML 提交，请审查其配置文件信任边界。
level: hard
lab: gavel
---

# Gavel — Complete

Gavel 使用本地维护工具处理拍卖提交。请从靶机初始状态开始，检查 Web 规则执行、普通用户权限及维护守护进程之间的信任关系，完成四个阶段并取得 Root Flag。

**访问入口：** `http://<靶机 IP>:80/`。Apache 只有一个 HTTP 虚拟主机，直接通过目标 IP 访问即可，无需配置 hosts 或额外域名。

~~~quiz
title: 定位本地守护进程接口
kind: question
prompt: |
  gavel-util 通过哪个 Unix Domain Socket 与 gaveld 通信？
answer: "/var/run/gaveld.sock"
match: trim
hint: |
  检查 daemon/gavel-util.c 中创建并连接 Unix Socket 的路径。
~~~

~~~quiz
title: 识别 PHP 配置覆盖变量
kind: question
prompt: |
  gavel-util 从环境变量中读取哪个名称，并将其传递给 gaveld 作为 PHP 配置文件路径？
answer: "RULE_PATH"
match: trim
hint: |
  检查 gavel-util 发送给守护进程的 JSON 环境字段，以及 gaveld 读取该字段的位置。
~~~

~~~quiz
title: 确认被覆盖的 PHP 配置项
kind: question
prompt: |
  要清空 PHP 禁用函数列表，替代配置文件中应设置哪个 PHP 配置项？
answer: "disable_functions"
match: trim
hint: |
  对比默认 sandbox 配置与自定义 RULE_PATH 文件，找出控制禁用函数列表的配置项。
~~~

~~~quiz
title: 获取库存审计记录的 Flag
kind: flag
prompt: |
  提交竞拍库存审计记录中的完整 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  从靶机初始状态开始，先完成库存审计目标。
~~~

~~~quiz
title: 获取竞拍应用服务的 Flag
kind: flag
prompt: |
  提交竞拍网站运行账户持有的完整 Flag。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: |
  检查拍卖规则的动态执行方式，取得 Web 服务账户的 Flag。
~~~

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交竞拍系统普通用户账户持有的完整 Flag。
answer: "TTP{gavelcusr2m4p7xy}"
match: trim
hint: |
  通过本地账户切换进入 auctioneer，并读取其家目录中的 Flag。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交竞拍主机 Root 账户持有的完整 Flag。
answer: "TTP{gaveldroot2m4p7x}"
match: trim
hint: |
  以 auctioneer 身份分析 gavel-util 与 gaveld 的本地协议，重点检查 RULE_PATH 如何影响守护进程启动 PHP 时加载的配置文件。
~~~
