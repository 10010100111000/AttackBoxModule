---
summary: "公司通过宣传页面向访客介绍业务。"
level: medium
lab: trick
---

# 宣传站点

Trick 的网站面向不同的使用者。访客浏览宣传页面，员工则需要处理薪资记录和相关业务资料。

访问入口为 `http://trick.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
hint: 观察正常页面内容的加载方式，以及站点服务的访问范围。
```
