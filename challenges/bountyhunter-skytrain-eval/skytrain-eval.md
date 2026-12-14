---
summary: 从靶机初始状态开始，独立完成漏洞报告入口与 development 账户访问，再审计 Skytrain 票据验证工具的 sudo 授权与输入处理。
level: medium
lab: bountyhunter
---

# Skytrain Ticket Validation

Skytrain Inc 使用一个 Python 脚本验证 Markdown 格式的内部票据。请从分配的靶机初始状态开始，自行侦察公开服务并识别漏洞报告门户，通过真实 XML 报告处理路径取得 development 账户访问权限。随后检查该账户获准运行的票据验证器，审查其对票据编号和表达式的处理方式，以及这些输入在高权限上下文中的执行结果。题面不预先提供域名、端口清单、SSH 服务信息或已有 Shell。

~~~quiz
title: Skytrain Ticket Validation
kind: flag
prompt: |
  审计 sudo 授权的 Python 票据验证器，利用其真实表达式求值行为取得 root 权限并提交 Flag。
answer: "TTP{lqrjy5uigkw5svgi}"
match: trim
hint: 不要只检查票据编号的格式；继续追踪验证器如何计算票据总额。
~~~
