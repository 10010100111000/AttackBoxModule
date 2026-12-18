---
category: Web Security
tags:
  - XXE
summary: 漏洞报告门户会处理访客提交的结构化报告。请检查报告内容的解析过程，以及处理结果是否暴露了不应公开的信息。
level: easy
lab: bountyhunter
---

Bounty Hunters 邀请外部研究人员试用新的漏洞报告门户。研究人员可以提交安全报告，团队会在后台处理报告内容。

请从公开报告页面开始，检查提交内容的处理方式，并确认应用配置中的敏感信息是否会通过报告处理结果暴露。

**访问入口：** `http://<靶机IP>/`

~~~quiz
title: 应用配置中的密码值
kind: question
prompt: |
  目标应用的 PHP 配置中，`$dbpassword` 项保存的值是什么？
answer: "m19RoAU0hP41A1sTsq6K"
match: trim
hint: |
  对比正常报告与包含特殊 XML 引用的报告处理结果，观察解析器是否会读取报告内容以外的资源，以及响应中返回了什么。
~~~
