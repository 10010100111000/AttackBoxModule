---
category: Web Security
tags:
  - File Upload
  - Path Traversal
summary: 设计团队通过图片托管服务交换产品预览图。请检查图片上传流程对文件的处理方式。
level: medium
lab: strutted
---

Strutted 为设计团队提供图片托管服务。请从公开图片页面开始，检查上传功能是否正确限制了文件的保存方式，并提交应用服务阶段取得的 Flag。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 获取 Tomcat 服务账户的 Flag
kind: flag
prompt: |
  利用图片上传功能取得 Tomcat 服务账户的执行权限，并提交该账户可读取的完整 Web Flag。
answer: "TTP{h4n7k2m5q6r3s4vw}"
match: trim
hint: |
  先上传一张正常图片并观察请求和返回结果，再检查文件内容、上传文件名及服务端保存位置之间的关系。
~~~
