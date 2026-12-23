---
title: Pandora 从监控服务到 Root
difficulty: Medium
category: Linux Privilege Escalation
tags:
  - Web Security
  - Network Services
  - Linux Privilege Escalation
lab: pandora
flag: TTP{pandora_root_742_8a6c1d3e9f2b7054}
flags:
  - name: Web
    value: TTP{pandora_console_event_6d3a91b8e4c2750f}
  - name: User
    value: TTP{pandora_matt_742_3f9d0a6c7b2e1d85}
  - name: Root
    value: TTP{pandora_root_742_8a6c1d3e9f2b7054}
---

# Pandora 从监控服务到 Root

一套旧版监控系统仍在运行。它的主机信息、内部管理入口和本地维护程序之间，存在一条被忽略的信任链。

将 `panda.ttp` 映射到目标 IP 后，从全新目标开始，完成网络服务侦察并进入内部监控控制台，取得 Web Flag；随后获得 Matt 的 SSH 身份，检查本地维护程序的执行边界，最终取得 Root Flag。

## Summary

- 单一 Linux 目标，所有服务与应用运行在同一容器内。
- 累计三枚 Flag：Web、User、Root。
- Web Flag 位于 Pandora FMS `tevento.evento` 事件记录；User Flag 位于 Matt 的家目录；Root Flag 位于 `/root`。
- Web 进程与 SSH 会话虽然使用同一个 Unix 账户，但其 SUID 执行边界不同。

## Quiz

1. Pandora FMS 的事件正文存储在哪个字段？
   - `tevento.evento`
2. Apache 为内部虚拟主机指定运行用户时使用的模块是什么？
   - `mpm-itk`
3. SUID 备份程序调用外部归档工具时，程序搜索可执行文件的环境变量是什么？
   - `PATH`

## Hint

- 从目标服务枚举开始，检查 SNMP 暴露的主机资源信息。
- 进入 SSH 后，调查本机仅监听在 loopback 的 Web 服务。
- 比较 Pandora FMS Web 进程与 SSH 会话的权限上下文。
- 检查备份工具是否使用绝对路径调用外部程序。
