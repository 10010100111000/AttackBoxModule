---
summary: "漏洞报告门户正在试运行，请核对报告处理与主机账户之间的访问边界。"
level: easy
lab: bountyhunter
---

一支安全团队正在试用漏洞报告门户。访客可以提交报告，由后台统一处理。请从公开报告门户开始审查正常的报告提交流程，确认这项业务是否会影响站点之外的账户安全。

**访问入口：** `http://<靶机IP>:80/`。无需先进行端口扫描。

目标是主机普通用户阶段的 Flag。

~~~quiz
title: 识别报告请求的数据格式
kind: question
prompt: |
  解码提交请求中的 `data` 参数后，得到的结构化文档格式是什么？
answer: "XML"
match: ignore-case
hint: |
  先对请求体做 URL 解码，再对 data 值进行 Base64 解码，查看其中的文档标记。
~~~

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{qq2b7vuuf66szniw}"
match: trim
hint: 观察浏览器提交的报告内容与后台处理结果之间的关系。
~~~
