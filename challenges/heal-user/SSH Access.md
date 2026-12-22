---
category: Linux Fundamentals
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 简历与问卷服务保存着不同形式的账户凭据。检查这些凭据是否跨越了应用与主机账户边界。
level: medium
lab: heal
---

# SSH Access

平台的简历业务和问卷管理服务都保存着账户资料。检查这些数据的存储方式与使用范围，判断应用凭据是否也被主机账户信任。

取得普通 Linux 账户访问，并提交该账户对应的 Flag。

~~~quiz
title: 平台应用数据
kind: flag
prompt: |
  提交从平台应用服务中取得的完整 Flag。
answer: "TTP{m7q2v5k3n6x4p2ra}"
hint: |
  检查应用数据库中的账户记录，识别密码摘要格式，并用受控字典验证弱口令是否可以恢复。
match: trim
~~~

~~~quiz
title: 主机账户访问
kind: flag
prompt: |
  提交从普通 Linux 账户中读取的完整 Flag。
answer: "TTP{c4n7p2w5r6x3m7qa}"
hint: |
  对照问卷服务的数据库连接配置，判断其中的凭据是否也被主机账户使用。
match: trim
~~~
