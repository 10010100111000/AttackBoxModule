# Conversor Root — 官方题解

## 1. 检查 sudo 授权

在 SSH 的 `labuser` 会话中检查 sudo 规则。该账户被允许免密执行 `/usr/sbin/needrestart`。目标使用的是上游易受影响的 needrestart 3.7，而不是 Ubuntu 已回补修复的版本。

## 2. 理解解释器进程扫描

CVE-2024-48990 的关键在于 needrestart 为检查 Python 进程而启动解释器，并继承被检查进程的环境。攻击者可以控制一个长期运行的 Python 进程及其 `PYTHONPATH`，使高权限的解释器启动过程加载攻击者控制的 Python 启动模块。

目标的 needrestart 配置会排除部分临时目录，因此测试将进程脚本和启动模块放在 `/dev/shm`，而不是被排除的 `/tmp` 路径。

## 3. 触发高权限解释器加载

保持一个由 `labuser` 启动的 Python 进程运行，并让它的 `PYTHONPATH` 指向可写目录。随后执行 sudo 允许的 needrestart 3.7。它扫描该进程时会启动新的 Python 解释器；解释器自动加载攻击者控制的启动模块，从而在 root 上下文执行。

本 Lab 的完整玩家侧 E2E 在隔离目标容器内验证了该链路。为了忠实模拟主机上的进程可见性，目标容器需要 `CAP_SYS_PTRACE`，但仍保持独立 PID namespace；不需要 privileged 模式、宿主机 PID namespace 或 Docker Socket。

## 4. 验证 Root 权限

利用取得的 root 上下文读取 `/root/root.txt` 并提交 Root Flag。

## 根因与修复

- 升级到包含 CVE-2024-48990 修复的 needrestart 版本。
- 不要向不可信用户授予对易受影响 needrestart 的免密 sudo 权限。
- 高权限进程扫描器不应把被检查进程的 `PYTHONPATH` 等环境变量直接带入新解释器。
- 对解释器启动环境使用可信的固定路径和最小化环境变量。
- 在容器中只授予该漏洞复现所需的最小进程检查能力，并保持 PID namespace 隔离。

## 参考资料

- [Ubuntu — CVE-2024-48990](https://ubuntu.com/security/CVE-2024-48990)
- [needrestart v3.7 source](https://github.com/liske/needrestart/tree/v3.7)
- [0xdf — HTB Conversor](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)
