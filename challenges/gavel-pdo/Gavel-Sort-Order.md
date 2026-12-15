---
category: Web Security
tags:
  - SQLi
  - PDO
  - Source Code Review
summary: 竞拍平台的库存页面允许用户选择排序方式，请检查库存查询是否正确隔离列名与账户参数。
level: medium
lab: gavel
---

# Gavel — Sort Order

Gavel 提供公开的竞拍和库存浏览功能。请从网站入口开始，检查库存查询及账户数据的访问边界，取得库存审计记录。

将靶机 IP 映射到 `gavel.htb` 后访问网站。

~~~quiz
title: 定位库存页面
kind: question
prompt: |
  哪个 PHP 页面负责显示当前用户的库存，并接收排序参数？
answer: "/inventory.php"
match: trim
hint: |
  登录普通账户后打开 Inventory 页面，观察浏览器地址栏中的路径，并检查对应的 PHP 文件。
~~~

~~~quiz
title: 识别排序参数
kind: question
prompt: |
  库存页面使用哪个请求参数选择要显示的排序列？
answer: "sort"
match: trim
hint: |
  查看库存页面的排序表单，并对照 inventory.php 中读取的请求参数。
~~~

~~~quiz
title: 确认 PDO 模拟预处理
kind: question
prompt: |
  数据库连接中，启用模拟预处理语句的 PDO 属性常量是什么？
answer: "PDO::ATTR_EMULATE_PREPARES"
match: trim
hint: |
  检查 includes/db.php 的 PDO 连接选项。注意区分错误处理模式与预处理语句模式。
~~~

~~~quiz
title: 获取库存审计记录的 Flag
kind: flag
prompt: |
  提交竞拍库存审计记录中的完整 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  对照 sort 列名的处理方式与 user_id 的参数绑定，分析 PDO 模拟预处理时占位符如何被解析，再通过库存页面读取审计记录。
~~~
