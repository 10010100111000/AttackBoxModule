---
category: Linux Privilege Escalation
tags:
  - File Upload
  - Path Traversal
  - Credential Reuse
  - SSH
  - Sudo
summary: 一台图片托管服务器即将交接，维护账户的权限记录需要重新核对。
level: medium
lab: strutted
---

运维团队接手一台旧服务器时，发现维护账户的授权记录并不完整。检查图片托管应用的文件处理方式、主机账户凭据与本地维护权限，确认普通账户能否影响系统级维护操作。

~~~quiz
title: Tomcat 服务账户 Flag
kind: flag
prompt: |
  提交 Tomcat 服务账户可读取的完整 Web Flag。
answer: "TTP{h4n7k2m5q6r3s4vw}"
match: trim
hint: |
  从图片上传服务开始，检查应用服务端处理文件时的执行身份。
~~~

~~~quiz
title: james 用户 Flag
kind: flag
prompt: |
  提交 james 用户主目录中保存的完整 User Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
hint: |
  检查 Tomcat 的账户配置，确认其中的凭据是否被主机登录账户复用。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标容器内 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{n4v6s2h5k7c3p6rd}"
match: trim
hint: |
  登录 james 后检查 sudo 授权的程序及其参数。再了解 tcpdump 对抓包文件轮转后处理程序的支持，重点核对该处理程序的运行身份。
~~~
