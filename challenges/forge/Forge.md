---
category: Linux Privilege Escalation
summary: "Forge 的公开业务、内部文件服务与主机维护程序共享同一台主机，请检查它们之间的信任边界。"
level: medium
lab: forge
tags:
  - SSRF
  - FTP
  - SSH
  - Sudo
---

Forge Gallery 提供图片上传和远程导入功能，同时依赖内部文件服务及主机维护程序。请从目标开始完成安全评估，调查业务服务之间的信任关系，并验证主机维护功能是否遵守预期的权限边界。

~~~quiz
title: 内部公告中的业务标记
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 关注公开业务如何访问本机限制的内部资源。
~~~

~~~quiz
title: 文件服务中的业务标记
kind: flag
prompt: |
  提交内部文件服务中保存的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 检查内部导入功能支持的协议，以及它能够读取的文件范围。
~~~

~~~quiz
title: 主机普通用户的标记
kind: flag
prompt: |
  提交主机普通用户持有的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 检查文件服务中的备份资料是否包含可用于主机身份验证的材料。
~~~

~~~quiz
title: root 用户的标记
kind: flag
prompt: |
  提交目标系统 root 用户持有的完整 Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 检查普通用户获准调用的维护程序，以及它在异常情况下的调试行为。
~~~
