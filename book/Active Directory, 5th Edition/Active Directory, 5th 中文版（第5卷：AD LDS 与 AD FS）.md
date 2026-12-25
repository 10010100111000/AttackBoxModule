---
summary: 《Active Directory》第5卷介绍 Active Directory 轻型目录服务（AD LDS）和 Active Directory 联合身份验证服务（AD FS），涵盖实例与分区、架构和管理工具、身份联合、SAML、WS-Federation、信赖方信任与声明规则。
---

## 第 20 章 Active Directory 轻型目录服务

在 Windows 2000 引入 Active Directory 后不久，开发人员和管理员就开始寻找一种独立的 Microsoft LDAP 目录服务。它需要提供与 Active Directory 类似的目录能力，但不必依赖 DNS、FRS、组策略、Kerberos 和旧版 SAM 互操作等域服务组件。换句话说，他们需要的是一种轻量级服务：部署简单，可以按需使用，并且在不再需要时能够轻松移除。

虽然也可以使用完整的 Active Directory 实现类似用途，但这通常会带来额外的配置和清理工作。更重要的是，与 LDAP 目录功能无关的域组件可能产生干扰，甚至影响整个系统的正常运行。

2003 年 11 月，也就是 Windows Server 2003 Active Directory 发布后不久，Microsoft 在网上发布了 Active Directory Application Mode（ADAM）V1.0。这正是开发人员和管理员所需要的产品：一个轻量级的 Active Directory。ADAM 允许在 Windows XP、Windows Server 2003 及更高版本的系统上使用 Active Directory 目录服务，而不必将本地主机提升为完整的域控制器（Domain Controller，DC）。它只要求 DNS 能够解析主机名，不需要 FRS、Kerberos、组策略或其他域组件。

实际上，ADAM 可以像普通 Windows 应用程序一样运行。它既可以使用现有的 Windows 域身份验证或本地计算机身份验证，也可以提供完全独立于应用程序的身份验证机制。无论部署在域环境中还是独立计算机上，ADAM 都可以正常工作。

ADAM 发布后，Microsoft 继续投入资源改进该产品。从 Windows Server 2003 R2 开始，ADAM 随 Windows 一同提供。到了 Windows Server 2008，ADAM 更名为 Active Directory Lightweight Directory Services（AD LDS），并成为可以通过服务器管理器安装的服务器角色。这一变化让管理员更容易发现和采用 AD LDS。

随着 AD LDS 的普及，越来越多的组织（包括 Microsoft 自身）开始构建和部署基于 AD LDS 的应用程序。AD LDS 在编程接口上与 Active Directory 兼容，但不需要承担传统域环境中的许多历史包袱。因此，它的默认安全配置更加严格：Active Directory 的许多功能默认处于启用或开放状态，而 AD LDS 则倾向于默认关闭或禁用。从安全角度看，这是一项优势。由于两者的目录模型和接口相似，熟悉 Active Directory 的管理员和开发人员也能够较快掌握 AD LDS，从而开展日常管理、监控和应用程序开发工作。

AD LDS 的适用场景非常广泛。本章不会逐一讨论所有可能的应用，而是重点介绍 AD LDS 的工具集及其基本用法。下文通常使用 AD LDS 这一名称；在介绍早期版本或历史功能时，也可能会使用它以前的名称 ADAM。

### 20.1 AD LDS 的常见用途

AD LDS 的灵活性使其能够支持许多传统 Active Directory 林不适合承担的场景。下面介绍几种常见的部署方式。

一种常见用途是为管理员和软件开发人员提供测试、开发用的 LDAP 服务器。AD LDS 可以安装在 Windows 7 上，其使用方式与安装在 Windows Server 上基本相同。管理员可以在隔离、可随时丢弃的环境中使用 AD LDS，开发和测试 Active Directory 架构扩展，而不必修改生产目录。适用于 Windows 7 的 AD LDS 可以从 [Microsoft 网站](http://bit.ly/10ePC4z) 下载。下载安装包后，可以通过“控制面板”中的“程序和功能”打开“启用或关闭 Windows 功能”，安装 AD LDS，并启用本章将要介绍的管理工具。

> **版本说明**：上述 Windows 7 安装包和控制面板路径属于原书出版时期的客户端部署方式，链接及安装步骤不应作为当前部署指南。当前服务器部署应在受支持的 Windows Server 版本上通过服务器管理器安装 AD LDS 角色；Windows 客户端是否提供独立 AD LDS 组件，应以该客户端版本的 Microsoft 支持文档为准。

另一个用途是构建统一的虚拟目录，将多个受信任域或林中的用户对象整合为一个视图，供希望从单一目录位置查询用户的应用程序使用。借助本章后面介绍的用户代理（User Proxy），可以在 AD LDS 中为组织内的每个用户创建对应对象，同时继续使用现有 Active Directory 域存储用户密码。由于一台服务器可以安装多个 AD LDS 实例（每个实例监听不同的端口），因此可以为具有自定义 LDAP 目录需求的不同应用分别部署实例，而不必为每个应用准备独立服务器，也无需购买昂贵的第三方虚拟目录产品。

此外，一些应用程序还会使用 AD LDS 作为轻量级、支持多主机复制的配置存储或目录服务。采用这种方式的产品既包括第三方应用，也包括 Exchange Server 和 Forefront Threat Management Gateway 等 Microsoft 产品。


### 20.2. AD LDS 术语

本章会反复使用以下术语。先了解它们的含义，有助于理解 AD LDS 的架构及其与 AD DS 的区别。

- **实例（Instance）**

  实例是 AD LDS 在服务器上一次独立部署所形成的目录服务。一台服务器可以运行多个 AD LDS 实例，每个实例独立管理，并使用各自的 LDAP 和 LDAPS 监听端口。

- **配置集（Configuration Set）**

  配置集（Configuration Set）由共享配置命名上下文和架构命名上下文的一组 AD LDS 实例构成。这些实例通过目录复制保持共享配置及架构的一致性；应用程序分区则可以根据需要配置副本集合，并非每个实例都必须保存所有应用程序分区。

- **副本（Replica）**

  副本是配置集内承载相应目录分区并参与复制的实例。配置集中的实例可以分别承载不同的应用程序分区；共享的配置与架构命名上下文仍在配置集内复制。

- **分区或命名上下文（Partition / Naming Context）**

  命名上下文是具有独立根对象 DN 的目录树及复制单位。每个 AD LDS 实例均承载配置命名上下文和架构命名上下文，并可承载零个或多个应用程序命名上下文。

- **应用程序分区（Application Partition）**

  用于存储应用程序数据的目录分区。一个 AD LDS 实例可以包含多个应用程序分区。

- **配置分区（Configuration Partition）**

  用于保存实例或配置集的配置数据。

- **架构分区（Schema Partition）**

  用于保存目录对象的类定义和属性定义。

- **可绑定对象（Bindable Object）**

  可绑定对象是其对象类包含 `msDS-BindableObject` 静态辅助类的目录对象，例如导入相应架构后创建的 `user` 对象。AD LDS 可以使用该对象自身的凭据对其进行身份验证，具体还需满足账户状态及密码等要求。

- **可绑定代理对象（Bindable Proxy Object）**

  可绑定代理对象（Bind Proxy）是其对象类包含 `msDS-BindProxy` 静态辅助类的目录对象，例如 `userProxy`。它本身不是 AD LDS 安全主体，而是将目录中的对象与底层 Windows 安全主体关联起来的代理入口。其 `objectSid` 属性保存所关联 Windows 账户的 SID；收到针对该对象的 LDAP Bind 请求时，AD LDS 会将凭据交给宿主 Windows 操作系统验证。验证成功后，AD LDS 根据 Windows 返回的安全上下文以及目录中的组成员关系执行访问检查。

### 20.3. AD 与 AD LDS 的区别

AD LDS 与 Active Directory 在许多方面采用了相似的目录服务机制，但二者的用途和实现方式也存在差异。本节不试图穷尽所有差异，而是重点介绍重要的架构区别，以及使用 AD LDS 时容易遇到的问题。

#### 独立应用程序服务

AD LDS 的目录服务在独立的 `dsamain.exe` 进程中运行，而不是作为域控制器上的 AD DS 服务在 `lsass.exe` 中运行。因此，可以分别启动和停止各 AD LDS 实例，通常不需要为了重启某个实例而重新启动整台计算机。具体更新是否要求重启仍取决于更新内容。

一台计算机可以运行多个 AD LDS 实例，各实例具有自己的服务、数据文件及 LDAP/LDAPS 端口。独立配置集之间可以使用不同的架构；同一配置集的实例则共享架构。相比之下，一台 AD DS 域控制器只承载一个域的完整域命名上下文，并在标准 LDAP 服务端口上提供相应服务。

#### 可配置的 LDAP 端口

AD LDS 还允许管理员实际配置 LDAP 服务的监听端口。传统 Active Directory 中虽然存在看似可用于指定端口的注册表项，但相应的端口在程序中是固定的，修改这些注册表项并不能改变实际监听的端口。

#### 没有 SRV 记录

AD LDS 不属于 AD DS 的域控制器集合，因此不能像域控制器一样通过 DC Locator 完成发现。即使为 AD LDS 手动注册类似的 DNS SRV 记录，也不能使它成为可供 DC Locator 选择的域控制器。DC Locator 的 DNS 模式先查询 `_ldap._tcp` 等 SRV 记录，得到候选域控制器后，再向候选服务器的 UDP 389 端口发送 LDAP Ping。这里使用的是无连接 LDAP（CLDAP），不是面向目录查询的 TCP LDAP 会话；客户端通常以针对 RootDSE 的匿名 SearchRequest 探测，域控制器则通过 Netlogon 响应返回域控制器标志、域和站点等信息。UDP LDAP 的用途主要就是这类 LDAP Ping，不能用它执行普通的认证目录查询。AD LDS 不提供 Netlogon 域控制器广告和完整的 DC Locator 响应，因此即使它监听 TCP 389，也不会因此成为 DC Locator 可选择的域控制器。应用程序需要配置 AD LDS 实例的服务器地址和端口，或使用适合该服务的发现机制。参见 [Microsoft：定位 Active Directory 域控制器](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator)、[Microsoft：域加入日志分析中的 LDAP Ping](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/domain-join-log-analysis) 和 [MS-NRPC：DsrGetDcNameEx2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/fb8e1146-a045-4c31-98d1-c68507ad5620)。

AD LDS 可以在 AD DS 中发布服务连接点（Service Connection Point，SCP）对象，用于提供实例发现信息。SCP 通常位于承载相应服务的计算机对象下，实际位置与发布行为取决于配置。`keywords` 和 `serviceBindingInformation` 等属性可以保存用于识别及连接实例的信息。示例 20-1 展示了相关属性。



示例 20-1. AD LDS SCP 示例


```
>keywords: partition:DC=joeware,DC=net
>keywords: 1cf21445-f4f5-4451-bff2-d32f511c478b
>keywords: 42eca3c5-ee95-48c8-ab7d-7524ae887239
>keywords: partition:DC=domain,DC=com
>keywords: 9549ae64-a3ee-461a-918f-828f522b0382
>keywords: partition:CN=newpart
>keywords: 450d8cf9-19de-4c3c-817d-d5443fb968f5
>keywords: partition:CN=user
>keywords: partition:DC=test,DC=etherpunk,DC=local
>keywords: 7547aa81-51ad-416f-9ee6-7bfd1f88853d
>keywords: partition:DC=mytest,DC=com
>keywords: c4d69674-b673-45f9-ad14-b1e488d4a0c8
>keywords: 0a891bbf-1be6-4fe4-9406-3f21355e144e
>keywords: partition:DC=set-con,DC=org
>keywords: 81b58144-7068-410b-bd93-8248109a329b
>keywords: partition:DC=etherpunk,DC=local
>keywords: partition:CN=Configuration,CN={E28AE3C2-1228-4F6B-917C-56B9757DB796}
>keywords: 47abf207-536a-4ea4-9295-9ef3c7f1fb8c
>keywords: fsmo:naming
>keywords: fsmo:schema
>keywords: instance:ADAM1
>keywords: site:Default-First-Site-Name
>keywords: 1.2.840.113556.1.4.1791
>keywords: 1.2.840.113556.1.4.1851
>keywords: 14b5dcce-8584-4100-8d5b-139b1e8a95b1
>serviceBindingInformation: ldaps://adamserver.mycorp.com:636
>serviceBindingInformation: ldap://adamserver.mycorp.com:389
```


正如你在示例中所见，`serviceBindingInformation` 属性显示了实际使用的主机名和端口：




```
>serviceBindingInformation: ldaps://adamserver.mycorp.com:636
>serviceBindingInformation: ldap://adamserver.mycorp.com:389
```


在 `keywords` 属性中，还有更多有用的信息。以下是一些关于可用分区的更有用信息：




```
>keywords: partition:DC=joeware,DC=net
>keywords: partition:DC=domain,DC=com
>keywords: partition:CN=newpart
>keywords: partition:CN=user
>keywords: partition:DC=test,DC=etherpunk,DC=local
>keywords: partition:DC=mytest,DC=com
>keywords: partition:DC=set-con,DC=org
>keywords: partition:DC=etherpunk,DC=local
>keywords: partition:CN=Configuration,CN={E28AE3C2-1228-4F6B-917C-56B9757DB796}
```


以下是此实例持有的灵活单主机操作(Flexible Single Master Operations, FSMO)：




```
>keywords: fsmo:naming
>keywords: fsmo:schema
```


实例所在的站点：




```
>keywords: site:Default-First-Site-Name
```


映射到主机上实际服务名称的实例名称：




```
>keywords: instance:ADAM1
```


以及一些描述实例功能的对象标识符(Object Identifier, OID)：




```
>keywords: 1.2.840.113556.1.4.1791
>keywords: 1.2.840.113556.1.4.1851
```


如果你愿意，可以添加其他关键字，以帮助你的应用程序选择正确的实例或命名上下文。有关为 AD LDS 使用 `serviceConnectionPoint` 对象的更多信息，请参阅以下内容：

- [管理 AD LDS 服务发布](http://bit.ly/YJtzTa)
- [服务连接点(SCP)与 ADAM/AD LDS](http://bit.ly/10ePLF5)
- [复制、基于主机和数据库服务的服务连接点](http://bit.ly/10afIXR)

#### 无全局编录( Global Catalog ,GC)

Active Directory 提供全局编录，使你可以轻松查询整个林( Forest )层次结构中的对象。你向特殊端口发送标准 LDAP 查询，即可访问林中所有对象的属性子集。单个查询就允许你搜索配置容器( Configuration container )、架构( Schema )以及林中的每个默认域分区( default domain partition )。活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)有多个分区，但没有匹配的全局编录功能。幸运的是，Windows LDAP 服务器接受一种特殊的 LDAP 控件设置，允许你使用单个查询扫描 AD LDS 实例的所有分区（或分区子集，如 `DC=com`）。遗憾的是，此功能仅适用于基于 LDAP API 的应用程序，不适用于 Active Directory 服务接口( Active Directory Service Interfaces ,ADSI )脚本和程序。

> **注意**：这里使用的是 `LDAP_SERVER_SEARCH_OPTIONS_OID` LDAP 服务器控件，并通过 `SERVER_SEARCH_FLAG_PHANTOM_ROOT` 标志改变搜索范围。它可以让一次 LDAP Search 覆盖该服务器所承载、且位于搜索基点之下的多个命名上下文，即使搜索基点本身并未在当前 DC 上实例化。它并不等同于全局编录：不会创建 GC 部分属性集，也不会提供 GC 端口，更不能查询当前实例没有承载的分区。该控件也适用于 AD DS，但在需要全林目录视图时通常应使用 GC。有关详细信息，请参阅 [MS-ADTS：LDAP 扩展控件](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/3c5e87db-4728-4f29-b164-01dd7d7391ea)。

有一种选项可能适用于 ADSI 以及任何未实现适当 LDAP 控件的第三方应用程序。它涉及自行实现 GC 功能：设置另一个顶级应用程序分区( application partition )，并从其他应用程序分区同步特定对象和属性。然后，向需要查询整个实例的应用程序和用户授予只读访问权限，并向同步应用程序授予完全控制权限。如果你只是想基于几个公共属性（如 `sAMAccountName`）快速查找对象的 DN，此选项可能适合你。

全局编录的缺失还会影响 Outlook 和 Exchange 使用的一种特殊协议，主要用于通讯簿( Address Book )功能。名称服务提供程序接口( Name Service Provider Interface ,NSPI )及后端通讯簿支持功能仅在全局编录代码中提供。移除 GC 功能也会移除 NSPI 和通讯簿功能。

#### 顶级应用程序分区对象类

在 Active Directory 中,所有应用程序分区( Application Partition )都必须是 `domainDNS` 类的对象。而活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)则允许应用程序分区为任意类,只要该对象属于容器类型即可。这意味着应用程序分区可以有多种不同类型,包括 `organizationalUnit`、`container`、`o`、`c`、`l`,甚至 `user`。



#### 组和用户的作用域

AD LDS 组或用户的作用域仅限于其所在的分区;例如,在分区 1 中创建的组或用户,既不能用于为分区 2 中的对象分配权限,也不能添加到分区 2 中的组。不过,你可以将配置分区( Configuration Partition )中的 Windows 安全主体( Security Principal )和 AD LDS 安全主体添加到其他分区的组中。

#### FSMO 角色

在 Active Directory 林中,整个林有两个灵活单主机操作( Flexible Single Master Operations ,FSMO )角色,即架构主机( Schema Master )和域命名主机( Domain Naming Master );而每个域各有三个 FSMO 角色,即 PDC 仿真器( PDC Emulator )、RID 主机( RID Master )和基础结构主机( Infrastructure Master )。单域林的 FSMO 角色总数为五个,双域林为八个,依此类推。而活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS )则不同,无论分区( Partition )数量多少、副本( Replica )数量多少,它都只有两个 FSMO 角色。这两个角色是命名主机( Naming Master )和架构主机,其作用分别对应 Active Directory 的域命名主机和架构主机。与 Active Directory 一样,若要添加新分区,必须联系命名主机;若要更新架构,必须联系架构主机。

考虑到 AD 与 AD LDS 之间的功能差异,少了这几个 FSMO 角色通常并不令人意外。不过,RID 主机角色的缺失可能会让部分管理员感到困惑,因为 AD LDS 仍然使用安全标识符( Security Identifier ,SID ),而 SID 必须唯一才有价值。Active Directory 域中的 RID 主机可确保所创建的每个安全主体( Security Principal )都具有唯一的 SID 值,以便在域内唯一标识该主体。Active Directory 中对此采用众所周知的方式处理:沿用 NT4 所用的基本机制,即 RID 在分发时按顺序递增。AD LDS 改变了这一流程,因此不再需要 RID 主机。

AD LDS 不使用 AD DS 的 RID 主机分配机制，而是在创建非架构命名上下文（NC）根对象和目录安全主体时生成分区范围的 SID 前缀及对象 SID。AD LDS 的 NC 根对象（架构 NC 根除外）会获得一个包含随机生成 IdentifierAuthority 和随机 SubAuthority 的 SID。该 NC 中的 AD LDS 安全主体沿用 NC 根对象 SID 的 IdentifierAuthority 与第一个 SubAuthority，并将一个随机 GUID 拆分为四个 DWORD，作为其余四个 SubAuthority。这样，每个安全主体 SID 都具有五个 SubAuthority 值；随机 GUID 与对象自身的 `objectGUID` 是两个独立生成的值。由于 SID 的分配不依赖集中递增的 RID 池，因此 AD LDS 不需要 RID 主机。



Windows SID 与 AD LDS SID 之比较

正如你在第 2 章中所回想到的,Windows SID 通常由 2 个固定字段和最多 15 个附加字段组成,各字段之间均以短横线分隔,如下所示:




```
S-v-id-s1-s2-s3-s4-s5-s6-s7-s8-s9-s10-s11-s12-s13-s14-s15
```

第一个固定字段( `v` )描述 SID 结构的版本。Microsoft 从未更改过此版本,因此它始终为 1。

第二个固定字段( `id` )称为标识符颁发机构( Identifier Authority )。在 Windows 域和 Windows 计算机中,它唯一标识所涉及的颁发机构,例如 NULL (0)、World (1)、Local (2)、NT Authority (5) 等。

接下来的 15 个字段( `s1–s15` )并非每个 SID 都需要,事实上,大多数 SID 只填充了其中少数几个字段。这些附加字段称为子颁发机构( Subauthority ),有助于唯一标识所引用的对象。大多数 SID 上的最后一个子颁发机构通常称为 RID。域或计算机正是通过递增此值来创建唯一 SID。

AD LDS 对 AD LDS  trustee( Trustee )和安全主体( Security Principal )的 SID 字段用法做了些许改动。新格式如下所示:




```
S-v-id1-id2-r1-r2-r3-r4
```


第一个固定字段( `v` )仍然描述 SID 结构的版本。虽然各字段的用法略有修改,但 SID 结构的二进制格式完全相同;Microsoft 没有更改版本,它仍然始终为 1。

在此格式中，`id1` 是 6 字节的 IdentifierAuthority；`id2` 是该应用程序分区根对象 SID 中唯一的 SubAuthority 值。两者共同构成该分区内安全主体 SID 所继承的前缀。注意：`id2` 不是第二个 IdentifierAuthority，而是 SubAuthority。

`r1–r4` 是四个额外的 SubAuthority 值。对于普通 AD LDS 安全主体，它们来自一个随机生成的 GUID；该 GUID 与对象的 `objectGUID` 无关。内置角色组使用分区 SID 前缀加上相应的已知角色 RID，例如 Readers（`514`）、Users（`513`）和 Administrators（`512`），不需要填充全部四个随机字段。

在 AD LDS 中有可能遇到 Windows SID。它们很容易识别,因为它们遵循 Windows SID 格式而非 AD LDS 格式。这些 Windows SID 用于标识 Windows trustee( Trustee )或向 Windows trustee 授予 AD LDS 内部的权限。例如,你可以将某个 Windows 用户的 SID 添加到任意分区的 Administrators 组中,以授予该 Windows 用户对该分区的管理员权限。

#### 架构( Schema )

与 Active Directory 的默认架构相比，AD LDS 的初始架构非常精简，在本书所述版本中仅包含 44 个类和 268 个属性。Microsoft 随 AD LDS 提供了若干 LDIF 文件，用于扩展架构，使其能够创建 `inetOrgPerson`、`user` 等标准对象。AD LDS 也支持进一步自定义架构，扩展过程与 Active Directory 类似。

不同配置集的 AD LDS 实例可以使用各自的架构，即使它们运行在同一台物理计算机上。属于同一配置集的实例则共享并复制架构分区，因此不能将其架构视为完全独立。

#### 服务帐户( Service Account )

AD DS 在域控制器上的 LSASS 进程中运行，使用 Local System 安全上下文。AD LDS 实例则以独立 Windows 服务运行，通常可以使用 Network Service 或安装时指定的 Windows 服务账户。服务账户必须满足实例运行、复制及资源访问所需的权限条件。

#### 配置/架构分区名称( Configuration/Schema Partition Names )

AD LDS 与 AD 一样，同时具有配置分区( Configuration Partition )和架构分区( Schema Partition )。但不同于 AD 的是，它没有根域或根分区，因此这些关键分区的名称基于随机生成的 GUID，并且与实例中存在的应用程序分区( Application Partition )无关。例如：

```
CN=Configuration,CN={E28AE3C2-1228-4F6B-917C-56B9757DB796}
```

#### 默认目录安全设置( Default Directory Security )

AD DS 为正常的域服务和应用兼容性提供了较广泛的默认目录读取权限，但机密属性及受保护对象仍具有相应的权限限制。AD LDS 的应用程序分区通常采用更明确的默认授权模型：Readers 组获得读取权限，Administrators 组获得管理权限，Instances 组具有实例复制所需权限。实际访问范围仍由对象安全描述符、所属角色及具体架构的默认权限决定。

#### 用户主体名称( User Principal Name ,UPN )

AD DS 中的用户主体名称（UPN）通常采用 `user@suffix` 的形式；AD LDS 的 UPN 可以采用更灵活的名称，例如 `joe`。原书指出 AD LDS 已经具有 UPN 唯一性检查。需要区分版本：Windows Server 2012 R2 及后续受支持的 AD DS 实现也引入了林范围的 UPN/SPN 唯一性约束，具体行为还受版本、复制及目录配置影响。参见 [Microsoft 的 UPN 和 SPN 唯一性说明](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/component-updates/spn-and-upn-uniqueness)。

#### 身份验证

AD LDS 支持自身的目录安全主体及 Windows 安全主体。对于 AD LDS 自身的可绑定对象，只要架构类具有相应的可绑定辅助类，并满足有效密码与账户状态等条件，就可以通过受支持的 LDAP Bind 机制验证其身份。

AD LDS 自身的可绑定对象可使用 LDAP 简单绑定以及原书所述版本支持的摘要身份验证机制。简单绑定携带的密码需要由 TLS 等保密机制保护，不能因为连接的是目录服务就认为凭据天然受到加密。Windows 本地或域账户则可以通过受支持的 SASL 机制进行认证。AD LDS 的 `RequireSecureSimpleBind` 设置用于限制自身安全主体的非保密简单绑定；根据 MS-ADTS，未显式设置时默认为 0，生产环境应要求保密连接。此设置与代理绑定的安全要求相互独立。

绑定重定向（Bind Redirection）允许可绑定代理对象关联 Windows 用户的安全身份。客户端使用 AD LDS 中代理对象的名称及相应 Windows 凭据进行简单绑定，AD LDS 将凭据验证交给 Windows；验证成功后，再按照代理对象的目录身份及配置决定访问权限。原书同时介绍了代理密码更改的相关能力。

代理绑定与 AD LDS 自身账户的简单绑定采用独立的保密要求。根据 MS-ADTS，`RequireSecureProxyBind` 未显式设置时默认为 1，即代理简单绑定必须使用满足要求的保密连接。实际部署应保持这一安全要求，不应为解决证书或客户端兼容性问题而直接关闭保护。参见 [MS-ADTS：LDAP 可配置设置](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/41cbdb2c-eab1-45b0-8236-ae777b1c5406)。

> **Windows Server 2025 安全补充**：Windows Server 2025 对 AD DS 和 AD LDS 中涉及机密属性（Confidential Attributes）的 LDAP 操作增加了连接保护要求。对这类属性执行 LDAP Add、Search 或 Modify 时，连接必须经过加密保护；因此，应用程序应使用 LDAPS，或使用具备完整性与机密性保护的 SASL 安全层。不能把普通的未加密 LDAP 连接当作访问机密属性的兼容性方案。参见 [Microsoft：Windows Server 2025 的 AD DS 与 AD LDS 改进](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-windows-server-2025)。

![AD LDS：三种身份来源](./image/diagrams/ad-lds-bind-identities.svg)

*补充示意图：区分自身目录账户、Windows 安全主体和 Bind Proxy。凭据验证与目录对象授权属于不同阶段；实际绑定机制依配置而定。*

#### 配置分区中的用户

活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)允许您在配置分区( Configuration Partition )中创建`user`和`userProxy`对象。随后，可以将这些用户添加到任何分区中的任何组。因此，您可以将用户添加到配置分区的 Administrators 组，该组嵌套在所有应用程序分区( Application Partition )的 Administrators 组中。这一更改使得 AD LDS 用户能够管理 AD LDS 实例，而无需再要求使用 Windows 用户。要启用此新功能，请在前面描述的 CN=`Directory Service`对象的`msDS-Other-Settings`属性中设置`ADAMAllowADAMSecurityPrincipalsInConfigPartition=1`。

