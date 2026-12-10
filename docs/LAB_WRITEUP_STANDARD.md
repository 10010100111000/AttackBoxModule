# Lab Writeup 母稿与 Challenge 题解生成规范

> 适用于**新制作或仍在制作的 Lab**。已发布旧靶机的分散 Writeup 不自动迁移。本规范只统一题解来源和文章结构，不改变平台解析器、PR 工程验收或 main 镜像发布职责。

## 1. 一处撰写，多处生成

- **唯一母稿**：`labs/<lab-slug>/writeup.md`。先根据已验证的靶机行为写出整台 Lab 的完整、连贯、专业技术题解。它是作者维护的事实来源，平台不会将此文件自动作为 Challenge 题解导入。
- **阶段映射**：`labs/<lab-slug>/writeup-challenges.json` 声明这台 Lab 的每道 Challenge 需要哪些 Flag 阶段，**使用 Challenge slug，而不是显示名称**。
- **派生文件**：`challenges/<challenge-slug>/writeup.md` 由 `scripts/sync_challenge_writeups.py` 原样提取母稿中的公共说明和指定阶段；这是平台实际导入的官方题解。**不得对派生文件再次单独 AI 改写或手动维护第二套技术说法**。修改内容应回到母稿并重新生成。
- **题面不参与生成**：`challenges/<challenge-slug>/<自定义挑战名称>.md` 仍由作者单独编写业务故事、Quiz、Tag；工具不会修改题面、Flag 或答案，也不会触发靶机镜像构建。

## 2. 母稿的固定结构

为了按段提取，母稿**仅固定标记与 Flag 阶段的顺序**；技术叙述应自然、严谨，不强迫每个句子都套模板。每个**独立取得的 Flag** 对应一个稳定的阶段 ID，例如 `web-flag`、`database-flag`、`service-flag`、`user-flag`、`root-flag`；这些名称只是示例，不规定固定顺序或角色，也不限制阶段数量。不要使用真实 Flag 值、Quiz title 或可能重命名的 Challenge slug 作为阶段 ID。

母稿结构示例（**格式示例，不能冒充已经验证的题解**）：

~~~~markdown
# Example Lab — 完整题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与目标
说明正常业务、公开入口、范围、必要的 hosts 操作和阅读本题需要的概念。
仅放各 Challenge 都需要的公共信息，不在这里提前揭示后续 Flag 的答案。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN web-flag -->
## 第一阶段：Web Flag

### 目标与前置条件
说明此阶段从哪个已知公开入口或合法立足点开始、目标是什么。

### 侦察、发现与判断
按玩家视角记录正常操作、观察结果，以及如何由证据定位问题。

### 利用过程与 Flag 验证
写出必要的命令/请求及有意义的响应，说明怎样实际获得本阶段 Flag，
并记录实际执行过的验证范围与证据（不直接粘贴真实 Flag 值）；不要把工程 CI 的内部读取描述成玩家侧利用。

### 原理与漏洞根因
**取得 Flag 后立即解释原因**：先讲必需概念，再分析输入流、信任边界、
组件行为及为何对应操作有效；区分事实、推断与已验证结果。

### 防护、修复与边界
说明切断本阶段问题的修复方法、适用前提及未验证限制。
<!-- TTP-WRITEUP:STAGE:END web-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第二阶段：User Flag
### 目标与前置条件
说明上一阶段得到的已验证立足点，以及本阶段新目标。
### 侦察、发现与判断
此阶段的新证据和分析。
### 利用过程与 Flag 验证
此阶段实际操作、结果与已执行的验证证据。
### 原理与漏洞根因
解释本阶段为何能跨越新的访问或权限边界。
### 防护、修复与边界
针对本阶段的真实根因说明修复。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第三阶段：Root Flag
依照同一顺序写明目标/前提、发现依据、利用与 Flag 验证、原理根因和修复。
<!-- TTP-WRITEUP:STAGE:END root-flag -->

## 全链回顾（仅母稿使用）
可汇总阶段之间的依赖、攻击链及最终改进措施；不自动进入专项题解。
~~~~

**阶段写作顺序固定**：先解释目标与前置条件，再从侦察证据推导利用路径，**实际取得并验证本阶段 Flag 后，紧接着讲清概念、漏洞成因、利用为何有效以及修复方法**，然后再开始下一枚 Flag。Flag 数量不限，不规定必须是 Web→User→Root，也不设固定角色、阶段或 Quiz 数量上限。每个独立取旗目标都须有真实玩家侧 E2E 证据；同一枚 Flag 被多个 Challenge/Quiz 复用时可以复用同一证据。没有实际验证的操作、结果或 Flag 不得写成已完成事实。

