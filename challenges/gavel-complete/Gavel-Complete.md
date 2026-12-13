---
summary: "从出价到成交，谁在维护拍卖平台的日常运转？"
level: hard
lab: gavel
---

# 拍卖平台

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
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{gavelcusr2m4p7xy}"
match: trim
hint: 区分应用中的身份和主机上的身份。
```

```quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{gaveldroot2m4p7x}"
match: trim
hint: 检查日常维护功能的授权范围与处理结果。
```
