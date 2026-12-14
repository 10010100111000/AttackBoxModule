---
summary: "企业介绍站点背后还有日常运营业务，请确认其业务记录的访问边界。"
level: medium
lab: trick
---

你获得了一台企业业务服务器的目标 IP。请从公开 Web 服务开始了解该企业的业务入口，并完成薪资业务记录的访问审查。

**访问入口：** `http://<靶机IP>:80/`。初始公开站点可以直接通过目标 IP 访问；后续发现需要域名访问的业务主机名时，再自行添加对应 hosts 映射。不要预先添加未发现的业务子域名。

```quiz
title: 获取薪资业务记录的 Flag
kind: flag
prompt: |
  提交薪资业务记录中保存的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
hint: 先了解对外服务和业务入口，再比较正常登录的处理结果。
```
