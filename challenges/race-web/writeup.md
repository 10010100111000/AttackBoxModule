# Race Web — Writeup

> 本题复用 `lab: race`，只覆盖 Web 初始访问与 Web 服务端执行。Linux SSH / FIFO / TOCTOU 完整提权链见同 Lab 的 [Race 综合题解](../race/writeup.md)。

## 1. 访问公开 Web 入口

本题的 HTTP 入口已在 Challenge 中给出，直接访问目标首页即可，不需要先扫描端口。

```bash
TARGET="<靶机IP>"
curl -i "http://$TARGET/"
```

检查公开页面、跳转、Cookie 和站点目录。对 Web 根目录进行常规内容发现，留意独立的系统信息页面。

## 2. phpSysInfo 进程列表信息泄露

发现 `/phpsysinfo/` 后，访问页面会遇到 HTTP Basic Authentication。靶场保留了用于训练的 Basic Auth 凭据。进入 phpSysInfo 的 Process Tree，检查 cron 任务及其子进程。

周期性 SFTP 备份进程的命令行参数包含备份账户凭据。注意区分这个凭据与后续 Linux SSH 凭据：它首先用于登录 Grav 管理后台。

## 3. Grav Admin 备份与账户恢复

访问 `/racers/admin/`，使用从进程列表中发现的凭据登录受限的 backup 账户。

该账户拥有 Maintenance 权限，可以使用 Tools 中的原生 Backup 功能。下载备份归档并检查 `user/accounts/` 下的账户 YAML 文件，了解 Patrick 账户的权限和密码恢复状态。

旧备份中的 reset token 可能已经过期。使用未认证会话访问原生 Forgot Password 页面，为 Patrick 提交新的密码重置请求。随后再次使用 backup 账户执行原生备份，从最新的 `user/accounts/patrick.yaml` 中恢复新生成的 reset token。

使用该 token 完成密码重置，再以 Patrick 登录。Patrick 拥有页面编辑权限，但不是完整系统管理员。

## 4. Twig Sandbox Bypass — Web RCE

靶机使用 Grav 1.7.43，受 CVE-2024-28116 影响。具有页面编辑权限的用户可以利用 Twig sandbox bypass 修改 Twig 安全函数配置，并调用系统函数。

在 Grav Admin 的 Pages 中创建启用 Twig 处理的新页面，使用经过验证的 Twig payload 执行命令。确认命令以 `www-data` 身份运行。

## 5. 读取 Web Flag

获得 Web 服务端执行能力后，枚举 Web 进程可读的应用数据与主机文件。Web Flag 位于专门为本 Challenge 设置的受保护文件中，文件由 root 持有，仅向 www-data 组开放读取权限。

读取 Web Flag 后，本题目标完成。无需继续 SSH、用户切换或 Linux Root 提权。

## 漏洞根因与修复建议

- **信息泄露：** 不应让低权限用户访问包含敏感命令行参数的系统进程列表；避免在命令行参数中传递密码。
- **备份账户权限：** 备份功能应遵循最小权限，导出文件不应暴露其他高权限账户的恢复材料。
- **密码重置：** 重置 Token 不应被低权限备份功能读取；应保护 Token 并配置可靠的邮件投递。
- **Twig SSTI：** 升级到已修复版本，并限制可编辑用户能够提交的模板内容。

完成 Web Flag 后，如果希望继续练习 SSH 立足点和 Linux 本地提权，可继续完成同一 Lab 的 Race 综合 Challenge。
