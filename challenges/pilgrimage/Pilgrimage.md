---
category: Web Security
tags:
  - File Upload
  - ImageMagick
  - Information Disclosure
  - Linux Privilege Escalation
summary: 在线图片处理服务接收 PNG 图片并返回缩放结果。检查上传与转换流程，追踪服务背后的主机权限边界。
level: easy
lab: pilgrimage
---

# Pilgrimage

这项在线服务会把访客上传的照片缩小后返回。维护者相信转换流程只是在处理像素；服务器留下的其他痕迹或许值得多看一眼。

将 `pilgrimage.ttp` 映射到目标 IP 后访问 `http://pilgrimage.ttp/`。从公开服务入手，取得普通用户访问权限，再继续检查主机上的高权限处理流程。

~~~quiz
title: User Flag
kind: flag
prompt: |
  取得普通用户访问权限后，读取该账户对应的 User Flag。
answer: "TTP{hmhpenclyxuuq2oe}"
match: trim
hint: |
  检查图片处理流程留下的元数据，以及应用保存的用户信息。确认发现的凭据是否也能用于远程登录。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  在普通用户权限基础上继续评估主机上的高权限处理流程，取得 Root Flag。
answer: "TTP{7brlfuh6xbozxxn4}"
match: trim
hint: |
  关注 root 启动的文件监控进程、它调用的解包工具，以及该工具加载扩展组件的方式。
~~~
