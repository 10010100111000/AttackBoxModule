---
summary: "赛事应用与主机账户承担不同职责，请确认应用侧访问是否影响普通用户的安全。"
level: medium
lab: union
---

本题接续 UHC 资格验证阶段。请审查赛事应用与主机账户之间的访问边界，完成普通系统用户阶段的验证。

可以复用同一靶机前序练习已经取得的应用侧访问。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{llta4fodpet5jrox}"
match: trim
hint: 区分业务账户资料与系统账户的访问条件。
~~~
