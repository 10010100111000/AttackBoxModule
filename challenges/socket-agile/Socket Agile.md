---
category: Linux Privilege Escalation
tags:
  - SQLi
  - Path Traversal
  - IDOR
  - WebSockets
  - Credential Reuse
  - SSH
  - Sudo
  - Cron
summary: 两个业务应用共用一台主机，应用数据、用户凭据与自动化测试环境之间的边界值得重新检查。
level: hard
lab: socket-agile
---

# Socket Agile

一支小型软件团队把内部工具和密码管理服务迁移到了同一台 Linux 主机。迁移完成后，两个业务站点都恢复了正常运行，但维护记录显示，部分旧的集成和自动化测试流程仍在继续。

请从公开业务开始，检查两个应用之间是否真的相互独立，并沿着发现的证据继续调查主机账户与内部测试环境。最终提交应用数据、普通账户和主机最高权限对应的三个 Flag。

将 qreader.ttp 和 superpass.ttp 都映射到目标 IP。QReader 的版本检查服务使用同一主机上的独立 WebSocket 端口。

~~~quiz
title: 应用数据标记
kind: flag
prompt: |
  找到 Superpass 中受保护的运维记录，提交其中的完整 Flag。
answer: "TTP{q7m2v5k4r3x6p2wy}"
match: trim
hint: |
  观察 QReader 版本检查的浏览器通信，并核对服务端返回的数据结构。恢复出的凭据可能会在另一个业务系统中再次使用。
~~~

~~~quiz
title: 普通账户标记
kind: flag
prompt: |
  获得主机上的普通账户访问权限后，提交该账户主目录中的完整 Flag。
answer: "TTP{m4r2k6v3q7x5p2wz}"
match: trim
hint: |
  Superpass 的密码保险库和导出功能都值得检查。留意应用如何处理导出文件，以及保存的账户信息是否跨越了应用边界。
~~~

~~~quiz
title: 主机最高权限标记
kind: flag
prompt: |
  调查内部自动化测试与本地权限配置，取得主机最高权限后提交完整 Flag。
answer: "TTP{z5p3w7k2m6q4r2vx}"
match: trim
hint: |
  普通账户能够观察到内部测试浏览器。继续检查它使用的会话、测试凭据，以及 sudoedit 和系统维护任务之间的关系。
~~~
