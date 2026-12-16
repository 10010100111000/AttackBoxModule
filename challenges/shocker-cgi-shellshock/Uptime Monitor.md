---
category: Web Security
tags:
  - Shellshock
  - Command Injection
summary: 检查公开网站及其后台维护功能的执行边界。
level: easy
lab: shocker
---

目标是一台提供简单网站的 Linux 服务器。除了公开页面，站点还保留着供维护人员检查系统状态的功能。

请从公开网站开始，检查后台状态脚本是否会受到不可信 HTTP 请求的影响。本题只考察 CGI Web 执行阶段：取得 shelly 的 CGI 执行上下文并读取该账户可访问的 Flag 后结束，不要求 SSH 登录或 Root 提权。

**访问入口：** `http://<靶机 IP>/`（HTTP/80，直接访问 IP，无需 hosts 映射）。

~~~quiz
title: 发现维护脚本
kind: question
prompt: |
  负责返回系统运行时间的脚本文件名是什么？请包含文件扩展名。
answer: "user.sh"
match: trim
hint: |
  首页没有列出维护入口；观察 Web 服务器中未链接的资源及正常响应内容。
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
title: 获取 CGI 阶段的 Flag
kind: flag
prompt: |
  通过 CGI 请求取得命令执行能力后，提交 shelly 服务账户能够读取的完整 Flag。
answer: "TTP{g3fqu7mopyf6k3fl}"
match: trim
hint: |
  确认 CGI 脚本后，检查 Apache 传入 CGI 环境的 HTTP 请求头，以及 Bash 如何处理这些请求头中的值；取得执行能力后再检查当前身份可读取的文件。
~~~
