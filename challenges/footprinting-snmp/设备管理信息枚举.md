---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 枚举 SNMP 系统信息与扩展 OID，检查公开 Community 的读取范围和写入权限。
tags:
  - SNMP
---
# 设备管理信息枚举

Northstar 的运维监控节点对外提供 SNMP 管理接口。迁移前的配置复核要求确认系统信息、管理联系人和自定义扩展数据是否对只读 Community 公开，同时验证该 Community 是否具备修改设备信息的权限。

请识别 SNMP 版本与 Community，检查标准系统组和扩展 OID 的返回内容，并验证只读访问边界。

~~~quiz
title: SNMP 版本
kind: question
prompt: 当前管理代理使用哪个 SNMP 版本接受本题的 Community 查询？
answer: "2c"
hint: 结合客户端请求所使用的版本和成功响应确认。
match: trim
~~~

~~~quiz
title: Community 字符串
kind: question
prompt: 读取公开系统信息时使用的 Community 字符串是什么？
answer: "public"
hint: 对比标准 SNMPv2c 只读 Community 的配置。
match: trim
~~~

~~~quiz
title: 设备描述
kind: question
prompt: sysDescr.0 返回的设备描述是什么？
answer: "Northstar network appliance"
hint: 查询标准系统组的 sysDescr.0。
match: trim
~~~

~~~quiz
title: 管理联系人
kind: question
prompt: sysContact.0 返回的运维联系地址是什么？
answer: "noc@northstar.ttp"
hint: 使用 snmpget 查询 sysContact.0。
match: trim
~~~

~~~quiz
title: sysLocation OID
kind: question
prompt: 标准 MIB-II system 组中，sysLocation.0 对应的数字 OID 是什么？
answer: ".1.3.6.1.2.1.1.6.0"
hint: 使用数字 OID 输出或查阅 MIB-II system 组定义。
match: trim
~~~

~~~quiz
title: 写入权限边界
kind: question
prompt: 使用 public Community 对 sysLocation.0 执行 SNMP SET 是否能够成功？
answer: "NO"
hint: 对比 GET/WALK 与 SET 的权限；只读 Community 不应允许修改对象。
match: trim
~~~

~~~quiz
title: 系统位置标记
kind: flag
prompt: 提交从 sysLocation.0 读取到的完整标记值。
answer: "TTP{footprinting_snmp_3a80d2}"
hint: 查询 MIB-II system 组中的 sysLocation.0。
match: trim
~~~

~~~quiz
title: 扩展管理标记
kind: flag
prompt: 提交从 NET-SNMP extend 输出中取得的第二个完整标记值。
answer: "TTP{footprinting_snmp_private_6c12e8}"
hint: 除标准 system 组外，检查 NET-SNMP-EXTEND-MIB 的输出表。
match: trim
~~~
