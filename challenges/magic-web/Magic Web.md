---
category: Web Security
level: medium
lab: magic
summary: Magic 的公开画廊允许访客浏览照片，只有维护人员可以上传新作品。检查登录与图片处理流程，找出站点信任边界中的问题。
tags:
  - SQLi
  - File Upload
---

Magic 的公开画廊一直在展示新照片。最近，维护人员发现上传后的图片偶尔无法正常预览，站点也没有给出清晰的失败原因。请从公开页面开始调查，确认哪些请求会被服务端接受，以及服务器最终如何处理这些文件。

站点入口：`http://<靶机地址>/`

~~~quiz
title: 站点私有工作区标记
kind: flag
prompt: |
  取得站点服务端执行权限后，提交从其私有工作区读取的完整 Flag。
answer: "TTP{sej3mcbrtlovet7m}"
hint: |
  留意登录请求在服务端如何与数据库交互；上传页面的反馈也能帮助你判断校验边界。
match: trim
~~~
