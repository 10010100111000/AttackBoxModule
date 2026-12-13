---
summary: "网站还未发布，客服和值班人员已经开始工作。"
level: medium
lab: htb-headless
---

# 客服平台

Headless 的新网站还在建设中，联系表单已经开放。支持团队通过后台查看访客反馈和站点运行情况。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 观察支持请求如何被处理，以及哪些身份会接触相关资料。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较系统维护工作的授权范围与实际运行环境。
~~~
