---
category: Web Security
tags:
  - File Upload
summary: "站长准备给博客换一张配图。"
level: easy
lab: nibbles
---

# 博客配图

打开 Nibbles，最先看到的只有一句问候。站长还在这台服务器上维护着自己的小博客。

网站使用 HTTP，端口为 `80`。

~~~quiz
title: 博客版本
kind: question
prompt: |
  博客的版本说明中列出的完整版本号是什么？省略开头的 v。
answer: "4.0.3"
match: trim
hint: |
  请填写博客软件的版本，保留各段数字之间的点。
~~~

~~~quiz
title: 博客配图
kind: question
prompt: |
  博客后台用于设置站点配图的插件叫什么？请保留原名中的空格。
answer: "My Image"
match: trim
hint: |
  区分站点配图与单篇文章中插入的图片。
~~~

~~~quiz
title: 博客服务的系统账户
kind: question
prompt: |
  处理博客 PHP 请求的进程属于哪个 Linux 账户？
answer: "nibbler"
match: trim
hint: |
  博客管理员是应用角色，运行 PHP 的进程另有系统身份。
~~~

~~~quiz
title: 最终提交 · 博客运行账户
kind: flag
prompt: |
  提交博客运行账户持有的完整 Flag。
answer: "TTP{pfvw6nihaxd4vizn}"
match: trim
hint: |
  请区分管理博客内容的账户和运行博客程序的系统账户。
~~~
