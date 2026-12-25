---
category: Linux Privilege Escalation
level: medium
lab: htb-mango
summary: 一台旧订单服务器留下了几处不合时宜的配置。调查它对外提供的服务，并从获得的立足点继续推进，直到掌握整台主机。
tags:
  - Web
  - NoSQLi
  - Credential Reuse
  - SSH
  - SUID
---

这台主机看起来并没有什么特别之处，但服务行为和本地环境并不完全协调。请从侦察开始，沿着实际存在的权限边界继续调查，直到取得主机控制权。

订单入口使用虚拟主机 `staging-order.mango.ttp`，请先将该主机名映射到靶机地址；HTTPS 证书也会提供这一线索。

Analytics 页面使用短主机名 `m.ttp`，访问前也需要将它映射到靶机地址。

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
answer: "TTP{mango2c4d6f7k3p5}"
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
answer: "TTP{admin2b4c6d7e3f5}"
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
answer: "TTP{root2a3b4c5d6e7f}"
hint: |
  研究 jjs 的实际运行身份，以及它对 root 所有文件的访问能力。
match: trim
~~~
