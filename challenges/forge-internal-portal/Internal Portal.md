---
category: Web Security
tags:
  - SSRF
summary: 画廊支持远程图片导入，这项公开业务是否能够接触内部运营资源？
level: medium
lab: forge
---

Forge Gallery 提供图片上传和远程导入功能。请通过正常业务了解其处理方式，审查内部管理门户的访问边界。

访问公开站点前，将 `forge.test` 映射到当前目标 IP，然后打开 `http://forge.test/`。后续实际发现的本地主机名也应映射到同一个目标 IP。

~~~quiz
title: 获取内部管理门户的 Flag
kind: flag
prompt: |
  提交内部管理门户中保存的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 比较客户端直接访问与业务服务访问资源时的条件。
~~~
