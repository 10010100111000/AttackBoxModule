---
category: Web Security
summary: "画廊支持远程图片导入，这项公开业务是否能够接触内部运营资源？"
level: medium
lab: forge
tags:
  - SSRF
---

Forge Gallery 提供图片上传和远程导入功能。请通过正常业务检查远程资源导入的访问边界，并核对内部管理门户中公开的信息。

**访问入口：** `http://<靶机IP>:80/`。直接访问公开画廊，无需 hosts 映射。

~~~quiz
title: 内部运营记录
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 比较客户端直接访问与业务服务代为访问资源时的条件。
~~~
