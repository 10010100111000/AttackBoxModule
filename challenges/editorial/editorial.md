---
category: Linux Privilege Escalation
tags:
  - SSRF
  - Credential Reuse
  - SSH
  - Command Injection
  - Sudo
summary: Editorial Tiempo Arriba 提供投稿与封面预览服务，请评估公开业务与主机维护环境之间的安全边界。
level: easy
lab: editorial
---

Editorial Tiempo Arriba 是一家独立出版社，网站提供投稿与封面预览服务，内部团队也使用相关工具维护出版业务。请从公开网站开始，完成必要的安全评估，最终取得目标主机 root 权限。

~~~quiz
title: 内部预览记录的访问标记
kind: flag
prompt: |
  请提交通过公开业务功能取得的内部预览记录中的完整 Flag。
answer: "TTP{ul3sl3gxp2b2n2at}"
hint: |
  关注网站处理外部资源时的请求边界，确认请求实际由哪个网络位置发出。
match: trim
~~~

~~~quiz
title: 主机普通用户的访问标记
kind: flag
prompt: |
  请提交目标主机普通用户权限下取得的完整 Flag。
answer: "TTP{3hma7rlnmqke53ty}"
hint: |
  留意内部服务返回的身份信息，并确认其中的凭据是否适用于主机账户登录。
match: trim
~~~

~~~quiz
title: root 用户的访问标记
kind: flag
prompt: |
  请提交目标主机最高权限下取得的完整 Flag。
answer: "TTP{2jf5z6e2qbthqwcm}"
hint: |
  检查当前账户可访问的项目历史与受限维护操作，确认历史信息和执行权限之间的关系。
match: trim
~~~
