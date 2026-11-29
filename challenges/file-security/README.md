# 文件处理与文件系统边界

> 状态：已有可运行 Challenge，靶机实现位于 `labs/zipping/`。

规划重点：路径遍历、LFI、文件上传、文件写入、解析器差异与真实服务权限。

## 当前可运行挑战

- [Archive Exposure](zipping-archive-exposure/Archive%20Exposure.md)：复用 Zipping 单一靶机，考察真实 ZIP Unix Symlink 提取与 PHP 应用配置源码泄露。Flag 01 存储在实际使用的 PHP 配置文件中。

## 题目准入

每道题须有明确的首次可见入口、**主要技术关口**、后续转折、可复现性和独立的学习价值；不因为凑数量而重复同一利用方式。

实际工程将放在 `labs/<challenge-slug>/`；同步到平台的学员题面放在本专题的 `<challenge-slug>/<中文名称>.md`。正式正文通过验收后才添加。README.md 用于规划，不会作为挑战导入。
