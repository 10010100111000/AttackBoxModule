---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Path Traversal
  - SSH
summary: "分析工作结束后，实验室还要保证这台服务器持续运行。"
level: easy
lab: chemistry
---

# 分析平台运维

研究人员把晶体结构文件交给 CIF Analyzer 处理。每个人都可以在自己的工作区里查看分析结果。

访问入口为 `http://<靶机IP>:5000/`。

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{zjwn4c7n6jic7uk2}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{4wits3fcdmie46uh}"
match: trim
~~~
