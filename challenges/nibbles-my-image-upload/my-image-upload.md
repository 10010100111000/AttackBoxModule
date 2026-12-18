---
category: Web Security
tags:
  - Information Disclosure
  - File Upload
summary: 博客后台提供图片管理功能。检查媒体配置流程如何处理上传文件，以及应用服务账户实际拥有的权限。
level: easy
lab: nibbles
---

**访问入口：** `http://<靶机 IP>/`

站点首页可直接通过靶机 IP 访问。发现博客目录后，CMS 使用的规范域名为 `nibbles.trytopwn.test`；请将该域名映射到靶机 IP，以保证后台跳转和绝对链接正常工作。

一套博客系统允许管理员维护站点图片。你受托检查这项媒体管理功能：从公开站点开始，识别实际运行的 CMS，调查图片配置流程，并确认应用服务账户是否会执行不可信上传内容。

~~~quiz
title: 定位博客应用目录
kind: question
prompt: |
  首页 HTML 源码中的注释指向了哪个应用目录？
answer: "/nibbleblog/"
match: trim
hint: |
  查看首页原始 HTML，留意浏览器正常显示内容之外的注释。
~~~

~~~quiz
title: 确认 CMS 版本
kind: question
prompt: |
  Nibbleblog 公开版本文件显示的版本号是什么？提交版本号，不包含前缀 v。
answer: "4.0.3"
match: trim
hint: |
  先找到博客应用目录，再查看其中公开提供的版本说明文件。
~~~

~~~quiz
title: 识别后台账户
kind: question
prompt: |
  Nibbleblog 用户资料中登记的管理员用户名是什么？
answer: "admin"
match: trim
hint: |
  查看应用公开的用户资料，确认实际登记的用户名，而不是根据登录页面猜测。
~~~


~~~quiz
title: 确认管理员口令
kind: question
prompt: |
  成功登录 Nibbleblog 管理后台时使用的密码是什么？
answer: "nibbles"
match: trim
hint: |
  确认管理员用户名后，检查是否使用了容易猜测的口令；不要假定 CMS 存在统一默认密码。
~~~

~~~quiz
title: 确认漏洞公告编号
kind: question
prompt: |
  与 Nibbleblog 4.0.3 My Image 插件认证后任意文件上传问题对应的 CVE 编号是什么？
answer: "CVE-2015-6967"
match: trim
hint: |
  使用公开漏洞数据库或厂商安全公告，按产品名称、版本和插件功能核对漏洞记录。
~~~

~~~quiz
title: 识别图片管理插件
kind: question
prompt: |
  管理后台中负责博客图片配置的插件名称是什么？
answer: "My Image"
match: trim
hint: |
  登录后检查 Plugins 列表，并打开与博客图片展示有关的插件配置。
~~~

~~~quiz
title: 确认 PHP 执行用户
kind: question
prompt: |
  通过上传的 PHP 文件执行系统命令后，命令实际以哪个 Linux 用户身份运行？
answer: "nibbler"
match: trim
hint: |
  上传后调用文件中的无害身份查询命令，观察操作系统返回的用户名。
~~~

~~~quiz
title: 提交应用服务账户 Flag
kind: flag
prompt: |
  利用博客媒体管理功能取得应用服务账户的命令执行权限，并提交该账户可读取的完整 Flag。
answer: "TTP{pfvw6nihaxd4vizn}"
match: trim
hint: |
  重点观察管理后台如何接收图片文件、服务端如何保存文件，以及保存后的文件能否通过 Web 路径访问。
~~~
