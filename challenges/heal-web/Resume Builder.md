---
title: Resume Builder
difficulty: Medium
category: Web
lab: heal
tags:
  - Web
  - Path Traversal
  - Information Disclosure
  - File Upload
  - Password Cracking
  - Credential Reuse
summary: Heal 将简历编辑与反馈问卷放在同一套业务平台中。检查导出文件和后台扩展管理之间的数据与账户边界。
---

# Resume Builder

Heal 提供在线简历编辑和反馈问卷服务。维护人员希望了解导出文件与后台扩展管理的安全边界。

从 `http://heal.ttp` 开始，将域名映射到目标地址。使用普通账户完成一次简历导出，检查平台处理导出文件的方式，并完成 Web 目标。

~~~hint
id: heal-web-hint-1
title: Follow the browser
content: 先观察页面加载的资源与浏览器请求。前端代码和接口地址可能提供比页面本身更多的信息。
~~~

~~~hint
id: heal-web-hint-2
title: Export a normal resume
content: 按正常流程生成一份简历，再检查下载接口如何处理客户端提供的文件名。
~~~

~~~hint
id: heal-web-hint-3
title: Follow the recovered account
content: 平台还提供反馈问卷管理服务。检查恢复的账户资料是否也被该后台接受。
~~~

~~~hint
id: heal-web-hint-4
title: Inspect the extension manager
content: 留意问卷后台如何接收、安装和保存扩展包，以及安装后的文件是否只能通过管理界面访问。
~~~

~~~quiz
id: heal-web-flag
type: flag
question: 提交从平台应用服务器中取得的完整 Web Flag。
answer: "TTP{m7q2v5k3n6x4p2ra}"
~~~
