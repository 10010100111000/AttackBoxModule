---
category: Web Security
tags:
  - Web
  - Path Traversal
  - Password Cracking
  - Credential Reuse
summary: 评估在线简历与反馈调查平台，检查业务导出流程中的文件访问边界。
level: medium
lab: heal
---

Heal 提供在线简历编辑与反馈调查服务。维护团队近期整合了前端、API 与调查管理功能，希望确认用户资料和导出文件是否受到妥善保护。

从 `http://heal.ttp` 开始，将主机名映射到靶机地址，像普通用户一样使用平台，完成 Web 侧安全评估并取得目标 Flag。

~~~quiz
title: LimeSurvey 扩展执行结果
kind: flag
prompt: |
  提交通过 LimeSurvey 扩展执行阶段取得的完整 Flag。
hint: 先观察浏览器加载的脚本资源与网络请求，按发现的主机名补充 hosts 映射；再正常完成一次简历导出，检查下载请求如何处理客户端提供的文件名。
answer: "TTP{m7q2v5k3n6x4p2ra}"
match: trim
~~~
