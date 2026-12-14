---
summary: "漏洞报告门户正在试运行，请核对报告处理与主机账户之间的访问边界。"
level: easy
lab: bountyhunter
---

一支安全团队正在试用漏洞报告门户。访客可以提交报告，由后台统一处理。请从一次正常报告提交开始审查，确认这项业务是否会影响站点之外的账户安全。

**访问入口：** `http://<靶机IP>:80/`。实验环境使用单一 HTTP 虚拟主机，不需要预先配置 hosts。

目标是主机普通用户阶段的 Flag。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{bountyhunter_user_default}"
match: trim
hint: 观察浏览器提交的报告内容与后台处理结果之间的关系。
~~~
