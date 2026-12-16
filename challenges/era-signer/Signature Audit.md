---
summary: 设计工作室希望核对资料协作、账户使用与主机维护之间的权限边界。
level: hard
lab: era
---

# Signature Audit

设计工作室使用网站和文件平台处理日常资料，并维护文件传输与主机运维服务。本练习要求核对这些业务与账户的权限范围。

## 实验访问

从公开可达服务开始调查；网站页面会链接到独立的文件平台。识别文件平台主机名后，再将其映射到同一靶机 IP。

## 提交范围

- 提交文件平台归档材料中的完整 Archive Flag。
- 提交文件传输服务部署资料中的完整 FTP Flag。
- 提交文件平台管理员业务区域中的完整 Identity Flag。
- 提交主机普通系统用户持有的完整 User Flag。
- 提交主机系统管理员持有的完整 Root Flag。

每个提交框对应独立的业务区域或账户身份，请按实际取得的标记归属提交。

请从全新靶机实例开始，不依赖其他 Challenge 的 Flag、会话或已取得的主机权限。先从公开网站和文件平台入口调查，独立恢复普通系统用户访问，再完成签名信任边界审查。

~~~quiz
title: Archive Access Flag
kind: flag
prompt: |
  提交文件平台归档材料中的完整 Archive Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 登录后观察文件列表和下载请求中的对象标识；比较账户实际拥有的文件与接口允许下载的文件。
~~~

~~~quiz
title: Credential Discovery Flag
kind: flag
prompt: |
  提交文件传输服务部署资料中的完整 FTP Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: 从备份中的账户资料恢复凭据后，检查 FTP 暴露的部署审计文件及其中的账户引用。
~~~

~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  提交文件平台管理员业务区域中的完整 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 检查安全问题更新功能是否验证被修改账户的归属，再观察恢复登录后可访问的管理区域。
~~~

~~~quiz
title: Local Access Flag
kind: flag
prompt: |
  提交主机普通系统用户持有的完整 User Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: 关注 FTP 暴露的 PHP 配置与 SSH2 扩展，再回到文件预览功能检查它如何处理流协议。
~~~

~~~quiz
title: Signature Audit Flag
kind: flag
prompt: |
  提交主机系统管理员持有的完整 Root Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: 检查定时监控程序的组写权限与签名验证逻辑；确认它是否验证了可执行内容，而不只是签名身份。
~~~
