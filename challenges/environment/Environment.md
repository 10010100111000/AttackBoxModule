---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - File Upload
  - SSH
  - Sudo
summary: 环境保护组织的会员平台连接着一台 Linux 主机。请检查公开业务与主机权限之间的安全边界。
level: medium
lab: environment
---

一个环境保护倡议组织运营着公开网站和会员服务。网站及其相关主机服务需要接受一次完整的安全评估。请从平台提供的目标开始，独立完成安全评估，最终取得目标系统的 root 权限。


~~~quiz
title: 公开应用的访问标记
kind: flag
prompt: |
  提交公开应用阶段取得的完整 Web Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 比较登录请求与页面响应在不同请求条件下的差异，确认应用是否始终执行相同的身份验证流程；再检查资料维护功能对上传内容的处理方式。
~~~

~~~quiz
title: 普通系统用户的访问标记
kind: flag
prompt: |
  提交目标主机普通用户的完整 User Flag。
answer: "TTP{m5q2x7v7k4p6r3az}"
match: trim
hint: 从当前 Web 执行上下文出发，检查其能够读取的用户资料与凭据材料，确认是否能恢复普通系统账户的认证信息。
~~~

~~~quiz
title: root 用户的系统访问标记
kind: flag
prompt: |
  取得目标主机 root 权限后，提交完整 Root Flag。
answer: "TTP{p4x7m2q7v5k3r6az}"
match: trim
hint: 检查当前账户的 sudo 授权及其对执行环境的处理方式，留意高权限程序启动时会继承哪些环境设置。
~~~