#### 新增和更新的工具

早期版本的 AD LDS 面临的最大初始抱怨（也是部署障碍）之一是缺少工具。Microsoft 通过创建*ADSchemaAnalyzer*和*ADAMSync*等新工具，以及更新 AD Sites and Services 和 LDP 等现有 AD 工具以便与 AD LDS 协同工作，帮助解决了这一问题。我们稍后将介绍一些可用的工具。

### 20.4. AD LDS 安装

AD LDS 安装分为两个主要部分：安装基础组件和安装新实例。基础组件安装每台服务器只需执行一次，而每当您要安装新实例或现有实例的副本时，都需要执行新实例安装。

> **当前版本补充**：Windows Server 2025 对新建 AD LDS 配置集和副本安装提出了功能级别前提。新建的 AD LDS 配置集必须使用 Windows Server 2016 或更高功能级别；将 AD LDS 副本加入现有配置集时，现有配置集也必须已经达到 Windows Server 2016 或更高功能级别。Windows Server 2025 的 AD LDS 部署不能只检查操作系统版本和端口，还必须先检查配置集的 `msDS-Behavior-Version` 与复制兼容性。不要通过手动修改该属性绕过前提条件；在旧更新级别上手动把 LDS 功能级别改为 2016 还曾导致实例无法启动，部署前应安装当前累积更新并使用受支持的管理流程。参见 [Microsoft：Windows Server 2025 新功能](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-windows-server-2025) 和 [Microsoft：LDS 服务启动失败](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/lds-service-startup-fails)。



#### 安装服务器角色

基础安装非常简单，只需启动服务器管理器( Server Manager )并添加活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS )角色即可。安装完成后，您可以使用 AD LDS 安装向导在服务器上配置一个或多个实例。

#### 安装新的 AD LDS 实例

完成服务器角色安装后,您可能需要安装新的活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)实例。此过程也相当简单,尽管不如服务器角色安装那么简单。安装新实例时,您需要准备好表 20-1中列出的问题的答案。



表 20-1. 新实例安装问题

| 问题                                                         | 说明                                                         | 示例                                                  |
| ------------------------------------------------------------ | ------------------------------------------------------------ | ----------------------------------------------------- |
| 唯一实例还是副本?(图 20-2) | 是要使用现有实例复制配置和架构,还是要创建一个全新的实例? | 唯一实例                                              |
| 实例名称?(图 20-3) | 该值会追加到字符串"ADAM_"之后,用于指定运行此实例的活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)服务名称,此名称会列在"添加/删除程序"对话框中。 | AddressBook                                           |
| LDAP 端口号?(图 20-4) | 用于侦听标准 LDAP 请求的 TCP 端口。                          | 389                                                   |
| SSL 端口号?(图 20-4) | 用于侦听基于 SSL 的安全 LDAP(LDAPS)请求的 TCP 端口。         | 636                                                   |
| 是否创建应用程序目录分区?(图 20-5) | 选择是否希望由实例创建过程创建应用程序分区。首次设置 AD LDS 时建议采用此做法。 | 是                                                    |
| 分区名称?(图 20-5) | 初始应用程序分区要使用的名称,仅当您决定在实例安装期间由 AD LDS 创建初始分区时才需要指定。 | `CN=addressbook`                                      |
| 数据文件位置?(图 20-6) | 您希望将 AD LDS 数据文件放在什么位置?                        | *E:\AD LDS\AddressBook\data*                          |
| 数据恢复文件?(图 20-6) | 您希望将 AD LDS 日志文件放在什么位置?                        | *E:\AD LDS\AddressBook\data*                          |
| 服务帐户?(图 20-7) | 用于运行此 AD LDS 实例的服务帐户。除非服务器是 NT4 域的成员,或者处于工作组中且您需要副本,否则建议使用网络服务( Network Service )。 | 网络服务                                              |
| 初始管理员?(图 20-8) | 最初应将此实例的管理权限分配给哪个组或用户?                  | 当前登录的用户                                        |
| 是否导入 LDIF 文件?(图 20-9) | 指定是否要导入 `user`、`userProxy`、`inetOrgPerson` 以及授权管理器( Authorization Manager )的部分基本 Microsoft 架构定义。 | 导入                                                  |
| 要导入的文件?(图 20-9) | 从显示的 LDIF 文件中选择要导入的文件。                       | *MS-InetOrgPerson.LDF**MS-User.LDF**MS-UserProxy.LDF* |

当你已就绪、能够回答表 20-1中的所有问题后,即可从控制面板或开始菜单的"管理工具"部分选择"活动目录轻型目录服务设置向导"( Active Directory Lightweight Directory Services Setup Wizard ,AD LDS Setup Wizard),启动实例安装(图 20-1)。




![Launching the AD LDS Setup Wizard](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663564.webp)


图 20-1. 启动 AD LDS 设置向导

> **注意**：你也可以运行 *%windir%\ADAM\ADAMinstall.exe* 来启动此向导。

这将启动一个标准的 Windows 安装向导。第一个重要对话框（参见图 20-2）会询问你是要安装活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS )的唯一实例，还是要创建现有实例的副本。副本将在安装 AD LDS 副本一节中介绍；目前，请选择“唯一实例”（默认选项）。当你安装唯一实例时，你创建的实例不与任何其他 AD LDS 实例关联，并且具有全新的 AD LDS 架构和所有默认配置设置。你将无法将此实例配置为与当前存在的任何其他实例进行复制，不过你可以创建另一个新实例并将其安装为此实例的副本。




![Setup Options dialog](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663565.webp)


图 20-2. 安装选项对话框

下一个对话框（参见图 20-3）允许你指定实例的名称。此名称会追加到字符串 `ADAM_` 之后，并用作运行该实例的服务的名称。该名称还会用于“添加/删除程序”对话框，以便你以后在需要时卸载此实例。服务器上安装的第一个实例的默认实例名称为 *Instance1*。如果你使用名称 *Instance1*，则下次默认实例名称将为 *Instance2*，依此类推。




![Instance Name dialog](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663566.webp)


图 20-3. 实例名称对话框

选择实例名称后，将显示一个对话框（参见图 20-4），允许你指定用于标准 LDAP 和 LDAPS 的端口。默认端口为 389 和 636，但它们只是默认值，并非每台服务器都可直接使用。如果同一服务器已经运行 AD DS、其他 LDAP 服务或另一个 AD LDS 实例，就必须为新实例选择未被占用的 TCP 端口；同一主机上的每个 AD LDS 实例也必须使用各自独立的端口。应用程序连接字符串、服务连接点（SCP）和防火墙规则都应使用实际配置的端口。




![LDAP/LDAPS port selection](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663567.webp)


图 20-4. LDAP/LDAPS 端口选择

默认情况下，活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)中创建的唯一分区是配置分区( Configuration Partition )和架构分区( Schema Partition )。实例安装允许你在“应用程序目录分区( Application Directory Partition )”对话框中创建一个初始应用程序目录分区（请参阅图 20-5）。此对话框的默认选项是“否，不创建应用程序目录分区。”如果你更改默认值，请在“分区名称”（Partition name）字段中输入要创建的分区的可分辨名称( Distinguished Name ,DN)。




![Application Directory Partition dialog](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663568.webp)


图 20-5. 应用程序目录分区对话框

AD LDS 允许你选择数据库和日志文件的存放位置（请参阅图 20-6）。数据库文件位置在“数据文件”（Data files）字段中指定，其中包括 DIT 文件以及临时数据库 EDB 和 CHK 文件。事务日志文件位置在“数据恢复文件”（Data recovery files）字段中指定，其中包括保存数据库事务信息的日志文件。在高性能配置中，根据服务器的磁盘配置，通常建议将这两组文件分散到不同的物理驱动器上。至少，你可能需要将它们从默认位置移走，默认位置位于系统驱动器上的 *Program Files\Microsoft ADAM\<instancename>* 文件夹中。




![File Locations dialog](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663569.webp)


图 20-6. 文件位置对话框

Microsoft 已将 AD LDS 设计为默认以 *Network Service* 帐户运行。这一点很好，通常应坚持使用此默认设置。但是，如果你不想以 *Network Service* 运行，可以选择将安全上下文更改为你选择的任何 Windows 用户（请参阅图 20-7）。只有在以下情况下才需要进行此更改：你运行在 Windows NT4 域中，运行在工作组模式下并希望拥有副本，或者需要为具有共享名称的一组负载均衡的 AD LDS 服务器提供访问权限。在这些情况下，AD LDS 将需要使用专用的 Windows 帐户。




![Service Account Selection dialog](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663570.webp)


图 20-7. 服务帐户选择对话框

接下来遇到的对话框至关重要；你需要在此指定活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)实例的初始管理员（见图 20-8）。默认值为安装该实例的用户，但可考虑改用本地 Administrators 组，或者更好的做法是，创建一个专门用于管理此 AD LDS 实例的域组。

