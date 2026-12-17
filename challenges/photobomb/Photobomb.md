---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Sudo
  - PATH Hijacking
summary: 照片打印服务同时承担图片处理与日常维护，请检查这两项职责之间的权限边界。
level: medium
lab: photobomb
---

# 照片服务权限审计

Photobomb 为客户提供在线照片打印服务。用户可以选择图片、设置尺寸并下载处理后的文件。请从公开网站开始，了解正常打印流程，再审查应用账户和系统维护操作的权限边界，最终取得 root 权限。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 照片打印服务用户的 Flag
kind: flag
prompt: |
  通过照片打印功能取得应用运行用户的执行权限，提交该用户对应的完整 Flag。
answer: "TTP{izpcsw254hd7jyco}"
match: trim
hint: |
  先查看公开页面加载的 JavaScript，留意技术支持链接和访问凭据。进入打印页面后先提交一次正常图片转换，再比较 filetype 参数在服务端如何验证，以及它最终如何传递给图像处理程序。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  从应用运行用户继续调查维护脚本的权限边界，取得 root 权限并提交 Root Flag。
answer: "TTP{eyulrmsymzel4f2j}"
match: trim
hint: |
  先确认 wizard 可以免密执行的维护脚本，再阅读脚本本身和它加载的 Bash 配置。重点检查脚本如何调用外部程序，以及执行时是否信任用户可写目录中的同名程序。
~~~
