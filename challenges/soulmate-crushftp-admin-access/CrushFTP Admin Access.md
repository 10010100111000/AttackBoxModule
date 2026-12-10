---
category: Web Security
tags:
  - Authentication Bypass
summary: "文件门户用于团队协作，其管理功能是否仅对授权人员开放？"
level: medium
lab: soulmate
---

Soulmate 的社区主站之外还有文件协作业务。请调查文件门户的访问方式和账户权限，完成文件服务管理区的审查。

此练习只考察文件服务管理目标，可以在其他专项练习中复用本阶段成果。

~~~quiz
title: 获取文件服务管理区的 Flag
kind: flag
prompt: |
  提交文件服务管理区对应的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: 比较普通访问与管理功能的授权条件。
~~~
