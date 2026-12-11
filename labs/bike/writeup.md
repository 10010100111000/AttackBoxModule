# Bike — Lab Overview

Bike 是一个以邮件通知表单为入口的 Linux Web 靶机。TTP 重建环境使用 Node.js 20、Express 4.18.2 和 Handlebars 4.1.1。公开的原题资料确认了 Node.js / Express / Handlebars 技术栈、模板注入探测、Node.js 命令执行以及 Web 服务以 root 身份运行；原始应用源码和 Node.js 精确版本未能从可访问的公开资料中确认。

本环境保留原题的核心攻击边界：\`POST /\` 的 \`email\` 输入被拼接进 Handlebars 模板源码，旧版模板引擎的对象访问行为允许通过 \`lookup\` 访问构造器，随后经 JavaScript \`Function\` 构造器和 Node.js \`child_process\` 执行系统命令。命令继承 Web 服务的 root 身份，因此本 Lab 的最终命令执行来自 Web 层 SSTI，不包含独立的 SSH 登录或 Linux 本地提权阶段。

TTP 特有的重建内容包括当前页面样式、健康检查、隔离运行方式，以及版本化的随机 TTP Flag。

## 公开参考

- haunter, *HackTheBox — Starting Point — Tier 1 — Linux — Bike*: https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/
- Hacking by Doing, *Hack The Box — Bike*: https://hackingbydoing.com/blog/hack-the-box-bike/
- Mahmoud Gamal, *Handlebars template injection and RCE in a Shopify app*: https://mahmoudsec.blogspot.com/2019/04/handlebars-template-injection-and-rce.html
- GitHub Advisory Database, *GHSA-q42p-pg8m-cqh6*: https://github.com/advisories/GHSA-q42p-pg8m-cqh6
- Handlebars, *Release Notes*: https://github.com/handlebars-lang/handlebars.js/blob/master/release-notes.md
