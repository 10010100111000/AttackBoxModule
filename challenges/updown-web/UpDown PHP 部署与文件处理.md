---
category: Web Security
level: medium
lab: updown
summary: 一项站点可用性服务正在迁移旧版批量检测功能。检查公开服务与开发预览，确认上传文件和页面处理流程是否安全。
tags:
  - File Upload
  - LFI
  - PHP Code Injection
---

站点监控团队准备下线旧版批量检测功能，但迁移期间仍有部分开发资源对外提供。请从当前 Web 服务入手，检查部署遗留内容、开发功能及其文件处理边界，并取得 Web 服务权限下的验证标记。

~~~quiz
title: 开发预览使用的访问请求头
kind: question
prompt: |
  根据恢复的开发配置，访问预览站点时需要提供哪个自定义 HTTP 请求头？
answer: "Special-Dev"
match: trim
hint: |
  对比公开站点与开发预览的访问控制配置，留意按请求头设置的环境变量。
~~~

~~~quiz
title: PHP 文件包含参数
kind: question
prompt: |
  开发预览页面使用哪个查询参数选择需要加载的 PHP 页面？
answer: "page"
match: trim
hint: |
  检查开发入口如何根据请求参数选择页面文件。
~~~

~~~quiz
title: Web 服务验证标记
kind: flag
prompt: |
  在取得 Web 服务进程权限后，提交对应的 Web 验证标记。
answer: "TTP{updown_web_9d4b7c2a}"
match: trim
hint: |
  检查上传文件的处理方式、PHP 页面加载机制，以及 PHP 运行时实际允许使用的功能。
~~~
