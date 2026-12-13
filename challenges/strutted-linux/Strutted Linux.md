---
category: Linux Privilege Escalation
tags:
  - Sudo
  - SSH
  - Linux Privesc
summary: "团队分享预览图的服务由谁维护？"
level: medium
lab: strutted
---

# 图片服务维护

设计团队用 Strutted 交换产品预览图。设计师上传图片后，把生成的链接发给同事，对方就可以直接查看。

访问入口为 `http://strutted.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{n4v6s2h5k7c3p6rd}"
match: trim
~~~
