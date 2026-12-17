---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - JWT
  - SQLi
  - MySQL FILE
  - Cron
  - Mercurial
  - SSH
  - Credential Reuse
  - Sudo
  - Linux Privilege Escalation
summary: Yummy 是一台以餐厅预订网站为入口的 Linux 主机。请完成从初始访问到系统提权的完整安全评估。
level: hard
lab: yummy
---

Yummy 是一套在线餐厅预订服务，网站、数据库和主机维护任务共同支撑日常运营。请从分配的目标开始进行安全评估，调查这些服务之间的信任关系，取得普通用户访问权限，并完成本地权限提升。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  提交通过餐厅预订提醒下载流程取得的完整 Web Flag。
hint: 留意预订提醒与文件下载之间的请求关系，检查应用如何处理下载请求所指向的文件。
answer: "TTP{0f74e091d09bb951}"
match: trim
~~~

~~~quiz
title: Database Flag
kind: flag
prompt: |
  取得员工预订管理权限后，提交从受保护业务记录中读取的完整 Database Flag。
hint: 观察员工预订管理页面如何处理查询条件，尤其是排序选项与返回结果之间的关系。
answer: "TTP{b6e1d7c9a4f20385}"
match: trim
~~~

~~~quiz
title: MySQL Flag
kind: flag
prompt: |
  提交由 MySQL 服务账户可读取的完整 Flag。
hint: 留意数据库维护任务的运行时机，以及数据库状态变化会触发哪些系统行为。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  取得普通 Linux 用户访问权限后，提交该用户主目录中 user.txt 保存的完整 Flag。
hint: 检查维护任务生成的备份及其历史记录，留意应用代码在不同版本之间留下的信息差异。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  完成 Linux 本地权限提升并取得 root 权限后，提交 root.txt 文件中保存的完整 Flag。
hint: 关注不同账户之间受限的版本控制操作，以及维护同步任务对文件所有权和特殊权限位的处理。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
~~~
