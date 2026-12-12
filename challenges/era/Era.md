---
category: Linux Privilege Escalation
tags:
  - FTP
  - SSH
summary: 设计工作室需要核对文件归档、账户管理和主机维护三项工作的授权。
level: medium
lab: era
---

设计工作室把客户资料归档后交给项目成员查阅。文件平台、资料传输和主机维护分别由不同人员负责。

请按归档资料、平台管理区、部署资料、普通用户和系统管理员五个目标分别提交 Flag。

~~~quiz
title: Archive Access Flag
kind: flag
prompt: |
  提交文件平台归档材料中的完整 Archive Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 比较文件展示的业务范围与实际可访问范围。
~~~


~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  提交文件平台管理员业务区域中的完整 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 观察账户维护操作与身份之间的关联。
~~~


~~~quiz
title: Credential Discovery Flag
kind: flag
prompt: |
  提交文件传输服务部署资料中的完整 FTP Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: 比较不同业务服务的账户使用范围。
~~~


~~~quiz
title: Local Access Flag
kind: flag
prompt: |
  提交主机普通系统用户持有的完整 User Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: 留意文件平台功能和主机访问之间的关系。
~~~


~~~quiz
title: Signature Audit Flag
kind: flag
prompt: |
  提交主机系统管理员持有的完整 Root Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: 比较维护功能的检查结果与其信任的内容。
~~~
