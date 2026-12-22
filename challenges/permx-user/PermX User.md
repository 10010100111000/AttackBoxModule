---
category: Linux Fundamentals
tags:
  - File Upload
  - Credential Reuse
  - SSH
summary: 主机安全评估只给出了目标地址，公开学习门户背后的配置与普通主机账户边界需要由你独立核实。
level: easy
lab: permx
---

你收到一项主机安全评估任务，委托方只提供目标主机地址，没有现成账户或详细服务清单。请先对目标主机的公开服务与基础环境进行枚举，再围绕 Web 门户的文件处理流程、应用配置和本机账户边界展开调查，确认普通主机账户的实际访问范围。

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
