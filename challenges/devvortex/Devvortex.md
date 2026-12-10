---
category: Web Security
tags:
  - Virtual Host Discovery
  - Joomla
  - Information Disclosure
  - Credential Reuse
  - PHP Code Execution
summary: 对 Devvortex 的公开网站开展外部安全评估，检查应用暴露的信息与访问控制边界，取得 Web 服务账户的初始执行权限。
level: medium
lab: devvortex
---

# 场景

Devvortex 是一家数字服务公司。它的公开网站展示业务、项目与联系方式，网站内容由内容管理系统维护。你受邀对其对外 Web 服务开展一次黑盒安全评估，目前只掌握目标主机的 IP 地址，没有任何有效账户凭据。

请从公开网站和 HTTP 服务入手，检查站点结构、应用行为及其暴露的信息，逐步评估身份验证与服务器端执行边界。

## 目标准备

将目标 IP 映射到本机 hosts 文件中的 `devvortex.test`：

~~~text
<TARGET_IP> devvortex.test
~~~

只需添加公开网站的主机名。其他站点名称应通过对目标 HTTP 服务的正常枚举发现。

# 任务

完成对目标 Web 应用的安全评估，取得 Web 服务运行账户的执行上下文，并读取目标 Flag。

~~~quiz
title: 识别内容管理系统
kind: question
prompt: |
  目标网站使用的内容管理系统是什么？
answer: "Joomla"
hint: |
  比较同一目标在不同 HTTP Host 请求下的响应，留意应用资源和产品标识。
match: trim
~~~

~~~quiz
title: 确认应用版本
kind: question
prompt: |
  内容管理系统的具体版本号是什么？
answer: "4.2.6"
hint: |
  检查应用公开的版本元数据，不要仅凭页面外观判断版本。
match: trim
~~~

~~~quiz
title: 识别 API 媒体类型
kind: question
prompt: |
  Joomla Web Services API 使用什么媒体类型表示 JSON:API 响应？
answer: "application/vnd.api+json"
hint: |
  留意 API 的响应格式，并区分普通 JSON 与 JSON:API 使用的媒体类型。
match: trim
~~~

~~~quiz
title: 确认安全公告编号
kind: question
prompt: |
  与该版本 Web Services 端点访问控制问题对应的 CVE 编号是什么？
answer: "CVE-2023-23752"
hint: |
  将精确版本与 Joomla 官方安全公告中的受影响版本范围进行对照。
match: trim
~~~

~~~quiz
title: 识别数据库账户
kind: question
prompt: |
  应用配置中用于连接数据库的用户名是什么？
answer: "lewis"
hint: |
  检查配置数据中的连接身份字段，并区分用户名与数据库名称。
match: trim
~~~

~~~quiz
title: 识别站点模板
kind: question
prompt: |
  Joomla 站点使用的前端模板名称是什么？
answer: "Cassiopeia"
hint: |
  查看管理界面中的站点模板列表，确认实际使用的模板。
match: trim
~~~

~~~quiz
title: 验证 Web 执行身份
kind: question
prompt: |
  通过站点 PHP 文件执行命令时，命令所属的 Linux 用户是什么？
answer: "www-data"
hint: |
  使用无副作用的身份查询确认 PHP 请求的实际执行账户。
match: trim
~~~

~~~quiz
title: 获取 Web Flag
kind: flag
prompt: |
  完成目标 Web 应用的安全评估，取得 Web 服务运行账户的执行上下文，并提交从目标中读取的完整 Flag。
answer: "TTP{ijxgfqrlht3dvvgu}"
hint: |
  确认执行身份后，检查该账户能够访问的目标文件。
match: trim
~~~
