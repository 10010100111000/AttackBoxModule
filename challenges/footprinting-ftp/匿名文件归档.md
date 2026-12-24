---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 识别 FTP 服务，枚举匿名可读归档，并验证匿名写入边界。
tags:
  - FTP
  - Service Enumeration
---
# 公共文件归档

Northstar 保留了一台用于交换发布资料的 FTP 服务器。迁移复核要求确认服务端实现，并检查未认证访客能够访问哪些公共文件。

识别 FTP 服务与欢迎 Banner，使用匿名账户枚举公共目录并下载公开的维护记录。随后尝试向公共目录上传文件，确认匿名访客的写入请求是否会被服务端拒绝。

~~~quiz
title: FTP 服务实现
kind: question
prompt: Nmap 服务识别结果显示 FTP 服务使用哪个服务端实现？
answer: "vsftpd"
hint: 结合端口 21 的服务版本探测结果确认。
match: trim
~~~

~~~quiz
title: FTP 欢迎 Banner
kind: question
prompt: 建立 FTP 连接后，服务器返回的欢迎 Banner 是什么？
answer: "Northstar FTP Service"
hint: 观察客户端连接后服务器主动返回的 220 响应。
match: trim
~~~

~~~quiz
title: 匿名登录账户
kind: question
prompt: 哪个标准账户名称可以在不提供个人凭据的情况下访问公共 FTP 目录？
answer: "anonymous"
hint: 检查 FTP 服务允许的匿名登录方式。
match: trim
~~~

~~~quiz
title: 匿名写入边界
kind: question
prompt: 匿名访客是否可以向 FTP 公共目录上传文件？
answer: "NO"
hint: 尝试使用 STOR 上传一个新文件，并观察服务端的 FTP 状态响应。
match: trim
~~~

~~~quiz
title: 公共归档标记
kind: flag
prompt: 提交你从匿名 FTP 公共目录下载的维护记录中取得的完整标记值。
answer: "TTP{footprinting_ftp_4a91c2}"
hint: 枚举 /public/ 目录并下载其中的 quarterly-report.txt。
match: trim
~~~
