---
summary: "薪资系统中保存着员工的业务记录。"
level: medium
lab: trick
---

# 薪资记录

Trick 的网站面向不同的使用者。访客浏览宣传页面，员工则需要处理薪资记录和相关业务资料。

访问入口为 `http://trick.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 薪资记录
kind: flag
prompt: |
  提交薪资业务记录中保存的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
hint: 先了解对外服务和业务入口，再比较正常登录的处理结果。
```
