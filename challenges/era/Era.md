---
category: Linux Privilege Escalation
tags:
  - IDOR
  - Authentication Bypass
  - Password Cracking
  - Credential Reuse
  - FTP
  - SSH
  - SUID
  - Cron
summary: 设计工作室的文件平台连接着文件传输与主机运维服务。请从公开业务开始，评估这些系统之间的身份与权限边界。
level: medium
lab: era
---

设计工作室使用 Era Storage 管理团队资料，并依赖独立服务处理部署与主机运维。请从平台提供的初始目标开始，独立评估这些系统之间的身份与权限边界，最终取得目标系统的 root 权限。

~~~quiz
title: 归档资料访问标记
kind: flag
prompt: |
  提交文件平台归档材料中取得的完整 Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: |
  留意文件列表中的编号与当前账户拥有的资料范围，验证下载请求是否真正检查了归属关系。
~~~

~~~quiz
title: 部署服务凭据标记
kind: flag
prompt: |
  提交文件传输服务部署资料中取得的完整 Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: |
  从可恢复的历史资料中检查账户信息，再验证这些凭据是否能访问其他服务。
~~~

~~~quiz
title: 文件平台账户身份标记
kind: flag
prompt: |
  提交文件平台管理区域中取得的完整身份标记。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: |
  比较账户恢复流程与资料维护流程中的身份校验，确认修改安全问题时是否验证了目标账户的归属关系。
~~~

~~~quiz
title: 普通系统用户访问标记
kind: flag
prompt: |
  提交目标主机普通系统用户持有的完整 User Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: |
  结合部署资料中的 PHP 扩展信息与文件预览行为，判断服务器如何处理不同的流协议。
~~~

~~~quiz
title: root 用户的系统访问标记
kind: flag
prompt: |
  取得目标主机 root 权限后，提交完整 Root Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: |
  关注周期性维护程序的权限与完整性验证边界，确认校验结果是否能约束实际执行的程序。
~~~
