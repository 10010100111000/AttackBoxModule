# 综合攻防机器

> 状态：已有综合型 Challenge，靶机实现位于 `labs/zipping/`。本专题只收录跨越多个漏洞边界的组合利用题。

规划重点：由主考点驱动的多阶段入侵、横向移动与提权，不为凑难度堆 CVE。

## 当前可运行挑战

- [File to Execution](zipping-file-to-execution/File%20to%20Execution.md)：复用 Zipping 单一靶机，组合 MariaDB FILE 权限写入与真实 PHP LFI，最终以 `www-data` 身份执行命令。Flag 03 位于执行阶段读取的目标文件中。

## 题目准入

每道题须有明确的首次可见入口、**主要技术关口**、后续转折、可复现性和独立的学习价值；不因为凑数量而重复同一利用方式。

实际工程将放在 `labs/<challenge-slug>/`；同步到平台的学员题面放在本专题的 `<challenge-slug>/<中文名称>.md`。正式正文通过验收后才添加。README.md 用于规划，不会作为挑战导入。
