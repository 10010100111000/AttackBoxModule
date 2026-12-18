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
summary: 主机维护团队依赖周期性完整性检查保护关键程序。请确认这套机制能否约束实际执行的内容。
level: hard
lab: era
---

设计工作室的主机使用周期性完整性检查保护关键运维程序。请从目标初始状态独立完成安全评估，最终取得目标系统的 root 权限。

~~~quiz
title: 归档资料访问标记
kind: flag
prompt: |
  提交文件平台归档材料中取得的完整 Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: |
  确认文件访问接口如何处理对象编号与当前身份之间的关系。
~~~

~~~quiz
title: 部署服务凭据标记
kind: flag
prompt: |
  提交文件传输服务部署资料中取得的完整 Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: |
  从归档中的账户资料继续验证其他服务的访问边界。
~~~

~~~quiz
title: 文件平台账户身份标记
kind: flag
prompt: |
  提交文件平台管理区域中取得的完整身份标记。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: |
  关注账户恢复资料的修改权限与实际会话身份是否一致。
~~~

~~~quiz
title: 普通系统用户访问标记
kind: flag
prompt: |
  提交目标主机普通系统用户持有的完整 User Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: |
  结合服务端提供的配置线索，检查文件预览行为与本地 SSH 服务之间的联系。
~~~

~~~quiz
title: root 用户的系统访问标记
kind: flag
prompt: |
  取得目标主机 root 权限后，提交完整 Root Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: |
  从周期性程序的执行身份、文件权限和完整性验证逻辑入手，确认校验结果是否能约束实际运行的程序。
~~~
