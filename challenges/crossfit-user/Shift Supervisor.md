---
category: Linux Fundamentals
tags:
  - Password Cracking
  - SSH
summary: IronPulse 的网站运营与主机账户维护由不同流程承担，请评估两者之间的身份边界。
level: hard
lab: crossfit
---

IronPulse Performance Club 使用网站处理会员业务，并由主机账户维护相关服务。请从目标初始状态开始，独立完成必要调查与利用，最终取得目标主机上的普通用户权限。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交通过 IronPulse 网站业务流程取得的完整 Web Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
hint: 先调查会员留言与内部复核流程，确认网站服务账户的执行边界。
match: trim
~~~

~~~quiz
title: 普通用户的访问标记
kind: flag
prompt: |
  请提交通过本题取得的普通用户权限下的完整 Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
hint: 检查网站相关部署资料中与主机身份验证有关的信息，并确认这些信息是否也适用于主机账户登录。
match: trim
~~~
