---
category: Linux Privilege Escalation
summary: "Forge Gallery 提供图片托管与远程导入服务，请评估其业务运行环境的整体安全边界。"
level: medium
lab: forge
tags:
  - SSRF
  - FTP
  - SSH
  - Sudo
---

Forge Gallery 为用户提供图片上传和远程导入功能。请从目标开始进行完整安全评估，最终取得目标系统的最高权限。

~~~quiz
title: 内部公告中的业务标记
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{ocja6hewmu3gsp6q}"
match: trim
hint: 观察远程导入请求最终访问的资源，确认响应是否来自预期站点。
~~~

~~~quiz
title: 文件服务中的业务标记
kind: flag
prompt: |
  提交内部文件服务中保存的完整 Flag。
answer: "TTP{s5zf3n24oswsujid}"
match: trim
hint: 查看内部公告中的服务迁移信息，再检查管理端导入功能对不同文件传输协议的处理。
~~~

~~~quiz
title: 主机普通用户的标记
kind: flag
prompt: |
  提交主机普通用户持有的完整 Flag。
answer: "TTP{itbvv3unklljuluo}"
match: trim
hint: 留意已发现的文件资源中是否包含与主机身份验证相关的敏感材料，并确认其实际用途。
~~~

~~~quiz
title: root 用户的标记
kind: flag
prompt: |
  提交目标系统 root 用户持有的完整 Flag。
answer: "TTP{2f7ghlcakkm7bmc7}"
match: trim
hint: 取得普通用户访问后，检查 sudo 授权的维护程序，并观察它在异常输入时进入的调试环境。
~~~
