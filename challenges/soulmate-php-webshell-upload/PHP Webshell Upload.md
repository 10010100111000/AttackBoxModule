---
category: Web Security
tags:
  - File Upload
summary: "文件服务与社区应用部署在同一主机，文件管理权限能否影响社区业务？"
level: medium
lab: soulmate
---

本题接续 Soulmate 的文件服务管理阶段。文件业务和社区业务由不同服务处理，但共享同一台主机。请审查文件管理职责的实际边界，验证社区应用服务的权限范围。

提交社区应用服务阶段的 Flag。

~~~quiz
title: 获取社区应用服务的 Flag
kind: flag
prompt: |
  提交社区应用服务阶段对应的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: 比较业务中的文件管理范围与其他服务使用的资源。
~~~
