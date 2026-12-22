---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 检查 LDAP Root DSE 与目录结构，审计匿名可读的 SSHA 凭据属性，并验证恢复出的账户是否能够访问受保护的目录信息。
tags:
  - LDAP
  - Directory Enumeration
  - Password Cracking
---
# 目录服务审计

Northstar 使用 LDAP 目录保存组织与服务账户信息。近期的目录权限复核发现，匿名查询可能暴露了不应公开的认证材料，而部分服务资料仍由独立账户控制。

请从 Root DSE 开始检查目录结构，使用不同 Search Scope 与过滤器枚举条目和属性，分析公开的凭据材料，并验证恢复出的账户能够访问哪些受保护信息。

~~~quiz
title: LDAP Naming Context
kind: question
prompt: 从 Root DSE 返回结果中找出当前目录的 namingContexts 值。
answer: "dc=northstar,dc=ttp"
hint: Root DSE 位于空 DN；查询 namingContexts 属性。
match: trim
~~~

~~~quiz
title: Base Scope 组织名称
kind: question
prompt: 对目录根条目执行 Base Scope 查询时，o 属性返回的组织名称是什么？
answer: "Northstar"
hint: 从 namingContexts 确定搜索基准，再请求目录根条目的 o 属性。
match: trim
~~~

~~~quiz
title: One-level Search 组织单元
kind: question
prompt: 对目录根 DN 执行 One-level Search 时，返回的组织单元名称是什么？
answer: "people"
hint: 使用 One-level Scope 查询 organizationalUnit 条目并读取 ou 属性。
match: trim
~~~

~~~quiz
title: People 条目类型
kind: question
prompt: People 子树中的用户条目使用哪个标准 objectClass？
answer: "inetOrgPerson"
hint: 在 Subtree Search 中同时请求 uid 与 objectClass 属性。
match: trim
~~~

~~~quiz
title: 公共目录标记
kind: flag
prompt: 提交你从匿名可读的 Guest 目录条目中取得的完整标记值。
answer: "TTP{footprinting_ldap_2f64c8}"
hint: 对 uid=guest 的条目执行 Base Scope 查询，并读取 description 属性。
match: trim
~~~

~~~quiz
title: 密码属性格式
kind: question
prompt: archive 账户公开的 userPassword 属性采用哪种 LDAP 哈希格式？
answer: "SSHA"
hint: 检查 userPassword 的前缀；它不是明文，也不是普通 SHA-1。
match: trim
~~~

~~~quiz
title: Hashcat 模式编号
kind: question
prompt: 使用 Hashcat 破解 LDAP SSHA-1 哈希时，应选择哪个模式编号？
answer: "111"
hint: 查阅 Hashcat 对 nsldaps / SSHA-1 Base64 的模式定义。
match: trim
~~~

~~~quiz
title: 恢复出的账户口令
kind: question
prompt: 对 archive 账户的 SSHA 值进行离线审计后，恢复出的明文口令是什么？
answer: "password"
hint: 使用正确的 SSHA 模式和常见口令候选。
match: trim
~~~

~~~quiz
title: LDAP Bind DN
kind: question
prompt: 哪个完整 Bind DN 对应能够读取受保护财务资料的 archive 账户？
answer: "uid=archive,ou=people,dc=northstar,dc=ttp"
hint: 使用 uid=archive 的条目 DN 进行认证绑定。
match: trim
~~~

~~~quiz
title: 匿名属性访问边界
kind: question
prompt: 未认证客户端能否读取 archive 条目的受保护 description 属性？
answer: "NO"
hint: 分别以匿名身份和 archive 身份查询相同的 description 属性。
match: trim
~~~

~~~quiz
title: 受保护目录标记
kind: flag
prompt: 使用恢复出的 archive 凭据绑定 LDAP，提交受保护 description 属性中的完整标记值。
answer: "TTP{footprinting_ldap_private_7a31d9}"
hint: 匿名查询不应返回该属性；使用恢复出的凭据进行 Bind 后再次查询。
match: trim
~~~
