# 靶机候选与制作选择

> **唯一机器统计来源：** [`catalog/machine-research.json`](../catalog/machine-research.json)

本文件只说明规则，不再维护重复的机器清单或逐台攻击路径。

## 数据职责

- `catalog/machine-research.json`：HTB / OffSec PG / VulnHub 候选、难度、来源、当前状态、统计和制作队列。
- `catalog/web-curriculum.json`：Web 技能覆盖、现有 Lab 与 CI 验收状态。
- `docs/EXISTING_WEB_LAB_INVENTORY.md`：由现有 JSON 生成的可读摘要，不手工维护机器统计。

## 来源优先级

1. HTB Machines
2. OffSec Proving Grounds（优先 OSCP 风格单机）
3. VulnHub（辅助参考；PG Play 中源自 VulnHub 的题目需标明来源）

## 制作原则

- 一台 Lab 对应一台目标主机；同一目标允许多个真实服务、应用、数据库和 loopback 服务。
- 一台机器允许多个独立或链式 Challenge / Flag。
- 不因知识点重复而淘汰好题。
- Web 不必是初始入口；服务枚举、隐藏管理面和内部服务发现都可以成为主要体验。
- 不把纯暴力破解作为主要推进门槛。
- 不制作依赖容器逃逸或宿主机逃逸的题目。
- 不研究通用可配置漏洞演示应用；优先完整真实靶机和有可信来源的单机攻击体验。
- 不等待所有候选审查完成才开始实现；按 JSON 中的制作队列一台一台推进。

## 当前用户决策

- Browsed：明确排除，不进入当前制作队列。
- Environment：单独跟踪，不作为新候选或当前排期阻断项。
- HTB / PG：主要研究来源。
- VulnHub：只作补充，不占用主要研究时间。

## 状态定义

具体状态字段和计数口径以 JSON 的 `status_definitions` 为准。候选已收录不等于已完成技术复现，也不等于已批准制作。

## 制作准入

进入实现前，只需要完成该候选自己的简短 Lab Design：目标体验、真实组件/版本、同机服务关系、Challenge/Flag 划分、Docker 风险和 CI 验收目标。无需为所有候选预先写完整攻击链报告。