# 靶机制作计划：Single-Machine First

**Updated:** 2026-12-02  
**Machine inventory:** `catalog/machine-research.json`  
**Technique taxonomy:** `catalog/web-competencies.json`  
**Composition archive:** `catalog/machine-compositions.json`  
**Architecture evidence:** `catalog/machine-architecture.json`  
**PR:** #110

## 当前决策

**先独立制作一台真实来源靶机，完成验收并记录实际数据；之后再讨论是否合并。**

用户认为先规划多个来源的综合靶场缺少实现依据，容易停留在空谈。因此当前不再把 3–5 个组合方案作为下一步交付，也不在单机实现前合并不同原题。

候选库仍然冻结：不再主动寻找新机器。制作恢复为一次一台，优先 HTB 与 OffSec PG。Java 排最后。

## 1. 当前下一台：HTB Conversor

- 来源：HTB Conversor
- 难度：Easy（来源目录记录）
- 优先级：P1，现有候选队列顺序 1
- Writeup：[0xdf — HTB Conversor](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)
- 现有 main 中没有 `labs/conversor`。
- 当前只制作 Conversor，不与其他机器合并。

### 已确认的原题结构

1. Web：Flask Nmap XML/XSLT 转换应用；用户上传 XML 与 XSLT。真实 `os.path.join` 文件名路径写入缺陷，以及 libxslt 支持的 EXSLT `document` 文件写入路径。
2. Foothold：上传文件写入 `scripts/`；真实 cron 每分钟以 `www-data` 执行该目录下 Python 脚本。
3. User：真实 SQLite `users.db` 存储 MD5 密码哈希；恢复 `fismathack` 凭据后通过真实 SSH 登录。
4. Root：`needrestart 3.7` 与 sudo 规则；保留原题 CVE-2024-48990 / `PYTHONPATH` 提权行为。其他真实替代路径作为实现研究记录，不为题目添加伪限制。

来源证据：0xdf Writeup 的 Recon、Flask `/convert`、cron、SQLite、SSH 和 needrestart 章节。具体组件版本在实现时继续核对并锁定；不得只根据 tags 猜测版本。

### Challenge / Flag 初步边界

先按原题三个权限阶段规划，不提前增加人为漏洞：

| Challenge | 目标 | Flag 位置 |
|---|---|---|
| Conversor Web | 真实 XSLT/文件写入与 cron 执行，取得 Web 用户立足点 | www-data 可读取的 Web 阶段 Flag |
| Conversor User | 从 SQLite 恢复账户凭据并通过 SSH 登录 | `/home/fismathack/user.txt` |
| Conversor Root | 利用真实 needrestart 漏洞完成 Root 阶段 | `/root/root.txt` |

Flag 数量、Challenge 分类和具体路径以实现后的真实攻击行为为准。CI 生成版本化静态 Flag，并同步镜像目标数据、Manifest 与 Challenge `quiz.answer`；容器启动不重新随机生成 Flag。

## 2. 每台靶机的固定交付流程

### A. 原题核查
- 核对官方机器信息、可信 Writeup、真实漏洞版本和完整攻击路径。
- 区分原题的预期路径与 Writeup 中可行的替代路径。
- 记录无法确认的细节，不猜测。

### B. 独立实现
- 一个原题对应一个独立 Lab。
- 优先保持真实应用、组件和漏洞行为；原题 OS/版本作为证据，只有确认可替代时才选择其他实现基线。
- 允许同一原题内多个真实服务/进程；当前仍遵循一个 Lab 一个 Docker 镜像和一个容器。
- 不引入其他来源机器的漏洞来“填满”这个 Lab。

### C. Challenge / Flag
- Challenge 只覆盖当前原题中真实存在的学习目标。
- 一个 Lab 可以有多个 Challenge，分别覆盖 Web、User、Root 或其他自然阶段。
- Flag 放在对应漏洞自然可取得的位置。
- 不为了限制玩家而增加不必要的认证、环境开关或伪接口。

### D. 自动验收
- Docker 构建、启动、健康检查、关键服务和正常业务功能。
- 按该 Lab 声明的真实玩家路径做独立验收；不读取容器内部文件或通过 docker exec 直接取 Flag 来代替漏洞利用。
- 验证 Flag 与版本 Manifest、Challenge 答案一致。
- 记录实际镜像字节数、运行内存、PIDs、启动时间和真实服务版本。

### E. 完成后再选下一台
- 当前 Lab 完成后才从冻结候选库选择下一台。
- 每次只推进一台，不同时开多个制作分支，避免资料和状态混乱。
- 保留每台独立的 Dockerfile、CI 证据和实现说明。

## 3. 什么时候才讨论合并

**不在当前阶段合并。**

至少有若干台独立 Lab 完成并记录实际数据后，再比较：

- 是否存在真正重复的应用或服务，而不只是相同技术标签。
- 组件版本和配置是否兼容。
- 合并后是否仍能保留每个原题的真实漏洞行为和学习路径。
- 合并是否减少实际唯一镜像层/应用依赖，还是反而增加内存和启动成本。
- 一个 Lab 多 Challenge 是否比多个独立 Lab 更容易维护。

合并可以有三种结果：

1. 保持独立：原题组件/漏洞依赖差异大。
2. 复用构建资产：继续独立 Lab，只共享可复用的源码、构建层或服务模板。
3. 新建组合 Lab：有明确的组件兼容和学习收益，且有真实攻击路径与独立 CI。

任何组合都是独立的新实现和新验收，不覆盖或破坏原有单机验收记录。

## 4. 研究资料如何使用

- 461 条机器来源记录继续保留，候选收集冻结。
- #109 的 148 项组合研究继续保留为资料库，不是当前制作队列。
- 7 个 Attack-Technique 组合组只用于以后比较，暂不作为制作任务。
- `web-competencies.json` 的 31 Topics / 219 Skills 用来记录单台机器的学习覆盖，不用来提前拼接机器。
- OS / Runtime 研究只服务于当前单台机器的真实复刻与成本测量。

## 5. Java 最后

保留 Strutted、CozyHosting、Eureka、Principal、RedPanda 的研究资料；当前不扩展 Java，不创建 Java Base，不安排 Java 制作。main 的 Inject 作为已有参考。

## 当前执行状态

- 候选扩充：冻结。
- 当前制作对象：HTB Conversor。
- 跨机器合并：推迟到多台单机完成并有实测数据之后。
- 新建综合 Lab：当前不执行。
