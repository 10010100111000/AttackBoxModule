---
category: Linux Privilege Escalation
tags:
  - Sandbox Escape
  - Password Cracking
  - Sudo
  - Credential Reuse
summary: Codify 将 JavaScript 代码执行包装成在线实验服务，安全边界是否可靠仍需验证。
level: easy
lab: codify
---

Codify 提供在线 JavaScript 实验服务。请对目标进行完整安全评估，自行发现可访问的攻击面并完成利用，最终取得目标系统的最高权限。

~~~quiz
title: 在线代码实验使用的 vm2 版本
kind: question
prompt: |
  Codify 的 About 页面显示，在线代码实验服务使用的 vm2 版本是多少？
answer: "3.9.16"
match: trim
hint: |
  在服务介绍页面核对平台说明的运行时依赖版本。
~~~

~~~quiz
title: 本地用户密码摘要算法
kind: question
prompt: |
  主机上可读取的用户数据中，目标账户的密码摘要使用哪种算法？
answer: "bcrypt"
match: trim
hint: |
  检查用户记录中的密码摘要格式，并与常见密码哈希格式进行比对。
~~~

~~~quiz
title: 取得目标普通用户的访问标记
kind: flag
prompt: |
  请提交通过本题取得的普通用户个人目录中 `user.txt` 文件的完整内容。
answer: "TTP{m5q7n4c2r6t3v5ka}"
match: trim
hint: |
  确认恢复出的账户凭据能否用于目标主机的远程登录，再检查该账户可访问的个人目录。
~~~

~~~quiz
title: 当前账户获准执行的命令
kind: question
prompt: |
  当前登录账户获准以 root 身份执行的备份脚本完整路径是什么？
answer: "/opt/scripts/mysql-backup.sh"
match: trim
hint: |
  查看当前账户获准以其他身份运行的命令清单。
~~~

~~~quiz
title: Bash 条件表达式的比较方式
kind: question
prompt: |
  在 Bash 的 `[[ ... == ... ]]` 条件表达式中，右侧操作数会按哪种方式解释？
answer: "Pattern Matching"
match: trim
hint: |
  查阅 Bash 对条件表达式的说明，重点关注 `[[ ]]` 中 `==` 右侧操作数的解释方式。
~~~

~~~quiz
title: 数据库客户端的密码参数
kind: question
prompt: |
  备份任务调用 MySQL 客户端时，哪个命令行选项用于传递密码？
answer: "-p"
match: trim
hint: |
  观察备份任务运行期间的客户端进程参数，留意认证信息的呈现方式。
~~~

~~~quiz
title: 取得目标系统 root 用户的个人目录内容
kind: flag
prompt: |
  请提交从目标系统 root 用户个人目录中 `root.txt` 文件取得的完整内容。
answer: "TTP{r3k6m2v5q7c4n2ta}"
match: trim
hint: |
  在确认备份任务能够正常执行后，继续核对运行时暴露的信息是否越过了本机不同身份之间的凭据边界。
~~~
