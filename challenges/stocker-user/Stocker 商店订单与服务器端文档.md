---
category: Web Security
level: easy
lab: stocker
summary: "一间家居用品商店开放了新的库存与订单系统。检查公开站点和内部商店的交互，确认订单处理流程是否可靠。"
tags:
  - NoSQLi
  - XSS
  - Path Traversal
---

Stocker 的线上商店刚刚开放，负责维护的团队希望确认新订单系统是否按预期处理用户输入。请检查商店的登录与购买流程，并核实生成的采购单是否只包含用户本应看到的内容。

~~~quiz
title: 开发商店使用的服务端框架
kind: question
prompt: |
  根据开发站点的响应特征，识别其服务端 Web 框架。
answer: "Express"
match: trim
hint: |
  从开发站点的 HTTP 响应头和默认错误响应中寻找框架线索。
~~~

~~~quiz
title: 登录请求接受的结构化内容类型
kind: question
prompt: |
  登录接口使用哪一种 Content-Type 才会将请求正文解析为 JSON 对象？
answer: "application/json"
match: trim
hint: |
  比较表单提交与 JSON 请求在服务端的处理差异。
~~~

~~~quiz
title: 订单文档的 PDF 生成组件
kind: question
prompt: |
  从下载的采购单元数据中，哪个浏览器组件标识了实际 PDF 渲染引擎？
answer: "Chromium"
match: trim
hint: |
  检查 PDF 的 Creator 与 Producer 元数据，而不只观察页面外观。
~~~
