---
category: Web Security
tags:
  - Info Disclosure
  - SSTI
summary: "一篇文章发布前，编辑需要进入内容管理区。"
level: hard
lab: race
---

# 内容发布

Race 的编辑在后台维护网站内容。读者看到的是已经发布的页面，更新和发布工作由编辑团队负责。

访问入口为 `http://<靶机IP>/`。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交内容管理系统运行账户的完整 Flag。
answer: "TTP{c7phakkr35x7pi3i}"
match: trim
hint: 除了主页，也可以留意站点公开的状态信息、内容管理功能和它们之间的数据流。
~~~
