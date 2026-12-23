---
summary: 《Active Directory》第3卷介绍组策略的工作原理与管理方式，并讨论细粒度密码策略、域与林结构设计、站点拓扑规划，以及如何根据组策略需求设计组织单位结构。
---

## 第 11 章 组策略入门

组策略涵盖用户和计算机配置、软件部署、安全设置及客户端管理等多个领域。本书聚焦组策略在 Active Directory 设计和管理中的作用，介绍策略存储、链接、筛选、处理和管理机制，不逐项讲解工作站上的具体策略设置。

基于策略的管理由管理员集中定义用户和计算机的运行环境，再由客户端按策略范围和处理规则自动应用。本章介绍组策略的结构与管理机制；第 15 章进一步讨论组策略规划，以及如何设计支持策略应用的 OU 结构。

Active Directory 组策略具有以下特点：

- GPO 链接到站点（Site）、域（Domain）或组织单位（Organizational Unit，OU）；用户和计算机对象根据所在位置及筛选条件应用相应策略。
- GPO 分为计算机配置和用户配置，并可通过安全筛选限定适用的用户、计算机或安全组。
- 注册表策略、安全设置和首选项等扩展可以配置系统行为；部分首选项支持在不再适用时移除由其创建的设置。
- 脚本扩展可以在用户登录和注销、计算机启动和关机时执行脚本。
- 组策略不仅控制桌面外观，还可管理安全配置、系统服务、网络设置和应用程序行为。

组策略使管理员能够统一管理工作站、服务器和用户环境。其设置涵盖屏幕保护程序超时、桌面背景、电源管理、安全选项、服务和应用程序配置。本章重点说明策略如何存储、筛选、处理和应用，不逐项罗列每个设置的用途。

### 11.1 组策略对象的功能

管理组策略对象（Group Policy Object，GPO）的主要工具是组策略管理控制台（Group Policy Management Console，GPMC）。要编辑 GPO 中的具体设置，则使用组策略管理编辑器（Group Policy Management Editor，GPME）MMC 管理单元。

