---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
  - SSH
  - Sudo
summary: Outbound 的系统监控工具被授予了比日常诊断更宽泛的文件系统权限。
level: easy
lab: outbound
---

Outbound 的邮件服务、主机账户与系统监控工具共同构成一条完整的安全评估路径。请从分配的靶机初始状态开始，自行侦察服务和业务入口，完成 Webmail、普通用户与系统管理员三个阶段的审查。题面不预先提供域名、端口清单、SSH 服务信息或账户凭据。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  提交邮件服务阶段对应的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: 获取 Jacob 邮箱迁移记录中的 Flag
kind: flag
prompt: |
  提交员工邮箱记录阶段对应的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~

~~~quiz
title: 获取 Jacob Linux 用户的 Flag
kind: flag
prompt: |
  提交普通 Linux 用户阶段对应的完整 Flag。
answer: "TTP{ie36nxbueaxhz7he}"
match: trim
~~~

~~~quiz
title: 获取系统 Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{r6336uwggg6ciwgr}"
match: trim
~~~
