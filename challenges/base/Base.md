---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - File Upload
  - Credential Reuse
  - SSH
  - Sudo
summary: BASE 企业门户最近上线了文件管理功能。看起来只是一个普通网站，背后却还有一台值得多看几眼的主机。
level: easy
lab: base
---

客户把一张门禁卡和一台服务器的地址发给了你。

“这是我们新上线的 BASE 门户。网站部分已经验收过了，服务器也一直运行正常。你帮忙看看还有没有遗漏，报告不用太长。”

客户只留下了目标主机的地址，其他资料一概没有。看起来，得先弄清楚这套门户和主机之间的关系。

~~~quiz
title: 编辑器遗留文件
kind: question
prompt: |
  登录目录中暴露的 Vim 交换文件使用什么扩展名？
answer: ".swp"
hint: |
  查看登录目录中的文件列表，留意是否存在与正常 PHP 页面相关的编辑器临时文件。
match: trim
~~~

~~~quiz
title: 登录凭据比较函数
kind: question
prompt: |
  登录处理程序使用哪个 PHP 函数比较用户名和密码？
answer: "strcmp"
hint: |
  读取发现的编辑器临时文件，检查登录处理程序如何比较用户提交的用户名和密码。
match: trim
~~~

~~~quiz
title: 参数类型不匹配时的返回值
kind: question
prompt: |
  在靶机使用的 PHP 7.2 中，strcmp() 收到数组参数而不是字符串时返回什么值？
answer: "NULL"
hint: |
  结合 PHP 版本，确认参数类型不符合函数要求时的处理结果。
match: trim
~~~

~~~quiz
title: 文件上传保存位置
kind: question
prompt: |
  文件上传处理程序将上传内容保存到哪个 Web 路径？
answer: "/_uploaded/"
hint: |
  留意上传处理程序如何构造文件保存位置。
match: trim
~~~

~~~quiz
title: Web 服务运行账户
kind: question
prompt: |
  通过上传的 PHP 文件执行命令时，命令实际以哪个系统账户运行？
answer: "www-data"
hint: |
  通过实际执行结果确认命令的有效身份，不要仅根据页面显示的用户名判断。
match: trim
~~~

~~~quiz
title: 获取 Web Flag
kind: flag
prompt: |
  提交 Web 服务账户能够读取的完整 Web Flag。
answer: "TTP{zjbkiklumz5m5ffs}"
match: trim
hint: |
  确认命令执行后的实际身份，并检查该账户能够访问的应用运行资料。
~~~

~~~quiz
title: 凭据复用账户
kind: question
prompt: |
  Web 应用配置中发现的密码被哪个本地账户复用？
answer: "john"
hint: |
  将应用配置中发现的凭据与主机上的本地账户进行核对。
match: trim
~~~

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  通过 SSH 登录 john 后，提交其用户主目录中的完整 User Flag。
answer: "TTP{vt54hrftxqqnvy6s}"
match: trim
hint: |
  验证发现的凭据能否用于远程登录，并检查该账户能够读取的个人资料。
~~~

~~~quiz
title: sudo 授权程序
kind: question
prompt: |
  john 可以通过 sudo 执行哪个程序？
answer: "/usr/bin/find"
hint: |
  检查 john 当前可用的 sudo 授权。
match: trim
~~~

~~~quiz
title: find 命令执行选项
kind: question
prompt: |
  GNU find 使用哪个选项执行外部命令？
answer: "-exec"
hint: |
  查看 find 的手册页，留意它支持哪些执行动作。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{zl2y4qmfuludzv2s}"
match: trim
hint: |
  重新检查 john 获得的 sudo 权限，研究被授权程序如何处理搜索结果和外部命令。
~~~
