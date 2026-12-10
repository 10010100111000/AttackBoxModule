# Internal Lab Reports

本目录是 AttackBoxModule 的**内部资料区**，用于保存单台 Lab 的研究、实现和验证记录。它不属于 AttackBox 内容导入目录，不会作为玩家 Challenge 发布。

## 目录结构

每台 Lab 使用独立子目录：

`reports/<lab-slug>/`

建议文件：

- `research.md`：原题研究、第三方 Writeup 分析、来源与版本核对、漏洞条件和复现可行性。
- `implementation.md`：本仓库的实现方案、组件复用/重建范围、业务差异、Flag 设计和技术决策。
- `validation.md`：正常业务、浏览器检查、构建/启动、真实玩家侧 E2E、Flag 一致性、CI 链接和未验证项。
- 其他内部记录：可按需要增加，但必须留在该 Lab 的 reports 子目录中。

## 强制边界

1. Lab 专属研究报告、实现报告、源码审计、测试报告和验收报告只放在本目录。
2. 不得将报告放进 `challenges/`，不得将报告内容合并进 Challenge 正文、Question、Hint、Flag Quiz 或 Tag。
3. Challenge 目录只保留玩家可见的 Challenge Markdown 和必要的玩家可见资源；**禁止 `challenges/<slug>/writeup.md`**。
4. `labs/<slug>/README.md` 只保留简明运行与维护事实；`labs/<slug>/writeup.md` 只保留第三方作者已发布的公开 Writeup 参考链接。
5. 报告中可以链接 GitHub PR、CI、源码和外部参考，但不得把未经验证的推测写成事实，也不得将 CI 工程检查冒充玩家侧真实利用。

## 与其他目录的区别

- `docs/`：全局规范、课程设计、分类词表和跨 Lab 的通用资料。
- `reports/`：单台 Lab 的内部研究、实现和验收报告。
- `labs/`：靶机源码、运行说明、配置与外部 Writeup 参考链接。
- `challenges/`：AttackBox 前端会导入的玩家可见 Challenge 内容。
