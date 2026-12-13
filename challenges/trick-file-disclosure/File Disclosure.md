---
summary: "薪资记录之外，运营团队还保存着相关审计资料。"
level: medium
lab: trick
---

# 业务资料

Trick 的网站面向不同的使用者。访客浏览宣传页面，员工则需要处理薪资记录和相关业务资料。

访问入口为 `http://trick.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 审计资料
kind: flag
prompt: |
  提交薪资系统审计材料中的完整 Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: 比较不同服务访问业务数据和运营资料时的权限范围。
```
