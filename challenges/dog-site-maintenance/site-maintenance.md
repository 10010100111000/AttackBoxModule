---
summary: 从 Dog Blog 的普通 Linux 用户权限出发，调查本机授权配置并获取 Root Flag。
level: easy
lab: dog
---

# Site Maintenance

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开 HTTP 入口调查网站部署信息，恢复必要的账户凭据并建立 SSH 访问，再审查本机授权配置与管理工具，完成 Root 阶段评估。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{sfb7bixnizrr7xl2}"
match: trim
hint: 调查用户被允许以更高权限启动的已有程序。
~~~
