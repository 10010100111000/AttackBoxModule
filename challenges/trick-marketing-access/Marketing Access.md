---
summary: "宣传网站承载公开业务内容，站点服务与主机账户之间是否保持了应有的隔离？"
level: medium
lab: trick
---

请从分配的靶机初始状态开始，自行侦察对外服务，识别宣传站点及其业务入口，确认应用服务功能是否会影响主机普通用户的访问边界。题面不预先提供域名、端口清单或内部业务主机名。

提交主机普通用户阶段的 Flag。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
hint: 观察正常页面内容的加载方式，以及站点服务的访问范围。
```
