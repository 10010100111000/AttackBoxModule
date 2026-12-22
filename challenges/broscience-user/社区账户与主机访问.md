---
category: Linux Fundamentals
level: medium
lab: broscience
summary: 社区网站保存着多名用户的账户资料，主机维护人员却沿用了其中一组凭据。请确认应用数据与系统身份之间是否存在不恰当的关联。
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
---

请从公开站点开始，独立完成到达普通主机账户所需的调查。检查应用配置、数据库中的账户资料及其密码摘要，验证恢复出的凭据是否也能用于主机访问，最终提交 bill 用户的 User Flag。

~~~quiz
title: 用户密码摘要使用的 Salt
kind: question
prompt: |
  应用在计算用户密码 MD5 摘要前，使用的固定 Salt 是什么？
answer: "NaCl"
match: trim
hint: |
  对比注册和登录时的密码处理逻辑，再检查数据库连接配置中定义的应用级参数。
~~~

~~~quiz
title: Hashcat 摘要模式
kind: question
prompt: |
  原题使用 MD5(Salt + Password) 形式计算用户摘要。在 Hashcat 中对应的模式编号是多少？
answer: "20"
match: trim
hint: |
  区分 MD5(password + salt) 与 MD5(salt + password)，不要仅凭摘要长度判断模式。
~~~

~~~quiz
title: bill 用户 Flag
kind: flag
prompt: |
  通过目标主机上的 bill 账户访问其用户目录，并提交完整 User Flag。
answer: "TTP{b4n7q2v6m3r5x7kp}"
match: trim
hint: |
  数据库中的摘要不是 PostgreSQL 自身的认证摘要。确认应用实际采用的计算方式后，再进行离线恢复和凭据复用验证。
~~~
