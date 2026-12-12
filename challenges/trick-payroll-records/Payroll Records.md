---
category: Web Security
tags:
  - SQLi
summary: 企业介绍站点背后还有日常运营业务，请确认其业务记录的访问边界。
level: medium
lab: trick
---

一家企业在公开网站之外还运营着薪资业务。请核对薪资记录的访问范围，提交业务记录中的 Flag。

```quiz
title: 获取薪资业务记录的 Flag
kind: flag
prompt: |
  提交薪资业务记录中保存的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
hint: 先了解对外服务和业务入口，再比较正常登录的处理结果。
```
