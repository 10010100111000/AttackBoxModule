---
category: Linux Privilege Escalation
tags:
  - HTTP Host Header
  - Web Cache Deception
  - Credential Reuse
  - SSH
  - Sudo
summary: Forgot Helpdesk 的支持业务与主机安全审查工具共享同一套基础设施，请检查从 Web 业务到本地权限边界的安全问题。
level: medium
lab: forgot
---

Forgot Helpdesk 为员工提供账户恢复、工单跟踪和内部支持，主机上还运行着用于处理安全审查数据的维护工具。请从目标初始状态开始进行完整安全评估，调查应用与主机之间的信任边界，最终取得目标系统的 root 权限。

~~~quiz
title: 密码恢复链接使用的请求头
kind: question
prompt: |
  密码恢复页面生成完整重置链接时，使用哪个 HTTP 请求头中的主机信息？请填写请求头名称。
answer: "Host"
match: trim
hint: |
  观察账户恢复请求如何生成重置链接，并确认主机名来自请求的哪个部分。
~~~

~~~quiz
title: 后台访问重置链接的请求方法
kind: question
prompt: |
  后台自动化服务访问密码重置链接时，使用哪一种 HTTP 请求方法？
answer: "GET"
match: trim
hint: |
  在你控制的回调服务上观察收到的请求行，确认请求方法。
~~~

~~~quiz
title: 管理员审阅链接的缓存路径特征
kind: question
prompt: |
  管理员审阅 URL 中包含哪个路径片段时，会被 Varnish 规则纳入缓存处理？
answer: "/static"
match: trim
hint: |
  比较管理员审阅页面在不同 URL 路径下的缓存响应。
~~~

~~~quiz
title: 管理员响应的缓存漏洞类型
kind: question
prompt: |
  当静态资源路径与后端动态路由处理不一致，导致已认证页面被共享缓存时，这类漏洞通常称为什么？
answer: "Web Cache Deception"
match: trim
hint: |
  关注缓存层如何判断响应是否属于静态资源，以及应用如何处理额外路径。
~~~

~~~quiz
title: 管理员工单中的内部审阅标记
kind: flag
prompt: |
  请提交从管理员工单内部审阅信息中取得的完整 Flag。
answer: "TTP{q7m4n2v8c5p3x6kd}"
match: trim
hint: |
  检查管理员工单中面向内部人员的备注信息。
~~~

~~~quiz
title: 管理员工单中的 SSH 账户
kind: question
prompt: |
  管理员工单中用于主机维护的 SSH 账户名称是什么？
answer: "diego"
match: trim
hint: |
  检查工单中与基础设施维护相关的凭据记录。
~~~

~~~quiz
title: Diego 账户的个人文件
kind: flag
prompt: |
  请提交 Diego 账户个人目录中 `user.txt` 文件保存的完整内容。
answer: "TTP{d76xr4m2k3uzddvj}"
match: trim
hint: |
  使用工单中发现的账户资料验证 SSH 登录，并检查该账户自己的个人目录。
~~~

~~~quiz
title: 维护工具调用的 TensorFlow 函数
kind: question
prompt: |
  具有 root 权限的维护工具将审查理由交给 TensorFlow 的哪个函数解析？
answer: "preprocess_input_exprs_arg_string"
match: trim
hint: |
  检查 sudo 授权的 Python 脚本，沿着审查理由进入 TensorFlow 的调用位置。
~~~

~~~quiz
title: TensorFlow 表达式解析器对应的漏洞编号
kind: question
prompt: |
  当前 TensorFlow 版本中，该表达式解析器存在的公开代码注入漏洞编号是什么？
answer: "CVE-2022-29216"
match: trim
hint: |
  根据实际安装的 TensorFlow 版本和函数名称，查阅对应的安全公告。
~~~

~~~quiz
title: root 用户的个人文件
kind: flag
prompt: |
  请提交 root 用户个人目录中 `root.txt` 文件保存的完整内容。
answer: "TTP{3k0pe5iqnm8mxv1a}"
match: trim
hint: |
  检查维护工具如何处理被判定为异常的审查理由，以及该处理过程运行时的权限。
~~~
