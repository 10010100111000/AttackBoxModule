---
category: Linux Privilege Escalation
tags:
  - DNS
  - SMB
  - LFI
  - SSH
  - Credential Reuse
  - Cron
summary: "FriendZone 的旧服务器即将移交维护，团队需要厘清门户资料、远程账户与自动任务之间的权限边界。"
level: easy
lab: friendzone
---

FriendZone 的运维团队正在交接一台承载门户和内部文件服务的旧主机。部分服务仍沿用早期配置，维护记录也不完整。请核对公开服务与遗留资料，确认门户运行身份、维护账户和系统任务之间的实际权限边界，并完成交接检查。

~~~quiz
title: DNS 区域传送方式
kind: question
prompt: |
  服务器允许使用哪一种 DNS 查询类型传送完整区域数据？
answer: "AXFR"
match: ignore-case
hint: |
  检查 DNS 服务对区域数据请求的响应，而不只是普通地址解析结果。
~~~

~~~quiz
title: 保存后台资料的共享目录
kind: question
prompt: |
  哪个可匿名读取的文件共享保存了门户后台使用的维护资料？
answer: "general"
match: ignore-case
hint: |
  对照共享列表与其中的文本资料，留意与门户维护有关的内容。
~~~

~~~quiz
title: 门户管理站点的主机名
kind: question
prompt: |
  DNS 信息中，哪个完整主机名对应 FriendZone 的管理门户？
answer: "administrator1.friendzone.red"
match: ignore-case
hint: |
  将区域信息中发现的主机名与 HTTPS 站点的实际响应对应起来。
~~~

~~~quiz
title: 管理页面的内容参数
kind: question
prompt: |
  管理页面通过哪个 GET 参数选择需要加载的页面内容？
answer: "pagename"
match: trim
hint: |
  观察管理页面加载图片或页面内容时发出的请求，留意其中的参数名称。
~~~

~~~quiz
title: 门户命令的执行身份
kind: question
prompt: |
  管理页面触发系统命令时，PHP 服务进程使用的 Linux 账户是什么？
answer: "www-data"
match: trim
hint: |
  从命令执行结果确认当前进程身份，再与主机服务账户进行对照。
~~~

~~~quiz
title: 远程维护账户
kind: question
prompt: |
  从门户配置资料中发现的维护凭据，可用于登录哪个 Linux 账户？
answer: "friend"
match: trim
hint: |
  将配置资料中的认证信息与远程登录服务的实际认证结果进行核对。
~~~

~~~quiz
title: 普通维护账户的用户标记
kind: flag
prompt: |
  提交通过普通维护账户访问到的完整 Flag。
answer: "TTP{friendzone_user_e4a1c9b2}"
match: trim
hint: |
  以普通维护账户完成登录后，检查该账户个人区域中的验证记录。
~~~

~~~quiz
title: 自动报告程序的脚本路径
kind: question
prompt: |
  系统定时运行的自动报告任务调用了哪个 Python 脚本？
answer: "/opt/server_admin/reporter.py"
match: trim
hint: |
  检查系统维护任务的执行配置，并确认它实际调用的程序文件。
~~~

~~~quiz
title: 系统维护权限标记
kind: flag
prompt: |
  提交完成主机维护权限核查后取得的 Root Flag。
answer: "TTP{friendzone_root_7f3d8a05}"
match: trim
hint: |
  结合任务执行身份、脚本依赖和文件权限，确认系统级任务的权限边界。
~~~
