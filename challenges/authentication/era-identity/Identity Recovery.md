---
summary: 结合泄露的站点源码和账户恢复功能，审计安全问题的身份绑定缺陷。
level: medium
lab: era
---

# Identity Recovery

## 场景

文件服务使用安全问题作为备用登录方式，登录后还可以修改自己的安全问题。你已获得一个普通账户和网站备份。

## 任务

检查账户恢复与安全问题修改之间的信任关系，取得管理员会话，并提交管理页面显示的 Identity Flag。

~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  检查账户恢复与安全问题修改之间的信任关系，取得管理员会话，并提交管理页面显示的 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 安全问题更新时，后端使用的是当前登录账户还是请求中传入的用户名？
~~~
