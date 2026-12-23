---
title: Pandora FMS 内部控制台
difficulty: Medium
category: Web Security
tags:
  - Web Security
  - Network Services
lab: pandora
flag: TTP{pandora_console_event_6d3a91b8e4c2750f}
---

# Pandora FMS 内部控制台

这台主机运行着一套旧版基础设施监控平台。公开网站并不是它真正的管理入口，运维信息散落在主机暴露的服务与内部控制台之间。

将 `panda.ttp` 映射到目标 IP 后，从目标地址开始，找到 Pandora FMS 管理界面并取得管理会话。进入正常的事件管理页面，定位维护记录中的 Web Flag。

## Summary

- 目标：Pandora FMS 7.0NG.742。
- Web Flag 记录位置：`pandora.tevento.evento` 对应的 Events 页面事件内容字段（数据库表为 `tevento`，字段为 `evento`）。
- 本题只验收 Web 管理控制台阶段；Matt SSH 与 Root 阶段属于后续综合挑战。

## Quiz

1. Pandora FMS 用于保存事件正文的数据库表和字段是什么？
   - `tevento.evento`
2. 哪个 Apache 模块允许不同虚拟主机使用指定的 Unix 用户身份运行？
   - `mpm-itk`

## Hint

- 不要只关注 TCP 服务；UDP 服务也可能暴露主机运行信息。
- 找到 SSH 立足点后，留意只绑定在 loopback 的 Web 服务。
- Pandora FMS 7.0NG.742 的会话处理存在已公开的 SQL 注入问题。
