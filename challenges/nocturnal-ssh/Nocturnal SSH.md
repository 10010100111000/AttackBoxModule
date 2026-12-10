---
summary: "应用服务和系统账户分属不同身份，站点侧访问是否会影响普通用户的账户安全？"
level: easy
lab: nocturnal
---

本题接续 Nocturnal 的应用服务执行阶段。请从已经取得的应用访问继续审查主机上的账户与资料，验证普通系统用户的访问边界。

提交主机普通用户阶段的 Flag。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{azxwrmwta65iiez3}"
match: trim
hint: 区分应用身份与系统身份，留意相关账户资料的保护方式。
```
