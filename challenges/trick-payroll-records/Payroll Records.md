---
summary: "企业介绍站点背后还有日常运营业务，请确认其业务记录的访问边界。"
level: medium
lab: trick
---

你获得了一台企业业务服务器的目标 IP。请从对外服务开始了解该企业的业务入口，并完成薪资业务记录的访问审查。

访问初始站点前，在 AttackBox 的 hosts 文件中将 `trick.test` 映射到平台提供的目标 IP，然后打开 `http://trick.test/`。后续发现的本地业务主机名也应映射到同一个目标 IP。

```quiz
title: 获取薪资业务记录的 Flag
kind: flag
prompt: |
  提交薪资业务记录中保存的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
hint: 先了解对外服务和业务入口，再比较正常登录的处理结果。
```