GPMC 提供统一的管理界面，用于创建和管理 GPO、启动 GPME、查看策略结果集（Resultant Set of Policies，RSoP），以及将 GPO 链接到域、站点和 OU。Windows Server 可通过服务器管理器或 `Install-WindowsFeature` 安装组策略管理功能；Windows 10/11 管理工作站通过远程服务器管理工具（Remote Server Administration Tools，RSAT）的“组策略管理工具”功能安装 GPMC，并可在“可选功能”中添加 RSAT。Windows XP、Windows Server 2003、Windows 7 和 Windows Server 2008 R2 的独立安装包及修补程序属于历史兼容资料，不用于当前管理工作站部署。参见 [Microsoft：Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console) 和 [Install Remote Server Administration Tools](https://learn.microsoft.com/en-us/windows-server/administration/install-remote-server-administration-tools)。

组策略可以管理多种配置，例如注册表策略、安全设置、组策略首选项（Group Policy Preferences）、脚本、文件夹重定向及软件安装。这些类别由不同的组策略扩展支持，并非协议规定的四种固定类型。大多数注册表策略设置具有三种状态：已启用、已禁用和未配置。默认情况下，GPO 中的设置均为“未配置”；应用策略时，系统会忽略未配置的设置。因此，只有实际配置过的设置才会对目标产生影响。有些设置只需选择启用或禁用即可，另一些则需要填写多个参数，具体取决于设置本身的功能。

策略状态表示该设置是否由 GPO 配置，不直接描述最终功能状态。设置名称包含“禁用”时，启用该策略会执行其定义的禁用行为；将策略设为“已禁用”则不应用这项禁用规则。解释或部署设置时，应根据该设置的实际定义判断最终行为，而不是只根据名称中的“启用”或“禁用”字样推断。

GPO 可以对 Active Directory 中的计算机和用户应用大量更改。这些设置在 GPME 中分为“策略”和“首选项”两大类，并分别归入“计算机配置”和“用户配置”。两类配置下的项目并不完全相同，因为适用于用户的设置与适用于计算机的设置有所区别。


#### 组策略存储（Group Policy Storage）

组策略由多个相互关联的组件构成，分别负责保存目录元数据、策略文件、管理模板以及客户端处理状态。这些组件并不全部使用同一种复制机制：GPC 通过 Active Directory 目录复制，GPT 和中央存储中的文件通过 SYSVOL 复制。理解这些边界，有助于区分策略配置、管理界面显示和客户端实际应用。

##### 管理模板：ADM 与 ADMX/ADML

管理模板（Administrative Templates）为组策略管理工具提供注册表策略设置的定义、显示名称、说明和可配置选项。早期 Windows 使用 ADM 文件描述这些设置。旧版 GPO 可以在 GPT 的 `Adm` 子目录中保存 ADM 文件，这些文件会随 SYSVOL 一起复制，可能导致相同模板在多个 GPO 中重复存储。

从 Windows Vista / Windows Server 2008 开始，组策略工具支持采用 XML 格式的 ADMX 文件和语言资源文件 ADML。ADMX 保存与语言无关的策略定义，ADML 保存特定语言的显示文本。**ADM、ADMX 和 ADML 都是管理工具使用的模板文件，不是客户端实际应用的策略值。** 客户端处理的是 GPO 中由相应扩展保存的数据，例如注册表策略扩展使用的 Registry.pol；客户端不会在每次策略刷新时重新解析 ADMX 文件。

现代 Windows 10/11 不再附带 ADM 管理模板，现代 GPO 也不会像早期版本那样在每个 GPO 中重复保存一份 ADM 文件。ADMX/ADML 文件通常来自管理工作站本地的 `C:\Windows\PolicyDefinitions`，或来自域级中央存储（Central Store）。中央存储存在时，组策略管理工具会优先使用 SYSVOL 中的中央存储模板。

ADMX Migrator 是早期用于辅助转换自定义 ADM 文件和创建 ADMX 文件的工具，适合作为历史资料了解；它不是现代组策略管理的必需组件。新建或维护模板时，应优先使用当前 Windows 版本提供的 ADMX/ADML 文件，并按 Microsoft 的模板格式维护自定义文件。

**中央存储（Central Store）**

中央存储用于在域内集中保存管理模板，避免每台管理工作站使用不同版本的模板，也避免将模板重复存入每个 GPO。中央存储本身不是 GPO，也不存放某个 GPO 的实际策略值；它只是供 GPMC/GPME 读取的 ADMX/ADML 文件仓库。中央存储中的文件通过 SYSVOL 复制到域控制器。

中央存储创建完成后，GPMC/GPME 会从域 SYSVOL 中的 `Policies\PolicyDefinitions` 目录读取 ADMX/ADML 模板。创建流程如下：

1. 在域 SYSVOL 的 `Policies` 目录下创建 `PolicyDefinitions` 文件夹。例如，域名为 `mycorp.com` 时，路径为 `\\mycorp.com\SYSVOL\mycorp.com\Policies\PolicyDefinitions`。

2. 将管理工作站 `C:\Windows\PolicyDefinitions` 中的 ADMX 文件及其对应语言目录中的 ADML 文件复制到中央存储。ADMX 与 ADML 必须来自配套模板版本；不要混用不同版本的定义文件和语言资源文件。部署前应在暂存目录中检查模板集合，并确认 GPMC 能正常读取。

3. 重新启动 GPMC/GPME，使管理工具重新读取中央存储中的 ADMX/ADML 文件。

Windows Vista / Windows Server 2008 及更高版本支持 ADMX/ADML；Windows XP 和 Windows Server 2003 时代的旧版管理工具不支持中央存储。Windows 10 及更新版本适合用于现代组策略管理，但必须保证管理工作站使用的模板版本与目标策略和应用程序相匹配。

**模板更新与版本管理**

不要在生产中央存储中直接覆盖一半 ADMX 文件，或只复制 ADMX 而遗漏对应语言的 ADML。ADMX 与 ADML 必须保持版本配套，否则 GPMC 可能无法显示设置、报告资源缺失，或将现有配置显示为额外注册表设置。较稳妥的做法是先建立带版本号的暂存目录，例如 `PolicyDefinitions-24H2`，从已更新的 Windows 管理工作站或 Microsoft 发布的模板包中取得完整模板，再合并所需的 Office、应用程序及第三方模板；验证后再切换生产目录，并保留上一版本以便回退。

旧 GPO 中可能仍存在历史 ADM 文件。是否清理应先检查是否仍有旧版管理工具或管理流程依赖这些文件。ADM 文件主要影响旧版 GPO 编辑界面，不是现代客户端应用策略的必要输入；不要为了节省空间而对所有 GPT 执行未经检查的批量删除。

参考：[Microsoft：Create and Manage Central Store](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store)、[Group Policy settings show as Extra Registry Settings](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-settings-show-as-extra-registry-settings)。

##### GPO 在 Active Directory 中的存储结构

域组策略对象（Group Policy Object，GPO）由两个相互关联的部分组成：组策略容器（Group Policy Container，GPC）是 Active Directory 中的目录对象；组策略模板（Group Policy Template，GPT）是 SYSVOL 中的文件及目录结构。目录对象用于表达管理信息、版本、访问控制和策略文件位置，具体策略数据则由适用的扩展存放在文件系统或其规定的其他位置。这样能够利用目录服务的对象模型组织策略，而无需把全部脚本和策略文件存入 DIT。

正常创建的域 GPO 具有对应的 GPC 和 GPT。GPC 中的 gPCFileSysPath 指向 SYSVOL 下的配套目录；GPT 包含 GPT.INI 及适用的 Machine、User 策略数据。Registry.pol、脚本文件、安全配置和各扩展的数据具有各自的格式。软件安装包可以位于扩展指定的其他文件共享，不必把安装程序本体复制进 SYSVOL。某个扩展尚未配置时，其数据文件可以不存在；整个 GPT 缺失则需要检查 GPO 创建或复制状态，而不能视为完整 GPO 的正常形式。

第三方组策略扩展（Client-Side Extension，CSE）可以将自身的配置数据保存在 GPT 之外的存储位置。GPC 中的扩展注册信息用于标识需要处理相应策略的扩展；具体数据格式、存储位置和客户端处理方式由扩展实现定义。

GPO 对象是 `groupPolicyContainer` 类的实例，保存在 Active Directory 的 `CN=Policies,CN=System,DC=mycorp,DC=com` 容器中。

GPO 通过链接（Linking）关联到站点、域或 OU。一个 GPO 可以同时链接到多个位置；同一个位置也可以链接多个 GPO。链接只建立策略与目录范围之间的关联，不会把 GPO 对象移动到该站点、域或 OU 的目录层次中。

图 11-1 使用 ADSI Edit 展示 `CN=Policies,CN=System` 容器及其子项。每个 `groupPolicyContainer` 对象的 `cn` 属性保存 GPO GUID，`displayName` 保存管理界面显示的名称，`gPCFileSysPath` 保存对应 GPT 目录的 UNC 路径。`cn` 中的 GPO GUID 用于关联 GPC 与 GPT，不等同于该目录对象自身的 `objectGUID`。

新建域的 `CN=Policies,CN=System` 容器默认包含两个 GPO：默认域策略（Default Domain Policy）和默认域控制器策略（Default Domain Controllers Policy）。二者使用固定的 GPO GUID：

- *{31B2F340-016D-11D2-945F-00C04FB984F9}* 始终是默认域策略。
- *{6AC1786C-016F-11D2-945F-00C04fB984F9}* 始终是默认域控制器策略。




![GPOs in the Policies container](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663446.webp)


图 11-1. 策略容器中的 GPO

##### 补充原理：同一个 GPO 的两份数据与版本

GPO 与 OU 之间的链接、GPC 目录对象以及 GPT 文件目录不是同一个对象。以 example.test 域中一个名为 Workstation Baseline 的示例 GPO 为例，管理员创建并编辑 GPO 后，域成员需要通过不同协议取得相关信息。

![GPC、GPT 与两类复制通道](./image/diagrams/gpo-gpc-gpt-replication.svg)

*补充示意图：客户端利用 LDAP 获取目录中的链接和 GPC 元数据，再通过 SMB 读取适用的 GPT 文件；DC 之间的 AD 目录复制与 SYSVOL 的 DFSR 文件复制是独立机制。图中不限定两次读取一定由同一物理 DC 提供。*

| 数据位置 | 典型字段或文件 | 用途 |
| --- | --- | --- |
| 站点、域、OU 对象 | gPLink、gPOptions | 保存策略链接及继承相关配置 |
| GPC（groupPolicyContainer） | cn、displayName、gPCFileSysPath | 标识 GPO 并关联 GPT 路径 |
| GPC | versionNumber、flags | 目录侧版本与配置部分的启用状态 |
| GPC | gPCMachineExtensionNames、gPCUserExtensionNames | 标识计算机或用户策略涉及的扩展 |
| GPC | gPCWQLFilter | 关联 WMI 筛选器 |
| GPT 根目录 | GPT.INI | 文件系统侧版本等信息 |
| GPT 的 Machine、User 子目录 | Registry.pol、脚本及扩展数据等 | 保存适用策略的实际内容 |

注意 gPCMachineExtensionNames 与 gPCUserExtensionNames 中的 GUID 列表表达扩展关联信息，不能把它当成 GPO 的安全主体列表或直接解释成要执行的命令。管理模板的 ADMX/ADML 文件用于编辑工具理解设置与显示文本；客户端的注册表策略扩展处理实际策略数据，而不是在每次刷新时重新解析管理界面的模板文件。

**GPO 版本号的两个 16 位部分**

GPC 的 versionNumber 与 GPT.INI 中的 Version 各自使用一个 32 位组合版本值：高 16 位为用户配置版本，低 16 位为计算机配置版本。假设用户版本为 3、计算机版本为 7，则组合值为 3 × 65536 + 7，即 196615（0x00030007）。修改用户配置后，按协议更新相应的用户版本部分，例如变为 4，而计算机版本仍为 7，组合值为 262151（0x00040007）。

GPC 的 `versionNumber` 与 GPT 的 `GPT.INI` 版本值分别保存在目录和 SYSVOL 中；客户端本地缓存的历史版本状态是另一项数据。管理工具更新 GPO 时，必须协调两侧的版本变化。AD 目录复制与 SYSVOL 文件复制彼此独立，复制收敛前不同 DC 可能报告不同版本，同一 DC 上也可能暂时出现 GPC 与 GPT 版本不一致。两侧版本一致是检查复制状态的依据之一，但不能单凭版本相同证明文件内容和访问权限均正确。

排查 GPO 时，除了确认 GPC 是否存在，还应确认对应 GPT 可访问、两侧版本、实际使用的 DC 及 SYSVOL 副本是否健康。单独修复一侧或反复请求客户端刷新，不一定能够解决另一侧的复制问题。

参考：[MS-GPOL：Version Number Update](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/70fd86b1-926a-4dcf-9ce7-6f9d2149c20d)、[GPO Search Reply Message](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/0f601875-751d-4105-9fd3-7a6dd5fae7cb)、[MS-GPOD：Completing the GPO Configuration](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/d360d288-d7d5-49a9-83be-603805da1379)、[SYSVOL DFSR migration](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/sysvol-dfsr-migration-fails-after-in-place-upgrade)。

##### SYSVOL 中的组策略文件复制

早期 Active Directory 域使用文件复制服务（File Replication Service，FRS）复制 SYSVOL。Windows Server 2008 引入了基于分布式文件系统复制（Distributed File System Replication，DFSR）的 SYSVOL 复制机制。DFSR 是现代域控制器的 SYSVOL 复制方式；仍使用 FRS 的旧域必须按 Microsoft 的迁移流程转换到 DFSR。Windows Server 2019 及后续版本的域控制器提升要求域已完成 SYSVOL 的 DFSR 迁移，不能在仍使用 FRS 的域中直接部署这些版本的 DC。迁移前提、状态和步骤见 [Microsoft：Migrate SYSVOL replication from FRS to DFS Replication](https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/migrate-sysvol-to-dfsr)。

在 Windows Server 2008 域功能级别及更高版本中创建的新域使用 DFSR 复制 SYSVOL。由较低域功能级别升级而来的旧域可以继续使用 FRS，直到管理员执行 SYSVOL 迁移。迁移要求域功能级别达到 Windows Server 2008 或更高版本，并使用 `dfsrmig` 管理迁移状态。

SYSVOL 从 FRS 迁移到 DFSR 是一个有明确状态的域级迁移过程。Microsoft 的迁移指南详细说明了前提条件、全局迁移状态、各阶段的检查方式以及回退边界。这里概述迁移阶段，具体执行前应先阅读 [Microsoft：SYSVOL replication migration guide](https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/migrate-sysvol-to-dfsr) 和 [dfsrmig 命令参考](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dfsrmig)。概括而言，迁移过程分为四个阶段：

1. 迁移开始
2. Sysvol 已准备状态
3. Sysvol 已重定向状态
4. 已消除状态

在已准备状态中，会在 Active Directory 中创建新的 DFS-R 对象，每个域控制器( Domain Controller ,DC)都会创建一个新的 *Sysvol_DFSR* 文件夹，并将自身 SYSVOL 文件夹的内容复制到其中。随后，DFS-R 服务开始进行初始化。当所有域控制器都达到已准备状态后，即可继续执行步骤 3。

进入已重定向状态时，每个域控制器都会使用自进入已准备状态以来对活动 Sysvol 共享所做的任何更改来更新其 *Sysvol_DFSR* 文件夹。随后，域控制器会修改 Sysvol 共享，使 *Sysvol_DFSR* 文件夹作为 Sysvol 共享出去。当所有域控制器都达到已重定向状态后，即可继续执行步骤 4。

进入已消除状态后，用于复制 Sysvol 的 NTFRS 设置会被移除，旧的 *Sysvol* 文件夹也会从文件系统中删除。至此，将 Sysvol 迁移到 DFS-R 复制的工作即告完成。

在进入“已消除（Eliminated）”状态之前，迁移可以按阶段回退到较早状态；进入该状态后，FRS 已被移除，`dfsrmig` 不再支持回退到 FRS。迁移前应确认所有 DC 已完成 DFSR 复制并达到目标状态，再推进到最终阶段。

### 11.2 组策略的工作原理

本节将进一步介绍组策略对象（Group Policy Object，GPO）的工作方式，重点讨论两个方面：

- GPO 如何与 Active Directory 配合工作；
- GPO 应如何管理和应用。

组策略的基本概念并不复杂，但在实际环境中的应用可能相当复杂。每个 GPO 都包含两个部分：计算机配置和用户配置。计算机配置用于管理计算机本身，例如启动脚本或对系统注册表的修改；用户配置则用于管理用户环境，例如注销脚本或对用户注册表的修改。一个 GPO 可以只包含计算机设置、只包含用户设置，也可以同时包含两者。

#### 组策略对象与 Active Directory

GPO 是按域存储的独立目录对象，可以链接到站点、域或组织单位（Organizational Unit，OU）。GPO 保存在创建它的域中；站点对象位于 Configuration 命名上下文，站点链接不会改变 GPO 的存储域。站点链接可以指向林中任意域保存的 GPO。

GPO 只能链接到站点、域和 OU，不能直接链接到普通容器。存储在普通容器中的用户和计算机仍会根据其所属域及计算机所在站点，接收适用的 GPO。

管理员先在目标域的 `Group Policy Objects` 容器中创建 GPO，再将其链接到站点、域或 OU。GPMC 可以在域或 OU 上执行“创建并链接 GPO”；站点节点只提供“链接现有 GPO”，因此站点策略必须先在某个域中创建，再链接到站点。GPO 对象始终保存在创建它的域的 `CN=Policies,CN=System` 容器中；链接只建立作用域关联，不会移动 GPO 对象。参见 [Microsoft：Working with Group Policy Objects using GPMC](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789193(v=ws.11))。

GPO 的适用范围由链接位置确定。计算机配置根据计算机对象所在的站点、域和 OU 层次结构筛选；用户配置根据用户对象所在的域和 OU 层次结构筛选，站点级用户策略则使用用户登录计算机所在的站点。计算机通过 IP 子网映射到 Active Directory 站点，因此同一用户在不同站点的计算机上登录时，可能取得不同的站点级用户策略。最终应用还取决于链接状态、继承、配置部分是否启用、安全筛选、WMI 筛选及客户端扩展。参见 [Microsoft：Group Policy processing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing)。

链接到域的 GPO 进入该域用户和计算机的候选范围；链接到 OU 的 GPO 进入该 OU 及其子 OU 中对象的候选范围。子域是独立的域策略范围，不会因为 DNS 域名或目录命名结构存在父子关系而自动继承父域的 GPO。阻止继承、强制链接和筛选条件会进一步改变最终候选列表。

可以在 GPMC 中打开 GPO 的属性，并查看“作用域（Scope）”选项卡，以确认该 GPO 链接到了哪些位置。图 11-2 展示了一个名为 Desktop Policy 的 GPO。在该示例中，它只链接到 Desktops OU。

![Identifying GPO links](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663447.webp)

图 11-2. 标识 GPO 链接

这里需要记住三点：

- GPO 只能链接到站点、域和 OU。
- 同一个 GPO 可以链接到目录树中的多个位置。
- 默认情况下，GPO 会影响其链接范围内的所有用户和计算机。

接下来需要考虑更复杂的情况：如果多个 GPO 同时适用于某个用户或计算机，系统会按什么顺序处理？如果多个 GPO 设置了相互冲突的值，哪个设置会生效？为什么管理员会希望将同一个 GPO 链接到目录树中的多个位置？又该如何阻止 GPO 应用于特定用户或计算机？下面将逐一介绍这些问题。

#### 对多个策略的应用顺序进行排序

假设某个站点的所有用户都需要运行一个登录脚本，以加载该站点本地的 Intranet 主页；同时，域 GPO 需要为域内所有用户设置 *My Documents* 文件夹的位置；此外，某个特定 OU 中的用户还需要按指定顺序运行两个登录脚本。

GPO 按照一个固定顺序应用，通常称为 *LSDOU*：首先应用本地策略（Local），然后依次应用站点（Site）、域（Domain）和组织单位（OU）策略。图 11-3 展示了这一顺序。

![Order of policy application](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663448.webp)

图 11-3. 策略应用顺序

如果同一站点、域或 OU 链接了多个 GPO，管理员可以通过链接顺序控制它们的优先级。链接顺序编号为 `1` 的 GPO 优先级最高，最后处理；编号越大，优先级越低，越早处理。因此，某一层级内的 GPO 先处理低优先级链接，再处理高优先级链接。GPO 按本地、站点、域、父 OU 到子 OU 的 LSDOU 顺序处理；不同站点的 GPO 不会影响当前计算机。父域链接的 GPO 也不会自动应用到子域对象。参见 [Microsoft：GPMC 中的 GPO 链接顺序](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console) 和 [MS-GPOL：GPO Processing Order](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52)。

与域层级不同，OU 层次结构会直接影响 GPO 的应用。GPO 链接会沿 OU 树向下继承：子 OU 除了处理自己直接链接的 GPO，还会继承父级 OU 的 GPO 链接。因此，站点和域 GPO 处理完毕后，系统会按照 OU 从上到下的层级顺序应用相应策略。

默认 LSDOU 顺序会受到阻止继承（Block Inheritance）、强制链接（Enforced）和安全筛选等机制影响。阻止继承改变上级 GPO 是否进入下级容器的候选列表；强制链接提高该链接的优先级，并使其不受下级阻止继承影响；安全描述符则决定用户或计算机是否具有读取和应用 GPO 的权限。

例如，用户 Paul Burke 的 DN 如下（参见图 11-4）：

~~~
cn=PaulBurke,ou=Databases,ou=Gurus,ou=Financial Sector,dc=mycorp,dc=com
~~~

Paul 登录计算机时，首先处理其所在站点的 GPO，然后处理 *mycorp.com* 域的 GPO。接下来依次处理 Financial Sector OU、Gurus OU 和 Databases OU 上的 GPO。由此可见，OU 层次结构的设计会直接影响 GPO 的处理顺序。

![Graphical representation of the location of the PaulBurke user](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663449.webp)

图 11-4. PaulBurke 用户位置的图形表示

每个 GPO 同时包含计算机配置和用户配置两个部分，但客户端在不同处理阶段只应用相应部分。计算机启动时，系统根据计算机对象的站点、域和 OU 位置处理适用的计算机配置；用户登录时，系统根据用户对象的位置处理适用的用户配置。[2]

域用户的默认密码策略、账户锁定策略和 Kerberos 策略由域级账户策略控制，必须定义在链接到域根的 GPO 中，并由该域的域控制器执行。将这些账户策略设置在 OU 级 GPO 中，不会为该 OU 内的域用户创建独立的域账户策略；密码和账户锁定设置只会影响接收该 GPO 的成员计算机本地 SAM 账户，Kerberos 策略不适用于本地 SAM 账户。不同域用户或组需要不同的密码和账户锁定策略时，应使用细粒度密码策略（Fine-Grained Password Policy，FGPP），通过密码设置对象（Password Settings Object，PSO）将策略分配给用户或全局安全组，而不是直接链接到 OU。PSO 不包含 Kerberos 策略。第 12 章将详细介绍这一机制。参见 [Microsoft Learn：Account Policies](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/account-policies) 和 [Group Policy Settings Used in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/group-policy-settings-used-in-windows-authentication)。

#### 组织单位中的标准 GPO 继承规则

GPO 中未配置的设置会被忽略，只有实际配置的设置才会参与策略应用。父级和子级 OU 之间可能出现以下几种情况：

- 父级 GPO 配置了某项设置，而子级 GPO 没有配置该设置。
- 父级 GPO 配置了某项设置，子级 GPO 也配置了该设置，但两个值并不冲突。
- 父级 GPO 和子级 GPO 都配置了同一项设置，而且两个值相互冲突。

如果父级 OU 的 GPO 配置了某项设置，而子级 OU 没有配置该设置，那么子级会继承父级的设置。这是默认的继承行为。

如果父级 OU 和子级 OU 的 GPO 配置了不同且不冲突的设置，那么两者都会生效。例如，父级 GPO 配置一个登录脚本，子级 GPO 配置另一个登录脚本；只要两者不会互相冲突，两个脚本都会运行。

在未使用强制链接且两个 GPO 均适用的常见情形中，对于采用覆盖语义的同一设置，子 OU 的较高优先级设置通常生效。但不同扩展可以采用累积、合并或各自的冲突处理规则，不能将所有策略都理解为简单的“最后写入者获胜”。

父级 GPO 可以链接到站点、域或父 OU；本地 GPO 则作为客户端本机策略参与最先处理的层级。


#### 在组织单位 GPO 中阻止继承和覆盖阻止

可以强制将链接至树中某个 OU 的 GPO 设置作为子级的最终设置应用。

阻止继承（Block Inheritance）是域或 OU 的设置，阻止普通上级站点、域和 OU 链接向下进入相应分支的策略列表。强制（Enforced）链接是例外；在该容器上直接建立的适用链接也不会因为容器开启阻止继承而被禁用。

阻止继承只影响从 Active Directory 上级站点、域和 OU 继承的非强制 GPO 链接，不会禁用客户端本地 GPO。请回顾图 11-4。假设用户 *PaulBurke* 位于 Gurus OU 下的 Databases OU：

- 如果在 Databases OU 上阻止继承，来自 Gurus OU 及更高层级的普通 GPO 链接将不再适用。PaulBurke 仍会接收直接链接到 Databases OU 的 GPO，以及任何适用的上级强制（Enforced）链接。
- 如果在 Gurus OU 上阻止继承，来自 Gurus 上级的普通 GPO 链接将被阻断；但直接链接到 Gurus OU 和其下级 Databases OU 的 GPO 仍会应用，适用的上级强制链接也仍然有效。

阻止继承会影响从该 OU 开始的整个下级分支。实际上，可以在 *mycorp.com* 域内的任何 OU 上启用这一设置。例如，如果希望阻止普通域级和站点级 GPO 进入 Financial Sector OU 分支，可以在该 OU 上阻止继承；但必须同时检查是否存在仍会生效的强制链接。

当 OU 分支的管理权限被委派给其他管理员时，阻止继承和子级 GPO 的优先级会影响上级策略的控制范围。上级管理员将 GPO 链接到父 OU 后，分支管理员仍可在下级 OU 启用阻止继承，阻断该分支继承的普通上级链接；他们也可以在下级 GPO 中配置与父级冲突的设置。对于采用覆盖语义的设置，下级 GPO 的较高优先级值会生效。因此，委派 OU 管理权限时，必须同时规划 GPO 编辑权限、链接管理权限和继承设置权限。

在 GPMC 中，右键单击域或 OU 并选择“阻止继承”，即可设置该容器的继承选项，如图 11-5 所示。




![Blocking inheritance with the GPMC](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663450.png.webp)


图 11-5. 使用 GPMC 阻止继承

强制（Enforced）是应用于单个 GPO 链接的选项。启用后，该链接会越过下级容器的“阻止继承”，并使该链接中的设置保持高于下级普通链接的优先级。强制不会修改 GPO 本身的 ACL，也不会自动授予任何管理员编辑 GPO 或管理链接的权限。在 GPMC 中右键单击 GPO 链接并选择“已强制”，即可启用该选项，如图 11-6 所示。

![Group policy link context menu](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663451.webp)


图 11-6. 组策略链接上下文菜单

“强制”是链接级别的设置。同一个 GPO 链接到多个站点、域或 OU 时，各链接分别配置强制状态；不存在对 GPO 对象本身设置一次、使它在整个域或林范围内全局强制的选项。

假设 Finance OU 是父级，Experts OU 和 Databases OU 是它的两个子 OU。Finance OU 上链接的 GPO 将某个注册表值设为 `1`；Experts OU 上的另一个 GPO 将同一设置改为 `0`；Databases OU 则启用了“阻止继承”。在默认继承下，Experts OU 的子级设置会覆盖 Finance OU 的冲突值，Databases OU 则不会继承 Finance OU 的普通 GPO 链接。将 Finance OU 上的 GPO 链接设为“强制”后，该链接会越过 Databases OU 的阻止继承，并在冲突设置上保持高于 Experts OU 普通链接的优先级。Experts 和 Databases 上的其他非冲突设置仍可应用。强制只改变该 GPO 链接的继承与优先级，不修改 GPO ACL，也不授予任何管理员新的编辑权限。

**管理委派与继承边界**：不同层级的管理员对策略控制范围存在冲突时，应分别审查 GPO 编辑权限、站点或 OU 的链接管理权限，以及继承设置的管理权限。强制链接影响策略选择与优先级，不会修改 GPO 本身的 ACL，也不能替代合理的委派设计。参见 [Microsoft：Group Policy scope](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope)。

#### 组策略的刷新与客户端处理

需要立即触发策略刷新时，可以使用 Windows 自带的 `gpupdate`。如果待应用设置要求计算机启动或用户登录阶段处理，`gpupdate` 会提示是否重启计算机或注销用户。`gpresult` 用于查看当前用户和计算机实际应用的策略结果；命令成功结束并不代表所有需要前台处理的设置已经生效。

Windows Server 2012 和 Windows 8 时代的组策略管理工具增加了 Invoke-GPUpdate cmdlet，用于安排本地或远程组策略刷新。它与客户端直接运行 gpupdate 的目标相似，但远程触发需要相应管理权限及网络条件，成功安排刷新并不证明目标已成功应用所有设置。

对于数天不关闭计算机或从不注销系统的用户,刷新非常有用。在这种情况下,组策略对象( Group Policy Object ,GPO )会以常规方式应用,但会在很长一段时间内以极不规律的间隔应用。设置策略刷新意味着你可以按自己决定的任何时间间隔将那些设置应用于此类用户。

##### 组策略刷新频率

默认情况下，Windows 工作站和成员服务器每 90 分钟刷新一次策略，域控制器（Domain Controller，DC）每 5 分钟刷新一次。为避免所有计算机同时向 DC 请求策略，工作站和成员服务器会在刷新周期上增加一个最长 30 分钟的随机偏移；域控制器的默认偏移为 0 分钟。刷新间隔和偏移间隔均可通过组策略配置。

计算机策略的注册表值位于 `HKLM\Software\Policies\Microsoft\Windows\System`，对应的策略设置位于“计算机配置”→“管理模板”→“系统”→“组策略”。这些值由 GPO 管理，不应通过逐台手动修改注册表来维护。具体值列于表 11-1。



表 11-1. 计算机组策略刷新注册表值

| 注册表值名称                     | 描述                                                         |
| -------------------------------- | ------------------------------------------------------------ |
| `GroupPolicyRefreshTime`         | *说明:*域成员的刷新间隔*数据类型:* `REG_DWORD`*有效范围:* 0 – 64,800 分钟 |
| `GroupPolicyRefreshTimeOffset`   | *说明:*域成员的偏移间隔*数据类型:* `REG_DWORD`*有效范围:* 0 – 1,440 分钟 |
| `GroupPolicyRefreshTimeDC`       | *说明:*域控制器的刷新间隔*数据类型:* `REG_DWORD`*有效范围:* 0 – 64,800 分钟 |
| `GroupPolicyRefreshTimeOffsetDC` | *说明:*域控制器的偏移间隔*数据类型:* `REG_DWORD`*有效范围:* 0 – 1,440 分钟 |

用户策略的注册表项位于 `HKCU\Software\Policies\Microsoft\Windows\System` 键下。具体值列于表 11-2。



表 11-2. 用户组策略刷新注册表值

| 注册表值名称                     | 说明                                                         |
| ------------------------------ | ------------------------------------------------------------ |
| `GroupPolicyRefreshTime`       | *说明:* 用户的刷新间隔*数据类型:* `REG_DWORD`*有效范围:* 0 – 64,800 分钟 |
| `GroupPolicyRefreshTimeOffset` | *说明:* 用户的偏移间隔*数据类型:* `REG_DWORD`*有效范围:* 0 – 1,440 分钟。 |

将计算机或用户策略的刷新间隔设为 `0` 不会关闭后台刷新。MS-GPOL 规定，Windows 会忽略该值，并将相应刷新基准设为约 7 秒，显著增加网络请求和客户端处理负担。禁用周期性后台刷新应使用“关闭组策略后台刷新”（Turn off background refresh of Group Policy）策略，而不是把刷新间隔设为 `0`。参见 [MS-GPOL：Appendix A—Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/464c123c-a6f3-4c90-8194-9a58c96d6b41)。

#### 应对组策略导致的性能下降

组策略处理会增加计算机启动和用户登录阶段的工作量。实际耗时取决于适用 GPO 的数量、客户端扩展（CSE）执行内容、目录和 SYSVOL 的访问延迟，以及筛选器的计算开销。性能优化应减少不必要的 GPO 链接和昂贵的扩展操作，同时保留必要的安全与配置策略。规划时应在代表性客户端上测量前台处理时间，并据此调整策略结构。

##### 限制适用的组策略对象( Group Policy Object ,GPO )数量

Microsoft 的组策略设计指南建议将 OU 层次结构控制在 10 层以内。这是便于管理和排查的设计建议，不是 Windows 的硬性深度限制。策略处理成本主要取决于客户端实际取得并处理的 GPO 数量及各 CSE 的工作量；在 GPO 数量和扩展行为相同的情况下，链接分布在 3 层还是 10 层 OU，通常不会像额外增加多个 GPO 那样显著增加处理时间。

##### 限制跨域链接

GPO 可以链接到同一林中另一个域的站点、域或 OU。例如，管理员可以将 `mycorp.com` 域中保存的 GPO 链接到 `child.mycorp.com` 域中的 OU。该操作要求具备目标目录位置的 GPO 链接权限，并且客户端能够访问 GPO 所在域的目录服务和 SYSVOL。GPMC 不支持将一个林中的 GPO 链接到另一个林的目录位置。

跨域链接会引入对源域 DC、DNS、信任和 SYSVOL 网络路径的依赖。`child.mycorp.com` 的客户端应用来自 `mycorp.com` 的 GPO 时，必须能够读取源域中的 GPC 和 GPT；跨 WAN 访问会增加策略获取延迟，并扩大故障排查范围。需要在多个域使用相同策略时，应在各域分别创建 GPO，并通过 GPMC 备份/导入或其他受支持的配置复制流程分发设置，而不是让远程客户端长期依赖源域的 SYSVOL。

有关 GPO 和广域网（Wide Area Network，WAN）链接的详细信息，见下文“GPO 如何在慢速链接上工作”。

##### 限制站点策略( Site Policies )的使用

在多域环境中使用站点链接 GPO 时，需要特别关注 GPO 的存储域和目标客户端所在域。GPO 是按域存储的目录对象：GPC 位于创建该 GPO 的域中，配套 GPT 位于该域的 SYSVOL 中；将 GPO 链接到站点，并不会把 GPO 本身存储到站点对象中。站点链接 GPO 的存储位置取决于创建它时所选择的域，而不是固定在林根域。GPMC 不提供直接在站点上“创建并链接”GPO 的操作；管理员需要先在某个域中创建 GPO，再使用“链接现有 GPO”将其关联到站点。

站点链接 GPO 可以应用于该站点内不同域的用户和计算机，但实际应用仍受安全筛选、WMI 筛选和 GPO 权限限制。如果 GPO 存储在与目标客户端不同的域中，客户端就需要访问该源域的域控制器和 SYSVOL，并满足 DNS、信任和权限要求。将站点 GPO 集中存放在林根域是一种可选的管理设计，并非系统默认行为；如果目标客户端需要跨 WAN 访问源域，可能增加策略获取时间和故障排查复杂度。参见 [Microsoft：Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console) 和 [Working with Group Policy Objects using GPMC](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789193(v=ws.11))。

站点级 GPO 适用于按网络站点划分的用户和计算机。使用站点级策略会增加一个管理范围，故障排查时必须同时检查站点链接、域链接和 OU 链接。站点 GPO 的 GPC/GPT 若存储在远离客户端的域中，客户端还必须跨 WAN 访问源域的目录服务和 SYSVOL。部署前应确认站点划分、GPO 存储域、网络路径和故障恢复方案。

##### GPO 在慢速链路上的处理

慢速链路检测用于判断客户端与为其提供策略的域控制器（Domain Controller，DC）之间的连接速度。默认阈值为 500 Kbps（千比特每秒），而不是 500 KB/s（千字节每秒）。计算机配置和用户配置分别具有慢速链路检测设置；管理员可以分别调整两者的阈值。将阈值设为 0 时，系统会把所有连接都视为快速连接。

慢速链路并不意味着整个 GPO 一律应用或一律跳过。组策略由多个客户端扩展（Client-Side Extension，CSE）负责处理；扩展可以定义自己在慢速链路上的行为，管理员也可以通过相应策略控制是否允许扩展跨慢速连接处理。因此，应区分链路判定、扩展是否允许跨慢速链路处理，以及扩展是否需要前台同步处理这三个问题。

##### Windows 2000、Windows XP 和 Windows Server 2003 的历史检测算法

在 Windows 2000、Windows XP 和 Windows Server 2003 中，Group Policy 使用 ICMP Echo 请求检测 DC 的可达性并估算链路速度。以下伪代码展示了该时期使用的检测思路：

```
Ping server with 0 bytes of data :
   Receive response#1 as a time in milliseconds (ms)
If response#1 < 10ms Then
   Exit as this is a fast link
Else
   Ping server with 2KB of uncompressible data :
      Receive response#2 as a time in milliseconds
   Calculate Total-speed as response#2-response#1
End If

Ping server with 0 bytes of data :
   Receive response#1 as a time in milliseconds
If response#1 < 10ms Then
   Exit as this is a fast link
Else
   Ping server with 2KB of uncompressible data :
      Receive response#2 as a time in milliseconds
   Calculate Total-speed as Total-speed + (response#2-response#1)
End If

Ping server with 0 bytes of data :
   Receive response#1 as a time in milliseconds
If response#1 < 10ms Then
   Exit as this is a fast link
Else
   Ping server with 2KB of uncompressible data :
      Receive response#2 as a time in milliseconds
   Calculate Total-speed as Total-speed + (response#2-response#1)
End If

'Average the total time difference across the three measurements
Difference-in-milliseconds = Total-speed / 3

'The historical algorithm accounts for 2 KB transferred in each direction:
'2 * 2 KB * 1000 ms/sec = 4000 KB/sec (decimal units)
'Convert bytes to bits: 4000 * 8 = 32000 Kbps
Kbps-value = 32000 / Difference-in-milliseconds
```

旧版算法重复测量三次，取每次 2 KB Echo 请求与基准探测之间的时间差平均值。Echo Reply 会返回相同大小的数据，因此每轮往返按两个方向各传输 2 KB 计算，总计 4 KB。按十进制单位换算，4 KB × 1,000 ms/s × 8 bit/byte = 32,000 Kbit·ms/s，因此估算链路速度为 `32,000 / 平均时间差（ms）` Kbps。平均时间差为 64 ms 时，估算值为 500 Kbps。该算法只用于理解 Windows 2000、Windows XP 和 Windows Server 2003 的历史实现，不适用于现代客户端。参见 [Microsoft：Windows Server 2003 Deployment Kit—Designing a Managed Environment](https://www.microsoft.com/en-us/download/details.aspx?id=13750) 和 [MS-GPOL：Appendix A—Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/464c123c-a6f3-4c90-8194-9a58c96d6b41)。

从 Windows Vista 和 Windows Server 2008 开始，Group Policy 改用网络位置感知（Network Location Awareness，NLA）服务，根据客户端与 DC 之间的正常网络流量估算链路速度，不再依赖旧版 ICMP 探测算法。微软的 [MS-GPOL 产品行为说明](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/464c123c-a6f3-4c90-8194-9a58c96d6b41)明确区分了旧版系统使用 ICMP，以及较新系统通过 NLA 估算链路速度的行为。

##### 慢速链路上的客户端扩展处理

以下是 Windows Server 2003 时代的慢速链路处理默认值。该表用于说明历史版本中各扩展的默认行为，不应直接视为所有现代 Windows 版本的统一配置：

| 客户端扩展或策略区域 | 历史默认行为 |
| --- | --- |
| 安全设置（Security Settings） | 启用，不能关闭 |
| IP 安全策略（IP Security） | 启用 |
| EFS 恢复策略（EFS Recovery） | 启用 |
| 软件限制策略（Software Restriction Policies） | 启用 |
| 无线网络策略（Wireless） | 启用 |
| 管理模板（Administrative Templates） | 启用，不能关闭 |
| 软件安装（Software Installation） | 禁用 |
| 脚本（Scripts） | 禁用 |
| 文件夹重定向（Folder Redirection） | 禁用 |
| Internet Explorer Maintenance | 启用 |

这些默认值来自 Microsoft《Windows Server 2003 Deployment Kit》的慢速链路处理说明。管理员可以针对支持相关设置的客户端扩展，配置是否允许其跨慢速网络连接处理策略。参见 [Microsoft Download Center：Windows Server 2003 Deployment Kit—Designing a Managed Environment](https://www.microsoft.com/en-us/download/details.aspx?id=13750) 中的 “Group Policy and Slow Links” 一节。

在现代 Windows 中，不能简单地认为慢速链路只处理安全设置和管理模板。每个 CSE 的实际行为取决于操作系统版本、扩展实现和相应策略。当前的“配置组策略慢速链路检测”（Configure Group Policy slow link detection）策略仍以 Kbps 为单位，默认阈值为 500 Kbps；当设置为 0 时，所有连接都视为快速连接。参见 [Microsoft：ADMX_GroupPolicy Policy CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-grouppolicy)。

慢速链路处理与前台/后台处理是两个不同维度。软件安装和文件夹重定向等扩展要求在计算机启动或用户登录阶段进行前台处理。启用“检测到慢速网络连接时将组策略处理改为异步”（SlowlinkDefaultToAsync）后，客户端可以将适用的处理转为后台异步执行；需要前台同步处理的扩展不会在该次后台刷新中完成，而是在下一次满足条件的前台处理阶段运行。参见 [Microsoft：Group Policy processing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing) 和 [ADMX_GroupPolicy Policy CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-grouppolicy)。

##### 远程访问连接与组策略

慢速链路和远程访问（Remote Access）相关，但两者不是同一概念。对于拨号或远程访问场景，应区分以下情况：

- 用户在登录屏幕选择“使用拨号连接登录”（Logon using dial-up connection）时，若计算机属于 RAS 服务器所在域或受其信任的域，登录流程可以在建立远程连接后获取用户和计算机策略。计算机级软件安装和启动脚本属于前台启动处理，不能在登录屏幕的拨号阶段补做；该场景下，计算机策略通过登录期间的后台刷新处理。
- 如果用户先使用缓存凭据（Cached Credentials）完成登录，然后才建立远程访问连接，组策略不会因为连接刚刚建立就立即重新处理；后续仍会按照正常的后台刷新机制处理。
- 工作组计算机不会接收域 GPO。计算机没有加入域，因此不会应用域级计算机策略。

以上是远程访问场景的处理规则，不能据此推断“使用缓存凭据登录”或“计算机属于另一个域”就会永久阻止组策略应用。跨域环境中的 GPO 是否适用，还需要检查域信任、链接位置、权限及客户端是否能够访问 GPO 所在域的目录服务和 SYSVOL。

##### 组策略慢速链路与漫游用户配置文件的区别

组策略慢速链路检测与漫游用户配置文件（Roaming User Profile）的慢速连接检测是两个不同的机制。后者由用户配置文件服务（User Profile Service）负责，用来决定登录时是否从服务器下载漫游配置文件。它也会使用 NLA 采集的网络统计信息，但还具有独立的 `PingBufferSize`、响应延迟和用户配置文件策略设置。

用户配置文件服务的慢速连接检测算法与组策略的慢速链路检测相互独立。Windows Server 2016 及更早版本使用较早的文件传输测量方式；Windows Server 2019 和 Windows 10 1809 及更高版本采用新的读写测量模式，先写入 `PingBufferSize + 8 KB` 数据，再执行四次读取，以估算延迟和吞吐量。该机制使用 500 Kbps 和 120 ms 等阈值判断是否从服务器下载漫游配置文件，不决定组策略 CSE 是否跨慢速链路处理。

有关用户配置文件服务的独立检测机制、注册表配置及版本差异，请参阅 [Microsoft：Managing User Profile Service slow link detection](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/manage-profile-service-slow-link-detection)。

##### 在 WMI 筛选器中使用简单查询

WMI 筛选器在目标计算机上执行 Windows Management Instrumentation（WMI）查询，并根据查询结果决定 GPO 是否适用。每个 GPO 只能关联一个 WMI 筛选器，同一个筛选器可以被多个 GPO 复用。WMI 筛选由 Windows XP、Windows Server 2003 及更新版本的组策略客户端支持；Windows 2000 客户端不会评估 WMI 筛选器，带有此类筛选器的 GPO 不会按预期完成筛选。复杂或低效的查询会增加策略处理时间，因此应优先使用安全筛选限定用户和计算机范围，只在需要根据操作系统、硬件或其他 WMI 数据判断时才使用 WMI 筛选器。组策略首选项中的单个项目可以使用项目级目标筛选（Item-level Targeting），避免为了一个设置而对整个 GPO 执行复杂 WMI 查询。

可以先在目标操作系统上单独测试 WQL 查询，再观察 Group Policy Operational 日志中的处理耗时。下面示例仅用于测量本机 WMI 查询本身的耗时，并不等同于完整的 GPO 处理时间：

```powershell
PS C:\> Measure-Command {
    Get-CimInstance -Query 'SELECT Caption, Version FROM Win32_OperatingSystem'
}
```

参考：[MS-GPOD：WMI Filter Processing](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/58fee7dc-acba-4fec-ba1a-f3444421f3ab)、[Microsoft：Group Policy Processing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing)、[Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance)。

#### 安全筛选与组策略对象

组策略对象（Group Policy Object，GPO）在 AD 中的 Group Policy Container 具有安全描述符。安全筛选（Security Filtering）利用其访问控制规则决定哪些用户或计算机可以应用该 GPO。通常，目标主体必须具有 Read 和 Apply Group Policy 两项有效权限；只拥有读取权限并不意味着会应用策略。可以通过安全组集中管理这些权限，也可以根据需要针对特定用户或计算机进行配置。图 11-7 展示了仅以计算机 *XPCLNT01* 为应用目标的示例。




![Security filtering with the GPMC](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663452.webp)


图 11-7. 使用组策略管理控制台( Group Policy Management Console ,GPMC )进行安全筛选

例如，财务部门的员工与其他员工同处 People OU，但财务人员需要采用更严格的屏幕保护程序超时设置。无需专门创建新的 OU，即可通过 Finance Users 安全组限定该 GPO 的应用对象：

1. 创建一个屏幕保护程序超时 GPO。
2. 配置“屏幕保护程序超时”设置(`User Configuration\Policies\Administrative Templates\Control Panel\Personalization`)。
3. 从该 GPO 的安全筛选器中移除 Authenticated Users,并添加 Finance Users 组。
4. 将该 GPO 链接到 People OU。

完成这些操作后，People OU 中属于 Finance Users 且满足其他筛选条件的用户可以应用该策略。MS16-072（2016 年）改变了用户 GPO 的获取安全上下文：客户端使用计算机账户的安全上下文读取用户 GPO。移除 `Authenticated Users` 的默认筛选权限后，必须确保相关计算机账户仍有读取该 GPO 的权限。例如，可以在 Delegation 选项卡中为 `Domain Computers` 授予 `Read`，但不授予 `Apply Group Policy`。用户组仍需具备 `Read` 和 `Apply Group Policy`，才能通过安全筛选应用用户配置。参见 [Microsoft：用户 GPO 读取权限要求](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/cannot-apply-user-gpo-when-computer-objects-dont-have-read-permissions)。

#### 环回合并模式与环回替换模式

普通用户组策略处理主要根据用户对象在目录中的位置获取适用的 GPO。有些计算机需要统一的用户环境，而不应仅依据登录者所在的 OU 决定设置。用户组策略环回处理（User Group Policy Loopback Processing）允许系统根据计算机对象所在位置确定用户配置的来源。

环回处理适用于公共自助终端、教学机房，以及 Remote Desktop Services（RDS）或 Citrix 等共享桌面环境。例如，可以限制大厅自助终端中用户可运行的应用程序，或统一远程桌面服务器上的用户环境，同时不影响这些用户在个人工作站上的普通配置。

环回处理通过计算机配置启用，设置位于“计算机配置 → 策略 → 管理模板 → 系统 → 组策略 → 配置用户组策略环回处理模式”（Configure user Group Policy loopback processing mode）。图 11-8 展示了其中的 Merge（合并）和 Replace（替换）两个选项。




![Setting loopback mode](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663453.webp)


图 11-8. 设置环回模式

合并模式（Merge）首先根据用户对象的位置取得通常适用的用户 GPO 列表，然后根据计算机对象的位置取得另一组 GPO，将后者追加到前者末尾，并处理其中的用户配置。对于可以按此优先顺序解决的设置冲突，计算机位置对应的用户配置通常具有更高优先级。替换模式（Replace）则不使用常规用户 GPO 列表，仅根据计算机对象的位置获取用于此次用户组策略处理的 GPO。两种模式都仍需遵循相应的链接、筛选和策略处理规则。

![用户组策略环回处理：Merge 与 Replace](./image/diagrams/gpo-loopback-modes.svg)

*补充示意图：示意用户 GPO 列表的构建方式，实际处理仍需满足 GPO 链接、筛选和其他配置条件。*

环回处理是计算机配置中的策略设置，不是单个 GPO 的属性。只要某台计算机的有效计算机策略启用了环回处理，该计算机上的用户登录时就会按 Merge 或 Replace 模式构建用户 GPO 列表；它影响登录到该计算机的用户策略处理，而不只影响包含环回设置的那个 GPO。

#### 补充原理：从策略链接到客户端扩展

组策略并不是由域控制器直接把全部配置写入每台成员机。域控制器提供目录信息与策略文件，客户端的 Group Policy 服务组织本次处理，调用相应的客户端扩展（Client-Side Extension，CSE）实现具体配置。

![GPO 作用域判断与客户端处理](./image/diagrams/gpo-client-processing.svg)

*补充示意图：普通域组策略处理的逻辑条件。站点、域与 OU 链接以及适用的环回模式共同确定候选范围；链接、筛选和优先级条件决定传递给扩展的策略列表。图中不是 MS-GPOL 规定的逐条网络消息顺序。*

目录服务中的 gPLink 属性保存链接到 GPC 的 DN 与链接选项。链接选项的 0x1 位表示禁用链接，0x2 位表示强制链接。gPOptions 则承载域或 OU 的继承相关配置。它们不同于 GPC 自身的 flags：后者的 0x1 位表示禁用用户配置，0x2 位表示禁用计算机配置。禁用某一个链接不会自动禁用 GPO 在其他位置的链接；禁用 GPO 的某个配置部分则会影响该 GPO 在相应处理模式中的作用。

**选择范围与应用优先级**

普通处理按照 Local、Site、Domain、OU 的层次理解（LSDOU），父 OU 先于子 OU。同一链接位置中，GPMC 的 Link Order 1 具有最高优先级。强制链接可以跨越阻止继承，并在适用的冲突处理中防止下层普通链接覆盖；它不会使不具备访问权限或不满足 WMI 条件的 GPO 自动通过筛选。

假设域上链接 Baseline，父 OU 链接 Department，子 OU 链接 Desktop。对于普通覆盖型设置，在三者均适用、没有强制链接等特殊条件时，Desktop 优先于 Department，Department 优先于 Baseline。若子 OU 阻止继承，则普通上级链接不再适用；若域级 Baseline 链接同时设为强制，它仍可进入列表。所有这些条件只描述相应 GPO 的作用域与优先级，具体设置结果还需要结合扩展语义。

**安全筛选、WMI 筛选与读取权限**

安全筛选判断用于构建 GPO 列表的策略主体是否具有相应权限，但环回处理会改变用于构建列表的主体。需要把 **GPO 列表来源** 与 **最终接收用户配置的登录用户** 区分开来：

- **普通模式**：用户 GPO 列表根据用户账户计算。用户需要对目标 GPO 具有 Read 和 Apply Group Policy 权限。MS16-072 之后，客户端使用计算机账户的安全上下文读取用户 GPO，因此计算机账户还必须具有 Read 权限；这并不意味着计算机也必须具有 Apply Group Policy 权限。
- **环回合并模式（Merge）**：客户端分别计算用户账户和计算机账户的 GPO 列表，再将计算机列表追加到用户列表。用户来源的列表仍按用户账户的安全筛选结果确定，计算机账户需要 Read 权限以读取用户 GPO；计算机来源的列表则按计算机账户筛选，计算机账户必须具有 Read 和 Apply Group Policy 权限。计算机来源列表中的 User Configuration 设置会应用于当前登录用户。
- **环回替换模式（Replace）**：客户端只根据计算机账户计算 GPO 列表，再将其中的 User Configuration 设置应用于当前登录用户。因此，计算机账户必须对这些 GPO 具有 Read 和 Apply Group Policy 权限；不能再套用普通用户 GPO 的安全筛选规则，要求登录用户必须属于同一个筛选组。

如果 GPO 同时包含 Computer Configuration 和 User Configuration，还应确保计算机账户具有应用计算机设置所需的权限。WMI 筛选器在目标计算机上求值，用于补充环境条件，并不取代 GPO 的安全描述符。不能脱离 DACL 中 ACE 的实际顺序，笼统断言“显式拒绝始终优先于允许”。Windows 访问检查按 DACL 中的 ACE 顺序处理请求权限位；规范化 DACL 通常将适用的拒绝 ACE 排在允许 ACE 之前，但这是 ACL 的规范排序要求，不是可以忽略实际顺序的全局覆盖规则。如果一个较早的允许 ACE 已满足请求的全部权限位，后续拒绝 ACE 不会撤销已经满足的权限位。因此，判断 GPO 的 `Read` 与 `Apply Group Policy` 时，应检查有效 DACL、ACE 顺序、匹配的 SID、访问掩码及继承情况。有关组策略环回和用户 GPO 读取权限，参见 [Microsoft：Loopback processing of Group Policy](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy)、[MS-GPOL：Policy Source Mode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/b5141776-8bf0-4cba-b3b9-0355b5983ab8)、[MS16-072 后的用户 GPO 读取权限](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/cannot-apply-user-gpo-when-computer-objects-dont-have-read-permissions) 和 [Microsoft：将 GPO 应用于 RDS 服务器](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/apply-group-policy-objects-rds)；关于 DACL ACE 顺序和访问检查，参见 [MS-DTYP：Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9) 和 [Microsoft：How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object)。

环回处理改变用户策略列表的构建方式。Merge 在通常的用户范围之后纳入计算机位置对应的用户配置列表，Replace 则采用计算机位置的用户配置列表。环回并不表示把 Computer Configuration 当作 User Configuration，也不是让用户继承计算机账户的访问令牌。

**客户端扩展与处理时机**

| 扩展或设置类别 | 需要理解的处理特点 |
| --- | --- |
| 注册表策略 | 从适用的策略数据取得受管理的配置 |
| 安全设置 | 由安全扩展处理对应设置及适用刷新规则 |
| 脚本 | 扩展处理脚本配置；实际脚本在相应启动、关机、登录或注销事件执行 |
| 软件安装、文件夹重定向 | 有特定的前台处理及同步要求 |
| 组策略首选项 | 按各项动作、目标条件及扩展规则处理，并可在适用后台刷新中重新应用 |

前台处理可以同步或异步；后台刷新也不意味着每次都执行全部扩展。客户端会考虑策略版本、适用列表的变化及扩展的处理规则。gpupdate 请求重新处理策略，并非命令执行结束就证明所有配置都已生效；某些设置仍需等待下一次启动或登录。

参考：[Group Policy processing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing)、[Group Policy scope](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope)、[Client-side Processing of Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy)、[MS16-072 后的用户 GPO 读取权限](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/cannot-apply-user-gpo-when-computer-objects-dont-have-read-permissions)、[Group Policy Preferences](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences)。

#### 组策略应用总结

考虑图 11-9中的组织。该组织使用一个名为 *mycorp.com* 的域，跨越两个站点：Main-Site 和 Second-Site。营销部门的计算机位于 Main-Site，财务部门的计算机位于 Second-Site。策略 A 仅应用于 Main-Site，策略 B 应用于整个域，策略 C、D、E 和 F 按指示应用于相应的组织单位( Organizational Unit ，OU )。策略 G 应用于 Second-Site。




![Sample Group Policy implementation](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663454.webp)


图 11-9. 组策略实现示例

表 11-3总结了在启用和未启用环回模式( Loopback Mode )处理时策略的应用情况。未启用环回模式时，唯一的实际差异来自所应用的站点策略( A 或 G )。当为所有组策略对象( Group Policy Object ，GPO )启用合并模式( Merge Mode )时，结果会更加明显。在每种情况下，与用户相关的策略首先按顺序应用，随后是适用于计算机所在位置用户的全套策略项。以财务部门用户在主站点的营销计算机上登录为例：

1. 应用用户登录所在站点的站点策略( A )中与用户相关的部分。
2. 应用域策略( B )中与用户相关的部分。
3. 应用 Accounting 组织单位策略( E )中与用户相关的部分。
4. 应用 Finance 组织单位策略( F )中与用户相关的部分。
5. 再次应用站点策略( A )中与用户相关的部分。
6. 再次应用域策略( B )中与用户相关的部分。
7. 应用 Business 组织单位策略( C )中与用户相关的部分。
8. 最后，应用 Marketing 组织单位策略( D )中与用户相关的部分。



表 11-3. 可用环回模式的结果策略集

| 使用的环回模式 | 用户所在的组织单位( Organizational Unit ,OU) | 计算机所在的组织单位 | 策略的结果集 |
| -------------------- | ------------------------ | -------------------------- | ------------------------- |
| 否                   | Marketing                | `OU=Marketing` (主站点) | ABCD                      |
| 否                   | Finance                  | `OU=Finance` (第二站点) | GBEF                      |
| 否                   | Marketing                | `OU=Finance` (第二站点) | GBCD                      |
| 否                   | Finance                  | `OU=Marketing` (主站点) | ABEF                      |
| 合并                | Marketing                | `OU=Marketing` (主站点) | ABCDABCD                  |
| 合并                | Finance                  | `OU=Finance` (第二站点) | GBEFGBEF                  |
| 合并                | Marketing                | `OU=Finance` (第二站点) | GBCDGBEF                  |
| 合并                | Finance                  | `OU=Marketing` (主站点) | ABEFABCD                  |
| 替换                | Marketing                | `OU=Marketing` (主站点) | ABCD                      |
| 替换                | Finance                  | `OU=Finance` (第二站点) | GBEF                      |
| 替换                | Marketing                | `OU=Finance` (第二站点) | GBEF                      |
| 替换                | Finance                  | `OU=Marketing` (主站点) | ABCD                      |

对于采用普通覆盖语义的设置，且假设表中的 GPO 都适用、没有额外强制优先级条件，合并模式中后追加的计算机位置用户策略列表具有较高优先级。ABEFABCD 表示概念上的列表顺序，不意味着所有扩展都机械执行同样次数或能够覆盖任意已有设置。未配置相应用户设置的 GPO 不会凭空产生该项设置；具体行为仍需依据对应 CSE。

当只设置应用于计算机的 GPO 的用户部分时，使用环回替换模式。对于在主站点登录到 Marketing 计算机的 Finance 用户，应用于该用户的唯一策略是 ABCD，即应用于该 Marketing 计算机的 GPO 的用户部分。

合并模式会先处理用户位置的 GPO 列表，再追加计算机位置的用户配置列表，因此可能增加登录阶段需要处理的策略数量。共享桌面和 RDS 环境部署环回时，应测量用户登录时间，并控制计算机 OU 上链接的 GPO 数量及各 CSE 的处理开销。

#### WMI 筛选

WMI 筛选允许将 Windows Management Instrumentation（WMI）查询关联到 GPO。客户端在处理组策略时，在目标计算机上评估相关查询。可根据硬件、操作系统版本、网络配置等可由 WMI 查询的条件决定是否应用 GPO。一个 GPO 可以关联一个 WMI 筛选器，而同一筛选器可以供多个 GPO 使用。

WMI 筛选由 Windows XP、Windows Server 2003 及更新版本的组策略客户端支持。Windows 2000 客户端不会评估 WMI 筛选器；将关联了 WMI 筛选器的 GPO 链接到包含 Windows 2000 计算机的范围时，不能依赖该筛选器排除这些计算机。

例如，管理员可以根据 VPN 客户端的实际实现，使用 WMI 查询检测特定服务、进程或网络地址条件，从而筛选适合 VPN 场景的 GPO。查询条件必须结合客户端的实际状态设计；WMI 筛选器求值为真只是 GPO 继续处理的条件之一，并不绕过安全筛选或链接范围。

#### 组策略( Group Policy )

关于组策略对象( Group Policy Object ,GPO)的信息已经很多了。我们来总结一下截至目前所介绍的 GPO 工作原理:

- 域 GPO 具有两个组成部分：Group Policy Container（GPC）是 AD 中的目录对象，保存版本、扩展及其他管理信息；Group Policy Template（GPT）位于 SYSVOL，保存策略文件等内容。两部分通过不同的复制机制同步。
- 单个 GPO 可以根据需要链接到 Active Directory 中的多个站点、域和组织单位。
- GPO 的计算机配置与用户配置可以分别启用或禁用。计算机配置主要在启动时处理，用户配置主要在登录时处理；两者也会按各自规则进行后台刷新。最终应用范围取决于链接位置、继承、筛选及客户端扩展的处理要求。
- 链接到同一站点、域或 OU 的多个 GPO 按链接顺序处理。链接顺序编号为 `1` 的 GPO 优先级最高，并在该层级最后处理；管理员可以在 GPMC 中调整链接顺序。
- 虽然 GPO 由于依赖 Active Directory 而仅存在于域环境中，但单个域计算机或工作组计算机可以为其定义本地策略。
- 默认情况下，域和上级 OU 的 GPO 可以沿 OU 层次继承。域或 OU 上的阻止继承（Block Inheritance）可以阻止普通上级链接的继承；强制（Enforced）是 GPO 链接的属性，能够使该链接不受阻止继承影响，并在相应冲突处理中保持优先级。强制链接并不会取消安全筛选或 WMI 筛选。
- 环回处理按计算机对象的位置构建用户 GPO 列表。Merge 将计算机位置的用户配置列表追加到用户位置列表之后；Replace 丢弃普通用户位置列表，只使用计算机位置的用户配置列表。
- WMI 筛选器在目标计算机上执行 WQL 查询，作为 GPO 适用范围的附加条件。查询结果为真时，GPO 继续处理；结果为假时，该 GPO 不进入后续处理。WMI 筛选不能替代 GPO 的安全筛选和链接范围。
- 客户端处理时间受适用 GPO 数量、CSE 工作量、环回模式、跨域访问路径和 WMI 查询复杂度影响。合并模式会增加需要处理的用户 GPO 列表；跨域链接会增加对远程 DC 和 SYSVOL 的依赖；复杂 WMI 查询会增加筛选阶段的计算开销。
- 策略按照称为 LSDOU 的严格顺序应用。此表示法表明先应用本地策略，然后依次是站点 GPO、域 GPO，最后是沿树层次向下应用任何组织单位 GPO。在每一位置，如果存在多个策略，则按优先顺序应用这些策略。
- 当要将策略应用到客户端时，系统会在实际按顺序应用策略之前先识别要应用的完整策略列表。这是为了确定是否已设置任何可能改变策略顺序或应用的阻止、覆盖或环回设置。
- ACL 可用于限制 GPO 仅应用于某些单个用户或计算机，或者用户组或计算机组。具体而言，在 GPO 上设置 ACL 以拒绝或允许访问，意味着您可以调整策略的影响范围，而不必采用将 GPO 应用于容器中所有用户或计算机的常规方法。
- 慢速链路检测阈值可以通过组策略配置。慢速链路上的实际处理范围由客户端版本、各 CSE 的默认行为及对应策略决定；Windows Server 2003 时代的扩展默认值不能直接套用于现代 Windows。需要异步处理时，应评估 `SlowlinkDefaultToAsync` 对软件安装、文件夹重定向等前台同步扩展的影响。

### 11.3. 管理组策略

组策略管理控制台（Group Policy Management Console，GPMC）是管理域 GPO 的主要工具。它用于查看 GPO 的链接范围、创建和编辑 GPO、管理筛选与权限、备份和还原策略，并运行组策略建模（Group Policy Modeling）和组策略结果（Group Policy Results）向导。建模功能模拟指定用户和计算机的策略结果；结果功能则报告目标计算机实际应用的策略。

#### 使用组策略管理控制台( Group Policy Management Console ,GPMC)

GPMC 提供 GPO 的集中管理界面。管理员可以浏览林和域，查看 GPO 的链接位置，创建、编辑、链接、导入、备份和还原 GPO，管理委派权限，并查看策略结果集（Resultant Set of Policy，RSoP）报告。

打开 GPMC 时，默认会显示您的用户帐户所在的域( Domain )。如果需要编辑另一个林中的 GPO，请右键单击树中的“组策略管理”节点，然后单击“添加林”。如果需要编辑林中另一个域中的 GPO，请右键单击“域”节点，然后单击“显示域”。

编辑 GPO 时，GPMC 默认连接持有 PDC Emulator FSMO 角色的域控制器（Domain Controller，DC）。这使不同管理工作站上的 GPMC/GPME 默认将修改提交到同一 DC。无法连接 PDC Emulator 时，GPMC 会提示管理员选择其他 DC；管理员也可以在 GPMC 中手动指定用于编辑的 DC。

不要在多个 DC 上并发编辑同一个 GPO。GPC 的目录属性通过 AD 复制传播，GPT 文件通过 SYSVOL 复制传播；不同 DC 上的并发修改可能造成两部分版本不一致或文件冲突。应固定管理 DC，完成编辑后等待 AD 与 SYSVOL 复制收敛，再从其他管理工作站继续修改。

请回顾图 11-7，了解查看 GPO 时 GPMC 的外观。如左窗格所示，您可以浏览林中的各个域，直至特定的组织单位( Organizational Unit )。如果右键单击某个组织单位，您将看到许多与图 11-6所示的相同选项。

图 11-7 中，Desktops OU 已展开，Desktop Policy GPO 的链接图标显示该 GPO 已链接到此 OU。GPMC 还提供“组策略对象”“WMI 筛选器”和“入门 GPO”三个管理节点；这些节点是按对象类型组织的管理视图，底层对象并不存储在同一个位置：GPO 的 GPC 位于域的 `CN=Policies,CN=System` 容器；WMI 筛选器对象位于域的 `CN=SOM,CN=WMIPolicy,CN=System` 容器；Starter GPO 模板文件保存在 SYSVOL 的 `StarterGPOs` 目录。GPMC 将这些不同存储位置的对象汇总显示，便于管理员管理。参见 [MS-GPOD：WMI Filter Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/bda06cd1-8fc4-46e4-98a1-f10c6c60467c) 和 [Microsoft：Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console)。

在 GPMC 的“站点”节点上单击右键并选择“显示站点”，可以选择要显示的站点，并查看链接到这些站点的 GPO。

如果我们再次查看图 11-7，可以看到左窗格中选择了 Desktop Policy，右窗格中显示了若干选项和设置。以下列表汇总了每个选项卡上可用的内容：

- **作用域( Scope )**

  在“作用域”选项卡下，可以查看已链接到该 GPO 的域( Domain )、站点或组织单位( Organizational Unit ,OU )，并在需要时将其删除。还可以查看该 GPO 应用于哪些安全组( Security Group )，并在列表中添加或移除组。最后，可以设置应与该 GPO 关联的 WMI 筛选器。

- **详细信息( Details )**

  “详细信息”选项卡包含有关谁创建了该 GPO、其创建日期和上次修改日期，以及当前用户版本和计算机版本的信息。此选项卡上唯一可以设置的是“GPO 状态”( GPO Status )，用于定义是否启用用户设置和/或计算机设置。

- **设置( Settings )**

  “设置”选项卡提供了一种便捷方式，可用于查看 GPO 中已配置哪些设置。与在组策略管理编辑器( Group Policy Management Editor ,GPME )中必须逐层展开每个文件夹才能确定已配置哪些设置不同，你可以在组策略管理控制台( Group Policy Management Console ,GPMC )中查看 GPO 的“设置”选项卡，从而仅查看已设置的选项。

- **委派( Delegation )**

  “委派”选项卡类似于“控制委派向导”( Delegation of Control Wizard )，但它专门针对 GPO。本章稍后将更详细地介绍此界面。

#### 使用组策略管理编辑器( Group Policy Management Editor ,GPME)

虽然组策略管理控制台( Group Policy Management Console ,GPMC)用于创建和管理组策略对象( Group Policy Object ,GPO)的应用，但实际编辑 GPO 的内容需要另一款工具，即组策略管理编辑器(GPME)。对于任何 GPO，都可以在 GPMC 中右键单击并选择“编辑”来启动 GPME，如图 11-10所示。在 GPME 内部，设置分为计算机配置( Computer Configuration )和用户配置( User Configuration )，随后又分为策略( Policies )和首选项( Preferences )。如果你以前使用过组策略( Group Policy )，那么策略就是你熟悉的那些设置。首选项可能对你来说比较陌生——我们将在下一节介绍 Microsoft 于 2006 年收购的组策略首选项( Group Policy Preferences )功能。




![Group Policy Management Editor](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663455.png.webp)


图 11-10. 组策略管理编辑器

我们不会在 GPME 的“策略”部分花费太多时间，因为每个设置在配置方式上都略有不同，但你应该花些时间逐项单击浏览，以熟悉该界面。

你会发现，你可能想要应用的大部分策略都位于界面的“管理模板( Administrative Templates )”部分下。如果不确定在哪里找到所需内容，可以使用几个资源。首先，可以右键单击“管理模板”并选择“筛选选项( Filter Options )”。在此处，可以配置对所有可用设置的关键字搜索，还可以根据它们适用的 Windows 产品或版本进行筛选。在图 11-11中，我们要查找策略中已配置且包含“screensaver”一词的设置。搜索完成后，再次右键单击并清除“Filter On”复选框，或单击 GPME 工具栏中的筛选按钮以移除筛选器。




![Administrative Templates filtering options](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663456.png.webp)


图 11-11. 管理模板筛选选项

如果你需要查找某个特定设置、确认其适用的 Windows 版本或了解策略的默认值，可以使用 Microsoft 发布的 Group Policy Settings Reference Spreadsheet。该表格按 Windows 版本列出管理模板设置，适合与中央存储中的 ADMX/ADML 文件配合使用。参见 [Microsoft：Create and Manage Central Store](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store)，其中提供了当前 Windows 版本的管理模板及对应设置参考表。

GPME 支持为单个管理模板策略设置添加注释，如图 11-12 所示。注释可以记录该设置的配置原因、适用范围和相关变更单，使后续管理员能够理解策略设计意图。

单个 GPO 也有独立的说明字段：在 GPME 中右键单击树顶部的 GPO 节点，选择“属性”，再打开“注释”选项卡。GPO 级注释与单项策略设置的注释分别保存，适合记录不同层次的管理信息。




![Adding comments in the GPME](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663457.png.webp)


图 11-12. 在 GPME 中添加注释



#### 组策略首选项

Microsoft 于 2006 年收购 DesktopStandard，并将其 PolicyMaker 技术整合为组策略首选项（Group Policy Preferences，GPP）。GPP 自 Windows Server 2008 起随 Windows 提供，使管理员能够通过图形界面部署许多过去需要启动或登录脚本才能完成的配置。常见的首选项扩展包括：

- 驱动器映射
- 快捷方式
- 打印机
- 注册表设置
- 电源管理



**MS14-025：GPP 中已存储凭据的风险与清理**

早期 GPP 允许在驱动器映射、本地用户和组、计划任务、服务及数据源等首选项项目中保存用户名和密码。凭据以可逆形式写入 SYSVOL 中的 XML 文件，通常保存在 `cpassword` 属性中；解密所需的 AES 密钥是公开的，因此能够读取 SYSVOL 的域用户可以恢复这些密码。Microsoft 于 2014 年通过 MS14-025 移除了相关首选项扩展中的密码配置功能，但更新不会自动删除此前已经写入的凭据。

审计旧环境时，应检查 GPO、SYSVOL XML 文件和 GPO 备份中的 `cpassword`，识别受影响的首选项项目及其业务依赖。若还需要清理客户端上已部署的项目，应使用相应扩展支持的 Delete 动作或清理选项，并确认客户端已完成清理后再从 GPO 中移除配置。待 GPO 和 SYSVOL 复制收敛后，再轮换所有曾经暴露的账户密码。仅删除 GPO 中的密码字段不能使已经泄露的密码失效；新部署也不应使用 GPP 分发共享账户密码。参见 [MS14-025](https://learn.microsoft.com/en-us/security-updates/securitybulletins/2014/ms14-025) 和 [Microsoft Defender for Identity：Group policy security assessments](https://learn.microsoft.com/en-us/defender-for-identity/security-posture-assessments/group-policy)。

可以在 GPME 的“首选项”节点下查看并探索组策略首选项支持配置的各种选项。有关组策略首选项的当前功能、客户端扩展、常见配置及项目级目标筛选，请参阅 [Microsoft：Group Policy Preferences](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences)。

GPP 不要求将域功能级别提升到 Windows Server 2008，也不需要扩展 Active Directory 架构；首选项设置保存在 GPO 的 GPT 文件中，由客户端扩展（Client-Side Extension，CSE）处理。部署时应分别确认管理端和目标客户端的支持条件：管理端需要使用支持 GPP 的 GPMC/RSAT；目标客户端必须安装相应的 GPP CSE。Windows Server 2008、Windows 7 及更高版本已包含相应 CSE；Windows XP、Windows Server 2003 和 Windows Vista 等旧版客户端需要安装 KB943729。

GPP 与策略设置的区别在于强制语义。策略设置由客户端强制执行，用户通常不能直接修改；首选项则部署一个配置值或对象，不阻止用户在本地更改。默认情况下，首选项项目会在后续组策略刷新中重新应用；启用 `Apply once and do not reapply` 后，该项目只在首次满足条件时应用，之后不再自动重写。

从 GPO 中移除首选项项目，不代表客户端此前创建或修改的对象一定会自动删除。GPP 的清理行为取决于项目类型和 Common 选项：`Delete` 动作明确删除匹配项目；`Remove this item when it is no longer applied` 则在 GPO 或项级目标不再适用时删除该首选项创建的项目，并自动将动作设为 `Replace`。没有启用相应清理行为时，驱动器映射、注册表值、计划任务或本地账户等首选项结果可能继续保留。图 11-13 展示首选项动作选项。




![Preference action options](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663458.webp)


图 11-13. 首选项操作选项

配置首选项项目的行为时，有四个选项：

- **创建( Create )**

  这将创建新条目。

- **替换( Replace )**

  这将删除客户端计算机上的任何相关设置，并用该首选项项目中配置的设置覆盖它们。对于映射驱动器，这将取消映射匹配的映射驱动器，然后重新映射它。

- **更新( Update )**

  这将使用首选项项目中配置的设置更新现有设置；如果客户端计算机上不存在该设置，则创建它。

- **删除( Delete )**

  这将从客户端计算机上删除匹配的设置。

动作选择应与目标结果一致：`Create` 只在项目不存在时创建；`Update` 更新现有项目，不存在时创建；`Replace` 先删除匹配项目再重新创建；`Delete` 删除匹配项目。对于映射驱动器，`Replace` 会先断开再重新映射；对于其他项目，也可能造成服务、任务或本地对象短暂中断。只需创建缺失项目或更新现有值时，使用 `Create` 或 `Update`；只有确实需要重新创建项目，或需要配合“未再应用时删除”行为时，才选择 `Replace`。

##### 部署组策略首选项

GPP 由目标计算机上的客户端扩展（Client-Side Extension，CSE）负责处理。现代 Windows 客户端和 Windows Server 已内置相应组件；只有旧版操作系统需要额外安装历史更新。下表列出早期版本的兼容性要求。它用于解释旧环境，不代表这些已停止支持的操作系统仍适合部署。

表 11-4. GPP 客户端扩展兼容性

| 客户端操作系统 | GPP 客户端扩展要求 | 说明 |
| --- | --- | --- |
| Windows XP SP2 及更高版本 | 需要安装 GPP CSE 更新（KB943729） | 仅适用于旧版兼容环境；相关下载已从 Microsoft 下载中心归档。 |
| Windows Server 2003 SP1 及更高版本 | 需要安装对应版本的 GPP CSE 更新（KB943729） | 需要匹配 x86/x64 等系统架构，并满足 XmlLite 等先决条件。 |
| Windows Vista | 需要安装对应的 GPP CSE 更新（KB943729 系列） | 该更新用于让 Vista 客户端处理 Windows Server 2008 引入的首选项扩展。 |
| Windows Server 2008 及更高版本 | 已包含 GPP CSE | 无需为 GPP 单独安装 KB943729。 |
| Windows 7 及更高版本 | 已包含 GPP CSE | 可处理相应版本支持的首选项扩展。 |

旧环境若仍使用 DesktopStandard ProfileMaker，应先迁移其配置，再安装 GPP CSE；安装 GPP CSE 会替换旧版 PolicyMaker 客户端扩展。Windows XP、Windows Server 2003 和 Windows Vista 已停止支持，不应作为新部署的客户端平台。参见 [Microsoft：Information about new Group Policy preferences in Windows Server 2008](https://support.microsoft.com/en-us/topic/information-about-new-group-policy-preferences-in-windows-server-2008-4d8ed1e5-0b5d-3eca-259d-9585b2d1fa8b)。

##### 项级目标

项级目标（Item-Level Targeting，ILT）允许为单个 GPP 项目定义细粒度的适用条件。目标条件可以检查用户或计算机的组成员身份、操作系统、站点、IP 地址、注册表、文件、LDAP 查询和 WMI 查询等属性，并可组合多个条件。安全筛选和 WMI 筛选作用于整个 GPO；ILT 则只影响 GPO 内指定的首选项项目，因此同一个 GPO 可以包含面向不同用户或计算机的多个配置项。

要为某个首选项配置 ILT，请打开“属性”，然后选择“公共”选项卡。在“公共”选项卡上，勾选“项级目标”，如图 11-14所示，然后单击“目标”。




![Mapped drive preference settings](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663459.webp)


图 11-14. 映射驱动器首选项设置

图 11-15显示了 ILT 的示例用法。在此示例中，Executives 组中的用户，以及同时属于 Finance Department 和 Headquarters Employees 的用户将收到该首选项。其他用户则不会。




![Sample item-level targeting](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663460.webp)


图 11-15. 项级目标示例

#### 使用组策略运行脚本

Windows 域长期支持通过用户账户属性指定登录脚本。组策略扩展了这一能力，允许为用户登录、注销以及计算机启动、关机分别配置多个脚本。脚本类型包括批处理文件、Visual Basic（VB）脚本、可执行文件和 Windows PowerShell 脚本。



Windows PowerShell 脚本节点由 Windows 7 和 Windows Server 2008 R2 引入；客户端必须运行这些版本或更新版本，才能按该组策略扩展处理 PowerShell 登录、注销、启动和关机脚本。

你可以使用组策略管理编辑器( Group Policy Management Editor ,GPME )在组策略中指定一个或多个登录或注销脚本。登录和注销脚本设置位于 *用户配置\策略\Windows 设置\脚本(登录/注销)* 下。双击“登录”节点即可配置登录脚本。在“脚本”节点上，你可以指定除 Windows PowerShell 脚本之外的任何类型的脚本或可执行文件。PowerShell 脚本则在“PowerShell 脚本”节点上指定。配置 PowerShell 脚本与标准脚本的唯一区别在于，组策略允许你定义 PowerShell 脚本是在“脚本”选项卡上指定的脚本/项目之前还是之后运行。

计算机启动和关机脚本位于 GPME 的“计算机配置”→“策略”→“Windows 设置”→“脚本（启动/关机）”；用户登录和注销脚本位于“用户配置”→“策略”→“Windows 设置”→“脚本（登录/注销）”。

图 11-16 展示了一个在用户登录时运行的 VB 脚本。脚本及其依赖文件必须存储在所有目标用户或计算机均可读取的位置。将文件放入对应 GPO 的 GPT 脚本目录，可以让 SYSVOL 复制机制将其分发到域内各 DC，并由客户端通过 GPO 路径读取。




![Logon script configuration](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663461.webp)


图 11-16. 登录脚本配置

在 GPME 中单击图 11-16 的“显示文件”，Windows 资源管理器会打开当前 GPO 对应的脚本目录。将脚本文件放入该目录后，SYSVOL 会按域复制拓扑分发文件。

登录和启动脚本常用于映射驱动器、连接打印机或执行计算机配置任务。脚本在前台处理阶段运行，执行时间会直接影响用户登录或计算机启动；脚本错误、网络超时和缺少错误处理还可能延长处理时间。驱动器映射、打印机和常见注册表配置已有对应的 GPP 扩展时，应优先使用首选项项目；只有在没有合适的内置扩展，或需要执行应用程序特定逻辑时，才编写登录或启动脚本。

#### 组策略建模( Group Policy Modeling )

组策略结果向导( Group Policy Results Wizard )可让你查看用户和/或计算机的有效设置，但它依赖于该用户之前已登录到相关计算机。组策略管理控制台( Group Policy Management Console ,GPMC )包含第二个向导，可用于为各种场景生成“假设分析”( what-if )报告。你可以指定要建模的特定用户和计算机，或指定组织单位( Organizational Unit ,OU )层次结构中的特定位置，如图 11-17所示。




![Group Policy Modeling Wizard](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663462.webp)


图 11-17. 组策略建模向导( Group Policy Modeling Wizard )

该向导允许你模拟慢速链接( Slow Link )、环回处理( Loopback Processing )或站点亲和性( Site Affinity )等条件，如图 11-18所示。如果例如你正在测试策略的安全筛选( Security Filtering )更改，还可以模拟用户或计算机的安全组成员身份( Security Group Membership )更改。图 11-19显示了 GPMC 创建的报告。“摘要”( Summary )和“设置”( Settings )选项卡与结果报告类似，而“查询”( Query )选项卡显示你在建模向导中指定的参数的摘要。




![Simulating network conditions and loopback processing](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663463.webp)


图 11-18. 模拟网络条件和环回处理




![The Group Policy modeling report](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663464.webp)


图 11-19. 组策略建模报告

与组策略结果报告类似，你可以重新运行和导出建模报告，还可以通过“高级视图”( Advanced View )右键单击选项查看策略的结果集( Resultant Set of Policy ,RSoP ) Microsoft 管理控制台( Microsoft Management Console ,MMC )。

#### 委派与更改控制

GPO 可以影响域内用户和计算机的安全配置、登录行为及应用程序运行环境，因此必须在部署前定义所有权、审批流程和回退方案。管理设计应明确谁可以创建 GPO、谁可以编辑设置、谁可以删除 GPO，以及谁可以将 GPO 链接到站点、域或 OU。

##### 更改控制流程的重要性

组织应通过正式的变更控制流程跟踪 GPO 修改。流程可以使用配置管理数据库（Configuration Management Database，CMDB）、审批工单或受控文档，但至少应记录变更原因、影响范围、审批人、测试结果、实施时间和回退方案。链接到域根的 GPO 尤其需要严格控制：错误的注册表设置、代理配置或安全策略可能同时影响整个域，甚至阻止管理员登录域控制器。所有高影响 GPO 修改都应先在隔离测试环境验证，再按审批流程部署到生产环境。

  Microsoft 曾提供高级组策略管理（Advanced Group Policy Management，AGPM），作为 Microsoft Desktop Optimization Pack（MDOP）的一部分，用于为 GPO 提供签入/签出、版本历史和审批工作流。不过，AGPM 4.0 SP3 的扩展支持已于 2026 年 4 月 14 日（美国太平洋时间）结束。它仍可作为既有环境的历史管理工具来理解，但不应再作为新部署中受支持的 Microsoft 变更控制方案。若组织仍在使用 AGPM，应评估迁移计划，并以当前受支持的 GPMC 备份/还原能力和组织自身的变更管理流程维持控制。参见 [Microsoft Lifecycle：Advanced Group Policy Management 4.0](https://learn.microsoft.com/en-us/lifecycle/products/microsoft-advanced-group-policy-management-40) 和 [Microsoft：Advanced Group Policy Management](https://learn.microsoft.com/en-us/microsoft-desktop-optimization-pack/agpm/)。

##### 设计 GPO 管理的委派

GPO 管理至少涉及三类彼此独立的权限：

- 允许一组用户将策略链接到域或组织单位( Organizational Unit ,OU)分支(并管理阻止继承设置)的权限
- 允许一组用户创建 GPO 的权限
- 允许一组用户更改 GPO 本身的权限

对于域和 OU，可以使用 Active Directory 用户和计算机（Active Directory Users and Computers，ADUC）中的控制委派向导（Delegation of Control Wizard）：右键单击目标域或 OU，选择“委派控制”，然后在任务列表中选择“管理组策略链接”（Manage Group Policy Links）。这一委派主要涉及对目标对象 `gPLink` 属性的管理权限；对于支持阻止继承的域或 OU，还涉及 `gPOptions` 属性。

站点对象的 GPO 链接委派应在组策略管理控制台（Group Policy Management Console，GPMC）中完成：选择目标站点，在“委派”（Delegation）选项卡中授予指定用户或组“链接 GPO”（Link GPOs）权限。默认情况下，只有企业管理员（Enterprise Admins）和林根域的域管理员（Domain Admins）拥有站点级 GPO 链接权限。该权限只允许管理站点上的 GPO 链接，不会自动授予编辑 GPO 内容的权限；编辑 GPO 仍需在 GPO 自身的 ACL 中授予相应权限。站点对象不使用 OU/域的阻止继承机制，因此不能将站点委派与域、OU 的 `gPOptions` 权限混为一谈。

`gPLink` 和 `gPOptions` 是存储在站点、域或 OU 对象上的目录属性，可以使用 ADSI Edit 查看其值。日常委派应优先通过 GPMC 或 ADUC 管理，而不是直接编辑这些属性。控制委派向导的操作步骤见第 16 章。参见 [Microsoft：Delegation of control in Active Directory Domain Services](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard) 和 [Delegate Permissions for Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789195(v=ws.11))。

创建 GPO 的权限按域单独管理。默认情况下，域管理员（Domain Admins）、企业管理员（Enterprise Admins）、组策略创建者所有者（Group Policy Creator Owners）成员以及 SYSTEM 可以在该域创建 GPO。也可以在 GPMC 中选择域下的“组策略对象（Group Policy Objects）”节点，并在其“委派（Delegation）”选项卡中授予“在此域中创建 GPO”（Create GPOs）权限。创建 GPO 的权限与链接 GPO 的权限彼此独立：用户即使能够创建未链接的 GPO，也必须另行获得目标站点、域或 OU 上的 `Link GPOs` 权限，才能建立链接。参见 [Microsoft：Working with Group Policy Objects using GPMC](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-R2-and-2012/dn789193(v=ws.11)) 和 [New-GPO](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/new-gpo)。



**GPO 默认 ACL 的架构级设置**

Microsoft KB321476 介绍了通过修改架构中 `groupPolicyContainer` 类的 `defaultSecurityDescriptor` 属性，调整新建 GPO 的默认安全描述符。该属性只影响之后创建的 GPO，不会自动更新现有 GPO 的 ACL；现有对象仍需通过 GPMC 或受控脚本单独调整。修改架构默认安全描述符属于林级架构变更，应先在测试环境验证，并确认 Schema 分区已复制到相关域控制器。参见 [Microsoft KB321476：How to change the default permissions on GPOs](https://support.microsoft.com/help/321476)。





GPC 对象的安全描述符会阻止从父容器继承权限。GPO 的访问控制因此由 GPC 自身的 ACL 管理，不能假定 `CN=Policies` 父容器上的权限变更会自动传递到所有现有 GPO。

将用户加入组策略创建者所有者（Group Policy Creator Owners）组，可以授予其创建 GPO 的权限。该组成员创建 GPO 后，创建者个人账户成为该对象的所有者。[3] 若要将某个现有 GPO 的编辑权限授予其他用户或组，应在 GPMC 中打开该 GPO 的“委派”选项卡：

1. 导航到包含目标 GPO 的域下的*组策略对象*文件夹。

2. 单击要委派的 GPO，然后在右窗格中打开“委派”选项卡，如图 11-20所示。

   

   

![GPO delegation in the GPMC](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663465.webp)


   图 11-20. GPMC 中的 GPO 委派

3. 单击“添加”按钮，弹出对象选择器。

4. 选择你希望授予访问权限的用户或组。

5. 选择要授予的权限。你有三个选项：

   - 读取
   - 编辑设置
   - 编辑设置、删除、修改安全性

6. 最后，单击“确定”，委派即被应用。

GPO 的影响范围由链接位置和筛选条件决定。错误地将安全策略链接到域根，可能限制管理员登录或影响域控制器；错误的注册表或代理设置可能导致大量客户端无法正常工作；遗漏安全筛选则可能使原本只针对少数计算机的设置应用到整个域。高影响策略必须经过测试、审批和回退准备。

GPO 变更可能影响整个域树中的用户和计算机，因此应将创建、编辑、删除及链接权限授予明确指定的管理角色。委派给非管理员的权限应与其职责匹配，并纳入审批、审计和责任追踪；已经拥有域级或林级管理权限的主体，则应按相应的高权限账户管理流程控制。



##### 默认 GPO 权限

要让某个用户或计算机应用 GPO，相关安全主体必须具有读取（Read）和应用组策略（Apply Group Policy）权限。新建 GPO 通常具有以下默认安全权限：

| 安全主体 | 默认权限 |
| --- | --- |
| Authenticated Users（经过身份验证的用户） | Read（读取）和 Apply Group Policy（应用组策略）；GPMC 通常显示为“Read (from Security Filtering)” |
| ENTERPRISE DOMAIN CONTROLLERS | Read（读取） |
| Domain Admins（域管理员） | Edit settings, delete, modify security（编辑设置、删除、修改安全性） |
| Enterprise Admins（企业管理员） | Edit settings, delete, modify security（编辑设置、删除、修改安全性） |
| Creator Owner（创建者所有者） | Edit settings, delete, modify security（编辑设置、删除、修改安全性） |
| SYSTEM（本地系统） | Edit settings, delete, modify security（编辑设置、删除、修改安全性） |

这里的 **Creator Owner** 是 ACL 中的特殊安全主体，用于把对象所有者权限授予实际创建该 GPO 的用户；它不是 **Group Policy Creator Owners** 组。后者是一个按域管理的安全组，成员获得创建 GPO 的权限。非管理员成员创建 GPO 时，Creator Owner ACE 会解析为创建者本人的 SID；即使该用户之后离开 Group Policy Creator Owners 组，仍保留自己创建的 GPO 的编辑权限。该权限不会扩展到其他 GPO。Group Policy Creator Owners 组也不会因为成员身份而自动获得站点、域或 OU 上的 `Link GPOs` 权限。

还要注意，默认 ACL 中 Authenticated Users 的 Read 与 Apply 权限意味着管理员账户也会通过该组获得应用权限。若组织希望排除专用管理账户的用户策略，可以针对明确的管理账户安全组调整 Apply Group Policy 权限；不要把 Creator Owner 特殊主体与 Group Policy Creator Owners 组混为一谈，也不要随意对通用管理员组设置拒绝权限，因为显式 Deny 会覆盖其他允许 ACE。

**现代 Windows 的额外要求：**自 2016 年 MS16-072 安全更新起，客户端检索用户 GPO 时使用计算机账户的安全上下文，而不是用户账户的安全上下文。因此，用户被安全筛选为 GPO 的适用对象时，用户仍需具备 Read 和 Apply Group Policy；与此同时，登录计算机的计算机账户也必须至少具有该 GPO 的 Read 权限。如果为了限制用户范围而从 GPO 中移除 Authenticated Users，必须另行给适用的计算机账户或 Domain Computers 组授予 Read（不要授予 Apply Group Policy），否则用户策略可能无法读取或应用。使用环回合并模式时，还要根据目标用户和计算机的实际筛选范围检查双方权限。参见 [Microsoft：Can't apply user Group Policy settings if computer objects don't have GPO Read permissions](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/cannot-apply-user-gpo-when-computer-objects-dont-have-read-permissions) 和 [MS16-072](https://support.microsoft.com/en-gb/servicing/os/windows-server/2016/06/ms16-072-security-update-for-group-policy-june-14-2016)。

#### 使用入门 GPO( Starter GPO )

自 Windows Server 2008 工具集起,组策略( Group Policy )引入了一项新功能:*入门 GPO*。借助入门 GPO,您可以定义一个模板 GPO,随后在组策略管理控制台( Group Policy Management Console ,GPMC )中将其复制。入门 GPO 与普通组策略一同存储在 Sysvol 容器中并一同复制,存放位置是名为 *StarterGPOs* 的新文件夹。

首次访问 GPMC 中的"入门 GPO"节点时,系统会提示您在 Sysvol 中创建 *StarterGPOs* 文件夹。从 Windows Server 2008 R2 开始,系统会自动创建一系列只读入门 GPO。这些预置入门 GPO 面向 Windows XP SP2 和 Windows Vista，属于历史安全基线示例，不应作为现代 Windows 客户端或服务器的当前加固基线。对于受支持的 Windows 版本，应使用对应版本的 Microsoft Security Baseline，并在测试环境中评估后再导入或链接到生产域。参见 [Microsoft Security Compliance Toolkit](https://learn.microsoft.com/windows/security/threat-protection/windows-security-configuration-framework/security-compliance-toolkit-10) 和 [Windows Security Baselines](https://learn.microsoft.com/en-us/windows/security/threat-protection/windows-security-configuration-framework/windows-security-baselines)。



Starter GPO 只能包含“管理模板（Administrative Templates）”中的策略设置，不能保存脚本、软件安装、注册表首选项或其他客户端扩展的配置。

创建入门 GPO 与创建普通 GPO 几乎完全相同。只需在 GPMC 中右键单击"入门 GPO"虚拟容器,然后单击"新建"即可。

创建普通 GPO 时，可以在“新建 GPO”对话框中选择一个 Starter GPO，如图 11-21 所示。GPMC 会将 Starter GPO 中的管理模板设置复制到新 GPO，作为后续配置的起点。




![New GPO with Starter GPO](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663466.webp)


图 11-21. 带入门 GPO 的新建 GPO

#### 组策略备份与还原

GPO 备份与还原可以通过组策略管理控制台（Group Policy Management Console，GPMC）或 GroupPolicy PowerShell 模块完成。要备份域中的所有 GPO，在 GPMC 的“组策略对象”节点上单击右键并选择“全部备份”。向导要求指定用于存放备份的文件夹，并允许添加备份注释；备份完成后，可以将该目录压缩归档，作为 GPO 级备份保存。




![Group Policy backup](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663467.webp)


图 11-22. 组策略备份

如果只需备份一个 GPO，可以在“组策略对象”容器中右键单击该 GPO，然后选择“备份”。若要将备份还原到原域中的现有 GPO，可以右键单击该 GPO 并选择“从备份还原”；若要恢复已经删除的 GPO，则应打开“管理备份”（Manage Backups），选择对应备份并执行还原。还原向导要求选择备份所在的父目录，而不是某个 GPO 的内部文件夹。

  GPO 备份与域控制器系统状态备份不是同一种备份。GPO 的策略数据分布在 Active Directory 和 SYSVOL 中；GPO 链接则保存在站点、域或 OU 对象上。单独备份和还原 GPO 不会备份或恢复这些容器上的链接关系。生产环境的恢复方案还应保护目录服务、SYSVOL/DFSR 以及链接配置，并定期演练完整恢复过程。

除了 GPMC 图形界面外，也可以使用 GroupPolicy PowerShell 模块进行批量备份和还原。备份目录必须预先创建；例如，`Backup-GPO -All -Domain contoso.com -Path C:\GPOBackup` 可以备份 contoso.com 域中的全部 GPO。若要批量还原原域中仍存在、且备份目录中有对应备份的 GPO，可运行 `Restore-GPO -All -Domain contoso.com -Path C:\GPOBackup`；它会使用每个 GPO 最近一次的备份。若 GPO 已被删除，应通过 GPMC 的“管理备份”（Manage Backups）恢复已删除对象，而不要假设 `Restore-GPO -All` 会自动重建所有已删除的 GPO。也可以通过 `-Name` 或 `-Guid` 选择单个 GPO，并通过 `-BackupId` 指定某一次备份。注意，`Restore-GPO` 要求目标域就是创建备份的原始域；若要把策略迁移到其他域，应使用 Copy 或 Import，而不是 Restore。旧版 GPMC 示例脚本（例如 `BackupAllGPOs.wsf` 和 `RestoreAllGPOs.wsf`）属于历史自动化方式；在当前 Windows Server 环境中，优先使用受支持的 GroupPolicy cmdlet。参见 [Backup-GPO](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/backup-gpo) 和 [Restore-GPO](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/restore-gpo)。

跨域迁移时，需要区分“复制 GPO”和“导入设置”：

  - **复制（Copy）**：从源域的现有 GPO 创建一个新的目标 GPO。目标域必须允许创建 GPO；复制时可以选择使用目标域默认 ACL，或保留源 GPO 的 DACL。
  - **导入设置（Import Settings）**：把备份 GPO 中的策略设置写入目标域中已经存在的 GPO。导入只迁移策略设置，不会替换目标 GPO 的安全筛选、委派 ACL 或链接关系；即使源域与目标域之间没有信任关系，也可以通过可访问的备份文件完成导入。
  - **还原（Restore）**：将 GPO 备份恢复到创建该备份的原始域，不能把 Restore 操作用作跨域迁移工具。

  如果源 GPO 包含域特定的安全主体或 UNC 路径，可以使用迁移表编辑器（Migration Table Editor，MTE）将源值映射为目标域中的值。还要检查登录脚本、启动脚本等外部文件：只有存放在源 GPO 自身 GPT 目录中的脚本文件，才会随 GPO 复制或导入；引用外部共享路径的脚本不会因为迁移 GPO 而自动复制。GPO 的备份目录应通过 GPMC 或受支持的 cmdlet 管理，不要直接编辑或手工重组其中的归档文件。详细说明参见 [Microsoft：Back Up and Restore Group Policy](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-backup-restore)。

#### 组策略脚本编写

一直以来，在 Active Directory 中高效管理组策略对象( Group Policy Object ,GPO)的障碍之一就是缺乏脚本支持。组策略管理控制台( Group Policy Management Console ,GPMC)通过基于 COM 的对象提供了大量脚本编写功能，这些对象可以从 VB 脚本、PowerShell 等中访问。Windows Server 2008 R2 引入了许多可用于组策略的 PowerShell cmdlet，而 Windows Server 2012 则进一步扩展了这一选择。

早期 GPMC 版本曾提供一组示例脚本，主要用于演示如何调用 GPMC 的脚本接口；这些脚本适合作为历史参考。现代自动化可优先使用 RSAT 附带的 GroupPolicy PowerShell 模块，例如 `Get-GPO`、`Get-GPOReport`、`Get-GPPermission`、`Backup-GPO`、`Restore-GPO` 和 `Copy-GPO`。

需要区分 GPMC 的 COM 脚本接口与 GroupPolicy PowerShell 模块：前者主要用于自动化 GPO 的创建、链接、权限、备份和报告等管理操作，并不提供逐项编辑策略设置的通用接口；后者除管理 GPO 对象外，还提供 `Get-GPRegistryValue`、`Set-GPRegistryValue` 等 cmdlet，用于读取和配置基于注册表的策略设置，并提供 `Get/Set/Remove-GPPrefRegistryValue` 管理注册表首选项。它们不能替代所有客户端扩展（Client-Side Extension，CSE）的专用配置接口，例如 Windows Defender Firewall 和 Restricted Groups 的完整配置。参见 [Microsoft Learn：GroupPolicy Module](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/?view=windowsserver2025-ps) 和 [Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console)。

以下是可以通过 GPMC 对象使用脚本执行的部分任务列表：

- 创建具有默认设置的 GPO。
- 复制 GPO。
- 导入 GPO 设置。
- 设置 GPO 权限。
- 删除 GPO。
- 搜索 GPO。
- 列出 GPO。
- 检索 GPO 信息。
- 备份 GPO。
- 还原 GPO。
- 为 GPO 生成 RSoP 报告。

当前 Windows Server 和安装了远程服务器管理工具（Remote Server Administration Tools，RSAT）的 Windows 客户端均可使用 GroupPolicy 模块。该模块支持创建和管理 GPO、链接、权限、备份与报告，也能读取和修改基于注册表的策略设置及注册表首选项。对于 Windows Defender Firewall、Restricted Groups 等其他客户端扩展，不能假设这些 cmdlet 提供了完整的设置编辑能力。表 11-5 汇总了该模块的主要 cmdlet。



表 11-5. 组策略 PowerShell cmdlet

| PowerShell cmdlet | 用途 |
| ---------------------------- | ------------------------------------------------------------ |
| `Backup-GPO` | 将一个 GPO 或指定域中的所有 GPO 备份到文件系统。 |
| `Copy-GPO` | 复制 GPO；可将源域中的 GPO 复制到目标域。 |
| `Get-GPInheritance` | 获取指定域或 OU 的组策略继承信息。 |
| `Get-GPO` | 获取指定 GPO，或获取域中的 GPO。 |
| `Get-GPOReport` | 生成指定 GPO 或域中 GPO 的 HTML 或 XML 报告。 |
| `Get-GPPermission` | 查询一个或多个安全主体在指定 GPO 上的权限级别。 |
| `Get-GPPrefRegistryValue` | 获取 GPO 中计算机配置或用户配置下的注册表首选项。 |
| `Get-GPRegistryValue` | 获取 GPO 中计算机配置或用户配置下的基于注册表的策略设置。 |
| `Get-GPResultantSetOfPolicy` | 获取指定用户、计算机或两者的策略结果集（Resultant Set of Policy，RSoP）信息，并将结果写入文件。 |
| `Get-GPStarterGPO` | 获取指定的起始 GPO，或获取域中的起始 GPO。 |
| `Import-GPO` | 将备份 GPO 中的策略设置导入指定的 GPO。 |
| `Invoke-GPUpdate` | 为指定计算机安排组策略刷新，可用于远程触发刷新。 |
| `New-GPLink` | 将 GPO 链接到站点、域或 OU。 |
| `New-GPO` | 创建 GPO。 |
| `New-GPStarterGPO` | 创建起始 GPO。 |
| `Remove-GPLink` | 删除站点、域或 OU 上的 GPO 链接，但不删除 GPO 本身。 |
| `Remove-GPO` | 删除指定的 GPO。 |
| `Remove-GPPrefRegistryValue` | 从 GPO 中删除一个或多个注册表首选项。 |
| `Remove-GPRegistryValue` | 从 GPO 中删除一个或多个基于注册表的策略设置。 |
| `Rename-GPO` | 修改 GPO 的显示名称。 |
| `Restore-GPO` | 从一个或多个备份文件还原 GPO。 |
| `Set-GPInheritance` | 阻止或取消阻止指定域或 OU 的组策略继承。 |
| `Set-GPLink` | 设置 GPO 链接的属性，包括链接顺序、强制标志和启用状态。 |
| `Set-GPPermission` | 为指定 GPO 上的用户、组或计算机授予权限级别。 |
| `Set-GPPrefRegistryValue` | 配置 GPO 中计算机配置或用户配置下的注册表首选项。 |
| `Set-GPRegistryValue` | 配置 GPO 中计算机配置或用户配置下的基于注册表的策略设置。 |

除 Windows 内置工具外，还有第三方工具可以补充 GPO 报告、健康检查、变更管理和故障排查。例如，SDM Software 提供 WMI Filter Validation、Group Policy Health Reporter、Registry.pol Viewer，以及扩展 GPMC 功能的 PowerShell cmdlet。此类工具属于可选的第三方辅助产品，并非 Windows GroupPolicy 模块的依赖；部署前应检查系统要求、版本兼容性和具体功能范围。参见 [SDM Software：Free Tools for Group Policy and Intune](https://sdmsoftware.com/free-tools/)。

### 11.4. 组策略故障排除

如果任何时候需要调试组策略,有多种可选方案。这里我们将介绍其中几种,包括策略结果集( Resultant Set of Policy ,RSoP )工具。此外,我们还将了解如何强制更新组策略,并探究各种可用的日志记录选项——具体取决于客户端计算机所运行的 Windows 版本。



#### 组策略基础结构状态

Windows Server 2012 的组策略管理控制台( Group Policy Management Console ,GPMC )新增了一项针对组策略的运行状况报告,重点关注 Active Directory 与 Sysvol 的复制状态。该运行状况报告会检查域中每个组策略的状态,确保策略及其关联元数据在域内所有域控制器( Domain Controller ,DC )上保持一致。为此,GPMC 会选出一个域控制器作为基准,然后将每个域控制器与该基准进行比对。

在 GPMC 中单击某个域,再打开"状态"选项卡,即可访问基础结构状态。图 11-23展示了一个运行状况良好的域的状态。




![Group policy infrastructure status](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663468.webp)


图 11-23. 组策略基础结构状态

#### 组策略结果向导( Group Policy Results Wizard )

组策略结果向导( Group Policy Results Wizard )是策略结果集( Resultant Set of Policy ,RSoP )工具的前端界面。RSoP 是一款非常强大的工具,可识别哪些组策略对象( Group Policy Object ,GPO )设置已应用于用户或计算机。在 RSoP 出现之前,管理员只能自行推测哪些 GPO 具有更高优先级,以及哪些设置实际应用到了用户和计算机上。RSoP 通过易于使用的向导界面,消除了大量猜测工作。

Windows Server 2012 增强了 RSoP 报告功能,新增了若干数据点,包括策略中每个客户端扩展( Client-Side Extension ,CSE )的处理时间、每项设置来自哪个策略、环回处理( Loopback Processing )和链接速度数据,以及继承阻止( Inheritance Blocking )是否为影响最终策略集的因素。

要启动组策略结果向导,请打开组策略管理控制台( Group Policy Management Console ,GPMC ),右键单击 *Group Policy Results* 文件夹,然后启动该向导。图 11-24 显示了初始界面,系统将提示您选择要在其上运行 RSoP 会话的目标计算机。




![Group Policy Results Wizard—target computer selection](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663469.webp)


图 11-24. 组策略结果向导——目标计算机选择

下一个界面如图 11-25所示,允许您选择性地指定要显示其策略设置的特定用户。如果只需查看计算机设置,可以跳过此步骤。该向导仅显示过去曾成功登录目标计算机的用户。




![Group Policy Results Wizard—target user selection](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663470.webp)


图 11-25. 组策略结果向导——目标用户选择

完成向导后,GPMC 将生成一份类似于图 11-26所示的报告。该报告分为三个部分:

- **Summary** 选项卡提供影响策略应用的因素、已应用的筛选器等的总体概览。
- **Details** 选项卡允许您查看所有已应用的设置及其来源 GPO。
- **Policy Events** 选项卡提供与组策略处理相关的事件日志条目的统一视图。




![Group Policy Results report](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663471.webp)


图 11-26. 组策略结果报告

在 GPMC 中右键单击结果报告并选择“高级视图”，可以查看策略结果集视图，而不是 HTML 报告布局。

组策略结果工具的一个实用特性是报告会被保存，以便日后参考。你也可以在左侧树中右击报告，重新运行查询或导出报告。

RSoP 结果也可以通过命令行工具 `gpresult` 查询，常用参数见下文。



使用 GPResult 工具

*gpresult* 工具可在任何系统上运行，用于将当前会话或目标机器和/或用户的组策略结果导出到文本文件。*gpresult* 自 Windows XP 起就已可用。

要导出当前会话的组策略设置，请使用以下命令：




```
 gpresult /v
```


如果要针对其他用户，请运行：




```
 gpresult /v /USER otherusername
```


要针对其他机器，请运行：




```
 gpresult /v /S othercomputer
```


你还可以组合这些开关，以针对其他用户和计算机。

从 Windows Vista/Windows Server 2008 开始，你可以使用 */H* 开关导出类似于 GPMC 控制台中 HTML 报告。*/X* 开关将以 XML 格式导出报告。你可以使用 XML 格式的报告，通过脚本自动化处理结果。

如需更多选项，请运行 `gpresult /?`。

##### 补充原理：按故障阶段判断 GPO 是否生效

排查时不要只看 GPMC 中 GPO 是否存在，或反复执行刷新命令。应沿着服务发现、目录作用域、文件获取和客户端处理的顺序定位问题。

| 观察到的现象 | 优先核对的层次 |
| --- | --- |
| 无法发现适用的 DC | DNS、DC Locator、站点及网络可达性 |
| 目标没有相应 GPO | 对象所在 OU、站点、链接状态、继承、环回及筛选 |
| GPO 被筛选掉 | 用户或计算机的有效权限、WMI 查询结果、配置部分状态 |
| 目录中有 GPO，但无法读取策略文件 | GPC 路径、SYSVOL 共享、SMB 权限及实际副本 |
| 各 DC 报告不同版本 | AD 复制、DFSR 复制及对应 GPC/GPT 状态 |
| GPO 已列入应用结果，但某项设置未实现 | 对应 CSE 的日志、处理时机、扩展行为及具体设置条件 |

组策略建模（Modeling）是基于假设条件预测策略结果；组策略结果（Results/RSoP logging）反映目标报告的实际处理状态。二者都不能替代对最终系统状态的检查。对于已成功安排的远程刷新，也需要查看目标客户端的结果及 Group Policy Operational 事件日志，判断所需扩展是否真正完成。

参考：[Group Policy processing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing)。

#### 强制更新组策略( Group Policy )

排查策略问题时，可以在目标计算机上运行 `gpupdate`，主动请求刷新组策略。`gpupdate /target:user` 和 `gpupdate /target:computer` 分别刷新用户或计算机策略；`/force` 强制重新应用所有策略设置；`/logoff` 和 `/boot` 则在待处理设置要求注销或重启时安排相应操作。具体参数以目标 Windows 版本的 `gpupdate /?` 为准。

Windows Server 2012 和 Windows 8 引入了 GroupPolicy PowerShell 模块中的 `Invoke-GPUpdate`，用于远程安排目标计算机执行 `gpupdate`。该 cmdlet 通过远程计划任务触发客户端本地的策略刷新，支持指定用户或计算机策略、强制重新应用及随机延迟；它不提供本地 `gpupdate` 的全部参数，例如 `/logoff` 和 `/boot`。因此，刷新请求已安排并不表示需要注销或重启的设置已经完成。

GPMC 的“组策略更新”功能使用相同的远程计划任务机制，可对 OU 中的一台或多台计算机安排刷新。目标计算机必须运行 Windows Vista 或 Windows Server 2008 及更高版本，并开放远程计划任务管理和 Windows Management Instrumentation（WMI）所需的防火墙规则。Windows 防火墙环境可以部署“组策略远程更新防火墙端口”Starter GPO，或按该模板开放相应规则。参见 [Microsoft：Invoke-GPUpdate](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/invoke-gpupdate) 和 [Force a Remote Group Policy Refresh](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/jj134201(v=ws.11))。

要远程刷新某个 OU 中的计算机，在 GPMC 中右键单击该 OU 并选择“组策略更新”。确认窗口会列出受影响的计算机数量，如图 11-27 所示。请求提交后，GPMC 会显示远程任务的状态报告，如图 11-28 所示。该报告表示刷新任务已在目标计算机上安排，不代表客户端已成功完成策略处理；应结合目标计算机的 Group Policy Operational 日志和 `gpresult` 结果验证。状态报告可以保存为 CSV，以供脚本或电子表格分析。




![Remote group policy update confirmation](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663472.webp)


图 11-27. 远程组策略更新确认




![Remote group policy refresh status report](./image/11.%20Group%20Policy%20Primer/httpatomoreillycomsourceoreillyimages1663473.webp)


图 11-28. 远程组策略刷新状态报告

#### 启用额外日志记录

组策略诊断信息分布在不同事件日志和跟踪通道中。日志位置、事件来源和启用方式随 Windows 版本及客户端扩展而变化；排查时应先确定目标系统版本和出现问题的处理阶段，再启用对应日志。

##### Windows 2000、Windows XP 和 Windows Server 2003 中的组策略日志记录

只需设置一个注册表项，即可在事件日志中开启针对组策略相关事件的详细日志记录。一旦该注册表项存在且具有正确的值，日志记录便会自动进行；新值生效无需重启计算机。该值是一个`REG_DWORD`类型，名为`RunDiagnosticLoggingGroupPolicy`，需在`HKLM\Software\Microsoft\Windows NT\CurrentVersion\Diagnostics`项下创建并赋值为`1`。

将值设为`1`会将日志记录设置为详细模式；设为`0`等同于该注册表项不存在，即所谓的正常日志记录。换言之，仅当该值被设为`1`时，注册表项才会产生影响。事实上，操作就是这么简单。

同一注册表位置还支持三个历史诊断开关：`RunDiagnosticLoggingIntellimirror`、`RunDiagnosticLoggingAppDeploy` 和 `RunDiagnosticLoggingGlobal`。这些值分别扩展 Intellimirror、应用程序部署和全局诊断日志记录；它们只适用于相应旧版 Windows 客户端。如果事件日志中的详细日志记录无法提供足够的信息，另一个选择是启用策略和配置文件处理的调试日志记录。为此，在 `HKLM\Software\Microsoft\Windows NT\CurrentVersion\Winlogon` 项下创建一个名为 `UserEnvDebugLevel` 的 `REG_DWORD` 类型值，并将其设为十六进制值 `0x00010002`。在下一次用户登录或发生用户环境处理时，系统会开始向 *%SystemRoot%\Debug\UserMode\Userenv.log* 写入详细日志，无需为了使该设置生效而重启整台计算机。该注册表值属于 Windows 2000、Windows XP 和 Windows Server 2003 时代的诊断方式；在较新版本中，应优先使用 Group Policy Operational 日志及 ETW 诊断。有关历史设置的说明，请参阅 [Microsoft KB 221833](https://support.microsoft.com/help/221833)。

`UserEnv.log` 会记录大量用户环境处理细节。检索 `error` 可以帮助定位异常，但必须结合上下文判断；某些错误级事件来自预期的回退或兼容性检查。排查完成后，应将 `UserEnvDebugLevel` 恢复为默认状态，避免持续生成大量调试日志。

上述注册表开关和 ADM 文件清单属于 Windows 2000、Windows XP 与 Windows Server 2003 时代的历史诊断方法。现代 Windows 应优先使用 `Microsoft-Windows-GroupPolicy/Operational` 事件日志，并按处理活动 ID 关联预处理、客户端扩展处理和后处理事件。参见 [Microsoft：Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance)。

##### Windows Vista/Windows Server 2008及更新版本中的组策略日志记录

Windows Vista、Windows Server 2008 及更新版本通过 Windows 事件跟踪（Event Tracing for Windows，ETW）将组策略诊断信息写入事件日志。打开事件查看器，进入“应用程序和服务日志”→“Microsoft”→“Windows”→“GroupPolicy”→“Operational”，即可查看策略发现、筛选、客户端扩展处理和性能事件。

若要排查组策略首选项（GPP），可以先检查 Group Policy Operational 日志，再按需要启用相应首选项客户端扩展的日志记录。Microsoft 提供了首选项事件来源、事件 ID 和启用日志记录位置的说明，参见 [Information about Group Policy Preferences events](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/information-group-policy-preferences-events) 以及 [Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance)。

#### 组策略诊断最佳实践分析器

早期 Windows Server 版本曾提供组策略诊断最佳实践分析器（Best Practices Analyzer，BPA）及相应更新。现代排查应优先使用 Group Policy Operational 日志、`gpresult` 报告和 Microsoft 当前的组策略故障排查流程，按 Activity ID 将一次策略处理的各阶段关联起来。参见 [Microsoft：Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance)。

#### 第三方故障排除工具

独立软件供应商SDM Software 持续提供面向组策略管理员的免费工具，包括 Group Policy Health Reporter、WMI Filter Validation 和 Registry.pol Viewer，可分别用于检查客户端策略处理状态、验证 WMI 筛选器，以及查看 SYSVOL 中的注册表策略文件。工具的适用系统和功能范围可能不同，使用前应查看各工具的要求与说明。参见 [SDM Software：Free Tools for Group Policy and Intune](https://sdmsoftware.com/free-tools/)。

Darren Mar-Elia（常用称呼为 GPOGuy）及 SDM Software 团队也持续发布组策略相关技术文章和工具。可从 [SDM Software 官方网站](https://sdmsoftware.com/)及其博客获取最新资料。

### 11.5. 小结

组策略通过组策略对象（Group Policy Object，GPO）将配置应用于 Active Directory 环境中的用户和计算机。每个 GPO 由 Active Directory 域服务（AD DS）中的组策略容器（Group Policy Container，GPC）和 SYSVOL 中的组策略模板（Group Policy Template，GPT）组成：GPC 保存目录侧的对象元数据和安全描述符，GPT 保存策略文件与设置。客户端处理 GPO 时需要读取两部分数据；AD DS 复制和 SYSVOL 复制分别分发各自的数据，版本号用于判断两部分内容是否同步。

客户端根据计算机对象和用户对象在站点、域及组织单位（OU）中的位置，按照 LSDOU 顺序构建适用的 GPO 列表。链接顺序、继承、阻止继承、强制链接，以及安全筛选和 WMI 筛选共同决定 GPO 是否进入处理范围。用户组策略环回处理则根据计算机对象的位置构建用户策略列表，适用于共享计算机、教学机房和远程桌面等场景。

GPO 进入适用范围并不代表其中的设置已经生效。客户端还必须能够读取 GPC 和 GPT，再由相应的客户端扩展（Client-Side Extension，CSE）处理策略设置。策略读取失败、客户端扩展处理失败，或目标设置受到其他策略及本地配置影响，都会使最终结果偏离预期。

管理方面，组策略管理控制台（Group Policy Management Console，GPMC）和组策略管理编辑器（Group Policy Management Editor，GPME）用于创建、编辑和链接 GPO，并管理委派权限、备份、还原及策略报告。Starter GPO 可作为新建策略的配置模板；GroupPolicy PowerShell 模块则支持批量管理、自动化操作以及注册表策略和首选项设置。创建 GPO、链接 GPO 和修改 GPO 内容属于不同权限，应分别委派。

故障排除应结合组策略建模、策略结果集（Resultant Set of Policy，RSoP）、`gpresult`、远程刷新和 Group Policy Operational 事件日志，按处理阶段定位问题：先确认 GPO 是否适用，再检查客户端是否读取策略数据、相应 CSE 是否完成处理，最后确认目标设置是否实际生效。

------

[2] 默认情况下，计算机配置根据计算机对象的位置确定适用的 GPO，用户配置根据用户对象的位置确定适用的 GPO。启用用户组策略环回处理后，用户配置的 GPO 列表改为根据计算机对象的位置构建；合并模式将计算机范围的用户 GPO 追加到用户范围的列表，替换模式则只使用计算机范围的用户 GPO。

[3] `Creator Owner`（S-1-3-0）与对象所有者是不同概念。它是用于可继承访问控制项（ACE）的占位 SID；ACE 继承到子对象时，系统将其替换为创建者的 SID。`Group Policy Creator Owners` 是授予域内 GPO 创建权限的全局安全组；该组成员创建 GPO 时，创建者个人账户成为对象所有者。由 `Domain Admins` 或 `Administrators` 等管理组成员创建对象时，相应管理组成为对象所有者。参见 [Microsoft：Security identifiers](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers)。

---

## 第 12 章 细粒度密码策略

Windows Server 2008 的 Active Directory 域服务（AD DS）引入了细粒度密码策略（Fine-Grained Password Policies，FGPP）。在此之前，一个域中的域账户通常共用同一套密码和账户锁定策略；如果需要对不同用户群体实施差异化要求，管理员往往只能借助自定义密码筛选器或拆分为多个域。FGPP 允许管理员在同一个域内，为不同用户或全局安全组指定不同的密码和账户锁定策略。

### 12.1. 了解密码设置对象

在 AD DS 中，细粒度密码策略由密码设置对象（Password Settings Object，PSO）表示。PSO 存储在域命名上下文的 `CN=Password Settings Container,CN=System` 容器中，对应的架构对象类为 `msDS-PasswordSettings`。

FGPP 由域控制器根据目录中的 PSO、对象关联关系和组成员关系计算并实施。该功能随 Windows Server 2008 引入。MS-ADTS 对 `msDS-ResultantPSO` 的构造规则规定，域功能级别低于 Windows Server 2008 时不会返回该属性。另一方面，Microsoft 当前的 FGPP 配置指南将 Windows Server 2012 或更高版本的域功能级别列为创建策略的前提。两者描述的层面不同：前者是协议属性的构造门槛，后者是当前受支持管理指南中的部署要求。规划旧域升级或管理工具时，应以目标 Windows Server 版本对应的 Microsoft 文档为准，分别核对域功能级别、域控制器版本和管理工具版本。仅扩展架构或创建 PSO，并不意味着策略已经适用于某个用户。

可以通过 Active Directory 管理中心（ADAC）、Active Directory PowerShell 模块或其他目录管理工具创建和维护 PSO。本章以 ADAC 和 Microsoft 提供的 PowerShell cmdlet 为主要操作方式。

> **注意**：如果您不熟悉 ADAC，请参阅《Active Directory》第 1 卷第 3 章。

### 12.2. 细粒度密码策略的应用场景

在未部署 FGPP 的情况下，域用户的密码和账户锁定策略由域级账户策略统一控制。PSO 可以为符合适用条件的域用户覆盖域默认密码和账户锁定策略。PSO 不包含 Kerberos 策略；例如，Kerberos 票据的有效期等设置仍由域级 Kerberos 策略控制，不能通过为单个用户分配 PSO 来修改。

> **注意**：如果您的域中使用了一个或多个自定义密码筛选器，您可以在细粒度密码策略之外继续使用这些筛选器。

PSO 的各项设置对应 `msDS-PasswordSettings` 架构类的属性，该类随 Windows Server 2008 的架构更新引入。表 12-1 列出了创建密码设置对象所涉及的属性。

表 12-1. 创建密码设置对象所需的属性

| 属性 | 描述 |
| --- | --- |
| `cn` | 密码设置对象（PSO）的名称 |
| `msDS-PasswordSettingsPrecedence` | PSO 的优先级；数值越小，优先级越高 |
| `msDS-PasswordReversibleEncryptionEnabled` | 是否启用可逆密码加密 |
| `msDS-PasswordHistoryLength` | 密码历史记录中保留的旧密码数量 |
| `msDS-PasswordComplexityEnabled` | 是否启用密码复杂性要求 |
| `msDS-MinimumPasswordLength` | 密码的最小长度 |
| `msDS-MinimumPasswordAge` | 用户再次更改密码前，当前密码必须至少使用的时间 |
| `msDS-MaximumPasswordAge` | 密码允许使用的最长时间 |
| `msDS-LockoutThreshold` | 触发账户锁定所需的错误密码次数 |
| `msDS-LockoutDuration` | 账户被锁定后保持锁定的时间 |
| `msDS-LockoutObservationWindow` | 统计失败登录次数的观察窗口；超过该窗口后，失败计数会重置 |

#### 补充原理：域默认策略、PSO 与本地账户策略

域账户与成员计算机的本地账户由不同的安全主体数据库管理：域账户存储在 AD DS 中，本地账户存储在计算机的安全账户管理器（Security Accounts Manager，SAM）数据库中。两者可以使用相似的策略设置，但作用范围不同。

| 策略或数据 | 作用 |
| --- | --- |
| 域根 GPO 中最终生效的账户策略 | 为域账户配置默认密码、账户锁定和 Kerberos 策略 |
| 域命名上下文根对象上的 `minPwdLength`、`maxPwdAge`、`lockoutThreshold` 等属性 | 保存域默认密码和账户锁定策略的有效值 |
| `msDS-PasswordSettings`（PSO） | 为符合条件的域用户指定一套独立的密码和账户锁定策略 |
| 成员计算机的本地账户策略 | 约束该计算机的本地 SAM 账户，可由适用的计算机 GPO 配置 |

`Default Domain Policy` 是常见的域默认账户策略配置位置，但它并不是具有特殊优先级的唯一 GPO。真正生效的是链接到域根并按 GPO 优先级和继承规则处理后的账户策略设置；若域根链接了多个 GPO，应确认最终生效的设置，而不能仅凭 GPO 名称判断。域默认密码和锁定策略会反映在域命名上下文根对象的相应属性中，并由 AD DS 在域控制器上执行。

链接到 OU 的 GPO 不会为该 OU 中的域用户创建独立的域密码策略。它可以配置 OU 中成员计算机的本地账户策略，但该设置约束的是这些计算机的本地 SAM 账户，而不是域用户账户。

例如，Alice 的域账户位于 HR OU，而 PC01 位于 Workstations OU。PC01 上的本地账户 Alice 与域账户 Alice 即使同名，也属于不同的安全主体。Workstations OU 中配置的本地密码要求不能代替域控制器对域账户 Alice 执行的密码策略。若要为域账户 Alice 设置例外，应使用适用的 PSO，而不是把账户策略 GPO 链接到用户 OU。

原书中的 PSO 参数仅用于演示配置方式，不代表现代生产环境的推荐密码长度、过期周期或锁定策略。制定策略时，应结合组织的身份验证方式、安全要求和账户恢复流程，不应直接照搬历史示例值。

参考：[Microsoft：Account Policies](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/account-policies)、[MS-SAMR：Password Settings Attributes for Originating Update Constraints](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-samr/6da47028-e678-475e-b015-a5a15ee98212)。

#### 定义密码设置对象

规划 FGPP 时，应先确定组织实际需要多少种不同的密码和账户锁定策略，再为每种策略定义独立的 PSO。对于一个用户，最终最多只有一个 PSO 生效；多个 PSO 不会逐项合并。因此，每个 PSO 都必须完整定义自身的密码和账户锁定设置，不能依赖其他 PSO 补齐缺少的设置。

应尽量减少不必要的 PSO 数量，以降低管理及故障排查成本。除了维护策略的域管理团队，负责用户支持的人员也需要了解不同账户适用的密码规则。根据组织职责划分，也可以将相关管理权限委派给信息安全团队。

> **注意**：在开始制定细粒度密码策略( Fine-Grained Password Policy ,FGPP )部署计划时，请记住，作为一般最佳实践，应尽量将域中的密码设置对象( Password Settings Object ,PSO )数量限制为实际所需的最小数目。

##### 定义 PSO 优先级

PSO 可以直接应用于用户对象，也可以通过全局安全组间接应用于用户。`msDS-PSOAppliesTo` 是 PSO 上的多值正向链接属性，用于记录策略的目标用户或组。目标对象的 `msDS-PSOApplied` 反向链接属性则反映指向自身的 PSO。用户可能同时与多个 PSO 关联，因此域控制器需要计算最终生效的策略。

每个 PSO 都必须设置整数属性 `msDS-PasswordSettingsPrecedence`。数值越小，优先级越高。协议在同一候选集合中先按该值排序；若值相同，再按 `objectGUID` 排序，较小者优先。实际管理时应为各 PSO 分配唯一的优先级值。Active Directory PowerShell 的 `New-ADFineGrainedPasswordPolicy` 和 `Set-ADFineGrainedPasswordPolicy` cmdlet 会拒绝已被其他 PSO 使用的优先级值；协议层仍定义了同值时的 GUID 比较规则，以处理通过其他方式写入的对象。直接关联与组关联不会放在同一个集合中统一排序，必须先确定候选集合，再比较优先级和对象 GUID。

对于符合适用条件的用户，域控制器可以通过构造属性 `msDS-ResultantPSO` 返回最终生效的 PSO 的 DN。管理员也可以使用 `Get-ADUserResultantPasswordPolicy` 查询该结果。如果没有适用的 PSO，该构造属性可以不存在。

> **注意**：由于 `msDS-ResultantPSO` 是构造属性，因此无法在 LDAP 筛选器中直接查询它。如果尝试这样做，将收到一个错误，指出使用了错误的匹配运算符。

当存在多个可能适用的 PSO 时，域控制器按照以下顺序计算最终生效的策略：

1. 首先检查直接链接到用户对象的 PSO。如果存在，忽略通过组关联的 PSO，并在直接关联的候选集合中选择优先级数值最小的策略；如果数值相同，则根据对象 GUID 的比较结果选取较小者。

2. 如果没有适用的直接关联 PSO，再按照协议规定的账户组成员关系算法，确定该用户所属的适用全局安全组，并收集这些组关联的 PSO；随后在该候选集合中选择优先级数值最小的策略。不能仅凭用户的直接 `memberOf` 值代替这一计算：该属性只列出直接成员关系，不包含主组，也不会列出完整的嵌套组关系。

   > **注意**：当候选集合中有多个 PSO 的优先级值相同时，域控制器使用 `objectGUID` 的比较结果进行最终排序，较小者优先。这一规则也适用于步骤 1。

3. 如果不存在适用的 PSO，则使用该域的有效默认密码及账户锁定策略，而不是从某个 OU 继承另一套域账户密码策略。

![Resultant PSO 计算流程](./image/diagrams/resultant-pso.svg)

*补充示意图：直接关联优先于组关联；仅在同一候选集合中比较 Precedence 和 objectGUID。*

##### 补充原理：有效密码策略并非多个 PSO 的合并结果

假设域中存在三个教学用 PSO，Alice 的账户状态满足 FGPP 的适用条件：

| PSO | 关联方式 | Precedence |
| --- | --- | ---: |
| HR-Policy | 通过全局安全组 | 10 |
| Staff-Policy | 通过另一个全局安全组 | 20 |
| Alice-Exception | 直接关联 Alice | 100 |

如果三项关联均有效，域控制器先检查直接关联集合，选择 Alice-Exception。尽管数值 100 大于组关联的 10，二者不在同一个比较集合内。若不存在直接关联，则 HR-Policy 优先于 Staff-Policy；若也不存在适用的组关联，则退回域默认密码与锁定策略。结果始终是一套策略，不会从一个 PSO 取最小长度、另一个 PSO 取锁定期限。

`msDS-ResultantPSO` 是 DC 根据目录对象和本地目录副本构造的单值 DN，并不是持久存储在用户对象上、每次登录时才更新的普通属性。MS-ADTS 规定，只有满足相应条件的对象才会返回该属性：对象必须属于 `user` 类，且 `userAccountControl` 中设置了普通用户账户标志；计算机信任账户不满足这一条件。协议还排除了 `krbtgt` 账户，以及具有 `msDS-SecondaryKrbTgtNumber` 属性值的 RODC 相关账户。若未返回该构造属性，不能未经检查便将其解释为“已选中域默认 PSO”，还应先确认对象类型、账户标志和域功能级别是否满足计算条件。

变更 PSO、其关联或组成员关系后，适用计算取决于 DC 所掌握的目录状态。复制期间不同 DC 的结果可能暂时不同。PSO 不需要像用户 GPO 那样下载 GPT，也不是等客户端执行 gpupdate 后才获得新的目录策略。

参考：[MS-ADTS：msDS-ResultantPSO 的构造算法](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/ad735d45-ba6a-42fc-a41c-e91ced8e72d9)、[Microsoft：Get-ADUserResultantPasswordPolicy](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy)。

### 12.3. 创建密码设置对象

创建 PSO 前，应先明确它所针对的用户范围、密码规则和账户锁定规则。PSO 位于域根目录下 System 容器中的 Password Settings Container。查看该容器时，若使用 Active Directory 用户和计算机（ADUC），需要启用“查看 → 高级功能”。

![Viewing the password settings objects](./image/12.%20Fine-Grained%20Password%20Policies/httpatomoreillycomsourceoreillyimages1663474.webp)

图 12-1. 查看密码设置对象

#### 使用 Active Directory 管理中心（ADAC）创建 PSO

Windows Server 2012 首次在 Active Directory 管理中心（ADAC）中提供 PSO 的图形化创建、编辑、关联和 Resultant Password Settings 查看界面。底层 FGPP 功能早在 Windows Server 2008 域功能级别中就已引入；图形管理界面的版本要求与协议功能本身的最低域功能级别不是同一概念。

启动 ADAC，导航到“系统 → 密码设置容器”，然后在“任务”窗格中选择“新建 → 密码设置”。填写名称、优先级、密码历史、复杂性、最小及最大密码期限、锁定阈值和锁定时间等字段，再在“直接应用于”（Directly Applies To）中指定用户或全局安全组。

![Creating a new PSO with the Active Directory Administrative Center](./image/12.%20Fine-Grained%20Password%20Policies/httpatomoreillycomsourceoreillyimages1663475.webp)

图 12-2. 使用 ADAC 创建新的 PSO

#### 使用 PowerShell 创建 PSO

下面使用表 12-2 中的历史教学示例值，通过 ActiveDirectory PowerShell 模块创建 PSO。请注意，这些值用于演示参数与对象之间的对应关系，不代表当前生产环境的安全基线。

~~~powershell
PS C:\> Import-Module ActiveDirectory

PS C:\> $policyParams = @{
    Name                            = "Presidential Policy"
    Precedence                      = 11
    ComplexityEnabled               = $true
    MinPasswordLength               = 8
    PasswordHistoryCount            = 10
    MinPasswordAge                  = (New-TimeSpan -Days 1)
    MaxPasswordAge                  = (New-TimeSpan -Days 90)
    LockoutThreshold                = 15
    LockoutDuration                 = (New-TimeSpan -Minutes 30)
    LockoutObservationWindow        = (New-TimeSpan -Minutes 30)
    ReversibleEncryptionEnabled     = $false
    ProtectedFromAccidentalDeletion = $true
}

PS C:\> New-ADFineGrainedPasswordPolicy @policyParams
~~~

创建 PSO 时，`Name` 和 `Precedence` 是必需参数。`New-ADFineGrainedPasswordPolicy` 与 `Set-ADFineGrainedPasswordPolicy` 都会检查优先级值是否已被其他 PSO 使用；如果已占用，cmdlet 会返回终止错误。这与协议定义的同值排序规则并不矛盾：PowerShell cmdlet 主动避免重复值，而协议仍为通过其他工具或 LDAP 操作写入的同优先级对象提供基于 `objectGUID` 的确定性排序。日常管理中应尽量为每个 PSO 分配唯一的优先级值。参见 [New-ADFineGrainedPasswordPolicy](https://learn.microsoft.com/en-us/powershell/module/activedirectory/new-adfinegrainedpasswordpolicy) 和 [Set-ADFineGrainedPasswordPolicy](https://learn.microsoft.com/en-us/powershell/module/activedirectory/set-adfinegrainedpasswordpolicy)。

创建 PSO 只完成对象定义，还没有指定它适用于哪些用户或组。下一节会介绍如何通过 ADAC 或 PowerShell 管理关联关系。

### 12.4. 管理密码设置对象

ADAC 提供管理 PSO 的图形界面，可用于配置密码和账户锁定设置、关联用户与全局安全组，以及查看指定用户最终生效的策略。对于批量管理和自动化场景，可以使用 Active Directory PowerShell 模块提供的相应 cmdlet。

#### 规划 PSO 的应用范围

可以采用三种方式组织 PSO 的关联关系：为每种策略建立专用的全局安全组，再管理组成员；直接将策略关联到用户或已有全局安全组；或者以组为主要管理方式，同时对个别用户设置例外。应根据组织的管理流程选择适合的方式。

##### 将 PSO 应用于组

在规模较大的组织中，按组应用 PSO 通常更容易维护。可以为每个 PSO 创建一个专用的全局安全组，并把需要采用该策略的用户加入组中。虽然也可以复用已有的全局安全组，但将密码策略组与资源授权组分开，有助于避免调整资源权限时意外改变用户的密码策略。

通过组应用 FGPP 时，应使用**该域中的全局安全组**（Global Security Group），而不是域本地组或通用组。PSO 是域级对象，最终只为其所属域中的用户计算有效策略；全局组只能包含本域用户，因此用于关联该域用户的 PSO。即使目录工具允许写入其他类型组的链接，也不意味着这些组会被纳入最终 PSO 的有效计算。

如果一个用户通过多个全局安全组关联到不同 PSO，且不存在直接应用于该用户的 PSO，则在组关联的候选集合中选择优先级数值最小的策略。同优先级时按对象 GUID 进行确定性比较。

##### 将 PSO 应用于用户

对于规模较小的组织或具有自动化管理流程的环境，可以将 PSO 直接关联到用户对象，但这类关联应由具备相应目录权限的管理员或管理系统维护。如果存在多个直接关联的 PSO，仍按优先级和 GUID 规则决定最终策略。由于直接关联会覆盖通过组获得的策略，通常应将其限制在确有需要的例外场景，避免逐个用户管理造成复杂度上升。

##### 混合组应用和用户应用

混合方式可以将标准密码策略关联到专用全局安全组，再通过直接关联 PSO 处理少量特殊用户。即使通过组关联的 PSO 具有更小的 Precedence 值，只要存在适用的直接关联 PSO，仍然先从直接关联的候选集合中选择最终策略。这里讨论的是密码设置对象，不是组策略对象（GPO）。

#### 管理 PSO 的关联关系

可以通过 ADAC 或 PowerShell 管理 PSO 与用户或组之间的关联。这些工具最终都会维护 PSO 对象上的 `msDS-PSOAppliesTo` 正向链接属性；目标用户或组上的 `msDS-PSOApplied` 是由目录服务维护的反向链接属性，属于系统属性，不应直接编辑。关联关系应通过 PSO 上的正向链接进行增删。参见 [Microsoft：msDS-PSOAppliesTo](https://learn.microsoft.com/en-us/windows/win32/adschema/a-msds-psoappliesto) 和 [Microsoft：msDS-PSOApplied](https://learn.microsoft.com/en-us/windows/win32/adschema/a-msds-psoapplied)。

##### 使用 ADAC 应用 PSO

ADAC 允许从多个位置应用 PSO，包括用户、组以及 PSO 本身的属性。以下示例将之前创建的 PSO 应用到名为“Presidential Policy PSO Group”的全局安全组。打开该组的属性，在左侧选择“Password Settings”，然后在“Directly Associated Password Settings”下单击“Assign”，并选择 *Presidential Policy*。

![Assigning a PSO to a global group](./image/12.%20Fine-Grained%20Password%20Policies/httpatomoreillycomsourceoreillyimages1663476.webp)

图 12-3. 将 PSO 分配给全局组

若要从 PSO 的属性应用设置，或查看该 PSO 直接应用到的所有用户和组，可以使用“Directly Applies To”部分添加相应对象。

##### 使用 PowerShell 应用和移除 PSO

使用 `Add-ADFineGrainedPasswordPolicySubject` 将 PSO 关联到用户或全局安全组：

~~~powershell
PS C:\> Add-ADFineGrainedPasswordPolicySubject -Identity "Presidential Policy" -Subjects "Presidential Policy PSO Group"
~~~

可以使用以下命令检查某个 PSO 当前关联的用户和组：

~~~powershell
PS C:\> Get-ADFineGrainedPasswordPolicySubject -Identity "Presidential Policy"
~~~

如果需要取消某个关联，使用 `Remove-ADFineGrainedPasswordPolicySubject`：

~~~powershell
PS C:\> Remove-ADFineGrainedPasswordPolicySubject -Identity "Presidential Policy" -Subjects "Presidential Policy PSO Group"
~~~

以上操作只改变 PSO 的适用对象，不会删除 PSO 本身。修改组成员关系也可能改变成员用户的 Resultant PSO，因此在变更后应检查受影响用户的有效策略。

##### 使用 ADSI Edit 应用 PSO

在 ADSI Edit 中，通过默认命名上下文（Default Naming Context）→ `DC=domain,DC=com` → `CN=System` → `CN=Password Settings Container`，打开要应用的 PSO。如果在属性列表中看不到 `msDS-PSOAppliesTo`，请单击“Filter”，并取消选中“Show only attributes that have values”。

编辑 `msDS-PSOAppliesTo` 时，会出现类似图 12-4 所示的链接值编辑器。可以手动输入可分辨名称（DN），也可以使用对象搜索对话框选择用户或组。修改完成后，单击“OK”应用更改。

![ADSI Edit linked value editor](./image/12.%20Fine-Grained%20Password%20Policies/httpatomoreillycomsourceoreillyimages1663477.webp)

图 12-4. ADSI Edit 链接值编辑器

也可以在 ADUC 中启用“查看 → 高级功能”，导航到域下的 System → Password Settings Container，再打开 PSO 的属性编辑器修改 `msDS-PSOAppliesTo`。ADSI Edit 和 ADUC 属性编辑器属于较底层的管理方式，操作前应确认目标 DN、链接值和所需权限。

#### 查看有效 PSO

查看特定用户的有效 PSO，最直接的方法是使用 ADAC 的“查看结果密码设置”（View Resultant Password Settings）功能，或使用 `Get-ADUserResultantPasswordPolicy` cmdlet。

在 ADAC 中找到目标用户，在“任务”窗格中选择“查看结果密码设置”，即可查看最终适用的 PSO。如果不存在适用 PSO，应检查域当前有效的默认密码与锁定策略，而不是仅依据名为 Default Domain Policy 的 GPO 推断其配置值。

![Error message when a user does not have an FGPP applied](./image/12.%20Fine-Grained%20Password%20Policies/httpatomoreillycomsourceoreillyimages1663478.webp)

图 12-5. 用户未应用 FGPP 时的错误消息

使用 PowerShell 查看用户的 Resultant PSO：

~~~powershell
PS C:\> Get-ADUserResultantPasswordPolicy -Identity "bdesmond"
~~~

查看某个 PSO 的全部关联对象：

~~~powershell
PS C:\> Get-ADFineGrainedPasswordPolicySubject -Identity "Presidential Policy"
~~~

也可以查询 PSO 对象本身及其配置：

~~~powershell
PS C:\> Get-ADFineGrainedPasswordPolicy -Identity "Presidential Policy" | Format-List *
~~~

`Get-ADUserResultantPasswordPolicy` 返回的是域控制器根据用户的直接关联、组关联、优先级和对象 GUID 计算出的有效策略。它比只检查某个组的 `msDS-PSOApplied` 更可靠，因为用户可能通过多个组关联 PSO，也可能存在直接应用于用户的例外策略。

参考：[Microsoft：Configure Fine-Grained Password Policies](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/fine-grained-password-policies)、[New-ADFineGrainedPasswordPolicy](https://learn.microsoft.com/en-us/powershell/module/activedirectory/new-adfinegrainedpasswordpolicy)、[Get-ADUserResultantPasswordPolicy](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy)。


#### 补充原理：密码期限、账户锁定及认证状态

密码策略描述 AD DS 在特定条件下应如何处理密码和账户锁定；账户属性则记录相关的配置和运行状态。判断一次新的域身份验证能否成功，不能只看用户输入的密码，还要结合该用户最终适用的密码策略、账户属性、身份验证协议，以及实际处理请求的域控制器（DC）。

| 属性 | 含义 |
| --- | --- |
| `pwdLastSet` | 最近一次设置密码的时间；对于未设置密码永不过期等排除标志的普通用户账户，值为 `0` 表示用户必须在下次登录时更改密码 |
| `msDS-UserPasswordExpiryTimeComputed` | DC 构造的密码过期时间；值为 `0` 表示必须更改密码，`0x7FFFFFFFFFFFFFFF` 表示在适用规则下不会过期 |
| `userAccountControl` | 持久保存的账户配置标志，例如账户禁用、账户类型和密码永不过期 |
| `msDS-User-Account-Control-Computed` | DC 构造的状态标志，例如 `UF_LOCKOUT` 和 `UF_PASSWORD_EXPIRED`；这些计算位不会作为普通配置位持久保存 |
| `badPwdCount` | 当前 DC 记录的错误密码尝试计数；不复制到其他 DC |
| `badPasswordTime` | 当前 DC 记录的最近一次错误密码时间；不复制到其他 DC |
| `lockoutTime` | 账户锁定时记录的时间；属性更新会触发紧急复制，但当前是否仍处于锁定状态还要结合有效锁定持续时间判断 |
| `accountExpires` | 账户到期时间；与密码到期时间是不同的条件 |

这些属性中的时间戳通常以 64 位 FILETIME 表示；PSO 中的密码期限、锁定持续时间和观察窗口则以相对时间间隔表示。管理工具通常会将它们转换为日期或易读的 TimeSpan。不能将所有字段中的 `0` 视为相同含义，也不能把相对时间间隔当成 Unix 时间戳。

`msDS-UserPasswordExpiryTimeComputed` 是由 DC 构造的属性。协议按规定顺序检查账户状态：

1. 如果 `userAccountControl` 包含以下任一标志：`ADS_UF_SMARTCARD_REQUIRED`、`ADS_UF_DONT_EXPIRE_PASSWD`、`ADS_UF_WORKSTATION_TRUST_ACCOUNT`、`ADS_UF_SERVER_TRUST_ACCOUNT` 或 `ADS_UF_INTERDOMAIN_TRUST_ACCOUNT`，属性返回 `0x7FFFFFFFFFFFFFFF`，表示密码在该计算规则下不会过期。
2. 如果前一条件不成立，而 `pwdLastSet` 未设置或为 `0`，属性返回 `0`，表示密码必须在下次登录时设置或更改。
3. 如果前两项均不适用，而有效最大密码期限表示永不过期，属性返回 `0x7FFFFFFFFFFFFFFF`。
4. 其他情况下，DC 将 `pwdLastSet` 与有效最大密码期限相加，得到密码过期时间。

这些判断具有先后顺序。例如，若账户同时设置了密码永不过期标志和 `pwdLastSet=0`，第一项规则优先，返回的是 `0x7FFFFFFFFFFFFFFF`，而不是 `0`。因此，不能只根据密码上次设置时间推断密码何时过期，还要考虑最终适用的 PSO 或域默认策略、账户标志以及协议规定的判断顺序。参见 [MS-ADTS：msDS-UserPasswordExpiryTimeComputed](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f9e9b7e2-c7ac-4db6-ba38-71d9696981e9)。

`msDS-User-Account-Control-Computed` 同样是构造属性。其中的 `UF_LOCKOUT` 和 `UF_PASSWORD_EXPIRED` 等状态位由 DC 根据账户属性、有效策略和当前时间计算得出。例如，`UF_LOCKOUT` 并不是简单地检查 `lockoutTime` 是否非零，而是还要考虑有效锁定持续时间是否已经结束；`UF_PASSWORD_EXPIRED` 则需要结合 `pwdLastSet`、有效最大密码期限和相关账户标志判断。

账户锁定策略由三个相互关联的参数组成：`msDS-LockoutThreshold` 决定达到多少次失败登录后触发锁定；`msDS-LockoutObservationWindow` 决定失败计数的观察窗口；`msDS-LockoutDuration` 决定账户被锁定后保持锁定的时间。阈值为 `0` 时，不会按该策略触发账户锁定；锁定持续时间为 `0` 时，账户一旦锁定，就不会按计时自动解除，通常需要管理员手动解锁。当锁定阈值大于零时，锁定持续时间必须大于或等于失败计数观察窗口。观察窗口和锁定持续时间解决的是不同问题，不能混为一谈。

`badPwdCount` 和 `badPasswordTime` 是非复制属性，由各 DC 分别维护。`badPwdCount` 为 `0` 时表示该 DC 上的计数值未知，不能简单理解为“没有发生过错误密码尝试”；`badPasswordTime` 为 `0` 时也表示最近一次错误密码时间未知。若要统计域内记录的错误密码尝试次数，应查询域中每台 DC 并汇总各自的 `badPwdCount`；若要确定最近一次错误密码时间，则应逐台查询并取最大的 `badPasswordTime`。这些属性不会在 DC 之间复制，因此逐台查询得到的是一个随时间变化的观测结果，而不是同一时刻生成的全域原子快照；当某台 DC 返回 `0` 时，统计结果还可能不完整。

用户成功登录某台 DC 后，该 DC 维护的 `badPwdCount` 会重置。若非 PDC 的 DC 因成功登录而将本地计数从非零重置为零，它必须尽力向 PDC Emulator 发送 `ResetBadPwdCount` 请求；如果无法联系 PDC 或请求失败，该错误会被忽略。这是尽力而为的状态通知，并不意味着各 DC 的本地计数会实时同步。排查账户锁定时，应结合各 DC 的本地计数、最近失败时间、PDC Emulator 状态及安全事件进行分析，不能只依赖某一台 DC 的返回值。`lockoutTime` 是可复制的账户状态属性，其更新属于 AD DS 的紧急复制范围。

PDC Emulator 负责域内的账户锁定处理，并参与跨 DC 的密码验证协调。其他 DC 上发生的密码更改会优先复制到 PDC Emulator。当某台 DC 因输入密码不匹配而收到认证失败时，会将认证请求转发给 PDC Emulator，以便使用最新密码再次验证；如果 PDC Emulator 仍判定密码无效，该 DC 才会向客户端返回错误密码结果。这样可以避免用户刚修改密码后，因其他 DC 尚未收到密码更新而持续遭遇认证失败。

需要区分紧急复制的范围：`lockoutTime` 更新会在 PDC Emulator 所在站点内触发紧急复制，使同站点的相关 DC 不必等待常规站点内变更通知延迟。它并不意味着整个林中的所有 DC 都会立即收到更新；跨站点传播仍取决于站点间拓扑、站点链接计划与复制间隔，以及网络和复制状态。远程站点的 DC 因而可能在一段时间内仍保留较旧的账户状态。与此同时，`badPwdCount` 和 `badPasswordTime` 仍由各 DC 分别维护，不会随目录复制传播。

由于锁定持续时间可能已经结束，`lockoutTime` 非零也不一定表示账户此刻仍处于锁定状态；应结合有效锁定状态、相关 DC 的认证记录和复制状态进行判断。

密码过期、账户到期、账户被禁用和账户被锁定是彼此独立的状态。即使用户提供了正确密码，也可能因为其中某项限制或其他身份验证条件而无法完成新的认证。还应区分“新认证失败”和“现有会话被终止”：Windows 登录会话、访问令牌、服务安全上下文、Kerberos 票据和应用连接都有各自的生命周期。密码修改、账户禁用或账户锁定不会自动重写所有已签发的令牌和票据，也不保证立即断开每一个已经建立的连接。需要立即撤销访问时，应针对实际资源和协议执行相应的会话终止、票据失效或凭据轮换措施，而不能只依赖账户状态变化。

参考：[Microsoft：User Security Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/security-properties)、[MS-ADTS：msDS-User-Account-Control-Computed](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b80798ae-1f8c-4d30-9d80-a1f3281e96e2)、[MS-ADTS：msDS-UserPasswordExpiryTimeComputed](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f9e9b7e2-c7ac-4db6-ba38-71d9696981e9)、[MS-ADTS：Urgent Replication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/2613d001-9c92-4190-8493-70748d33c2c0)、[Microsoft：PDC Emulator FSMO Role](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles)、[Microsoft：Account lockout duration](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/account-lockout-duration)。
### 12.5. 委派 PSO 的管理权限

规划 FGPP 时，需要明确由哪个团队或系统负责创建、配置和关联 PSO。常见的责任主体包括 Active Directory 管理团队、信息安全团队，以及负责账户预配的身份管理系统。

如果由 Active Directory 团队全权管理 PSO，通常无需额外委派相关权限。如果由其他团队或自动化系统承担部分管理职责，应先区分需要操作的目录对象和属性。PSO 的创建、策略参数修改、适用对象关联，以及应用组的成员维护，是四项不同的权限任务：

| 操作 | 授权对象 | 应委派的权限范围 |
| --- | --- | --- |
| 创建 PSO | `CN=Password Settings Container,CN=System` | 对 `msDS-PasswordSettings` 子对象授予 `Create Child` 权限 |
| 修改现有 PSO 的策略 | 目标 PSO 对象 | 仅对需要维护的密码与锁定策略属性授予 `Write Property` |
| 将 PSO 关联到用户或组 | 目标 PSO 对象 | 对 `msDS-PSOAppliesTo` 授予 `Write Property` |
| 通过组成员关系分配策略 | 指定的全局安全组 | 对该组的 `member` 属性授予必要的成员维护权限 |

`msDS-PSOApplied` 是系统维护的反向链接，不是委派人员应直接写入的属性。直接将 PSO 关联到用户时，写入点仍是 PSO 的 `msDS-PSOAppliesTo`，不需要因此授予对用户对象的通用写入权限。常见的委派方式包括：

- **仅委派 PSO 应用组的成员管理权限**

  在这种模式下，所有 PSO 都通过全局安全组关联用户，不为个别用户设置直接关联。信息安全团队只负责管理这些 PSO 应用组的成员身份；如果需要创建新的 PSO 或修改现有 PSO 的设置，则必须联系 Active Directory 团队。这种方式形成职责分离和相互制衡，有助于控制 PSO 数量及策略内容的变更。

- **委派修改现有 PSO 和管理 PSO 应用组成员身份的权限**

  在这种模式下，信息安全团队可以修改现有 PSO 的设置，并管理 PSO 应用组的成员身份，从而控制策略内容及其适用范围。如果需要将 PSO 直接关联到个别用户，委派权限时还应明确包含在相应 PSO 对象上维护 `msDS-PSOAppliesTo` 属性的权限。该操作不要求授予对用户对象的通用管理权限。创建新 PSO 的权限仍由 Active Directory 团队保留，因此可以继续控制 PSO 数量的增长。

- **委派创建和修改 PSO，以及管理 PSO 应用组成员身份的权限**

  这种模式进一步将创建和修改 PSO 的权限交给信息安全团队。如果组织需要频繁调整策略或创建新的 PSO，这种方式可以减少跨团队协调成本。但它也削弱了对 PSO 数量和策略内容的集中制衡，因此必须建立明确的命名、优先级、适用范围和变更审查规则，避免 PSO 无序增长。

如果使用身份管理系统（Identity Management System）或预配工具（Provisioning Tool）管理 PSO，应向该工具运行所用的服务账户授予维护关联关系所需的权限。具体而言，可以按实际流程授予其修改 PSO 的 `msDS-PSOAppliesTo` 属性，和/或管理相应全局安全组成员身份的权限。应遵循最小权限原则，只委派自动化流程实际需要的对象和属性权限，不要因此授予不必要的域管理权限。

> **注意**：有关 Active Directory 权限和委派的详细信息，请参阅《Active Directory》第 4 卷第 16 章。
### 12.6. 小结

细粒度密码策略（Fine-Grained Password Policies，FGPP）允许管理员通过密码设置对象（Password Settings Object，PSO），在同一个域内为不同用户群体设置不同的密码和账户锁定策略。PSO 可以直接关联到用户，也可以关联到全局安全组。当多个 PSO 可能适用于同一用户时，域控制器会先根据直接关联或组关联确定候选集合，再按优先级和 `objectGUID` 选择唯一的有效 PSO；不同 PSO 的设置不会逐项合并。如果没有适用的 PSO，则使用域默认密码和账户锁定策略。

可以通过 Active Directory 管理中心（ADAC）或 Active Directory PowerShell 模块创建和管理 PSO，并使用 `Get-ADUserResultantPasswordPolicy` 查询用户最终适用的策略。规划 FGPP 时，还应明确 PSO 的管理责任、关联关系和权限委派边界，避免不必要地增加 PSO 数量或授予过宽的目录权限。

---

## 第 13 章 设计 Active Directory 的逻辑结构

本章讨论 Active Directory 域服务（AD DS）的逻辑结构规划，包括林（Forest）、域树（Tree）、域（Domain）和组织单位（Organizational Unit，OU）。林是 AD DS 的最高层逻辑容器，也是目录服务的安全边界；同一林中的域共享架构、配置和林内信任基础设施。域承载独立的域命名上下文，是目录分区、复制、账户策略和管理的重要边界。域树由 DNS 名称空间连续的一个或多个域组成；OU 则用于在单个域内组织对象、应用组策略和委派管理权限。OU 不是独立的复制分区，也不能替代林级安全隔离。

Windows 2000 初期的 AD 部署往往包含大量域，但随着目录服务和网络基础设施的发展，许多原本需要通过多个域实现的需求，已经可以通过 OU、组策略和管理委派来满足。本章将介绍如何规划域命名空间，并在各域内组织 OU、用户、计算机和组。

对于同一个组织，通常存在多种可行的林设计。不同工程师可能依据不同的业务要求提出各有优势的方案。应记录这些设计及其取舍，再结合长期运营需求选择适合的结构。一般而言，在没有额外技术或隔离需求时，应优先考虑简单的设计，例如单林、单树、单域。本章给出的设计示例仅展示可行方案之一，并不意味着其他方案无法满足相同需求。

在开始 AD 设计时，你必须了解若干限制。我们会在后续内容中结合上下文逐一介绍这些限制，但下面是一些重要限制：

- AD DS 的主要安全边界是林，而不是域或 OU。域管理员对其域拥有很高的管理权限，但同一林中的域共享架构、配置和可传递信任基础设施；如果攻击者控制了某个域的可写 DC，或取得了能够影响林级对象和服务的权限，就可能进一步危及林内其他域。因此，不能把子域视为彼此独立、互不信任的安全隔离区。若不同团队必须分别控制目录服务基础设施，应评估独立林，而不是仅增加域。
- 林根域是林的基础，不能在保留该林其他域的情况下将其作为普通域删除。
- 一台 DC 只承载其所属域的完整域命名上下文，不会同时承载其他域的完整域分区。全局编录（Global Catalog，GC）可以保存林中其他域对象的部分属性，但这不是其他域的完整可写副本。假设美国的林根域下有三个分别对应业务部门的子域，而东欧或拉丁美洲某办事处的员工分别属于这三个域。如果需要在当地为三个域分别提供 DC，就必须部署三个 DC 实例；这些实例可以是运行在同一物理主机上的虚拟机，并不一定需要三台独立物理服务器，但每个 DC 实例仍需分别更新、管理和监控。
- GPO 的数量、配置内容及处理方式都会影响启动与登录性能。GPO 可链接到站点、域和 OU。若十层 OU 的每一层都链接了适用的 GPO，处理工作可能多于仅有五层的结构；但若两个结构都只有两层链接了 GPO，则不能仅凭 OU 深度推断实际处理开销。

### 13.1. 设计的复杂性

Active Directory（AD）是一项复杂的目录服务，其逻辑结构设计需要同时考虑组织管理、网络拓扑、复制和安全边界。先看图 13-1：它展示了一家名为 PetroCorp 的虚构跨国公司的网络环境。




![The sites and servers of a hypothetical company called PetroCorp](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663479.webp)


图 13-1. 名为 PetroCorp 的假设公司的站点和服务器

图中展示了多个通过广域网（Wide Area Network，WAN）连接的站点，以及 *othercorp.com*、*petrocorp.com* 等域。每个方框代表一台域控制器（Domain Controller，DC）。同一域中的 DC 需要在它们之间复制该域的目录分区，因此，某些 WAN 链路会承载跨站点的目录复制流量。例如，*petrocorp.com* 在多个主要站点部署了 DC，该域的目录数据也需要在这些 DC 之间复制。

现在来看图 13-2，它展示了一个更为复杂的层次结构。




![A complex domain tree showing GPOs](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663480.webp)


图 13-2. 展示 GPO 的复杂域树

图 13-2 展示了域内 OU 的层次结构，以及链接到不同 OU 的组策略对象（Group Policy Object，GPO，图中以梯形表示）。用户和计算机对象放置在不同的 OU 中，使不同的 GPO 可以作用于相应范围。接下来的设计原则和流程，将帮助你根据组织自身的管理需求规划类似的结构。

### 13.2. 从何处着手

开始设计前，应先收集组织、网络和现有目录环境的信息。至少需要准备：

- **组织结构图**：了解业务部门、汇报关系和主要管理职责。
- **地理分布图**：标明组织覆盖的大洲、国家、州、县或其他业务区域，以及实际设有办公地点的位置。
- **网络拓扑图**：标明各站点之间的连接方式、带宽、延迟和链路冗余情况。
- **现有目录及应用清单**：列出需要与 AD DS 集成的系统，包括现有 X.500 或 LDAP 目录、身份管理平台和关键业务应用，并记录它们对目录查询、身份验证和命名空间的要求。

收集完这些信息后，你就可以着手规划设计了。

### 13.3. 设计过程概述

命名空间设计过程分两个阶段进行：

- **设计域命名空间**

  第一阶段处理命名空间设计本身。这意味着要计算所需的域数量，设计林( Forest )和树结构( Tree Structure )，并定义工作站、服务器以及整个网络的命名方案。

- **设计域的内部结构**

  第二阶段针对前面确定的每个域，设计其 OU 层次、用户和组的组织方式，以及计算机对象的放置方式。业务模型可以作为理解对象归属和管理职责的输入，但 OU 结构不应机械地复制组织架构图。应先确定管理委派范围，再根据 GPO 的应用范围和对象生命周期完善 OU 设计。相关的组策略设计将在第 15 章介绍。

> **注意**：设计完成后，你可以在实验室环境中搭建一个测试林( Test Forest )来实施设计。这将使你能够更好地感受设计的实际运行效果，以及是否有任何遗漏之处。测试环境的重要性无论如何强调都不为过。

在制定生产林( Production Forest )的预算时，也要将测试环境所需的时间、资金和资源纳入其中。这种前期投入无疑会持续为你避免大量后期错误和不确定性。

### 13.4 域命名空间设计

第一阶段是规划林、域及域树的组成。可以先根据业务与技术要求确定所需的域，再将这些域组织到一个或多个命名空间中。在开始具体设计之前，首先明确域命名空间的设计目标。

#### 目标

域命名空间（Domain Namespace）的设计主要有两个目标：

- 使 AD 的逻辑结构符合组织的业务和管理需求。
- 在满足技术需求的前提下，利用灵活的 OU 层次结构和管理委派，尽可能减少额外域。

##### 体现业务结构

设计 AD 时，不仅要考虑业务组织结构，还要考虑 IT 基础设施实际采用的管理模式。常见的管理模式包括以下几种：

- **集中管理( Centralized Administration )**

  在此模型中，整个 IT 基础架构由一个团队集中管理。

- **分散管理（Decentralized Administration）**

  IT 基础设施由各地点、部门或业务单位分别管理。如果这些团队需要共享同一个林，就必须明确林级服务管理、域管理和 OU 数据管理之间的职责边界，并建立统一的变更与安全标准。若各团队要求独立控制目录服务基础设施，或无法接受共同的林级管理机制，则应评估独立林，而不是仅通过增加域来解决。

- **混合集中与分散管理（Hybrid Centralized/Decentralized Administration）**

  大型组织常采用混合模式：中央团队负责 DC、架构、配置命名上下文和林级安全管理；各业务部门的 IT 人员则在授权范围内管理 OU 中的用户、计算机和组等对象。

- **外包管理（Outsourced Administration）**

  在此模型中，组织将部分 IT 运维或目录管理工作交由第三方承担。外包范围应通过合同、权限模型和服务等级协议明确界定。即使外包商参与架构设计或日常管理，组织仍需保留对目录服务风险、权限授予和变更审批的治理责任。

Windows 2000 引入 AD 时，不少企业为了迁移原有的 Windows NT 4.0 域结构而部署多个域。空根域（Empty Root Domain）和区域域（Regional Domain）等早期设计模式在特定场景下仍然可行，但它们不是所有新部署都必须采用的结构。专用林根域可以在林服务管理员与区域域服务管理员之间形成一定的运营隔离，并提供中立的命名空间；代价是额外增加一个域及其域控制器、监控和维护工作。对于新部署，应比较这一收益与额外运营成本；对于现有多域环境，也不应盲目合并域，而应比较重构成本与预期收益。

仅为了分开不同部门的日常对象管理职责，通常没有必要增加域。域不能提供与独立林等价的服务管理员隔离；OU 配合精确的委派权限，已经能够满足许多账户和资源对象的管理需求。如果需求涉及独立控制目录服务基础设施、林级配置或服务管理员权限，则应评估林级隔离，而不是仅创建新的域。

大型组织可能频繁调整部门及业务结构。规划目录结构时应考虑其长期稳定性，避免每次组织重组都需要进行代价高昂的域级迁移。基于地理位置、稳定的服务职责或管理支持模式进行设计，往往更容易适应业务变化。

#### 步骤 1：确定域( Domain )的数量

可以从单域方案开始，假设组织的对象都位于同一域内。此时不必立即确定域名，先确定它将作为基础设计中的主域。

随后检查是否存在必须增加域的技术要求。对象数量较多或需要委派账户管理，通常不足以单独构成新增域的理由。原书着重讨论以下两个方面：

- 需要隔离复制( replication )
- 需要采用不同的 Kerberos 域策略( Kerberos Domain Policies )

如果某个区域确实存在上述需求，应将新增域列为候选方案，并进一步评估其收益、运营成本以及是否有其他设计能够满足需求。不要仅凭某一项表面条件就自动增加域；应以实际复制量、链路容量、策略差异和管理要求为依据。

> **警告**：向设计中添加域( Domain )有充分理由，但不添加域也有充分理由。你应当将这些理由与前面列出的要求进行权衡，以确定哪些最为重要。

不部署额外域的一些原因包括：

- **林( Forest )复杂性**

  每个域都需要更多域控制器( Domain Controller ,DC)、更多策略管理以及额外成本。

- **应用程序兼容性**

  部分应用程序会将 LDAP 搜索基准 DN 固定为单个域，或假设目录中只有一套简单的命名层次结构。多域环境可能需要额外配置 LDAP 搜索范围、跨域引用、全局编录查询和身份映射。不能笼统地认为 Unix 或 Java 应用程序都不支持多域；应针对实际使用的应用程序和版本进行测试。



##### 隔离复制

复制需求可能影响域结构的选择，下一章将详细介绍相关规划。部分跨国组织会根据主要 WAN 网络区域部署 Americas、AsiaPacific、Europe 或 EMEA 等区域域。EMEA 是 Europe, Middle East, and Africa 的缩写，意为欧洲、中东和非洲。将对象放在不同的域命名上下文中，可以限制需要复制到远程 DC 的完整域数据范围。

不过，划分域并不会消除林范围的复制。架构和配置命名上下文仍需在林内复制；GC 也会保存其他域对象的部分属性。GC 并不保存其他域的完整对象属性或完整可写域分区，因此不能把“需要部署 GC”理解为“仍需复制其他域的全部数据”。是否值得采用区域域，应结合域分区的实际数据量、GC 的部分属性集、WAN 带宽、复制延迟和运维成本进行评估。

自 Windows 2000 以来，AD 复制机制和企业 WAN 网络均已发展。评估区域域设计时，应以实际对象变更量、链路容量和可接受的同步延迟为依据。

##### 域级策略要求

第 11 章和第 15 章将分别介绍组策略的机制与设计方法。GPO 用于定义适用于用户和计算机的配置，并可链接到站点、域或 OU。例如，可以为 Finance OU 链接包含特定桌面配置或应用程序设置的 GPO。实际应用范围还需要考虑用户与计算机配置、继承、安全筛选等条件。

设计域时，需要区分真正的域级账户策略与可以通过 GPO 定向到特定计算机或用户范围的安全策略。原书列举了以下需要评估的策略类别，但它们并非都必须在整个域范围内统一应用：

- **Kerberos 策略（Kerberos Policy）**：属于域级账户策略，由域控制器对域账户统一执行。不能像普通 GPO 设置那样，仅通过链接到某个 OU 为其中的域账户配置另一套 Kerberos 票据策略。如果业务确实要求不同域采用不同的域级 Kerberos 策略，就需要将这一要求纳入域设计评估。
- **加密文件系统（Encrypting File System，EFS）恢复策略**：通过 EFS 组策略扩展配置，属于计算机策略。可以将相应 GPO 链接到站点、域或 OU，并根据计算机范围进行筛选，不应将它误认为只能在域根统一配置的域级账户策略。
- **公钥与证书策略（Public Key Policies）**：证书存储、受信任根、证书路径验证和自动注册等配置可以通过 GPO 分发到相应的站点、域或 OU。设计时应同时考虑证书颁发机构（CA）、证书模板、信任链、密钥保护及更新流程。

因此，如果某个部门或地理区域需要不同的 EFS 恢复代理或证书配置，应先评估 GPO 的链接范围、安全筛选和 PKI 设计。只有当需求涉及无法通过 GPO、细粒度密码策略或其他身份验证控制满足的域级策略差异时，才应考虑增加域。参见 [Microsoft Learn：Account Policies](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/account-policies)、[MS-GPEF：EFS Group Policy Extension Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpef/07431794-db1c-42f5-b198-77a9e603d86c) 和 [Distribute certificates to Windows devices by using Group Policy](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/distribute-certificates-group-policy)。

> **注意**：Windows Server 2008 域功能级别引入了细粒度密码策略（Fine-Grained Password Policy，FGPP），使同一域中不同用户或全局安全组可以应用不同的密码及账户锁定策略。FGPP 不会为用户提供独立的 Kerberos 域策略。详情参见第 12 章。

##### 最后说明

新增域意味着需要维护独立的域命名上下文及其域控制器，因而会增加长期运营成本。完成初步域列表后，应再次检查每个额外域是否具有明确且持续存在的需求。



> **警告**：为了保证域服务可用性，通常应为每个域部署至少两台 DC，并同时建立受支持的备份及恢复方案。多台 DC 能降低单台服务器故障导致域服务不可用的风险，但不能替代备份。

减少不必要的域及其域控制器，有助于降低 AD 的总拥有成本（Total Cost of Ownership，TCO）。因此，除非有明确的技术要求，新建林通常可以从单域模型开始。



#### 第 2 步：设计并命名树结构

现在你已经列出了各个域，接下来需要考虑将它们放入什么样的层次结构中。最简单的方法是先从一个域开始，也就是将成为林根域的那个域。

##### 选择林根域

林根域有两种常见的部署方式。第一种是专用林根域（通常称为空根域，Empty Root Domain），仅保留必要的目录服务基础设施和林服务管理员账户，而将普通业务账户放在其他域。许多较早部署 AD 的大型组织使用过这一设计。

> **注意**：专用林根域并不构成独立的安全边界。它的价值在于运营层面的职责划分：林级服务管理员账户集中放在根域，区域域管理员不能仅通过常规管理工具将自己加入林级服务管理员组；同时，根域不代表某个地区，可以减少区域组织调整对林根域命名的影响。但专用根域仍然属于同一林，林级服务管理员仍能管理整个林。部署专用根域还会增加域控制器、监控和维护成本。参见 [Microsoft Learn：Selecting the Forest Root Domain](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/selecting-the-forest-root-domain)。

第二种方式是将一个长期稳定的业务域直接作为林根域。林根域是创建林时部署的第一个域，在林的整个生命周期中都承担基础作用；不能在保留同一林其他域的情况下，将其像普通子域一样单独删除。对于单域林，唯一的域自然就是林根域；对于多域林，则需要同时考虑命名空间、组织变化和长期管理职责。

对于多数没有特殊隔离需求的新部署，单域林通常不需要额外创建专用空根域。只有在确实需要林级管理职责分离或中立命名空间时，才值得承担专用根域带来的额外运营成本。

##### 设计命名空间命名方案

由于每个域都有一个域名系统( Domain Name System ,DNS)名称来标识自己，你需要考虑将选择什么名称。你可以使用任何 RFC 1123 标准字符：

- A–Z
- a–z
- 0–9
- \- (短横线字符)

DNS 标签除字符集合外，还必须遵守标签格式限制：单个标签长度不能超过 63 个八位组，且不能以连字符开头或结尾。Windows DNS 管理工具可以显示国际化域名，但跨平台使用时应优先采用符合 IDNA 规则的 ASCII A-label（通常以 Punycode 表示），并确认客户端、DNS 服务器及相关应用对名称编码的处理一致。相关规范参见 [RFC 1035](https://www.rfc-editor.org/rfc/rfc1035)、[RFC 1123](https://www.rfc-editor.org/rfc/rfc1123) 和 [RFC 5890](https://www.rfc-editor.org/rfc/rfc5890)。

AD 的 DNS 命名可以使用组织已拥有的根命名空间，也可以使用该命名空间下的专用子域。例如，Coho Vines 可以将 AD 根域命名为 *cohovines.com*，也可以采用 *ad.cohovines.com*，将后者作为独立的 AD DNS 区域。

> **现代部署补充**：Microsoft 建议在 AD 命名空间中使用已注册的 DNS 名称，并避免单标签域名及未注册后缀（例如 `.local`）。`.local` 已被 RFC 6762 指定用于多播 DNS（Multicast DNS，mDNS）；在混合 Windows、macOS、移动设备和 Bonjour 环境中使用该后缀，可能造成名称解析冲突。新建域时，优先选择组织已注册域名下的专用子域，例如 `ad.example.com`。参见 [Microsoft：Selecting the Forest Root Domain](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/selecting-the-forest-root-domain) 和 [RFC 6762：Multicast DNS](https://www.rfc-editor.org/rfc/rfc6762)。

如果你选择根区域方法，并希望在根位置使用非 Windows DNS 服务器，则需要启用动态更新( dynamic updates )，或在 DNS 服务器中手动注册若干条记录，如第 8 章所述。如果你选择根区域方法，并希望在根位置使用 Windows DNS 服务器，则需要将现有条目（如果有）迁移到新的 DNS 服务器。两种方法都可以，但都需要在根位置进行配置或迁移。

侵入性更低的方案是，为 Active Directory 网络选择一个新的子区域，并基于该子区域运行网络。采用此设置时，你仍有两种选择，但它们对任何现有结构的干扰更小，也不会影响主根区域。可以说，最简单的解决方案是让网络中的两台服务器运行 Windows DNS Server，并管理此 DNS 区域。这样，你可以拥有一个不允许动态更新的根区域，以及一个允许动态更新的子域。在这种情况下，你现有的主根区域 DNS 服务器会包含针对该子区域的 DNS 委派( DNS delegation )。该子区域将委派给 Active Directory DNS 服务器。另一种方案则允许由非 Windows DNS 服务器管理该区域。

根区域方法的另一种常见扩展做法是，为 Active Directory 网络选择一个并行命名空间（parallel namespace），例如 *cohovines.net*。这样，你可以拥有独立的根级命名空间；如果 *cohovines.com* 同时也是组织的外部命名空间（external namespace），就可以减少迁移现有 DNS 条目或维护拆分 DNS（split-DNS）模型的需求。

确定林根域的 DNS 名称时应慎重考虑命名权、已有 DNS 基础设施以及应用程序兼容性。从 Windows Server 2003 开始，AD 在满足条件时支持域重命名，但这一过程可能涉及大量基础设施及应用配置调整，并非所有部署均支持。因此，应尽量在初始规划阶段确定稳定的名称；林根域不能简单通过删除并重建来更换名称。

##### 创建其他树

创建林根域后，如果其他业务部门需要保留不同的 DNS 命名空间，可以考虑在同一个林内建立额外的域树。域树中的域共享连续的 DNS 命名空间；不同树根域则使用彼此不连续的 DNS 命名空间。多个域树仍属于同一个林，共享架构、配置、全局编录和林级安全边界，因此创建新树不会提供独立林所具有的安全隔离。

如果确实需要多个域树，应为每个树根域分配有效的 DNS 名称，并在拓扑图中将它们表示为独立的根节点。一个林可以包含多个域树，但只有最初创建林的域称为林根域（Forest Root Domain）。

例如，`msn.com` 和 `microsoft.com` 可以作为同一林中的两个独立树根域，因为它们使用不同且不连续的 DNS 命名空间。与其将其中一个域强行命名为另一个域的子域（例如 `msn.microsoft.com`），这种设计可以保留各自已有的命名空间和品牌名称。不过，两个树仍共享同一林的架构、配置和信任边界；它们之间的差异主要是 DNS 命名空间，而不是安全隔离。

> **注意**：如果 Coho Vines 的财务部门需要一个单独的域，并将其命名为 `finance.cohovines.com`，那么它就是 `cohovines.com` 域树中的子域，而不是另一棵树。若要在同一林内创建独立树根域，必须使用不连续的 DNS 命名空间，例如一个组织已拥有并可管理的其他 DNS 域名。子域与另一棵树的区别在于 DNS 命名空间是否连续；二者都仍属于同一个林，均不能提供独立的林级安全边界。若真正需要独立的目录服务安全边界，应创建另一个林。

##### 创建其他林

到目前为止,我们一直在考虑将存在于同一林( Forest )中的域( Domain ),但你可能有需要两个完全独立的林的业务部门。如何判断是否属于这种情况?对此有多种常见场景。

若不同业务部门需要分别控制目录服务基础设施，并防止另一部门的服务管理员影响本部门，就应考虑使用独立的林。仅在一个林内划分不同域，并不足以建立这种隔离。法规和法律要求也可能成为采用多林设计的原因。

采用独立林的原因之一，是某个业务部门需要较高程度的组织和管理自治。例如，财务部门可能因治理要求而必须独立管理自己的目录服务，此时可以创建第二个林，并将 *finance.cohovines.com* 作为该林的林根域。这个域名虽然位于现有林 DNS 名称的子域空间中，但它属于另一个林，不会因此成为原林中的子域。

法规或法律要求也可能要求组织分别维护两套目录服务。如果某项业务未来可能被剥离或出售，将其放在独立林中，通常更容易明确账户、权限、目录对象和服务管理的分离范围。

此外，架构和配置命名上下文具有林级作用范围。如果两个业务环境需要使用彼此独立的架构或林级配置，就必须使用不同的林。

另一个可能采用独立林的场景是需要将 Exchange 管理与用户账户管理分开。Exchange 与 Active Directory 紧密集成。历史上，某些组织会使用单域资源林（Single-Domain Resource Forest），将 Exchange 服务和关联的禁用邮箱账户放在资源林中，而将启用的用户账户保留在一个或多个账户林（Account Forest）中，再通过林信任建立跨林身份验证。这种方式可以分离邮件服务与账户管理职责，但会增加信任、全局地址列表同步、目录同步和跨林运维的复杂度。

资源林是特定 Exchange 部署场景下使用的一种多林拓扑，并不是部署 Exchange 的必备条件，也不应仅因组织使用 Exchange 就默认增加一个林。是否采用资源林，应根据当前 Exchange Server 或 Exchange Online 混合部署的版本要求，结合管理员职责隔离、账户来源、邮箱迁移路径、信任关系及目录同步要求评估。参见 [Microsoft：Understanding multiple-forest permissions](https://learn.microsoft.com/en-us/exchange/understanding-multiple-forest-permissions-exchange-2013-help)、[Hybrid deployments with multiple forests](https://learn.microsoft.com/en-us/exchange/hybrid-deployment/hybrid-with-multiple-forests) 和 [Linked mailboxes](https://learn.microsoft.com/en-us/exchange/recipients/linked-mailboxes)。

另一个场景是在外围网络（Perimeter Network）中部署独立的资源林，将外围应用服务器加入该资源林，而内部账户保留在主林中。如果资源林信任主林，主林中的账户可以在获得适当权限后访问资源林中的应用；反方向的访问不会仅凭这一单向信任自动获得授权。外部合作伙伴或客户账户也可以根据隔离需求放在专用林中。

如果现有林无法满足这些独立管理或安全隔离要求，就应评估是否需要创建另一个林，并为新林选择独立的林根域及 DNS 名称。不要仅因为某一项条件出现就自动增加林；还应评估跨林身份验证、资源访问、DNS、管理责任和长期维护成本。确定林的数量后，应分别绘制每个林的结构，并为每个林单独维护域列表。若最终需要 *x* 个林，就需要分别完成 *x* 套林级设计。

同一林中的父子域及新域树的根域之间会按照 AD DS 的规则自动建立双向、可传递的信任，从而形成林内的认证路径；不同林之间则可以根据需求显式建立信任。若资源域 A 信任账户域 B，则 A 在适用规则下接受 B 的身份认证及授权声明，B 中的用户可以请求 A 中的资源。单向信任不会同时建立反方向的认证路径。双向信任允许两个方向的跨域认证，但实际资源访问仍需要经过目标侧的授权检查。

![单向信任：信任方向与访问方向](./image/diagrams/one-way-trust.svg)

*补充示意图：A 信任 B 时，B 的身份可以在满足信任及认证条件后请求 A 中的资源；最终是否允许访问由授权规则决定。*

> **注意**：在大型多域林中，可以通过快捷信任（Shortcut Trust）缩短特定域之间的 Kerberos 引用票据路径，减少跨域认证时需要经过的中间域。快捷信任不会自动授予额外资源权限。

外部信任（External Trust）可以在不同林中的特定域之间建立非传递信任；林信任（Forest Trust）则可在两个林的根域之间建立，并在配置的信任方向上支持两个林中的域之间进行跨林认证。信任关系不等同于资源访问权限，也不会自动延伸到第三个林。

###### 补充原理：信任方向、传递范围与安全边界

判断信任时，应先确定观察者是哪个域。若资源域 A 信任账户域 B，A 是信任方（Trusting Domain），B 是受信任方（Trusted Domain）。A 记录的是指向 B 的出站信任（Outbound Trust），B 记录的是来自 A 的入站信任（Inbound Trust）。B 中主体请求访问 A 的方向与图中的信任方向相反。

| 信任形式 | 典型建立位置 | 传递范围 |
| --- | --- | --- |
| Parent-child Trust | 父域与直接子域 | 同一林内的适用认证路径 |
| Tree-root Trust | 新域树根与既有林根域 | 同一林内的适用认证路径 |
| Shortcut Trust | 同一林中的选定域 | 缩短已有林内认证路径 |
| External Trust | 不同林中的两个特定域 | 通常为非传递信任 |
| Forest Trust | 两个林的林根域 | 两个参与林中的适用域，不自动延伸到第三个林 |
| Realm Trust | AD 域与非 Windows Kerberos Realm | 取决于配置的方向及传递性 |

这些类型与 trustedDomain 对象的 trustType 整数属性不是一一对应的分类。父子域信任、快捷信任和林信任均可以是 AD 类型的信任，具体范围还需读取 trustAttributes 等字段。关于目录字段及 Kerberos 处理，参见《Windows Security Internals》第 3 卷的受信任域对象和跨域身份验证章节。

跨域和跨林信任不仅影响票据转介路径，也决定 PAC 中哪些 SID 可以跨越信任边界、是否执行声明转换，以及目标服务是否需要满足选择性身份验证。相关 Kerberos 票据、PAC、SID Filtering 与 Selective Authentication 流程，参见《Active Directory》第2卷第10章。

假设林 A 信任林 B，林 B 又信任林 C。这并不表示 A 自动信任 C。林信任的传递范围是相应的两个林，而不是任意数量的林通过一条路径无限延伸。林内父子域的信任关系也不是 DNS 域名层级本身产生的；使用相似的 DNS 后缀不能建立信任。

在林信任中，名称后缀路由（Name Suffix Routing）帮助认证机构将相关主体名称映射到适用的目标林。信任记录中可以包括对方林的顶级名称、UPN 后缀及域标识。名称冲突、禁用的后缀或不可达的认证服务可能阻止认证，即使目录中存在 TDO。名称后缀路由不是 IP 路由，也不代替 DNS 和 DC Locator。

AD DS 通常以林作为目录服务的安全边界，以域作为账户管理、策略及目录复制的重要边界。同一林内的域共享架构、配置及可传递信任等基础设施，不能把两个域当成彼此完全独立、互不信任的安全隔离区。独立的林可以形成不同的安全管理边界，但如果它们使用共同的高权限管理账户、共用控制平面或建立范围过宽的信任与授权，仍然可能产生跨边界风险。因此林边界不是对部署环境绝对隔离的保证。

参考：[MS-ADTS：trustDirection](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/5026a939-44ba-47b2-99cf-386a9e674b04)、[trustAttributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e9a2d23c-c31e-4a6f-88a0-6646fdb51a3c)、[MS-LSAT：Trusted Domains and Forests Information](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-lsat/e57ea350-4633-401b-964d-01a4ef4bd819)。

##### 排列子域层次结构

现在，你已有一个具有有效 DNS 名称的林根域( Forest Root Domain )。你可能还有其他域，它们充当同一林中独立域树的根；你甚至可能有代表完全独立林的其他林根域。现在，你需要规划域树层次结构。如果第 1 步的纸上还列出了多个剩余域，那么这些就是将要构成域树层次结构的子域。

从第一个林开始。在纸上用三角形表示每个域，将这些域按层次结构排列在林中的某个域树根之下。根据每个域在层次结构中的位置为其适当命名。对此林中的所有域重复此过程，然后转到下一个林(如有必要)并重复。

例如，如果我们以 *cohovines.com* 作为域树根，且北美、欧洲和亚太地区都需要单独的域，可以分别将其命名为 *northamerica.cohovines.com*、*europe.cohovines.com* 和 *asiapacific.cohovines.com*。如果亚太地区需要为日本单独设置一个域，我们会将此域排列在 *AsiaPacific* 之下，即 *japan.asiapacific.cohovines.com*。

### 13.5. 内部域结构的设计

完成林与域的逻辑结构规划后，就可以分别设计各域的内部结构。可先从林根域开始，再按域树逐一处理子域和其他树根域。

域内部结构的规划主要包括 OU 层次、用户和组的组织方式，以及工作站、服务器等计算机账户的放置方式。OU 只能存在于某个域内，不能跨域组织对象；如果需要在多个域中使用相似的管理结构，应分别在各域中建立并维护相应的 OU。



> **注意**：本节提到的“层次结构”“树”或“目录树”，均指域内 OU 组成的组织结构，不是林中由多个域构成的域树。

#### 步骤 3:设计组织单位( Organizational Unit ,OU)的层次结构

如前所述，通过 OU 层次与管理委派，可以满足许多原本通过划分域实现的日常管理需求。

OU 是一种可以组织目录对象的容器。管理员可以在权限及目录规则允许的情况下重命名 OU，或将其移动到同一域中的其他位置。需要注意，OU 的移动可能改变对象的 DN、继承权限与适用的 GPO，因此应评估相关影响，而不能理解为对其内容完全没有影响。

以有效的层次结构组织数据，主要是为了满足管理委派、组策略应用、对象可见性和日常管理等需求。设计 OU 时，可以参考组织的业务模型，但不应简单地将组织架构图逐级复制成 OU 树。部门和汇报关系可能频繁变化，而管理权限和策略范围通常需要保持相对稳定。

- **反映业务模型以简化管理**

  将对象划分到用途清晰、便于识别的 OU 中，通常比把所有用户和计算机都放在同一个 OU 中更容易管理。业务部门可以作为设计输入，但最终的 OU 层次仍应服务于具体的管理职责和策略范围。

- **委派管理**

AD 支持在 OU 层次上委派管理任务。例如，可以允许分支机构管理员管理指定 OU 中的账户和计算机，而不授予他们其他 OU 的同类权限。这种自治属于限定范围的数据管理，并不等同于独立林所提供的目录服务管理隔离。

- **将策略应用到用户和计算机的子集**

将 GPO 链接到不同 OU，可以使用户和计算机应用符合其角色的配置。例如，针对大厅的交互式展示终端，可将计算机账户放入专用 OU，并链接相应的限制性 GPO。实际生效结果取决于策略配置、继承、安全筛选及其他处理规则。

设计 OU 时，应先回答以下问题：

- 该 OU 用于组织哪些对象？是否有明确的管理或策略需求？
- 谁负责管理其中的对象？需要授予哪些具体权限？
- 哪些 GPO 需要链接到该 OU，或从父级继承到该 OU？

OU 层次应以稳定的管理职责、组策略应用需求以及权限委派范围为主要依据，同时便于管理员理解和维护。Microsoft 的 OU 设计指南也建议先设计管理委派结构，再根据 GPO 应用范围和对象可见性需求补充 OU，而不是机械地映射部门层级。参见 [Microsoft Learn：Creating an Organizational Unit Design](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/Creating-an-Organizational-Unit-Design) 和 [Group Policy overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview)。

> **警告**：应避免没有必要的深层 OU 嵌套。组策略性能与实际适用的 GPO、客户端扩展及网络条件等因素有关，并非单纯由 OU 层数决定。设计时应关注计算机启动和用户登录时实际需要处理的策略。

过度嵌套 OU 结构还往往会因模型复杂性的增加而导致管理开销显著上升。

##### 将业务模型作为设计输入

开始设计时，可以先分析业务和管理模型，再决定哪些部分需要在 AD 中体现。OU 可以作为组织对象的构建块，但不必完整复制业务部门、汇报关系或地理组织结构。应优先识别需要独立管理的对象集合、管理责任边界和不同的 GPO 应用范围，再据此确定 OU 层次。

例如，如果某个域包含财务部门，可以建立 Finance OU 来组织需要由财务 IT 团队管理的账户和计算机；但如果用户账户由中央身份管理系统统一管理，就没有必要仅因为员工属于财务部门而将所有用户都放进 Finance OU。图 13-3 展示了一个直接匹配业务组织结构的示例。为简洁起见，此处仅展开了财务 OU。

![The Mycorp domain’s internal organizational unit structure](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663481.webp)

图 13-3. Mycorp 域的内部组织单元结构

一旦您绘制出作为域内 Active Directory 层次结构模板的 OU 结构，就可以开始根据具体需求对其进行调整。调整初始 OU 设计的最简单方法是考虑您希望为管理委派创建的层次结构。

##### 委派 OU 范围内的全面管理权限

首先确定哪些 OU 需要将其范围内的日常管理工作交由独立的管理员或管理组负责。可以根据可用性和职责分工指定多名负责人，由其在明确授权的范围内管理子 OU、用户、组等对象。这里的“全面管理”仅指委派范围内的目录对象管理权限，不代表获得域管理员或林级服务管理员权限。委派应通过明确的 ACL 实现，而不是默认赋予管理员整个域的控制权。

对于每个需要委派管理的 OU，应记录以下信息：

- 谁将担任管理员？
- 他们可以管理该 OU 下的哪些对象和子 OU？

> **警告**：必须确保委派管理员( Delegated Administrator )对其操作负责，并且能够被追责。这一点再怎么强调也不为过。低层级组织单位( Organizational Unit ,OU)的管理员完全有可能做出影响他人的更改。

##### 委派其他权限

确定需要完整数据管理权限的 OU 后，再识别只需要执行特定任务的管理人员。例如，可以向账户管理员委派创建用户、删除用户、重置密码或修改部分账户属性等权限。此时应记录以下信息：

- 访问权限是什么
- 这些访问权限将应用到树的哪个分支
- 哪些用户或组（从总体层面而言）将拥有这些访问权限

AD 的对象权限可以细化到特定对象类型、属性及扩展权限。例如，可以允许某个主体修改指定用户的电话号码，或单独授予重置密码所需的扩展权限。由于 ACE 还可能沿容器层次继承，过度细化会显著增加管理复杂度。可以使用控制委派向导（Delegation of Control Wizard）配置常见任务。第 16 章将进一步介绍 AD 权限模型；在设计阶段，通常应优先通过 OU 与管理组统一分配权限，而不是为每个对象建立独立的 ACL。

> **注意**：设计 OU 结构时，也许最重要的一点是使其保持一致且可重复。如果你正在按位置创建 OU 结构，请开发一个脚本，为每个位置创建该标准结构（以及任何适用的权限委派）。管理那些独立设计和管理的 OU 结构，很快会变得极其困难，甚至无法高效进行。

#### 步骤 4：设计工作站与服务器命名约定

现在，您已拥有一个或多个域树构成的林，以及一个组织单位( OU )结构。接下来，您可以考虑服务器和工作站的命名约定。

> **注意**：在此讨论命名约定的同时，关于机器在 Active Directory 中的确切位置，我们将在第 15 章中探讨设计组策略对象( Group Policy Objects ,GPO)时详细说明。这是因为 GPO 可依据客户端机器位置对其产生影响。

作为 AD DS 域成员的工作站或服务器，需要在其加入的域中具有相应的计算机账户及本地成员状态。加入域时可以创建或按适用权限及安全规则重用计算机账户，再建立机器凭据关系。计算机与域之间的成员信任不同于两个域之间的 TDO 信任：前者用于机器身份及适用的 Netlogon 安全通道，后者用于跨域身份认证。域外计算机也可能通过受支持的应用协议使用域账户访问资源，因此不能将域成员身份理解为所有远程域认证的必要条件。

客户端在林中的位置决定了其名称的一部分。成员服务器通常置于承载该服务器大多数用户的域中，而域控制器( Domain Controllers ,DC)则依其本质属性位于各自所宿主的域内。客户端可置于任意位置，但通常放置在其主要用户常规登录的域中。

所有主机命名格式为 *<计算机>.<域>*。例如，位于 *cohovines.com* 域中名为 *SRV01* 的服务器，通常会被命名为 *srv01.cohovines.com*；而位于欧洲域中名为 *SRV02* 的服务器，则通常命名为 *srv02.europe.cohovines.com*。

> **注意**：虽然通常不会讨论这一点，但给定域中计算机的 DNS 域名并不严格要求与活动目录( Active Directory ,AD) 域名匹配。

这是分离命名空间( Disjoint Namespace )的一个示例，并且是 Microsoft 支持的配置。这种类型的配置有时出现在具有复杂分布式 DNS 配置的大型企业级组织中。例如，您可能会发现一台名为 *srv01.detroit.michigan.us.cohovines.com* 的服务器，它是 AD 域 *northamerica.cohovines.com* 的成员。

部署 Active Directory 不会强制您更改现有的主机名。但是，如果计划合并多个独立域，应检查计算机名是否存在冲突。即使不同域中的计算机具有不同的 FQDN，也建议在整个组织范围内使用唯一且可识别的计算机名，以减少 DNS、NetBIOS、资产管理和故障排查中的混淆。若环境仍使用 WINS，还应考虑其名称注册和复制范围。

如果组织尚未为客户端和服务器制定一致的命名方案，现在正是建立该方案的合适时机。完整限定域名（Fully Qualified Domain Name，FQDN）由主机名和 DNS 域名组成，应在林及组织的 DNS 命名空间中保持唯一。对于常规连续命名空间，域名会附加在主机名后面；如果使用分离命名空间（Disjoint Namespace），计算机的主要 DNS 后缀也可能与其 AD 域名不同。分离命名空间是受支持的配置，但会增加 DNS、Kerberos 名称后缀路由和应用兼容性方面的管理复杂度，部署前应进行完整测试。参见 [Microsoft：Disjoint Namespace](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/disjoint-namespace)。

Windows 计算机名（主机名）不能超过 15 个字符。这一限制与 Windows 对 NetBIOS 计算机名的兼容要求有关；NetBIOS 名称最多为 15 个字符，且 Windows 不允许计算机名超过该长度。这里限制的是计算机名本身，而不是完整限定域名（FQDN）。FQDN 由主机名和 DNS 域名组成，其长度规则不同。参见 [Microsoft：Naming conventions in Active Directory for computers, domains, sites, and OUs](https://learn.microsoft.com/en-us/troubleshoot/windows-server/identity/naming-conventions-for-computer-domain-site-ou)。

您需要制定一个林范围的命名约定( Forest-Wide Naming Convention )，确定在 15 个字符限制内如何命名客户端和服务器。该约定由您决定，但我们在本章后面查看示例设计时会提供一些示例。

#### 步骤 5：规划用户和组

在开始本节之前，我们必须明确组( Group )与组织单位( Organizational Unit ,OU)之间的区别。OU 是对象的容器，允许对象在域( Domain )内以层次结构表示。将对象放在此类层次结构中，可以有选择地将管理委派( Delegation of Administration )给这些组织单位，并应用组策略( Group Policy ,GPO )。这些内容我们前面已经介绍过。

组和 OU 的用途不同。组将用户、计算机或其他组组织为成员集合，常用于资源访问控制和安全筛选；OU 则是目录对象的容器，可用于组织对象、应用 GPO 和委派目录管理权限。

假设名为 Finance 的 OU 中有 50 个用户，并且这些用户同时属于名为 Finance Users 的安全组。如果要授予这 50 个用户对某个共享的读取权限，应将相应的文件系统或共享权限分配给 Finance Users 组，而不是因为用户位于 Finance OU 就认为他们自动获得了共享访问权。如果要委派管理员重置这 50 个用户的密码或管理其账户属性，则可以在 Finance OU 上设置适当的 ACL 和委派权限。需要注意，OU 上的 ACL 可以通过继承影响其中的目录对象；因此，OU 位置对目录管理权限并非毫无影响。GPO 本身链接到站点、域或 OU，而组可以用于 GPO 安全筛选；把组对象放在某个 OU 中，不会因此自动让该组成为 GPO 的应用对象。这里讨论的是如何规划用户账户以及这些用户所属的组。

##### 用户的命名与放置

在规划用户帐户时，唯一真正需要关注的是客户端登录时使用的用户名或用户标识符。`sAMAccountName` 是传统 Windows 登录名，必须在所属域的所有安全主体对象中唯一。为兼容旧版 Windows 和依赖 SAM 登录名的应用程序，通常应将其控制在 20 个字符以内。如果你已决定在组织内委派管理，并允许委派管理员创建用户帐户，则需要创建每个管理员都将遵守的命名约定( Naming Convention )，以便为整个林( Forest )中的所有用户生成唯一的用户名。

> **警告**：若您选择允许委派管理员创建用户账户，请务必仔细考虑其安全影响。当用户账户以分散方式创建时，通常缺乏审计跟踪、明确的归属链路或针对该账户的账号生命周期管理。我们强烈建议您通过请求流程或自动化工具集来集中管理用户创建，以建立并维护此类安全控制措施。

除了 `sAMAccountName`，用户对象还可以设置用户主体名称（User Principal Name，UPN），其属性为 `userPrincipalName`。UPN 的格式为“用户名部分@后缀”，例如 *username@cohovines.com*。它是一种用于登录的 Internet 风格标识符，外观类似电子邮件地址，但本身并不是邮箱地址，也不要求与用户的邮件地址相同。

UPN 必须在整个林的安全主体对象中保持唯一。因此，*cohovines.com* 和 *executives.cohovines.com* 两个域中可以同时存在 `sAMAccountName` 为 *George.Washington* 的用户，但这两个用户不能使用相同的 UPN。

通常，UPN 会在用户名后附加 @ 符号和域名。例如，前述两个用户可以分别使用 *George.Washington@cohovines.com* 和 *George.Washington@executives.cohovines.com*。这种方式便于根据域名区分用户，但并不是唯一的命名方案。

UPN 后缀不必与用户账户所在域的 DNS 名称相同，但不能随意填写任意后缀。后缀必须是林中某个域的 DNS 名称，或已在林的配置命名上下文中注册的备用 UPN 后缀（由 Partitions 容器的 `upnSuffixes` 属性维护）。例如，组织可以注册并使用 *@cohovines.com* 作为多个域中用户的统一 UPN 后缀；如果采用这种方式，就必须确保整个林中的 UPN 不重复。不能仅凭 `sAMAccountName` 在各域内唯一，就推断统一后缀下的 UPN 也一定唯一。

UPN 的唯一性不仅是命名约定。Windows Server 2012 R2 引入了林范围的 UPN 唯一性检查：当写入请求由运行 Windows Server 2012 R2 或更高版本的 DC 处理时，DC 会检查拟写入的 UPN 是否已在林中使用。这里的关键条件是处理写入的 DC 版本，而不是管理工具运行在哪个版本的计算机上，也不能简单地用域功能级别代替这一判断。在混合版本环境中，如果写入由较旧版本的 DC 处理，仍可能产生重复 UPN。若处理写入的 DC 不是 GC，它会尝试联系 GC 完成林范围检查；无法定位 GC 时，检查可能退化为本地范围的尽力而为检查。因此，升级环境后仍应检查历史重复值，并定期审查相关目录服务事件。参见 [Microsoft：User Naming Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties) 和 [SPN and UPN uniqueness](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/spn-and-upn-uniqueness)。

UPN 的用户名部分也不必与 `sAMAccountName` 相同。如果通过 LDAP 等目录接口创建用户时没有提供 `sAMAccountName`，AD DS 可以自动生成随机值，例如 `$KJK000-H4GJL6AQOV1I`。这类值通常不适合作为用户日常使用的登录名。管理工具对该属性的要求并不完全相同：Active Directory PowerShell 的 `New-ADUser` cmdlet 要求显式提供 `-SamAccountName`，而底层目录服务允许在创建请求中省略该属性并自动生成值。实际部署时应由身份预配流程明确生成并管理登录名，再根据需要设置独立的 UPN。参见 [Microsoft：Creating a User](https://learn.microsoft.com/en-us/windows/win32/ad/creating-a-user) 和 [New-ADUser](https://learn.microsoft.com/en-us/powershell/module/activedirectory/new-aduser)。

用户可以在交互式登录界面中直接输入 UPN 和密码，而不必另外指定账户所属域。域控制器根据 UPN 定位用户对象及其所属域，再通过相应的域控制器完成身份验证。多域林中的 UPN 查找依赖全局编录（Global Catalog，GC）、DNS 和 DC Locator 等目录定位机制。UPN 简化了登录标识符的输入方式，但不会绕过域控制器定位或凭据验证流程。

许多组织选择使用用户的电子邮件地址作为 UPN。这样，用户只需记住一个标识符即可登录和收发邮件。不过，只有在组织能够保证邮件地址在林范围内唯一，并且邮件地址变更时同步更新 UPN 的情况下，这种做法才能保持一致。邮件地址与 UPN 是两个独立属性，不能假设其中一个发生变化时另一个会自动更新。

用户账户在域内的 OU 位置，会影响谁可以管理这些账户、哪些 ACL 可以通过继承作用于账户，以及哪些 GPO 会应用于这些用户。OU 位置本身不会自动改变用户的组成员身份，也不会直接授予用户访问文件共享或应用程序的权限；这些资源访问权限通常由安全组及相应资源 ACL 控制。

##### 命名组和放置组

组对象本身也需要唯一的名称，因此应在设计中规划组的命名方案。组对象不会因为放在某个 OU 中就成为 GPO 的应用对象；GPO 链接到站点、域或 OU，安全筛选则可以使用组成员身份。不过，组对象所在的 OU 仍会影响其管理委派、ACL 继承、目录可见性和生命周期管理。因此，组可以按管理责任放入专用的 Groups OU，也可以放在便于相应团队维护的位置，但应保持规则一致。

组对象同样具有 `sAMAccountName` 属性，该值必须在所属域内唯一。若允许委派管理员创建组，应制定统一的命名约定，在组名中体现其用途或所有者。例如，可以为组名添加两到三个字符的部门代码作为前缀。需要注意，组的 `sAMAccountName` 与对象的通用名称（CN）是不同属性；实际管理时应同时考虑域内登录名唯一性、容器内名称冲突和命名长度限制。

如果计划委派组的创建和管理，建议使用身份治理或身份预配工具集中管理组对象，并为每个组记录用途、所有者、审批流程、审核记录和生命周期。这有助于减少目录中用途或所有者不明的组无序增长。Microsoft Forefront Identity Manager（FIM）是历史上的产品示例；实际部署时，应根据当前产品支持状态和组织需求选择仍受支持的身份治理或预配平台。

### 13.6. 其他设计注意事项

在许多情况下，你可能需要多次修订设计。当然，组策略对象( Group Policy Object ,GPO)会影响你组织用户和计算机对象的方式，因此我们不认为走一遍设计流程就足够了。

在形成基本设计后，可以另外绘制一个理想状态模型，描述组织希望长期实现的目录结构，而不必立即受当前技术限制和历史遗留问题约束。随后，将理想模型与前面得到的可实施方案进行比较，评估从当前结构迁移到目标结构所需的工作量、风险和业务影响，再根据实际约束调整最终方案。这个过程可以反复进行，帮助设计逐步接近目标状态，但不能忽略安全、可用性和运营要求。

除了 GPO（第 11 章和第 15 章）之外，AD DS 设计还涉及其他方面。例如，可以将打印机发布到目录中，以便用户通过搜索 AD DS 查找可用打印机；也可以使用分布式文件系统命名空间（DFS Namespaces），将分散在不同服务器上的共享组织成统一的逻辑路径。DFS 命名空间可以结合 AD DS 站点信息，为客户端提供适合其网络位置的命名空间目标引用。需要注意，DFS 命名空间引用和实际文件复制是不同的功能；是否能访问最近的副本，取决于命名空间目标配置、站点成本及 DFS 复制部署情况。

设计还可能涉及自定义对象类和属性。若考虑将应用数据存储在 AD DS 中，应关注以下两点：

- AD DS 通常适合保存相对稳定、需要作为目录信息长期查询的数据。数据变更频率如果高于复制延迟所能接受的范围，频繁写入可能造成复制开销，并使不同副本在一段时间内呈现不同状态。对于变化频繁、生命周期较短的数据，应评估应用程序分区（Application Directory Partition）、AD LDS 或动态对象等方案。应用程序分区允许管理员控制副本放置范围；动态对象则通过 TTL 控制对象的有效期。两者解决的问题不同，不能把动态对象本身理解为复制范围控制机制。
- GC 并不会保存林中每个对象的全部属性。它包含林中各域的对象条目，但通常只复制架构中标记为属于部分属性集（Partial Attribute Set，PAS）的属性。扩展架构或将自定义属性加入 GC 前，应评估其搜索价值、复制成本和数据敏感性。对于计划存储在 AD DS 中的每种对象类型，应查看架构定义，确认哪些属性会复制到 GC。参见 [Microsoft：Including Attributes in the Global Catalog](https://learn.microsoft.com/en-us/windows/win32/ad/attributes-included-in-the-global-catalog) 和 [About Application Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/about-application-directory-partitions)。

### 13.7. 设计示例

在探讨了命名空间和OU结构的设计之后，接下来应当展示一些实际的设计示例。我们虚构了几家组织，它们将作为演示设计流程的良好范例。虽然这里没有详尽介绍这些组织的所有细节，但所提供的信息足以让你尝试进行合理的设计。在后续章节中，我们将根据设计的不同部分需求，逐步展开每家公司的相关信息。

我们依据以下标准创建了这些组织：

- 样本旨在代表多样化的组织及其结构。
- 尽管每个组织拥有相当数量的用户和计算机，但设计原则同样适用于规模较小的组织。
- 在这些示例组织中，我们并不关注每家公司拥有的域控制器数量或服务器位置。这些因素将在下一章关于站点拓扑的内容中讨论。我们关注的是用户、组、计算机、域以及所采用的业务和管理模型。

#### Tailspin Toys

Tailspin Toys 是一家在北美地区拥有约 3,000 名员工的组织。Tailspin Toys 各站点共分布有约 4,000 台客户端计算机和数百台服务器。办公人员分布在美国和加拿大的多个城市，以及居家办公场所。制造业务在墨西哥开展。位于旧金山总部办公室的 IT 部门负责管理整个组织的 IT 资产。

##### 第 1 步：确定域( Domain )的数量

鉴于组织规模较小，且存在连接性要求，Tailspin Toys 选择部署单域 Active Directory 林( Forest )。尚未发现任何需要分离复制( Replication )的需求。同样，也不存在任何需要将资源分离到单独的林中的顾虑。

##### 第 2 步：设计和命名树结构( Tree Structure )

此域/林将命名为 *tailspintoys.com*，NetBIOS 名称为 *Tailspin*。鉴于设计简单，除根域( Root Domain )名称外，无需担心树结构或命名问题。

##### 步骤 3：设计组织单位( Organizational Unit ,OU)的层次结构

Tailspin Toys 几乎集中管理活动目录( Active Directory )中的所有对象。由于对复杂权限委托的需求有限，Tailspin Toys 在设计其 OU 结构时将重点放在组策略( Group Policy )上。在审视了组织的需求后，他们开发了一种基于位置和对象的 OU 结构。这样一来，策略既可以针对物理位置，也可以针对特定类型的对象(例如，台式计算机与笔记本电脑)。图 13-4 展示了 Tailspin Toys 的顶层 OU 结构。




![Tailspin Toys top-level OU structure](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663482.webp)


图 13-4. Tailspin Toys 顶层 OU 结构

由于支持制造活动的计算机具有业务关键性，因此为车间计算机建立了一个单独的 Manufacturing OU 结构，以将其与最终用户计算机的管理隔离开来。

图 13-5 展示了旧金山办事处 Locations OU 下的 OU 结构，以及其父结构。按地理位置以层次结构组织计算机，使 IT 部门能够针对全球、区域或单个位置级别的用户应用组策略。IT 部门还为每个站点分配了位置代码，以便在网络中标识该站点。为简单起见，位置代码由城市的三字母机场代码加上两位数字组成，以防某个城市有多个办事处。




![Tailspin Toys Locations OU](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663483.webp)


图 13-5. Tailspin Toys Locations OU

为保持管理简单直接，他们为 Manufacturing OU 开发了类似的结构。由于 Manufacturing OU 仅包含用于支持车间活动的计算机，因此开发了 图 13-5 中结构的精简版本，如 图 13-6 所示。制造计算机直接放置在站点的 OU 中。




![Tailspin Toys Manufacturing OU structure](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663484.webp)


图 13-6. Tailspin Toys Manufacturing OU 结构

在组织单位( Organizational Unit ,OU)结构最终确定后,我们制定了权限委派方案。基于 Tailspin Toys 的集中式 IT 组织模式,Active Directory 中只需委派两组权限:

- 为帮助台分析师重置密码并解锁账户
- 为桌面技术人员将计算机加入域

这两项任务均可借助 Active Directory 用户和计算机( Active Directory Users and Computers )中的控制委派向导( Delegation of Control Wizard )轻松完成委派。

##### 步骤 4：设计工作站与服务器命名约定

由于 Tailspin Toys 会根据计算机的物理位置、计算机类型（例如台式机或笔记本电脑）以及功能（客户端计算机、自助终端或制造用计算机）将工作站放入组织单位( Organizational Unit ,OU)，因此决定在命名约定中纳入所有这些数据点。此外，根据一线桌面技术人员的意见，还会纳入计算机在单个站点中的位置（例如办公室编号或工位）。

Tailspin 的命名约定记录在 图 13-7 中。该命名约定记录了在 Active Directory 规定的 15 个字符最大限制内每个可能的字符。




![Tailspin Toys computer naming convention](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663485.webp)


图 13-7. Tailspin Toys 计算机命名约定

这些字段包括：

- **站点代码( Site Code )**

  这是分配给每个物理位置的五字符代码。Tailspin 在整个 IT 领域使用这些代码，包括网络设备、服务器、台式机以及 图 13-5 中的 OU 结构。前三个字母是最近主要机场的机场代码，后跟一个两位数字，用于标识给定城市内的具体位置。

- **功能代码( Function Code )**

  该字母标识计算机是客户端计算机（C）、自助终端机（kiosk machine，K）还是制造用计算机（manufacturing machine，M）。

- **类型代码( Type Code )**

  该字母标识计算机是 PC 台式机（D）、PC 笔记本电脑（L）、Macintosh 台式机（M）还是 Macintosh 笔记本电脑（P）。

- **位置代码( Location Code )**

  此字段最多允许五个字符，可由本地桌面技术人员分配。桌面技术人员通常在此字段中编码办公室位置、工位、车间列号或类似信息。

- **索引( Index )**

  这是一个数字字段，从 01 开始，用于区分给定位置中的多台计算机。

基于命名约定与 OU 结构的对应关系，Tailspin 开发了一个脚本，用于将默认 Computers 容器中的计算机移动到相应 OU。该脚本计划每五分钟运行一次，以减少 IT 人员手动移动计算机对象的工作。需要明确，这属于组织自建的自动化流程，并不是 AD DS 根据计算机名自动移动对象的内置功能。生产环境中应在设备入域或预配阶段验证名称前缀与目标 OU 的映射关系；若使用周期性脚本，则应限制服务账户权限、记录对象移动，并处理名称冲突、错误前缀和目标 OU 不存在等情况。

图 13-8 中展示的服务器命名约定简单直观,与桌面计算机命名约定相似。

![Tailspin Toys server naming convention](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663486.webp)

图 13-8. Tailspin Toys 服务器命名约定

各字段说明如下:

- **站点代码( Site Code )**

  这是分配给每个物理位置( physical location )的五字符代码。Tailspin 在整个 IT 环境中沿用这些代码,涵盖网络设备、服务器、桌面计算机以及图 13-5 中的 OU 结构。前三个字母是距离最近的大型机场的机场代码,后接一个两位数字,用于标识给定城市内的具体位置。

- **环境代码( Environment Code )**

  该字母标识服务器处于生产( P )、测试( T )还是开发( D )环境中。

- **服务器类型代码( Server Type Code )**

  此三到四字符字段用于概括性地标识服务器类型。Tailspin Toys 所使用的服务器类型代码列表记录在表 13-1 中。

  > **警告**
  >
  > 我们已在众多场合成功使用了与此处所记录约定非常相似的命名约定。请勿为您能想到的每一种服务器排列组合都定义一个服务器类型代码。如果您不需要通过网络名称来区分不同类型的服务器,那么请坚持使用通用类型代码。
  >
  > 当引入新服务器且未为其定义特定类型代码时,我们通常会使用应用程序服务器类型代码。

- **物理/虚拟/群集指示符( Physical/Virtual/Cluster Indicator )**

  该字母标识服务器是运行在物理硬件( physical hardware ,P)上,还是运行在虚拟化环境( virtualized environment ,V)中,或者该名称代表群集虚拟名称( cluster virtual name ,C)。

- **索引( Index )**

  这是一个数字字段,从 01 开始,用于区分给定站点中同一类型的多台服务器。

表 13-1. 服务器类型代码

| 服务器类型代码 | 描述 |
| ---------------- | ----------------------- |
| ADC              | 域控制器( Domain Controller ,DC) |
| ADM              | 管理工具服务器 |
| APP              | 应用程序服务器 |
| CLN              | 群集节点( Cluster Node ) |
| DBS              | 数据库服务器 |
| RDS              | 远程桌面服务器( Remote Desktop Server ) |
| SRV              | 文件与打印服务器 |
| VMH              | 虚拟化主机 |
| XSV              | Exchange 服务器 |

##### 步骤 5：规划用户和组

鉴于 Tailspin Toys 规模相对较小，因此采用了简单的用户名命名约定：使用用户名字的首字母加上姓氏。例如，George Washington 的用户名为 *gwashington*。如果发生重名，则在末尾追加两位数字以确保唯一。生成流程还应检查登录名是否超过 `sAMAccountName` 的 20 个字符限制，并在必要时按统一规则缩短用户名，而不能只依赖追加序号解决冲突。

由于所有组都由 IT 部门集中管理，组名由 IT 根据组的用途统一分配。现行策略要求在每个组的说明（`info`）属性中记录组的用途和两名职能负责人。职能负责人负责审批用户加入该组的请求，并在组的用途发生变化时通知 IT 部门。

#### Contoso College

Contoso College 是一家高等教育机构，拥有约 3,500 名员工、30,000 名学生和 5,000 台计算机。所有用户和计算机都位于单一园区。IT 资源的管理为分散式，各部门对其区域内的计算机和资源拥有高度自治权。为了提供集中化、可持续且分布式的目录服务，中央 IT 正在部署一个 Active Directory 林( Active Directory forest )，该林支持自动管理的用户账户和组，并能让委派管理员获得组织单位( Organizational Unit ,OU)，从而按需管理其中的资源。

##### 步骤 1:确定域的数量

鉴于 Contoso 计划将学生纳入中央 Active Directory 林，围绕学生账户应置于单独的子域( Child Domain )，还是甚至单独的林中，存在大量争论。由于需要为应用程序交互提供中央目录，并且需要简单直接的管理，单独的学生账户林很快被排除。在审视各项事实(包括子域不会创建安全边界这一现实)后，Contoso College 决定采用包含所有用户账户的单域林。

##### 步骤 2:设计并命名树结构

Contoso 已有运行在 Unix BIND 服务器上的现有 DNS( Domain Name System ,DNS)基础设施。由于 Windows 管理团队将管理 Active Directory，且 Unix BIND 环境未配置为支持动态更新，Active Directory 将部署在 Contoso 根域( Root Domain )(*contoso-college.edu*)的子区域( Subzone )中。该子区域将委派给域控制器( Domain Controller ,DC)，并托管在 Active Directory 集成 DNS 区域( Active Directory–integrated DNS zone )中。为了给域提供通用名称，选择了 DNS 名称 *net.contoso-college.edu*。将使用 NetBIOS 名称( NetBIOS Name )*NET*。

##### 步骤 3：设计组织单位( Organizational Unit ,OU)的层次结构

Contoso 在规划 OU 结构时，需要满足若干有时相互冲突的需求。首先，该域既要能够由中央 IT 资源进行管理，又要足够灵活，以满足学院各系部委派管理员的需求。为了满足这些需求，Contoso 设计了如图 13-9 所示的顶级 OU 结构。




![Contoso College top-level OU structure](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663487.webp)


图 13-9. Contoso 学院顶级 OU 结构

下面是图 13-9 中每个顶级 OU 的说明：

- **共享资源( Shared Resources )**

  此 OU 包含与整个林( Forest )和网络支持相关的对象。这些资源包括管理账户、集中管理的组以及集中管理的服务器(不包括域控制器( Domain Controller ,DC))。

- **人员( People )**

  由于用户对象将由自动化身份管理解决方案进行管理，因此将这些对象放在集中管理的 OU 中最合理。Contoso 决定不按用户类型(例如员工或学生)或位置来划分用户账户，因为学院中的许多用户具有多重角色，有时还身兼多职。例如，员工选修课程因而同时被视为学生的情况并不罕见。

- **委派的 OU( Delegated OUs )**

  在此 OU 下，将创建系部管理员请求的每个 OU。将 OU 嵌套在委派的 OU 之下，是为了在需要对所有对象应用组策略( Group Policy )或安全委派时，不会影响共享资源、域控制器等。本节稍后会更深入地探讨此结构。

每个委派的 OU 结构都是整个环境中通用的固定结构与委派管理员可在特定位置创建 OU 的灵活性相结合的产物。图 13-10 显示了在每个委派的 OU 下创建的固定结构。




![Contoso College department OU template](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663488.webp)


图 13-10. Contoso 学院系部 OU 模板

在每个委派的 OU 中，有若干子 OU：

- **组( Groups )**

委派管理员( Delegated Administrators )创建的任何组对象都置于此组织单位( Organizational Unit ,OU)中。此外，随 OU 结构一起创建并委派了权限的若干组也置于此 OU 中。委派管理员随后只需将用户嵌套到正确的组中，即可管理其 OU 结构的权限。对于 Groups OU，会创建一个名为 *<Department Name> - 组管理员* 的组，并委派其创建、删除和管理部门 Groups OU 中所有组的能力。

- **Users**

  与学生和员工对应的用户帐户置于图 13-9 所示的顶层 People OU 中。

  > **原文缺失说明**：当前仓库中的原始稿件在下一句“委派管理员可以为需要临时……”处截断，未包含该段剩余内容。尚未找到可核对的原始英文文本，因此不根据上下文推测来宾账户、服务账户或其委派组的具体 OU 结构。

- **Servers**

  Servers 组织单位( Organizational Unit ,OU)包含由该部门管理的服务器。Contoso 的安全策略规定,OU 所有者需对该部门管理的所有服务器的安全负责。

##### 步骤 4：设计工作站( Workstation )和服务器( Server )命名约定

由于 Contoso College 具有分布式特性，整个组织中没有采用明确定义的工作站或服务器命名约定。各部门在收到委派的组织单位( Organizational Unit ,OU )时，必须向中央 IT 组织注册一个由 2 到 5 个字符组成的前缀。所有工作站和服务器名称都必须以此代码为前缀。计算机账户会由自定义预配流程根据计算机对象名称中的前缀移动到正确的 OU。需要明确，这不是 AD DS 的内置自动移动功能；组织必须自行实现并维护相应的脚本或身份预配逻辑，并对前缀冲突、目标 OU、权限和变更记录进行校验。

##### 步骤 5：规划用户和组

当每位用户录入全院企业资源规划( Enterprise Resource Planning ,ERP )系统时，Contoso College 会为其分配唯一的用户名。在为用户帐户进行预配时，身份管理系统( Identity Management System )会将该用户名反映到 Active Directory 中。如果用户想要更改其用户名，必须通过人力资源部或学生事务部提出更改请求。如果更改获批，将录入 ERP 系统，然后自动反映到 Active Directory 中。

对于手动创建的帐户，例如来宾帐户( Guest Account )，Contoso 的安全策略规定，来宾帐户用户名必须以 *g-* 为前缀。此外，这些帐户必须在 Active Directory 中定义到期日期。对于未定义到期日期的来宾帐户，中央 IT 会每晚自动将其禁用。

服务帐户( Service Account )必须以 *sa-* 为前缀，并且描述字段必须说明该帐户的用途。

组的显示名称可以由创建者根据用途命名，但组对象的 `sAMAccountName` 必须在域内唯一。名称应以申请 OU 时向 IT 注册的 2 到 5 个字符代码为前缀，并由中央组管理流程检查重复值和长度限制，避免仅依赖人工约定来保证唯一性。

#### Fabrikam

Fabrikam 是一家全球性数十亿美元规模的组织，在全世界 100 多个站点( Site )拥有超过 250,000 名员工和计算机。该企业在芝加哥设有全球总部。另有四个主要站点连接到总部( Headquarters ,HQ )，较小的分支机构( branch office )则连接到这些站点：亚太地区( Asia-Pacific )、北美( North America )、南美( South America )和欧洲( Europe )。小型站点通过速率介于 64 kbps 到 T1 的链路连接到中心站点( hub )；中心站点自身则通过各种更高速链路连接到总部。部分中心站点之间也互连。

Fabrikam 的管理结构按地区划分，每个地理单元作为全球组织的一部分，以独立业务方式运营。管理结构的顶层位于总部，总部处于四个中心站点之上。尽管芝加哥可被视为属于北美地区，但该组织并非按此方式构建。事实上，芝加哥的信息技术( Information Technology ,IT )人员负责监督各中心站点，包括选择管理员以及确定网络的结构方式。公司 IT 策略规定，人数超过 500 的分支机构必须拥有自己的本地管理员、备份支持人员和帮助台( helpdesk )人员。人数少于 500 的分支机构必须由其所连接中心站点的管理员管理（参见图 13-11）。

其他考虑因素包括：

- Fabrikam 最近收购了 Trey Research，这是一家加拿大公司，拥有 Fabrikam 希望保留的强势品牌。Trey Research 仅设于加拿大的一个新分支机构中。
- 南美分支机构与中心站点之间的链路非常不可靠。
- 亚太中心站点与欧洲之间的站点链路( Site Link )经常严重拥塞。

![Fabrikam network topology](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663489.webp)

图 13-11. Fabrikam 网络拓扑( network topology )

##### 步骤 1：确定域的数量

如果 Fabrikam 在 Windows 2000 时代规划 AD 部署，可能会选择一个专用空根域，并在其下按地区建立一系列子域，例如北美、欧洲、南美和亚太地区。考虑到目录规模以及南美和亚洲面临的网络连接挑战，区域域可以限制完整域分区的复制范围，因此在当时的技术和网络条件下可能是合理的选择。

在本案例中，Fabrikam 尚未获得足够的性能数据来证明多域设计的必要性。考虑到多域林的部署成本和管理复杂度，Fabrikam 决定先采用单域林，并在生产部署前通过测试验证 WAN 链路和复制性能。需要注意，GC 保存的是其他域对象的部分属性，而不是完整域分区；部署 GC 不等于将其他域的所有数据完整复制到该 DC。因此，是否采用多域林应结合实际复制流量、GC 查询需求、通用组成员身份解析方式和链路容量判断，而不能仅凭“分支机构需要 GC”就认为多域设计没有价值。

如果日后发现南美或亚洲的性能因单域设计受到不利影响，Fabrikam 可以重新评估是否增加区域子域。但增加域并不是简单切换配置：用户、计算机、组和其他资源需要迁移到新域，并评估 SID、权限、配置文件、应用程序、服务账户、DNS 和信任关系等影响。

Trey Research 是 Fabrikam 旗下的一家独立子公司，Fabrikam 希望保留其品牌，并认为它未来可能被剥离。Trey Research 与 Fabrikam 的竞争对手签有合同，因此管理层希望将其目录服务管理与 Fabrikam 主林分开。基于这些要求，Trey Research 继续维护独立林。案例采用双向林信任，但这只是一个设计选择，并非“独立林”必然要求双向信任。如果只需要一个方向的资源访问，应评估单向林信任；无论信任方向如何，都应考虑选择性身份验证、SID 过滤和最小化跨林授权范围。

##### 步骤 2：设计并命名树结构

Fabrikam 已有现成的 DNS 基础设施，而将 *fabrikam.com* 区域改为拆分 DNS（Split DNS）模型的成本过高。Fabrikam 已注册 *fabrikam.net*，且该命名空间尚未用于其他用途，因此决定将林根域命名为 *fabrikam.net*，NetBIOS 名称为 *FABRIKAM*。

林投入运行后，将根据实际跨林资源访问需求，与 *treyresearch.com* 建立相应方向的林信任。

##### 第 3 步：设计组织单位( Organizational Unit ,OU)的层次结构

鉴于 Fabrikam 采用半分散式 IT 管理模式，需要将部分管理权限委派给在分支机构本地管理 IT 资源的技术人员。全公司的 IT 人员最终都要向芝加哥总部的 IT 团队负责，因此本地人员不会获得对其所在地所有目录对象和资源的无限制控制权。

相反，Fabrikam 将为每个位置建立标准化的 OU 结构，并根据工作职责授予本地管理员所需的权限。总部 IT 人员则保留跨位置管理所需的权限。这里的“站点”是组织管理和地理位置概念；后续在第 14 章讨论的 AD DS Site 对象则用于物理网络位置、DC 定位和复制拓扑，两者不能混为一谈。

图 13-12 显示了 Fabrikam 域( Domain )的顶层结构。

![Fabrikam top-level OU structure](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663490.webp)

图 13-12. Fabrikam 顶层 OU 结构

以下是每个顶层 OU 的说明：

- **企业支持( Enterprise Support )**

  此 OU 包含与整个林( Forest )和网络支持相关的对象。这些资源主要包括管理账户和服务账户( Service Account )。

- **站点（Sites）**

  此 OU 是各个 Fabrikam 办公室对应 OU 的父级，后续将介绍其内部结构。请注意，这里名为 Sites 的对象只是一个普通 OU，用于组织目录对象和委派管理权限；它不是 AD DS 站点对象。真正的 AD DS Site 对象位于配置命名上下文中，通过子网映射、DC 定位和站点链接参与复制拓扑。一个 OU 可以按地理位置命名，但不会因此自动创建或配置相应的 AD DS Site。参见 [Microsoft：Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts)。

- **组( Groups )**

  Fabrikam 选择通过集中的基于 Web 的组管理工具来管理所有组。因此，所有组都放在一个未对其委派访问权限的 OU 中。

- **服务器( Servers )**

  Fabrikam 的 IT 安全策略规定，特定功能的所有服务器都必须应用相同的策略和设置。服务器按服务器上运行的服务或应用程序类型组织到子 OU 中，以便可以将组策略( Group Policy )应用到该类型的所有服务器。

站点 OU 如 图 13-13 所示。每个特定位置的 OU 按地区、国家/地区，然后按站点组织。这样，管理员便可在层次结构的每一级委派控制权（例如，授予新加坡的帮助台分析师重置亚洲所有用户密码的能力），以及在该层次结构的任何级别应用组策略。

> **注意**：在开始通过像 Active Directory Users and Computers 这样的图形用户界面( Graphical User Interface ,GUI )构建所有这些内容之前，请从书架上取下 Laura E. Hunter 和 Robbie Allen(O’Reilly) 著的 *Active Directory Cookbook*，并编写一个脚本来构建组织单位( Organizational Unit ,OU )结构和权限。由于这些结构将完全相同，随时间推移保持一致性的最佳机制是将此过程脚本化。管理员不想成为数据录入员，因此构建这样的结构非常适合通过脚本完成。

![Fabrikam site-level OU structure](./image/13.%20Designing%20the%20Active%20Directory%20Structure/httpatomoreillycomsourceoreillyimages1663491.webp)

图 13-13. Fabrikam 站点级 OU 结构

##### 步骤 4：设计工作站和服务器命名约定

Fabrikam 正在使用桌面管理解决方案跟踪其所有台式机和笔记本电脑。计算机在公司内也相当频繁地移动，而且员工往往不会长期受雇于该组织。因此，Fabrikam 不希望在名称中编入计算机位置或使用该计算机的员工信息。同时，Fabrikam 需要确保计算机名称在网络上唯一，并有办法将给定计算机与其在桌面管理数据库中的记录关联起来。

为实现这一点，Fabrikam 决定根据计算机制造商的序列号为每台计算机命名。由于台式机和笔记本电脑来自多个供应商，Fabrikam 决定在序列号前加上表示制造商的两个字符代码，如表 13-2 所示。这种命名约定便于技术人员实施，也有助于将计算机名称与资产管理数据库中的记录关联起来。不过，实施前必须确认制造商序列号经过规范化后符合 Windows 计算机名的字符和长度限制，并且在组织范围内不会发生重复。若序列号超过可用长度或包含不允许的字符，应使用受控的唯一编号，而不是简单截断序列号。

表 13-2. 计算机命名前缀

| 代码 | 制造商 |
| ---- | ---- |
| AP   | Apple |
| DL   | Dell |
| HP   | Hewlett-Packard (HP) |
| IB   | IBM |
| LN   | Lenovo |

对于服务器，Fabrikam 在配置管理数据库( Configuration Management Database ,CMDB )中维护每台服务器及其角色的信息。由于所有这些信息都在 CMDB 中跟踪，Fabrikam 决定根据托管服务器的站点位置代码，后跟一个在该位置唯一标识服务器的连续四位数字来命名服务器。例如，SEA01 站点的一台服务器可能命名为 *SEA01-0096*。

##### 步骤 5：规划用户和组

用户账户（User Account）将从芝加哥总部维护的中央人力资源（Human Resources，HR）数据库中自动预配。由于员工数量庞大，而且可能存在姓名重复，预配系统会为每个用户生成唯一的登录名，通常由名字、中间名首字母和姓氏中的部分字符组合而成。生成规则还应检查 `sAMAccountName` 的域内唯一性和 20 个字符长度限制；如果出现冲突，应通过受控规则调整名称，而不是依赖人工临时处理。

组由中央组管理系统创建。创建流程应根据用途生成组的显示名称和 `sAMAccountName`，并检查域内唯一性及命名长度。

### 13.8. 识别理想设计的潜在问题

可以说，设计活动目录( Active Directory )的“最佳”方法有很多种，具体取决于你咨询的对象是谁。我们建议采用迭代式方法，而由于众多相互竞争的因素交织在一起，这种迭代过程往往也是不可避免的。在本章第一遍阅读时，你将获得命名空间( Namespace )的草案设计。在第14章中，你将获得站点和复制设计的草案。随后你会遇到一个问题：基于新的站点和复制设计草案，你的命名空间设计可能需要调整，尤其是在我们刚刚讨论过的域复制和服务器放置方面。修改完命名空间设计之后，你可以坐下来从宏观层面审视组策略对象( Group Policy Object ,GPO )设计（参见第11章和第15章），因为这会影响你之前在命名空间设计中起草的组织单位( Organizational Unit ,OU )结构。

虽然这是设计的正确路径，但你仍会遇到组织中某些部分与你正在做的设计不匹配的情况。关键在于认识到：你的任务是找到适合你组织的*非常优秀的*解决方案，然后决定如何将该方案适配到公司所处的现实环境中。单一域可能是理想选择，但在成本或人力资源方面可能不切实际。你必须经历多个修改设计阶段，才能达成一个令自己满意的折中方案。

最后，我们要强调：本书中的案例研究仅仅是示例！每个案例都可以有多种不同的设计方式。我们选择的设计是基于每个示例组织的有限信息以及本书的篇幅限制，在我们看来是可行的方案。

请不要认为本节中看到的设计就是在指示你应该如何设计自己的目录。我们认为它们是极好的起点，但你需要根据自己的需求，制定最适合你组织的设计方案。

### 13.9. 总结

本章介绍了 Active Directory 逻辑结构设计的五个主要步骤：

1. 确定域的数量。
2. 设计并命名域树结构。
3. 设计组织单位（Organizational Unit，OU）层次结构。
4. 制定工作站和服务器的命名约定。
5. 规划用户和组的组织方式。

这套流程的目标，是让 AD 命名空间能够反映组织的业务和管理需求，同时尽可能利用 OU 和管理委派满足日常管理要求，避免引入不必要的域。域、树和林的数量应由安全边界、复制需求、目录服务管理职责及应用程序兼容性共同决定，而不应简单地照搬组织架构图。

完成初步命名空间设计后，还需要结合网络拓扑、站点与复制需求进一步验证。GPO 的链接范围、权限委派和审核要求，也可能促使你调整最初的 OU 设计。因此，AD 逻辑结构设计是一个迭代过程：先建立可行的基线，再根据站点拓扑、组策略和安全管理要求持续修订。下一章将转向 DC 之间的站点拓扑与复制连接设计。

---

## 第 14 章 创建站点拓扑

AD 复制需要从两个相互关联、但职责不同的过程来理解：

- **拓扑生成**：知识一致性检查器（Knowledge Consistency Checker，KCC）根据目录副本的位置和管理员配置的网络逻辑模型，生成并维护域控制器之间的复制连接。
- **目录数据传输**：目录复制服务（Directory Replication Service，DRS）沿这些连接传输目录更新。连接对象描述复制伙伴和方向，本身并不承载目录数据。

本章重点讨论第一个过程，介绍如何将企业网络映射为 AD 站点拓扑，并通过站点链接控制跨站点复制路径、优先级和时间窗口。

### 14.1. 站点内与站点间拓扑

AD DS 使用站点内（Intrasite）和站点间（Intersite）两种模型构造复制拓扑。KCC 是运行在每台域控制器上的内置进程：在站点内，它根据同一站点中各 DC 所持有的目录分区副本生成连接；在站点间，它根据管理员配置的站点链接、开销、计划和传输方式计算复制路径。每个站点的站点间拓扑生成器（ISTG）负责协调该站点的站点间拓扑计算。

KCC 自动生成的连接对象通常足以满足正常运行需求。管理员可以在特殊场景下手动创建连接，但手动创建或由管理员修改过的连接对象不会再由 KCC 自动调整。修改自动生成的连接对象会使其转为管理员修改的对象，因此除非有明确的设计理由，通常应保留自动拓扑生成。

KCC 负责计算和维护拓扑，不负责传输目录数据。站点内复制通常使用变更通知机制：源 DC 在写入目录更新后通知复制伙伴，目标 DC 随后向源 DC 拉取更新。默认情况下，源 DC 在通知第一个伙伴前等待 15 秒，通知后续伙伴时默认间隔为 3 秒。站点间复制通常依据站点链接的计划和复制间隔执行，并默认压缩跨站点复制数据以减少 WAN 流量；也可以通过站点链接选项启用站点间变更通知。

需要区分三个不同的时间参数：KCC 默认每 15 分钟重新计算一次拓扑；站点内变更通知默认使用 15 秒和 3 秒的延迟；站点间复制默认每 180 分钟执行一次。它们分别控制拓扑重算、站点内通知和站点间复制频率，不能互相替代。

#### 知识一致性检查器与 ISTG

KCC 自动生成的复制连接在目录中以 nTDSConnection 对象表示。连接对象是目标 DC 的 NTDS Settings 对象的子对象，描述从源 DC 到目标 DC 的单向入站复制关系，并记录源服务器、复制计划和传输方式。例如，若 B 向 A 复制，则代表该方向的连接对象位于 A 的 NTDS Settings 对象下。若要形成双向复制，通常需要分别建立两个方向的入站连接对象。

对于包含可写 DC 的站点，KCC 会在可写 DC 中自动选出一台担任站点间拓扑生成器（Intersite Topology Generator，ISTG）。ISTG 不是独立服务，也不是五种 FSMO 角色之一；它是由该 DC 上运行的 KCC 承担的站点间拓扑协调职责。站点内每台 DC 的 KCC 都负责本机的站点内连接，而被选中的可写 DC 还负责协调本地站点与其他站点之间的复制拓扑。

RODC 上的 KCC 始终为该 RODC 自身执行 ISTG 处理。若站点只有 RODC，这不属于可写 DC 的 ISTG 候选选举；若站点同时存在可写 DC 和 RODC，RODC 的自有处理也不会使它成为可写 DC 的 ISTG 候选。RODC 仍然只接收目录更新，不会像可写 DC 一样向其他 DC 发起出站复制。

ISTG 根据管理员配置的站点链接（Site Link）、开销、计划、传输方式及目录分区副本位置计算跨站点连接。它不会中转所有复制数据，也无法仅凭 IP 网络自动推断企业希望采用的复制拓扑，因此必须提供准确的站点链接和网络连通性信息。

ISTG 由 KCC 自动选择和维护，不应简单认为它永远是该站点最早部署的 DC。当前协议定义的选择机制会在当前 ISTG 不可用时切换候选服务器；若站点设置中的 `interSiteTopologyFailover` 未设置或为 0，默认故障切换间隔为 2 小时。可写 DC 的 ISTG 选举与 RODC 为自身执行的 ISTG 处理遵循不同规则。参见 [Microsoft Open Specifications：ISTG Selection](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/9681607e-617f-4059-85e1-f7486a069c8d)。

KCC 也可以根据需要手动触发拓扑重算。连接对象只描述目标 DC 的入站复制关系；实际目录数据由目标 DC 向源 DC 发起复制请求。



触发 KCC 并查询 ISTG

KCC 可以使用 *repadmin* 命令行工具按需触发。每个站点选出的 ISTG 是承担站点间拓扑生成职责的 DC；它运行的仍然是该 DC 上的 KCC，而不是一个可以单独启动的服务。因此，如果需要立即重新计算某个站点的站点间拓扑，应先确定该站点当前的 ISTG，再在该 DC 上触发 KCC。

要强制 KCC 在本地域控制器上重新计算入站复制拓扑，请运行：

```
repadmin /kcc
```

要强制 KCC 在远程域控制器 *coho-chi-adc01.cohovines.com* 上运行，请运行：

```
repadmin /kcc coho-chi-adc01.cohovines.com
```

如果远程 DC 是其所在站点的 ISTG，那么在该 DC 上执行 `repadmin /kcc` 也会触发它重新计算负责的站点间拓扑。若它不是 ISTG，则该命令只会触发该 DC 自身的 KCC 计算，不会替代该站点 ISTG 的工作。

`repadmin /istg` 用于查询站点间拓扑生成器，并不会强制运行 ISTG。要列出林中各站点的 ISTG，可以运行：

```
repadmin /istg
```

要查询指定域控制器所在站点的 ISTG，可以运行：

```
repadmin /istg coho-chi-adc01.cohovines.com
```

该命令返回的是指定 DC 所在站点当前选出的 ISTG，而不是在指定 DC 上启动 ISTG。命令语法与 KCC 的触发行为参见 [Microsoft：Repadmin /kcc](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc742173(v=ws.11)) 和 [Repadmin command reference](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc770963(v=ws.11))。

KCC 不会为整个林中的所有命名上下文（Naming Context，NC）建立一套完全相同的复制拓扑。它会根据每个 NC 的副本分布和可达性计算适用的连接关系：

- **架构 NC 和配置 NC**：这两个 NC 都是林范围的分区，所有 DC 都持有相应副本，因此它们的复制伙伴集合相同，通常可以使用相同的连接拓扑。两者仍是独立的 NC，目录更新和复制状态分别处理。
- **域 NC**：每个域都有自己的域 NC。该 NC 的拓扑取决于哪些 DC 持有该域的完整副本或 GC 部分副本。不同域的副本位置可能不同，因此各域 NC 的拓扑也可能不同。
- **应用程序 NC**：副本范围由该分区的配置决定，KCC 根据实际承载副本的 DC 生成相应拓扑。

一个连接对象可以承载源、目标 DC 共同持有的多个 NC 的复制，但这不表示这些 NC 合并成同一个分区。每个 NC 仍独立复制。因而，当一个站点中包含多个域时，各域 NC 会依据各自的副本位置生成拓扑；与此同时，站点中的 DC 还会复制林范围的架构和配置 NC。

#### KCC 自动生成站点内拓扑

在站点内，KCC 会为同一目录分区的可写 DC 生成双向环形拓扑，并在大型站点中增加快捷连接，以减少更新传播所需的跳数和延迟。这里的“双向”是指两个方向分别存在入站连接对象，而不是一个连接对象同时代表双向复制。

RODC 的复制方向不同：RODC 从可写 DC 接收目录更新，不向可写 DC 复制本地目录更改，因此不能简单地把 RODC 当作可写 DC 环形拓扑中的普通节点。

原书以同一 NC 的可写副本为例，说明通过快捷连接减少传播跳数的思路。对于八台 DC 组成的简单双向环，若没有额外连接，环上相对位置较远的 DC 之间可能需要经过四跳；KCC 可以增加快捷连接来缩短传播路径。原书所说的“三跳规则”应理解为历史设计示例中的拓扑目标，而不是所有环境下固定的连接数量或收敛保证。实际拓扑还取决于 DC 数量、NC 副本位置、RODC、网络可达性和故障状态。变更通知延迟也不能单独保证整个站点的端到端收敛时间。参见侧边栏“调整站点内复制变更通知延迟”。



调整站点内复制变更通知延迟

站点内复制默认使用变更通知机制。源 DC 在写入目录更改后，默认等待 15 秒再通知第一个复制伙伴；通知后续伙伴时，默认间隔为 3 秒。这些值控制的是**通知延迟**，不是 KCC 的拓扑更新周期，也不是站点链接的站点间复制间隔。它们不会直接决定实际数据传输所需时间，也不能单独保证端到端收敛时间。

通常应保留默认值。只有在测量确认通知延迟确实构成瓶颈，并充分评估额外复制负载后，才考虑调整。可按以下两种范围配置：

- **仅影响指定 DC**：在该 DC 的注册表中设置以下值。注册表值仅影响本机，并作用于该 DC 承载的所有 NC。
- **影响指定 NC 的所有副本 DC**：在配置命名上下文中该 NC 对应的 crossRef 对象上设置相应属性。属性会影响承载该 NC 副本的 DC。

如果您想在特定域控制器上设置这些值，请在 `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters` 项下创建或修改以下注册表值（`REG_DWORD` 类型）：

- 要更改在通知发起写入的第一个变更通知伙伴之前的等待时间，请设置 `Replicator notify pause after modify (secs)`。默认值为 15 秒。
- 要更改在通知发起写入的每个后续变更通知伙伴之后的等待时间，请设置 `Replicator notify pause between DSAs (secs)`。默认值为 3 秒。

如果您想针对某个给定命名上下文进行统一调整，请在该 NC 对应的 crossRef 对象上设置以下属性：

- `msDS-Replication-Notify-First-DSA-Delay`
- `msDS-Replication-Notify-Subsequent-DSA-Delay`

这会影响所有承载该 NC 副本的域控制器。也可以使用 `repadmin /notifyopt` 查看或调整指定 NC 的通知延迟，例如：

```
repadmin /notifyopt <DomainControllerName> dc=contoso,dc=com
repadmin /notifyopt <DomainControllerName> dc=contoso,dc=com /first:15 /sub:3
```

参见 [Microsoft：Modify the default intra-site DC replication interval](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/modify-default-intra-site-dc-replication-interval)。

##### 两台服务器

假设站点中最初只有一台可写 DC，即服务器 A。当服务器 B 被提升为同一域的第二台 DC 时，提升过程会从现有 DC 获取所需的目录分区副本。完成初始复制后，KCC 会为两个 DC 分别创建入站连接对象：服务器 B 可以从 A 拉取更新，服务器 A 也可以从 B 拉取更新。

这两个连接对象分别位于各自目标 DC 的 NTDS Settings 对象下，代表两个独立的复制方向。多个共同承载的 NC 可以使用这些连接对象，但每个 NC 的更新仍独立复制。这里描述的是拓扑形成后的逻辑关系，并非所有 Windows Server 版本中固定不变的提升步骤顺序。

##### 三台服务器

接着将服务器 C 提升为第三台 DC。假设初始复制伙伴选择了服务器 B。完成初始复制后，B 与 C 之间会形成相应的入站复制连接。随着配置 NC 中的服务器和 NTDS Settings 对象信息传播到其他 DC，服务器 A 和 C 都会获知新 DC 的存在。

KCC 随后根据当前可用的可写 DC 和目录分区副本位置重新计算拓扑，并为需要的方向创建连接对象，使三台 DC 形成环形复制关系。图中展示的是一个典型结果，而不是固定的创建顺序：连接对象的实际生成时间和具体伙伴选择取决于 KCC 计算时各 DC 已掌握的目录信息。

##### 四台服务器

服务器 D 加入后，假设它选择服务器 C 作为初始复制伙伴。完成初始复制后，D 与 C 之间会形成相应的入站连接对象。此时，原有的三台 DC 环形拓扑仍然存在，KCC 会在后续计算中根据新 DC 的加入调整连接关系。图 14-1 展示了新 DC 加入时的一种典型中间状态。




![Adding a fourth DC to a site](./image/14.%20Creating%20a%20Site%20Topology/httpatomoreillycomsourceoreillyimages1663492.webp)


图 14-1. 向站点添加第四台域控制器

当服务器 D 从 C 获取到最新的拓扑信息后，D 上的 KCC 会根据现有环形结构计算新的入站伙伴。在这一示例中，D 可能选择 B 作为另一个伙伴，以保持环形拓扑并减少传播跳数。随后，B 和 C 上的 KCC 也会根据新拓扑重新评估各自的连接对象；如果原有连接不再需要，KCC 可以删除或替换自动生成的连接。

图 14-2 展示了最终形成的一种四台 DC 环形拓扑。需要强调，连接对象的具体增删顺序并不是固定流程；KCC 会根据目录信息传播情况和当前拓扑持续调整自动生成的连接。




![Ring of four DCs](./image/14.%20Creating%20a%20Site%20Topology/httpatomoreillycomsourceoreillyimages1663493.webp)


图 14-2. 四台域控制器的环形拓扑

##### 八台服务器

当可写 DC 增加到八台时，单纯的双向环可能使相对位置最远的两个 DC 之间需要经过四跳。为减少更新传播跳数，KCC 可以在环上增加快捷连接。图 14-3 以服务器 H 和 D 为例，说明 KCC 可能增加跨环连接；随后还可能为服务器 B 和 F 等相距较远的节点增加连接。

这里的“三跳规则”是用于理解旧式环形拓扑设计的经验目标，不是 AD DS 对每个站点、每种目录分区都保证的固定规则。实际连接由 KCC 根据目录分区副本位置、可写 DC、网络可达性和当前故障状态计算。




![Ring of eight DCs](./image/14.%20Creating%20a%20Site%20Topology/httpatomoreillycomsourceoreillyimages1663494.webp)


图 14-3. 八个域控制器( Domain Controller ,DC)组成的环

仅增加 H 与 D 之间的快捷连接，仍可能无法缩短所有节点之间的传播路径。例如，服务器 B 和服务器 F 之间仍可能相隔四跳，KCC 因而可以继续增加连接。图中展示的是快捷连接减少传播跳数的原理，不应将其理解为 KCC 在所有八台 DC 环境中必然创建完全相同的连接集合。



##### 接下来会怎样？

现在再考虑同一站点中存在多个域的情况。例如，除了 *cohovines.com*，还加入同一林中的 *contoso.com* 或子域 *europe.cohovines.com*。此时，KCC 仍然按照目录分区的副本范围计算拓扑：

- 架构 NC 和配置 NC 是林范围分区，所有 DC 都持有它们的副本，因此它们的复制伙伴集合相同。
- 每个域 NC 只在持有该域完整副本或 GC 部分副本的 DC 之间复制，因此不同域的 DC 集合和拓扑可能不同。
- 应用程序 NC 根据其配置的副本范围建立自己的拓扑。

同一连接对象可以用于复制两个端点共同持有的多个 NC，但每个 NC 的更新和复制状态仍然独立。因此，不能把“同一站点中有多个域”理解为所有 DC 都会互相复制所有域的完整数据。

#### 站点链接：站点间拓扑的基本构建块

站点链接（Site Link）是管理员在 AD DS 中创建的逻辑对象，用于描述哪些站点可以通过指定的站点间传输方式进行复制。一个站点链接可以包含两个或多个站点；同一链接中的站点被视为通过相同类型的网络、以相同的相对开销相互连接。若链接包含多个站点，AD DS 会将它们视为逻辑上的网状连接，而不是要求数据包经过某一台指定服务器。

站点链接不要求对应一条专用物理线路，也不必逐一映射网络中的路由器或每一段 WAN 链路。实际执行 RPC 复制的源、目标 DC 必须具备端到端网络可达性；底层数据包可以经过多个路由器或 WAN 网段。站点链接只是向 KCC 描述逻辑连通性和复制策略，不会建立 IP 路由，也不能替代 DNS、网络路由或防火墙配置。

站点链接的配置包括名称、成员站点、开销（Cost）、复制计划（Schedule）、复制间隔（Replication Interval）和传输方式。传输方式由站点链接所在的 Inter-Site Transports 容器决定。复制间隔与计划不是同一个设置：计划定义允许复制的时间窗口，间隔定义在允许窗口内多频繁地发起站点间复制。

- **名称**

  站点链接的标识名称。

- **成本**

  站点链接的整数权重，表示该链接相对于其他现有链接的优先级。成本越低越优先；成本越高越不优先。

- **计划**

  定义站点链接允许承载站点间复制流量的时间窗口。若一条复制路径经过多个站点链接，路径的可用时间取决于这些链接计划的重叠部分。

- **复制间隔**

  定义计划允许复制期间，站点间复制发起的频率。默认值为 180 分钟，最小值为 15 分钟。间隔越短，目录更新延迟通常越低，但 WAN 复制流量也会增加。

- **传输方式**

  由站点链接所在的 Inter-Site Transports 容器决定。现代部署应使用 IP（RPC over IP）；SMTP 仅用于理解历史环境，不建议用于新建站点链接。

##### 成本

站点链接开销是管理员配置的相对权重，用于比较可用的目录复制路径。对于允许传递的路径，KCC 会将路径中各站点链接的开销相加，并结合目录分区的副本位置、传输方式和计划等条件选择适用路径。开销越低，路径通常越优先；但它不是实际网络延迟、带宽或费用的直接测量值，也不会改变 IP 路由器的转发决策。

KCC 按目录分区计算复制拓扑，因此不同 NC 可能使用不同的 DC 和复制路径。若两个站点之间只有一条适用路径，单独调整该路径的开销通常不会改变当前选择，但可能影响未来增加站点、站点链接或副本时的拓扑计算。参见 [Microsoft Learn：Determining the Cost](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/determining-the-cost)。

##### 计划( Schedule )

站点链接计划定义该链接允许承载复制流量的时间窗口。若 KCC 计算出的站点间路径经过多个站点链接，路径可用时间取决于这些链接计划的交集；如果相关链接没有重叠的可用窗口，就无法按该路径发起复制。

计划控制的是复制何时可以发起，并不等同于复制间隔。复制间隔定义在可用窗口内多久发起一次复制。例如，计划每天只允许在 02:00 至 04:00 复制，而间隔为 30 分钟，则该窗口内最多可按 30 分钟的频率发起复制。计划结束时，已经开始的复制操作不一定会立即中断；但不能据此假设复制一定能在窗口结束前完成，实际结果仍取决于数据量、链路状态和复制错误。

域控制器内部以 UTC 保存时间，而站点链接计划按配置时使用的站点本地时间显示。跨时区管理时，应核对计划在各站点显示的实际时间。参见 [Microsoft Learn：Determining the Schedule](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/determining-the-schedule) 和 [Determining the Interval](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/determining-the-interval)。

##### 传输

站点链接对象可以指定两种传输类型：

- **IP（RPC over IP）**：通过 IP 网络使用远程过程调用（Remote Procedure Call，RPC）进行目录复制。早期资料有时将其称为 DS-RPC。
- **SMTP（ISM-SMTP）**：站点间消息传递（Inter-Site Messaging）使用简单邮件传输协议（Simple Mail Transfer Protocol，SMTP）承载目录复制消息。

使用 IP 站点链接时，域控制器通过 RPC over IP 进行站点间复制。这是现代 AD DS 环境中标准且推荐的传输方式。复制连接的源、目标 DC 必须能够通过底层 IP 网络互相访问，并满足 RPC、DNS、Kerberos 和防火墙要求。

历史上的 AD DS 还支持 SMTP 站点链接，但其功能范围有限，并且需要企业证书颁发机构（CA）。Microsoft 已明确表示，SMTP 复制将在未来版本的 AD DS 中停止支持，因此不建议新建 SMTP 站点链接。下文保留相关机制，是为了帮助理解旧环境和协议限制，不应将其作为现代部署方案。

SMTP 站点链接（原书也称 SMTP Connector）使用 ISM-SMTP 传输，允许伙伴域控制器（Domain Controller，DC）将目录复制消息封装后，通过电子邮件形式相互发送。在此场景中，Active Directory 假定两个站点之间已经具备底层 SMTP 邮件传输机制；如果没有，就必须先建立该机制。邮件路由由现有的邮件基础设施负责。由于 SMTP 传输依赖底层邮件系统进行异步投递，站点链接上的复制计划并不直接控制邮件何时送达；实际传输时间还取决于邮件系统自身的队列和投递策略。

SMTP 复制消息使用证书进行签名和加密。每台参与复制的域控制器都必须在本地拥有唯一的 X.509 证书及其私钥，并且证书必须由参与复制的 DC 共同信任的根 CA 签发。证书类型必须是 **Domain Controller Replication** 或 **Directory Email Replication**。如果组织部署了企业证书颁发机构，并已发布相应证书模板及配置自动注册，则可以通过证书自动注册获取证书。否则，应按照证书要求从受信任的 CA 申请并安装。参见 [Microsoft Open Specifications：[MS-SRPL] Certificate Formats](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-srpl/b35a98df-3a5e-43e0-9cdb-d35eb927e80c)。

> **注意**：SMTP 不是通用的目录复制传输机制。[MS-SRPL] 将其限定为承载 DRS Remote Protocol 中的 `IDL_DRSGetNcChanges` 请求和响应消息，不能承载任意 DRS RPC 调用。Microsoft 当前的站点链接设计指南列出，SMTP 可用于复制配置 NC、架构 NC 和应用程序目录分区，但不支持两个持有完整可写副本的 DC 之间复制域 NC。协议规范进一步说明：对于域 NC，SMTP 只支持可写主副本 DC 与该域 GC 部分副本之间，或两个 GC 部分副本之间的有限复制；不能用于同一站点内的 DC 复制，也不能用于两个都持有该域完整可写副本的 DC 之间。SMTP 因此不能替代常规域分区的 RPC over IP 复制。具体限制参见 [Microsoft Open Specifications：[MS-SRPL] Applicability Statement](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-srpl/9b72f83c-5674-4552-99a0-01381ce69fe9) 和 [Microsoft Learn：Creating a Site Link Design](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/creating-a-site-link-design)。

##### ISTG 何时介入

站点间拓扑由 ISTG 协调，KCC 会针对每个目录分区构造跨站点的生成树。与站点内环形拓扑不同，站点间拓扑通常以生成树为基础，每个目录分区在两个站点之间通常只需要一条适用的站点间复制连接，通常不会像站点内拓扑那样增加大量快捷连接。

KCC 会在后续计算中响应站点链接开销、计划、DC 可用性和目录副本位置的变化，并调整自动生成的连接。管理员手动创建或修改过的连接对象不会由 KCC 自动改写，因此手动干预可能削弱故障切换和自动重算能力。

#### 站点链接桥：站点间拓扑的第二个构建块

默认情况下，同一传输方式下的所有站点链接都允许传递连接，“桥接所有站点链接”（Bridge All Site Links）选项处于启用状态。此时，系统会自动将这些站点链接视为一个可传递的逻辑范围，不需要为默认桥接单独创建站点链接桥对象。

如果底层网络不是完全可路由的，自动桥接可能使 KCC 推导出物理网络无法支持的跨站点连接。此时，应根据实际网络可达性禁用自动桥接，并创建明确的站点链接桥，限定哪些站点链接可以组合成传递路径。对于完全可路由的网络，Microsoft 通常建议保留默认桥接；如果确实需要限制复制流量，也可以基于明确的设计理由规划桥接范围。

站点链接桥不会建立物理网络连接，不会创建 IP 路由，也不会让中间站点的 DC 自动成为复制中继。它只向 KCC 描述哪些站点链接可以传递组合，KCC 仍会根据目录分区副本位置、链路开销和可达性选择实际的源、目标 DC。

考虑图 14-4 中的示例拓扑。假设已禁用“桥接所有站点链接”，并且底层网络允许 Chicago 与 New York 的 DC 直接进行 IP 通信。Chicago-Denver 和 New York-Denver 两条站点链接本身并不意味着目录更新必须由 Denver 的 DC 转发。

如果 Denver 站点没有承载待复制 NC 的 DC，站点链接桥可以让 KCC 将这两条链接组合为一条逻辑传递路径，并在满足开销、计划和网络可达性条件时，为 Chicago 与 New York 的 DC 生成直接复制连接。反之，如果 Denver 站点中有承载该 NC 的 DC，KCC 通常会优先考虑通过该副本进行复制；此时站点链接桥不一定会被用于建立 Chicago 与 New York 的直接连接。

![Site link bridging scenario](./image/14.%20Creating%20a%20Site%20Topology/httpatomoreillycomsourceoreillyimages1663495.webp)

图 14-4. 站点链接桥场景

现在您已经了解了站点链接与站点链接桥的工作方式,接下来我们来看如何设计站点及其复制链接。

##### 桥头服务器的自动选择

桥头服务器（Bridgehead Server）是某个 AD 站点中负责与其他站点的 DC 进行目录分区复制的 DC。它不是 IP 路由器，也不是站点链接本身。实际复制连接的源、目标 DC 由 KCC 生成；桥头服务器只是其中承担站点间复制端点角色的 DC。

桥头服务器按目录分区和传输方式选择。某个站点中，只有持有相应 NC 副本的 DC 才是该分区的候选服务器；同一个站点可以针对不同 NC 使用不同的桥头服务器，也可能有多个 DC 承担站点间复制。不要把“一个站点”理解为“全林只有一台桥头服务器”。

通常应让 KCC 自动选择桥头服务器。Microsoft 强烈建议不要随意指定首选桥头服务器（Preferred Bridgehead Server），因为管理员可能选中不承载所需 NC 的 DC，或指定的服务器离线后导致复制无法正常切换。KCC 已具备桥头服务器故障后的重新选择能力。只有存在明确的网络或安全约束，并且已经验证备用路径时，才应考虑人工指定。参见 [Microsoft：Troubleshoot Event ID 1311 messages](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/troubleshoot-event-id-1311-messages)。

##### 补充原理：Site Link 与实际复制连接

AD 站点拓扑涉及三个层次：管理员配置的网络逻辑模型、KCC 计算的复制连接、底层实际网络通信。理解这些层次，比记忆某个站点链接的默认开销更重要。

![站点链接桥与实际 DC 复制连接](./image/diagrams/ad-site-link-replication.svg)

*补充示意图：站点 A 与 C 承载同一个 Domain NC，站点 B 不承载该 NC。假设站点链接允许传递、复制计划兼容且端到端 RPC 可达，KCC 可以在 A 和 C 的适用 DC 之间建立连接，不需要 B 的 DC 转发该域的目录更新。*

在示例中，Site Link A—B 的开销为 100，B—C 的开销为 150。两条链接在允许传递时构成总开销 250 的逻辑路径。如果 B 没有该 NC 的副本，且其他条件满足，A 与 C 可以直接建立该 NC 的复制关系。B 可以是底层网络经过的中间位置，却不是该分区的复制中继服务器。若 B 也承载相同 NC，计算结果可能选择通过 B 上的副本逐步传播目录更新。

| 对象或机制 | 所描述的内容 |
| --- | --- |
| Site / Subnet | 网络位置与逻辑站点归属 |
| Site Link | 站点之间的逻辑连接、开销、计划及间隔 |
| Site Link Bridge | 多条站点链接可传递的连通性范围 |
| KCC / ISTG | 根据适用规则计算复制拓扑 |
| Bridgehead Server | 实际承担特定站点间复制连接的 DC |
| Connection Object | 目标 DC 的入站复制关系 |
| DRS 复制协议 | 目标 DC 向源 DC 请求并接收目录更新 |

连接对象位于目标 DC 的 NTDS Settings 对象下，fromServer 引用源 DC 的 NTDS Settings 对象。连接表示从源到目标的数据传播方向，实际增量请求通常由目标发起。双向复制关系通常需要两个方向的入站连接，不能因为看到一个连接对象就认定反向关系也已建立。

Bridge all site links 默认允许同一传输范围内的站点链接传递。对于并非完全可路由的网络，需要根据真实连通性配置传递范围，避免 KCC 计算出底层网络无法支持的连接。Site Link Bridge 不会创建路由，也不负责传输数据。若中间站点不承载待复制 NC 的副本，桥接路径可能使两端 DC 建立直接复制连接；若中间站点承载该 NC 的副本，KCC 通常会优先使用该副本作为复制伙伴。

KCC 的拓扑计算周期、站点内变更通知延迟、站点间复制间隔，以及实际更新传输耗时是不同的时间概念。临时触发拓扑计算也不等于立刻完成所有 NC 的数据同步。

参考：[Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts)、[Setting Site Link Properties](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/setting-site-link-properties)。

### 14.2. 为复制设计站点和链接

设计复制拓扑时，应同时考虑 WAN 带宽、复制数据量和允许的目录同步延迟。站点的用途也不限于目录复制：客户端可借助站点定位合适的域控制器、DFS 资源及其他支持站点感知的应用服务。原书举出的例子还包括 System Center Configuration Manager 分发点和 Exchange 邮件路由。本节介绍站点及站点链接的规划过程。



#### 步骤 1:收集网络的背景数据

规划站点与广域网（WAN）拓扑之前，应收集现有网络基础设施的信息，包括办公地点、数据中心、各地点之间的网络连接、带宽、延迟及可靠性。这些信息是后续设计站点和复制路径的基础。

同时记录每个位置对应的 IP 子网，并核对实际路由与网络可达性。

#### 第 2 步：规划域控制器的位置

规划域控制器所在位置时，需要同时确定哪些站点需要本地目录服务，以及每个站点需要多少 DC 才能满足容量和可用性要求。

##### 将域控制器放在何处

域成员通过 IP 地址与 AD 子网配置确定所属站点。客户端定位 DC 时，通常优先选择满足条件的本地站点域控制器。如果本地没有可用的 DC，DC Locator 会根据可用的站点及 DNS 信息发现其他合适的服务器。有关具体定位机制，请参阅《Active Directory》第 2 卷第 8 章。

是否需要在某个站点为某一域部署本地 DC，可以根据以下条件判断：

- 站点到特定域的链路速度不足以满足登录需求。
- 站点的链路速度或许足以满足登录需求，但对于特定域，你不希望通过这些链路进行身份验证。
- 站点中存在需要域控制器快速响应的应用程序（如 Exchange）。
- 你有总体业务要求，需确保无论 WAN 链路状态如何，该站点中的身份验证和目录( Directory )信息始终可用。

还需要结合站点中的终端数量、身份验证请求量及应用程序对目录服务的依赖程度进行评估。如果 WAN 链路长期承担大量目录查询和登录流量，本地部署 DC 可能改善访问延迟并减少对远程链路的依赖。

##### 应有多少台域控制器

确定在一个站点中放置多少台 DC 从来都不是易事。如果你有一台 Windows 服务器已为 500 名重度用户提供服务，并接近其负载极限，它还能同时快速地对另外 100 名用户进行身份验证吗？性能强大的服务器可以同时验证数百或数千名用户，但即使这类服务器，如果已经负载很重，也会不堪重负。

有些情况很难准确评估，例如基于 LDAP 的应用程序使用 DC 所带来的影响。通常，你并不了解某个给定应用程序使用目录的具体方式，因此最终只能在需要多少台 DC 的问题上采取“观望”态度，并希望使用率不会高到让用户察觉到任何性能问题。

> **注意**：Exchange 是需要评估本地 GC 部署的应用程序示例。Exchange 2013 的历史容量规划指南曾使用活动邮箱服务器核心数与 GC 核心数的比例估算容量；这是特定版本的 sizing guidance，不能作为所有 Exchange 版本的通用公式。当前 Exchange Server 部署应按对应版本的支持要求和架构指南规划：例如 Exchange Server 2019/Subscription Edition 要求安装站点至少包含一台可写 DC，且该 DC 同时是 GC；应用程序对 GC 的响应延迟和可用性要求也应纳入站点规划。参见 [Microsoft：Exchange 2013 Sizing and Configuration Recommendations](https://learn.microsoft.com/en-us/exchange/exchange-2013-sizing-and-configuration-recommendations-exchange-2013-help)、[Exchange Server system requirements](https://learn.microsoft.com/en-us/exchange/plan-and-deploy/system-requirements) 和 [Planning Global Catalog Server Placement](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/planning-global-catalog-server-placement)。

要明确决定一个站点( Site )中需要多少台域控制器( Domain Controller ,DC )，通常唯一的方法就是先尝试最佳实践和推荐指南，然后随着模式逐渐清晰，再根据实际情况调整实际数量。这样，你应当能够自行判断可能需要多少台 DC 用于身份验证和其他用途。

在规划域控制器部署时，重要的是预先定义你将使用什么标准来判断站点中是否应增加一台域控制器。这通常取决于性能指标，例如平均 CPU 利用率或磁盘利用率。

##### 将域控制器放置在多个站点中

每台 DC 在 AD DS 中只能属于一个站点，但它可以为其他站点的客户端提供 DC Locator 服务。DC Locator 优先选择客户端所在站点中、承担相应服务角色的 DC 或 GC。如果客户端所在站点没有同域 DC 或 GC，其他站点中距离该客户端网络位置较近、且提供相同角色的服务器可以注册该站点专用的 DNS SRV 记录。这种机制称为自动站点覆盖（Automatic Site Coverage）。

自动站点覆盖影响的是 DC Locator 使用的 DNS 注册记录，不会把 DC 对象移动到另一个站点，也不会改变其实际复制站点。可写 DC 可以根据网络拓扑为没有相同服务角色 DC 或 GC 的站点注册站点专用记录；RODC 默认只为自身所在站点注册站点专用记录，不会自动覆盖其他站点。若组织需要控制覆盖范围，可通过 Netlogon 的 `AutoSiteCoverage`、`SiteCoverage`、`GcSiteCoverage` 等设置调整。需要注意，域控制器记录、GC 记录和应用程序目录分区记录有各自的覆盖设置，不能把它们当成同一个开关。

> **注意**：可以在需要覆盖其他站点的可写 DC 上设置 `HKLM\SYSTEM\CurrentControlSet\Services\Netlogon\Parameters` 下的 `SiteCoverage`（`REG_MULTI_SZ`）值，列出该 DC 应为其注册站点专用 DC Locator 记录的站点名称。若要配置 GC 覆盖范围，应使用相应的 `GcSiteCoverage` 设置。手动配置前，应确认目标站点与该 DC 之间的网络连通性、优先级和故障切换行为。

通常应优先使用自动站点覆盖，并仅在存在明确的资源定位或故障切换要求时才手动配置覆盖范围。参见 [Microsoft：Optimize domain controller location](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/optimize-dc-location-global) 和 [MS-ADTS：DNSRegistrationSettings](https://learn.microsoft.com/en-us/openspecs/windows_protocols/MS-ADTS/76bc11f0-8bc2-4d6c-a643-328f479aae1b)。



#### 步骤 3:设计站点

可以从现有网络图出发，为各个物理位置绘制初步站点结构并命名。例如，50 个 WAN 位置可以先列为候选站点，再根据网络连接质量、客户端分布、DC 部署计划和站点感知应用的需求决定是否合并。并非每个办公地点都必须建立独立站点：如果某个地点不需要本地 DC，也没有应用依赖独立站点对象，可以将其子网关联到网络连接质量和带宽最合适的现有站点。



> **注意**：绘制 Active Directory 拓扑时，站点通常用椭圆形表示。

AD DS 站点由一个或多个 TCP/IP 子网组成，这些子网之间应具有快速、可靠的网络连接。一个站点可以包含多个子网，也可以承载来自多个域的 DC；同一个域也可以分布在多个站点中。每台 DC 在林中只属于一个站点，客户端则根据其 IP 地址与 AD 子网对象的关联关系确定站点归属。

原书以约 10 Mbps 的局域网连接作为历史示例；当前 Microsoft 站点设计指南则以子网之间的往返网络延迟作为参考：往返延迟约 10 毫秒或更低时，可以考虑将这些子网放在同一站点；延迟更高时，通常应考虑划分不同站点。这个数值是设计参考，不是协议硬性阈值；即使网络延迟较低，组织也可以为了控制站点感知应用的流量而选择分开建站点。实际规划还应结合带宽、丢包率、可靠性和业务需求。参见 [Microsoft Learn：Creating a Site Design](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/creating-a-site-design)。

通过较慢或不稳定链路连接的地点，通常更适合划分为独立站点。如果将这些地点归入同一个站点，站点内复制的变更通知和拓扑机制可能产生不符合 WAN 设计目标的流量。划分为不同站点后，可以使用站点链接的开销、计划及桥头服务器选择等机制控制跨站点复制。实际桥头服务器和连接数量由各目录分区的拓扑需求决定，并不固定为两台服务器。

可以将物理位置作为初始规划依据，再根据是否需要隔离复制、资源定位和站点感知应用的流量决定哪些位置应形成独立站点。

> **注意**：数据中心之间的高速链路是一个常见例外。有些组织部署了多个物理上独立的数据中心，但这些数据中心在网络上属于同一个逻辑位置。在这种情况下，将它们表示为同一个 AD DS 站点可能更合适。

#### 步骤 4：创建站点链接

完成站点规划后，需要确定站点之间的逻辑连接关系。每个需要参与站点间复制的站点都必须包含在适用的站点链接中，而且站点链接图必须连通，不能留下孤立站点。站点链接应体现实际网络可达性及复制需求，并根据链路容量、允许的同步延迟和业务时间窗口配置复制开销、间隔与计划。创建自定义站点链接后，还应检查该站点是否仍然属于默认的 Default-First-Site-Link；如果不再需要默认链接，应将其移除，避免 KCC 同时依据默认链接和新链接计算出非预期路径。参见 [Microsoft Learn：Creating a Site Link Design](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/creating-a-site-link-design)。

一个站点链接可以包含两个或多个站点；只有当这些站点确实具有相同的传输方式、相对开销、复制计划和复制间隔时，才适合放在同一个链接中。若各站点的链路质量或复制策略不同，应拆分为不同站点链接。将每个链接限制为两个站点通常更容易阅读和维护，但这是一种管理选择，不是 AD DS 的技术限制。

站点链接应采用便于识别参与站点的命名约定。例如，两个站点之间的链接可以命名为 *SiteA-SiteB*，并在描述属性中使用反向顺序 *SiteB-SiteA*。这样，在 Active Directory Sites and Services 中按名称或描述排序时，都能较容易识别站点之间的连接关系。

站点链接开销应使用统一的相对尺度。例如，可以根据中心站点与分支站点的网络等级设定开销，也可以根据底层链路质量制定一致的成本模型。开销用于比较可选的拓扑路径，并不会直接改变 IP 路由。如果两个站点之间只有唯一可用的复制路径，调整其开销通常不会产生新的可选路径。

> **注意**：站点链接开销是相对权重，不是对实际网络延迟的直接测量。Microsoft 建议综合考虑链路带宽、可用性、延迟和费用来设置开销，并提供了基于 WAN 带宽的参考值。原书随后介绍的 Method C 是一种估算方法，不是 AD DS 协议规定的唯一算法。参见 [Microsoft Learn：Determining the Cost](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/determining-the-cost)。

复制间隔以分钟为单位定义，常见配置范围为 15 分钟至一周。选择间隔时，应结合允许的目录更新延迟与 WAN 负载。如果实际更新量很小，延长间隔未必能够显著降低流量，却可能增加目录副本之间的不一致时间。

复制计划用于定义站点间复制允许发起的时间窗口。已开始的复制操作不一定会在窗口结束时立即中断，因此制定计划时还应考虑复制数据量及链路容量。该配置适合需要避开业务高峰或链路不可用时段的网络。



#### 步骤 5：创建站点链接桥

默认情况下，同一传输方式下的站点链接是可传递的，通常无需额外创建站点链接桥。对于完全可路由的网络，建议保留“桥接所有站点链接”选项。

如果底层网络并非完全可路由，或组织需要控制跨防火墙、隔离网络区域的复制流量，则应先禁用自动桥接，再根据真实网络可达性和预期复制边界创建明确的站点链接桥。这样可以避免 KCC 根据逻辑传递关系计算出物理网络无法支持的 DC 复制连接。创建桥接时，桥中的站点链接必须通过共同站点形成可传递路径；若链接之间没有共同站点，就无法组成有效的桥接路径。创建桥接前，还应核对桥接范围内站点之间是否存在端到端网络路由，以及相应目录分区的副本是否位于预期的 DC 上。

### 14.3. 设计示例

在考虑了这五个步骤之后，让我们再次审视上一章中的三个示例，看看它们的站点拓扑将需要哪些要素。

#### Tailspin Toys

Tailspin Toys 是一家在北美拥有约 3,000 名员工的组织。Tailspin Toys 各位置分布着约 4,000 台客户端计算机和数百台服务器。办公人员分布在美国和加拿大的多个城市以及居家办公地点。制造业务在墨西哥开展。



##### 第 1 步:收集网络背景数据

Tailspin Toys 网络相对现代化,与美国和加拿大所有办事处之间均具有快速可靠的连接。一些制造工厂的连接可靠性较低。所有制造站点均被视为业务关键型站点,并且必须能够在发生网络中断时独立运行一段时间。

该组织的主数据中心位于旧金山。灾难恢复站点位于亚特兰大。网络拓扑如图 14-5所示。




![Tailspin Toys wide area network topology](./image/14.%20Creating%20a%20Site%20Topology/httpatomoreillycomsourceoreillyimages1663496.webp)


图 14-5. Tailspin Toys 广域网( Wide Area Network ,WAN )拓扑



##### 第 2 步:规划域控制器( Domain Controller ,DC)位置

根据图 14-5中的网络图以及历史网络性能信息,Tailspin Toys 决定将可写域控制器放在其旧金山和亚特兰大数据中心,以便为美国各地办事处中的客户端以及数据中心中托管的应用程序提供服务。

鉴于制造运营的关键性、公司策略以及 WAN 可靠性,每个制造站点都放置一台只读域控制器( Read-Only Domain Controller ,RODC)。该 RODC 配置为缓存该站点中所有用户、服务帐户和计算机的密码。

> **安全设计补充**：这里的“缓存该站点中所有用户、服务账户和计算机密码”是案例中的特定设计假设，不应当作为所有 RODC 部署的默认建议。新建 RODC 默认不会缓存用户凭据；应通过密码复制策略（Password Replication Policy，PRP）仅允许确实需要在 WAN 中断时本地登录或运行服务的账户缓存密码。服务账户只有在业务明确要求其在断网时继续完成身份验证时才应纳入允许列表；高权限账户应保留在 Denied RODC Password Replication Group 中，该拒绝列表优先于允许列表。若需要离线登录，用户账户和计算机账户的密码都必须已缓存，并且账户通常需要在可联系可写 DC 时至少成功登录一次，或由管理员预先填充凭据。可使用 `repadmin /prp view <RODCName> allow` 检查允许缓存的对象，使用 `repadmin /prp view <RODCName> deny` 检查拒绝缓存的对象，并使用 `repadmin /prp view <RODCName> reveal` 检查实际已缓存凭据的账户。若 RODC 遗失或被盗，应根据事件响应流程重置该 RODC 已缓存的用户和计算机账户密码；删除被盗 RODC 的计算机对象时，管理工具可以列出并重置这些账户。参见 [Microsoft：Active Directory Security Groups—Allowed RODC Password Replication](https://learn.microsoft.com/en-us/windows/security/identity-protection/access-control/active-directory-security-groups)、[Review the removal of the default members from the Denied RODC Password Replication Group](https://learn.microsoft.com/en-us/services-hub/microsoft-engage-center/health/remediation-steps-ad/review-the-removal-of-default-members-from-the-denied-rodc-password-replication-group) 和 [Microsoft：Repadmin /prp](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc835090(v=ws.11))。



##### 第 3 步:设计站点

Tailspin Toys 当前未使用任何既具有站点感知( site-aware )能力、又部署到没有域控制器的站点中的应用程序。因此,为每个托管域控制器的位置创建站点对象( Site Object )和相应子网。旧金山站点还配置了美国各个分支办事处的子网对象( Subnet Object )。

##### 步骤 4：创建站点链路( Site Link )

图 14-6 展示了 Tailspin Toys 林的站点链路拓扑。表 14-1 展示了站点链路配置。每条通往 San Francisco 的连接都配置了一条站点链路。由于每个站点只有一条路径，站点链路开销并不重要。每条站点链路都分配了标准化的开销值。数据中心之间的所有链路开销均设为 100。数据中心与分支站点之间的所有链路开销均设为 200。




![Tailspin Toys site topology](./image/14.%20Creating%20a%20Site%20Topology/httpatomoreillycomsourceoreillyimages1663497.webp)


图 14-6. Tailspin Toys 站点拓扑



表 14-1. Tailspin Toys 站点链路

| 包含的站点 | 名称 | 描述 | 开销 | 复制间隔 | 计划 |
| --- | --- | --- | ---: | --- | --- |
| San Francisco — Atlanta | San Francisco-Atlanta | Atlanta-San Francisco | 100 | 15 分钟（已启用更改通知） | 始终 |
| San Francisco — Mexico City | San Francisco-Mexico City | Mexico City-San Francisco | 200 | 180 分钟 | 始终 |
| San Francisco — Ciudad Juárez | San Francisco-Ciudad Juárez | Ciudad Juárez-San Francisco | 200 | 180 分钟 | 始终 |
| San Francisco — Chihuahua | San Francisco-Chihuahua | Chihuahua-San Francisco | 200 | 180 分钟 | 始终 |

如表 14-1 所示，San Francisco 与 Atlanta 数据中心之间的高速链路启用了站点间变更通知，以减少等待下一个计划复制周期的时间。变更通知可以缩短复制启动延迟，但不能保证两个数据中心中的 DC 始终保持实时或近乎同步；实际传播仍受网络可用性、负载和复制错误影响。制造站点的 RODC 对目录更新的实时性要求相对较低，因此案例将这些站点链接的复制间隔设置为每三小时（180 分钟）一次。

####  Contoso College

Contoso College 是一所高等教育机构,拥有约 3,500 名员工、30,000 名学生和 5,000 台计算机。所有用户和计算机均位于同一园区内。园区设有一个由中央 IT 组织管理的中央数据中心。为了提供集中化、可持续且可分布的目录服务,中央 IT 正在部署一个 Active Directory 林,以支持自动管理的用户帐户和组,并支持委派管理员获得可自行管理其资源的组织单位( Organizational Unit ,OU)。

##### 步骤 1:收集网络背景数据

Contoso College 园区由多栋建筑组成,所有建筑均通过高速光纤电缆连接到中央数据中心。中央数据中心是一个物理安全设施,配备备用电源。

##### 步骤 2:规划域控制器位置

由于整个 Contoso College 园区实际上是一个连接良好的单一局域网( Local Area Network ,LAN),因此可写域控制器( Domain Controller ,DC)将部署在中央数据中心。网络其他位置不再部署域控制器。

##### 步骤 3:设计站点

Contoso College 的林将是一个单站点林,所有域控制器均位于默认站点中。

##### 步骤 4:创建站点链接

由于该林为单站点林,因此无需创建任何站点链接( Site Link )。

#### Fabrikam

Fabrikam 是一家全球性大型组织，在全球 100 多个站点( Site )拥有超过 250,000 名员工和计算机。公司全球总部( Headquarters ,HQ )位于芝加哥。另有四个主要站点连接到总部，而较小的分支机构( Branch Office )则连接到这些主要站点：亚太地区、北美地区、南美地区和欧洲地区。小型站点通过速率从 64 kbps 到 T1 的链路连接到枢纽站点( Hub Site )；枢纽站点本身则通过各种更高速率的链路连接到总部。一些枢纽站点之间也相互连接。



##### 第 1 步：收集网络的背景数据

图 14-7 显示了 Fabrikam 网络拓扑( Network Topology )的高层概览。数据中心( Datacenter )之间的链路可靠，但有时会饱和。欧洲、亚太和芝加哥区域数据中心之间存在多条路径。通往南美分支机构以及亚洲部分办公地点的广域网( Wide Area Network ,WAN )链路通常缓慢、饱和且不可靠。这些站点通常还包含制造运营等业务关键功能。




![Fabrikam network topology](./image/14.%20Creating%20a%20Site%20Topology/httpatomoreillycomsourceoreillyimages1663498.webp)


图 14-7. Fabrikam 网络拓扑

Fabrikam 经常开设和关闭办公地点，并且由于拥有 100 多个办公地点，网络的子网( Subnet )布局经常变化。为处理此问题，Active Directory 团队每天晚上会从网络团队收到一个包含子网及其关联位置的逗号分隔值( Comma-Separated Values ,CSV )文件。自动化脚本会处理该 CSV 文件，并确保 Active Directory 子网信息与网络团队的数据匹配。



##### 第 2 步：规划域控制器( Domain Controller ,DC )位置

Fabrikam 计划在每个区域数据中心以及总部数据中心部署可写域控制器。案例将 PDC 模拟器（PDC Emulator）这一域级 FSMO 角色放在芝加哥，因为该数据中心在网络上较为居中。PDC 模拟器并不是站点角色；其位置应结合密码变更验证、时间服务、旧式应用依赖和跨站点网络可用性综合考虑，不能仅凭地理中心位置决定。

如果分支机构满足以下任一条件，案例会考虑部署只读域控制器（Read-Only Domain Controller，RODC）：

- 站点中至少有 100 台计算机。
- 站点本地托管了与 LDAP 集成的应用程序，并且 WAN 链路不够可靠，或速度不足以满足应用程序的需求。
- 站点中开展制造运营等业务关键活动。

其中“至少 100 台计算机”是 Fabrikam 案例采用的内部部署门槛，不是 Microsoft 对所有组织的通用要求。实际是否部署 RODC，应根据本地身份验证需求、物理安全、WAN 可靠性、密码复制策略（PRP）和运维能力评估。

##### 步骤 3:设计站点

Fabrikam 在整个企业中部署了大量可感知 Active Directory 的应用程序，并采用自动化流程管理子网（Subnet）对象。由于这些应用程序需要根据站点信息定位资源，Fabrikam 决定为每个物理位置创建对应的站点对象，即使该位置本地没有 DC。这里是 Fabrikam 根据应用需求作出的设计选择，并不意味着所有组织都必须为每个办公地点创建独立站点。

##### 步骤 4:创建站点链路

站点链接拓扑将依据图 14-7 所示的 WAN 逻辑连通性进行设计，但不需要逐一复制底层网络中的每条物理线路或路由器跳数。站点链接描述的是 KCC 可以使用的逻辑路径和复制策略，实际数据包仍由 IP 网络路由。数据中心之间的站点链接将启用变更通知（Change Notification），以降低等待下一复制周期的时间；其余 WAN 链路则根据可靠性、容量和业务同步要求设置不同的复制间隔与计划。

开销属性（Cost Attribute）将与站点链路速度关联，以反映部分位置之间存在的多条路径。原书采用 Method C 计算站点链接开销；图 14-8 中的公式使用 38 400 000 000 bit per second（bps，约 38.4 Gbps）作为参考带宽。这个数值是该估算方法的参考参数，并不是 AD DS 协议规定的固定带宽或默认开销。实际部署时，应使用真实链路的带宽、可用性、延迟和费用检查计算结果，确保开销排序符合预期。Microsoft 当前的参考方法见 [Determining the Cost](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/determining-the-cost)。




![Inverse square root site link cost formula](./image/14.%20Creating%20a%20Site%20Topology/httpatomoreillycomsourceoreillyimages1663499.webp)


图 14-8. 站点链路开销的平方根反比公式

### 14.4. 其他资源

Microsoft 曾发布《Windows Server 2003 Active Directory Branch Office Guide》，用于指导拥有大量 WAN 站点、且需要在各站点部署 Active Directory 本地副本的组织规划分支机构环境。例如，大型零售连锁企业可能设有一个总部和数百家门店，所有门店都连接到同一个林。该指南包含当时针对 DC、复制拓扑和分支机构运维的设计经验，可作为理解历史架构的参考；但其中的操作步骤、工具和 Windows Server 2003 特定建议不能直接套用到现代 AD DS 环境。该指南属于历史资料，原 Microsoft Download Center 下载入口可能已归档。现代部署应优先参考 Microsoft 当前的 [Creating a Site Link Design](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/creating-a-site-link-design) 和 [Determining the Cost](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/determining-the-cost)。

### 14.5. 总结

本章介绍了如何根据企业网络结构设计 Active Directory 站点拓扑，以及如何判断哪些站点需要部署域控制器（Domain Controller，DC）。AD 站点信息不仅影响复制拓扑，也用于 DC Locator 和客户端资源定位；DFS 等支持站点感知的服务同样可以利用站点信息选择合适的服务端点。

KCC 根据目录分区的副本位置自动生成和维护复制拓扑：站点内的可写 DC 通常采用双向环形结构，并通过快捷连接减少传播跳数；站点间则由 ISTG 协调，以生成树方式构造跨站点连接。连接对象描述从源 DC 到目标 DC 的单向入站复制关系，真正的目录更新由 DRS 沿连接传输。KCC 的拓扑计算、连接对象和目录数据传输是三个不同层次，不能混为一谈。

设计站点拓扑时，应掌握底层网络的可达性、带宽、延迟和链路计划，并据此规划站点、子网、站点链接（Site Link）及站点链接桥（Site Link Bridge）。站点链接开销是相对权重，计划定义允许复制的时间窗口，复制间隔定义窗口内发起复制的频率。站点链接桥用于描述站点链接之间的传递关系，不会建立物理连接或 IP 路由。

桥头服务器通常由 KCC 根据目录分区和传输方式自动选择。除非存在明确且经过验证的网络或安全约束，不应随意指定首选桥头服务器。无论站点、站点链接或桥接如何配置，都不能替代实际 IP 路由、DNS 和防火墙配置。

下一章将继续讨论如何根据组织结构、管理职责和合规要求规划组策略对象（Group Policy Object，GPO）的部署。

---

## 第 15 章 规划组策略

本章深入探讨组策略对象( Group Policy Object ,GPO)，重点介绍如何有效地使用组织单位( Organizational Unit ,OU)和组来构建 Active Directory 部署，以便充分利用组织中所需的 GPO。

### 15.1. 使用 GPO 辅助设计组织单位结构

第 13 章介绍了如何设计 Active Directory（AD）组织单位（Organizational Unit，OU）层次结构。本章进一步讨论组策略对象（Group Policy Object，GPO）如何影响 OU 设计。影响 OU 结构的两个关键因素是管理权限委派和 GPO 的链接范围。

如果 AD 基础设施由中央团队集中管理，且组织只需要少量适用于整个站点或域的通用 GPO，那么 OU 结构可以相对简单，不必为了每一项策略都建立独立 OU。但这并不意味着 OU 可以完全任意排列：仍需考虑对象组织、管理职责、策略继承、用户与计算机的分离，以及未来的委派需求。若需要将特定对象的管理权限委派给不同管理员，或为不同对象集合应用不同 GPO，就应围绕这些稳定的管理边界规划 OU。

例如，如果我们有 1,000 个用户和 10 个委派管理员，每人管理 100 个用户，我们可以将 1,000 个用户放在一个 OU 中，并授予 10 个管理员每人仅修改其所属 100 个用户的权限。但显然，这不是一个高效的系统。相反，更好的做法是创建 10 个 OU，每个 OU 中放置 100 个用户，授予每个管理员对其特定 OU 的权限。这样做更加合理，因为委派管理员可以非常容易地更改，访问权限的报告也更加简便，等等。常识和减少管理开销是这里最重要的因素。两种方案都可行，只是其中一种实现和维护起来要容易得多。



> **注意**：权限委派在第16章中有更详细的介绍。

同样的原则也适用于 GPO。如果需要将不同策略应用于不同用户或计算机集合，可以通过 OU 划分策略范围，使 GPO 继承关系更容易理解。不过，OU 结构同时承担对象组织和管理委派职责，不应只为某一个 GPO 而随意调整。若理想的 GPO 范围与权限委派所需的 OU 结构冲突，可以先保留稳定的 OU 管理边界，再使用安全组筛选 GPO 的适用对象。

需要牢记：GPO 只能链接到站点、域或 OU，不能直接链接到用户或安全组。安全组用于筛选已经链接到 AD 容器的 GPO，而不是替代 GPO 链接位置。

#### 确定策略领域

我们假设在您的组织内部，您将编写一份文档，描述您希望在活动目录( Active Directory )环境中使用的安全功能计划以及这些功能的具体实施方式。该文档的一部分将涉及 AD 的其他安全功能，例如 Kerberos、防火墙、权限等，但此处我们关注的是组策略对象( Group Policy Object ,GPO)。

首先，您需要确定希望通过 GPO 实现的总体策略目标。此时无需深入每个 GPO 设置及其具体值的细节。相反，您关注的是诸如“部署财务应用程序”和“限制桌面设置”之类的项目。当您确定每个总体策略领域时，需要注明它是应用于站点中的所有计算机或用户、单个域中的所有计算机或用户，还是用户和计算机账户的子集。如果对某些项目不确定，请将其归入多个类别。最终您会得到诸如“向法国的会计师部署财务应用程序”和“在欧洲限制桌面设置”之类的项目。

确定总体策略领域后，需要构建便于实施这些策略的 OU 结构，并将用户和计算机对象放入相应的 OU。随后确定每个 OU 中的对象是否都应接收链接到该位置的 GPO，还是需要通过安全筛选（Security Filtering）限制适用范围。安全筛选依赖 GPO 的读取（Read）和应用组策略（Apply Group Policy）权限；它与 OU 上用于管理目录对象的 ACL 是不同的权限用途。设计时应同时检查 GPO 链接位置、继承关系和筛选权限，避免只看 OU 层次而忽略最终处理范围。

最终，文档需要明确指定要应用哪些 GPO 设置、为权限限制设置哪些组，以及 OU 结构将是什么样子。解释您所做任何决策的理由会有所帮助。

为使指导原则更具实际意义，我们将基于第 13 章中介绍的示例，展示如何以几种方式构建 GPO。

#### 设计组策略对象( Group Policy Object ,GPO )的指导原则

本节中，我们将提供一些指导原则，帮助您达成两个关键设计目标：

- 所有策略应迅速应用，以免用户因策略处理而感到明显影响。
- 所有策略应尽可能便于管理和维护。

基于这两个目标，我们来看一下这些指导原则：

- **以您觉得舒适的方式进行设计。**

  如本章后续所示，分别考虑用户组织单位( Organizational Unit ,OU )和计算机OU结构可能会使大型设计变得更容易。如果您想同时处理它们，并且网络规模足够小，可以轻松做到，那也没问题。如果不是，尝试将它们视为独立的组策略领域。

- **尽可能限制适用的策略数量。**

  在理想情况下，策略数量本身并不是问题；但在现实环境中，客户端需要处理的适用 GPO 越多，通常就需要执行越多的策略读取和客户端扩展（Client-Side Extension，CSE）工作。如果多项策略具有相同的适用范围、管理责任和生命周期，可以评估是否合并为一个 GPO。需要注意，GPO 数量只是性能因素之一：实际处理时间还取决于配置项数量及类型、CSE 的执行成本、WMI 筛选器、启动和登录脚本、SYSVOL 与 LDAP 的可用性，以及客户端到域控制器的网络延迟。合并 GPO 可以减少链接和管理对象的数量，但不一定按相同比例缩短处理时间；如果把不同职责或不同委派范围的设置放进同一个大型 GPO，还可能增加管理和权限控制的复杂度。

  如果应用大量策略导致登录时间达到五分钟，而业务仍能接受这种结果，那么这可能是合理的设计；反之，如果必须让客户端在四秒内完成登录，就必须围绕这一目标进行测量和优化。应在具有代表性的客户端上测试，并结合 `gpresult` 报告和 Group Policy Operational 事件日志定位耗时阶段，而不是只根据 GPO 数量判断性能。

  有些设计建议会给 OU 嵌套深度设置固定上限，例如十层，但单独限制层数并不能准确反映策略处理成本。假设一个站点链接一个 GPO、域链接一个 GPO、五个 OU 各链接一个 GPO，目标对象可能需要处理七个适用链接；如果每个层级都链接十个 GPO，处理规模就会显著增加。因此，评估时既要看 OU 层次，也要看目标对象实际继承和处理了多少 GPO，以及其中的设置和扩展需要执行哪些工作。

- **使用安全组筛选 GPO 的适用范围。**

  虽然可以通过访问控制列表（Access Control List，ACL）允许或拒绝单个用户或计算机应用策略，但只要条件允许，优先使用安全组来控制 GPO 的读取和应用权限。使用组可以将授权关系集中管理，也更容易审计和处理人员变更。需要注意，安全组只负责筛选已链接到站点、域或 OU 的 GPO，不能将 GPO 直接链接到组。为简化故障排除，应尽量采用明确的允许规则，谨慎使用拒绝权限；如果确实需要拒绝，必须评估它与继承权限及其他 GPO 权限的组合效果。

- **谨慎使用阻止继承（Block Inheritance）和强制（Enforced）。**

  阻止继承是 OU 或域容器上的设置，会阻止通常从更高层级继承的站点、域或父 OU GPO 继续应用到该容器；但它不会阻止链接被标记为强制（Enforced）的 GPO。强制是 GPO 链接上的属性，可使较高层级的策略不被较低层级的 GPO 覆盖，也不会被较低层级的阻止继承设置挡住。

  两者都应谨慎使用。频繁阻止继承或强制 GPO 会使策略处理结果更难预测，也会增加故障排查成本。强制不会绕过安全筛选或 WMI 筛选：如果目标用户或计算机没有相应的读取和应用权限，标记为强制的 GPO 仍不会因此自动应用。参见 [Microsoft Learn：Group Policy processing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing)。

- **在简化 OU 结构时，明确组的作用边界。**

  如果愿意，可以减少 OU 层次，并更多地使用安全组筛选特定 GPO 的适用对象。但组不能替代 OU 的目录对象容器、GPO 链接位置和管理权限委派功能。OU 越少，越需要通过安全组精细控制策略适用范围；同时也要确保组成员关系、组所有者和变更流程得到妥善管理。不要为了减少 OU 数量而把管理边界和策略范围混在一起。

- **谨慎使用跨域 GPO 链接。**

  GPO 存储在其所属域的 Active Directory 和 SYSVOL 中，但可以链接到另一个受信任域中的站点、域或 OU。使用跨域链接时，客户端除了访问目标域的目录服务外，还必须能够访问存储该 GPO 的源域及其 SYSVOL 路径，并满足 DNS、信任和读取权限要求。源域的 DC 或 SYSVOL 不可用时，也可能影响目标域客户端处理该 GPO。Microsoft 将跨域链接视为需要谨慎使用的设计；除非两个域之间的网络连接稳定、带宽充足且源域服务具备足够的可用性，否则更稳妥的做法是在目标域中复制并维护等效 GPO。参见 [Microsoft：Linking GPOs to Active Directory Containers](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/linking-gpos-to-active-directory-containers)。

- **确定 GPO 的优先级。**

  设计时，应先按策略对象的用途划分 GPO，再使用安全筛选将其限定到需要的用户或计算机。不要为了少量例外而复制整套通用策略，否则后续维护时容易出现设置漂移。若多个 GPO 链接到同一站点、域或 OU，应按第 11 章介绍的 Link Order 和 LSDOU 规则检查冲突；Link Order 只在同一链接位置内比较，强制链接另有优先级规则。

- **请谨慎使用环回模式（Loopback Mode）。**

  环回模式是一种非常有用的工具，但这也是另一项需要谨慎对待的技术。由于它可能导致将一组完全不同的策略（替换模式( Replace Mode )）或非常大量的策略（合并模式( Merge Mode )）应用到用户，因此需要格外小心，确保用户收到的策略符合预期。

- **全面测试 Windows 管理规范( Windows Management Instrumentation ,WMI) 筛选器。**

  如果使用 WMI 筛选器，请务必在将其发布到生产环境之前全面测试查询。如果使用低效查询或资源消耗非常大的查询，可能会导致 GPO 处理期间出现显著延迟。可以使用 [SDM Software 的 WMI Filter Validation Utility](https://sdmsoftware.com/free-tools/wmi-filter-validation-utility/) 在目标计算机上执行筛选器查询，检查其结果是否符合预期。

- **使用测试环境验证 GPO 变更。**

  建议建立包含具有代表性的测试客户端的环境，在将 GPO 部署到生产环境之前评估其影响。任何 GPO 都不应在未经充分测试的情况下应用到生产用户或计算机。

- **选择单体式或分段式 GPO。**

  虽然建议将相似设置，或与同一管理事项相关的设置，放在同一个 GPO 中，但也可以只使用少量包含大量设置的大型 GPO，而不是拆分为许多较小的 GPO。单体式设计需要处理的 GPO 数量较少，通常更有利于缩短处理时间；但由于单个 GPO 包含大量设置，权限委派会更加困难。分段式 GPO 更便于按职责委派管理，但策略数量增加也可能影响性能。实际设计应结合网络环境和管理需求，在两种方式之间取得平衡。

### 15.2. 设计示例

本节回顾第 13 章介绍的三个组织案例，并根据各自的业务特点和管理需求，讨论相应的组策略（Group Policy）设计方案。

#### Tailspin Toys

Tailspin Toys 是一家总部位于旧金山的北美企业，拥有约 3,000 名员工、4,000 台客户端计算机和数百台服务器。员工分布在美国和加拿大的多个城市及家庭办公地点，制造业务则设在墨西哥。总部 IT 部门负责管理整个组织的 IT 资产。

Tailspin Toys 集中管理 Active Directory 中几乎所有对象，对复杂权限委派的需求有限。因此，在设计组织单位（Organizational Unit，OU）结构时，他们主要考虑组策略的定向需求。经过评估，企业采用了同时体现地理位置和对象类型的 OU 层次结构，以便将策略分别应用于不同物理地点，以及特定类型的对象，例如台式机和笔记本电脑。

Tailspin Toys 对最终用户办公工作站的桌面体验只有较为有限的管理需求。整个组织只需强制实施少量全局设置，偶尔还需要在特定地点映射网络驱动器或部署打印机。图 15-1 展示了该组织面向最终用户计算环境的组策略对象（Group Policy Object，GPO）设计。

该设计主要依靠 OU 继承：尽可能将 GPO 链接到 OU 层次结构中较高的位置，使通用设置能够向下应用。用户配置与计算机配置分别放在不同的 GPO 中，以便管理和维护。除全局策略外，还可以按国家或地区应用特定策略；也可以根据用户、计算机或计算机类型（例如台式机、笔记本电脑和自助服务终端），选择性地应用位置策略。每个策略名称都以前缀标明其影响的一个或多个地点。




![Tailspin Toys end user computing GPO design](./image/15.%20Planning%20for%20Group%20Policy/httpatomoreillycomsourceoreillyimages1663500.webp)


图 15-1. Tailspin Toys 最终用户计算 GPO 设计

制造业务需要严格控制桌面环境，避免用户操作影响生产流程。不同站点的需求并不相同；即使位于同一站点，制造车间中的计算机也可能因承担的角色不同，或服务于不同生产线，而需要不同的配置。无论哪位用户登录制造计算机，都必须获得符合该计算机用途的用户环境。因此，策略结构必须支持在同一个组织单位（Organizational Unit，OU）内，为不同计算机组应用不同的策略配置文件。

图 15-2 展示了 Tailspin Toys 针对制造环境采用的方案。设计中有一个全局计算机策略（Global Computer Policy），链接到 Manufacturing OU，并通过替换模式（Replace Mode）启用环回处理（Loopback Processing）。在替换模式下，用户配置依据计算机所在位置的 GPO 进行处理，而不再使用用户账户所在 OU 的用户策略。这样，无论员工来自哪个部门，只要登录制造计算机，就会获得适用于该计算机的用户设置。

对于只需要一套策略的站点，只需将一个以站点代码命名的 GPO 链接到相应站点的 OU。对于 SFO01 这类需要多套策略的站点，可以使用安全筛选（Security Filtering）将计算机来源的 GPO 列表限定到相应的计算机组。由于制造环境启用了 Loopback Replace，客户端只根据计算机账户构建用户 GPO 列表：只要计算机账户属于相应安全筛选组，并对 GPO 具有 Read 和 Apply Group Policy 权限，该 GPO 中的 User Configuration 就会应用于登录这台计算机的用户。用户不必同时属于计算机安全筛选组。若要按计算机类型区分策略，也可以使用在目标计算机上求值的 WMI 筛选器。

在所有情况下，制造策略都以 *Manufacturing* 为前缀，后接受影响站点的代码，以便与面向最终用户工作站（End User Workstations）的策略区分开来。

> **权限核对**：本案例采用 Loopback Replace，因此由计算机账户决定用户 GPO 列表。应确保计算机账户对目标 GPO 具有 Read 和 Apply Group Policy 权限；登录用户不必属于计算机安全筛选组。若同一 GPO 还包含计算机配置，也应检查计算机账户的相应处理权限。普通模式、Merge 和 Replace 的完整权限矩阵见第 11 章“安全筛选、WMI 筛选与读取权限”。

![Tailspin Toys manufacturing GPO design](./image/15.%20Planning%20for%20Group%20Policy/httpatomoreillycomsourceoreillyimages1663501.webp)


图 15-2. Tailspin Toys 制造组策略对象( Group Policy Object ,GPO )设计

#### Contoso College

Contoso College 是一所高等教育机构，拥有约 3,500 名员工、30,000 名学生和 5,000 台计算机。所有用户和计算机都集中在同一个校区，但 IT 管理采用分散式模式，各部门对本部门范围内的计算机和资源拥有较大的自主权。为此，中心 IT 正在部署一个 Active Directory 林，以统一规划目录服务，同时支持可扩展的分布式管理。用户账户和组由自动化流程集中维护，各部门的委派管理员则会获得相应的组织单位（Organizational Unit，OU），并负责管理该 OU 中的资源。

规划 OU 结构时，Contoso 必须兼顾几项有时相互冲突的需求。首先，域仍需由中心 IT 统一管理，同时又要为学院各部门的委派管理员保留足够的自主空间。基于这种分散式管理模式，Contoso College 选择了相对宽松的组策略管理方式：只有为满足全校统一要求、安全审计和合规性要求而必须统一执行的设置，才会作为全局策略下发。为防止部门 OU 的普通 GPO 覆盖这些高层级设置，中心 IT 会在相应 GPO 链接上启用强制（Enforced）标志。

> **设计说明**：Enforced 可以阻止较低层级的 GPO 覆盖该链接中的冲突设置，也可以使该链接不受较低层级 Block Inheritance 的影响；但它不会绕过 GPO 的安全筛选或 WMI 筛选，也不会自动赋予用户或计算机读取 SYSVOL 的能力。中心 IT 仍需确保目标用户和计算机具有正确的读取与应用权限。

各部门管理员被加入组策略创建者所有者（Group Policy Creator Owners）组，因此可以在域中创建 GPO，并管理自己创建的 GPO。该组成员资格本身并不会授予他们将 GPO 链接到任意站点、域或 OU 的权限；OU 结构中的安全委派还会单独授予他们在各自负责的 OU 范围内创建或管理 GPO 链接的权限。这样既允许部门管理员维护自己的策略，也避免他们将策略链接到其他部门或全局范围。

由于所有用户账户都集中放在中心 People OU，各部门管理员通过环回处理（Loopback Processing），根据用户实际登录的计算机位置应用相应的用户设置。

> **设计说明**：原案例只说明使用了 Loopback Processing，并未指定采用 Merge（合并）还是 Replace（替换）模式，因此不应把两者视为同一种配置。若部门计算机上的用户策略需要在中心 People OU 用户策略基础上追加并覆盖冲突项，应选择 Merge；若希望完全忽略用户账户所在 OU 的用户 GPO，只使用计算机所在位置的用户 GPO，则应选择 Replace。实际部署前必须根据全局用户策略是否需要保留来确定模式。

#### Fabrikam

Fabrikam 是一家全球性大型企业，员工和计算机规模超过 250,000，分布在全球 100 多个站点（Site）。公司的全球总部位于芝加哥，另有四个主要枢纽站点，分别负责亚太、北美、南美和欧洲地区，并与总部相连。较小的分支机构再接入这些区域枢纽。分支机构与枢纽站点之间的链路速度从 64 Kbps 到 T1 不等；枢纽站点则通过更高速的链路连接总部，部分枢纽站点之间也设有直连链路。

Fabrikam 按地区划分管理职责，各地理区域作为全球组织的一部分独立开展业务。管理层级以芝加哥总部为顶层，下辖四个区域枢纽。虽然芝加哥在地理上属于北美，但在该组织的管理结构中，它并不隶属于北美区域；芝加哥 IT 团队负责监督四个枢纽站点，包括任命管理员和确定网络拓扑。根据公司的 IT 政策，员工人数超过 500 人的分支机构必须配备本地管理员、备份支持人员和帮助台人员；人数少于 500 人的分支机构，则由其所属枢纽站点的管理员负责管理。

Fabrikam 的组策略需求主要来自两个方面：

- 安全审计与合规要求；
- 站点级的用户体验配置需求。

除安全审计和合规性要求外，Fabrikam 不希望对用户体验进行超出 Windows 默认配置范围的集中管理。因此，该组织只在全球和国家/地区层面创建 GPO，用于强制执行合规性设置。各站点的委派管理员如需为本站点增加策略，可以提交 GPO 申请，并说明策略用途、业务理由，以及希望获得策略编辑权限的安全组。申请获批后，由 Active Directory 管理员创建 GPO、将其链接到相应位置，再把编辑权限委派给申请中指定的安全组。图 15-3 展示了 Fabrikam 的 GPO 设计。




![Fabrikam Group Policy design](./image/15.%20Planning%20for%20Group%20Policy/httpatomoreillycomsourceoreillyimages1663502.webp)


图 15-3. Fabrikam 组策略设计

### 15.3. 本章小结

组策略（Group Policy）是 Active Directory 管理与配置控制的重要机制。本章在第 11 章介绍的 GPO 处理流程、作用域、筛选和继承机制基础上，进一步说明如何根据 OU 结构、权限委派、用户与计算机的管理边界规划 GPO。设计时需要同时考虑策略适用范围、处理性能、可维护性和安全管理要求，并在单体式与分段式 GPO 设计之间作出权衡。

本章通过 Tailspin Toys、Contoso College 和 Fabrikam 三个案例，展示了集中管理、分散委派及全球多站点环境下的不同设计方式。它们并非可直接套用的模板，而是用于说明如何将业务需求、OU 结构、环回处理、安全筛选和策略委派组合成可管理的 GPO 体系。
