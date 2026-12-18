---
category: Web Security
tags:
  - Sandbox Escape
summary: "面向开发者的在线代码服务允许访客在浏览器中运行并保存 JavaScript 片段，运行环境的隔离边界值得检查。"
level: easy
lab: codeparttwo
---

CodePartTwo 提供了一个在线 JavaScript 工作区。用户可以注册账户、运行代码片段，并在个人工作区保存和管理代码。

运营团队希望你从公开站点开始检查这项服务。请评估在线执行服务的安全边界，确认运行环境是否暴露超出预期的权限，并取得该服务运行账户所持有的 Flag。

**访问入口：** `http://<靶机IP>:8000/`

~~~quiz
title: 在线执行服务使用的 JavaScript 引擎版本
kind: question
prompt: |
  站点公开提供的源码包中，JavaScript 执行服务使用的 js2py 版本号是什么？
answer: "0.74"
match: trim
hint: |
  下载站点提供的源码包，查看其中的 Python 依赖清单。
~~~

~~~quiz
title: 获取 CodePartTwo 在线执行服务的 Flag
kind: flag
prompt: |
  提交运行 CodePartTwo 在线 JavaScript 代码的服务账户所持有的完整 Flag。
answer: "TTP{cxcqrb24cfk4jikh}"
match: trim
hint: |
  观察代码执行接口对 JavaScript 对象的处理边界，确认运行环境是否能够访问预期之外的执行能力。
~~~
