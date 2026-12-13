---
summary: "资格赛按国家展示报名信息，每名选手都能查到自己的记录。"
level: medium
lab: validation
---

# 报名记录

资格赛报名开始了。选手填好姓名和所在国家后，便能在报名页查看自己的参赛信息。

```quiz
title: 普通用户
kind: flag
prompt: |
  提交主机上普通用户的 Flag 文件内容。
answer: "TTP{22oalxy4necxtcu3}"
match: trim
hint: 留意一次业务操作的结果会在哪些页面再次出现。
```

```quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员的 Flag 文件内容。
answer: "TTP{mp73puyk6wk5srzi}"
match: trim
hint: 比较应用维护与系统账户之间的权限边界。
```
