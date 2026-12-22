---
category: Web Security
tags:
  - DNS
  - SMB
  - LFI
summary: "FriendZone 正在测试内部图片管理面板与多域门户，请通过服务枚举与 Web 应用分析验证外部入口的访问控制边界。"
level: easy
lab: friendzone
---

FriendZone 正在部署其企业门户与测试版后台面板。请对目标环境暴露的 Web 应用与关联网络服务进行枚举分析，验证认证边界并取得普通用户权限下的验证标记。

访问入口：`http://<靶机IP>/`。

~~~quiz
title: 凭据文件所在的共享目录
kind: question
prompt: |
  在匿名可访问的网络共享中，包含管理后台测试账号凭据的共享名称是什么？
answer: "general"
match: ignore-case
hint: |
  列举目标开放的文件共享服务，检查匿名可读共享中的文本文件。
~~~

~~~quiz
title: 触发文件包含的参数名
kind: question
prompt: |
  在测试版管理面板的图片展示页面中，用于动态加载本地 PHP 脚本的 GET 查询参数名是什么？
answer: "pagename"
match: trim
hint: |
  结合证书信息与域名区域传输结果定位管理子域，登录后查看页面提示的默认查询参数。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交 `/home/friend/user.txt` 中保存的完整 Flag。
answer: "TTP{friendzone_user_e4a1c9b2}"
match: trim
hint: |
  对比不同共享目录的写入权限与 Web 端的文件包含逻辑，将两者结合以获取 Web 服务执行权限。
~~~
