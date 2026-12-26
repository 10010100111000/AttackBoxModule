---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 通过 SMB/rsync 关联维护用户密钥，建立受限 SSH 本地转发，再枚举仅监听 Loopback 的 MariaDB。
tags:
  - MySQL
  - MariaDB
  - Database Enumeration
  - Password Cracking
  - SSH Tunneling
---
# 数据库服务审计

Northstar 的旧应用仍然使用 MariaDB 保存运行记录和数据库连接配置。出于网络隔离要求，数据库只监听维护主机的 Loopback 地址，不再直接暴露 TCP/3306。迁移交接资料分别保留在公共 SMB 共享与 rsync 发布归档中，其中包含维护账户的公钥线索和候选私钥材料。

请先关联用户公钥与候选私钥，使用 SSH 公钥认证建立受限的本地端口转发，再通过转发通道访问 MariaDB。随后枚举当前账户可见的 Schema、Table 和 Column，分析应用配置中的密码 Hash，并验证恢复出的账户对独立财务数据库的权限。

~~~quiz
title: 数据库引擎
kind: question
prompt: 建立 SSH 本地端口转发并连接服务后，查询版本信息时返回的数据库引擎名称是什么？
answer: "MariaDB"
hint: 通过 SSH -L 访问目标侧 127.0.0.1:3306，再使用 SELECT VERSION()；不要仅根据端口推断。
match: trim
~~~

~~~quiz
title: 直接访问边界
kind: question
prompt: 从攻击端直接连接目标 TCP/3306 是否能够建立数据库会话？
answer: "NO"
hint: 比较直接访问目标地址与经 SSH 本地端口转发访问的结果。
match: trim
~~~

~~~quiz
title: 可见业务数据库
kind: question
prompt: 当前低权限账户能够枚举到的 Northstar 业务数据库名称是什么？
answer: "footprinting"
hint: 使用 SHOW DATABASES，并注意权限会影响可见的数据库列表。
match: trim
~~~

~~~quiz
title: 应用配置表
kind: question
prompt: footprinting 数据库中保存连接配置和凭据材料的表名是什么？
answer: "app_config"
hint: 枚举 footprinting 中的表。
match: trim
~~~

~~~quiz
title: 密码 Hash 配置项
kind: question
prompt: app_config 中保存财务数据库账户密码 Hash 的 config_key 值是什么？
answer: "finance_password_hash"
hint: 先检查表结构，再按 config_key 过滤配置项。
match: trim
~~~

~~~quiz
title: MySQL 原生 Hash 格式
kind: question
prompt: 以星号开头的 40 位十六进制密码 Hash 属于哪种常见格式？
answer: "MySQL 4.1+"
hint: 结合 Hash 前缀和长度识别 MySQL 4.1 及之后版本的原生密码格式。
match: trim
~~~

~~~quiz
title: Hashcat 模式编号
kind: question
prompt: 使用 Hashcat 破解 MySQL 4.1+ 原生密码 Hash 时，应选择哪个模式编号？
answer: "300"
hint: 查阅 Hashcat 对 MySQL4.1/MySQL5 的模式定义。
match: trim
~~~

~~~quiz
title: 恢复出的数据库口令
kind: question
prompt: 对配置中的原生密码 Hash 进行离线审计后，恢复出的明文口令是什么？
answer: "password"
hint: 选择正确的 Hashcat 模式，并使用合适的常见口令候选。
match: trim
~~~

~~~quiz
title: 财务数据库账户
kind: question
prompt: 应用配置中指定的财务数据库只读账户名称是什么？
answer: "finance_ro"
hint: 从 app_config 中读取 finance_user 配置项。
match: trim
~~~

~~~quiz
title: 低权限账户边界
kind: question
prompt: 原始 mysql 账户能否直接读取 finance 数据库中的审计归档？
answer: "NO"
hint: 使用原始账户尝试查询 finance.audit_archive，并观察授权结果。
match: trim
~~~

~~~quiz
title: 公共审计记录
kind: flag
prompt: 查询 footprinting.audit_marker 表的 marker 字段，提交其中保存的完整标记值。
answer: "TTP{footprinting_mysql_1e72d4}"
hint: 通过 SSH 本地端口转发使用原始账户读取 footprinting.audit_marker.marker。
match: trim
~~~

~~~quiz
title: 财务归档标记
kind: flag
prompt: 使用恢复出的 finance_ro 账户查询 finance.audit_archive 表的 marker 字段，提交其中保存的完整标记值。
answer: "TTP{footprinting_mysql_private_4d91a6}"
hint: 先恢复应用配置中的密码，再使用 finance_ro 登录并读取 finance.audit_archive.marker。
match: trim
~~~
