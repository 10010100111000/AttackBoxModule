---
category: Linux Fundamentals
summary: Forge 的文件协作和主机账户需要保持适当隔离，请审查普通系统用户的访问边界。
level: medium
lab: forge
tags:
  - SSRF
  - FTP
  - SSH
---

# SSH Foothold

Forge 同时承担文件协作和主机运维任务。请从平台提供的目标开始调查，检查内部文件服务与主机账户之间的访问边界，并验证是否能够取得普通系统用户的访问权限。

~~~quiz
title: 内部运营记录
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 比较公开业务与内部资源的访问范围。
~~~

~~~quiz
title: 文件资料记录
kind: flag
prompt: |
  提交内部文件服务中保存的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 检查内部导入功能能够访问的文件资料。
~~~

~~~quiz
title: 主机用户记录
kind: flag
prompt: |
  提交主机普通用户持有的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 关注文件资料与 SSH 身份验证材料之间的关联。
~~~
