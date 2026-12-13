---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQLi
summary: "客人想在到店前确认自己的预约详情。"
level: hard
lab: yummy
---

# 餐桌预订

Yummy 的客人可以在线预订餐桌，登录后查看预约详情。餐厅员工根据这些记录安排接待。

访问入口为 `http://<靶机IP>/`。

~~~quiz
title: 预订网站
kind: flag
prompt: |
  提交与预订网站对应的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  先完成注册、登录和预订，再观察日历提醒下载流程中的重定向请求。
~~~

~~~quiz
title: 最终提交 · 业务数据库
kind: flag
prompt: |
  提交业务数据库中的完整 Flag。
answer: "TTP{b6e1d7c9a4f20385}"
match: trim
hint: |
  检查登录会话的认证方式，再观察员工预订管理页面如何处理排序请求。
~~~
