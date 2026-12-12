---
category: Web Security
tags:
  - SSTI
summary: 核对研究社区公开内容和会员资料的可见范围。
level: medium
lab: hacknet
---

HackNet Social 允许成员发表研究笔记、关注作者和交换消息。请评估公开内容与会员资料的可见范围，提交 Web Flag。

**访问说明** `http://hacknet.trytopwn.test/`

访问前，请在 hosts 文件中将该域名映射到目标 IP。

~~~quiz
title: 社区业务
kind: flag
prompt: |
  提交社区业务对应的完整 Flag。
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Start with the public community workflows and observe how member-provided content is handled.
~~~
