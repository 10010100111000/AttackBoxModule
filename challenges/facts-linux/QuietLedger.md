---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - SSH
  - Sudo
summary: "编辑负责发布趣味知识，运维人员负责照看整套出版系统。"
level: easy
lab: facts
---

# 网站运维

Facts 是一个分享趣味知识的网站。读者可以浏览文章、注册账户和编辑个人资料。编辑负责整理文章，管理站点内容。

~~~quiz
title: 内容管理后台
kind: flag
prompt: |
  提交内容管理后台中的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~

~~~quiz
title: 文件权限的适用范围
kind: question
prompt: |
  普通文件的权限为 0644。用户既不是文件所有者，也不属于文件所属组。按传统 Unix 权限模型，该用户适用哪一类权限？请填写英文单数。
answer: "other"
match: ignore-case
hint: |
  三个权限位组分别对应所有者、所属组和其余用户。
~~~

~~~quiz
title: 维护程序路径
kind: question
prompt: |
  维护策略中列出的程序绝对路径是什么？只填路径，不含参数。
answer: "/usr/bin/facter"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{aveh3v5kt4iqqatx}"
match: trim
~~~