标记要求：`COMMON` 恰好一组，`STAGE` 每个 ID 恰好一组，`BEGIN` 与 `END` 严格匹配；标记单独成行，放在正常 Markdown 正文中，不能放进代码块或嵌套。标记之外的内容（如母稿的标题、全链回顾或内部调查附录）**不会进入生成的 Challenge Writeup**。母稿公共段不要含 `#` 顶级标题，因为工具会根据每道 Challenge 自己的文件名生成正式题解标题。

## 3. 为每道 Challenge 选择阶段

同目录添加 `labs/<lab-slug>/writeup-challenges.json`（示例）：

~~~~json
{
  "schema_version": 1,
  "challenges": {
    "example-web": ["web-flag"],
    "example-user": ["web-flag", "user-flag"],
    "example-complete": ["web-flag", "user-flag", "root-flag"]
  }
}
~~~~

- 上述 Challenge slug 各自对应 `challenges/<challenge-slug>/`，且每道题 YAML 的 `lab` 都必须是相同的 Lab slug。**Challenge 名称可自由取，Lab 镜像不因此复制。**
- 只提取选中的阶段，并严格沿用母稿先后顺序。渐进式综合题可以包含重复的前置 Flag；一个 Flag 只写一次母稿，随后被任意多道题引用。
- 独立专项题可以只选择中间某一阶段，但该阶段必须把已验证的前置条件写清楚，使抽取后的文章仍可独立理解；必要时把该题考核的前置阶段一起列入映射。
- 映射用于**题解生成**，不代替 Challenge/Quiz/Flag Manifest 的绑定关系，也不代替 PR 阶段的 Flag/Manifest/初始化数据一致性检查。

## 4. 一条命令生成与校验

新 Lab 的完整母稿和映射写好、且各阶段实际操作与 Flag 结果已有可靠记录后，在仓库根目录执行：

~~~~sh
python3 scripts/sync_challenge_writeups.py --lab example
python3 scripts/sync_challenge_writeups.py --lab example --check
~~~~

第一条根据映射生成所有对应 `challenges/<challenge-slug>/writeup.md`，第二条比较当前派生文件与母稿是否**逐字一致**；不一致就报错，以便放入新 Lab 的 PR CI。命令不调用 AI，不自动推测或扩写利用步骤。生成的文件会带有机器生成标记，不允许直接手改；若目的路径已有不带生成标记的手写 Writeup，脚本会拒绝覆盖，须**另行明确迁移**后再使用。

图片可在母稿中使用 `![说明](images/名称.png)`，源文件位于 `labs/<lab-slug>/images/`；工具会将当前提取内容引用的图片复制到 `challenges/<challenge-slug>/images/`，`--check` 也会核对字节。图片文件名应避免空格、括号，其他相对图片路径不受支持；在线绝对 URL 不复制。参考资料尽量使用可公开访问的绝对链接，避免母稿与挑战目录位置不同导致链接失效。

## 5. 最终质量和发布要求

- **先写母稿，后生题解**：作者只在 `labs/<slug>/writeup.md` 校对事实与术语；各 Challenge Writeup 是按范围截取的副本，不另写不同的漏洞解释。
- **每枚 Flag 一套完整论证**：侦察事实→利用动作和真实结果→Flag 验证→概念与根因→修复；后续阶段以前面结果为前提，但不能凭猜测跳过当前阶段。
- **只收录本题范围**：专项 Challenge 不引用未考核的后续 Flag；全链挑战可包含多阶段。Tag 和玩家题面仍独立按对应 Challenge 编写。
- **检查职责分开**：`--check` 仅证明文档提取一致；PR 工程 CI 另行验证 Flag Manifest、靶机初始化数据和 Challenge 答案一致，以及构建/启动/健康/端口/关键路径；逐阶段真实利用 E2E 必须覆盖每个实际开放的独立 Flag 获取目标。后续阶段可复用已验证的前置立足点，不要求每个阶段都从零重跑完整链；只有实际从公开入口完成整条链时才能标记完整全链 E2E。不能用文档生成成功冒充实际验证。
- **兼容旧内容**：现存手写 `labs/*/writeup.md`、`challenges/*/writeup.md` 暂不批量改写；只对按本规范新制作或明确迁移的 Lab 使用本生成流程。



## 无 Flag 的知识问答阶段

Challenge 可以包含不产生独立 Flag 的知识问答，例如要求玩家根据真实响应确认服务进程身份。若该目标需要独立题解，可在母稿中定义普通学习阶段 ID，并在 writeup-challenges.json 中映射；它与 Flag 阶段使用相同的截取机制，但不得因此创建人为 Flag。

无 Flag 阶段的题解应说明观察证据、判断依据和答案含义，不虚构 Flag 文件或取旗操作。累计 Challenge 可以包含该阶段，也可以只在独立 Web 专项 Challenge 中呈现；阶段映射始终以实际 Challenge 的学习范围为准。