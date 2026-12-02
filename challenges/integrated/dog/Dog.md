---
summary: 调查一台运行真实内容管理系统的 Linux 主机，从 Web 应用开始逐步取得普通用户与管理员权限。
level: easy
lab: dog
---

# Dog

这是一台运行内容管理系统、用来分享养犬知识的 Linux 主机。请从正常浏览网站和信息收集开始，分析 Web 应用、服务与本地账户之间的关系。

这两项 Flag 归属于同一台靶机，不需要启动第二个环境。请在取得对应权限后提交 Flag；题面不指定漏洞页面、后台路径或完整利用顺序。

~~~quiz
title: User Flag
kind: flag
prompt: |
  通过目标实际开放的功能和服务取得普通 Linux 用户权限，读取该用户主目录中的 `user.txt` 并提交 Flag。
answer: "TTP{etmgwzh2v7ygp25w}"
match: trim
hint: 观察应用配置、账户身份与系统服务之间是否存在值得调查的关联。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  在取得普通用户访问权限后，检查系统授权和管理工具，读取 `/root/root.txt` 并提交 Flag。
answer: "TTP{hnqilmbta3nghdcz}"
match: trim
hint: 重点观察本地管理工具及其授权边界。
~~~