![AD LDS Administrators dialog](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663571.webp)

图 20-8. AD LDS 管理员对话框

与大多数其他 Windows 应用程序截然不同，服务器上的 Administrators 组无法控制 AD LDS 的内部数据或配置，除非将该组专门添加到配置容器( Configuration container )的 Administrators 组（或者，如果你愿意，称为角色）。从安全角度看，这很好；但万一你因某种原因无法访问该组中的用户，一旦如此，你就失去了对该实例的控制。

需要做出决定的最后一个对话框（见图 20-9）涉及 AD LDS 应导入哪些 LDIF 文件。默认不导入任何文件，这样只会提供 AD LDS 基础架构。但是，如果你希望通过这些 LDIF 文件添加功能，则应允许安装程序导入它们。如果稍后决定要合并其中任何架构更新，只需使用 *ldifde.exe* 导入即可。这些 LDIF 文件位于文件夹 *%windir%\ADAM* 中。

表 20-2 说明了这些 LDIF 文件。

表 20-2. AD LDS 实例安装 LDIF 文件

| 文件名 | 包含内容 |
| -------------------------------- | ------------------------------------------------------------ |
| *MS-AdamSyncMetadata.LDF* | 使用活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)同步所需的元数据架构扩展。 |
| *MS-ADLDS-DisplaySpecifiers.LDF* | 将 GUI 工具用于 AD LDS 所需的显示说明符( Display Specifier )架构和数据。 |
| *MS-AZMan.LDF* | Microsoft 授权管理器( Microsoft Authorization Manager ,AZMan)所需的对象和属性。AZMan 是一种基于角色的访问控制框架。 |
| *MS-InetOrgPerson.LDF* | `inetOrgPerson` 对象定义。 |
| *MS-User.LDF* | Active Directory `user` 定义。可绑定对象类,受信者存在于 AD LDS 中。 |
| *MS-UserProxy.LDF* | AD LDS `userProxy` 定义。可绑定对象类,受信者存在于 Windows 中(本地或域中)。 |
| *MS-UserProxyFull.LDF* | 带 `user` 类附加属性的 AD LDS `userProxy` 定义。可绑定对象类,受信者存在于 Windows 中(本地或域中)。 |

![AD LDS LDIF import dialog](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663572.webp)

图 20-9. AD LDS LDIF 导入对话框

完成 LDIF 文件对话框后,将显示一个“准备安装”对话框,其中列出您所做的选择。如果接受这些选择,请单击“下一步”;将创建 AD LDS 实例,并会看到一个对话框,提示您已成功完成 AD LDS 安装向导。单击“完成”以完成安装过程。

#### 安装 AD LDS 副本

安装活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS )副本( replica ),也称加入配置集( configuration set ),与创建全新的独立 AD LDS 实例非常相似。除了创建独立实例时需要回答的那些问题外,你还必须回答以下几个问题:要加入哪个配置集,以及要复制哪些内容。

加入配置集意味着你选择与另一个 AD LDS 实例(或副本)共享配置分区( configuration partition )和架构分区( schema partition ),就像同一林( forest )中的域控制器( Domain Controller ,DC )一样。此外,你还可以选择将全部、部分、一个或零个应用程序分区( application partition )复制到配置集中全部、部分、一个或零个其他副本上。图 20-10展示了在服务器 *SERVER1*、*SERVER2* 和 *SERVER3* 之间共享的一个复杂配置集。




![Complex configuration set](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663573.webp)


图 20-10. 复杂配置集

这看起来可能非常复杂,但实际配置起来却相当简单。你需要先规划好哪些分区应当放在哪里,然后逐个安装每个副本,并为复制配置好相应的应用程序分区。

将副本安装到配置集时,需要额外回答的问题列于表 20-3中。



表 20-3. 副本安装问题

| 问题 | 说明 | 示例 |
| ------------------------------------------------------------ | ------------------------------------------------------------ | -------------------- |
| 源服务器?(图 20-12) | 配置集( Configuration Set )中任意服务器的完全限定域名( Fully Qualified Domain Name ,FQDN),用于从该服务器复制初始配置。 | *k8devlds01* |
| 源服务器 LDAP 端口?(图 20-12) | 要加入的实例的 LDAP 端口。 | 389 |
| 配置集管理凭据?(图 20-13) | 在配置集中具有管理权限的用户的凭据。 | MYCORP\administrator |
| 要复制的应用程序分区?(图 20-14) | 要将哪些应用程序分区( Application Partition )(如果有的话)复制到此特定副本。 | `cn=addressbook` |

准备好表 20-1和表 20-3中各问题的答案后,即可像创建新实例时那样启动实例创建过程。进入设置选项对话框时,选择“现有实例的副本”(参见图 20-11)。




![Setup Options dialog](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663574.webp)


图 20-11. 设置选项( Setup Options )对话框

向导将继续沿用安装唯一实例时的流程,依次显示图 20-3 和图 20-4 中的对话框。此后,向导将开始显示一些新的对话框。第一个新对话框用于指定要加入的配置集中某个 AD LDS 实例的连接信息(见图 20-12)。你需要同时指定该服务器的完全限定域名( Fully Qualified Domain Name ,FQDN)以及该实例侦听 LDAP 连接所使用的端口。




![Configuration set instance information](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663575.webp)


图 20-12. 配置集实例信息

指定配置集实例的连接信息之后,还需要为该配置集指定管理凭据(见图 20-13)。这显然是为了确保你确实有权将新的 AD LDS 实例添加到该配置集中。如果任何人都能随意添加新实例,安全性就无从谈起了。




![Credentials for the configuration set join](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663576.webp)


图 20-13. 用于加入配置集的凭据

最后显示的新对话框如图 20-14 所示,你可以在其中选择希望由该特定副本( Replica )来保留哪些应用程序分区( Application Partition )的副本(如果有的话)。回顾图 20-11 可以看到,你可以选择配置集中存在的任意数量的应用程序分区。在非常简单的配置集中,可能只有一个应用程序分区,且该分区由所有副本共享。而在非常复杂的配置集中,副本数量可以任意多,每个副本既可以复制、也可以不复制任意数量的分区。同样地,复杂配置集的配置过程相当简单;但监控和管理则另当别论了。




![Application partitions to add to the replica](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663577.webp)


图 20-14. 要添加到副本的应用程序分区

此对话框之后,您将返回常规的唯一实例安装过程,下一个对话框是"文件位置"对话框,如图 20-6 所示。逐步完成向导其余的对话框,在向导末尾单击"完成"后,您就拥有了一个新的副本。

AD LDS 还有一些我们尚未提及的额外安装选项。您可以执行无人值守安装,也可以从介质安装应用程序。使用 *ADAMinstall.exe* 从命令行启动安装过程时,可以指定这些选项。键入 **`ADAMinstall /?`** 或参阅 AD LDS 帮助文件以了解更多信息。

> **注意**：配置完副本后，你常会注意到：该副本会立即与你在此前"加入配置集"( Joining a Configuration Set )对话框中指定的实例建立复制连接（图 20-12），但其他副本均未与新副本建立复制连接。这完全正常；新副本的信息传遍整个配置集、并构建出已纳入该新副本的相应复制拓扑，都需要一些时间。

若要加快这一过程，可以使用 *repadmin.exe* 命令行工具来生成这些连接。具体而言，要使用 */AddRepsTo* 开关。键入 *repadmin /experthelp* 即可获得该开关的帮助信息。*repadmin* 是判断复制状况是否健康、并修复所遇问题的最实用工具之一。这一点对活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS )和活动目录( Active Directory ,AD )同样适用。

#### 启用回收站

第 18 章介绍过的活动目录回收站( Active Directory Recycle Bin )，可在运行于 Windows Server 2008 R2 或更高版本 AD LDS 服务器上的 AD LDS 配置集中使用。启用回收站需要执行若干手动步骤。

如果你的 AD LDS 配置集最初是在 Windows Server 2008 R2 之前创建的，则必须先升级配置集架构并提升配置集的功能级别。首先，使用以下命令升级架构：




```
C:\Windows\ADAM> ldifde.exe -i -f MS-ADAM-Upgrade-2.ldf -s server:port -$ adamschema.cat
```


接下来，使用 Windows PowerShell 提升配置集的功能级别：




```
Set-ADObject -Identity `
'CN=Partitions,CN=Configuration,CN=<configuration set guid>' `
-Replace @{'msds-Behavior-Version'=4} -Server server:port
```




> **注意**：只有当所有 AD LDS 服务器都运行 Windows Server 2008 R2 或更高版本后，才能提升配置集的功能级别。

最后，即可为配置集启用活动目录回收站：




```
Enable-ADOptionalFeature 'Recycle Bin Feature' -Scope ForestOrConfigurationSet 
-Server server:port -Target 'CN=Configuration,CN=<configuration set guid>'
```




> **警告**：回收站一经启用便无法禁用。启用回收站还会导致无法回退配置集的功能级别。请务必先测试那些利用 DirSync 控制和/或搜索已删除对象的应用程序。

### 20.5. 工具

AD LDS 引入了一些新工具和其他更新工具，大多数 Active Directory 管理员应该对这些工具都很熟悉。仅为了获得这些工具，就值得部署 AD LDS。表 20-4 列出了 AD LDS 附带的所有工具。前四个工具位于 *%windir%\ADAM* 目录中。

表 20-4. AD LDS 工具

| 文件名 | 描述 |
| ------ | ---- |
| *ADAMinstall.exe* | AD LDS 实例安装程序。 |
| *ADAMsync.exe* | 将数据从 Active Directory 同步到 AD LDS。 |
| *ADAMuninstall.exe* | AD LDS 实例移除程序。 |
| *ADSchemaAnalyzer.exe* | 架构比较工具，用于协助进行架构差异分析和同步。可与 AD 和 AD LDS 配合使用。 |
| *dsdbutil.exe* | AD LDS 实例数据库管理工具。 |
| *dsmgmt.exe* | AD LDS 实例配置管理工具。 |

#### ADAM Install

ADAM Install 是通过选择“Active Directory 轻型目录服务安装向导”菜单启动的图形界面工具。您可以选择直接启动该应用程序以启用高级安装对话框，从而允许您从文件安装应用程序分区。如果您希望自动化 AD LDS 实例安装，还可以指定无人参与安装应答文件。

#### ADAM Sync

这是一个命令行工具，提供基本的同步功能，用于从 AD 填充 AD LDS 信息。它面向的是仅需要单向数据馈送、且不需要 Identity Integration Feature Pack（IIFP）或 Microsoft Forefront Identity Manager（FIM）额外开销的管理员，后两者均支持双向同步。

#### ADAM Uninstall

此工具允许您在命令行中从服务器移除 AD LDS 实例。

#### AD 架构分析器

这是一款极为实用的图形界面工具，能够分析两个 LDAP 目录架构(无论来自实时环境还是 LDIF 文件)，并以图形化方式展示它们之间的差异，即所谓的“增量”。该工具还能生成一个包含两个架构间所有差异的 LDIF 文件，便于您导入此 LDIF 文件以同步两者。当遇到供应商未提供显示更改的 LDIF 文件以便于审查的应用程序时，AD 架构分析器尤为有用。此外，您还可以利用 AD 架构分析器将开发环境中的架构更改导出至 LDIF 文件，为在生产环境中实施这些更改做好准备。

#### AD 架构 MMC 管理单元

您可以利用 Active Directory 架构 MMC 管理单元，以与管理 AD 架构相同的方式管理 AD LDS 配置集的架构。要连接到 AD LDS 配置集，请按照以下步骤操作：

1. 启动 AD 架构 MMC 管理单元。

   > **注意**：AD 架构 MMC 管理单元默认已安装但未注册。首次在服务器上使用前，需从提升权限的命令提示符中运行 `regsvr32 schmmgmt.dll`。注册 DLL 后，可通过开始→运行→输入 `mmc`，然后选择文件→添加/删除管理单元，并添加 Active Directory 架构来创建包含该管理单元的 MMC 控制台。

2. 在左侧根节点 Active Directory 架构上右键单击，选择“更改 Active Directory 域控制器”。

3. 选择“此域控制器或 AD LDS 实例”。

4. 双击“<在此处输入目录服务器名称[:端口]>”，并输入您的 AD LDS 服务器的 FQDN 及端口号。

#### ADSI Edit

可以使用 ADSI Edit 连接到 AD LDS 实例，与连接 AD 域非常类似。要连接到 AD LDS 实例，请右键单击左侧的 ADSI Edit 节点，然后单击“连接到”。指定要连接的分区的 DN 以及承载该分区的服务器（和端口），如图 20-15 所示。您还可以选择使用“高级”按钮指定用于连接的显式凭据。




![Connecting ADSI Edit to an AD LDS instance](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663578.webp)


图 20-15. 将 ADSI Edit 连接到 AD LDS 实例

ADSI Edit 包含一个特殊的组成员身份编辑器，在处理 AD LDS 时非常有用，因为它可以解析 SID 以将域用户添加到组中，还允许您在 AD LDS 组中嵌套 AD LDS 安全主体。图 20-16 显示了 ADSI Edit 组成员身份编辑器。




![ADSI Edit group membership editor](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663579.webp)


图 20-16. ADSI Edit 组成员身份编辑器



#### dsdbutil

*dsdbutil* 命令行工具具有 Active Directory *NTDSUTIL* 工具的一部分功能，仅用于管理 AD LDS。AD LDS 服务器可以使用 *ntdsutil* 进行管理，但 *dsdbutil* 是专门为 AD LDS 配置的，不能用于 Active Directory。您可以使用此工具执行所有底层数据库管理任务，例如权威还原、压缩文件、完整性检查等。



#### dsmgmt

与 *dsdbutil* 一样，*dsmgmt* 命令行工具具有 Active Directory *NTDSUTIL* 工具的一部分功能，并且专门配置用于 AD LDS 服务器。您可以使用此工具控制各种 AD LDS 配置设置、对已退役的 AD LDS 实例进行元数据清理，以及创建和删除命名上下文。



#### ldifde

*ldifde* 是一个命令行工具，用于以 LDIF 格式导入或导出 Active Directory 对象。与 *csvde* 不同，*ldifde* 可用于更新以及创建和删除 AD LDS 或 Active Directory 中的对象。LDIF 是用于所有基于 LDAP 的目录的标准格式，通常也是您从需要架构修改的应用程序接收架构更新信息时所采用的格式。对于 AD 和 AD LDS 管理员及开发人员来说，熟悉 LDIF 格式总体以及 *ldifde* 工具本身非常重要。

#### LDP

LDP 是一款图形用户界面( Graphical User Interface ,GUI)工具,用于浏览、搜索或更新活动目录( Active Directory ,AD)或活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)。你可以按树形层次结构查看目录,也可以构造标准轻量目录访问协议( Lightweight Directory Access Protocol ,LDAP)查询。LDP 几乎支持登录任意 LDAP 客户端或服务器控制项,还可用于查找已删除对象或其他需要特殊查询的项。如果你打算在 AD LDS 中管理安全描述符(访问控制列表, Access Control List ,ACL),那就需要熟悉 LDP。



#### repadmin

*repadmin* 命令行工具的基本功能是显示和管理一组目录服务器的复制拓扑。但 *repadmin* 用得越多,你会发现它能做的事也越多:从显示对象元数据到更新服务主体名称( Service Principal Name ,SPN),再到显示信任关系、转换时间戳等等。当你通过运行 *repadmin /?* 所显示的开关弄清了它的全部功能后,就可以进一步研究运行 *repadmin /experthelp* 时显示的额外开关了。

### 20.6. AD LDS 架构

前面已经介绍过，AD LDS 的初始架构只包含完整 Active Directory 架构中的一小部分内容。不过，AD LDS 支持与 Active Directory 类似的架构扩展机制，因此可以根据需要扩充类和属性的定义，使其接近所需的 AD 架构。这也使 AD LDS 成为测试 Active Directory 架构变更的理想环境。由于架构扩展的工作方式相似，而且可以快速删除并重新创建 AD LDS 实例，管理员便能反复测试新的定义，直到它们满足实际需求。还可以在一台计算机上同时运行多个实例，让它们使用不同版本的架构，以便直接比较测试结果。有关 AD 和 AD LDS 架构的更多内容，请参阅第 5 章和第 17 章。

#### 默认安全描述符

与 Active Directory 的默认架构不同，AD LDS 基础架构中的 `classSchema` 对象不会在 `defaultSecurityDescriptor` 属性中预先定义访问控制项（Access Control Entry，ACE）。因此，除非创建目录对象时显式提供了包含 ACE 的安全描述符，否则新对象不会具有来自类默认安全描述符的显式 ACE。这样，默认访问控制主要依赖继承的 ACE。如第 16 章介绍 Active Directory 安全机制时所述，采用这种方式可以简化权限委派的设计与管理。虽然 AD LDS 不要求新增类必须遵循这一模型，但作者强烈建议沿用这种方式，除非存在充分理由需要采用其他设计。

#### 可绑定对象与可绑定代理对象

如前所述，可以为导入 AD LDS 的对象类定义相应的绑定功能。支持绑定的对象分为两类：可绑定对象和可绑定代理对象。*可绑定对象（Bindable Object）*由 AD LDS 直接进行身份验证，其凭据数据存储在 AD LDS 数据库中，例如 `user` 对象。*可绑定代理对象（Bindable Proxy Object）*则由 Windows 实际验证身份，AD LDS 仅负责代理身份验证请求，`userProxy` 对象就是一个例子。

若要实例化给定 `objectClass` 的可绑定对象或可绑定代理对象,必须将 `msDS-BindableObject` 或 `msDS-BindProxy` 类静态关联为给定 `objectClass` 的辅助类。如果同时将这两个类关联到给定 `objectClass`,则 `msDS-BindableObject` 优先。



> **注意**：不能在已有的 `classSchema` 对象上事后添加上述辅助类；必须在最初定义对象类时指定。这一限制是因为不能向已有的类定义添加此处所需的必需属性。

### 20.7. 使用 AD LDS

