---
category: Web Security
tags:
  - Authentication Bypass
  - File Upload
summary: 从一个环境保护倡议网站开始，检查公开业务与会员资料管理之间的访问边界。
level: medium
lab: environment
---

Environment 通过环保项目网站向公众发布活动消息，会员可以维护个人资料。请检查资料管理功能是否仅允许授权操作，提交 Web 服务账户对应的 Flag。

~~~quiz
title: 环保网站的运行账户
kind: flag
prompt: |
  请提交运行会员网站的服务账户持有的完整 Web Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 先熟悉公开页面与账户功能，再比较登录前后可见内容的变化。
~~~
