---
category: Web Security
tags:
  - Command Injection
summary: "照片打印服务接收图片格式与尺寸选项，请验证处理请求是否始终局限于图像转换。"
level: easy
lab: photobomb
---

Photobomb 提供在线照片打印服务。请访问靶机的 HTTP 服务：`http://<靶机IP>:80/`。先确认正常图片转换行为，再验证打印应用的运行边界，并提交应用运行账户对应的 Flag。

~~~quiz
title: 确认应用执行身份
kind: question
prompt: |
  打印请求触发的命令以哪个 Linux 用户身份运行？
answer: "wizard"
match: trim
hint: |
  观察命令执行结果中的 UID 和用户名，不要把 Nginx 代理进程与应用进程混为一谈。
~~~

~~~quiz
title: 获取应用运行用户的 Flag
kind: flag
prompt: |
  提交照片打印应用运行用户对应的完整 Flag。
answer: "TTP{izpcsw254hd7jyco}"
match: trim
hint: 比较不同图片处理选项的输入与结果。
~~~
