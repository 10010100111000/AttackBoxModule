---
summary: 调查一台 Linux 主机的实际运行环境，取得普通用户权限并完成系统提权。
level: easy
lab: underpass
---

# Underpass

目标是一台负责内部业务的 Linux 主机。你的任务是独立识别暴露的服务、理解业务系统与本地账户之间的关系，最终取得普通用户与管理员权限。

请从常规信息收集开始。目标地址以当前实验实例为准；题目不会预先给出技术栈、后台路径或完整利用顺序。两项 Flag 使用**同一台主机**，可以分别提交，不需要启动第二个靶机。

~~~quiz
title: User Flag
kind: flag
prompt: |
  调查目标主机，取得普通 Linux 用户权限，读取该用户主目录下的 `user.txt`，提交其中的 Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 把 UDP 也纳入枚举，留意系统描述、主机名和联系人等信息，再将这些线索与公开管理页面联系起来。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  在普通用户访问建立后，审查主机配置与授权，提交系统最高权限阶段的完整 Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 取得普通用户会话后检查 sudo 授权；重点理解被允许启动的终端服务端程序，以及它如何建立独立的网络会话。
~~~
