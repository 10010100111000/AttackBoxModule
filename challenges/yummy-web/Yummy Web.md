---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQLi
summary: "客人手里有一份订位确认，餐厅也要为这桌客人安排接待。"
level: hard
lab: yummy
---

# 餐桌预订

在 Yummy 订好餐桌后，客人可以回到个人页面查看预约。餐厅员工根据当天的预约安排座位，并给下一班同事留下交接备注。

访问入口为 `http://<靶机IP>/`。

~~~quiz
title: 预订网站
kind: flag
prompt: |
  提交预订网站的 Web 标记文件中的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  先完成注册、登录和预订，再观察日历提醒下载流程中的重定向请求。
~~~

~~~quiz
title: 最终提交 · 员工交接备注
kind: flag
prompt: |
  请核对餐厅数据库中的员工交接备注，提交其中的完整 Flag。
answer: "TTP{b6e1d7c9a4f20385}"
match: trim
hint: |
  检查登录会话的认证方式，再观察员工预订管理页面如何处理排序请求。
~~~
