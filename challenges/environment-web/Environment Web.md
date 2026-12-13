---
category: Web Security
tags:
  - Auth Bypass
  - File Upload
summary: "访客想在下一次活动开始时收到通知。"
level: medium
lab: environment
---

# 网站订阅

环保组织在官网介绍近期倡议。访客可以订阅消息，会员则有自己的登录入口。

访问入口为 `http://environment.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交运行公益网站的服务账户的完整 Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 先熟悉公开页面与账户功能，再比较登录前后可见内容的变化。
~~~
