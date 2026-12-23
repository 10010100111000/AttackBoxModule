---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 通过 TFTP 读取遗留设备配置，识别配置字段，并验证服务对不存在文件和写入请求的响应。
tags:
  - TFTP
  - Service Enumeration
  - UDP
---
# 遗留配置传输

网络团队已经停止使用旧式配置分发流程，但一项轻量文件传输服务仍在运行。最近的变更单提到，旧设备配置曾以 \`network.cfg\` 为文件名导出，现需确认该服务是否仍向远程客户端提供这份资料，以及它允许哪些传输操作。

请检查配置内容，并验证服务对无效文件请求和上传请求的处理方式。

~~~quiz
title: 配置文件名
kind: question
prompt: 变更单中提到的遗留设备配置文件名是什么？
answer: "network.cfg"
hint: TFTP 没有常规目录列表；根据已知的部署记录请求指定文件。
match: trim
~~~

~~~quiz
title: 传输模式
kind: question
prompt: 读取配置文件时使用的 TFTP 传输模式是什么？
answer: "octet"
hint: 使用二进制模式执行 RRQ。
match: trim
~~~

~~~quiz
title: 管理 VLAN
kind: question
prompt: network.cfg 中 management_vlan 字段配置的 VLAN ID 是多少？
answer: "24"
hint: 检查下载文件中的 management_vlan 字段。
match: trim
~~~

~~~quiz
title: DNS 服务器
kind: question
prompt: network.cfg 中 dns_server 字段配置的主机名是什么？
answer: "ns1.northstar.ttp"
hint: 检查配置文件中的 dns_server 字段。
match: trim
~~~

~~~quiz
title: 不存在文件的错误码
kind: question
prompt: 请求一个不存在的 TFTP 文件时，服务器返回的错误码是多少？
answer: "1"
hint: TFTP ERROR code 1 表示 File not found。
match: trim
~~~

~~~quiz
title: WRQ 拒绝响应
kind: question
prompt: 尝试覆盖现有 network.cfg 时，TFTP 服务器返回的错误消息是什么？
answer: "Permission denied"
hint: tftpd-hpa 将文件系统写入权限拒绝映射为 ERROR code 0，并返回 Permission denied；注意不要把它误判为 code 2。
match: trim
~~~

~~~quiz
title: TFTP 配置标记
kind: flag
prompt: 提交你从 network.cfg 的 audit_marker 字段中取得的完整标记值。
answer: "TTP{footprinting_tftp_93f6a1}"
hint: 使用 TFTP RRQ 下载 network.cfg，再检查 audit_marker 字段。
match: trim
~~~
