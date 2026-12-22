---
category: Web Security
tags:
  - SSRF
summary: 一套 TLS 指纹检索服务对外提供查询与端点分析。请检查它的自动化采集流程，并最终取得目标主机的最高权限。
level: hard
lab: jarmis
---

# Jarmis

一家安全分析团队维护着一套 TLS 指纹检索服务，供分析人员查询历史样本并分析待识别的端点。最近，自动化采集流程的请求边界出现了异常。

从公开站点开始检查它的正常功能与请求处理逻辑，完成对目标服务及主机的安全评估。

~~~quiz
title: 用户目录文件
kind: flag
prompt: |
  取得目标系统的最终执行权限后，读取 /home/htb/user.txt，并提交其中的完整 Flag。
answer: "TTP{m4q7x2c9v6k3r8pd}"
match: trim
hint: |
  注意区分 Web 服务身份与目标主机本地账户的文件访问边界。
~~~

~~~quiz
title: 系统根目录文件
kind: flag
prompt: |
  取得目标系统最高权限后，读取 /root/root.txt，并提交其中的完整 Flag。
answer: "TTP{q8v3m6k2p9d4x7cr}"
match: trim
hint: |
  留意恶意 JARM 指纹命中后触发的额外元数据请求，以及它对重定向的处理。
~~~
