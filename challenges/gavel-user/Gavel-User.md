---
summary: "成交的物品应当出现在买家的个人库存里。"
level: medium
lab: gavel
---

# 会员账户

Gavel 的会员可以浏览拍品、出价竞拍，并在个人库存中查看自己拍下的物品。

```quiz
title: 库存记录
kind: flag
prompt: |
  提交竞拍库存审计记录中的完整 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: 比较正常库存浏览时各项功能的业务表现。
```

```quiz
title: 竞拍服务账户
kind: flag
prompt: |
  提交竞拍网站运行账户持有的完整 Flag。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: 留意竞拍管理操作何时影响实际业务结果。
```

```quiz
title: 最终提交 · 普通用户
kind: flag
prompt: |
  提交竞拍系统普通用户账户持有的完整 Flag。
answer: "TTP{gavelcusr2m4p7xy}"
match: trim
hint: 区分应用中的身份和主机上的身份。
```
