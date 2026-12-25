---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 识别 IPMI BMC，验证无认证 Cipher Suite，审计 RAKP 材料并读取 FRU 资产记录。
tags:
  - IPMI
  - Service Enumeration
  - Credential Auditing
  - Password Cracking
---
# 带外管理接口审计

Northstar 的服务器迁移清单只记录了操作系统和业务服务，独立的带外管理接口没有纳入上次复核。运维团队要求确认管理控制器暴露的协议、会话保护方式和设备库存信息，避免主机之外的管理面成为盲区。

识别远程管理服务，检查 BMC 的 IPMI 版本与会话协商行为，核对认证交换中暴露的信息，并审计控制器的设备资产记录。

本靶机提供协议级 BMC 模拟器，不模拟真实主板、BIOS 或传感器。目标同时公布并接受三种不同的会话配置：Cipher Suite 0 不提供认证、完整性保护或加密；Suite 3（HMAC-SHA1 / HMAC-SHA1-96 / AES-CBC-128）用于正常认证管理会话；Suite 6（HMAC-MD5 / 无完整性保护 / 无加密）用于 RAKP 离线口令审计。请分别验证套件是否只是被公布，还是确实能够协商并执行管理命令。

~~~quiz
title: IPMI over LAN 端口
kind: question
prompt: IPMI over LAN 默认使用哪个 UDP 端口？
answer: "623"
hint: 检查 UDP 服务，而不是只扫描 TCP 端口。
match: trim
~~~

~~~quiz
title: IPMI 协议版本
kind: question
prompt: 目标 BMC 提供的 IPMI LAN 协议版本是什么？
answer: "2.0"
hint: 使用 Nmap 的 ipmi-version 脚本或管理客户端查询。
match: trim
~~~

~~~quiz
title: 无认证管理会话套件
kind: question
prompt: 哪个 Cipher Suite 不提供认证、完整性保护或加密？
answer: "0"
hint: 对照 RMCP+ Cipher Suite 的认证、完整性与保密算法三项配置。
match: trim
~~~

~~~quiz
title: RMCP+ 管理会话套件
kind: question
prompt: 通过 Suite 3 建立管理会话时，哪个 Cipher Suite 提供 HMAC-SHA1、HMAC-SHA1-96 和 AES-CBC-128？
answer: "3"
hint: 对照 IPMI 2.0 的 Cipher Suite 定义。
match: trim
~~~

~~~quiz
title: RAKP HMAC-MD5 套件
kind: question
prompt: RAKP 离线审计使用的 HMAC-MD5 Cipher Suite 编号是什么？
answer: "6"
hint: 检查 BMC 广告的套件；RAKP 扫描器优先选择可离线审计的 HMAC-MD5。
match: trim
~~~

~~~quiz
title: RAKP Hashcat 模式
kind: question
prompt: IPMI 2.0 RAKP HMAC-MD5 对应的 Hashcat 模式编号是什么？
answer: "50"
hint: 本靶机的 RAKP 捕获使用 Suite 6 的 HMAC-MD5；它与 Suite 3 管理会话使用的 SHA1 算法不同。
match: trim
~~~

~~~quiz
title: BMC 管理账户口令
kind: question
prompt: 对 RAKP2 认证材料进行离线审计后，恢复出的管理账户口令是什么？
answer: "trinity"
hint: 可使用 Metasploit 的 IPMI hash retrieval 模块或 zipmi 获取材料，再使用 Hashcat 审计。
match: trim
~~~

~~~quiz
title: BMC 资产标记
kind: flag
prompt: 提交你从 BMC FRU 产品资产标签中读取到的完整标记值。
answer: "TTP{footprinting_ipmi_2f91c8}"
hint: 使用 ipmitool 检查 FRU 0 的 Product Asset Tag。
match: trim
~~~
