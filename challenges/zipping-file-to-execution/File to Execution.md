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

本题包含连续的服务端处理环节。最终目标是取得 Web 服务运行账户持有的 Flag。所有步骤均通过 TCP 8080 的 Web 服务完成，不包含 SSH 或 Linux Root 阶段。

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
