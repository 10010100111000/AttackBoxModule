---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 枚举权威 DNS 的常见记录与解析行为，检查递归策略和区域传送是否暴露了完整区域数据。
tags:
  - DNS
---
# 区域记录核查

Northstar 的内部域名仍由这台主机提供解析。负责迁移的工程师希望复核权威记录、邮件路由和区域传送策略，确认普通外部客户端能够从 DNS 服务中取得哪些信息。

请检查常见 DNS 记录类型，比较 UDP 与 TCP 查询行为，验证递归查询策略，并判断区域数据是否向未授权客户端公开。

~~~quiz
title: 权威名称服务器
kind: question
prompt: northstar.ttp 区域的 NS 记录指向哪个名称服务器？
answer: "ns1.northstar.ttp."
hint: 查询区域顶点的 NS 记录。
match: trim
~~~

~~~quiz
title: SOA 管理联系人
kind: question
prompt: SOA 记录中的 responsible mailbox 对应哪个 DNS 名称？
answer: "hostmaster.northstar.ttp."
hint: 查询 SOA 记录；注意 DNS 中邮箱地址的点号表示方式。
match: trim
~~~

~~~quiz
title: 邮件路由优先级
kind: question
prompt: northstar.ttp 的 MX 记录为 mail.northstar.ttp 设置了多少优先级？
answer: "10"
hint: 查询 MX 记录并读取 preference 数值。
match: trim
~~~

~~~quiz
title: CNAME 目标
kind: question
prompt: backup.northstar.ttp 的 CNAME 指向哪个规范主机名？
answer: "files.northstar.ttp."
hint: 查询 backup 的 CNAME，而不是只查询它最终解析出的 A 记录。
match: trim
~~~

~~~quiz
title: 递归查询策略
kind: question
prompt: 向该权威 DNS 服务器查询 example.com 时，返回的 DNS 状态是什么？
answer: "REFUSED"
hint: 观察响应头中的 status；区分 REFUSED 与 NXDOMAIN。
match: trim
~~~

~~~quiz
title: 区域传送协议
kind: question
prompt: DNS AXFR 区域传送使用哪种传输协议？
answer: "TCP"
hint: 结合 AXFR 的协议要求与实际查询方式确认。
match: trim
~~~

~~~quiz
title: 区域传送标记
kind: flag
prompt: 提交你从 northstar.ttp 区域数据中取得的第一个完整标记值。
answer: "TTP{footprinting_dns_6f31c9}"
hint: 区分普通 TXT 查询与完整 AXFR 区域传送。
match: trim
~~~

~~~quiz
title: 迁移记录标记
kind: flag
prompt: 提交区域数据中 _migration TXT 记录保存的完整标记值。
answer: "TTP{footprinting_dns_private_2a84c1}"
hint: 检查 AXFR 返回的所有 TXT 记录，不要只关注区域顶点。
match: trim
~~~
