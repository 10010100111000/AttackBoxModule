---
summary: "哪些日常维护工作可以交给值班员工？"
level: hard
lab: trick
---

# 服务维护

Trick 的网站面向不同的使用者。访客浏览宣传页面，员工则需要处理薪资记录和相关业务资料。

访问入口为 `http://trick.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{ofyezogqp77u3gng}"
match: trim
hint: 比较维护资料的管理权限和维护操作的实际执行身份。
```
