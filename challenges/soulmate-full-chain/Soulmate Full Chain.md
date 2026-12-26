---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - File Upload
  - Credential Reuse
  - SSH
summary: 一次社区平台安全复核需要覆盖业务访问、服务身份与主机权限之间的边界。
level: medium
lab: soulmate
---

# 社区平台安全审计

Soulmate 社区平台近期出现异常访问记录。请从目标初始状态开始，独立调查业务应用与主机服务之间的信任边界，最终取得目标容器内的 root 权限。

**初始访问入口：** `http://<靶机 IP>:80/`

~~~quiz
title: 文件门户管理区标记
kind: flag
prompt: |
  完成文件管理业务的安全审查，提交管理区中保存的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: |
  观察文件门户普通访问与管理操作的认证差异，比较服务器对会话和身份信息的验证方式。
~~~

~~~quiz
title: 社区应用执行标记
kind: flag
prompt: |
  检查文件管理功能对社区应用的影响，并提交社区应用中保存的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: |
  检查文件管理功能的可写范围与社区站点实际读取的资源之间的关系，确认上传内容如何影响站点响应。
~~~

~~~quiz
title: 服务身份资料标记
kind: flag
prompt: |
  提交在主机服务运行资料中发现的完整凭据 Flag。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: |
  检查主机服务的启动配置和文件权限，留意其中保存的认证信息及其使用范围。
~~~

~~~quiz
title: 主机普通账户访问标记
kind: flag
prompt: |
  取得主机普通账户访问权限后，提交该账户的完整 Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: |
  比较发现的服务认证信息与主机账户认证方式，确认是否存在跨服务复用。
~~~

~~~quiz
title: 主机最高权限标记
kind: flag
prompt: |
  取得目标容器内 root 权限后，提交完整 Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: |
  检查本地服务在认证完成前如何处理连接请求，并确认该服务实际运行的身份与权限范围。
~~~
