# SQL 注入专题 — 技术分类与选题入口

SQL 注入的 15 个细分技能、已有 Union / Validation / Pebbles / GoodGames、历史八题候选、布尔/时间盲注与 WebSocket 等后续优先级，都统一在 [**Web 靶机开发计划**](../../docs/WEB_LAB_DESIGN.md#技术分类与训练梯度) 中维护。

实际状态以 [机器主清单](../../catalog/web-curriculum.json) 为准；每台机器的特定源码、复现和 CI 保留在各自 `labs/<slug>/`，原有子目录仅供历史研究追溯。

## 当前可运行挑战

- [Broken Query](zipping-broken-query/Broken%20Query.md)：复用 Zipping 单一靶机，考察 PHP 多行正则绕过、MariaDB UNION 与内部记录枚举。Flag 02 存储在真实 MariaDB 表中。


- [Union — UHC Qualifier](../12-union-qualifier/uhc-qualifier.md)：复用 labs/union，考察真实 MariaDB UNION SQL 注入并从单列结果中提取资格 Token。
- [Validation](../10-validation/Validation.md)：真实二阶 SQL 注入与 MariaDB FILE。
- [Pebbles](../08-camera-database/pebbles.md)：真实 ZoneMinder SQL 注入与 MySQL UDF。