现在您已经了解了什么是活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)以及如何安装它，您可能正面对一个空的 AD LDS，琢磨着：“接下来做什么？”本节将引导您完成一些常见且简单的任务，包括创建应用程序分区( Application Partition )并向其中填充一些数据。这些示例假设您已使用 *MS-User.LDF* 和 *MS-UserProxy.LDF* 文件安装了 AD LDS 实例。所有示例都将使用 LDAP 数据交换格式( LDAP Data Interchange Format ,LDIF) 文件和 *ldifde.exe* 进行更新，因为此工具适用于每个服务器，且无需脚本知识。如果您熟悉脚本编写或其他 LDAP 应用程序，也可以使用它们。



> **注意**：如果您更喜欢使用命令行工具而不是基于 GUI 的工具，请将您的 Web 浏览器指向 [http://www.joeware.net](http://www.joeware.net/) 并下载 *admod* 和 *adfind* 免费实用程序。这些命令行工具专门针对 Active Directory 和 AD LDS 进行了优化，并具有若干内置功能，可利用通过活动目录服务接口( Active Directory Service Interfaces ,ADSI) 无法获得的特殊功能。

#### 创建应用程序分区

通常，使用 AD LDS 并向其中添加数据的首要步骤是创建一个应用程序分区来存储这些数据。如果在实例安装期间已经创建了应用程序分区，那么除非您希望在同一实例中创建额外的应用程序分区，否则无需担心此步骤。

AD LDS 允许您使用任何容器类作为应用程序分区的根。如果您希望应用程序分区的根为 `container`、`domainDNS`、`organizationalUnit`、`c`、`o`，甚至 `user`，都可以轻松设置。创建应用程序分区只需指定三项数据：可分辨名称( Distinguished Name ,DN)、`objectClass` 和 `instanceType`。`instanceType` 属性的值必须始终为 `5`，因此您只需确定两个属性：DN 和 `objectClass`。

可分辨名称是分区根的完全限定名称。这是您访问应用程序分区时将使用的值。`objectClass` 是您希望根对象所属的类型，该选择将影响根的 DN。例如，如果您选择 `organizationalUnit`，则 DN 将以 `OU=` 开头。

以下示例将创建多个具有不同对象类的应用程序分区。如果您只想创建一个分区，请仅复制您希望使用的应用程序分区类型。

创建一个名为 *create_app_parts.ldf* 的 LDIF 文件，内容如下：




```
# Container-type application partition
dn: cn=AddressBook
changetype: add
objectClass: container
instanceType: 5

# Organizational Unit-type application partition
dn: ou=products
changetype: add
objectClass: organizationalUnit
instanceType: 5

# Domain DNS-type application partition
dn: dc=mycorp,dc=com
changetype: add
objectClass: domainDNS
instanceType: 5

# Organization (X.500)-type application partition
dn: o=mycorp,c=us
changetype: add
objectClass: organization
instanceType: 5
```


创建 LDIF 文件后，运行以下命令：




```
> ldifde -i -f create_app_parts.ldf -s <server>:<ldap_port>
```

> **注意**：AD LDS 可以在一台主机上运行多个实例，因此本章使用 `-s <server>:<port>` 指定服务器和目标实例的 LDAP/LDAPS 端口。此写法与仅连接 AD DS 默认端口的常见 `ldifde -s <server>` 示例不同。






> **注意**：您也可以使用 *ntdsutil.exe* 创建应用程序分区。



#### 创建容器

在 AD LDS 中创建容器与在 Active Directory 中创建容器完全相同。以下示例将在 *AddressBook* 应用程序分区根下创建多个容器。

创建一个名为 *create_containers.ldf* 的 LDIF 文件，内容如下：




```
# Users container
dn: cn=users,cn=AddressBook
changetype: add
objectClass: container

# User Proxies container
dn: cn=userproxies,cn=AddressBook
changetype: add
objectClass: container

# Groups container
dn: cn=groups,cn=AddressBook
changetype: add
objectClass: container
```


创建 LDIF 文件后，运行以下命令：




```
> ldifde -i -f create_containers.ldf -s <server>:<ldap_port>
```

#### 创建用户

在活动目录轻型目录服务(Active Directory Lightweight Directory Services,AD LDS)中创建用户与在 Active Directory 中创建用户类似。一个较为明显的差异是 AD LDS 用户没有 `sAMAccountName` 属性。尽管可以定义该属性并将其链接到 `user` 类，但它不会具有与 Active Directory 中相同的特殊属性，例如强制唯一性。

以下示例将在之前创建的 Users 容器下创建若干用户。

创建一个名为 *create_users.ldf* 的 LDIF 文件，内容如下：




```
dn: cn=g.washington,cn=users,cn=AddressBook
changetype: add
objectClass: user
userPrincipalName: GWashington
mail: George_Washington@cohovines.com
displayName: Washington, George
telephoneNumber: 202.555.3452
userPassword: SecureInitialPassword1!

dn: cn=j.madison,cn=users,cn=AddressBook
changetype: add
objectClass: user
userPrincipalName: JMadison
mail: James_Madison@cohovines.com
displayName: Madison, James
telephoneNumber: 202.555.3453
userPassword: SecureInitialPassword1!

dn: cn=j.adams,cn=users,cn=AddressBook
changetype: add
objectClass: user
userPrincipalName: JAdams
mail: John_Adams@cohovines.com
displayName: Adams, John
telephoneNumber: 202.555.3455
userPassword: SecureInitialPassword1!

dn: cn=t.jefferson,cn=users,cn=AddressBook
changetype: add
objectClass: user
userPrincipalName: TJefferson
mail: Thomas_Jefferson@cohovines.com
displayName: Jefferson, Thomas
telephoneNumber: 202.555.3454
userPassword: SecureInitialPassword1!
```


创建 LDIF 文件后，运行以下命令：




```
> ldifde -i -f create_users.ldf -s <server>:<ldaps_port>
```




> **警告**：默认情况下，使用 *ldifde.exe* 在 Active Directory 中创建已启用的用户需要 128 位 SSL 连接，并且需要对引号内 Unicode 版本的密码进行 Base64 编码。有关详细信息，请参阅 http://support.microsoft.com/kb/263991。

对于 AD LDS，`userPassword` 是具有专门密码修改语义的属性，并不是 `unicodePwd` 的字面写入别名。它使用 UTF-8 密码字符串，不需要 `unicodePwd` 所要求的引号和 BER 编码，因此 LDIF 文件可以直接写入该属性值；但密码操作仍受安全连接要求约束，除非已通过 *dsmgmt* 按受控场景放宽该要求，否则应使用 SSL/TLS 或满足强度要求的 SASL 保护连接。还要注意，LDIF 文件本身会以明文保存密码；传输连接加密并不会保护磁盘上的文件。生产环境应限制文件 ACL、避免将含密码的 LDIF 纳入版本控制，并在导入后按组织的秘密数据处理要求清理临时文件。



> **注意**：Windows Server 2003 及更高版本的域控制器( Domain Controller ,DC)也能够使用 `userPassword` 属性代替 `unicodePwd`；但您必须通过 `dsheuristics` [属性](http://bit.ly/13ydHe0)启用该功能。

在 AD LDS 中，`userPassword` 不仅可用于创建用户时设置初始密码，也可以通过 LDAP Modify 执行后续密码更改或管理员重置；它具有专门的密码修改语义，而不是普通的目录属性写入。两种属性的编码方式不同：`userPassword` 使用 UTF-8 字符串，不需要在密码两侧添加引号；`unicodePwd` 使用带引号的 UTF-16 字符串，并按协议要求进行 BER 编码。使用 `userPassword` 更改密码时，LDAP Modify 采用先 Delete 旧值、再 Add 新值的操作；重置密码时使用单个 Replace 操作。两者都受相应的密码修改权限和安全连接要求约束。参见 [MS-ADTS：userPassword](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f3adda9f-89e1-4340-a3f2-1f0a6249f1f8) 和 [MS-ADTS：密码修改操作](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/3983110d-4d24-4a59-baeb-db5b863a92c6)。

使用 ADSI 脚本、*ldp.exe* 或命令行工具(例如前面提到的免费工具 *admod.exe*)处理密码要方便得多。

#### 创建用户代理

`userProxy` 是 AD LDS 提供的示例 Bind Proxy 对象类。它通过 `objectSID` 属性引用一个活动的 Windows 用户账户；该 SID 必须对应可由宿主 Windows 操作系统验证凭据的用户主体，不能把 Windows 组 SID 当作可绑定的用户身份。`objectSID` 必须在创建对象时提供，之后不能随意更改。Bind Proxy 不是 AD LDS 自身的账户对象，也不保存底层 Windows 账户的密码。若应用程序需要在 AD LDS 中引用 Windows 组，可使用 `foreignSecurityPrincipal` 或在支持的组成员属性/ACL 中引用该组 SID，而不是将组 SID 放入 `userProxy`。参见 [MS-ADTS：Bind Proxies](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/2ed97617-00a9-4f8c-8005-23a5f926111f) 和 [MS-ADTS：Add 操作对 Bind Proxy SID 的约束](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7dfeb38c-3cb9-4215-ae1c-ef209fd251ae)。

客户端以 `userProxy` 对象的 DN 或 UPN 作为 LDAP Bind 名称，并通过简单绑定提交 Windows 账户凭据。默认情况下，AD LDS 的 `RequireSecureProxyBind` 设置要求该绑定使用 TLS/SSL 或满足强度要求的 SASL 保护。AD LDS 从代理对象读取 SID，并将凭据交由宿主 Windows 操作系统验证。MS-ADTS 将具体的底层验证方式定义为实现相关行为，因此不应把某一个 Windows API 调用名称视为协议强制要求。验证成功后，AD LDS 使用 Windows 返回的安全上下文，并补充适用的 AD LDS 内置 SID 和目录组成员关系，形成该 LDAP 连接的授权上下文。

- 被引用 Windows 账户自身的 SID；
- 该 Windows 账户在本机、域或受信任域中的 Windows 组成员 SID；
- AD LDS 中以该 SID 为成员的目录组；
- AD LDS 为该连接加入的适用内置 SID，例如 Authenticated Users、Everyone 及相关分区的 Users 组。

参见 [MS-ADTS：受支持的安全主体类型与 Bind Proxy](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/89ea294a-5b65-47bc-8ed5-51cc925858a7) 和 [MS-ADTS：AD LDS 安全上下文构造](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/5fc59d2e-0b88-48a4-9ddc-444ae33de1b5)。

下面的示例将在前面创建的 userProxies 容器下创建一个 UserProxy 对象。

创建一个名为 *create_userproxies.ldf* 的 LDIF 文件,内容如下:




```
dn: cn=joeproxy,cn=userproxies,cn=AddressBook
changetype: add
objectClass: userProxy
objectSID: S-1-5-21-2571958876-650952397-806722693-1108
userPrincipalName: joeproxy
```


创建 LDIF 文件后,运行以下命令:




```
> ldifde -i -f create_userproxies.ldf -s <server>:<ldap_port>
```


在本示例中,域用户的 `objectSID` 在 *joeproxy* 的 `objectSID` 属性中指定。每当使用 *joeproxy* 用户绑定到 AD LDS 时,它都会通过 `LogonUser` 将该身份验证代理到 Windows,并依据示例中具有该 `objectSID` 的用户来验证所提供的凭据。

##### 特殊注意事项

`userProxy` 对象可以使用任何能够通过该活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)实例所在服务器的信任通道进行身份验证的 Windows 用户。这包括本地计算机用户、域用户和受信任域用户。如果选择使用本地用户，需要牢记：只有该用户所在的计算机才能对该用户进行身份验证。对于复制的 AD LDS 实例而言，这有明显影响；配置集中只有一个实例能够对该用户进行身份验证。如果只希望允许访问单个副本，这可能正是你想要实现的目标，但总体而言，如果让不熟悉此特殊配置的人参与进来，这会令人困惑且难以排查故障。

`userProxy` 对象的另一个特殊注意事项与对象创建有关。如果某个 Windows 用户的 SID 已作为 `foreignSecurityPrincipal` 添加到 AD LDS 实例，则不允许创建具有相同 SID 的 `userProxy` 对象。目录修改会被拒绝，并返回“unwilling to perform”错误。

#### 重命名用户

在任何包含用户信息的通讯簿或其他应用程序中，重命名操作都是一项常见任务。人们可能会结婚、离婚，或因其他原因更改姓名，并且通常希望这些更改能在包含其姓名的目录中得到反映。

以下示例将重命名之前创建的几位用户。

创建一个名为 *rename_users.ldf* 的 LDIF 文件，内容如下：




```
dn: cn=g.washington,cn=users,cn=AddressBook
changetype: modify
replace: userPrincipalName
userPrincipalName: George.Washington
-
replace: mail
mail: george.washington@cohovines.com
-
replace: displayName
displayName: George Washington
-
dn: cn=g.washington,cn=users,cn=AddressBook
changetype: modrdn
newrdn: george.washington
deleteoldrdn: 1
dn: cn=j.adams,cn=users,cn=AddressBook
changetype: modify
replace: userPrincipalName
userPrincipalName: John.Adams
-
replace: mail
mail: john.adams@cohovines.com
-
replace: displayName
displayName: John Adams
-
dn: cn=j.adams,cn=users,cn=AddressBook
changetype: modrdn
newrdn: john.adams
deleteoldrdn: 1
```


创建 LDIF 文件后，运行以下命令：




```
> ldifde -i -f rename_users.ldf -s <server>:<ldap_port>
```


每次重命名包含两个 LDAP 操作。第一个操作是替换几个存放旧名称的属性：具体而言，即 `userPrincipalName`、`mail` 和 `displayName`。第二个操作是重命名对象的相对可分辨名称( Relative Distinguished Name ,RDN )。此更新将强制更改 `user` 对象的 `cn`、`name` 和 `distinguishedName` 属性。



#### 创建组

在 AD LDS 中创建组与在 Active Directory 中创建组类似。与创建用户一样，您无需关注 `sAMAccountName` 属性，因此可以忽略该属性。

以下示例将在之前创建的 Groups 容器中创建多个组。

创建一个名为 *create_groups.ldf* 的 LDIF 文件，内容如下：




```
dn: cn=group1,cn=groups,cn=AddressBook
changetype: add
objectClass: group
dn: cn=group2,cn=groups,cn=AddressBook
changetype: add
objectClass: group
dn: cn=group3,cn=groups,cn=AddressBook
changetype: add
objectClass: group
dn: cn=group4,cn=groups,cn=AddressBook
changetype: add
objectClass: group
```


创建 LDIF 文件后，运行以下命令：




```
> ldifde -i -f create_groups.ldf -s <server>:<ldap_port>
```




#### 将成员添加到组

在 AD LDS 中使用 *ldifde.exe* 将成员添加到组，与 Active Directory 中的过程类似。您有两种选择：

- 在组的 `member` 属性的更新中指定用户、组或其他对象的 DN。
- 以 Base64 编码字符串的形式指定用户、组或其他对象的 SID，格式为 `SID=S-1-`*`xxx-yyyy....`*

遗憾的是，目前 Windows 用户必须以 SID 格式指定，除非该用户已作为 `userProxy` 或 `foreignSecurityPrincipal` 添加到 AD LDS 应用程序分区。一旦作为其中一种对象添加，Windows 用户便可通过该对象的 DN 进行引用。

以下示例将把用户和组作为成员添加到之前创建的组中。

创建一个名为 *add_users.ldf* 的 LDIF 文件，内容如下：




```
dn: cn=group1,cn=groups,cn=AddressBook
changetype: modify
add: member
member: cn=george.washington,cn=users,cn=AddressBook
-
dn: cn=group2,cn=groups,cn=AddressBook
changetype: modify
add: member
member: cn=george.washington,cn=users,cn=AddressBook
member: cn=john.adams,cn=users,cn=AddressBook
-
dn: cn=group3,cn=groups,cn=AddressBook
changetype: modify
add: member
member: cn=group2,cn=groups,cn=AddressBook
member: cn=john.adams,cn=users,cn=AddressBook
member: cn=james.madison,cn=users,cn=AddressBook
-
dn: cn=group4,cn=groups,cn=AddressBook
changetype: modify
add: member
member: CN=Administrators,CN=Roles,CN=AddressBook
-
```


创建 LDIF 文件后，运行以下命令：




```
> ldifde -i -f add_users.ldf -s <server>:<ldap_port>
```

#### 从组中删除成员

在 AD LDS 中使用 *ldifde.exe* 从组中删除成员的过程与 Active Directory 类似。只需指定当前作为成员、且希望删除的用户、组或其他对象的 DN 即可。

以下示例将从之前创建的组中删除成员。

创建一个名为 *remove_users.ldf* 的 LDIF 文件,内容如下:




```
dn: cn=group1,cn=groups,cn=AddressBook
changetype: modify
delete: member
member: cn=george.washington,cn=users,cn=AddressBook
-
dn: cn=group2,cn=groups,cn=AddressBook
changetype: modify
delete: member
member: cn=george.washington,cn=users,cn=AddressBook
member: cn=john.adams,cn=users,cn=AddressBook
-
dn: cn=group3,cn=groups,cn=AddressBook
changetype: modify
delete: member
member: cn=group2,cn=groups,cn=AddressBook
member: cn=john.adams,cn=users,cn=AddressBook
member: cn=james.madison,cn=users,cn=AddressBook
-
 dn: cn=group4,cn=groups,cn=AddressBook
changetype: modify
delete: member
member: CN=Administrators,CN=Roles,CN=AddressBook
-
```


创建 LDIF 文件后,运行以下命令:




```
> ldifde -i -f remove_users.ldf -s <server>:<ldap_port>
```




#### 删除对象

使用 *ldifde.exe* 删除对象通常非常简单。只要您拥有删除目标对象的权限,且该对象没有子对象,删除操作应该不会遇到问题。

以下示例将删除之前创建的组和容器对象。

创建一个名为 *remove_objs.ldf* 的 LDIF 文件,内容如下:




```
dn: cn=group1,cn=groups,cn=AddressBook
changetype: delete
dn: cn=group2,cn=groups,cn=AddressBook
changetype: delete
dn: cn=group3,cn=groups,cn=AddressBook
changetype: delete
dn: cn=group4,cn=groups,cn=AddressBook
changetype: delete
dn: cn=groups,cn=AddressBook
changetype: delete
```


创建 LDIF 文件后,运行以下命令:




```
> ldifde -i -f remove_objs.ldf -s <server>:<ldap_port>
```




#### 删除应用程序分区

以编程方式删除 AD LDS 中的应用程序分区并没那么直观。创建分区时,您只需指定 DN、`objectClass` 和 `instanceType` 即可,别无其他要求。而删除应用程序分区时,则需要查看 `cn=partitions,cn=configuration,cn=`*`<instance GUID>`* 容器中的对象。找到 `nCName` 与要删除的应用程序分区相匹配的对象,并将该对象的 DN 复制到包含删除操作的 LDIF 文件中。

以下示例将删除之前创建的 `cn=AddressBook` 应用程序分区。

创建一个名为 *remove_app_part.ldf* 的 LDIF 文件,内容如下:




```
#>nCName: CN=AddressBook
dn:
  CN=45d599d5-9bd4-41be-9604-b8209db3f866,CN=Partitions,
  CN=Configuration,CN={92B82A0E-CEC4-4720-9035-D0CA9632C20E}
changetype: delete
```


创建 LDIF 文件后,运行以下命令:




```
> ldifde -i -f remove_app_part.ldf -s <server>:<ldap_port>
```




> **注意**：您也可以使用 *ntdsutil.exe* 删除应用程序分区。

#### 控制对对象和属性的访问

我们在第 16 章讨论了 Active Directory 的访问委派，其中讨论的所有概念也适用于活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)。但是，有两个关键区别。第一个，如本章前面简要提到的，与 AD 不同，AD LDS 开箱即用并不授予对目录的任何读取访问权限。这意味着作为管理员，你需要通过将用户和组嵌套到实例的 Readers 组中来授予完全读取访问权限，或者更精细地委派权限。第二个区别是你习惯使用的访问控制列表( Access Control List ,ACL )编辑器和控制委派向导( Delegation of Control Wizard )不能用于 AD LDS。你必须改用 LDP 实用程序中的 ACL 编辑器，不幸的是，它远没有那么用户友好。

