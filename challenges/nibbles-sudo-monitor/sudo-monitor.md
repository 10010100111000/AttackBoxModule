---
category: Linux Privilege Escalation
tags:
  - Information Disclosure
  - File Upload
  - Sudo
summary: 主机维护任务被限制为执行指定脚本。检查这项限制是否真正保护了 root 权限。
level: easy
lab: nibbles
---

这台博客主机保留着一项用于检查运行状态的维护任务。系统维护人员认为，sudo 规则已将它限制在指定脚本中。请检查应用账户与该脚本的权限关系，确认这项限制是否真正保护了 root 权限。

~~~quiz
title: 定位博客应用目录
kind: question
prompt: |
  首页 HTML 源码中的注释指向了哪个应用目录？
answer: "/nibbleblog/"
match: trim
hint: |
  检查首页原始 HTML，留意页面源码中不显示在正常页面上的信息。
~~~

~~~quiz
title: 确认 CMS 版本
kind: question
prompt: |
  Nibbleblog 公开版本文件显示的版本号是什么？提交版本号，不包含前缀 v。
answer: "4.0.3"
match: trim
hint: |
  在发现的应用目录中查看公开版本说明文件。
~~~

~~~quiz
title: 识别后台账户
kind: question
prompt: |
  Nibbleblog 用户资料中登记的管理员用户名是什么？
answer: "admin"
match: trim
hint: |
  检查应用公开的用户资料文件，区分账户标识与站点配置中的名称。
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
  管理后台中负责博客图片配置的插件名称是什么？
answer: "My Image"
match: trim
hint: |
  登录后台后检查 Plugins 列表，确认实际安装的图片管理插件。
~~~

~~~quiz
title: 确认 PHP 执行用户
kind: question
prompt: |
  通过博客应用执行系统命令后，命令实际以哪个 Linux 用户身份运行？
answer: "nibbler"
match: trim
hint: |
  通过应用的实际执行结果确认操作系统用户，不要将 Web 管理员账户与 Linux 用户混为一谈。
~~~

~~~quiz
title: 提交应用服务账户 Flag
kind: flag
prompt: |
  提交通过博客媒体管理功能取得的应用服务账户完整 Flag。
answer: "TTP{pfvw6nihaxd4vizn}"
match: trim
hint: |
  先沿着博客应用的正常管理流程取得命令执行能力，再确认该执行上下文能够读取的账户资料。
~~~

~~~quiz
title: 定位维护归档
kind: question
prompt: |
  nibbler 用户的 home 目录中，包含维护脚本的压缩归档文件名是什么？
answer: "personal.zip"
match: trim
hint: |
  列出用户 home 目录中的文件，检查尚未展开的归档内容。
~~~

~~~quiz
title: 确认 sudo 授权脚本
kind: question
prompt: |
  sudo 规则允许 nibbler 以 root 身份执行的脚本，其完整绝对路径是什么？
answer: "/home/nibbler/personal/stuff/monitor.sh"
match: trim
hint: |
  展开维护归档后，再检查 sudo -l 的输出，并核对被授权执行的完整路径。
~~~

~~~quiz
title: 提交 Root Flag
kind: flag
prompt: |
  利用主机维护任务的权限配置问题取得 root 权限，并提交完整 Flag。
answer: "TTP{yd32cufqisf4bai6}"
match: trim
hint: |
  sudo 限制的是可执行文件路径。继续检查该文件及其父目录的所有者、写权限和实际执行身份。
~~~
