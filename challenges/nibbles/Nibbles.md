---
category: Linux Privilege Escalation
tags:
  - Information Disclosure
  - File Upload
  - Sudo
summary: 从一条简单的博客欢迎信息开始，发现旧版 CMS，并审查主机维护任务的权限边界。
level: easy
lab: nibbles
---

一台小型博客服务器只展示着一条简单的欢迎信息。站点看起来没有多少内容，但它仍在运行一套完整的博客管理系统。维护人员还在主机上保留了一项用于日常检查的维护任务。

**访问入口：** `http://<靶机 IP>/`

站点首页可直接通过靶机 IP 访问。发现博客目录后，Nibbleblog 的规范 URL 使用 `nibbles.trytopwn.test`；请将该域名映射到同一靶机 IP，以保证 CMS 生成的绝对链接、Feed 和 Sitemap 正常工作。

请从公开服务开始调查，确认博客系统的实际用途与运行身份，并判断主机上的维护权限是否存在边界问题。最终目标是取得这台主机的最高权限。

~~~quiz
title: 定位博客应用目录
kind: question
prompt: |
  首页 HTML 源码中的注释指向了哪个应用目录？
answer: "/nibbleblog/"
match: trim
hint: |
  查看首页的原始 HTML，而不只是浏览器渲染后的文字；留意页面中不可见的注释内容。
~~~

~~~quiz
title: 确认 CMS 版本
kind: question
prompt: |
  Nibbleblog 公开版本文件显示的版本号是什么？提交版本号，不包含前缀 v。
answer: "4.0.3"
match: trim
hint: |
  在发现的应用目录中查看公开的版本说明文件，区分 CMS 版本与操作系统版本。
~~~

~~~quiz
title: 识别后台账户
kind: question
prompt: |
  Nibbleblog 用户资料中登记的管理员用户名是什么？
answer: "admin"
match: trim
hint: |
  检查应用公开的用户资料文件，确认其中记录的账户标识；不要把站点名称当作用户名。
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
title: 确认上传漏洞编号
kind: question
prompt: |
  Nibbleblog 4.0.3 My Image 插件认证后任意文件上传漏洞对应的 CVE 编号是什么？
answer: "CVE-2015-6967"
match: trim
hint: |
  根据产品名称、版本和插件上传行为，查找公开漏洞数据库中的对应记录。
~~~

~~~quiz
title: 识别图片管理插件
kind: question
prompt: |
  登录管理后台后，用于管理博客图片的插件名称是什么？
answer: "My Image"
match: trim
hint: |
  查看后台的 Plugins 页面，关注负责博客图片展示和配置的插件。
~~~

~~~quiz
title: 确认 PHP 执行用户
kind: question
prompt: |
  通过博客应用执行系统命令后，命令实际以哪个 Linux 用户身份运行？
answer: "nibbler"
match: trim
hint: |
  使用只读取当前身份的命令确认执行上下文；区分 CMS 管理员账户与操作系统账户。
~~~

~~~quiz
title: 提交 User Flag
kind: flag
prompt: |
  取得 nibbler 用户的命令执行权限，并提交该用户目录中的完整 Flag。
answer: "TTP{pfvw6nihaxd4vizn}"
match: trim
hint: |
  确认当前命令执行身份后，检查该用户 home 目录中可直接读取的目标文件。
~~~

~~~quiz
title: 定位维护归档
kind: question
prompt: |
  nibbler 用户的 home 目录中，包含维护脚本的压缩归档文件名是什么？
answer: "personal.zip"
match: trim
hint: |
  检查用户 home 目录中的普通文件，留意尚未展开的压缩归档。
~~~

~~~quiz
title: 确认 sudo 授权脚本
kind: question
prompt: |
  sudo 规则允许 nibbler 以 root 身份执行的脚本，其完整绝对路径是什么？
answer: "/home/nibbler/personal/stuff/monitor.sh"
match: trim
hint: |
  展开用户目录中的归档，再将其中的脚本与 sudo -l 显示的命令路径进行核对。
~~~

~~~quiz
title: 提交 Root Flag
kind: flag
prompt: |
  取得主机最高权限，并提交从 root 权限下读取的完整 Flag。
answer: "TTP{yd32cufqisf4bai6}"
match: trim
hint: |
  不要只检查 sudo 允许执行的命令路径；还要确认该路径指向的脚本由谁拥有，以及当前账户能否修改脚本内容。
~~~
