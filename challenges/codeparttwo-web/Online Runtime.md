---
category: Web Security
tags:
  - Sandbox Escape
summary: "CodePartTwo 为开发者提供在线 JavaScript 工作区。平台团队希望有人独立评估运行环境的安全边界。"
level: easy
lab: codeparttwo
---

# Online Runtime

CodePartTwo 提供了一个在线 JavaScript 工作区。用户可以注册账户、运行代码片段，并在个人工作区保存和管理代码。

**访问入口：** `http://<靶机IP>:8000/`。

运营团队希望你从公开站点开始检查这项服务。请调查可访问的功能和运行环境，寻找能够证明问题的线索，并提交相应的证明。

~~~quiz
title: 获取 CodePartTwo 在线执行服务的 Flag
kind: flag
prompt: |
  提交运行 CodePartTwo 在线 JavaScript 代码的服务账户所持有的完整 Flag。
answer: "TTP{cxcqrb24cfk4jikh}"
match: trim
~~~
