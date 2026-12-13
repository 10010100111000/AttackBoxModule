---
category: Web Security
tags:
  - File Upload
  - Path Traversal
  - Credential Reuse
  - SSH
summary: "设计师想把一张新产品预览图发给同事。"
level: medium
lab: strutted
---

# 预览图分享

设计团队用 Strutted 交换产品预览图。设计师上传图片后，把生成的链接发给同事，对方就可以直接查看。

访问入口为 `http://strutted.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交网站服务账户持有的完整 Flag。
answer: "TTP{h4n7k2m5q6r3s4vw}"
match: trim
~~~

~~~quiz
title: 最终提交 · 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
~~~
