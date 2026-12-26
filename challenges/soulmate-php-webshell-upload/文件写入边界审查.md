---
category: Web Security
tags:
  - File Upload
summary: 文件协作门户与社区站点共享主机资源。请检查上传文件对站点内容处理边界的影响。
level: medium
lab: soulmate
---

# 文件写入边界审查

文件协作门户与社区站点部署在同一台主机。请检查文件管理功能对可写资源的控制范围，以及这些文件是否会影响社区应用的运行。

**初始访问入口：**
- 文件门户：`http://ftp.soulmate.ttp/`
- 社区站点：`http://soulmate.ttp/`

请将上述两个域名映射到靶机 IP。

~~~quiz
title: 文件门户管理区标记
kind: flag
prompt: |
  取得文件门户管理区访问能力后，提交其中保存的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: |
  观察普通文件访问与管理操作的认证差异，比较服务器对会话和身份信息的验证方式。
~~~

~~~quiz
title: 社区应用执行标记
kind: flag
prompt: |
  通过文件管理功能影响社区应用的运行后，提交应用中保存的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: |
  比较文件门户中的可写资源与社区站点实际读取的内容，确认上传文件如何进入应用的处理流程。
~~~
