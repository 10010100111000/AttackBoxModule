---

category: Linux Fundamentals
tags:
  - Mass Assignment
  - Password Cracking
  - Credential Reuse
  - SSH
summary: "Facts 的内容站点和主机账户需要完成一次权限审查。"
level: easy
lab: facts
---

**访问入口：** `http://<靶机IP>:80/`。Facts 的 CMS 使用默认 Web 虚拟主机，可直接通过靶机 IP 访问，无需配置 hosts 或进行端口扫描。

Facts 是一个面向读者的知识网站。内容团队通过站点后台维护文章、用户资料与日常运营设置。请从当前分配的靶机初始状态开始，自行侦察并访问公开站点，确认普通账户的访问范围，再完成主机侧普通用户阶段的验证。题面不预先提供域名、端口清单或服务入口。

~~~quiz
title: 获取 Facts 站点管理阶段的 Flag
kind: flag
prompt: |
  提交站点管理阶段对应的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~

~~~quiz
title: 确认账户身份属性
kind: question
prompt: |
  密码更新请求中，哪个用户模型属性允许将当前账户的业务角色改为管理员？
answer: "role"
match: trim
hint: |
  检查账户资料更新请求中提交给用户模型的字段，并对照服务端允许批量更新的属性。
~~~

~~~quiz
title: 识别站点文件存储接口
kind: question
prompt: |
  站点文件系统设置中的对象存储配置采用什么兼容 API 标准？
answer: "S3"
match: trim
hint: |
  进入站点文件系统设置，查看媒体存储配置所使用的兼容 API；不要把实际存储服务商名称当作接口标准。
~~~

~~~quiz
title: 识别内部存储桶
kind: question
prompt: |
  对象存储中用于保存内部资料的 Bucket 名称是什么？
answer: "internal"
match: trim
hint: |
  使用从文件系统设置中取得的凭据列出对象存储 Bucket，并区分公开媒体 Bucket 与内部资料 Bucket。
~~~

~~~quiz
title: 确认 SSH 登录身份
kind: question
prompt: |
  使用恢复的 SSH 私钥登录后，执行 id -un 显示的 Linux 用户名是什么？
answer: "trivia"
match: trim
hint: |
  下载并恢复对象存储中的 SSH 私钥后，使用它登录目标；通过 id -un 确认当前会话的本地账户。
~~~

~~~quiz
title: 获取 Facts 主机用户阶段的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~
