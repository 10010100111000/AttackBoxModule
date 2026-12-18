---
category: Linux Fundamentals
tags:
  - DNS
summary: 目标网络区域可能包含未公开的资产记录，请确认其对外暴露范围。
level: easy
lab: cronos
---

请从目标初始状态开始，调查目标网络资产信息并确认是否存在对外暴露的数据，最终提交对应 Flag。

~~~quiz
title: 网络资产记录的访问标记
kind: flag
prompt: |
  请提交目标 DNS 区域中保存的完整 Flag。
answer: "TTP{cctbjjzdoohnkagq}"
match: trim
hint: |
  识别目标权威区域，确认是否能读取未公开的记录。
~~~
