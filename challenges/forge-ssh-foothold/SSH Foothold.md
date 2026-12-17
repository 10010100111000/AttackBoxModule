---
category: Linux Fundamentals
summary: Forge 的图片导入与文件协作服务需要访问内部资源，请检查这些服务与主机账户之间的信任边界。
level: medium
lab: forge
tags:
  - SSRF
  - FTP
  - SSH
---

Forge Gallery 除了公开图片业务，也需要与内部文件服务及主机账户协作。请从目标开始调查，验证这些服务之间的访问边界，并取得普通系统用户的访问权限。

~~~quiz
title: 内部公告中的业务标记
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{ocja6hewmu3gsp6q}"
match: trim
hint: 关注远程导入请求经过重定向后，服务器实际访问了什么资源。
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
hint: 检查文件服务中的备份资料是否包含可用于主机身份验证的材料。
~~~
