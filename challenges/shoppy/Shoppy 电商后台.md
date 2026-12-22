---
category: Web Security
tags:
  - NoSQLi
  - Authentication Bypass
summary: Shoppy 正在测试即将上线的零售预售站点。从公开预告页出发，排查管理入口与后台用户检索导出流程的安全边界。
level: easy
lab: shoppy
---

Shoppy 正在为即将开放的线上商店进行最后阶段测试，目前对外仅展示预售预告页和候补订阅功能。研发团队在内部部署了后台管理与员工检索导出模块，但在上线前尚未完成完整安全复核。

请从公开站点开始排查隐藏入口，评估后台认证与数据检索接口的访问控制，并获取受保护的内部验证标记。

~~~quiz
title: 识别管理认证入口
kind: question
prompt: |
  公开站点之外，用于管理员身份认证的登录路径是什么？（以斜杠开头）
answer: "/login"
match: trim
hint: |
  公开首页仅提供预售展示和邮箱订阅，尝试对站点常见路径进行枚举。
~~~

~~~quiz
title: 后台用户检索与导出记录
kind: flag
prompt: |
  提交从内部员工账户导出记录中获取的完整 Flag。
answer: "TTP{shoppy_web_4f8a2c91}"
match: trim
hint: |
  进入管理后台后，检查员工检索功能如何处理查询条件，并下载生成的 JSON 导出文件。
~~~
