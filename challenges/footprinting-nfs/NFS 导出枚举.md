---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 枚举 NFS Export，挂载公开目录，并识别关闭 root_squash 后暴露的 root-owned 文件。
tags:
  - NFS
  - Service Enumeration
---
# NFS 导出目录审计

Northstar 的旧文件服务器向网络客户端提供 NFS 共享。迁移复核要求确认哪些目录被导出、哪些客户端可以挂载，以及远程用户身份是否受到正确限制。

识别 NFS 与 RPC 服务，枚举服务器公开的 Export，挂载可访问目录并检查其中的文件。进一步核查 root 用户在远程共享中的身份映射，找出因配置不当而暴露的维护记录。

~~~quiz
title: NFS 协议版本
kind: question
prompt: 目标 NFS 服务提供的主要协议版本是什么？
answer: "3"
hint: 使用 Nmap 或 rpcinfo 检查 NFS RPC program 的版本。
match: trim
~~~

~~~quiz
title: Export 枚举工具
kind: question
prompt: 哪个常用命令可以列出 NFS 服务器公开的导出目录？
answer: "showmount -e"
hint: 查询 Mount 服务并列出服务器 Export。
match: trim
~~~

~~~quiz
title: Root 身份映射配置
kind: question
prompt: 哪个 NFS Export 选项会关闭 root 用户映射到匿名账户的行为？
answer: "no_root_squash"
hint: 对比 root_squash 与 no_root_squash 的作用，并结合 root-owned 文件的实际访问结果判断。
match: trim
~~~

~~~quiz
title: 维护记录标记
kind: flag
prompt: 提交你通过 NFS 挂载读取到的完整维护记录标记值。
answer: "TTP{footprinting_nfs_2e71c4}"
hint: 枚举 Export 并挂载可访问目录。检查 root 拥有且普通用户无法读取的文件。
match: trim
~~~