可以通过以下步骤访问 LDP 的 ACL 编辑器：

1. 依次单击“开始”→“运行”，然后输入 **`ldp.exe`**，以启动 LDP。

2. 从“连接”→“连接”连接到服务器。输入承载要管理安全性的应用程序分区的 AD LDS 服务器的完全限定域名( Fully Qualified Domain Name ,FQDN )和端口。

3. 从“连接”→“绑定”(Ctrl-B)绑定到实例。可以选择“以当前登录用户身份绑定”以使用域凭据，或者指定备用凭据。

4. 通过选择“视图”→“树”(Ctrl-T)并选择应用程序分区，加载应用程序分区层次结构。

5. 右键单击要编辑 ACL 的对象，然后单击“高级”→“安全描述符”。单击“确定”。
   
   > **注意**：
   > 如果需要编辑审核设置，需要在上述对话框中勾选 SACL 复选框。

6. 在 DACL 列表框中单击，以启用对话框底部的“添加 ACE”、“删除 ACE”和“编辑 ACE”按钮。

图 20-17 展示了一个示例：我们向名为“Property Set Read – MyCorp Personal Information”的组（受托人/Trustee）授予针对所有用户（继承的对象类型/Inherited Object Type）的“MyCorp Personal Information”属性集（对象类型/Object Type）的读取属性权限（访问掩码/Access Mask）。此设置将应用于 People 组织单位（OU），并由该 OU 结构中的所有用户继承。

![Granting Read Property access to a group](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663580.png.webp)

图 20-17. 向组授予读取属性权限

在图 20-18中，我们向名为 People Full Control 的组（受托人( Trustee )）授予对名为 People 的组织单位( Organizational Unit ,OU)中所有用户（对象类型( Object Type )）的大部分权限（访问掩码( Access Mask )）。




![Granting access to users in an OU](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663581.webp)


图 20-18. 向 OU 中的用户授予访问权限

### 20.8. 总结

AD LDS 是一款极为出色的产品，无疑将在企业环境中为微软及其他应用程序所广泛采用。其提供的灵活性使 Active Directory 管理员能够更频繁地说“我们可以做到”，以支持业务线应用程序及其他功能，而这些在以往是他们绝不允许接近基于域的 Active Directory 网络的。随着越来越多的应用程序开始利用 AD LDS，对 AD LDS 的认识和理解对于所有 Active Directory 管理员而言将变得越来越重要。

本章讨论并探索了 AD LDS 的基本概念以及一些更高级的概念。我们通过截图和表格展示了决策点，详细介绍了 AD LDS 服务器角色的安装过程，以及标准唯一实例和副本实例的安装步骤。此外，还介绍了随 AD LDS 一起提供的新工具和更新工具。最后，提供了许多 *ldifde.exe* 示例，展示创建和删除对象及分区的大多数方面，并进行了讨论，以帮助新的 AD LDS 管理员快速启动并运行新的 AD LDS 实例。

---

## 第 21 章 Active Directory 联合身份验证服务

随着应用程序由企业内部数据中心扩展到合作伙伴及外部托管平台，传统域登录不再适用于所有访问场景。Active Directory Federation Services（AD FS）是 Microsoft 提供的联合身份验证服务，可以在预先配置的信任关系下向其他应用或组织提供身份声明。AD FS 是独立的服务器角色，不等同于 AD DS。本章讨论的是原书出版时的产品版本与部署方式。

实际上，ADFS 本身就是一个独立的专业技能领域，因此我们将在本章中借此机会介绍该服务，并讨论部署和配置的基本知识。如果你曾经做过任何 Web 开发，你可能会发现 ADFS 及身份联合的许多概念对你来说远比那些纯粹基础设施背景的人更为熟悉。

毫无疑问，无论哪种情况，你都会发现身份联合的许多基本概念与 Active Directory 早期（甚至更早的 NT 域时期）就已存在的概念惊人地相似。如果你探索联合身份领域，你会发现这个领域非常拥挤，众多供应商都有解决此问题的方案。从根本上说，其中许多方案在功能上非常相似。我们将在本章中仅讨论 ADFS，但所讨论的许多概念广泛适用于整个市场。

### 21.1 联合身份简介

身份联合（Identity Federation）的核心思想是：一方（*身份提供方*，Identity Provider，IdP）能够向另一方（*信赖方*，Relying Party，RP）证明用户的身份，而双方只需要建立一种相对简单的信任关系。

信任是身份联合的基础。信赖方需要建立对身份提供方的信任配置，并在接收令牌时验证签名、签发者、预期接收方、有效期以及协议要求的其他约束。签名正确只说明令牌在相关密钥下可以得到验证，并不单独保证该令牌适用于当前应用或当前请求。

为了让这个概念更具体，可以考虑以下场景：某组织 Coho Vineyard 将员工薪资处理外包给第三方 Fabrikam Payroll。员工需要通过 Web 网站查看自己的薪资和税务信息，而该网站由 Fabrikam 托管。

图 21-1 展示了这一场景。用户账户保存在 Coho Vineyard 的 Active Directory 中。Coho Vineyard 部署了 ADFS 环境，并在本例中充当身份提供方。Coho Vineyard 与 Fabrikam Payroll 建立了*联合信任（Federation Trust）*；Fabrikam Payroll 网站则是信赖方。

![Federation overview](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663582.webp)

图 21-1. 联合身份验证概述

#### 工作原理

在联合身份验证场景中，合作伙伴之间需要通过协议交换身份信息。最常见的两种协议是安全断言标记语言（Security Assertion Markup Language，SAML，读作“sam-il”）和 WS-Federation（通常简称 WS-Fed）。

SAML 和 WS-Federation 都可用于基于令牌的联合身份验证，但协议职责、消息封装及交互方式并不完全相同。SAML 定义断言及相应协议和绑定；WS-Federation 定义联合交互机制，并可使用 SAML 等形式的安全令牌。因此不能简单将两者区分为两种互不相关的令牌数据格式。原书以下以 XML 安全令牌为例解释声明的处理过程。

声明（Claim）是关于安全主体或认证上下文的一项陈述，例如账户标识、电子邮件地址、员工编号或认证方式。声明与签发者、有效期、接收方限制等信息一起构成安全令牌中的内容。应用程序在接受令牌后，可以依据其中可信的声明及本地授权规则决定用户能够使用哪些功能。

令牌签名用于保护令牌内容的完整性，并使信赖方验证签发者是否掌握受信任的签名密钥。IdP 使用令牌签名证书对应的私钥签署令牌，RP 使用受信任的公钥进行验证。实际令牌验证还包括签发者、接收方、时效等约束检查。数字签名不等于加密令牌内容，也不等于 TLS 传输保护。

下面通过一个完整流程说明用户如何访问 Fabrikam Payroll 网站，流程如图 21-2 所示。

![Federated application access workflow](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663583.webp)

图 21-2. 联合应用程序访问工作流

在这个场景中，用户需要经过以下步骤才能访问 Fabrikam Payroll：

1. 用户通过 Web 浏览器访问 Fabrikam Payroll 网站，并尝试登录。应用程序发现该用户需要通过联合身份验证登录。
2. 网站向浏览器返回 HTTP 重定向，要求浏览器访问 Fabrikam Federation 服务的 URL，以启动身份验证。
3. 浏览器访问 Fabrikam Federation 服务。
   
   > **注意**：Fabrikam Federation 服务可以是 ADFS，也可以是市场上其他联合身份验证产品。

4. Fabrikam Federation 服务查找 Coho Vineyard 身份提供方的 URL，并再次向浏览器返回 HTTP 重定向。
5. 浏览器访问 Coho Vineyard 的 ADFS 服务器。
6. 用户向 Coho Vineyard 的 ADFS 服务器完成身份验证。ADFS 服务器生成一个由自身令牌签名证书签名的令牌，然后向浏览器返回 HTTP 重定向，将其引导回 Fabrikam Federation 服务。
7. 浏览器将 Coho Vineyard ADFS 签发的令牌提交给 Fabrikam Federation 服务。
8. Fabrikam Federation 服务验证该令牌，并为用户签发一个新的令牌。新令牌使用 Fabrikam 自己的令牌签名证书签名。随后，Fabrikam Federation 服务再次向浏览器返回 HTTP 重定向，将其引导回 Fabrikam Payroll 网站。
9. 浏览器访问 Fabrikam Payroll，并提交由 Fabrikam Federation 服务签发的新令牌。网站验证令牌、完成授权，然后允许用户访问应用程序。

看到这里，你可能会疑惑：为什么流程中需要这么多次重定向和往返？这种设计是否会影响效率？实际上，这一流程运行得相当顺畅，也不会像表面看起来那样低效。关键在于理解其中的信任关系。

首先，为什么在步骤 2 中，Fabrikam Payroll 网站不直接将用户重定向到 Coho Vineyard 的 ADFS，而是先重定向到 Fabrikam Federation 服务？

原因在于联合身份验证的信任模型。一个网站或普通应用程序通常只与一个联合身份验证服务建立信任；而联合身份验证服务本身则可以信任多个身份提供方。由于 Fabrikam Payroll 服务于许多客户，它只需要信任 Fabrikam 自己的 Federation 服务。Fabrikam Federation 服务再分别与每个客户的身份提供方建立信任，例如 Coho Vineyard 的 ADFS。

> **注意**：在某些场景中，网站或应用程序本身也可以充当联合身份验证服务。此时，客户的 AD FS 与 RP 网站之间会直接建立信任关系。这样可以减少重定向次数，流程也会更简单，但基本工作原理相同。

理解这一点后，就能解释为什么用户需要与 Fabrikam Federation 服务进行两次交互。在步骤 6 中，用户收到的是由 Coho Vineyard AD FS 签名的令牌。由于 Coho Vineyard 与 Fabrikam Payroll 之间的信任关系建立在两个联合身份验证服务之间，用户必须在步骤 7 中将该令牌提交给 Fabrikam Federation 服务。Fabrikam Federation 服务验证令牌后，在步骤 8 中签发一个由 Fabrikam 自己的证书签名的新令牌。

Fabrikam Payroll 应用程序只信任 Fabrikam Federation 服务。如果用户直接提交由 Coho Vineyard AD FS 签名的令牌，网站就无法根据它所建立的信任关系验证该令牌。

在继续之前，可以将身份联合与 Kerberos（第 10 章）进行对比。对于 Active Directory 管理员来说，这种类比可能更容易理解。从功能上看，可以将 IdP 理解为域控制器（Domain Controller，DC），将 RP 理解为应用程序或服务器，例如文件服务器。用户访问文件服务器时，需要向服务器出示服务票据（Service Ticket）；在联合身份验证中，与之对应的就是联合令牌。服务票据使用服务密钥加密，而联合令牌则由 IdP 的令牌签名证书签名。两者都用于让服务验证用户身份及相关信息。

#### SAML

安全断言标记语言（Security Assertion Markup Language，SAML）2.0 是用于在不同环境之间传递联合令牌的两大主要标准之一。

在美国，SAML 在教育和政府部门中较为常见；许多第三方应用程序和云服务也支持 SAML。对于面向外部客户的云服务来说，支持 SAML 有助于兼容不同客户的身份提供方。

