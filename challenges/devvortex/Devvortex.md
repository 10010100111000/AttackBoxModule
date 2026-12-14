---
category: Web Security
tags:
  - Authentication Bypass
  - Credential Reuse
summary: Devvortex 的企业网站看似普通，后台服务却可能暴露了不该公开的信息。请从外部视角评估它的安全边界。
level: medium
lab: devvortex
---

Devvortex 是一家数字服务公司。对外网站展示业务、项目与联系方式，站点内容由内容管理系统维护。你受邀对其对外 Web 服务开展一次黑盒安全评估，目前只掌握目标主机的 IP 地址，没有任何有效账户凭据。

请从公开服务开始，检查站点结构、应用行为及其暴露的信息，逐步评估身份验证与服务器端执行边界。

**访问入口：** `http://<靶机IP>:80/`。初始访问不需要 hosts 映射；从公开 Contact 信息发现基础域名后，再通过 HTTP Host 枚举发现 Joomla 虚拟主机。

~~~quiz
title: 识别隐藏虚拟主机
kind: question
prompt: |
  通过 HTTP Host 枚举发现的 Joomla 站点主机名是什么？
answer: "dev.devvortex.test"
hint: |
  从公开页面获得基础域名后，比较同一 IP 对不同 Host 请求的响应差异。
match: trim
~~~

~~~quiz
title: 识别内容管理系统
kind: question
prompt: |
  发现的站点使用什么内容管理系统？
answer: "Joomla"
hint: |
  检查站点公开的系统文件、页面资源与产品标识。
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
title: 识别访问控制参数
kind: question
prompt: |
  哪个查询参数会覆盖 API 路由中控制公共访问的默认值？
answer: "public"
hint: |
  对照请求中的查询字段与 API 路由自身的访问属性，关注两者的优先级。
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
  在管理界面的 Site Templates 中确认当前站点使用的模板。
match: trim
~~~

~~~quiz
title: 验证 Web 执行身份
kind: question
prompt: |
  在验证 Web 端代码执行时，命令以哪个 Linux 用户身份运行？
answer: "www-data"
hint: |
  使用无副作用的身份查询确认 Web 请求的实际执行账户。
match: trim
~~~

~~~quiz
title: 获取 Web Flag
kind: flag
prompt: |
  完成目标 Web 应用的安全评估，取得 Web 服务运行账户的执行上下文，并提交从目标中读取的完整 Flag。
answer: "TTP{ijxgfqrlht3dvvgu}"
hint: |
  确认执行上下文后，检查该账户能够访问的目标文件。
match: trim
~~~
