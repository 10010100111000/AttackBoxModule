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

Forge Gallery 提供图片上传和远程导入功能，同时依赖内部文件服务及主机维护程序。请从目标开始完成安全评估，调查业务服务之间的信任关系，并验证主机维护功能是否遵守预期的权限边界，最终取得目标系统的 root 权限。

~~~quiz
title: 内部公告中的业务标记
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{eeeeeeeeeeeeeeee}"
match: trim
hint: 比较公开 URL 导入请求与服务器跟随重定向后实际访问的资源，留意内部门户的访问限制。
~~~

~~~quiz
title: 文件服务中的业务标记
kind: flag
prompt: |
  提交内部文件服务中保存的完整 Flag。
answer: "TTP{ffffffffffffffff}"
match: trim
hint: 查看内部公告中的服务迁移信息，再检查管理端导入功能对不同文件传输协议的处理。
~~~

~~~quiz
title: 主机普通用户的标记
kind: flag
prompt: |
  提交主机普通用户持有的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 检查文件服务可访问的备份目录，判断其中是否保存了可用于 SSH 身份验证的材料。
~~~

~~~quiz
title: root 用户的标记
kind: flag
prompt: |
  提交目标系统 root 用户持有的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 取得普通用户访问后，检查 sudo 授权的维护程序，并观察它在异常输入时进入的调试环境。
~~~
