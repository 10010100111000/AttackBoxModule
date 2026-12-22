---
category: Web Security
tags:
  - DNS
  - SMB
  - LFI
summary: "FriendZone Escape 正在准备上线门户和照片管理服务，团队希望确认公开页面、后台资料与文件服务之间的访问流程是否符合预期。"
level: easy
lab: friendzone
---

FriendZone Escape 团队正在准备门户上线。公开网站、照片管理后台和文件服务由不同成员维护，部分配置仍沿用早期测试环境。请从公开门户开始，核对相关服务与后台页面的资料流转，并完成一次服务账户访问边界检查。

**访问入口：** `http://<靶机IP>/`

~~~quiz
title: 后台凭据所在的共享目录
kind: question
prompt: |
  哪个可匿名读取的共享目录保存了门户后台使用的测试凭据？
answer: "general"
match: ignore-case
hint: |
  检查公开文件共享中的目录说明与文本资料，留意和后台维护有关的内容。
~~~

~~~quiz
title: 后台页面的内容选择参数
kind: question
prompt: |
  照片管理页面通过哪个 GET 参数选择要加载的页面内容？
answer: "pagename"
match: trim
hint: |
  登录后台后，先阅读页面给出的默认访问示例，再对照请求中的参数名称。
~~~

~~~quiz
title: 后台请求的执行账户
kind: question
prompt: |
  后台页面触发系统命令时，Web 服务进程使用的 Linux 账户名称是什么？
answer: "www-data"
match: trim
hint: |
  从执行结果中检查当前进程身份，并与主机上的服务账户信息进行对照。
~~~