可以通过 [Wikipedia](http://bit.ly/10BZpD0) 了解 SAML 的基本概念。白皮书 [How to Study and Learn SAML](http://bit.ly/10BZt5M) 也提供了有帮助的介绍。SAML 规范可以[在线查阅](http://bit.ly/YY7zra)。

阅读 SAML 文档时，你会经常遇到*断言（Assertion）*这个术语。在 SAML 中，断言在功能上对应本章使用的“令牌”概念。

#### WS-Federation

WS-Federation 是 Microsoft 在其应用程序和软件开发工具包（Software Development Kit，SDK）中采用的协议。第一版 ADFS 只支持 WS-Federation。这在一定程度上限制了 ADFS 的普及，因为如果没有能够在 SAML 和 WS-Fed 之间转换的服务，就无法覆盖许多采用 SAML 的应用程序和服务。

如果你与使用 Windows Identity Foundation（WIF）或 .NET Framework 4.5 中相关类库的开发人员合作，会发现他们构建的 .NET 应用程序通常会使用 WS-Fed 与身份提供方交互。

#### 补充原理：OAuth 2.0 与 OpenID Connect

原书主要介绍 SAML 2.0 和 WS-Federation，这是 AD FS 早期联合身份验证部署中的两类核心协议。后续 AD FS 版本还增加了现代应用程序常用的协议支持：Windows Server 2012 R2 中的 AD FS 引入了 OAuth 2.0 支持；Windows Server 2016 的 AD FS 增加了 OpenID Connect 登录支持，后续版本继续扩展相关能力。

OAuth 2.0 是授权框架，主要解决客户端如何在获得授权后访问资源服务器；它本身并不定义用户身份验证结果的标准化 ID Token。OpenID Connect 在 OAuth 2.0 之上增加身份层，通过 ID Token 向客户端传递经过签名的身份声明。访问令牌（Access Token）用于访问 API，ID Token 用于向客户端表达认证结果，二者的受众、用途和验证方式不同，不能混为一谈。AD FS 2016 及后续版本支持 OpenID Connect；实际可用的授权流程、客户端类型和协议扩展应按目标 AD FS 版本核对。参见 [Microsoft：AD FS OAuth 2.0 与 OpenID Connect 概念](https://learn.microsoft.com/windows-server/identity/ad-fs/development/ad-fs-openid-connect-oauth-concepts)、[AD FS OAuth/OIDC 流程与应用场景](https://learn.microsoft.com/en-gb/windows-server/identity/ad-fs/overview/ad-fs-openid-connect-oauth-flows-scenarios)。

> **当前部署注意**：AD FS 仍适用于本地身份联合、既有应用兼容和特定混合身份场景；但对于新的云优先身份项目，Microsoft 当前明确建议评估迁移到 Microsoft Entra ID，而不是单纯升级或新建 AD FS。参见 [Microsoft：AD FS Overview](https://learn.microsoft.com/windows-server/identity/active-directory-federation-services)。


### 21.2. 了解活动目录联合身份验证服务( Active Directory Federation Services ,ADFS)组件

既然我们已经花了一些时间在概念层面探讨身份联合( Identity Federation )的语义，本章余下内容将深入介绍 ADFS 的部署和配置。在本节中，我们首先讨论构成 ADFS 拓扑的服务器角色。之后，我们将介绍一些适用于不同规模环境的常见部署拓扑。

#### 配置数据库

AD FS 联合服务需要配置数据库保存信任关系、规则和服务配置。可以选择 Windows Internal Database（WID），在联合服务器之间复制配置；也可以选择由各联合服务器共享的 SQL Server 数据库。两种方式在写入模型、容量、可用性设计及协议功能支持方面存在差异。

WID 随 Windows 提供，部署时通常不需要单独购买 SQL Server 许可。在 WID 服务器场中，各联合服务器拥有本地配置数据库副本，其中主联合服务器负责配置写入，其余服务器定期拉取配置更新。这样可以使辅助服务器在主服务器暂时不可用时继续根据现有配置提供相应服务，但配置写入和整体服务可用性仍需要单独规划，不能认为 WID 自动消除了所有单点故障。

WID 适用于满足其规模和功能限制的部署。根据 Microsoft 当前的 AD FS 配置数据库说明，WID 服务器场在不超过 100 个信赖方信任时最多支持 30 台联合服务器；超过 100 个信赖方信任或超过 30 台联合服务器时需要使用 SQL Server。SAML Artifact Resolution（工件解析）以及 SAML/WS-Federation 令牌重放检测均不受 WID 支持，需要 SQL Server 配置数据库。一个联合服务的配置数据库必须统一使用 WID 或 SQL Server，不能让同一服务器场中的部分节点使用 WID、其他节点使用 SQL。具体容量及支持矩阵应以目标 Windows Server 版本的 Microsoft 文档为准。参见 [Microsoft：AD FS 配置数据库要求](https://learn.microsoft.com/windows-server/identity/ad-fs/design/ad-fs-requirements)。

SAML 工件（Artifact）是用于引用相应协议消息的短标识，而不是将完整断言直接放入经浏览器传输的数据中。在使用工件绑定时，接收方获得工件后，需要通过后端工件解析请求取得对应的 SAML 消息。由于工件可能由服务器场中的一台联合服务器生成，却由另一台服务器处理解析请求，相关状态需要能够在服务器之间共享。AD FS 使用 SQL Server 支持这一功能。令牌重放检测也需要保存已处理令牌的相关状态，以便识别重复提交。这解释了为什么这些功能需要共享数据库，而不仅是复制静态配置。参见 [Microsoft：AD FS 配置数据库的作用](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/the-role-of-the-ad-fs-configuration-database)。

#### 联合服务器( Federation Server )

联合服务器（Federation Server）负责处理信任关系、身份验证、声明规则和安全令牌。根据部署中的信任模型，它可以作为应用程序的身份提供方，也可以接受其他可信声明提供方的令牌，再向下游信赖方签发新的令牌。SAML 和 WS-Federation 的相应协议交互由联合服务处理。

联合服务器属于企业身份基础设施中的敏感组件。必须保护其管理权限、服务账户、配置数据库及令牌签名私钥。若签名密钥失去控制，依赖该密钥建立信任的应用程序可能接受非预期签发的令牌，因此应根据受影响的信任关系执行密钥更换、信任更新和事件响应。仅能够访问联合服务的普通网络端点，并不意味着具有使用签名私钥的权限。



#### 联合服务器代理( Federation Server Proxy )

在本书所讨论的 AD FS 2.0 / Windows Server 2012 版本中，联合服务器代理（Federation Server Proxy）用于在外部网络与内部联合服务之间提供发布和隔离层。从 Windows Server 2012 R2 开始，这一代理角色由远程访问（Remote Access）服务器角色中的 Web Application Proxy（WAP）取代。WAP 不仅承担 AD FS 外部预身份验证代理功能，也提供通用反向代理能力，可发布内部 Web 应用并选择 AD FS 预身份验证或直通身份验证。当前部署应使用与目标 Windows Server 版本相匹配的 WAP 文档，而不是继续安装旧版 AD FS Federation Server Proxy 角色。参见 [Microsoft：Web Application Proxy](https://learn.microsoft.com/en-us/windows-server/remote/remote-access/web-application-proxy/web-app-proxy-windows-server) 和 [AD FS 代理部署说明](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/deployment/deploying-federation-server-proxies-w2k12r2)。

联合服务器代理开箱即用即可支持的主要场景,是能够为内部用户和外部用户采用不同的身份验证机制。在内部,当用户在企业网络上连接到联合服务器以获取令牌时,可以依靠 Windows 集成身份验证( Windows Integrated Authentication )(Kerberos 和 NTLM),让用户无需任何额外提示即可通过 ADFS 的身份验证。而在外部,用户可能正在使用家用电脑,或在咖啡店之类的地方连接。此时,你很可能希望显示一个友好的 HTML 表单来进行身份验证。

联合服务器代理还能让外部客户端与联合服务器上相对敏感的数据(用于签署令牌的私钥)相隔离。这提供了许多组织所看重的安全级别。

有些组织选择使用反向代理( reverse proxy )而非联合服务器代理来发布其 ADFS 服务器,还有些组织选择将联合服务器直接发布到 Internet 上。Microsoft 在其全部文档中均建议使用联合服务器代理,我们将在本章后面介绍如何部署它们。

#### ADFS 拓扑结构

部署 ADFS 有多种不同的拓扑结构，从小型简单到大型、复杂且高度冗余，不一而足。我们将介绍几种常见选项，以便你熟悉它们，然后继续逐步演示一个相对简单的部署，并在后续讨论中一直使用该部署。

在审阅本节介绍的设计方案时，请考虑你的环境对可扩展性的需求，更重要的是对高可用性的需求。当你开始与第三方托管的服务建立联合身份验证时，你的环境（此处指 ADFS）对于维持对这些应用程序和服务的访问仍然至关重要。如果你的 ADFS 环境宕机，你的用户将无法访问云解决方案。

这是许多组织容易陷入的陷阱，他们一度庆幸自己无需为外包服务提供高服务水平。虽然你不再需要负责维护外包服务，但你转而需要负责确保 ADFS 环境的高可用性，而该环境控制着对托管服务的访问。

##### 单台联合服务器

最简单的拓扑结构适用于测试和开发，涉及部署单台联合服务器。在此场景中，你只需在服务器上安装 ADFS 服务器角色，然后使用配置向导（如本章后文所述）通过 Windows 内部数据库( Windows Internal Database )部署联合服务器。除测试和开发之外，此拓扑结构的实用性可能相当有限。

##### 单台联合服务器和联合服务器代理

在此场景中，需要两台服务器，如图 21-3所示。一台服务器充当联合服务器和配置数据库的宿主，另一台服务器充当联合服务器代理，并将 ADFS 发布到 Internet。




![No high-availability deployment scenario](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663584.webp)


图 21-3. 无高可用性部署场景

此拓扑结构完全适用于需要与一个或多个合作伙伴和应用程序建立联合身份验证、但不需要服务器级别冗余的组织。ADFS 的体系结构使得日后扩展此拓扑结构以支持多台联合服务器和联合服务器代理变得相对容易。

> **注意**：你也可以选择将配置数据库部署在独立的 SQL 服务器上,但除非确有 SAML 工件解析( SAML Artifact Resolution )或令牌重放检测( Token Replay Detection )方面的需求,否则通常没有必要这样做。

##### 负载均衡的 ADFS 服务器

只要想为 ADFS 实现任何形式的冗余,就必须引入负载均衡。这往往需要你与网络团队的同事紧密协作,才能完成部署。就负载均衡配置而言,ADFS 的配置相当简单:只需为 TCP 端口 80 和 443 配置第 4 层负载均衡即可。除非在基本需求之外还有特殊要求,否则无需服务器关联性( Server Affinity )或 SSL 卸载。不过,你需要在负载均衡器上配置适当的服务器运行状况监视。

> **注意**：尽管可以使用 Windows 自带的 Windows 网络负载均衡( Network Load Balancing ,NLB )服务来替代硬件负载均衡器,但我们强烈建议你改用硬件负载均衡器。

> **当前网络端口补充**：不要将旧拓扑中的 80/443 简单理解为都要向互联网客户端开放。当前 AD FS/WAP 常见流量包括：客户端到 WAP 的 HTTPS 使用 TCP 443；WAP 到联合服务器的身份验证流量使用 TCP 443；联合服务器之间以及联合服务器与 WAP 之间的配置同步会使用 TCP 80；负载均衡器健康探测可使用 HTTP 80 的 `/adfs/probe` 端点。若启用用户证书身份验证，WAP 还需接受 TCP 49443；Windows Server 2016 及更高版本也可通过 `certauth.<Federation Service name>` 的备用主机名绑定，将用户证书身份验证放到 TCP 443。端口应按实际部署拓扑限制来源，不应把内部配置同步端口无条件暴露给公网。参见 [Microsoft：保护 AD FS 与 WAP 的最佳实践](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/deployment/best-practices-securing-ad-fs)、[AD FS 证书身份验证备用主机名绑定](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/ad-fs-support-for-alternate-hostname-binding-for-certificate-authentication)。

图 21-4 展示了引入负载均衡器后的标准拓扑。在此示例中,我们有一对经过负载均衡的联合服务器代理( Federation Server Proxy ),这些代理连接到一组各自独立进行负载均衡的联合服务器( Federation Server )。这里我们选择继续使用 Windows 内部数据库( Windows Internal Database ,WID )存储配置。不过,如果你的部署规模较大,或者需要 SAML 工件解析、令牌重放检测这类功能,也可以按需将数据库部署在 SQL Server 集群上。随着需求增长,你可以轻松地在负载均衡器后面添加更多联合服务器和联合服务器代理。




![Load-balanced topology with WID](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663585.webp)


图 21-4. 使用 WID 的负载均衡拓扑

> **注意**：尽管图中显示的是独立的负载均衡器( Load Balancer ),但根据你的网络拓扑结构,你可能只需在一个负载均衡器上配置两个虚拟 IP( Virtual IP ,VIP)即可。请与你的网络团队协作,确定最佳架构。

##### 地理冗余的 ADFS 服务器

最后一种、也是最复杂的解决方案,是将 ADFS 服务器部署在多个数据中心( Datacenter )中,以确保最高级别的可用性。在这种情况下,你需要部署多种复杂技术,以确保一个 DNS 名称(即你的 ADFS 服务名称)能够解析到全球多个数据中心中的服务器,并且用户会被引导至距离其最近的数据中心。

若要实现 图 21-5 所示的配置,除了要在每个数据中心内部署负载均衡外,你还需要一个地理负载均衡服务( Geographic Load Balancing Service )。市面上有多种服务和产品可提供此能力,它们通常通过充当全局负载均衡器后方服务的 DNS 服务器来实现。我们熟悉的一种解决方案是 F5 全局流量管理器( Global Traffic Manager ,GTM)。GTM 只是竞争激烈的市场中的一种解决方案,因此你同样应计划与网络团队紧密协作,以确定最佳方案。




![Geographically load-balanced server farms](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663586.webp)


图 21-5. 地理负载均衡的服务器场

除了全局负载均衡解决方案外,你还需要利用 SQL Server 的镜像功能,将配置数据库( Configuration Database )复制到每个承载 ADFS 环境的数据中心中。

### 21.3. 部署 ADFS

在了解了活动目录联合身份验证服务( Active Directory Federation Services ,ADFS )的服务器角色和一些常见拓扑之后，接下来我们将逐步完成 ADFS 环境的部署和初始配置。我们将配置的环境如图 21-3所示。具体来说，我们将安装一台独立的联合服务器( Federation Server )以及一台独立的联合服务器代理( Federation Server Proxy )。配置存储将使用 Windows 内部数据库。

在深入之前，我们需要做出一个配置决策——环境的完全限定域名( Fully Qualified Domain Name ,FQDN )应该是什么？这个名称需要能够在内部和外部均可解析。这是用户进行身份验证时将被重定向到的 URL，也是信赖方( Relying Party )进行联合身份验证时所使用的 URL。从技术上讲，只要该 URL 能够在内部解析到联合服务器、在外部解析到 Web Application Proxy，选择什么 URL 并无影响。联合服务名称并非在技术上绝对不可更改，但更改后必须同步处理 TLS 证书、HOST SPN、DNS、负载均衡、WAP 配置、联合元数据以及各信赖方和声明提供方的信任配置，因此应在部署前确定，并将后续变更视为高风险迁移。

我们见过的几个常见示例包括：

- *sts.cohovines.com*

  > **注意**：STS 代表安全令牌服务( Security Token Service )。STS 是身份提供程序( Identity Provider ,IdP )的另一种称呼，联合身份验证领域中的某些产品会使用该术语。

- *fs.cohovines.com*

- *auth.cohovines.com*

- *login.cohovines.com*

在本章的剩余部分中，我们将使用 *sts.cohovines.com* 作为联合身份验证服务的名称。



#### 联合服务器

ADFS 部署的第一步是部署联合服务器。如果运行的是 Windows Server 2008 R2，则需要先[下载并安装 ADFS](http://bit.ly/10j6tEp)。

> **警告**：Windows Server 2008 R2 附带的 Active Directory 联合身份验证服务( Active Directory Federation Services ,ADFS) 版本为 ADFS 1.0。ADFS 1.0 与 ADFS 2.0 显著不同，因此请务必确保部署的是最新版本。

如果运行的是 Windows Server 2012，则 ADFS 2.1 作为可选服务器角色开箱即用。ADFS 2.0 与 ADFS 2.1 的唯一区别在于，后者支持将嵌入 Kerberos 票据中的动态访问控制( Dynamic Access Control ,DAC) 声明作为 ADFS 声明发送。无论运行哪个 ADFS 版本，本章中的说明均适用。

适用于 Windows Server 2008 R2 的可下载安装程序以及 Windows Server 2012 开箱即用的角色安装程序都足够智能，能够自动安装 ADFS 的先决条件。两个安装向导都会询问您是要安装联合服务器( Federation Server ) 还是联合服务器代理( Federation Server Proxy )。在此步骤中，应保留默认选项“联合服务器”。

##### 证书

Active Directory 联合身份验证服务( Active Directory Federation Services ,ADFS )需要多个安全套接字层( Secure Sockets Layer ,SSL )证书才能正常运行。至少，需要为联合身份验证服务( Federation Service )的完全限定域名( Fully Qualified Domain Name ,FQDN )提供一个证书（在我们的示例中是 [*sts.cohovines.com*](http://sts.cohovines.com/)）。请确保访问该服务的客户端信任此证书。

为了获取 SSL 证书，需要生成*证书签名请求* ( Certificate Signing Request ,CSR )，然后将该请求提交给*证书颁发机构* ( Certification Authority ,CA )。生成 CSR 的方法有很多。我们通常使用 DigiCert 提供的免费实用工具，DigiCert 是一家信誉良好的商业 CA，客户服务出色。可以从 https://www.digicert.com/util/ 下载该实用工具，并直接在联合身份验证服务器( Federation Server )上运行。该工具创建的 CSR 可以提交给任何内部或商业 CA。

要创建 CSR，请在联合身份验证服务器上启动该实用工具，然后单击“Create CSR”。根据你的环境填写表单。Common Name 字段应为联合身份验证服务的 FQDN，如图 21-6所示。收到 CSR 后，即可将其提交给 CA。

![DigiCert CSR creation wizard](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663587.webp)

图 21-6. DigiCert 创建 CSR 向导

当 CA 返回证书后，使用该实用工具底部的“Import”按钮导入结果。完成此操作后，应会看到证书带有绿色对勾，类似于图 21-7。如果要部署联合身份验证服务器场( Federation Server Farm )或联合身份验证服务器代理( Federation Server Proxy )，可以使用屏幕底部的“Export”按钮将证书导出为个人信息交换( Personal Information Exchange ,PFX )文件，然后在其他服务器上导入。

![DigiCert certificate](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663588.webp)

图 21-7. DigiCert 证书

除用于 HTTPS 传输保护的 TLS 证书外，AD FS 还配置服务通信证书（Service Communications Certificate），用于联合服务器之间的 WCF 消息安全。默认情况下，服务通信证书与 SSL/TLS 证书使用同一张证书；也可以按部署要求单独配置。若二者共用同一张证书，SSL/TLS 证书续期后必须手动将新证书重新指定为服务通信证书，这一步不会自动完成。它不负责签署联合令牌。

联合服务还使用令牌签名证书（Token-Signing Certificate）和令牌解密证书（Token-Decrypting Certificate）。令牌签名证书的私钥用于签署本服务发出的令牌；令牌解密证书用于解密其他可信声明提供方加密后发给本服务的令牌。当前受支持的 AD FS 版本默认会自动生成自签名令牌签名与令牌解密证书，并在启用自动证书轮换时由 AD FS 管理续期和提升；外部 CA 证书可以使用，但续订和轮换需要管理员自行安排。证书的信任对象及密钥用途不同，不能把 TLS、服务通信、令牌签名和令牌解密视为同一类用途。参见 [Microsoft：AD FS 证书要求](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/design/ad-fs-requirements)。参见 [Microsoft：令牌签名和解密证书](https://learn.microsoft.com/windows-server/identity/ad-fs/operations/configure-ts-td-certs-ad-fs)。

![AD FS 的三类证书](./image/diagrams/adfs-certificate-roles.svg)

*补充示意图：区分 HTTPS 通道、令牌签名与入站令牌解密；证书信任和用途必须分别配置。*

##### 配置活动目录联合身份验证服务( Active Directory Federation Services ,ADFS )

安装完成后，可以启动 ADFS MMC 管理单元。在控制台中，单击链接以启动 AD FS 联合服务器配置向导以开始。在继续操作之前，请花点时间查看侧栏“ADFS 配置向导权限”，以确保向导在最后不会失败。

ADFS 配置向导权限

如果未以域管理员身份运行，配置向导将失败。这是因为向导必须将一个密钥共享容器发布到 Active Directory 中的 Program Data 容器。

此容器用于联合服务器安全地共享私钥，具体来说是令牌签名和令牌加密证书。如果无法以 Domain Admins 组成员的身份运行配置向导，则有几个选项。

第一种选择是让域管理员提前运行 *Set-ADFSCertSharingContainer* PowerShell cmdlet。这将在 Active Directory 中创建容器，并设置 ADFS 服务帐户管理该容器的权限。

第二种选择是在 Program Data 下预先创建一个名为 Microsoft 的容器，然后在 Microsoft 容器内创建第二个名为 ADFS 的容器。向运行 ADFS 配置向导的用户委派 Active Directory 中 ADFS 容器的完全控制权限。

图 21-8 显示了成功安装 ADFS 后，Active Directory 中发布的密钥共享容器。如果域中有多个 ADFS 场，则会发现多个 ADFS 容器。

![Key sharing container](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663589.webp)

图 21-8. 密钥共享容器

> **注意**：如果要使用 SQL Server 数据库而非 WID 作为配置数据库,则需要使用命令行工具来配置 ADFS。该工具名为 *fsconfig.exe*,位于 *%windir%\ADFS* 中。

> **当前版本补充**：上述 `fsconfig.exe` 是原书版本的配置路径。当前受支持的 AD FS 版本可以通过 AD FS PowerShell 模块创建 SQL 配置数据库服务器场，例如使用 `Install-AdfsFarm -SQLConnectionString <ConnectionString>`；后续节点可使用 `Add-AdfsFarmNode -SQLConnectionString <ConnectionString>` 加入服务器场。应根据是否使用 gMSA、自动证书轮换和共享数据库选择对应参数集。参见 [Microsoft：Install-AdfsFarm](https://learn.microsoft.com/en-us/powershell/module/adfs/install-adfsfarm?view=windowsserver2025-ps) 和 [Add-AdfsFarmNode](https://learn.microsoft.com/en-us/powershell/module/adfs/add-adfsfarmnode?view=windowsserver2025-ps)。

首先会询问你是要部署新的联合身份验证服务,还是加入现有服务器场,如图 21-9所示。请选择"Create a new Federation Service"选项。




![Create or join a federation service](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663590.webp)


图 21-9. 创建或加入联合身份验证服务

接下来,你将可以选择创建新的联合服务器场或安装独立服务器,如图 21-10所示。即使你不打算添加其他联合身份验证服务器,我们也建议选择创建单服务器场。

> **警告**：独立服务器( Standalone Server )无法在后续阶段过渡为联合服务器场( Federation Server Farm )。


![Create a standalone server or server farm](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663591.webp)


图 21-10. 创建独立服务器或服务器场

AD FS 服务器场需要专用的 AD DS 服务账户。原书示例使用普通域用户账户，这是早期版本支持的配置方式；从 AD FS 3.0（Windows Server 2012 R2）开始，AD FS 支持组托管服务账户（Group Managed Service Account，gMSA），微软当前推荐优先使用 gMSA，以便由域控制器自动管理密码。gMSA 必须位于 AD FS 服务器所属的域中，并授权服务器场中的每台联合服务器读取其托管密码。

Kerberos 服务主体名称（Service Principal Name，SPN）的配置必须与服务账户类型相匹配，不能把旧版普通域账户示例直接套用到 gMSA：

- **普通域用户服务账户**：微软的手动配置指南使用 `HOST/<Federation Service name>`，并将该 SPN 注册到 AD FS 服务账户。
- **gMSA**：微软当前的创建示例使用 `New-ADServiceAccount -ServicePrincipalNames http/<FederationServiceName>`，即为 gMSA 注册 `HTTP/<Federation Service name>`。随后在 AD FS 配置向导中选择该 gMSA。

部署前应先使用 `setspn -Q` 检查 SPN 是否已存在，再按所选账户模型使用 `setspn -S` 或 `New-ADServiceAccount` 配置，避免重复 SPN。不要不加判断地同时将 `HOST` 和 `HTTP` SPN 注册到多个账户。独立联合服务器与服务器场的服务身份要求也不同，不能机械套用服务器场配置。参见 [Microsoft：手动配置服务器场服务账户](https://learn.microsoft.com/windows-server/identity/ad-fs/deployment/manually-configure-a-service-account-for-a-federation-server-farm)、[Microsoft：AD FS 实验环境中的 gMSA 配置示例](https://learn.microsoft.com/windows-server/identity/ad-fs/deployment/set-up-the-lab-environment-for-ad-fs) 和 [AD FS 2016 服务账户要求](https://learn.microsoft.com/windows-server/identity/ad-fs/overview/ad-fs-requirements)。

配置向导将提示您选择一个 SSL 证书,用于分配给 ADFS 所使用的 Internet 信息服务( Internet Information Services ,IIS )网站。请确保所选证书与您的联合身份验证服务名称匹配,如图 21-11 所示。如果需要更改,之后可以方便地在 IIS 管理控制台中进行操作。

> **版本边界**：上述 IIS 绑定说明适用于 AD FS 2.0 / Windows Server 2012 的旧架构。从 Windows Server 2012 R2 开始，AD FS 已改为自承载服务，直接运行在 HTTP.sys 之上，不再使用 IIS；不能照搬 IIS Manager 的绑定步骤。当前版本应通过 `Get-AdfsSslCertificate` 查看 TLS 绑定，并通过 `Set-AdfsSslCertificate -Thumbprint <Thumbprint>` 更新 HTTPS 证书。若该证书同时用作服务通信证书，还必须在 AD FS 管理控制台的 Service > Certificates 中核对，必要时使用 `Set-AdfsCertificate -CertificateType Service-Communications -Thumbprint <Thumbprint>` 单独指定。Windows Server 2012 R2 需要在服务器场每个节点执行 SSL 证书更新；Windows Server 2016 及更高版本可在主节点执行多节点更新。参见 [Microsoft：AD FS 2012 R2 架构变化](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-R2-and-2012/dn486819(v=ws.11))、[Get-AdfsSslCertificate](https://learn.microsoft.com/en-us/powershell/module/adfs/get-adfssslcertificate)、[Set-AdfsSslCertificate](https://learn.microsoft.com/en-us/powershell/module/adfs/set-adfssslcertificate) 和 [Set-AdfsCertificate](https://learn.microsoft.com/en-us/powershell/module/adfs/set-adfscertificate)。




![Federation service name configuration](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663592.webp)


图 21-11. 联合身份验证服务名称配置

最后,配置向导将显示待执行任务的摘要,供您继续操作前查看。向导完成后,将显示已执行步骤及其结果的摘要,如图 21-12 所示。




![Wizard results summary](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663593.webp)


图 21-12. 向导结果摘要

##### 服务配置

向导完成后,您可以返回 ADFS 管理控制台。首先,右键单击 *Service* 文件夹,然后单击"编辑联合身份验证服务器属性"。在此您可以配置 ADFS 环境的关键详细信息,这些信息将发布给您与之建立联合关系的各方。

在"常规"选项卡上,可以为服务配置显示名称。在"组织"选项卡上,可以发布 ADFS 支持团队的联系信息,这些信息将列在 ADFS 服务器的联合身份验证元数据中。联合身份验证元数据( Federation Metadata )用于自动配置各方之间大部分信任关系。最后,在"事件"选项卡上,可以调整服务的日志记录和审核设置。

> **警告**：初始配置期间，必须设置“常规”选项卡上的“联合身份验证服务名称”和“联合身份验证服务标识符”值。部署 ADFS 后再更改这些值，可能会破坏你与其他各方之间的信任关系！

开始配置联合身份验证之前，应处理好的第二个配置项是令牌签名与令牌加密证书的问题。正如本章前面所述，ADFS 颁发的每个令牌都使用 ADFS 令牌签名证书进行签名。你信任的组织会在本地保留一份 ADFS 服务器公钥的副本，以便验证从你的 ADFS 环境接收的每个令牌。

这里会产生两个问题。第一，令牌签名证书和令牌加密证书是自签名证书。自签名证书在服务器本地生成，并非由受信任的证书颁发机构( Certificate Authority ,CA)颁发。某些联合身份验证平台不认为由不受信任（例如自签名）证书签名的令牌有效，即使该签名在密码学上是有效的。在这些情况下，你必须说服另一方信任你的令牌签名证书，或者使用来自商业 CA 的令牌签名证书。

第二个问题是证书过期。与你建立信任关系的各方必须在本地保留一份令牌签名证书公钥的副本，因此当该证书过期时，他们还需要一种机制来更新该公钥。目前有一种协议，允许依赖方( Relying Party )在令牌签名证书公钥可用时自动获取新公钥，但许多联合身份验证平台（及应用程序）并未实现该协议。因此，当证书过期时，信任关系将失效，对联合应用程序的访问将受到影响。

原书建议为令牌签名用途购买有效期较长的商业 CA 证书，这是其出版时期的一种部署建议。对于当前受支持的 AD FS 版本，Microsoft 推荐优先使用 AD FS 自动生成的自签名令牌签名证书，并通过 AutoCertificateRollover 完成证书生成和提升。只有在组织的 PKI 或合规要求明确规定必须使用外部 CA 证书时，才应改用外部签发证书；此时 AD FS 不会替管理员自动完成外部证书的续订与轮换，管理员必须安排私钥部署、证书切换，并确保所有信赖方及时更新受信任的签名公钥。无论采用哪种方案，令牌签名证书的私钥都必须受到严格保护，不能把“有效期越长越好”当作唯一的选型标准。参见 [Microsoft：AD FS 要求与证书建议](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/design/ad-fs-requirements)、[配置令牌签名和令牌解密证书](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/configure-ts-td-certs-ad-fs)。

![Certificate details](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663594.webp)

图 21-13. 证书详细信息

这里讨论的令牌加密，是指在某个信赖方（Relying Party，RP）信任上配置 RP 提供的加密证书：AD FS 使用该证书的公钥加密发给该 RP 的声明令牌，RP 再使用对应私钥解密。它与 AD FS 自身的 Token-Decrypting Certificate（用于解密其他声明提供方发给 AD FS 的入站令牌）不是同一个证书角色。

不能因为浏览器与 AD FS、RP 之间使用 TLS，就认为令牌加密没有价值。TLS 保护各段网络连接，但令牌在浏览器中转、被客户端处理或经过其他中间组件时，并不会因此始终对这些端点保持不可见。令牌加密可以降低中间环节读取令牌声明内容的风险，但它不是 TLS 的替代品，也不会在 RP 解密后继续保护令牌。是否启用应结合声明敏感程度、RP 是否支持解密、加密证书的私钥保护与轮换流程决定，而不是一律启用或一律禁用。启用后，必须确保 RP 持有相应私钥，并在证书更换时同步更新信任配置。可以通过信赖方信任的 `EncryptClaims` 属性检查或配置该行为。参见 [Microsoft：AD FS 要求与证书建议](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/design/ad-fs-requirements)、[Add-AdfsRelyingPartyTrust：EncryptionCertificate / EncryptClaims](https://learn.microsoft.com/en-us/powershell/module/adfs/add-adfsrelyingpartytrust)。

#### 联合服务器代理（ Federation Server Proxy ）

部署联合服务器代理非常简单。除了部署向导之外，它没有需要配置的实际设置。涉及的唯一步骤是安装 Active Directory 联合身份验证服务（ Active Directory Federation Services ，ADFS）服务器角色，并在第一步中选择“联合身份验证服务代理（ Federation Service Proxy ）”（图 21-14），然后运行向导。

![Add Roles and Features Wizard](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663595.webp)

图 21-14. 添加角色和功能向导

对于联合服务器（ Federation Server ）角色，你需要导入一个证书，以供 ADFS 使用的 IIS 网站使用。你可以使用前面讨论的 DigiCert 工具完成此操作。实际上，你可以直接导入联合服务器上正在使用的证书副本：只需使用 DigiCert 工具将该证书导出为 PFX 文件，然后将其导入到联合服务器代理上。

导入证书后，启动 Internet Information Services 管理器 MMC 管理单元。在左侧的“连接”窗格中，浏览到 *Sites\Default Web Site*。接下来，在右侧的“操作”窗格中，单击“绑定”，如 图 21-15 所示。单击“添加”，将“类型”改为“https”，然后从“SSL 证书”下拉列表中选择你的证书，如 图 21-16 所示。

![IIS Manager](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663596.webp)

图 21-15. IIS 管理器

![Add Site Binding dialog](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663597.webp)

图 21-16. 添加站点绑定对话框

接下来，必须在联合服务器代理上配置 hosts 文件，以将联合身份验证服务（ Federation Service ）的名称解析为联合服务器或联合服务器前面的负载均衡器 VIP。为此，可以从提升权限的命令提示符中使用记事本打开 *%windir%\system32\drivers\etc* 中的 hosts 文件。

在该文件的底部，输入联合服务器或负载均衡器 VIP 的 IP 地址，按 Tab 键，然后在新行输入联合身份验证服务名称（例如 *sts.cohovines.com*），如 图 21-17 所示。

> **警告**：将 IP 地址与主机名分开时，必须使用制表符，这一点非常重要！




![Editing the hosts file](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663598.webp)


图 21-17. 编辑 hosts 文件

完成 *hosts* 文件的编辑后，启动 AD FS 联合服务器代理配置向导。该向导将根据 IIS 中导入的 SSL 证书自动填充联合服务名称。单击 图 21-18 中所示的"测试连接"按钮，以确保在继续操作之前不存在连接问题（如防火墙或名称解析问题）。




![The AD FS Federation Server Proxy Configuration Wizard](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663599.webp)


图 21-18. AD FS 联合服务器代理配置向导

单击"下一步"后，系统将提示您输入联合服务器场的管理员凭据。这些凭据仅用于建立代理与联合服务器之间的关系。您输入的凭据必须具有联合服务器的本地管理员访问权限。如果凭据有效，系统将显示将要执行的步骤摘要。

图 21-19 显示了联合代理服务器配置成功的结果。完成初始配置无需进一步操作。




![Federation proxy configuration results](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663600.webp)


图 21-19. 联合代理配置结果

### 21.4. 信赖方信任

作为典型的企业用户，您在活动目录联合身份验证服务（Active Directory Federation Services，ADFS）中执行的大部分配置工作很可能都属于信赖方的范畴。术语*信赖方*（Relying Party，RP）是 ADFS 对通常所认为的、依赖您的 ADFS 基础结构进行身份验证的应用程序的称呼。例如，它可以是内部开发的、支持声明（Claims）的应用程序，也可以是 [*salesforce.com*](http://salesforce.com/) 之类的云托管服务，或者外包的人力资源和薪资应用程序。

准备设置 RP 时，会遇到几种情形。最理想的情况是，RP 提供*联合身份验证元数据文档*（Federation Metadata Document）。这是 RP 在其服务器上发布的 XML 文档（有时也直接以文件形式提供给您），其中包含配置信任关系所需的全部详细信息。如果您想查看 ADFS 环境的联合身份验证元数据，请浏览[此链接](http://bit.ly/12p5Leh)，并将完全限定域名（Fully Qualified Domain Name，FQDN）替换为您环境中的相应值。

如果您的 RP 不提供联合身份验证元数据，则需要在“添加信赖方信任向导”中手动输入多个值。为完整起见，我们将通过一个不发布联合身份验证元数据的应用程序来演练此场景。

首先，打开 ADFS 管理控制台，浏览到 *AD FS\信任关系\信赖方信任*。右键单击，然后单击“添加信赖方信任”。启动向导并选择“手动输入有关信赖方的数据”，如图 21-20 所示。




![Adding relying party trust manually](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663601.webp)


图 21-20. 手动添加信赖方信任

接下来，为应用程序提供名称和描述。在此示例中，我们将该应用程序称为“Federation Demo”。我们建议您使用描述字段来跟踪该应用程序的相关信息，例如组织中与该应用程序关系的负责人以及建立信任的日期。

在“选择配置文件”屏幕上，使用默认的 ADFS 配置文件。在“配置证书”屏幕上，可以指定要使用的令牌加密证书（Token Encryption Certificate）。您需要导入信赖方的令牌加密证书的公钥，以便在此处手动配置。如本章前面所述，为便于故障排除，我们不建议使用令牌加密证书。

Figure 21-21 展示了"配置 URL"屏幕。在此处,你需要指定 ADFS 在颁发令牌后应将用户重定向到的 URL。同时,你还必须在此屏幕上指明应用程序支持的是 WS-Federation 还是 SAML 2.0。在本例中,我们的应用程序支持 WS-Federation,用户应被重定向到[此链接](http://bit.ly/Z70CAM)。在开始信任设置流程之前,你需要先向信赖方( Relying Party ,RP )的支持团队获取该 URL。




![Configuring the relying party trust URL](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663602.webp)


图 21-21. 配置信赖方信任 URL

接下来,你需要指定 RP 提供的标识符。ADFS 正是通过它来识别来自某个特定应用程序的请求。默认情况下,你在 Figure 21-21 中提供的 URL 会预先填入此处,如 Figure 21-22 所示。该值本质上可以是任意的,它会被包含在应用程序发出的身份验证请求中。与 URL 一样,你需要提前从 RP 的支持团队处收集此数据。




![Configuring the relying party trust identifier](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663603.webp)


图 21-22. 配置信赖方信任标识符

单击"下一步",并在"选择颁发授权规则"屏幕上选择"允许所有用户访问此信赖方"。我们将在下一节讨论声明规则时简要介绍颁发授权规则。随后出现的确认屏幕将以选项卡形式汇总你在向导中所做的全部选择。所有这些选择日后均可更改,但你应当花点时间复查一遍,确保没有明显的错误。

默认情况下,当你完成向导后,其最后一个屏幕会允许你为新建立的 RP 信任启动声明规则编辑器。我们将在下一节更详细地探讨声明规则;简而言之,它们让你定义应向 RP 发送哪些声明,以及这些声明在传递给 RP 之前是否需要先行转换。

### 21.5. 声明规则( Claims Rules )和声明管道( Claims Pipeline )

上一节中，我们使用示例应用程序创建了一个信赖方( Relying Party ,RP )信任。在该过程结束时，我们建立了一个信任，但未配置 ADFS 向应用程序发送任何声明( Claims )。如果不发送任何声明，RP 信任的价值就相当有限。

声明管道（Claims Pipeline）是 AD FS 对传入声明进行接受、授权判断及输出转换的处理模型。声明规则（Claim Rule）在各阶段执行指定的筛选、转换、补充或授权逻辑。需要区分用于决定是否可以签发令牌的规则与用于确定令牌中包含哪些声明的规则。

#### 管道

声明在到达依赖方的途中会经过若干环节。为便于讨论,我们假定你使用 Active Directory 作为唯一的声明提供程序。图 21-23 展示了声明管道的示意图。




![The claims pipeline](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663604.webp)


图 21-23. 声明管道

声明提供程序是声明进入管道的入口。声明提供程序向 ADFS 提供声明。你可以使用接受转换规则( Acceptance Transform Rules )来确定声明提供程序中的哪些声明可供依赖方信任( Relying Party Trust )使用。查看 Active Directory 声明提供程序信任的默认接受转换规则(图 21-24),你会发现这份列表相当空。




![Acceptance transform rules for Active Directory claims provider trust](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663605.webp)


图 21-24. Active Directory 声明提供程序信任的接受转换规则

AD 声明提供方并不默认把用户对象的全部 LDAP 属性交给应用程序。它可以提供与认证及账户身份相关的声明，例如 SID、组成员身份和认证信息。对于需要从目录获取的其他属性，可以通过相应声明规则访问配置好的属性存储，并仅向需要这些信息的信赖方签发相关声明。

经过接受转换规则的声明可供目标信赖方的授权阶段使用。在原书讨论的 AD FS 规则模型中，颁发授权规则（Issuance Authorization Rules）用于判断请求者是否可以获得发给该信赖方的令牌，规则可以根据受信任的声明及属性产生 Permit 或 Deny 授权声明。不能只检查是否存在 Permit 而忽略 Deny 等约束。图 21-25 展示了示例信赖方的 Permit Access to All Users 规则；实际环境应根据应用的访问策略配置。较新版本还支持访问控制策略等管理方式。




![Issuance authorization rules](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663606.webp)


图 21-25. 颁发授权规则

颁发转换规则（Issuance Transform Rules）决定向指定信赖方签发哪些业务声明以及如何转换其值。接受转换阶段的结果可分别作为授权规则和颁发转换规则的输入，不应把授权阶段产生的 Permit/Deny 声明直接理解为最终业务声明。系统只有在授权条件满足时才会将最终声明封装进令牌并签发。没有配置相应的输出规则时，信赖方可能无法获得应用需要的身份属性。

#### 通过管道创建和发送声明

生成要发送给信赖方( Relying Party ,RP )的声明主要有两种方式:一是通过声明提供方信任,二是通过信赖方信任的颁发转换规则。在声明提供方信任上定义声明集的好处在于,你可以拥有一组可供所有信赖方信任使用的集中式声明。这有助于减轻管理负担,并在进行故障排除或全局更改时,减少需要检查的位置数量。

要编辑活动目录( Active Directory )声明提供方信任的声明规则,请导航至 *AD FS\信任关系\声明提供方信任*。选择“活动目录”,然后在右侧任务窗格中单击“编辑声明规则”。若要以用户属性的形式向管道添加更多声明,请单击“添加规则”。

你可以从五种声明规则模板中进行选择。以下是对每种模板的简要说明:

- **以声明形式发送 LDAP 属性**

  此规则会将用户的一个或多个属性注入声明管道。除了注入活动目录属性之外,你还可以使用其他基于 LDAP 的属性存储,例如 AD LDS 服务器。

- **以声明形式发送组成员身份**

  如果需要根据用户是否属于某个组来向管道中插入声明,请使用此规则。例如,如果你想要有一个名为 IsSupervisor 的声明,并且组织中的所有主管都属于一个名为 Supervisors 的组,那么你就可以使用此规则。

- **转换传入声明**

  此规则使你能够对管道中已有的声明执行非常基本的转换操作。你可以更改声明的类型、执行基本的字符串替换,或转换电子邮件后缀。在考虑此规则模板时,请注意 图 21-24 中每条声明规则都有编号。规则是按顺序处理的。换句话说,在有序列表中,每条规则都可以访问在其之前(以及整个管道中更早)已添加到管道中的所有声明。

- **传递或筛选传入声明**

此规则本质上与之前的模板类似。你主要会在依赖方信任上使用此模板。你使用传递函数来指示活动目录联合身份验证服务( Active Directory Federation Services ,ADFS)在管道中向依赖方( Relying Party ,RP)发出声明。筛选功能适用于仅当声明与特定值匹配或以特定值开头时才发出声明。如果声明不匹配筛选规则，则不会被传递。

- **使用自定义规则发送声明**

  ADFS 有一种完整的自定义语言，称为 *声明规则语言*。此语言用于表达复杂的自定义表达式，这些表达式决定是否发出声明，使你能够对声明值执行复杂的转换，并能够访问自定义属性存储和结构化查询语言( Structured Query Language ,SQL)属性存储。解释声明规则语言是一个庞大的主题，本章没有足够的篇幅来讨论。Microsoft 已经[在线](http://bit.ly/WWQ1ee)记录了许多常见示例，如果你想采用自定义声明规则，我们鼓励你从那里开始。

现在我们已经讨论了可用的规则模板类型，让我们利用它们向管道中添加一些声明。在向导中，选择“以声明形式发送轻型目录访问协议( Lightweight Directory Access Protocol ,LDAP)属性”规则模板。创建一个规则来发送用户的名称和位置属性，如图 21-26 所示。

在图 21-26 中，我们将用户的名和姓、显示名称以及城市和国家属性作为声明发送。你现在可能已经注意到，下拉列表中的默认选项缺少大多数属性。如果看不到想要的属性，你可以直接键入 Active Directory 属性名称。如果需要添加额外的传出声明类型，则需要为这些属性创建声明说明。有关如何操作的更多信息，请参阅侧边栏“创建声明说明”。

![Send LDAP attributes as claims](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663607.webp)

图 21-26. 以声明形式发送 LDAP 属性

创建声明说明

声明描述( Claim Description )以统一资源标识符( Uniform Resource Identifier ,URI)的形式为声明提供唯一标识符,同时还包含一些标志,用于控制该声明是否会在 AD FS 环境的联合元数据( Federation Metadata )中发布。在联合元数据中发布声明完全可选;它为你提供了一种途径,可用于告知联合伙伴你接受哪些声明(就声明提供方信任( Claims Provider Trust )而言)以及你发布哪些声明(就信赖方信任( Relying Party Trust ,RP trust)而言)。

要创建新的声明描述,请在 ADFS 管理控制台中浏览到 *AD FS\Service\Claim Descriptions*,然后在右侧的任务窗格中单击"添加声明描述"。

根据声明的需要填写图 21-26 中所示的对话框。声明标识符应是格式正确的 URI,但它并不需要真正指向任何目标。该 URI 只是声明的唯一标识符。如果你希望为该声明发布元数据,可以选择选中底部的两个复选框。




![Add claim description dialog](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663608.webp)


图 21-27. 添加声明描述对话框

完成向导后,再次单击"添加规则"。这一次,我们将使用"将组成员身份作为声明发送"模板来为全职员工创建一个声明。图 21-28 展示了如何指定一个组,并在用户是该组成员时设置声明的值。




![Send a claim based on group membership](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663609.webp)


图 21-28. 基于组成员身份发送声明

至此,我们已经添加了一些可供所有 RP 信任使用的声明,接下来配置我们之前创建的那个 RP 信任,使其发出这些声明。在 ADFS 管理控制台中找到 Federation Demo RP 信任,然后单击"编辑声明规则"。在"颁发转换规则"选项卡上,单击"添加规则"。

首先请注意,之前编辑声明提供方信任声明规则时可用的那些模板在这里同样可用。如果你愿意,也可以改为在 RP 信任上执行我们刚刚执行的相同配置步骤。这样做的效果是仅将这些声明提供给此 RP。由于流程中已经有了所需的声明,我们只需将它们传递过去即可。

使用“通过或筛选传入声明( Pass Through or Filter an Incoming Claim )”模板，并将其配置为传递“名”( Given Name )声明，如图 21-29所示。对我们已配置的其他每种声明类型重复此操作：

- 姓氏( Surname )
- 显示名称( Display Name )
- 城市( City )
- 国家/地区( Country )
- 全职员工( FullTimeEmployee )

> **注意**：除非你已自定义过 Active Directory 联合身份验证服务( Active Directory Federation Services ,ADFS )的实现，否则需要完成侧栏创建声明描述( Creating Claim Descriptions )中的步骤，将 Display Name、City、Country 和 FullTimeEmployee 声明添加到 ADFS。




![Passing through the Given Name claim](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663610.webp)


图 21-29. 传递 Given Name 声明

完成后，你的颁发转换规则( Issuance Transform Rules )应与图 21-30类似。




![Issuance transform rules for RP trust](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663611.webp)


图 21-30. RP 信任的颁发转换规则

图 21-31展示了我们刚创建的声明规则的结果。截图展示了可从[此链接](http://bit.ly/YEJGrj)获取的示例应用程序的输出。该应用程序仅输出联合身份验证服务器( Federation Server )发送的所有声明。配置完成后，它是测试 ADFS 声明规则的实用工具。




![Claims sent to demo application](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663612.webp)


图 21-31. 发送到演示应用程序的声明

总结来说，在本节中我们配置了声明提供方信任( Claims Provider Trust )( Active Directory )，将多个声明添加到管道中，供系统中的所有依赖方( Relying Party ,RP )使用。为此，我们首先为每个自定义声明添加了声明描述，然后使用"将 LDAP 属性作为声明发送"( Send LDAP Attributes as Claims )模板将用户属性添加到管道，并使用"将组成员身份作为声明发送"( Send Group Membership as a Claim )模板在用户属于特定组时添加声明。最后，我们向 RP 信任的颁发转换规则添加了直通规则，以将声明发送给 RP。

### 21.6. 自定义 ADFS

只需少量配置，ADFS 即可开箱即用。不过，您很可能希望对使用体验进行一些自定义。根据自定义目标的不同，这项工作涉及的范围可能会有很大差异。组织最常进行的两种主要自定义是：对基于表单的登录（ Forms-Based Logon ）页面和主领域发现（ Home Realm Discovery ）页面进行外观/体验（或功能）调整，以及添加自定义属性存储（ Attribute Store ）。

#### 基于表单的登录页面

当用户通过 ADFS 代理从企业网络外部访问 ADFS 时，默认情况下将使用基于表单的登录页面进行登录。这些页面的默认外观平淡而灰暗。您可能需要与 Web 或市场部门协作，对这些页面进行自定义，使其符合企业品牌形象，并更具视觉吸引力。

Microsoft 提供了一份自定义这些页面的指南，可从 [microsoft.com](http://bit.ly/XHCfti) 获取。您希望进行的修改的复杂程度（例如更改颜色或添加徽标）将决定这项任务是否最好交给 ASP.NET 开发人员来完成。所有可自定义的文件都位于 ADFS 服务器上的 *c:\inetpub\adfs\ls* 目录中。在开始之前，请务必对原始页面进行备份，以备需要回滚时使用。

如果您只是想添加一个徽标，请编辑 *c:\inetpub\adfs\ls* 中的 *web.config* 文件，将 `logo` 设置更改为徽标文件的名称（或者直接将文件保存为 *logo.png*）。Microsoft 建议文件尺寸为宽 600 像素、高 100 像素，以获得最佳效果。

#### 属性存储

属性存储（ Attribute Store ）用于从外部系统提供声明（ Claim ）。在开箱即用的状态下，ADFS 支持从 Active Directory、AD LDS 等 LDAP 服务器以及 SQL 服务器中获取属性。如果您需要从其他系统（例如人力资源系统或 Oracle 数据库）提供声明，则必须开发自定义属性存储来实现。

开发自定义属性存储需要 .NET 开发技能，这超出了本书的讨论范围。入门文档可从 [microsoft.com](http://bit.ly/XHCfti) 获取。请务必对您的实现进行全面测试，尤其是在错误处理和性能方面。

### 21.7. ADFS 故障排除

对 Web 开发者来说，ADFS 的故障排除可能是自然而然的事情，因为所用的一些关键工具都是传统的 Web 调试工具。对于 IT 专业人员来说，学习曲线会高得多，因为从传统事件日志中可以获取的数据量相对有限。

在我们深入研究几个工具之前，您工具箱中的第一个技巧是 Internet Explorer(IE) 的 InPrivate 浏览模式。InPrivate 可阻止访问或保存 Cookie，并掩盖您的浏览历史记录，从而提高安全性。您可以通过按 Ctrl-Shift-P 在 IE 中开启 InPrivate 模式。或者，您可以右键单击任务栏中的 Internet Explorer 图标，然后单击“开始 InPrivate 浏览”。当您处于 InPrivate 模式时，您会在地址栏左侧看到一个 InPrivate 标识符，以及启动页面上的帮助菜单，如图 21-32 所示。

![Internet Explorer InPrivate Mode](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663613.webp)

图 21-32. Internet Explorer InPrivate 模式

#### 事件日志

AD FS 内置了多种事件日志以及一个称为关联标识符( *correlation identifier* )的实用数据点，可协助您排查问题。每当用户在 AD FS Web 应用程序中遇到问题，都会弹出一个类似于图 21-33的错误界面。作为管理员，您需要特别关注其中的引用编号字段。




![Error page with reference number](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663614.webp)


图 21-33. 带引用编号的错误页面

要查看 AD FS 日志并将其与图 21-33中显示的引用编号进行关联，请在联合身份验证服务器上启动事件查看器( Event Viewer )，然后浏览至 *Applications and Services Logs\AD FS\Admin*。接下来，依次点击“查看”→“添加/删除列”。添加“Correlation Id”列并重新排列显示的列，如图 21-34所示。




![Add/remove columns from Event Viewer](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663615.webp)


图 21-34. 在事件查看器中添加/删除列

请注意，图 21-33中显示的引用编号与两个事件的“Correlation Id”列中的值相匹配。具体来说，图 21-35中的事件告诉我们，没有配置与应用程序发送的标识符相匹配的信赖方信任( Relying Party Trust )。




![Error event with Correlation Id](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663616.webp)


图 21-35. 带关联标识符的错误事件

如果 Admin 事件日志中的数据不够充分，您需要为 AD FS 启用跟踪日志( Trace Log )。为此，请依次点击“查看”→“显示分析和调试日志”。浏览至 *Applications and Services Logs\AD FS Tracing\Debug*，然后右键单击 Debug 日志并点击“启用日志”。重现您的错误并刷新视图。图 21-36显示了一个有用的事件，确认了图 21-35中的诊断结论。完成后，请务必右键单击 Debug 日志并点击“禁用日志”。

> **注意**：您需要重复相同的步骤，以将 Correlation Id 列添加到此日志的显示中。




![Tracing events in the Debug log](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663617.webp)


图 21-36. 跟踪调试日志中的事件



#### Fiddler

排查 Active Directory 联合身份验证服务( Active Directory Federation Services ,ADFS )时最重要的工具是一款名为 Fiddler 的免费工具。Fiddler 是一个 HTTP 代理，可让您通过友好的图形用户界面( Graphical User Interface ,GUI )查看 HTTP 流量。如果您以前使用过 Wireshark 或 Netmon 进行网络跟踪，可以将 Fiddler 视为这些工具的应用层版本。获取一份 [Fiddler](http://bit.ly/16Innkb) 并将其安装到您的工作站上。接下来，转到[此链接](http://bit.ly/Xinq3k)，安装 Fiddler 的加载项，以便轻松处理 HTML、XML 等。

最后，从[此站点](http://bit.ly/17hGfrl)下载 Fiddler 联合身份验证检查器。此加载项将使 Fiddler 能够解码 WS-Federation 和 SAML 标记。解压 *.zip* 文件，然后浏览到 *bin\Debug* 文件夹。将 *Thinktecture.FederationInspector.dll* 复制到 *C:\Program Files (x86)\Fiddler2\Inspectors.*，或复制到您计算机上安装 Fiddler 的位置。

若要查看加密的 ADFS 流量，需要将 Fiddler 配置为拦截 HTTPS 流量。为此，请启动 Fiddler，然后转到 Tools→Fiddler Options。在“HTTPS”选项卡上，选中“Capture HTTPS CONNECTs”和“Decrypt HTTPs traffic”。接下来，系统会提示您生成一个证书，以便 Fiddler 拦截 SSL 流量，并配置 Windows 信任该证书，如图 21-37所示。您会收到另一个确认提示，要求导入该证书；最后，在出现用户账户控制( User Account Control ,UAC )提示后，还会收到最后一个确认提示。对所有这些提示都选择“是”。




![Configuring certificate trust in Fiddler](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663618.webp)


图 21-37. 在 Fiddler 中配置证书信任

> **注意**：如果要在 Active Directory 联合身份验证服务( Active Directory Federation Services ,ADFS )服务器上使用 Windows 集成身份验证( Windows Integrated Authentication )，则必须先禁用扩展保护( Extended Protection )，然后才能使用 Fiddler。有关如何操作，请参阅侧栏配置扩展保护。

完成这些步骤后，请浏览到联合应用程序( Federated Application )并登录。你将看到 Fiddler 中发生的每个步骤，如图 21-38 所示。

![Fiddler trace of access to a federated application](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663619.webp)

图 21-38. 访问联合应用程序的 Fiddler 跟踪

具体而言，在图 21-38 中，将发生以下步骤（如“#”列所示）：

1. 用户浏览到 https://fedapp.briandesmond.net/FederationDemo/。

2. 应用程序将用户重定向到该应用程序中配置的 ADFS 服务器。

   > **注意**：状态代码 301 和 302（Result 列）是 HTTP 重定向。

3. ADFS 服务器再执行一次重定向，指向该应用程序正确的身份验证 URL。

4. 系统会提示用户使用 Windows 集成身份验证向 ADFS 服务器进行身份验证。图 21-39 显示了 Fiddler 中正在使用的 Auth 检查器，可用于排查身份验证问题。

   > **注意**：状态代码 401 通知浏览器用户必须向应用程序进行身份验证。

5. 用户成功通过 ADFS 服务器的身份验证。图 21-40 显示了 Federation 检查器对发送到应用程序的 WS-Federation 令牌的解码结果。

   > **注意**：状态代码 200 表示 HTTP 请求已成功完成。

6. ADFS 服务器根据图 21-21 中在信赖方信任( Relying Party Trust )中配置的 URL，将用户重定向回应用程序。

7. 用户成功访问该应用程序。

![Fiddler Federation inspector](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663620.webp)

图 21-39. Fiddler Federation 检查器

配置扩展保护

扩展保护( Extended Protection )是 Windows 安全更新中引入的一项安全功能,如 http://support.microsoft.com/kb/968389 中所述。通常情况下,建议启用它;但是,它会直接影响您使用 Fiddler 进行故障排除。如果启用了扩展保护,ADFS 将不断提示您进行身份验证,并且您将始终无法继续访问应用程序。

如需出于故障排除目的禁用扩展保护,请在联合服务器( federation server )上执行以下步骤:

1. 启动 Internet 信息服务( Internet Information Services ,IIS )管理器。您可以通过转到“开始”→“运行”并输入 **`inetmgr`** 来执行此操作。
2. 在左侧的“连接”窗格中,浏览到 *Sites\Default Web Site\adfs\ls* 节点。
3. 在中间窗格中双击“身份验证”图标。
4. 选择“Windows 身份验证”,然后在右侧的“任务”窗格中单击“高级设置”。
5. 将“扩展保护”更改为“关闭”,如图 21-41 所示。




![Fiddler Auth inspector](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663621.webp)


图 21-40. Fiddler Auth 检查器




![Extended Protection settings](./image/21.%20Active%20Directory%20Federation%20Services/httpatomoreillycomsourceoreillyimages1663622.webp)


图 21-41. 扩展保护设置

### 21.8. 本章小结

在本章中，我们探讨了活动目录联合身份验证服务( Active Directory Federation Services ,ADFS)。ADFS 是微软针对一个竞争激烈的市场领域给出的解决方案，该领域充满了各类供应商和服务，它们提供身份联合选项，用于将您的本地目录与业务合作伙伴以及云中的应用程序连接起来。

由于该产品名称中包含“Active Directory”，人们自然会认为 AD 域管理员能够将 ADFS 作为其职责的延伸来承担。实际上，管理和故障排除 ADFS 所需的技能集与 Web 开发人员的角色更为接近，而非域管理员。本章旨在弥合这一差距，帮助您——域管理员——在组织中顺利使用 ADFS 实现身份联合。
