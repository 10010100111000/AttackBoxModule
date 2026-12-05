---
category: Web Security
tags:
  - Sandbox Escape
summary: "CodePartTwo 声称，用户提交的脚本只能在受限运行环境中执行。现在，需要有人验证这份承诺是否成立。"
lab: codeparttwo
---

# Online Runtime

CodePartTwo 提供了一个在线 JavaScript 工作区。访客可以浏览公开页面、注册账户，并直接在编辑器中运行代码片段，无需在本地安装开发环境。

运营团队希望你评估代码执行服务的安全性。请验证提交的代码实际能够获得什么访问权限，并交回服务进程持有的证明。

~~~quiz
title: 获取 CodePartTwo 在线执行服务的 Flag
kind: flag
prompt: |
  提交运行 CodePartTwo 在线 JavaScript 代码的服务账户所持有的完整 Flag。
answer: "TTP{cxcqrb24cfk4jikh}"
match: trim
~~~
