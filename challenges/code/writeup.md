# Code — 官方题解（开发稿）

此题解对应 Code 综合挑战，同一 Lab 的两枚 Flag 分别位于 /home/app-production/user.txt 与 /root/root.txt。

## 入口与环境

目标提供真正可用的 Python 在线编辑器，允许匿名运行代码；用户可以注册、登录、保存与管理自己的代码片段。HTTP 执行由 Flask / Gunicorn 提供，个人记录使用 SQLite / SQLAlchemy 持久化。

## User 阶段

原版 Code 的核心问题是把字符串关键字筛选误当成 Python 执行隔离。执行器仍然在拥有应用全局对象的服务进程中运行提交的代码，阻止特定字样不等于限制实际可调用的 Python 对象。经过授权的测试可在真实服务账户范围内确认访问权限，并从 /home/app-production/user.txt 取得 User Flag。

## Root 阶段

应用中的用户数据与 Linux 本地账户之间存在凭据关联。获得本地用户身份后，继续查看其系统权限配置。机器使用的是实际上游 Go Backy 备份工具，配套的 sudo 包装程序仅以字符串替换和路径前缀检查审查输入，后续文件访问仍由 Backy 实际完成。问题在于输入文本的检查结果与最终访问路径之间可能不一致。完整目标是读取 /root/root.txt。

## 验证范围

此题解描述当前重建代码与公开原版资料对应的设计路线。业务与镜像构建检查通过；受控 CI 已从非特权用户出发使用真实 sudo Backy 包装程序将 Root-owned 0600 的**无敏感测试文件**归档，验证了路径限制失效的实际效果。但完整的 Web→User→Root 玩家路径、以及真正 Root Flag 的读取尚未通过独立 E2E；在完成验证前不得标记本题已验收。

参考：https://0xdf.gitlab.io/2025/08/02/htb-code.html
