---
category: Linux Privilege Escalation
level: medium
lab: htb-mango
summary: 一台订单主机同时运行着公开站点和内部登录应用。检查应用认证、账户之间的凭据关系，以及本地 Java 工具的权限配置，找出通往最高权限的路径。
tags:
  - NoSQLi
  - Credential Reuse
  - SSH
  - SUID
---

这台主机对外只展示了几个普通服务。订单系统的登录行为、不同本地账户之间的关系，以及一款 Java 工具的文件权限，都值得多看几眼。完成调查，确认每个权限边界是否真的能够被突破。

如果发现证书或主机名线索，请按靶场环境配置必要的域名映射。

~~~quiz
title: 订单站点使用的数据库
kind: question
prompt: |
  公开的 Composer 依赖信息指向哪一种数据库？
answer: "MongoDB"
hint: |
  检查订单站点公开的 Composer 安装信息，留意数据库相关的依赖名称。
match: trim
~~~

~~~quiz
title: 认证查询操作符
kind: question
prompt: |
  哪个 MongoDB 查询操作符可以让字段匹配不等于指定值的记录？
answer: "$ne"
hint: |
  观察表单字段被解析为嵌套结构后，查询条件发生了什么变化。
match: trim
~~~

~~~quiz
title: 订单系统内部参考值
kind: flag
prompt: |
  进入受保护的订单页面后，提交页面显示的完整内部服务参考值。
answer: "TTP{mngowebx7k2p4q6r}"
hint: |
  建立有效登录会话后，检查订单页面返回的业务信息。
match: trim
~~~

~~~quiz
title: SSH 登录账户
kind: question
prompt: |
  从外部通过 SSH 登录后，最初获得访问权限的本地账户是什么？
answer: "mango"
hint: |
  将恢复的凭据与主机允许远程登录的账户进行核对。
match: trim
~~~

~~~quiz
title: 本地账户 UID
kind: question
prompt: |
  切换到 admin 账户后，whoami 以外的身份信息显示其 UID 是多少？
answer: "4000000000"
hint: |
  使用 id 查看完整身份信息，注意 UID 与用户名并不相同。
match: trim
~~~

~~~quiz
title: admin 用户目录中的证明
kind: flag
prompt: |
  取得 admin 的本地账户访问权限后，提交其主目录中的完整 User Flag。
answer: "TTP{mngousr2p4q6r7st}"
hint: |
  确认当前身份及其主目录，再检查该账户能够读取的文件。
match: trim
~~~

~~~quiz
title: Java 工具权限模式
kind: question
prompt: |
  本地 jjs 可执行文件的权限模式是什么？
answer: "6754"
hint: |
  检查文件的所有者、所属组以及特殊权限位。
match: trim
~~~

~~~quiz
title: Root 权限证明
kind: flag
prompt: |
  利用本地权限配置取得 root 权限后，提交 /root/root.txt 中的完整 Root Flag。
answer: "TTP{mngoroot4q6r7s2p}"
hint: |
  研究 jjs 的实际运行身份，以及它对 root 所有文件的访问能力。
match: trim
~~~
