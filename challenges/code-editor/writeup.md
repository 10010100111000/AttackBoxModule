# 一行不差 — 官方题解（已验收）

## 正常业务

先确认在线 Python 编辑器确实能执行程序、显示输出和错误；注册用户可保存和重载自己的代码。上述功能均由真实的 Flask 与 SQLite 业务完成，并非专门为漏洞制作的假界面。

## 风险原因

应用的 Python 执行器尝试用禁止词表限制代码，但实际执行时仍共享服务器程序的全局上下文。这是文本过滤与执行权限边界不一致的问题。服务以 app-production 身份运行，User Flag 存放于 /home/app-production/user.txt。

## 验收状态

独立玩家 HTTP E2E [#47004725557](https://github.com/10010100111000/AttackBoxModule/actions/runs/47004725557) **通过**：浏览器可访问的公开编辑器接收实际 Python 输入，在应用服务的真实权限范围内读取 `/home/app-production/user.txt` 并将获得的 Flag 与 0.1.0 Manifest 对照。该测试没有通过预先创建的测试端点或 `docker exec` 读取文件。完整脚本见 `labs/code/tests/e2e.py`；本专项不强制参与 Linux Root 阶段。

参考：https://0xdf.gitlab.io/2025/08/02/htb-code.html
