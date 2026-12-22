---
category: Linux Privilege Escalation
tags:
  - File Upload
  - Credential Reuse
  - Sudo
summary: 整台主机的安全评估需要验证从公开学习门户到系统管理员权限的完整边界，而不能停留在普通账户。
level: easy
lab: permx
---

评估范围扩展到整台主机。请从基础环境与服务发现开始，独立完成从公开 Web 门户到普通主机账户的完整路径，再审查该账户被允许执行的维护操作，确认系统最高权限边界是否能够被突破。

~~~quiz
title: HTTP 临时重定向状态码
kind: question
prompt: |
  直接访问目标默认 Web 入口时，未匹配站点的虚拟主机返回什么状态码？
answer: "302"
match: trim
~~~

~~~quiz
title: 重定向目标响应头
kind: question
prompt: |
  HTTP 响应中使用哪个响应头字段告知客户端新的跳转目标？
answer: "Location"
match: ignore-case
~~~

~~~quiz
title: Chamilo 平台版本
kind: question
prompt: |
  学习门户运行的 Chamilo 平台版本号是什么？
answer: "1.11.24"
match: trim
~~~

~~~quiz
title: 未授权上传动作参数
kind: question
prompt: |
  BigUpload 组件中无需认证即可接收文件上传的 action 参数值是什么？
answer: "post-unsupported"
match: ignore-case
~~~

~~~quiz
title: Web 处理身份
kind: question
prompt: |
  上传文件并由 PHP 执行时，进程使用的是哪个本机 Web 服务账户？
answer: "www-data"
match: ignore-case
~~~

~~~quiz
title: Web 服务账户 Flag
kind: flag
prompt: |
  提交 Web 处理服务账户可读取的完整 Flag。
answer: "TTP{ch4m1l0_b1gupl04d_wwwd4t4}"
match: trim
hint: |
  从默认 Web 入口的响应行为开始枚举虚拟主机，找到学习门户后检查其文件处理组件。确认未授权上传边界并取得 Web 服务身份可读取的私有记录。
~~~

~~~quiz
title: Chamilo 配置文件
kind: question
prompt: |
  Chamilo 1.11.24 实际加载的数据库与平台配置文件叫什么？
answer: "configuration.php"
match: ignore-case
~~~

~~~quiz
title: 数据库口令配置字段
kind: question
prompt: |
  该配置文件中保存数据库连接口令的字段名是什么？
answer: "db_password"
match: ignore-case
~~~

~~~quiz
title: 跨服务凭据复用
kind: question
prompt: |
  配置文件中暴露的数据库口令还被复用于哪个远程登录服务的身份认证？
answer: "SSH"
match: ignore-case
~~~

~~~quiz
title: 普通主机账户 Flag
kind: flag
prompt: |
  通过目标主机上的普通账户访问并提交其主目录中的完整 User Flag。
answer: "TTP{ch4m1l0_c0nf1g_g1v35_ssh}"
match: trim
hint: |
  在取得 Web 服务账户的访问能力后，检查应用实际使用的配置与主机账户之间是否存在凭据复用。枚举远程登录服务并用发现的账户验证复用，随后读取该用户自己的 Flag。
~~~

~~~quiz
title: 免密 sudo 辅助脚本
kind: question
prompt: |
  普通主机账户可通过 sudo 免密执行哪个 ACL 辅助脚本？请提交脚本的绝对路径。
answer: "/opt/acl.sh"
match: trim
~~~

~~~quiz
title: 权限设置工具
kind: question
prompt: |
  该辅助脚本最终调用哪个命令行工具为文件设置访问控制列表？
answer: "setfacl"
match: ignore-case
~~~

~~~quiz
title: 文件路径检查与符号链接
kind: question
prompt: |
  辅助脚本的路径限制无法阻止哪一种特殊文件类型把允许的主目录路径指向其他系统文件？
answer: "符号链接"
match: trim
~~~

~~~quiz
title: 清理任务执行间隔
kind: question
prompt: |
  目标主机的恢复清理任务每隔多少分钟运行一次？
answer: "3"
match: trim
~~~

~~~quiz
title: Root 权限记录 Flag
kind: flag
prompt: |
  完成本机权限提升并提交系统管理员账户可读取的完整 Root Flag。
answer: "TTP{4cl_5ymb0l1c_l1nk_r00t}"
match: trim
hint: |
  从普通账户检查被允许的维护操作及其调用的辅助脚本，关注目标路径检查与权限设置之间的符号链接差异。临时权限会在周期性清理时恢复，若恰好遇到清理运行，等待下一窗口后重试即可。
~~~
