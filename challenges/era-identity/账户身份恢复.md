---
category: Web Security
tags:
  - IDOR
  - Authentication Bypass
summary: 文件平台提供安全问题登录与账户资料维护功能。请检查这些流程能否确保账户变更由真正的所有者发起。
level: medium
lab: era
---

Era Storage 提供安全问题登录与账户资料维护功能。请从公开网站进入文件平台，检查账户恢复和资料更新是否始终遵循正确的身份边界，并完成身份恢复目标。

**访问入口：** `http://<靶机IP>:80/`。从首页提供的链接进入文件平台。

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
title: 文件平台账户身份标记
kind: flag
prompt: |
  提交文件平台管理区域中取得的完整身份标记。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: |
  比较账户恢复流程与资料维护流程中的身份校验，确认修改安全问题时是否验证了目标账户的归属关系。
~~~
