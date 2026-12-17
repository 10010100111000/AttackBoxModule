---
category: Web Security
tags:
  - SSRF
  - Command Injection
summary: 一项回调排查工具可以将请求转发到指定地址。请检查其访问边界与异常登录处理流程。
level: easy
lab: sau
---

# 回调转发审查

运维团队使用 HTTP 请求收集服务排查系统回调。近期，监控系统出现异常登录记录。请调查请求转发与登录处理之间的安全边界，并取得应用运行账户的访问权限。

**访问入口：** `http://<靶机IP>:55555/`

~~~quiz
title: 应用运行账户的访问标记
kind: flag
prompt: |
  取得应用运行账户的命令执行权限后，提交其主目录中保存的完整 Flag。
answer: "TTP{o3st4smc3ylmg5la}"
match: trim
hint: |
  检查请求收集服务如何配置转发目标，再对照内部监控应用的登录失败处理，关注用户输入在服务端如何被使用。
~~~
