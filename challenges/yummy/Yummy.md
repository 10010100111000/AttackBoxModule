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

Yummy 提供在线餐厅预订服务。请从靶机初始状态开始开展黑盒安全评估，枚举对外服务，调查网站及其关联的主机服务，取得普通用户访问权限，并进一步完成本地权限提升。

从平台分配的目标开始进行服务侦察，调查公开业务与主机上的相关服务，逐步验证各阶段的访问边界。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  提交通过餐厅预订提醒下载流程取得的完整 Web Flag。
hint: 观察预订提醒请求与文件下载请求之间的关系，检查重定向后的文件路径如何被应用处理。
answer: "TTP{0f74e091d09bb951}"
match: trim
~~~

~~~quiz
title: Database Flag
kind: flag
prompt: |
  取得员工预订管理权限后，提交从受保护业务记录中读取的完整 Database Flag。
hint: 检查员工预订管理页面的查询参数，比较正常排序请求与异常输入对数据库查询的影响。
answer: "TTP{b6e1d7c9a4f20385}"
match: trim
~~~

~~~quiz
title: MySQL Flag
kind: flag
prompt: |
  提交由 MySQL 服务账户可读取的完整 Flag。
hint: 关注数据库监控任务的执行条件、运行身份，以及它能够访问和执行的维护脚本。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  取得普通 Linux 用户访问权限后，提交该用户主目录中 user.txt 保存的完整 Flag。
hint: 检查计划任务生成的备份及其版本历史，留意应用代码旧版本中遗留的账户信息。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  完成 Linux 本地权限提升并取得 root 权限后，提交 root.txt 文件中保存的完整 Flag。
hint: 进入 QA 账户后检查允许执行的 Mercurial 命令及其目标仓库；进入 dev 后，再核对 sudo rsync 的源路径、目标路径和文件属性保留行为。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
~~~
