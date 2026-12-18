---
category: Linux Fundamentals
summary: Forge Gallery 的业务运行环境需要进行账户安全检查，请确认普通用户访问权限的实际边界。
level: medium
lab: forge
tags:
  - SSRF
  - FTP
  - SSH
---

Forge Gallery 运行在一台 Linux 主机上。请调查与业务运行相关的账户和访问权限，最终取得普通系统用户的访问权限。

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
hint: 检查内部导入功能支持的协议，以及它能够读取的文件范围。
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
