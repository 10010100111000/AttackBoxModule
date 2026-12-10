# Code — 官方题解（已验收）

此题解对应 Code 综合挑战，同一 Lab 的两枚 Flag 分别位于 /home/app-production/user.txt 与 /root/root.txt。

## 入口与环境

目标提供真正可用的 Python 在线编辑器，允许匿名运行代码；用户可以注册、登录、保存与管理自己的代码片段。HTTP 执行由 Flask / Gunicorn 提供，个人记录使用 SQLite / SQLAlchemy 持久化。

## User 阶段

原版 Code 的核心问题是把字符串关键字筛选误当成 Python 执行隔离。执行器仍然在拥有应用全局对象的服务进程中运行提交的代码，阻止特定字样不等于限制实际可调用的 Python 对象。经过授权的测试可在真实服务账户范围内确认访问权限，并从 /home/app-production/user.txt 取得 User Flag。

## Root 阶段

应用中的用户数据与 Linux 本地账户之间存在凭据关联。获得本地用户身份后，继续查看其系统权限配置。机器使用的是实际上游 Go Backy 备份工具，配套的 sudo 包装程序仅以字符串替换和路径前缀检查审查输入，后续文件访问仍由 Backy 实际完成。问题在于输入文本的检查结果与最终访问路径之间可能不一致。完整目标是读取 /root/root.txt。

## 验证范围

独立完整攻击链 E2E [#47004725557](https://github.com/10010100111000/AttackBoxModule/actions/runs/47004725557) **已通过**。测试从 HTTP 在线编辑器取得实际 User Flag，借由 Web 运行上下文读取 `martin` 的 SQLite MD5 凭据摘要，使用测试词库还原密码并通过 SSH 登录；在确认 Root 文件不可直接访问后，经真实 sudo Backy 归档获取 Root Flag，分别与发布 Manifest 中的两枚固定答案比对。使用的是真实网络访问、SSH/SFTP、Backy 二进制与正常文件系统；没有借助容器内部直接读取来伪造玩家成功。可复现实验步骤见 `labs/code/tests/e2e.py`。完整 E2E 不包含 Worker 部署检查。

参考：https://0xdf.gitlab.io/2025/08/02/htb-code.html
