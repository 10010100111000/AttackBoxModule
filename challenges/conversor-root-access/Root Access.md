---
category: Linux Privilege Escalation
tags:
  - XSLT Injection
  - Cron
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
summary: Conversor 用于将网络扫描结果整理为报告，请评估这套业务在主机上的安全边界。
level: easy
lab: conversor
---

Conversor 用于将网络扫描结果整理为报告。请从目标初始状态开始，自行发现可访问的攻击面并完成安全评估，最终取得目标系统 root 权限。

~~~quiz
title: XSLT 转换器的供应商
kind: question
prompt: |
  报告转换功能实际使用的 XSLT 处理器供应商名称是什么？
answer: "libxslt"
match: trim
hint: |
  从转换结果或处理器公开的系统属性中核对实现信息。
~~~

~~~quiz
title: 应用运行账户的访问标记
kind: flag
prompt: |
  请提交报告转换服务运行账户能够读取的完整 Flag。
answer: "TTP{8ed9639b8ffe90ce}"
match: trim
hint: |
  检查报告转换流程的文件处理边界，并确认服务进程能够访问的资源。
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

~~~quiz
title: 系统维护程序的版本
kind: question
prompt: |
  当前账户获准以 root 身份执行的系统维护程序，其版本号是多少？
answer: "3.7"
match: trim
hint: |
  先确认当前账户获准执行的维护程序，再核对对应工具的版本信息。
~~~

~~~quiz
title: root 用户的访问标记
kind: flag
prompt: |
  请提交目标系统 root 用户个人目录中保存的完整 Flag。
answer: "TTP{46896c3fa0e8f3bb}"
match: trim
hint: |
  检查系统维护程序处理运行中解释器进程时，对进程环境变量的信任边界。
~~~
