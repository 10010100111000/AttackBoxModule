---
category: Linux Fundamentals
tags:
  - Mass Assignment
  - Password Cracking
  - Credential Reuse
  - SSH
summary: Facts 内容团队使用的站点与主机服务需要进行一次访问安全检查。
level: easy
lab: facts
---

Facts 是一个面向读者的知识网站。请从目标初始状态开始检查账户与资料管理功能，确认站点访问是否会影响主机普通用户的权限，并取得相应的 User Flag。

~~~quiz
title: 站点管理配置访问标记
kind: flag
prompt: |
  提交通过站点账户资料管理流程取得的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
hint: |
  对比更新账户资料前后的权限表现，确认站点是否限制了普通账户能够修改的属性范围。
~~~

~~~quiz
title: 确认账户身份属性
kind: question
prompt: |
  根据账户资料更新流程，提交决定账户业务身份的属性名。
answer: "role"
match: trim
hint: |
  检查账户资料更新请求中的字段，并观察哪些属性会影响账户在站点中的实际权限。
~~~

~~~quiz
title: 识别站点文件存储接口
kind: question
prompt: |
  根据文件服务的实际请求，提交该服务采用的对象存储接口标准名称。
answer: "S3"
match: trim
hint: |
  从站点后台的文件存储设置或相关请求中确认对象存储采用的接口标准。
~~~

~~~quiz
title: 确认内部资料的存储分区
kind: question
prompt: |
  提交你在对象存储审查中确认的内部容器标识。
answer: "internal"
match: trim
hint: |
  检查对象存储中不同容器的用途，区分公开内容与内部资料。
~~~

~~~quiz
title: 确认 SSH 登录身份
kind: question
prompt: |
  提交你在主机侧访问验证中观察到的普通 Linux 账户名。
answer: "trivia"
match: trim
hint: |
  结合恢复出的服务端账户资料，确认哪一个本地 Linux 用户能够进行远程登录。
~~~

~~~quiz
title: 普通系统用户访问标记
kind: flag
prompt: |
  提交主机普通系统用户阶段对应的完整 User Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
hint: |
  验证恢复出的凭据是否也被主机账户使用，并在登录后确认当前普通用户身份。
~~~
