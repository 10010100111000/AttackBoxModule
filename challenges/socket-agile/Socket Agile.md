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

一支小型软件团队把内部工具和密码管理服务迁移到了同一台 Linux 主机。迁移完成后，两个业务站点都恢复了正常运行，但维护记录显示，部分旧的集成与自动化流程仍在继续。

从公开业务入手，检查应用之间的数据与身份边界，并沿着发现的线索继续调查这台主机。

将 qreader.ttp 和 superpass.ttp 都映射到目标 IP。QReader 的版本检查功能还会与同一主机上的独立 WebSocket 服务通信。

~~~quiz
title: 受保护运维记录
kind: flag
prompt: |
  找到 Superpass 保险库中的受保护运维记录，提交其中的完整 Flag。
answer: "TTP{q7m2v5k4r3x6p2wy}"
match: trim
hint: |
  QReader 的版本检查不仅是页面上的状态提示。留意浏览器与服务端交换的消息，以及响应中返回的数据。
~~~

~~~quiz
title: 普通用户主目录记录
kind: flag
prompt: |
  取得主机上的普通用户访问权限后，提交该用户主目录中的完整 Flag。
answer: "TTP{m4r2k6v3q7x5p2wz}"
match: trim
hint: |
  从自己的保险库记录详情开始，比较请求中的记录编号与返回内容；导出功能生成的文件也值得检查。
~~~

~~~quiz
title: 系统维护权限边界
kind: flag
prompt: |
  突破主机上的本地权限边界后，提交最高权限下的完整 Flag。
answer: "TTP{z5p3w7k2m6q4r2vx}"
match: trim
hint: |
  普通用户权限并不是终点。检查自动化测试与维护流程分别以什么身份运行，以及它们信任哪些文件。
~~~
