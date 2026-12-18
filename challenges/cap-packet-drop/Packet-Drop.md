---
category: Linux Fundamentals
tags:
  - IDOR
  - PCAP Analysis
  - FTP
  - SSH
  - Credential Reuse
summary: 网络安全仪表板保存着历史流量快照。值班人员认为这些记录没有什么特别之处，但其中一份旧快照引起了你的注意。
level: easy
lab: cap
---

**值班记录 · 23:47**

监控仪表板显示一切正常。值班人员准备下班时，却发现历史快照列表里有一条记录看起来并不属于当前会话。

他在交接消息里写道：

“我不记得自己抓过这段流量。先别删，明天再查。”

你决定先看看这份记录里到底有什么。

请从平台提供的目标开始，检查可访问的网络监控功能，并确认这份历史记录是否属于当前会话。


~~~quiz
title: 获取 Nathan 的 User Flag
kind: flag
prompt: |
  取得 Nathan 用户的完整 User Flag 并提交。
answer: "TTP{ocg7a5dd5zdd7hnq}"
match: trim
hint: |
  留意历史网络快照的归属与实际可访问范围，并检查其中记录的通信内容。
~~~
