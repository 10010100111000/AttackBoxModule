---
category: Web Security
tags:
  - SQLi
  - LFI
summary: 从商品详情与页面内容加载流程开始，评估服务端数据和文件处理之间的边界。
level: hard
lab: zipping
---

Zipping Watches 的商品详情页会读取商品数据，并根据请求内容加载页面。请沿着商品展示流程检查服务端数据处理与页面加载之间的边界，取得最终可访问的 Flag。

**访问入口：** http://<TARGET_IP>:8080/

```quiz
title: File to Execution
kind: flag
prompt: |
  提交 Web 服务运行账户持有的完整 Flag。
hint: |
  在确认商品查询存在异常后，继续关注数据库与页面加载功能之间的数据流，判断可控数据是否会影响服务器端文件的处理。
answer: "TTP{m7q2v5k3n6p4x2az}"
match: trim
```
