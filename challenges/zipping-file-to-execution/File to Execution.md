---
category: Web Security
tags:
  - SQLi
  - LFI
summary: 从商品详情与页面内容加载流程开始，评估服务端数据和文件处理之间的边界。
level: hard
lab: zipping
---

请从 Zipping Watches 的公开商城开始，完成一次完整的 Web 安全评估。关注商品数据如何被读取，以及应用如何加载并处理页面内容。

**访问入口：** http://<TARGET_IP>:8080/

本题的目标是验证商品查询、数据库文件操作与页面内容加载之间的安全边界，并取得 Web 服务运行账户可访问的 Flag。

```quiz
title: File to Execution
kind: flag
prompt: |
  提交 Web 服务运行账户持有的完整 Flag。
hint: |
  从商品详情请求的输入边界开始，检查数据库账户能够执行的文件操作，以及页面加载逻辑如何选择服务器端文件。
answer: "TTP{m7q2v5k3n6p4x2az}"
match: trim
```
