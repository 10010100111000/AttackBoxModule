---
summary: 从支持门户的管理员报告审查流程入手，进一步调查系统报告功能与本地权限边界。
level: medium
lab: htb-headless
---

# Headless

## 场景

Headless 网站仍显示建设中页面，但支持团队已经开放联系表单。后台会自动审查被标记的请求，并提供一项仅供内部人员使用的系统状态报告功能。

请从公开页面和正常业务流程开始，调查请求头如何进入管理员审查页面，以及后台报告功能如何处理用户输入。

## 任务

1. 利用管理员报告审查流程取得 Web 服务账户的执行能力，提交 User Flag。
2. 从该账户继续审计系统检查工具，利用其权限边界问题取得 root 权限，提交 Root Flag。

~~~quiz
title: User Flag
kind: flag
prompt: |
  从支持表单开始，调查管理员浏览器对报告内容的处理方式，继续检查系统报告功能并取得 User Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 关注请求头在报告页面中的输出上下文，以及管理员浏览器访问内部页面时携带的会话。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  从 Web 服务账户继续检查 sudo 授权的系统检查工具，取得 root 权限并提交 Root Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 检查脚本执行外部文件时使用的是绝对路径还是相对路径，以及当前工作目录是否可写。
~~~
