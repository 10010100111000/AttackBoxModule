---
category: Web Security
tags:
  - ImageMagick
  - Command Injection
summary: 照片打印服务允许用户选择图片格式与尺寸。检查这些选项是否被安全地传递给图像处理程序。
level: medium
lab: photobomb
---

# Image Conversion

Photobomb 为客户提供在线照片打印服务。请从公开网站开始，调查正常的图片选择和转换流程，并确认打印服务是否正确处理用户提交的转换选项。

**访问入口：** http://<靶机IP>:80/

靶机无需 hosts 映射。先从公开首页查看技术支持信息，再访问受保护的打印页面。本题只考察打印服务中的命令执行边界，取得 wizard 用户的 Flag 后即可结束；不要求 SSH 或 root 提权。

~~~quiz
title: 获取照片打印服务用户的 Flag
kind: flag
prompt: |
  利用图片转换功能中的输入处理缺陷，取得 wizard 用户的执行权限并提交完整 User Flag。
answer: "TTP{izpcsw254hd7jyco}"
match: trim
hint: |
  检查首页引用的 JavaScript 文件，关注其中的技术支持入口和认证信息。登录打印页面后先发送正常请求，观察 filetype、dimensions 和图片文件名分别如何参与服务端处理；再重点检查 filetype 的校验规则与实际命令拼接方式是否一致。
~~~
