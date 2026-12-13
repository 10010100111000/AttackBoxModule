---
category: Linux Fundamentals
tags:
  - DNS
summary: 核对 Cronos 对外公开的资产记录是否符合预期。
level: easy
lab: cronos
---

Cronos 正在核对对外发布的业务资产清单。请独立完成资产审查，提交 DNS Discovery Flag。

~~~quiz
title: Cronos 的域名记录
kind: flag
prompt: |
  请提交 Cronos 域名记录中包含的完整 DNS Discovery Flag。
answer: "TTP{cctbjjzdoohnkagq}"
match: trim
hint: 首先识别目标的 DNS 区域名称，再研究区域数据暴露方式。
~~~
