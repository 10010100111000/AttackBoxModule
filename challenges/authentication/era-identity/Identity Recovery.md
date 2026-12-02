---
summary: 结合泄露的站点源码和账户恢复功能，审计安全问题的身份绑定缺陷。
level: medium
lab: era
---

# Identity Recovery

## 实验访问

使用实验环境分配的目标 IP，在攻击盒子 `/etc/hosts` 中添加 `<目标IP> era.test file.era.test`。访问 Web 入口 `http://era.test/` 和文件平台 `http://file.era.test/`；FTP 位于同一目标的 TCP 21 端口。这是仅供实验使用的域名，不需要查询公网 DNS。

## 场景

文件服务使用安全问题作为备用登录方式，登录后还可以修改自己的安全问题。你已获得一个普通账户和网站备份。

## 任务

通过文件平台的账户恢复功能取得管理员会话，访问 `http://file.era.test/manage.php`，提交页面 **Administration audit** 区域中 **Review token** 的值，即 **Identity Flag**。不需要提交备份或 FTP 中的 Flag。

**判题范围：** 只提交上述指定位置的 Flag。它与同一靶机中的其他 Flag 分开判定，阶段之间不要求连续完成。

~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  通过文件平台的账户恢复功能取得管理员会话，访问 `http://file.era.test/manage.php`，提交页面 **Administration audit** 区域中 **Review token** 的值，即 **Identity Flag**。不需要提交备份或 FTP 中的 Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 安全问题更新时，后端使用的是当前登录账户还是请求中传入的用户名？
~~~
