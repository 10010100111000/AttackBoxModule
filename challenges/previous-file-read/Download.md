---
category: Web Security
tags:
  - Path Traversal
summary: "开发者需要查阅项目文档所附的资料。"
level: medium
lab: previous
---

# 文档资料

PreviousJS 是一个 JavaScript 框架。首页向访客介绍项目，开发者登录后可以查阅文档、下载配套示例。

访问入口为 `http://previous.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 示例下载服务
kind: flag
prompt: |
  提交示例下载服务的标记文件内容。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
~~~
