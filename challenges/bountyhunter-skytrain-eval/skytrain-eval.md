---
summary: 从全新靶机实例开始，独立完成报告门户的 XML 处理审查、凭据恢复和 SSH 登录，再审计 Skytrain 票据验证工具的 sudo 授权与输入处理。
level: medium
lab: bountyhunter
---

# 场景

**访问入口：** `http://<靶机IP>:80/`。从全新实例的公开报告门户开始，不需要预先配置 hosts。

Skytrain Inc 使用一个 Python 脚本验证 Markdown 格式的内部票据。development 账户被允许通过 sudo 运行这个指定脚本，以便协助 QA 检查票据。

请从公开报告门户开始，不依赖其他 Challenge 的会话或已取得的主机权限。检查验证器对票据编号和表达式的处理方式，以及这些输入在高权限上下文中的执行结果。

# 任务

先通过报告门户建立 development SSH 访问，再利用票据验证器的真实输入处理缺陷取得 root 权限，并提交 Root Flag。

~~~quiz
title: Skytrain Ticket Validation
kind: flag
prompt: |
  审计 sudo 授权的 Python 票据验证器，利用其真实表达式求值行为取得 root 权限并提交 Flag。
answer: "TTP{bountyhunter_root_default}"
match: trim
hint: 不要只检查票据编号的格式；继续追踪验证器如何计算票据总额。
~~~
