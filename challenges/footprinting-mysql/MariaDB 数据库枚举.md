---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 枚举 MariaDB 数据库对象，分析应用配置中暴露的原生密码 Hash，并验证恢复出的账户对独立财务数据库的权限。
tags:
  - MySQL
  - MariaDB
  - Database Enumeration
  - Password Cracking
---
# 数据库服务审计

Northstar 的旧应用仍然使用 MariaDB 保存运行记录和数据库连接配置。一次权限复核发现，应用配置中遗留了另一个数据库账户的认证材料，而财务归档由独立数据库保存。

请识别数据库版本，枚举当前账户可见的 Schema、Table 和 Column，分析应用配置中的密码 Hash，并验证恢复出的账户是否能够访问独立财务数据库。

~~~quiz
title: 数据库引擎
kind: question
prompt: 连接服务后，查询版本信息时返回的数据库引擎名称是什么？
answer: "MariaDB"
hint: 使用 SELECT VERSION()，不要仅根据 3306 端口推断。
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
hint: 使用原始账户读取 footprinting.audit_marker.marker。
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
