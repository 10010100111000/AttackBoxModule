---
category: Linux Fundamentals
tags:
  - IDOR
  - Password Cracking
  - Credential Reuse
  - FTP
  - SSH
summary: 文件平台的历史资料与主机账户之间存在联系。请确认这些信息是否会影响普通系统用户的访问安全。
level: medium
lab: era
---

设计工作室的文件平台与主机服务共享部分账户资料。请从目标初始状态开始调查，确认应用侧可恢复的信息是否能够建立普通系统用户访问，并取得相应的 User Flag。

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
  结合服务端部署资料与文件预览行为，观察不同协议标识是否会改变服务器读取文件的方式。
~~~
