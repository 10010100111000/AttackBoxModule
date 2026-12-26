---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 通过 SMB 协商识别方言与签名策略，再使用匿名 SMB/RPC 枚举共享和公开文件。
tags:
  - SMB
  - Service Enumeration
---
# 公共共享审计

Northstar 的文件服务器通过 SMB 提供内部资料共享。迁移复核要求确认服务器向未认证访客公开了哪些主机信息、共享元数据和文件。

识别 SMB 服务版本，枚举服务器支持的 SMB2/SMB3 方言，并检查消息签名策略。随后尝试匿名列出共享，使用 RPC 查询域信息与共享详情，最后检查公开共享中的维护记录。

~~~quiz
title: 最低 SMB 方言
kind: question
prompt: Nmap smb-protocols 输出中，服务器允许协商的最低方言标识是什么？
answer: "202"
hint: Nmap 将 SMB 2.0.2 方言显示为 202；这是 SMB2.0.2 的协议标识。
match: trim
~~~

~~~quiz
title: SMB1 支持状态
kind: question
prompt: 服务器是否仍接受 NT LM 0.12（SMB1）协议方言？
answer: "NO"
hint: 检查 smb-protocols 输出中是否存在 NT LM 0.12 (SMBv1)。
match: trim
~~~

~~~quiz
title: SMB 消息签名策略
kind: question
prompt: smb2-security-mode 报告的消息签名状态是什么？
answer: "Message signing enabled but not required"
hint: 注意 enabled 与 required 是两个不同的协商标志。
match: trim
~~~

~~~quiz
title: SMB 服务器描述
kind: question
prompt: SMB 共享枚举结果中，服务器返回的描述信息是什么？
answer: "Northstar File Services"
hint: 查看 smbclient -L 输出中的 IPC 服务描述。
match: trim
~~~

~~~quiz
title: 可访问共享
kind: question
prompt: 未认证访客能够列出并访问的共享名称是什么？
answer: "public"
hint: 使用 smbclient -N -L 列出共享。
match: trim
~~~

~~~quiz
title: SMB 工作组/域
kind: question
prompt: NULL RPC 会话查询到的域或工作组名称是什么？
answer: "NORTHSTAR"
hint: 使用 rpcclient 建立空用户名会话，再执行 querydominfo。
match: trim
~~~

~~~quiz
title: 共享描述
kind: question
prompt: public 共享在 RPC 枚举结果中的 comment 是什么？
answer: "Public operations documents"
hint: 使用 rpcclient 的 netshareenumall 查看共享备注。
match: trim
~~~

~~~quiz
title: 共享文件系统路径
kind: question
prompt: RPC 共享枚举显示 public 共享对应的服务器文件系统路径是什么？
answer: "/srv/samba/public"
hint: 检查 netshareenumall 输出中的 path 字段，并将反斜杠路径规范化为 Linux 路径。
match: trim
~~~

~~~quiz
title: 公共共享标记
kind: flag
prompt: 提交你从 public 共享的 operations-note.txt 文件中取得的完整标记值。
answer: "TTP{footprinting_smb_7b20d1}"
hint: 使用 smbclient -N 连接 public 共享并下载维护记录。
match: trim
~~~
