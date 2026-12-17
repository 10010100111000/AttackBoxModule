---
category: Web Security
tags:
  - SQLi
summary: Northgate Books 提供图书目录、搜索与会员书架服务，店内采购与结算资料只应由店员查看。请检查图书检索功能的数据查询方式，取得内部采购令牌，并进一步进入店员后台取得结算复核码。
level: medium
lab: sqli-union-postgres
---

Northgate Books 是一家社区独立书店的线上目录，读者可以浏览分类、搜索图书、注册会员并维护自己的书架。书店的采购记录、供应商资料与结算备忘属于内部数据，普通读者不应看到。

请从公开的图书检索功能开始，评估它在处理搜索关键词时是否存在越界读取数据库内容的风险。先取得内部采购记录中的采购令牌，再利用同一入口获得进入店员后台所需的凭据，最终取得店内备忘中的供应商结算复核码。

~~~quiz
title: 后端数据库产品
kind: question
prompt: |
  图书搜索在构造查询时可以被关键词影响。请确认后端实际使用的数据库产品名称，填写其官方英文名称。
answer: "PostgreSQL"
match: trim
hint: |
  让搜索返回数据库自身的版本信息，或观察构造错误查询时返回的错误措辞，与常见数据库的报错风格对照。
~~~

~~~quiz
title: 搜索结果的列数
kind: question
prompt: |
  图书搜索接口返回的结果集一共有多少列？请填写数字。
answer: "6"
match: trim
hint: |
  观察正常搜索返回的 JSON 字段，或逐步增加拼接查询中的占位列，直到错误消失。
~~~

~~~quiz
title: 内部记录表名
kind: question
prompt: |
  采购令牌存放在一张不对外公开的内部记录表中。请通过数据库的系统目录枚举出这张表的名称并填写。
answer: "internal_records"
match: trim
hint: |
  PostgreSQL 的 information_schema 中记录了所有表与列的名称，可以让搜索结果把系统目录的内容带出来。
~~~

~~~quiz
title: 内部采购令牌
kind: flag
prompt: |
  提交从内部采购记录中取得的完整采购令牌。
answer: "TTP{x32rzhteosii6owi}"
match: trim
hint: |
  先确认结果集的列数与各列类型，再让拼接的查询读取内部记录表；注意数值列与文本列不能混放。
~~~

~~~quiz
title: 供应商结算复核码
kind: flag
prompt: |
  使用经同一入口取得的店员凭据登录后台，提交店内备忘中的完整供应商结算复核码。
answer: "TTP{ncjwae7eyidyzlmw}"
match: trim
hint: |
  旧系统迁移留下的数据里可能保存着店员的临时口令；枚举表结构时不要只盯着采购记录一张表。
~~~
