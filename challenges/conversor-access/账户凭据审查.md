---
category: Linux Fundamentals
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
summary: Conversor 的报告业务涉及应用账户与主机账户，请评估不同身份之间的凭据边界。
level: medium
lab: conversor
---

Conversor 用于整理网络扫描报告。请从目标初始状态开始，自行完成必要的侦察与利用，最终取得主机上的普通用户访问权限。

~~~quiz
title: 应用运行账户的访问标记
kind: flag
prompt: |
  请提交报告转换服务运行账户能够读取的完整 Flag。
answer: "TTP{8ed9639b8ffe90ce}"
match: trim
hint: |
  从报告转换流程的文件处理边界入手，确认应用运行账户能够访问的资源。
~~~

~~~quiz
title: 账户密码摘要算法
kind: question
prompt: |
  应用账户记录中的密码摘要使用哪种算法？
answer: "MD5"
match: trim
hint: |
  检查账户记录中的摘要格式，并与常见密码摘要算法进行比对。
~~~

~~~quiz
title: 主机普通用户的访问标记
kind: flag
prompt: |
  请提交目标主机普通用户个人目录中保存的完整 Flag。
answer: "TTP{92280af41d90110f}"
match: trim
hint: |
  将应用侧发现的凭据与主机身份验证边界进行核对，确认是否存在跨服务使用的情况。
~~~
