---
summary: "Cronos 的公开站点与运维工作共用一台服务器。"
level: medium
lab: cronos
---

# 站点与运维

Cronos 在同一台服务器上托管了几项业务。访客看到的是网站，管理员还需要处理日常的网络诊断和维护工作。

~~~quiz
title: 域名记录
kind: flag
prompt: |
  提交域名记录中保存的完整 Flag。
answer: "TTP{cctbjjzdoohnkagq}"
match: trim
hint: 检查正向或反向区域中的信息公开范围。
~~~

~~~quiz
title: 网站管理区
kind: flag
prompt: |
  提交网站管理后台显示的完整 Flag。
answer: "TTP{nkgjrsn2mk2rq72z}"
match: trim
hint: 观察登录流程的真实数据库行为。
~~~

~~~quiz
title: 网站运行账户
kind: flag
prompt: |
  提交网站运行账户持有的完整 Flag。
answer: "TTP{qadsvj5r3akpj4yq}"
match: trim
hint: 分析已登录页面的正常网络诊断请求。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{qqjt5bi3jefgdrnm}"
match: trim
hint: 从低权限账户开始查看定时执行的程序及文件所有者。
~~~
