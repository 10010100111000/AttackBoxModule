---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 枚举 PostgreSQL 数据库、Schema 与 Role，审计应用配置中暴露的 MD5 凭据，并验证恢复出的只读角色对独立财务 Schema 的访问权限。
tags:
  - PostgreSQL
  - Database Enumeration
  - Credential Auditing
  - Password Cracking
---
# PostgreSQL 数据库审计

Northstar 的旧审计服务使用 PostgreSQL 15 保存运行记录。一次权限复核发现，应用配置中遗留了财务只读账户的密码摘要，而财务归档存放在独立 Schema 中，并不向原始应用账户开放。

请识别 PostgreSQL 版本，枚举数据库、Schema、Table 和 Role，检查系统目录与应用配置中的认证材料，分析密码摘要，并验证恢复出的账户能够访问哪些对象。

~~~quiz
title: PostgreSQL 主版本
kind: question
prompt: 查询服务器版本信息后，当前 PostgreSQL 实例的主版本号是多少？
answer: "15"
hint: 使用 current_setting('server_version') 或 version() 确认主版本。
match: trim
~~~

~~~quiz
title: 业务数据库
kind: question
prompt: 本题中保存 Northstar 审计记录的数据库名称是什么？
answer: "footprinting"
hint: 查询 pg_database 或使用 psql 的数据库枚举功能。
match: trim
~~~

~~~quiz
title: 财务 Schema
kind: question
prompt: 独立财务归档所在的 Schema 名称是什么？
answer: "finance"
hint: 使用 pg_catalog.pg_namespace 检查目录中的 Schema 名称。
match: trim
~~~

~~~quiz
title: 财务归档表
kind: question
prompt: finance Schema 中保存审计归档的表名是什么？
answer: "audit_archive"
hint: 枚举 finance Schema 下的表；即使当前账户没有读取权限，系统目录仍能提供对象名称。
match: trim
~~~

~~~quiz
title: 财务只读角色
kind: question
prompt: 应用配置中指定的财务只读数据库角色名称是什么？
answer: "finance_ro"
hint: 从 public.app_config 中读取 finance_user 配置项。
match: trim
~~~

~~~quiz
title: 角色枚举视图
kind: question
prompt: PostgreSQL 中用于查看可见角色元数据的系统视图名称是什么？
answer: "pg_roles"
hint: 使用 pg_catalog 下的角色视图，不要混淆角色目录表。
match: trim
~~~

~~~quiz
title: 受保护的认证目录
kind: question
prompt: 哪个系统目录保存角色密码摘要，但普通数据库账户无权直接读取？
answer: "pg_authid"
hint: 对比 pg_roles 与 pg_authid 的用途和访问控制。
match: trim
~~~

~~~quiz
title: 密码摘要格式
kind: question
prompt: finance_ro 的密码摘要使用哪种 PostgreSQL 认证格式？
answer: "PostgreSQL MD5"
hint: 检查应用配置中以 md5 开头的摘要，并结合用户名识别计算方式。
match: trim
~~~

~~~quiz
title: Hashcat 模式编号
kind: question
prompt: 使用 Hashcat 审计 PostgreSQL MD5 密码摘要时，应选择哪个模式编号？
answer: "12"
hint: PostgreSQL MD5 摘要需要结合角色名作为用户名字段进行离线审计。
match: trim
~~~

~~~quiz
title: 财务角色对象权限
kind: question
prompt: finance_ro 对 finance.audit_archive 表具有哪项读取权限？
answer: "SELECT"
hint: 使用 has_table_privilege 检查角色的对象权限；同时确认其不能执行 INSERT。
match: trim
~~~

~~~quiz
title: 公共审计标记
kind: flag
prompt: 查询 public.audit_marker 表的 marker 字段，提交其中保存的完整标记值。
answer: "TTP{footprinting_postgres_7a2f1c}"
hint: 使用原始 admin 账户读取 public.audit_marker.marker。
match: trim
~~~

~~~quiz
title: 财务归档标记
kind: flag
prompt: 使用恢复出的 finance_ro 账户查询 finance.audit_archive 表的 marker 字段，提交其中保存的完整标记值。
answer: "TTP{footprinting_postgres_private_6e28b4}"
hint: 原始 admin 无法读取该 Schema；恢复凭据后再进行认证查询。
match: trim
~~~
