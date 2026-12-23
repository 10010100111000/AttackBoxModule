---
category: Linux Privilege Escalation
tags:
  - Web
  - SQLi
  - Path Traversal
  - IDOR
  - WebSockets
  - Credential Reuse
  - Password Cracking
  - Sudo
  - Cron
summary: 两套内部业务系统共用一台主机。检查账号、保险库记录和维护流程之间的边界，找出迁移后仍然存在的旧问题。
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
  检查导出文件的读取路径及异常响应；再比较保险库详情与编辑请求在不同账户下的行为。不同入口可能暴露同一份受保护数据。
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
