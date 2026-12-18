---
category: Web Security
tags:
  - SQLi
summary: 库存页面允许用户查看竞拍所得物品。请检查查询条件是否真正限制了账户能够读取的数据。
level: medium
lab: gavel
---

Gavel 竞拍平台为注册用户提供库存查询功能。请检查库存查询如何处理用户提交的筛选与排序条件，确认账户数据是否受到正确保护，并取得库存审计记录。

**访问入口：** `http://<靶机IP>/`

~~~quiz
title: 网站源码历史目录
kind: question
prompt: |
  网站公开暴露的哪个 Git 元数据目录可以用于恢复应用源码历史？
answer: "/.git/"
match: trim
hint: |
  检查网站根目录中常见的版本控制元数据位置，并确认其中的 HEAD 文件是否能够读取。
~~~

~~~quiz
title: 库存查询页面
kind: question
prompt: |
  哪个 PHP 页面负责显示当前用户的库存？
answer: "/inventory.php"
match: trim
hint: |
  登录普通账户后打开库存页面，观察浏览器地址栏中的路径。
~~~

~~~quiz
title: 库存排序参数
kind: question
prompt: |
  库存页面使用哪个请求参数选择排序列？
answer: "sort"
match: trim
hint: |
  查看库存页面的排序表单，留意提交时使用的参数名称。
~~~

~~~quiz
title: PDO 模拟预处理配置
kind: question
prompt: |
  数据库连接中，启用模拟预处理语句的 PDO 属性常量是什么？
answer: "PDO::ATTR_EMULATE_PREPARES"
match: trim
hint: |
  检查应用数据库连接选项，区分预处理模式与错误处理模式。
~~~

~~~quiz
title: 竞拍库存审计记录
kind: flag
prompt: |
  提交通过库存查询取得的完整审计记录 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  对照排序列与账户标识在查询中的处理方式，检查查询结果是否始终局限于当前账户。
~~~
