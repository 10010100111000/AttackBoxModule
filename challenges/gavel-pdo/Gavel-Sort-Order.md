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

Gavel 提供公开的竞拍和库存浏览功能，网站也保留了可访问的应用源码历史。请从网站入口和公开源码开始，检查库存查询及账户数据的访问边界，取得库存审计记录。

**访问入口：** `http://<靶机 IP>:80/`。Apache 只有一个 HTTP 虚拟主机，直接通过目标 IP 访问即可，无需配置 hosts 或额外域名。

~~~quiz
title: 定位公开源码历史
kind: question
prompt: |
  网站公开暴露的哪个 Git 元数据目录允许恢复应用源码历史？
answer: "/.git/"
match: trim
hint: |
  检查网站根目录下常见的隐藏版本控制元数据路径，确认 HEAD 文件是否可以直接读取。
~~~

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
