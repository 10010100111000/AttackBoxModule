---
category: Linux Privilege Escalation
tags:
  - SSH
summary: 本地服务的认证处理与运行身份可能影响主机的最高权限边界。
level: medium
lab: soulmate
---

# 系统服务权限审查

Soulmate 主机上的本地服务需要进行一次安全复核。请从靶机初始状态开始，独立调查业务入口、主机账户与本地服务之间的权限边界，最终取得目标容器内的 root 权限。

~~~quiz
title: 文件门户管理区标记
kind: flag
prompt: |
  取得文件门户管理区访问能力后，提交其中保存的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: |
  观察文件门户普通访问与管理操作的认证差异，比较服务器对会话和身份信息的验证方式。
~~~

~~~quiz
title: 社区应用执行标记
kind: flag
prompt: |
  通过文件管理功能影响社区应用的运行后，提交应用中保存的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: |
  比较文件门户中的可写资源与社区站点实际读取的内容，确认上传文件如何进入应用的处理流程。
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
