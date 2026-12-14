---
category: Linux Privilege Escalation
tags:
  - Cron
  - SSH
summary: 一项定期执行的脚本审阅任务，会在另一个账户的上下文中启动交互式工具。
level: medium
lab: shared
---

Shared 是一家提供商品浏览、购物车和测试结算功能的在线商店。请从靶机初始状态开始，自行侦察公开商店和结算业务，检查购物车数据在结算过程中如何被处理，并调查应用配置与主机账户之间的关系。取得普通 Linux 用户访问权限后，继续检查定期运行的脚本审阅任务、工作目录和所调用程序的启动行为，确认普通账户是否能够影响另一个账户的执行上下文。题面不预先提供域名、端口清单、SSH 服务信息或已有会话。

从平台分配的靶机 IP 开始自行侦察公开服务与业务入口。检查 HTTP/HTTPS 响应和页面导航，只有在实际发现需要主机名访问的服务后才配置本地解析。

~~~quiz
title: 获取结算系统的 Flag
kind: flag
prompt: |
  检查商店的正常结算流程，提交从结算数据中取得的完整 Web Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~

~~~quiz
title: 获取定期任务账户的 Flag
kind: flag
prompt: |
  审计定期任务及其执行上下文，提交该任务所使用账户持有的完整 User Flag。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~
