---
category: Web Security
tags:
  - Command Injection
summary: "首页之外，值班人员还有查看网站状态的需求。"
level: easy
lab: shocker
---

# 网站服务

这台服务器的首页很简单。为了方便日常值班，维护人员还保留了一项查看服务器状态的功能。

访问入口为 `http://<靶机IP>/`。

~~~quiz
title: 发现维护脚本
kind: question
prompt: |
  负责返回系统运行时间的脚本文件名是什么？请包含文件扩展名。
answer: "user.sh"
match: trim
hint: |
  题目要求文件名和扩展名，不含目录或查询字符串。
~~~

~~~quiz
title: 确认执行身份
kind: question
prompt: |
  确认后台脚本的执行上下文后，实际运行该脚本的 Linux 用户名是什么？
answer: "shelly"
match: trim
hint: |
  区分 Web 页面中的名称与系统实际报告的进程执行身份。
~~~

~~~quiz
title: 最终提交 · 普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{g3fqu7mopyf6k3fl}"
match: trim
hint: |
  提交用户的完整 Flag，不要只填运行脚本的账户名。
~~~
