# main 分支靶机清单

> 本文仅作为阅读入口；机器状态、CI 工作流、运行证据、提交 SHA 和 backlog 的唯一事实来源是 [`catalog/web-curriculum.json`](../catalog/web-curriculum.json)。

> 当前快照：main 已合并 PR #210（Chemistry）与此前 PR #224（Sau User-only）；HTB Codify 由 PR #232 提交审核，尚未合并。2026-12-06。Lab、技能映射与制作状态以 catalog 为准；统计摘要由 `scripts/generate_lab_skill_coverage.py` 生成，CI 检查是否过期。

## 当前总览

<!-- BEGIN GENERATED WEB COVERAGE SUMMARY -->
## Current snapshot

- **58 台 Lab**
- **29 台统一 E2E 通过**
- **24 台专用完整攻击链 CI 通过**
- **3 台专用分段利用 E2E 通过**
- **2 台待完成**
- **0 台当前 E2E 失败**
- **35 个精选知识点/场景变体：14 个已完成、0 个进行中、21 个计划中、0 个阻塞**
- 旧字段 `lab_ci_status`：53 台 `full_chain_ci`、5 台 `partial`、0 台 `unverified`

### Full Web skill coverage

- **31 个 Academy 主题、220 个细分技能**，以 Lab 为单位统计。
- **53 / 56 台 Web Lab** 已声明细分技能；3 台 Web Lab 仍需映射审计。
- 另有 **2 台非 Web/网络服务 Lab**，不纳入 Web 技能映射缺口。
- **61 / 220 个细分技能**至少有一台 Lab 通过对应范围的 E2E。
- **137 条通过对应范围 E2E 的 Lab-to-Skill 映射**，覆盖 16 / 31 个主题。
- 只实现但未明确映射的技能不计入已验证覆盖。

完整逐台考察点见 [Lab-to-Skill 覆盖矩阵](LAB_SKILL_COVERAGE.md)。
<!-- END GENERATED WEB COVERAGE SUMMARY -->

## 已通过 E2E（统一或 Lab 专用）