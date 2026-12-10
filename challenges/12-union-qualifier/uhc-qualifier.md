---
summary: 一场资格赛只接受数据库中已有的选手记录。检查普通查询的响应差异，理解结果列结构并完成资格验证。
level: medium
lab: union
---

# 场景

UHC November Qualifiers 正在接受选手资格检查。网站会根据提交的选手名称返回不同结果，只有已经登记的选手会被识别为重复报名。

请从公开页面和正常查询开始，分析资格检查服务如何获取选手记录。

# 任务

调查资格检查功能，找到数据库中用于完成资格验证的 UHC Token，并提交 Flag。

~~~quiz
title: UHC Qualifier
kind: flag
prompt: |
  从公开的选手资格查询开始调查，取得数据库中的 UHC Token 并提交。
answer: "UHC{a22c70eda421a5a85a717e713de61e91}"
match: trim
hint: 比较已登记与未登记选手的响应。注意查询结果的列数，以及服务端如何处理特殊输入。
~~~
