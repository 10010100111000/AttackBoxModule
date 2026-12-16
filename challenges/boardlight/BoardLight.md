---
category: Linux Privilege Escalation
tags:
  - PHP Code Injection
  - Credential Reuse
  - SSH
  - SUID
summary: 客户只给了你一台服务器的地址，并表示他们的网站和主机都运行正常。至于这份保证有多可靠，还得亲自看看。
level: easy
lab: boardlight
---

客户发来一封很短的邮件：

“我们是一家网络安全公司，自己的基础设施当然也很安全。最近准备做一次例行检查，麻烦你帮忙确认一下。”

邮件末尾只有一个目标地址，没有账户，也没有其他说明。对方似乎觉得这已经足够了。


~~~quiz
title: CRM 服务账户 Flag
kind: flag
prompt: |
  取得 Web 应用服务账户可读取的完整 Flag。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
hint: |
  从目标主机的公开服务开始调查。发现 CRM 应用后，检查其后台内容管理功能如何处理页面内容。
~~~

~~~quiz
title: larissa 用户 Flag
kind: flag
prompt: |
  取得 larissa 用户主目录中的完整 User Flag。
answer: "TTP{nlth7teztkal4ney}"
match: trim
hint: |
  检查 Web 应用实际使用的配置与主机账户之间是否存在凭据复用，再验证发现的凭据能否用于主机访问。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限，并提交完整 Root Flag。
answer: "TTP{g5lz4un5hot7pp2y}"
match: trim
hint: |
  检查主机上具有特殊权限的程序，确认其启动过程是否受到普通用户可影响内容的影响。
~~~
