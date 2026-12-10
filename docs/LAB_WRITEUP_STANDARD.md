# Lab 与 Challenge Writeup 编写规范

本规范区分三种不同文件：**Challenge 专项 Writeup（必需、玩家可见）**、**Lab 级 Writeup（可选、整机参考）**和**内部报告（仅供开发维护）**。

## 1. Challenge 专项 Writeup：每道题必须有

路径：

`challenges/<challenge-slug>/writeup.md`

这是 AttackBox 前端会同步展示给玩家的正式题解。每道 Challenge 都必须有自己的 Writeup，不能因为内容会展示给玩家就省略。

### 必须满足的要求

- **针对当前 Challenge 编写**，不能只复制整台 Lab 的总 Writeup，也不能把其他 Challenge 的 Writeup 改个标题后复用。
- **从靶机初始状态开始**，完整解释玩家如何到达当前 Challenge 的目标；不得假设已完成其他 Challenge 或已经获得其他 Challenge 的 Flag、凭据、Shell、Session。
- Web-only Challenge 只写本题 Web 攻击路径；若本题目标是 User/Root，且从初始状态必须经过网络侦察、Web、凭据发现或其他服务，则必须完整说明这些步骤。
- 写清关键观察、证据、分析推理、命令/请求、Payload、必要输出、利用结果、Flag 获取方式、漏洞根因和修复建议。
- 命令与输出紧邻，命令可复制复现；动态 IP、域名、攻击机地址和随机值使用清晰占位符。
- 不要把真实 Flag 值硬编码在 Writeup 中；说明验证位置和提取方法即可。
- 以当前 Lab 实际实现为准。原题与本地重建有差异时明确标注，不能把原题环境的步骤当成本地靶机已验证行为。
- **默认中文撰写**，保留常用英文技术术语；叙述应像经过技术校对的实战教材，避免泛泛 AI 套话。
- 可以引用第三方 Writeup、官方文档、漏洞公告和源码，但需保留标题、作者/组织和链接。第三方资料用于参考，不替代对当前 Challenge 的独立验证与讲解。

### 推荐内容顺序

不强制每题使用完全相同的小节标题，但应自然覆盖：

1. 目标和初始条件；
2. 侦察与信息发现；
3. 关键证据和分析判断；
4. 漏洞验证与利用过程；
5. Flag/权限目标的验证；
6. 漏洞原理、影响和修复。

只写本题实际需要的内容，不为套模板添加无关阶段。

## 2. Lab 级 Writeup：可选的整机参考

路径：

`labs/<lab-slug>/writeup.md`

Lab 级 Writeup 不要求每台机器都必须另写一份，也不替代任何 Challenge 的专项 Writeup。可以采用以下任一方式：

- 保留一份整台 Lab 的概览或完整攻击链；
- 收集可信第三方作者发布的公开 Writeup 链接；
- 基于英文公开资料整理一份自己的中文 Lab Walkthrough。

**优先有中文版本。** 如果优质资料只有英文，可以保留原文链接，并补充自己的中文讲解或摘要。引用、翻译或转载第三方内容时，应注明作者、标题、原文链接及适用的许可/授权；不要把受版权保护的文章全文无授权复制并署为原创。

Lab 级 Writeup 可以用于整机参考、复盘和理解 Challenge 之间的关系，但不能用脚本从它自动生成各 Challenge 的 Writeup。每份 Challenge Writeup 仍须针对该题单独编写和验证。

## 3. 内部研究与实现报告：只放 reports

所有 Lab 专属的内部材料统一放在：

`reports/<lab-slug>/`

推荐文件：

- `research.md`：原题研究、第三方资料分析、组件版本、漏洞条件、来源与复现可行性。
- `implementation.md`：本仓库的实现决策、组件复用/重建范围、业务差异和技术设计。
- `validation.md`：正常业务、构建、启动、浏览器检查、真实利用 E2E、Flag 一致性、CI 证据和未验证事项。

这些是内部研发资料，不属于 AttackBox 玩家内容。不得把它们合并进 Challenge 正文或 Challenge Writeup。

`labs/<lab-slug>/README.md` 只记录简明运行与维护事实，不替代内部报告。

## 4. 文件边界总结

| 文件 | 是否必需 | 面向对象 | 内容 |
|---|---|---|---|
| `challenges/<slug>/<名称>.md` | 必需 | 玩家 | Challenge 正文、Question、Hint、Flag、Tag |
| `challenges/<slug>/writeup.md` | **必需** | 玩家 | 当前 Challenge 的完整中文优先题解 |
| `labs/<slug>/writeup.md` | 可选 | 整机参考/维护 | Lab 总览、整机 Walkthrough 或第三方参考 |
| `labs/<slug>/README.md` | 必需 | 维护者 | 组件、端口、运行方式和限制 |
| `reports/<slug>/research.md` | 按需 | 内部 | 研究报告 |
| `reports/<slug>/implementation.md` | 按需 | 内部 | 实现报告 |
| `reports/<slug>/validation.md` | 按需 | 内部 | 测试与验收报告 |

