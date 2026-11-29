---
summary: 从 DNS 侦察开始发现 Payroll 登录服务，利用真实 MariaDB SQL 注入提取数据库中的业务记录。
level: medium
lab: trick
---

# 场景

你拿到了一台企业内部业务服务器的目标 IP。公开网站只展示一页简单的介绍，实际业务入口可能部署在其他虚拟主机上。先从网络与 DNS 资产枚举入手，不要假设默认网站就是全部攻击面。

# 连接与 DNS 枚举

靶机使用专用的虚构域名 `trick.test`，不需要访问公网 DNS，也不要使用 trytopwn 的正式域名。

平台启动靶机后会提供目标 IP。先在 AttackBox（Linux）的 hosts 文件中只添加初始域名：

```sh
echo '<TARGET_IP> trick.test' | sudo tee -a /etc/hosts
```

将 `<TARGET_IP>` 替换为平台显示的实际靶机 IP。然后访问 `http://trick.test/`。

接下来直接向靶机的 DNS 服务查询区域信息：

```sh
dig axfr trick.test @<TARGET_IP>
```

区域传送结果会暴露新的主机名。发现后，再将该主机名单独添加到 AttackBox 的 `/etc/hosts`，并访问对应的 Web 服务。**不要提前猜测或批量添加尚未发现的子域名。**

注意：`/etc/hosts` 只负责本机的域名到 IP 映射，不会代替 DNS 查询，也不能执行 AXFR。AXFR 必须通过 `dig` 向靶机的 DNS 服务发起。

# 任务

从发现的 Payroll 登录页面开始，分析正常登录请求和服务端响应。利用 SQL 注入读取数据库中独立保存的 Payroll 记录标记，并提交 Flag。

```quiz
title: Payroll Records
kind: flag
prompt: 利用 Payroll 登录功能中的 SQL 注入，提取数据库中的独立业务标记。
answer: "TTP{pending_database_flag}"
match: trim
hint: 从正常登录请求开始，观察输入如何影响查询结果；不要只停留在认证绕过。
```
