# OpenAdmin — Writeup

## 目标与复现边界

本 Lab 使用真实 OpenNetAdmin 18.1.1、其原版 xajax 库与 PHP 处理代码。公开原题内部 PHP 应用的完整源码不可得，因此内网应用的登录页、密码校验和私钥展示行为是依据公开 Writeup 重建；不声称其为 HTB 原始源码。

为避免初始 Web Shell 直接读取 Joanna 的私钥或 User Flag，本复现将内部 PHP 应用放在独立的 PHP-FPM pool 中运行，使用专用 internalapp 身份。这个隔离是本复现为保留预期信任边界所做的工程实现，不是对原机内部进程身份的断言。

## 1. 侦察与版本识别

扫描目标，确认 HTTP 80 与 SSH 22。浏览站点并访问 /ona/，识别 OpenNetAdmin 18.1.1。默认 DNS domain 使用 openadmin.test，不使用原题 .htb 域名。

OpenNetAdmin 是一个真实的网络资产管理应用。正常使用者可以通过 standalone login 进入桌面界面并退出。CI 通过原生 xajax 登录流程验证 admin/admin 登录、桌面页面与 logout；这与后续漏洞测试是分开的。

## 2. 原生 xajax 命令注入

OpenNetAdmin 18.1.1 的 www/winc/tooltips.inc.php 中，ws_ping() 将用户提供的 IP 参数拼接到 shell_exec() 的 ping 命令中。未认证的 xajax window_submit 请求可以到达该处理函数。

利用该真实请求路径执行受控命令，确认初始命令执行身份为 Apache 的 www-data。这不是额外添加的模拟命令接口。

此时的文件权限边界也很重要：www-data 可以读取 ONA 的安装配置，但不能遍历 Joanna 的私有 home，也不能读取 /home/joanna/user.txt、加密私钥或内部 PHP 应用源文件。User Flag 不应在初始 Web Shell 阶段提前暴露。

## 3. 数据库凭据复用与 Jimmy SSH

检查 ONA 安装时生成的配置文件：/opt/ona/www/local/config/database_settings.inc.php。该文件包含真实 MySQL 数据库账户 ona_sys 的凭据。该密码与系统账户 jimmy 的 SSH 密码复用。

使用发现的凭据通过原生 OpenSSH 登录 Jimmy。Jimmy 可以访问自己的账户与正常系统资源，但不能读取 Joanna 的 User Flag 或 SSH 私钥。

## 4. SSH 隧道与内部 PHP 应用

枚举 Jimmy 可访问的本机监听服务，发现 Apache 内部应用绑定在 127.0.0.1:52846。通过 SSH 本地端口转发访问该服务。PHP-FPM 监听 127.0.0.1:9001，仅供目标本机 Apache 内部虚拟主机使用，不对攻击者网络开放。

内部应用的登录页使用 Jimmy 的口令 Revealed。登录后进入 main.php，页面会展示 Joanna 的加密 RSA 私钥。该小型内部应用是基于公开 Writeup 对未公开原始应用行为的明确重建。它通过 internalapp 身份读取密钥；公共 Apache 的 www-data 用户无法直接读取其源代码、会话文件或私钥。

保存私钥后，识别其加密口令为 bloodninjas，使用该私钥通过 SSH 登录 Joanna，并读取 /home/joanna/user.txt，取得 User Flag。该文件权限为 0600，只有 Joanna 可以读取。

## 5. sudo nano 权限提升

以 Joanna 身份检查 sudo 授权，发现允许免密运行 /bin/nano /opt/priv。该授权限制了被打开的文件路径，却没有限制 nano 自身的交互式功能。nano 提供读取文件和执行外部命令的快捷键；利用其命令执行提示可以在 sudo 提供的 root 权限上下文中启动 shell，再读取 /root/root.txt，取得 Root Flag。Joanna 在提权前不能读取该文件。

## 根因与修复建议

- 升级 OpenNetAdmin，并修复 xajax 网络诊断参数进入 shell 命令的注入点。
- 不要在 Web 可读配置中保存可复用于系统 SSH 账户的密码。
- 内部管理应用应使用独立凭据；私钥不应向普通用户或 Web 服务身份直接开放。
- 内部应用的会话目录与 PHP-FPM 进程应使用专用权限边界，不能由公共 Web Shell 伪造或读取。
- 不要直接 sudo 授权交互式编辑器。需要维护受保护文件时，应提供参数固定、功能受限的专用程序或脚本。

## 复现与验证边界

- ONA 18.1.1、xajax、ws_ping()、MySQL、Apache、OpenSSH、PHP-FPM 和 nano 均为真实组件。
- 内部 PHP 应用按公开证据重建，不是 HTB 未公开源代码的逐字复刻。
- 两枚 Flag 由版本化 Manifest 生成并同步到镜像种子和三个 Challenge 答案。靶机启动时只验证镜像内 Flag 的格式、属主和权限，不接受运行时 Flag 注入。
- 目标 healthcheck 使用 runuser 切换到 www-data、Jimmy、Joanna 与 internalapp，核对 User/Root Flag、私钥、内部 PHP 源码和会话目录的实际读权限；独立攻击端 E2E 另行验证正常 ONA 管理员登录跨请求持久化、退出后切换 guest、内部 PHP-FPM 端口不可从攻击网络访问、真实 SSH 隧道、Joanna User Flag、sudo nano UID 0 和 Root Flag。
- PHP 7.2 兼容性补丁仅修正上游 ONA MySQL Session Handler 对“会话不存在”的返回值：从 boolean false 改为 PHP user-session read callback 要求的空字符串；数据库错误仍返回 false。真实 ONA 登录和数据库会话机制保留。
- 完整单实例 E2E：[CI #47614025952](https://github.com/10010100111000/AttackBoxModule/actions/runs/47614025952)。固定 Manifest 0.1.0、两枚 Flag 与三个 Challenge 答案一致；攻击链从原生 xajax 到 UID 0 完整通过。目标镜像 132,124,211 bytes；运行内存 214.5 MiB / 768 MiB，44 PIDs。该 PR 分支仅构建验收，没有发布 GHCR。

## Sources

- OpenNetAdmin 18.1.1: https://github.com/opennetadmin/ona/tree/v18.1.1
- Original xajax RCE PoC: https://github.com/amriunix/ona-rce
- https://hackindex.io/writeups/openadmin
- https://h4ckron.github.io/htb-writeup-openadmin/
- https://moisestapia.github.io/htb-writeup-openadmin/
