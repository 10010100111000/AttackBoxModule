---
category: Linux Privilege Escalation
level: medium
lab: magic
summary: Magic 的图片归档站看起来只是一项普通的公开服务，但站点与主机之间的权限边界并不牢靠。
tags:
  - SQLi
  - File Upload
  - SUID
  - PATH Hijacking
---

Magic 的图片归档服务对外开放浏览，上传和系统维护则只属于内部人员。近期一次例行维护后，维护人员无法解释站点账户与主机权限之间出现的异常关联。

从初始侦察开始，找出能够进入系统的真实路径，并取得目标主机的最高权限。所有目标都必须通过靶机当前运行的服务和权限边界验证。

~~~quiz
title: 站点服务端标记
kind: flag
prompt: |
  提交你在取得站点服务端执行权限后读取到的完整 Flag。
answer: "TTP{sej3mcbrtlovet7m}"
hint: |
  先确认上传文件在服务器端的实际处理方式；文件名和内容校验未必由同一层负责。
match: trim
~~~

~~~quiz
title: 普通账户的个人标记
kind: flag
prompt: |
  提交从取得的普通系统账户个人目录中读取的完整 Flag。
answer: "TTP{de2odvgu5a3z2zba}"
hint: |
  应用配置中的数据库身份和数据记录，可能提供下一步所需的认证材料。
match: trim
~~~

~~~quiz
title: 系统最高权限标记
kind: flag
prompt: |
  提交从目标系统最高权限保护区域读取的完整 Flag。
answer: "TTP{2whuip3l3owndvv3}"
hint: |
  枚举当前账户可执行的 SUID 程序，并观察程序调用外部工具时如何解析命令名称。
match: trim
~~~
