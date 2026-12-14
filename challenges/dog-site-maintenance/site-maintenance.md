---
summary: 从公开的 Dog Blog 开始，检查本机授权配置并获取 Root Flag。
level: easy
lab: dog
---

# Site Maintenance

Dog Blog 是一个使用 Backdrop CMS 的内容网站。请从分配的靶机初始状态开始，自行侦察公开服务，识别实际运行的 CMS，并沿着网站部署与维护资料取得普通 Linux 用户访问权限。随后检查系统账户和本机管理工具的权限关系，完成 Root 阶段验证。题面不预先提供域名、端口清单、SSH 服务信息或已有 Shell。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{sfb7bixnizrr7xl2}"
match: trim
hint: 调查当前账户被允许以更高权限启动的已有程序。
~~~
