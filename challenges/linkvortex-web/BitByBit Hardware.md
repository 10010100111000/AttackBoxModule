---
category: Web Security
level: easy
lab: linkvortex
summary: BitByBit Hardware 的博客内容由后台服务维护，公开站点与相关资源之间存在不寻常的关联。请调查信息暴露与内容导入流程，取得主机初始访问。
tags:
  - File Upload
  - Credential Reuse
  - SSH
---

BitByBit Hardware 的博客主要分享家用服务器与硬件配置。维护团队希望确认公开站点和内容管理流程是否存在可被滥用的边界。请从 Web 入口开始调查，利用发现的信息建立主机初始访问。

~~~quiz
title: 主机初始访问 Flag
kind: flag
prompt: |
  通过 Web 入口建立主机初始访问后，提交取得的完整 User Flag。
answer: "TTP{lkvx7p3m5q2d7nca}"
match: trim
hint: |
  检查公开站点暴露的源码信息，以及后台对压缩包导入内容的处理方式。
~~~
