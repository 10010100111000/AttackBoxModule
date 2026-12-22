---
category: Web Security
tags:
  - File Upload
summary: PermX 的线上学习门户正在评估文件组件的访问边界，学习者需要确认公开入口背后哪些内容不应被未授权访问。
level: easy
lab: permx
---

PermX 对外提供培训官网，并在同一台主机上运行线上学习门户。本次评估从公开 Web 入口开始，重点检查学习平台的文件处理流程是否会突破服务账户边界。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: HTTP 临时重定向状态码
kind: question
prompt: |
  直接访问目标默认 HTTP 入口时，未匹配站点的虚拟主机返回什么状态码？
answer: "302"
match: trim
~~~

~~~quiz
title: 重定向目标响应头
kind: question
prompt: |
  HTTP 响应中使用哪个响应头字段告知客户端新的跳转目标？
answer: "Location"
match: ignore-case
~~~

~~~quiz
title: Chamilo 平台版本
kind: question
prompt: |
  学习门户运行的 Chamilo 平台版本号是什么？
answer: "1.11.24"
match: trim
~~~

~~~quiz
title: 未授权上传动作参数
kind: question
prompt: |
  BigUpload 组件中无需认证即可接收文件上传的 action 参数值是什么？
answer: "post-unsupported"
match: ignore-case
~~~

~~~quiz
title: Web 处理身份
kind: question
prompt: |
  上传文件并由 PHP 执行时，进程使用的是哪个本机 Web 服务账户？
answer: "www-data"
match: ignore-case
~~~

~~~quiz
title: Web 服务账户 Flag
kind: flag
prompt: |
  提交 Web 处理服务账户可读取的完整 Flag。
answer: "TTP{ch4m1l0_b1gupl04d_wwwd4t4}"
match: trim
hint: |
  从默认入口的状态码和跳转信息入手，枚举可能的虚拟主机并识别学习门户。检查平台公开文档与文件组件，确认上传接口是否存在认证缺失，再查看 Web 进程身份能够读取的私有记录。
~~~
