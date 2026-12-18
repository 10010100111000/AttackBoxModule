---
category: Linux Fundamentals
tags:
  - IDOR
  - Password Cracking
  - Credential Reuse
  - FTP
summary: 一份历史网站归档可能保留着旧版部署资料。请确认其中的账户信息是否仍能访问文件传输服务。
level: medium
lab: era
---

设计工作室准备整理旧版部署资料，但不确定历史归档中是否仍保留可用于其他服务的账户信息。请从目标初始状态开始，检查归档资料与文件传输服务之间的联系，并取得部署审计材料中的标记。

~~~quiz
title: 归档资料访问标记
kind: flag
prompt: |
  提交文件平台归档材料中取得的完整 Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: |
  比较文件列表中可见的记录与下载接口返回的文件，留意请求中的对象编号是否受到当前账户范围限制。
~~~

~~~quiz
title: 部署服务凭据标记
kind: flag
prompt: |
  提交文件传输服务部署资料中取得的完整 Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: |
  从历史归档中的账户资料入手，验证恢复出的凭据能否访问其他服务，再检查该服务提供的部署信息。
~~~
