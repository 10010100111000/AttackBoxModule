---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 枚举 LDAP 目录结构并检查匿名查询权限，确认目录属性中公开的信息。
tags:
  - LDAP
  - Directory Enumeration
---
# 目录服务审计

Northstar 使用 LDAP 目录保存基础组织信息。近期目录迁移后，匿名查询权限尚未经过复核。

请识别 LDAP 服务，检查 Root DSE 与命名上下文，并验证匿名客户端能够读取哪些目录条目和属性。

~~~quiz
title: LDAP 目录标记
kind: flag
prompt: 提交你从 LDAP 目录属性中取得的完整标记值。
answer: "TTP{footprinting_ldap_2f64c8}"
hint: 从 Root DSE 和 Base DN 开始，逐步检查可匿名读取的条目及属性。
match: trim
~~~
