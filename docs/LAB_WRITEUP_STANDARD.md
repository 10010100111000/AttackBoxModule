# Lab 外部 Writeup 参考链接规范

本文件规定每台 Lab 的外部参考 Writeup 保存方式。**本仓库不再编写或生成供 AttackBox 前端展示的 Challenge Writeup。**

## 1. Lab Writeup 文件只保存外部链接

每台 Lab 使用：

`labs/<lab-slug>/writeup.md`

该文件只保存其他作者已经公开发布的 Writeup 参考信息，不撰写本仓库自己的完整攻击链、技术教程或实现报告。建议格式：

~~~~markdown
# External Writeup References

- **Title:** HTB Caption
  **Author:** 0xdf
  **Source:** 0xdf.gitlab.io
  **URL:** https://0xdf.gitlab.io/2025/01/25/htb-caption.html
  **Notes:** 用于核对原题攻击路径；TTP 自行增加的教学 Flag 与重建差异另记在 reports/caption/。
~~~~

要求：

- 每台新 Lab 至少保留一个可访问的第三方 Writeup 链接。
- 优先选择原题作者、原题解题者或可信社区研究者发布的完整 walkthrough。
- 记录作者/站点、文章标题和 URL；可以补充发布日期及参考范围。
- 官方机器介绍页、漏洞公告、组件源码仓库、视频首页或本仓库自己的文件不能单独充当第三方 Writeup。视频 walkthrough 可作为补充参考，但优先提供可检索的文章。
- 不复制他人文章全文，不把第三方 Writeup 改写成 Challenge 正文或内部报告。
- 如果暂时找不到可信且可访问的第三方 Writeup，不得编造链接；将该 Lab 标记为参考资料待补，不得声称已完成来源核对。

## 2. 内部报告统一放在 reports

所有 Lab 专属的内部材料统一保存在仓库根目录：

`reports/<lab-slug>/`

推荐按需要维护：

- `research.md`：原题资料、外部来源、漏洞版本、原始行为与复现可行性研究。
- `implementation.md`：本仓库的实现决策、复用/重建范围、组件与业务差异。
- `validation.md`：正常业务、构建、启动、浏览器检查、真实利用 E2E、Flag 对应及 CI 证据。
- 其他内部技术记录可以放在同一 Lab 子目录。

这些文件只用于开发、审查和维护，不属于 AttackBox 的内容导入目录。不得把它们放进 `challenges/`，也不得把它们合并进玩家题面。

`labs/<lab-slug>/README.md` 仅维护运行与维护所需的简明事实，不替代内部报告。

## 3. Challenge 不保留 Writeup

- 禁止创建 `challenges/<challenge-slug>/writeup.md`。
- 禁止使用脚本从 Lab 文档生成 Challenge Writeup。
- 禁止在 Challenge 目录保留研究报告、实现报告、测试报告或内部技术笔记。
- Challenge 目录只保留一份玩家可见的 Challenge Markdown，以及该正文实际需要的玩家可见资源。
- Challenge 的正文、Question、Hint、Flag 与 Tag 按 [CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md) 编写。

旧版 `challenges/*/writeup.md`、`labs/*/writeup-challenges.json` 和生成脚本属于已废弃机制；旧 Challenge Writeup 不应继续保留在 main。旧 Lab 中的自编完整 `labs/*/writeup.md` 在逐台复审时迁入 `reports/<lab-slug>/`，并替换为第三方参考链接。
