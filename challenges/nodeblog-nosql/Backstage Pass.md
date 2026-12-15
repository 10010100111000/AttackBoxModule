---
category: Web Security
tags:
  - NoSQLi
summary: 一篇对外开放的社区博客，将部分编辑内容留给作者查看。
level: easy
lab: nodeblog
---

NodeBlog 是一个开放浏览的社区博客。访客可以阅读公开文章，作者登录后则能进入编辑区域。

请从公开首页开始，检查作者访问流程，并取得受限内容中保存的 Flag。

**访问入口：** http://<TARGET_IP>:5000/

```quiz
title: Flag 01 — Staff Notes
kind: flag
prompt: |
  提交受限编辑内容中保存的完整 Flag。
answer: "TTP{y6txbhboebhld66l}"
match: trim
hint: |
  先观察登录请求的 Content-Type 和请求体结构。比较普通表单字段与 JSON 中同名字段的类型差异，确认服务端是否把客户端提供的对象直接交给数据库查询。
```
