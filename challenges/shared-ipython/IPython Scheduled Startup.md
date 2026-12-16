---
category: Linux Privilege Escalation
tags:
  - Cron
  - SSH
summary: 一项定期执行的脚本审阅任务，会在另一个账户的上下文中启动交互式工具。
level: medium
lab: shared
---

Shared Market 的公开商店依赖一项定期执行的脚本审阅任务。请从全新靶机实例开始，独立完成主机账户访问，再检查定期任务的执行方式、工作目录和程序启动行为，确认普通账户是否能够影响另一个账户的执行上下文。

**初始访问入口：** `https://shared.trytopwn.test/`。先将 `shared.trytopwn.test` 映射到靶机 IP。购物车结算按钮会进入独立的 `checkout.shared.trytopwn.test`；请从正常结算流程发现该主机名后再映射，不要预先添加尚未发现的主机名。

本题不依赖 Checkout Cookie Injection Challenge 的会话、Flag 或已取得的主机权限。请从公开商店重新完成结算数据调查、凭据恢复和 SSH 登录，再完成 IPython 阶段；目标止于 dan_smith 的 User Flag，不要求 Root 提权。

~~~quiz
title: 获取 dan_smith 用户的 User Flag
kind: flag
prompt: |
  通过定期 IPython 任务取得 dan_smith 用户的执行上下文，并提交其主目录中保存的完整 User Flag。
hint: |
  从正常结算请求中的 custom_cart Cookie 入手，恢复 james_mason 的主机凭据并通过 SSH 登录。随后观察定期任务以哪个账户启动 IPython、从哪个目录运行，以及启动时会加载哪些 profile 内容。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~
