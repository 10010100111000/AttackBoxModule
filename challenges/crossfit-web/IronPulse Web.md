---
category: Web Security
tags:
  - XSS
  - CORS
  - CSRF
summary: "想了解健身课程的访客可以给 IronPulse 留言。"
level: hard
lab: crossfit
---

# 访客咨询

IronPulse 通过官网介绍健身课程，接收访客咨询。会员和工作人员还会用它处理日常训练事务。

访问入口为 `http://gym.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交 IronPulse 网站服务账户持有的完整 Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
match: trim
~~~
