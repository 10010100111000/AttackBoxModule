---
category: Linux Privilege Escalation
tags:
  - XSS
  - SQLi
  - SSH
summary: 猫咪比赛网站、工作人员账户与主机维护流程之间的权限边界需要一次完整复核。
level: hard
lab: cat
---

The Best Cat Competition 正在征集猫咪参赛作品。请从公开业务开始，评估参赛资料审核、工作人员账户和主机维护流程之间的信任边界。

从靶机初始状态开始完成完整安全评估，依次提交网站、普通主机用户和系统管理员三个阶段的 Flag。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  请提交 Cat 网站服务账户持有的完整 Web Flag。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
hint: |
  从公开参赛和内容审核流程入手，比较普通用户提交的资料与评审流程中的处理结果。
~~~

~~~quiz
title: 赛事工作人员账户
kind: flag
prompt: |
  请提交 Cat 主机上赛事工作人员个人账户持有的完整 User Flag。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
hint: |
  关注网站与主机之间的身份边界，区分应用运行身份和工作人员的个人账户。
~~~

~~~quiz
title: 主机系统管理员
kind: flag
prompt: |
  请提交 Cat 主机系统管理员持有的完整 Root Flag。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
hint: |
  在普通用户阶段建立主机立足点后，继续检查内部维护流程及其授权范围。
~~~
