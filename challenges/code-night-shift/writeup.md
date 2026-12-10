# 夜班守则 — 官方题解（已验收）

## 前置条件

本专项从已有本地 Linux 用户权限出发，不重复要求参加者完成另一道 Web Challenge。目标 Flag 是 /root/root.txt。

## 权限分析

在真实 Linux 环境中检查已登录用户的授权配置，可以看到与系统备份任务有关的高权限程序。此 Lab 构建并安装了开源 Go Backy，而非自制的假备份接口。其包装程序从 JSON 任务读取待归档目录，先进行非递归文本替换和前缀验证，再将输入交给实际备份工具。

## 信任边界

文字上的合法路径与文件系统解析后的实际路径可能不同。这个差异会影响备份程序究竟读取哪些数据。目标是确认高权限维护程序可触达 /root/root.txt，并通过真实的文件访问行为取得 Flag，而非通过替代的调试端点。

## 验收状态

独立玩家完整 E2E [#47004725557](https://github.com/10010100111000/AttackBoxModule/actions/runs/47004725557) **通过**：Web 阶段获得真实 SQLite 凭据摘要，测试词库匹配有效密码，通过 OpenSSH 以 `martin` 身份连接，证实不能直接读取 Root Flag；随后使用 SSH/SFTP 提交真实 Backy JSON 任务，经准许的 sudo 包装程序进行归档，下载该归档并恢复 `/root/root.txt` 中的实际 Flag，与固定 Manifest 验证一致。此专项聚焦 Root 阶段；关联的 Web/SSH 立足点由综合测试链路提供，不在玩家正文透露路径。复现脚本见 `labs/code/tests/e2e.py`。

参考：https://0xdf.gitlab.io/2025/08/02/htb-code.html
