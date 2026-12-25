---
summary: 《Active Directory》第2卷介绍 Active Directory 与 DNS 的集成方式、DNS 名称解析与区域管理、域控制器定位和部署、虚拟化与只读域控制器，以及 Kerberos 身份验证、安全协议和托管服务账户。
---

## 第 8 章 Active Directory 与 DNS

与 Windows NT 相比，Active Directory 的一项重要变化是使用域名系统（Domain Name System，DNS）进行名称解析，而不再依赖 Windows Internet Naming Service（WINS）。DNS 是一种基于开放标准、在互联网上广泛部署的命名服务；WINS 则没有获得广泛的行业支持，许多企业网络已经开始考虑淘汰它。

现代 AD DS 使用 DNS 发布和发现域控制器服务，不依赖 WINS。从 Windows Server 2025 开始，DC Locator 默认将 `BlockNetBIOSDiscovery` 设为 `TRUE`，阻止通过 WINS 或 mailslot 执行 NetBIOS 型 DC 发现。客户端仍可接收短 NetBIOS 域名，并先将其映射为 DNS 域名，再执行 DNS 型定位；域名映射与 DC 发现是两个独立步骤。Microsoft 建议保留 NetBIOS 发现阻止策略。现有 DNS 环境的适配方式取决于 DNS 架构和管理流程。许多组织由不同团队分别负责 DNS 与 Active Directory，区域管理权、动态更新授权和记录维护流程需要在两个团队之间明确分工。

> **警告**：Active Directory 本身不需要 WINS；更准确地说，它不依赖 NetBIOS 名称解析。不过，其他系统和技术可能仍然需要 WINS。管理员有时会急于从环境中移除 WINS，但通常而言，继续维护现有 WINS 基础设施的成本，远低于实施整个 WINS 移除项目所需的成本。

本章将介绍 Active Directory 如何使用 DNS，以及组织可以采用哪些 DNS 部署方式。我们会回顾理解这些机制所需的 DNS 基础知识，但不会详细讲解 Windows DNS Server 的配置和管理。若要了解 Windows Server 2003 时代的 DNS 实现，可参考 Matt Larson、Cricket Liu 和 Robbie Allen 合著的 *DNS on Windows Server 2003, Third Edition*（O'Reilly Media，2003，ISBN 978-0-596-00562-7）。该书是历史资料，不应直接作为现代 Windows Server 的配置指南。

### 8.1 DNS 基础知识

DNS 是一种分层、分布式的名称系统，也是互联网基础设施的重要组成部分。企业通常使用 DNS 将主机名解析为 IP 地址，将 IP 地址反向解析为主机名，也可以通过别名记录将一个名称映射到另一个规范名称。DNS 的核心协议经过长期标准化，相关规范覆盖名称空间、资源记录、查询与区域传输等机制。以下 RFC 介绍了 DNS 的基础机制：

- RFC 1034，“域名——概念与设施”
- RFC 1035，“域名——实现与规范”
- RFC 1912，“常见的 DNS 操作和配置错误”
- RFC 1995，“DNS 中的增量区域传输”
- RFC 1996，“区域变更即时通知机制（DNS NOTIFY）”
- RFC 2181，“DNS 规范澄清”

每位 Active Directory 管理员都应理解三个重要的 DNS 概念：

- 区域（Zone）：DNS 命名空间中被委派管理的一部分。
- 资源记录（Resource Record）：保存名称解析信息的记录。
- 动态 DNS（Dynamic DNS）：允许客户端动态添加和删除资源记录。

#### 区域

DNS 区域（Zone）是 DNS 命名空间中由一组权威名称服务器负责管理的部分。例如，假设 *mycorp.com* 区域由 *ns1.mycorp.com* 托管，该服务器负责回答区域内未另行委派的名称所对应的权威查询。

区域中的部分命名空间可以进一步委派。例如，*mycorp.com* 的管理者可以将 *subdomain1.mycorp.com* 委派给 *ns2.mycorp.com*。这样，子域将成为独立的 DNS 区域，由后者提供权威解析。父区域仍保存指向子区域权威服务器的委派信息。

#### 资源记录

资源记录（Resource Record，RR）是 DNS 保存信息的基本单位。一个区域包含由该区域负责管理的一组资源记录。不同记录类型用于表达不同的信息，表 8-1 列出了常见类型。

表 8-1. 常用资源记录类型

| 记录类型 | 名称 | 说明 |
| ----------- | ------------------------- | ------------------------------------------------------------ |
| A           | 地址记录            | 将主机名映射到 IPv4 地址。                          |
| AAAA        | 地址记录            | 将主机名映射到 IPv6 地址。                          |
| CNAME | 规范名称记录（别名） | 将别名映射到另一个规范 DNS 名称。拥有 CNAME 的同一名称通常不能同时配置其他类型的资源记录。 |
| MX          | 邮件交换器记录     | 指定域的邮件路由。                         |
| NS          | 名称服务器记录        | 为给定域指定名称服务器。                  |
| PTR | 指针记录 | 用于反向解析，将 IPv4 或 IPv6 地址映射到对应的主机名。 |
| SOA | 起始授权机构记录 | 保存区域的权威管理信息，包括主名称服务器、区域序列号、刷新与重试间隔、过期时间和负缓存 TTL 等。 |
| SRV         | 服务记录            | 将特定服务（例如 LDAP）映射到一个或多个主机名和端口。 |
| TXT         | 文本记录               | 包含任意文本数据。通常用于利用 DNS 但没有特定 DNS 记录类型的协议。用于垃圾邮件筛选的发件人策略框架( Sender Policy Framework ,SPF )就是一个例子。 |

SRV 是 AD 环境中特别重要的一类记录。域控制器和客户端通过 SRV 记录发现提供 LDAP、Kerberos、GC 等服务的服务器。SRV 记录通常以 `_service._protocol.name` 的形式命名，并包含优先级、权重、端口和目标主机名。本章后续内容将进一步解释这些记录的用途。

SRV（Service Location）记录包含 Priority（优先级）、Weight（权重）、Port（端口）及 Target（目标主机名）。按照 RFC 2782，较小的 Priority 优先；Weight 用于同一优先级候选之间的选择，而非越大就一定越先连接。客户端还需要取得目标的 A 或 AAAA 记录，且实际应用必须遵循自身协议规定的服务定位规则。SRV 记录描述服务公布的位置，不保证相应服务当前可用。

#### 客户端查找过程

客户端解析 DNS 名称时所需的查询次数取决于缓存、委派关系及目标名称。通常，客户端将递归查询请求发送给配置的 DNS 解析器；解析器再以迭代方式向根区域、顶级域及目标区域的权威服务器查询。图 8-1 以客户端解析 *www.whitehouse.gov* 为例，展示缓存未命中时可能发生的一系列查询。

![Client lookup process](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663390.webp)

图 8-1. 客户端查找过程

图 8-1 所示的查找过程涉及八个步骤：

1. 客户端向其 DNS 服务器发送对 *www.whitehouse.gov* 的请求。
2. 递归解析器向一台根名称服务器（Root Name Server）查询，寻找负责 *.gov* 顶级域的名称服务器。
3. 根名称服务器返回 *.gov* 顶级域的委派信息，通常包含相应的 NS 记录及必要的胶水记录（Glue Record）。
4. 客户端的 DNS 服务器向 *.gov* 名称服务器发出请求，以协助解析该名称。
5. *.gov* 顶级域的权威名称服务器返回 *whitehouse.gov* 区域的委派信息。
6. 客户端的 DNS 服务器向 *whitehouse.gov* 名称服务器请求 *www.whitehouse.gov*。
7. *whitehouse.gov* 名称服务器返回 *www.whitehouse.gov* 的 A 记录。
8. 客户端的 DNS 服务器将响应返回给客户端。

这一过程涉及多次 DNS 查询。客户端通常将解析请求交给递归解析器，由解析器沿着 DNS 委派关系寻找权威服务器。递归解析器可以按照 TTL 缓存获得的结果，以加快后续解析。根区域对 *.gov* 的委派以及 *.gov* 对 *whitehouse.gov* 的委派主要通过 NS 记录表示，必要时还会提供用于定位名称服务器的胶水记录（Glue Record）。

#### 动态 DNS

动态 DNS（Dynamic DNS，DDNS）由 RFC 2136 定义，允许符合条件的客户端通过 DNS 更新请求添加、删除或修改区域中的资源记录。在引入动态更新之前，管理员通常需要手动编辑区域文件，或使用 Windows DNS 管理单元等管理工具修改记录。在大型环境中，动态更新显著降低了记录维护的成本。

AD 使用动态更新维护目录服务所需的 DNS 记录。根据站点拓扑和服务配置，每台 DC 可能需要注册数十甚至数百条记录。拓扑变化后，DC 还需要相应更新这些记录。对于大型企业来说，动态更新避免了持续手动维护大量服务定位记录的工作。有关安全动态更新，请参见下面的说明。

##### 动态更新的安全性

RFC 2136 定义了 DNS 动态更新消息及其处理规则，但本身不提供完整的身份验证和授权机制。RFC 2137 曾提出早期的安全动态更新方案，随后由 RFC 3007 取代。RFC 2535 是早期 DNSSEC 规范，现行 DNSSEC 核心规范由 [RFC 4033](https://www.rfc-editor.org/rfc/rfc4033)、[RFC 4034](https://www.rfc-editor.org/rfc/rfc4034) 和 [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035) 等文档定义。需要区分两类安全目标：DNSSEC 用于验证已发布 DNS 数据的来源和完整性；安全动态更新则用于验证更新请求的身份，并判断请求者是否有权修改区域数据。以下 RFC 链接用于追溯原书讨论的规范：

- [RFC 2136：Dynamic Updates in the Domain Name System](https://www.rfc-editor.org/rfc/rfc2136)
- [RFC 3007：Secure Domain Name System Dynamic Update](https://www.rfc-editor.org/rfc/rfc3007)
- [RFC 2535：早期 DNS Security Extensions 规范](https://www.rfc-editor.org/rfc/rfc2535)
- 当前 DNSSEC 核心规范为 [RFC 4033](https://www.rfc-editor.org/rfc/rfc4033)、[RFC 4034](https://www.rfc-editor.org/rfc/rfc4034) 和 [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035)。

在 AD 集成 DNS 区域中，DNS 数据保存为目录对象，管理员可以利用 ACL 控制哪些安全主体有权创建或修改相应记录。Windows 安全动态更新通常通过 Kerberos 身份验证及 GSS-TSIG 保护更新请求，再依据区域和记录对象的权限判断操作是否允许。默认记录创建和修改行为还会受到区域 ACL、记录所有者及 DHCP 代理注册方式等因素影响，并不是所有记录都只能由最初创建它的计算机修改。参见 [Microsoft 的动态 DNS 更新说明](https://learn.microsoft.com/windows-server/networking/dns/dynamic-update)。

#### 全局名称区域（GlobalNames Zone）

自 Windows 2000 以来的每个 Windows 版本中，Microsoft 一直持续投入，使某些组织能够更切实地淘汰其 WINS 基础结构。WINS 在某些组织中非常有用，因为它支持短名称解析( short name resolution )——换句话说，与 DNS 不同，你无需指定分层名称即可解析。

可以通过在客户端上配置 DNS 后缀搜索顺序，使用 DNS 缓解此问题：客户端上的 DNS 解析程序会尝试按所列顺序逐个追加每个已定义的 DNS 后缀，从而解析短名称。在拥有众多 DNS 命名空间的大型组织中，此后缀列表可能相当长且难以维护，并且在尝试解析短主机名时还会导致网络流量大幅增加。

Windows Server 2008 引入了称为*全局名称区域（GlobalNames Zone，GNZ）*的 DNS 服务器功能，用于通过 DNS 支持单标签名称解析，而不必在客户端上维护冗长的 DNS 后缀搜索列表。只要客户端使用支持 GNZ 的 DNS 服务器，客户端本身通常无需额外配置。DNS 服务器是否先查询本地权威区域，还是先查询 GNZ，由 `GlobalOverLocal` 设置决定：启用该选项时先查本地区域，再查 GNZ；未启用时则优先查询 GNZ。默认值为 `False`，因此不能把“先查本地区域”写成所有环境都固定遵循的顺序。可使用 `Get-DnsServerGlobalNameZone` 查看设置，使用 `Set-DnsServerGlobalNameZone` 调整。

如果你打算在组织中部署 IPv6，全局名称区域可能特别有用，因为 WINS 不支持 IPv6 寻址。在评估是否部署全局名称区域时，请考虑以下事项：

- 你是否正在淘汰 WINS，或计划淘汰它？
- 客户端联系的所有 DNS 服务器是否都运行 Windows Server 2008 或更高版本？Windows Server 2003 及更早版本的 DNS 服务器不实现全局名称区域功能。
- 你能否管理全局名称的静态注册？*不*支持在全局名称区域中动态注册记录，因此你需要手动或通过脚本管理这些注册。
- 你是否需要全局名称区域提供的功能？此功能可能会增加管理开销，因此在投入时间部署它之前，应考虑你是否会从中受益。

> **警告**：GNZ 中的记录不支持动态注册，通常需要管理员或脚本维护。Windows DNS 默认启用 `BlockUpdates` 名称冲突检查：当其他权威区域收到动态更新时，DNS 服务器会检查新 FQDN 的相对名称是否与本地 GNZ 中已有的单标签名称冲突；发现冲突时会拒绝更新。该行为由 `Set-DnsServerGlobalNameZone -BlockUpdates` 控制，不应将其描述成所有第三方 DNS 服务器都会自动执行的通用规则。

部署全局名称区域需分三步进行：

1. 在承载该区域的 DNS 服务器上创建一个名为 *GlobalNames* 的正向查找区域。

2. 对每一台需要使用 GNZ 解析单标签名称的权威 DNS 服务器启用全局名称区域支持；这不只限于实际存储该区域的服务器：

```
   dnscmd ServerName /config /EnableGlobalNamesSupport 1
```

3. 配置 *GlobalNames* 区域的复制。建议此步骤使用 *ForestDnsZones* 应用程序分区。

> **注意**：若希望其他林中的 DNS 客户端也能使用该 GNZ，需要在使用方林的林级 DNS 应用程序分区中发布服务定位记录。其完整所有者名称为 `_globalnames._msdcs.<ForestRootFQDN>`，目标指向实际承载 GNZ 的 DNS 服务器 FQDN。还必须在使用方林中每一台需要解析 GNZ 名称的权威 DNS 服务器上启用 GlobalNames 支持。这里的 SRV 记录用于发现远端 GNZ 服务器，不是把该区域本身复制到其他林；跨林复制仍需另行设计。

区域创建完毕后，需填充记录以进行名称解析。推荐做法是在 *GlobalNames* 区域中放置 CNAME 记录，并将其别名设置为相关正向查找区域中特定服务器/名称的记录。

### 8.2 DNSSEC

传统 DNS 协议本身没有提供验证 DNS 数据来源与完整性的加密机制。客户端往往需要依赖一个或多个递归解析器获得查询结果。例如，家庭计算机访问 *www.whitehouse.gov* 时，通常会向配置的递归 DNS 服务器提交请求，由它负责获取并返回结果。

如果递归解析器的缓存受到污染，客户端可能收到并非由权威区域正确发布的地址。DNSSEC（Domain Name System Security Extensions）通过数字签名和信任链为 DNS 数据提供来源认证及完整性验证。它不提供查询内容加密，也不能保证服务始终可用。

Windows Server 2008 R2 的 DNSSEC 能力仅支持对静态区域进行离线签名，不支持后续的 NSEC3、RSA/SHA-2 和在线动态区域签名工作流。Windows Server 2012 显著扩展了 DNSSEC 能力，包括在线签名、动态更新、自动密钥轮换和信任锚分发。当前 Microsoft DNS Server 的区域签名与验证文档适用于 Windows Server 2016、2019、2022 和 2025；因此，原书中的 Windows Server 2012 向导应作为历史操作示例，当前部署则应以受支持版本的文档为准。参见 [Microsoft：Sign DNS zones with DNSSEC](https://learn.microsoft.com/en-us/windows-server/networking/dns/sign-dnssec-zone)、[Validate DNSSEC responses](https://learn.microsoft.com/en-us/windows-server/networking/dns/validate-dnssec-responses) 和 [DNSSEC overview](https://learn.microsoft.com/en-us/windows-server/networking/dns/dnssec-overview)。

#### DNSSEC 的验证机制

DNSSEC 的验证依赖信任锚（Trust Anchor）及数字签名形成的信任链。公共 DNS 通常以根区域的可信密钥为起点；独立的内部 DNS 基础设施也可以配置自己的信任锚。区域中的资源记录集（RRset）由相应私钥签名，验证者利用 DNSKEY 等记录及父区域的 DS 记录建立信任链，从而检查数据是否由可信区域发布且未被篡改。

![DNSSEC 从根信任锚到目标资源记录的信任链](./image/diagrams/dnssec-chain-of-trust.svg)

*补充示意图：通过父区域签名的 DS 与子区域 DNSKEY 建立信任关系，再验证目标 RRset 的 RRSIG。图中 `.gov` 及下级区域仅表示验证层次，实际解析器可利用缓存和并行查询。*

DNSSEC 验证通常由递归解析器执行；客户端可以要求解析器返回经过验证的结果，但这不代表客户端本身一定会执行完整的密码学验证。原书讨论的 Windows 7 和 Windows Server 2008 R2 起的 Windows DNS 客户端能够识别 DNSSEC 相关响应，并可通过名称解析策略要求 DNS 服务器提供经过验证的答案。要获得可信结果，相关区域必须正确签名，验证解析器还必须能够从配置的信任锚建立有效信任链。对于 AD 集成 DNS 区域的签名和密钥管理，Windows Server 2012 提供了本书讨论的管理能力。

##### DNSSEC 资源记录

DNSSEC 使用若干专门的资源记录类型来保存公钥、数字签名、委派信任关系以及经过验证的否定响应信息，表 8-2 列出了这些记录。

表 8-2. DNSSEC 记录类型

| 记录类型 | 描述                                                         |
| ----------- | ------------------------------------------------------------ |
| RRSIG | 保存资源记录集（RRset）的数字签名，用于验证该 RRset 的来源和完整性。 |
| DNSKEY | 发布用于验证 DNSSEC 签名的公钥记录。Windows DNS 的区域签名工作流至少需要一个 KSK 和一个 ZSK。 |
| DS | 保存子区域 DNSKEY 的摘要，由父区域发布，用于建立从父区域到子区域的信任链。 |
| NSEC | 通过区域中名称的排序关系证明某个名称或记录类型不存在。 |
| NSEC3 | 使用经过哈希处理的名称提供经过身份验证的否定响应，降低直接枚举区域名称的便利性。 |
| NSEC3PARAM | 发布区域使用的 NSEC3 参数，例如哈希算法、迭代次数和盐值。 |

采用常见的密钥角色划分时，DNSKEY 记录集中包含密钥签名密钥（Key Signing Key，KSK）和区域签名密钥（Zone Signing Key，ZSK）的公钥。KSK 通常用于签署 DNSKEY RRset，ZSK 则用于签署区域中的其他 RRset。DNSSEC 还需要规划密钥轮换。Windows Server 2012 提供了自动密钥管理功能；当 KSK 轮换导致子区域 DNSKEY 摘要发生变化时，需要协调更新父区域中的 DS 记录。例如，`whitehouse.gov` 的管理员需要与 `.gov` 区域的管理员配合。DS（Delegation Signer）记录保存根据子区域 DNSKEY 计算出的摘要，用于验证从父区域到子区域的信任关系。

##### 查找过程

DNSSEC 验证不仅要检查目标 RRset 的签名，还必须确认用于验证它的 DNSKEY 属于正确的区域。以下仍以解析 `www.whitehouse.gov` 为例，说明从根信任锚向下建立信任链的逻辑过程。实际解析器可能并行发起查询，并利用缓存跳过已经验证过的步骤；下面是便于理解的验证顺序。

1. 递归解析器预先配置根区域的信任锚，通常以根区域的 KSK 公钥为信任起点。
2. 解析器从根区域取得 `.gov` 的 DS RRset，并使用根区域已验证的 DNSKEY 验证该 DS RRset 的 RRSIG。
3. 解析器取得 `.gov` 的 DNSKEY RRset，计算相应 DNSKEY 的摘要，并与根区域发布的 DS 记录比较。匹配后，才能把该 DNSKEY RRset 纳入信任链；随后使用已验证的密钥检查 `.gov` 的 DNSKEY RRset 签名。
4. 解析器从 `.gov` 区域取得 `whitehouse.gov` 的 DS RRset，并使用已验证的 `.gov` DNSKEY 验证其签名。
5. 解析器取得 `whitehouse.gov` 的 DNSKEY RRset，验证其中的 DNSKEY 与父区域 DS 摘要匹配，再验证该区域 DNSKEY RRset 的 RRSIG。
6. 最后，解析器使用已验证的 `whitehouse.gov` DNSKEY 检查 `www.whitehouse.gov` 对应 A 或 CNAME RRset 的 RRSIG。若响应包含 CNAME，别名 RRset 和最终目标名称对应的 RRset 都需要按照各自所属区域的 DNSSEC 信任链验证。

在常见的 KSK/ZSK 分工中，KSK 通常用于签署 DNSKEY RRset，ZSK 通常用于签署区域内其他 RRset；这是一种密钥管理角色划分，不代表 DNSKEY 公钥本身可以在尚未验证时作为信任依据。DNSSEC 使用公钥验证数字签名，而不是使用公钥“解密”RRSIG。验证者还会检查签名算法、签名覆盖的 RRset 内容、签名有效期以及否定响应证明。若 CNAME 指向的目标位于未签名区域，且父区域通过已验证的否定证明确认该委派没有 DS 记录，解析器会将该目标区域视为 insecure delegation，而不是已验证的 secure 区域；普通 DNS 查询仍可能返回数据，但不能声称整条 CNAME 链都通过了 DNSSEC 身份验证。若策略要求所有结果必须经过验证，则这类未签名目标不能满足该策略。

DS 记录由父区域发布，用于建立父区域与子区域之间的信任关系。子区域管理员需要将生成 DS 记录所需的信息提供给父区域管理员；公共 DNS 中，这通常通过域名注册商或注册局的管理流程完成。

#### DNSSEC 感知查询与客户端策略

若要查看 DNSSEC 相关响应数据，可以使用 Windows 8 和 Windows Server 2012 中引入的 `Resolve-DnsName` PowerShell cmdlet。例如：

```powershell
Resolve-DnsName www.whitehouse.gov -DnssecOk
```

`-DnssecOk` 会在查询中设置 DNSSEC OK（DO）位，请求 DNS 服务器返回可用的 DNSSEC 记录。**它只表示请求 DNSSEC 数据，并不等于强制执行 DNSSEC 验证，也不能单凭命令成功判断响应已通过验证。**如果查询经过递归解析器，是否完成验证取决于该解析器的 DNSSEC 验证配置。

在原书讨论的 Windows 客户端模型中，DNSSEC 的密码学验证主要由递归 DNS 服务器执行，客户端则通过名称解析策略表（Name Resolution Policy Table，NRPT）要求特定命名空间的查询必须得到已验证的响应。配置时，首先需要在客户端所使用的 DNS 服务器上启用 DNSSEC 验证；随后可以通过组策略配置 NRPT。

在组策略中，可通过“计算机配置\策略\Windows 设置\名称解析策略”打开 NRPT。图 8-2 展示了一条针对 `whitehouse.gov` 的规则，要求相关 DNS 响应必须通过 DNSSEC 验证。启用该要求后，DNSSEC 感知客户端会在查询中设置 DO 位，并要求递归 DNS 服务器在响应中设置 AD（Authenticated Data）位；若响应未通过验证或未提供经过验证的结果，客户端会拒绝该响应。可通过 `Get-DnsClientNrptPolicy -NameSpace whitehouse.gov` 检查规则的 `DnsSecValidationRequired` 属性。需要注意，Windows 的该验证要求主要针对递归、非权威 DNS 响应；客户端直接查询权威 DNS 服务器时，可以接受带有权威应答标志（`AA=1`）的响应，即使该区域没有 DNSSEC 签名。此时响应不一定带有 `AD=1`，也不代表该未签名区域已经通过 DNSSEC 密码学验证；它只是因为答案直接来自该区域的权威服务器而被客户端接受。NRPT 要求客户端验证，与 `Resolve-DnsName -DnssecOk` 请求 DNSSEC 附加记录，是两个不同的操作。

![Name Resolution Policy Table configuration with Group Policy](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663391.webp)

图 8-2. 使用组策略配置名称解析策略表

#### 为 Active Directory DNS 配置 DNSSEC

到目前为止，我们讨论 DNSSEC 都是在解析互联网名称的语境下进行的。虽然我们讨论的原理完全相同，但 Active Directory DNS 的实现方式略有不同。也就是说，我们将对动态区域进行签名，并将信任锚( Trust Anchor )部署到 Active Directory，而不是依赖前面描述的通过联系父名称服务器进行递归解析的过程。

区域签名前需要确认以下部署条件：DNS 服务器必须是要签名区域的主权威服务器；辅助服务器可以接收签名后的 DNSSEC 记录，但不能对辅助区域进行签名、查看或编辑 DNSSEC 属性。若区域为 AD 集成区域，执行签名的管理员还必须具有 Domain Admin 或等效权限。混合版本环境中，所有承载该区域的 DNS 服务器都必须支持所使用的签名算法和 DNSSEC 记录类型；否则，旧版服务器可能无法正确验证或提供签名数据。参见 [Microsoft：Sign DNS zones with DNSSEC](https://learn.microsoft.com/en-us/windows-server/networking/dns/sign-dnssec-zone)。

对于 AD 集成区域，私有签名密钥可以通过 AD DS 复制分发给承载该区域的主要 DNS 服务器；参与签名的服务器收到密钥后，会为自己的区域副本生成签名。为避免签名后的区域数据显著扩大 `ntds.dit`，AD 集成区域的签名副本保留在 DNS 服务内存中，而不是把整份签名区域作为普通目录对象写入 AD 数据库。文件支持的区域则会将签名后的区域写入磁盘。区域初次签名、重新签名及记录变更后的签名计算都会消耗 CPU 和内存，成本取决于区域规模、算法和密钥长度。若要通过 AD DS 复制分发私有密钥，必须使用 Microsoft Software Key Storage Provider；不能把需要本地硬件密钥存储的部署方式直接等同于 AD 自动密钥分发。

要开始 DNSSEC 签名过程，请右键单击要签名的区域，然后单击 DNSSEC→对区域进行签名。系统首先会询问你是要创建自定义签名参数、复制其他区域的签名参数，还是使用默认值。我们将创建自定义签名参数。

你需要选择一台承载该区域的主要权威 DNS 服务器作为该区域的密钥主控服务器（Key Master），如图 8-3 所示。Key Master 负责协调该区域的 DNSSEC 密钥生命周期，包括生成密钥、安排轮换和维护相关签名参数。它是区域级 DNSSEC 管理职责，不是 Active Directory 的 FSMO 角色。对于 AD 集成区域，应同时考虑私钥是否需要通过 AD DS 复制分发，以及哪些主要 DNS 服务器参与该区域的签名。

![Nominating the DNSSEC key master for the zone](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663392.webp)

图 8-3. 为该区域指定 DNSSEC 密钥主控服务器

接下来，系统会提示你生成密钥签名密钥（Key Signing Key，KSK），如图 8-4 所示。KSK 通常用于签署 DNSKEY RRset，从而保护区域公布的 DNSSEC 公钥。除非组织有明确的密码学或合规要求，否则可以先评估向导提供的默认参数。更长的密钥或计算成本更高的签名算法，通常会增加签名和验证时的 CPU 开销，并可能延长 DNS 服务启动或区域签名所需的时间。

图 8-4 中显示的参数如下：

- **加密算法( Cryptographic Algorithm )**

  这是用于生成 DNSSEC 签名的密码学算法，例如 RSA/SHA-256。它不只是选择哈希函数；算法还决定签名和验证所使用的密钥类型及运算方式。

- **密钥长度( Key Length )**

  这是密钥的位数。选择密钥长度时，需要在密码学强度、签名与验证运算成本、DNS 响应大小以及设备兼容性之间取得平衡。

- **密钥存储提供程序( Key Storage Provider )**

  这是用于保存和调用私钥的密钥存储提供程序（Key Storage Provider，KSP）。原书所述的 AD 集成 DNSSEC 工作流使用 Microsoft Software Key Storage Provider。对于独立区域及支持相应 CNG 提供程序的部署，也可以考虑使用硬件安全模块（Hardware Security Module，HSM）保护私钥。

- **DNSKEY RRSET 签名有效期( DNSKEY RRSET Signature Validity Period )**

  这是使用此密钥生成的签名有效的时长（以小时为单位）。

- **密钥滚动( Key Rollover )**

  密钥轮换（Key Rollover）用于按计划替换正在使用的密钥，以降低长期使用同一密钥所带来的风险。Windows Server 2012 可以根据配置自动执行密钥轮换。轮换 ZSK 通常不需要修改父区域；轮换 KSK 时，如果新的 DNSKEY 摘要发生变化，则必须协调更新父区域中的 DS 记录。

![Generating a new key signing key](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663393.webp)

图 8-4. 生成新的密钥签名密钥

接下来需要配置区域签名密钥（Zone Signing Key，ZSK），如图 8-5 所示。ZSK 用于签署区域中的普通资源记录集，并生成相应的 RRSIG。它与 KSK 的参数类型相似，但在传统的 KSK/ZSK 分工中，ZSK 通常采用更频繁的轮换策略。轮换 ZSK 时不需要修改父区域中的 DS 记录，因此其操作协调成本通常低于 KSK 轮换。密钥长度和轮换频率应结合签名算法、区域更新频率、性能和安全要求确定，不应只依据默认值作出决定。

![Creating a new zone signing key](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663394.webp)

图 8-5. 创建新的区域签名密钥

接下来，系统会提示你在 NSEC 和 NSEC3 之间进行选择，如图 8-6 所示。两者都用于提供经过 DNSSEC 验证的否定响应：当查询的名称或记录类型不存在时，服务器会返回相应的证明记录，而不是仅依赖一条未经验证的错误消息。NSEC 记录会公开区域中名称的排序关系，攻击者可能利用它枚举区域名称，这种行为通常称为 Zone Walking。NSEC3 使用经过哈希处理的名称来降低直接枚举的便利性，但并不能保证名称完全不可猜测；低熵名称仍可能遭受字典猜测。选择哪种方式应结合兼容性和安全要求。

![Next Secure record configuration](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663395.webp)

图 8-6. NSEC 记录配置

最后，需要决定是否将该区域的信任锚（Trust Anchor）发布到 Active Directory，如图 8-7 所示。启用信任锚分发后，相关 DNS 服务器可以通过 AD 复制获得该信任信息，并据此验证该区域的 DNSSEC 响应。当前 Windows Server 的签名向导还提供在密钥轮换时自动更新信任锚的选项；是否启用，应与组织的密钥轮换、解析器部署及父区域 DS 更新流程一并规划。发布前应确认客户端和递归解析器的验证策略，避免尚未准备好的系统因验证失败而拒绝解析结果。

> **警告**：除非您对所完成的配置以及环境中客户端和其他 DNS 服务器的配置有充分信心，否则在部署信任锚点之前，建议先在一组有限的 DNS 服务器和客户端上进行测试。

![Configuring trust anchor distribution](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663396.webp)

图 8-7. 配置信任锚点分发

向导会提供需要发布到父区域中的 DS 记录数据。如果你不管理父区域，而该区域属于公共 DNS 命名空间，就需要将 DS 数据提交给父区域的管理员；在常见的公共域名部署中，这通常通过域名注册商或注册局提供的管理流程完成。只有当父区域发布了正确的 DS 记录后，外部验证者才能沿着父子区域之间的信任链验证该区域。

最后，向导将在区域首次签名时提供一个进度屏幕。向导完成后，刷新控制台，您将看到类似图 8-8 所示的新记录。DNS 控制台还会在左侧树中该区域上叠加一个锁图标，以指示该区域已签名。

![Signed DNS zone contents](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663397.webp)

图 8-8. 已签名的 DNS 区域内容

如果您想更改该区域 DNSSEC 配置的任何属性，可以通过右键单击该区域并选择 DNSSEC→属性来访问这些安全属性。当您准备好发布信任锚点时，可以勾选“为此区域启用信任锚点分发”，如图 8-9 所示。

![DNSSEC zone properties](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663398.webp)

图 8-9. DNSSEC 区域属性

参考：[RFC 4033](https://www.rfc-editor.org/rfc/rfc4033.html)、[RFC 4034](https://www.rfc-editor.org/rfc/rfc4034.html)、[RFC 5155](https://www.rfc-editor.org/rfc/rfc5155.html)、[Microsoft：DNSSEC in Windows](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn593679%28v%3Dws.11%29)、[DNSSEC Requirements](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn593657%28v%3Dws.11%29)、[DNS Servers](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn593674%28v%3Dws.11%29)。

### 8.3 域控制器定位器

客户端必须找到能够为其提供身份验证等服务的域控制器（DC）。Active Directory 使用域控制器定位器（DC Locator），结合 DNS 服务记录、站点信息和 LDAP Ping，发现并选择符合请求条件的 DC。DC Locator 的主要 API 是 `DsGetDcName`，由客户端本机的 Netlogon 服务实现。

典型的 DNS 型定位过程如下：

1. 应用程序调用 `DsGetDcName`，提供要查找的域、所需服务能力以及可能的站点约束。Netlogon 会先检查缓存；若缓存中的 DC 仍满足请求条件，可以直接返回已有结果。
2. 缓存未命中或需要重新发现时，Netlogon 查询 DNS SRV 记录，并解析记录目标的 A 或 AAAA 地址。查询可能是域级记录，也可能是带有客户端站点名称的站点专用记录。
3. Netlogon 向一个或多个候选 DC 发送基于 UDP 的 LDAP Ping（通常使用 UDP 389）。候选 DC 通过 RootDSE 的 `netlogon` 属性返回其可用状态、服务能力及站点信息。
4. Netlogon 根据响应判断候选 DC 是否满足请求，例如是否为可写 DC、KDC 或 GC。通常会采用首个满足条件且成功响应的候选，并缓存其信息，以便后续请求保持一致的目录视图。
5. DC 会根据 LDAP Ping 的来源地址和 AD 子网映射计算客户端所属站点，并在响应中返回 `ClientSiteName`。如果客户端发现当前候选并非最优站点，它可以再次查询该站点的专用 SRV 记录。请求和服务器版本满足条件时，响应还可以提供 `NextClosestSiteName`。如果本地站点没有合适的 DC，定位器可扩大搜索范围，使用其他站点或域级记录。
6. 找到候选 DC 只表示发现阶段成功。之后客户端仍需建立 LDAP 通信，并根据具体操作执行 Kerberos 身份验证、Netlogon 安全通道验证或其他安全检查。

因此，DNS 记录只公布候选服务位置，不保证目标服务器当前可用；LDAP Ping 用于探测候选 DC 是否在线并符合请求条件；用户登录、计算机加入域和建立安全通道则属于后续独立步骤。不要把这三个阶段混为一谈。

如果客户端从站点 A 移动到站点 B，而 Netlogon 仍缓存着站点 A 的 DC，它可能在缓存失效或重新定位时先联系旧站点的 DC。该 DC 可根据客户端来源 IP 和子网映射返回新的 `ClientSiteName`，客户端随后重新查询站点 B 的专用 SRV 记录。若所选 DC 不在最优站点，Windows 客户端可能暂时缓存该结果；Microsoft 文档指出，非最优 DC 的缓存会在约 15 分钟后被刷新，客户端再尝试定位本地站点的 DC。若站点子网映射不完整，DC 可能无法正确计算客户端站点，导致客户端继续使用较远站点的 DC。

> **Windows Server 2025 补充：NetBIOS 定位默认阻止及域名映射**
>
> 从 Windows Server 2025 开始，DC Locator 默认启用 Netlogon 策略 `BlockNetBIOSDiscovery`，阻止使用 WINS 或 mailslot 进行 NetBIOS 型 DC 发现。策略路径为“计算机配置 > 管理模板 > 系统 > Net Logon > DC Locator DNS Records > Block NetBIOS-based discovery for domain controller location”。默认值为 `TRUE`，Microsoft 建议保持该值。客户端仍可以把短 NetBIOS 域名映射为 DNS 域名，再执行 DNS 型定位；映射顺序依次考虑先前缓存、当前林中的域、受信任林或外部信任的顶级名称（TLN）、Windows Server 2025 新增的管理员自定义映射及受信任林域名映射，最后考虑客户端登录会话。只有这些来源都无法映射时，才会进入 NetBIOS 型发现的回退判断：当 `BlockNetBIOSDiscovery=TRUE`（默认值）时，NetBIOS 回退被阻止；只有将策略设为 `FALSE`，并满足相应 WINS 或 mailslot 条件时，定位器才可能继续使用 NetBIOS 型发现。该策略控制的是 DNS 名称映射失败后的发现回退，不会改变前面的 DNS 名称映射过程。若要使用 mailslot 发现，还必须单独启用 SMB 的 `EnableMailslots` 设置。
>
> Windows Server 2025 还允许在林级别配置 DNS 域名与 NetBIOS 域名的自定义映射。映射存储在配置命名上下文中的 `serviceConnectionPoint` 对象 `CN=DCLocatorDomainNameMappings,CN=Windows NT,CN=Services,CN=Configuration,<ConfigurationNC DN>`，由 `msDS-Setting` 属性保存，值的形式为 `contoso.com:fabrikam`。客户端 Netlogon 大约每 12 小时下载并缓存这些映射。只有当现有林域名、信任关系和登录会话映射都无法满足应用需求时，才应考虑配置自定义映射；它解决的是短域名到 DNS 域名的映射问题，不会重新启用被阻止的 NetBIOS 发现。参见 [Microsoft：DC Locator](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator)。

#### 补充原理：DNS 候选发现与 LDAP Ping

Windows 应用需要定位 DC 时，可以通过 `DsGetDcName` 等接口请求本机 Netlogon 服务选择合适的服务器。请求可以包含域名、站点和所需服务能力，例如需要可写 DC、KDC 或 GC。Netlogon 先检查缓存；只有在需要重新发现时，才按请求条件查询 DNS SRV 记录并探测候选服务器。

LDAP Ping 不是 ICMP Echo，也不是建立 TCP LDAP 连接后执行带身份验证的目录查询。它是一个特定的 LDAP RootDSE 搜索：客户端请求服务器返回 `netlogon` 属性，服务器据此构造 Netlogon 响应。该探测通常通过 UDP 389 传输，主要用于判断 DC 是否可用以及是否满足定位条件。

![DC Locator 的发现、探测与认证边界](./image/diagrams/ad-dc-locator-discovery.svg)

*补充示意图：典型 DNS 型定位过程。图中将缓存检查、DNS 候选发现、LDAP Ping 与后续身份验证分开；实际查询名称、重试、站点回退及缓存选择会随请求和 Windows 版本变化。*

LDAP Ping 请求筛选器可以包含域 DNS 名称、客户端 NetBIOS 名称、客户端 FQDN、账户名、账户控制标志、域 SID、域 GUID 和协议版本等信息。服务器返回的 `NETLOGON_SAM_LOGON_RESPONSE_EX` 结构包含多个字段；下表只列出与 DC 定位、能力判断和站点选择最相关的字段：

| 字段 | 在定位过程中的含义 |
| --- | --- |
| `Opcode` | 响应类型，例如正常定位响应、暂停响应或用户未知响应。 |
| `Flags` | `DS_FLAG` 能力与角色位，例如 LDAP、KDC、GC、PDC 仿真器、可写 DC，以及 `DS_CLOSEST_FLAG` 所表示的“DC 与客户端位于同一站点”提示；如果请求的 NC 是应用程序 NC，还会设置 `DS_NDNC_FLAG`。具体站点名称由独立字段提供。 |

| `DomainGuid` | 请求所指定命名上下文（NC）的 GUID；普通域 DC 定位通常对应域 NC，不是 DC 计算机账户 GUID。 |
| `DnsDomainName` / `DnsForestName` | 分别表示响应对应的 NC DNS 名称和林 DNS 名称；普通域定位时，`DnsDomainName` 通常就是域 DNS 名称。 |
| `DnsHostName` | 候选 DC 公布的 DNS 主机名。 |
| `NetbiosDomainName` / `NetbiosComputerName` | NC 的 NetBIOS 名称，以及 DC 的 NetBIOS 计算机名称。 |
| `DcSiteName` | DC 所属站点。 |
| `ClientSiteName` | DC 根据客户端来源 IP 地址和 AD 子网映射计算出的客户端站点。 |
| `NextClosestSiteName` | 客户端设置 `NETLOGON_NT_VERSION_WITH_CLOSEST_SITE`，并且响应 DC 的 DC Functional Level 不低于 `DS_BEHAVIOR_WIN2008` 时，响应包含按站点链接成本计算的下一个最近站点名称。该条件针对响应 DC 的协议功能级别，不能直接用域功能级别（DFL）代替。 |
| `DcSockAddrSize` / `DcSockAddr` | 仅当客户端在请求中设置 `NETLOGON_NT_VERSION_5EX_WITH_IP` 时出现；字段包含 DC 的 IPv4 地址及地址长度。 |

**协议边界：**上表描述的是 CLDAP LDAP Ping 的 `NETLOGON_SAM_LOGON_RESPONSE_EX`。Mailslot Ping 也可能使用同名的扩展响应结构，但 `DomainGuid`、`DnsDomainName` 和 `NetbiosDomainName` 按域级语义填充；LDAP Ping 则按请求中的 NC 填充这些字段。分析抓包时，必须先确认响应来自哪一种 Ping，不能仅凭结构名称推断字段含义。参见 [MS-ADTS：NETLOGON_SAM_LOGON_RESPONSE_EX](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8401a33f-34a8-40ca-bf03-c3484b66265f)。

`Flags` 反映服务器公布的能力与角色；`DcSiteName` 和 `ClientSiteName` 则分别表示服务器站点与客户端站点，不能把站点信息误认为能力标志的一部分。服务器通常根据 LDAP Ping 的网络来源地址计算客户端站点；若无法从套接字地址判断，协议还允许在特定请求条件下使用客户端 FQDN 或 NetBIOS 名称辅助确定位置。

例如，请求可写 DC 时，应关注响应中的可写能力标志，而不是只要 DNS 找到一台注册了 LDAP 服务的服务器就返回成功。GC 能力也涉及服务器是否已经准备好提供该服务。定位器使用响应中的站点信息评估是否需要寻找更合适的候选，并可缓存符合条件的结果。

这些字段用于发现与选择服务器，并不是经过独立认证的域身份凭据。这里的 `NETLOGON_SAM_LOGON_RESPONSE_EX` 按请求中的 NC 填充 `DomainGuid`、`DnsDomainName` 和 `NetbiosDomainName`；应用程序 NC 还可通过 `DS_NDNC_FLAG` 标识。DomainGuid 一致也不能代替后续认证；UDP LDAP Ping 响应本身不建立安全通道，不证明机器账户凭据有效，也不代表用户已经取得 TGT。后续 LDAP、Kerberos、Netlogon RPC 等操作仍需执行各自的身份验证及安全检查。

从运维角度看，能解析域名但找不到 DC、能收到 LDAP Ping 但无法建立安全通道、能建立安全通道但用户无法取得 Kerberos 票据，是不同层面的故障。排查应根据失败发生在哪个阶段，分别检查 DNS、站点与子网、网络可达性、机器凭据及认证服务。

参考：[Microsoft：DC Locator](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator)、[MS-ADTS：LDAP Ping](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/895a7744-aff3-4f64-bcfa-f8c05915d2e9)、[MS-ADTS：NETLOGON_SAM_LOGON_RESPONSE_EX](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8401a33f-34a8-40ca-bf03-c3484b66265f)、[MS-ADTS：DS_FLAG Options Bits](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f55d3f53-351d-4407-940e-f53eb6154af0)、[Domain Controller Response to an LDAP Ping](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/3d71aefb-787e-4d14-9a8a-a70def9e1f6c)。

### 8.4 Active Directory 使用的资源记录

域控制器提升完成后，系统会在 *%SystemRoot%\System32\Config\netlogon.dns* 中生成一个文件，列出该 DC 为支持 Active Directory 服务所需注册的 DNS 资源记录。

下面以 *mycorp.com* 域中名为 *moose.mycorp.com*、IP 地址为 10.1.1.1 的域控制器为例，展示该文件的典型内容。为便于说明，我们按用途重新排列了记录（较长的记录可能换行显示）：

```
mycorp.com. 600 IN A 10.1.1.1
ec4caf62-31b2-4773-bcce-7b1e31c04d25._msdcs.mycorp.com. 600 IN CNAME moose.mycorp.com.
gc._msdcs.mycorp.com. 600 IN A 10.1.1.1
_gc._tcp.mycorp.com. 600 IN SRV 0 100 3268 moose.mycorp.com.
_gc._tcp.Default-First-Site-Name._sites.mycorp.com. 600 IN SRV 0 100 3268 moose.mycorp.com.
_ldap._tcp.gc._msdcs.mycorp.com. 600 IN SRV 0 100 3268 moose.mycorp.com.
_ldap._tcp.Default-First-Site-Name._sites.gc._msdcs.mycorp.com. 600 IN SRV 0 100 3268 moose.mycorp.com.
_kerberos._tcp.dc._msdcs.mycorp.com. 600 IN SRV 0 100 88 moose.mycorp.com.
_kerberos._tcp.Default-First-Site-Name._sites.dc._msdcs.mycorp.com. 600 IN SRV 0 100 88 moose.mycorp.com.
_kerberos._tcp.mycorp.com. 600 IN SRV 0 100 88 moose.mycorp.com.
_kerberos._tcp.Default-First-Site-Name._sites.mycorp.com. 600 IN SRV 0 100 88 moose.mycorp.com.
_kerberos._udp.mycorp.com. 600 IN SRV 0 100 88 moose.mycorp.com.
_kpasswd._tcp.mycorp.com. 600 IN SRV 0 100 464 moose.mycorp.com.
_kpasswd._udp.mycorp.com. 600 IN SRV 0 100 464 moose.mycorp.com.
_ldap._tcp.mycorp.com. 600 IN SRV 0 100 389 moose.mycorp.com.
_ldap._tcp.Default-First-Site-Name._sites.mycorp.com. 600 IN SRV 0 100 389 moose.mycorp.com.
_ldap._tcp.pdc._msdcs.mycorp.com. 600 IN SRV 0 100 389 moose.mycorp.com.
_ldap._tcp.97526bc9-adf7-4ec8-a096-0dbb34a17052.domains._msdcs.mycorp.com. 600 IN SRV 0 100 389 moose.mycorp.com.
_ldap._tcp.dc._msdcs.mycorp.com. 600 IN SRV 0 100 389 moose.mycorp.com.
_ldap._tcp.Default-First-Site-Name._sites.dc._msdcs.mycorp.com. 600 IN SRV 0 100 389 moose.mycorp.com.
```

尽管看起来可能很复杂,但其实不然。让我们逐一解析这些记录的实际含义,为便于理解,将记录分成几个部分。首先,第一条记录用于域本身:

```
mycorp.com. 600 IN A 10.1.1.1
```

在默认 Netlogon 注册配置下，DC 会尝试发布指向自身地址的域级 A 记录。该记录主要用于兼容不支持 SRV 查询的旧式 LDAP 实现；Windows DC Locator 并不依赖它来枚举全部 DC。域级 A 记录不是完整的 DC 清单，也不包含服务能力信息。是否注册域级 A 记录受 Netlogon 的 DNS A 记录注册设置影响，具体记录取决于注册策略及环境。

接下来是以下记录:

```
ec4caf62-31b2-4773-bcce-7b1e31c04d25._msdcs.mycorp.com. 600 IN CNAME
 moose.mycorp.com.
```

这是位于 _msdcs 林级 DNS 命名空间中的 CNAME 记录，名称包含该 DC 的 DSA GUID，目标为 DC 的 DNS 主机名。目录复制等操作可借助它定位已知 DSA 对象所对应的服务器，再解析目标主机的地址。DSA GUID 来源于 NTDS Settings 对象的 objectGUID，与 Invocation ID、域对象 GUID 和计算机账户的 GUID 不同。

> **注意**：CNAME（Canonical Name，规范名称）记录用于将别名映射到另一个 DNS 名称。CNAME 目标可以是 A/AAAA 记录，也可以是另一个 CNAME；但按照 DNS 规范，拥有 CNAME 的同一名称通常不能再同时配置其他类型的资源记录。

例如，Web 服务器可以通过 `www.mycorp.com` 访问，同时也提供 FTP 服务。可以为 `www.mycorp.com` 创建 A 记录，再为 `ftp.mycorp.com` 创建指向 `www.mycorp.com` 的 CNAME。这样，服务器地址变化时，只需更新目标名称对应的地址记录。

这样做的好处是，如果服务器的 IP 地址发生变化，您只需在一个位置进行更新。

接下来，我们有以下 A 记录：

```
gc._msdcs.mycorp.com. 600 IN A 10.1.1.1
```

这类记录用于公布 GC 服务的地址。通过查询 `gc._msdcs.mycorp.com`，可以获得 DNS 中已公布的 GC 地址；DNS 记录可能过期、缺失或受注册配置影响，因此查询结果不是林内所有 GC 的权威清单，也不能证明这些 GC 已准备好提供服务。注意，Netlogon 的 `RegisterDnsARecords` 设置会影响域级 A 记录和 GC A 记录的注册；若关闭该项，必须确保所需的 `gc._msdcs.<ForestName>` 地址记录仍被正确维护。

其余的资源记录( Resource Record )均为 SRV 记录( Service Record ,SRV)类型。SRV 记录由 RFC 2782 定义，允许客户端发现提供特定服务的一台或多台服务器。记录中的 Priority 用于选择优先级较高的目标（数值较小者优先）；Weight 用于在相同 Priority 的目标之间分配选择概率；Port 指定服务端口；Target 则指定目标主机名。参见 [RFC 2782](https://datatracker.ietf.org/doc/html/rfc2782)。

> **注意**：不要假设修改 AD 自动注册的 SRV 记录端口，就能重新配置 Windows DC Locator 或 Netlogon 使用的服务端口。相关 Windows 服务通常依赖固定的协议端口和实现约定；SRV 记录中的 Port 字段不应被当作任意更改服务端口的通用机制。

接下来展示一些更多全局编录特定的记录：

```
_gc._tcp.mycorp.com. 600 IN SRV 0 100 3268 moose.mycorp.com.
_gc._tcp.Default-First-Site-Name._sites.mycorp.com. 600 IN SRV 0 100 3268 moose.
mycorp.com.
_ldap._tcp.gc._msdcs.mycorp.com. 600 IN SRV 0 100 3268 moose.mycorp.com.
_ldap._tcp.Default-First-Site-Name._sites.gc._msdcs.mycorp.com. 600 IN SRV 0 100
3268
moose.mycorp.com.
```

关于 SRV 记录，有一点值得注意，即第七个字段，它指定了用于联系该主机上服务的端口。在上述所有情形中，使用的都是 3268，这对应于全局编录端口。你可能也注意到了包含 *Default-First-Site-Name* 的条目。每个全局编录服务器都会注册特定于站点的记录，以便客户端根据其站点成员身份找到最优的全局编录。更多信息，请参阅即将出现的侧边栏 站点覆盖。

接下来的几个 SRV 记录用于 Kerberos 身份验证（端口 88）以及 *kpasswd* 进程（端口 464），该进程允许用户通过 Kerberos 更改密码：

```
_kerberos._tcp.dc._msdcs.mycorp.com. 600 IN SRV 0 100 88 moose.mycorp.com.
_kerberos._tcp.Default-First-Site-Name._sites.dc._msdcs.mycorp.com. 600 IN SRV 0
100
88 moose.mycorp.com.
_kerberos._tcp.mycorp.com. 600 IN SRV 0 100 88 moose.mycorp.com.
_kerberos._tcp.Default-First-Site-Name._sites.mycorp.com. 600 IN SRV 0 100 88
moose.
mycorp.com.
_kerberos._udp.mycorp.com. 600 IN SRV 0 100 88 moose.mycorp.com.
_kpasswd._tcp.mycorp.com. 600 IN SRV 0 100 464 moose.mycorp.com.
_kpasswd._udp.mycorp.com. 600 IN SRV 0 100 464 moose.mycorp.com.
```

站点覆盖

你可以在 Active Directory 站点拓扑中创建不包含域控制器的站点。若该站点没有可提供相应服务的同域 DC 或全局编录（Global Catalog，GC），可写域控制器会根据站点链接成本和拓扑信息，为该站点注册站点专用的 DC Locator SRV 记录。这种机制称为*自动站点覆盖（Automatic Site Coverage）*。自动站点覆盖只影响客户端用于发现服务端点的 DNS 记录，不会把 DC 对象移动到其他站点，也不会改变该 DC 实际参与复制的站点。

当某台可写 DC 覆盖其他站点时，它会注册相应的站点专用 SRV 记录，将自身公布为可供该站点客户端使用的服务候选。只读域控制器（RODC）默认只为自身所在站点注册站点专用记录，不会像可写 DC 那样自动覆盖其他站点。要查看特定 DC 当前覆盖的站点列表，可以运行以下 *nltest* 命令，将 *`dc01`* 替换为目标 DC 的名称：

```
c:\> nltest /dsgetsitecov /server:dc01
```

管理员可以根据实际资源定位需求调整覆盖行为。Netlogon 的 `AutoSiteCoverage` 可用于启用或禁用自动站点覆盖；`SiteCoverage` 可为指定可写 DC 显式列出需要覆盖的站点；`GcSiteCoverage` 用于控制 GC 的站点覆盖范围；`NdncSiteCoverage` 则用于控制应用程序目录分区（NDNC）相关记录的站点覆盖范围。它们分别影响不同的 DC Locator、GC 或应用程序分区记录，不能视为同一个开关。这些设置位于 `HKLM\SYSTEM\CurrentControlSet\Services\Netlogon\Parameters`，也可通过相应 Netlogon 组策略管理。手动配置前，应确认目标站点与该 DC 之间的网络可达性、服务角色和故障切换路径。第 14 章将进一步讨论站点、子网和复制拓扑的规划。

被覆盖站点的 DC Locator 记录可能包括 LDAP、Kerberos 等服务记录；GC 的站点专用记录则取决于该 DC 是否承担 GC 角色及相应的覆盖设置。

其余 SRV 记录用于表示特定域和站点的域控制器：

```
_ldap._tcp.mycorp.com. 600 IN SRV 0 100 389 moose.mycorp.com.
_ldap._tcp.Default-First-Site-Name._sites.mycorp.com. 600 IN SRV 0 100 389 moose.
mycorp.com.
_ldap._tcp.pdc._msdcs.mycorp.com. 600 IN SRV 0 100 389 moose.mycorp.com.
_ldap._tcp.97526bc9-adf7-4ec8-a096-0dbb34a17052.domains._msdcs.mycorp.com. 600 IN
SRV
0 100 389 moose.mycorp.com.
_ldap._tcp.dc._msdcs.mycorp.com. 600 IN SRV 0 100 389 moose.mycorp.com.
_ldap._tcp.Default-First-Site-Name._sites.dc._msdcs.mycorp.com. 600 IN SRV 0 100 
389 moose.mycorp.com.
```

需要注意的一条记录是 *_ldap._tcp.pdc._msdcs.mycorp.com*。该条目由充当域 PDC 仿真器的域控制器注册。DNS 中不会注册其他 FSMO 角色。

通过这些记录可以发现 AD 环境公布的服务候选位置。下列信息表示 DNS 注册结果，而不是从目录中读取的完整角色清单；是否满足请求条件仍需进一步确认：

- 林( Forest )或特定站点( Site )中的全部全局编录服务器( Global Catalog Server )
- 域( Domain )或特定站点中的全部 Kerberos 服务器
- 域或特定站点中的全部域控制器( Domain Controller ,DC)
- 域中的 PDC 仿真器( PDC Emulator )

#### 补充原理：服务记录、地址记录与目录复制

以下使用保留的示例域 example.test，说明 DNS 记录的不同用途。名称及地址只是教学示例，并非真实查询结果。

| 查询名称或记录类型 | 用途 |
| --- | --- |
| _ldap._tcp.dc._msdcs.example.test（SRV） | 公布域 DC 的 LDAP 服务候选 |
| _ldap._tcp.Branch._sites.dc._msdcs.example.test（SRV） | 公布为 Branch 站点提供服务的 DC 候选 |
| _kerberos._tcp.example.test（SRV） | 公布 Kerberos 服务候选 |
| _ldap._tcp.pdc._msdcs.example.test（SRV） | 公布域 PDC 仿真器 |
| _ldap._tcp.gc._msdcs.example.test（SRV） | 在示例林根名称下公布 GC 的 LDAP 服务候选 |
| DSA GUID 对应的 _msdcs CNAME | 将目录服务代理标识映射到 DC 主机名 |
| dc01.example.test 的 A / AAAA | 提供目标主机的网络地址 |

假设 SRV 查询返回 dc01.example.test，客户端还需要获得该主机的地址，才能发送实际请求。DNS 名称空间、域的目录命名上下文、Kerberos Realm 与 SPN 各有自身语义：常见环境中它们采用相似名称，但不能据此认为所有字段可以互相替代。

在 AD 集成 DNS 中，还需要分开理解 DNS 缓存与 AD 复制。一个 DNS 客户端可能缓存了仍处于 TTL 有效期内的旧记录；另一台权威 DNS 服务器可能因应用分区复制尚未完成而暂时保存旧值；本机 Netlogon 又可能缓存此前选定的 DC。三者的更新时间和失效条件不同。清除某一种缓存不会自动修复其他层面的状态。

安全动态更新用于验证更新请求并检查区域或记录的授权条件；DNSSEC 关注 DNS 响应数据的真实性与完整性；Kerberos 或其他适用认证机制验证应用交互中的安全主体。三者承担不同任务，不应将成功更新一条 SRV 记录视为获得域控制器身份。

参考：[RFC 2782](https://datatracker.ietf.org/doc/html/rfc2782)、[Microsoft：Dynamic DNS Update](https://learn.microsoft.com/en-us/windows-server/networking/dns/dynamic-update)、[AD 集成 DNS 自定义应用分区](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/create-apply-custom-application-directory-partition)。

#### 控制 Netlogon DNS 记录注册

有时，您可能不希望域控制器( Domain Controller ,DC)或全局编录( Global Catalog ,GC)将其部分或全部记录发布到它们所在的站点( Site )之外，或者可能希望它们完全不发布任何记录。例如，您可能有一些域控制器专用于在域控制器所在站点中运行的应用程序（如 Microsoft Exchange），或者有分支机构的域控制器，或者有专用于仅为备份复制 Active Directory 的域控制器。

您有两个选项可用于配置 SRV 记录注册行为：

- 使用 `DnsAvoidRegisterRecords` 选择性抑制 Netlogon 注册的 DC Locator DNS 记录。手动注册表设置位于 `HKLM\SYSTEM\CurrentControlSet\Services\Netlogon\Parameters`，类型为 `REG_MULTI_SZ`，各助记符分别占一行；常见值包括 `LdapIpAddress`、`Ldap`、`LdapAtSite`、`DcByGuid`、`Dc`、`DcAtSite`、`Pdc`、`Kdc`、`KdcAtSite`、`Rfc1510Kdc`、`Rfc1510KdcAtSite`、`Rfc1510UdpKdc`、`Rfc1510Kpwd`、`Rfc1510UdpKpwd`、`Gc`、`GcAtSite`、`GcIpAddress`、`GenericGc`、`GenericGcAtSite` 和 `DsaCname`。这些助记符对应不同类型的 A、SRV 或 CNAME 记录，不应直接填写完整 DNS 名称。
- 使用应用于域控制器的 Netlogon 组策略“DC locator DNS records not registered by the DCs”，配置相同的记录抑制列表。策略路径位于“计算机配置 > 管理模板 > 系统 > Net Logon > DC Locator DNS Records”；策略值写入 `HKLM\SOFTWARE\Policies\Microsoft\Netlogon\Parameters`，类型为 `REG_SZ`，使用空格分隔助记符。策略配置优先于本地实现特定的注册表设置。参见 [Microsoft：Optimize DC Location and Global Catalog Location](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/optimize-dc-location-global)。

> **注意**：`DnsAvoidRegisterRecords` 用于选择性控制 DC Locator 记录；`UseDynamicDns=0` 则会关闭 Netlogon 的全部动态 DNS 注册，范围更广，之后必须人工或通过脚本维护 `netlogon.dns` 中列出的记录。`RegisterDnsARecords` 另外控制域级 A 记录及 GC A 记录的注册。不要把这三个设置当成同一个开关。

无论选择注册表还是组策略，二者都通过同一个助记符列表指定 Netlogon 不应注册的记录；未列出的记录仍按默认注册规则处理。修改前应保存原始配置，并在变更后核对 `netlogon.dns`、DNS 区域中的实际记录及 DC Locator 查询结果。

### 8.5 委派选项

既然我们已经介绍了 Active Directory 使用 DNS 的用途，现在来回顾一些用于设置谁对 Active Directory 相关区域具有权威性的选项。最终，决定归结为是希望现有 DNS 服务器还是其他服务器（如域控制器( Domain Controller ,DC)）对这些区域具有权威性。有许多因素会影响此决定，包括：

- AD 团队与 DNS 团队之间的管理职责边界及权限协调
- 区域的初始设置和配置
- 区域的支持和维护
- 与现有管理软件和做法的集成问题

我们将结合委派 AD 区域来逐一探讨这些因素。这些选项确实存在其他细微变化，但我们只讨论基本情形。

#### 不委派 AD DNS 区域

任何注重成本的组织的第一反应，都应是确定其现有域名系统( Domain Name System ,DNS)服务器能否作为活动目录( Active Directory ,AD)区域的权威服务器。如果现有 DNS 实现不支持安全动态更新（Secure Dynamic Update），就可能需要手动维护域控制器（Domain Controller，DC）所需的资源记录（Resource Record）。乍看之下，这似乎只是添加几条记录，但随着 DC 数量、站点和记录类型增加，维护工作会迅速变得复杂。

##### 政治因素

如果使用现有 DNS 服务器承载 AD DNS 区域，Active Directory 管理员可能无法获得与自行管理区域时相同的控制权。这种职责分离（Separation of Duties）有助于维持组织既有的 DNS 管理模式，但如果 AD 团队无法及时协调记录变更，也可能影响 DC Locator、复制和身份验证等依赖 DNS 的服务。

##### 初始设置和配置

AD 资源记录的初始填充可能相当繁琐，具体取决于现有 DNS 平台和记录管理流程。域控制器会通过动态 DNS（Dynamic DNS，DDNS）注册和更新其资源记录。出于安全考虑，组织通常不允许任意客户端更新 DNS 区域，因此必须在现有 DNS 服务器上配置受控的更新权限，确保授权 DC 能够注册所需记录，同时阻止未授权客户端修改区域数据。

非 Windows DNS 实现的能力并不完全相同：部分产品支持基于 Kerberos 的 GSS-TSIG 安全动态更新，另一些产品则只提供基于源 IP 地址的更新限制。不能仅根据 DNS 服务器是否运行 Windows 来判断其是否支持安全动态更新，应核对具体产品、版本和配置。若采用源 IP 地址限制，DNS 管理员应将更新范围限制在指定区域，并只允许受管理的 DC 地址发起更新。不过，基于 IP 地址的限制不等同于 Kerberos 身份验证和基于 ACL 的安全动态更新；还应评估伪造源地址、网络分段和地址变更等风险。添加新 DC 或更改 DC 的 IP 地址时，也必须及时更新允许列表和相关 DNS 配置。

##### 支持与维护

假定现有域名系统( Domain Name System ,DNS )服务器运行稳定且支持良好(多数组织的情况通常如此),那么对于域控制器( Domain Controller ,DC),或尝试通过 DNS 定位 DC 的其他客户端而言,名称解析不应成为问题。

如前所述，DC 资源记录的日常维护可能是个问题。每次在林中提升新 DC 时，都需要确保它获准通过动态 DNS（DDNS）注册所需记录。Netlogon 默认会在计算机启动、Netlogon 服务重启时注册 DC Locator 记录，并定期重新注册（默认约每小时一次）；DNS Client 服务还会负责主机 A/PTR 等记录的注册。拓扑变化、站点调整或 DC IP 地址变更，也可能要求更新相应记录。因此，若现有 DNS 平台不支持受控动态更新，就必须建立可持续的自动化维护流程，而不能依靠偶尔手动补录。

还有一种选择:定期以编程方式从每台域控制器检索 *netlogon.dns* 文件,并通过脚本执行 DDNS 更新。在大型环境中,手动方案很可能无法扩展,此时就需要考虑 DDNS 或编程方案。

##### 集成问题

1999 年 Windows 2000 Active Directory 首次发布时,这一问题比现在更严重,但旧版本的 DNS 服务器或管理软件可能不支持 SRV 记录,也不支持区域名或记录名中的下划线(例如 *_msdcs.mycorp.com*)。这种情况下,应优先将 DNS 服务器平台升级到最新版本。

图 8-10 展示了在 AD DNS 区域未委派时,客户端请求过程是多么直接。客户端始终指向它们一直使用的那些 DNS 服务器。

![Active Directory and DNS](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663399.webp)

图 8-10. Active Directory 与 DNS

#### 委派 AD DNS 区域

乍看之下，在现有 DNS 基础设施中支持 AD DNS 区域似乎相当简单，但具体难度可能因环境而异。也许最直接的做法，就是将 Active Directory 将要使用的 DNS 命名空间委派给域控制器( Domain Controller ,DC)，并让它们托管 DNS 区域。如果使用 AD 集成的 DNS 区域，维护工作会变得更加轻松。通过提升域控制器完成区域的初始创建后，记录将存储在 Active Directory 中，并通过复制分发到其他域控制器。

##### 政治因素

组织通常设有集中式 DNS 团队，负责管理和支持名称解析。如果将 AD DNS 区域委派给 DC，部分区域的权威数据和动态更新将由 AD DNS 基础设施承载，可能改变现有 DNS 团队的管理范围。部署前应明确区域所有权、变更流程、故障响应和权限边界。AD 集成 DNS 区域支持通过 ACL 将特定记录或容器的管理权限委派给其他管理员，因此不必将所有 DNS 管理职责都交给域管理员。

##### 初始设置和配置

委派 AD DNS 区域的初始设置很简单。父区域( parent zone )上需要存在名称服务器( Name Server ,NS )记录以及任何必要的粘连记录( glue record )——例如，指向你要委派到的服务器的 A 记录——并指向将成为这些区域权威服务器的服务器。其余配置必须在将要支持 AD DNS 区域的服务器上完成。如果这些服务器是一台或多台运行 Active Directory 集成 DNS 的域控制器，则只需添加 DNS 服务(较新版本的 Windows 允许你在 DC 提升过程中执行此步骤)。

> **注意**：可以在非 DC 的 Windows DNS 服务器上托管标准主区域或辅助区域，但 AD 集成区域的数据存储在 Active Directory 目录分区中，因此必须由承载相应目录分区副本的 DC 上的 DNS 服务提供。不要将“使用 Windows DNS 托管区域”与“使用 AD 集成区域”混为一谈。

##### 支持与维护

AD DNS 区域的日常支持与维护工作量极小,尤其是在使用 AD 集成区域的情况下。事实上,由于域控制器可以使用动态 DNS( Dynamic DNS ,DDNS )来更新 DNS,这正是采用此方法的主要优势之一。

##### 集成问题

除非您已经运行 Windows DNS 服务器,否则很可能无法以管理现有 DNS 基础架构的同样方式来管理 AD DNS 区域。图 8-11 展示了如何通过委派 AD DNS 区域,让客户端仍然指向它们目前使用的同一批 DNS 服务器。该方法的一种变体是让客户端指向 AD DNS 服务器并配置转发,详见下一节。

![Client request flow when delegating the AD DNS zones](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663400.webp)

图 8-11. 委派 AD DNS 区域时的客户端请求流

### 8.6 Active Directory 集成 DNS

如果您决定将 AD DNS 区域托管在域控制器( Domain Controller ,DC)上,就应该使用 AD 集成区域。本节将介绍使用 AD 集成 DNS 相较于标准主要区域的一些优势。

#### 条件转发（Conditional Forwarding）

条件转发是 Windows Server 2003 及更高版本中提供的一项功能,相比于 Windows 2000 中的转发处理方式,它为管理员提供了更大的灵活性。图 8-12展示了 Windows Server 2003 DNS MMC 管理单元中的转发器配置界面。借助该界面,您可以将本地 DNS 服务器无法处理的所有请求设置为转发至一个或多个 IP 地址。如您所见,我们根据所查询的域名来配置转发:

- 如果查询的是 *foobar.com*,转发至 10.1.1.1。
- 如果查询的是 *example.com*,转发至 10.1.2.1。
- 如果查询的是其他任何区域,转发至 10.1.3.1。

条件转发允许您创建更高效的解析拓扑,尤其适用于使用不相交命名空间的企业网络。它将查询直接发送至负责各个区域的服务器,而非仅使用对 Internet 的递归查询。

Windows Server 2008 通过支持以活动目录复制条件转发器定义的方式,对条件转发器功能进行了大幅改进。而在 Windows Server 2003 中,您需要在每台 DNS 服务器上逐一配置条件转发器,在大型环境中这是一项繁琐的任务,您很可能需要借助脚本来实现自动化。

如今,条件转发器配置已置于 DNS MMC 控制台的显著位置,与正向和反向查找区域文件夹处于同一级别。DNS 服务器上定义的所有条件转发器都会显示在此处,您还可以通过右键单击上下文菜单创建新的条件转发器。图 8-13展示了新的"编辑条件转发器"对话框。请注意屏幕底部的活动目录复制范围选项。

![Forwarders configuration screen in the Windows Server 2003 DNS MMC snap-in](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663401.webp)

图 8-12. Windows Server 2003 DNS MMC 管理单元中的转发器配置界面

![Managing a conditional forwarder in Windows Server 2008](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663402.webp)

图 8-13. 在 Windows Server 2008 中管理条件转发器

在常规的 DNS 世界中，名称服务器( Name Server )分为两种类型：主要名称服务器( Primary Name Server )（有时称为主服务器，即 master）和辅助名称服务器( Secondary Name Server )（又称从服务器，即 slave）。某个区域的主要名称服务器将区域数据保存在主机上的文件里，并从该文件中读取记录条目。每个区域通常只有一个主要名称服务器。辅助名称服务器从对该区域具有权威性的主要名称服务器处获取区域内容。每个主要名称服务器可以有多个辅助名称服务器。辅助名称服务器启动时，会针对其承载的每个区域联系主要名称服务器，并通过区域传送( Zone Transfer )请求相关区域文件的副本。随后，辅助名称服务器上的文件内容会按照既定方案随时间动态更新。这种更新通常是周期性的，或者由主要名称服务器发来的消息自动触发——该消息表明主要名称服务器已收到更新。以上只是一个高度简化的描述，因为每台名称服务器都可以承载多个区域，因此同一台服务器可能对某些区域承担主要角色，而对另一些区域承担辅助角色。

两种类型的服务器都能解析针对其所承载区域的名称查询。但是，如果需要更改 DNS 文件的底层内容，则必须在该区域的主要名称服务器上进行。辅助名称服务器无法接受更新。

AD 集成 DNS 将区域记录保存为目录数据，并利用相应 NC 的 AD 复制机制分发变化。能够接收更新并提供权威 DNS 服务的，是托管该区域、具有适用可写副本且运行 DNS 服务的服务器，而不是林中任意 DC。只读 DC 即使承载相关目录数据，也不能将其视为可写区域的普通更新入口。对目录数据和动态 DNS 更新的访问仍受服务语义和权限约束。与传统单一可写主区域和辅助区域的模型相比，这种设计允许多个适用的 DNS 服务器接收更新，并通过 AD 复制实现数据分发；它也因此依赖目录复制的健康状态。

Windows 2000 时代曾出现过称为“DNS 孤岛（DNS Island）”的故障。它并不是“域控制器只要把 DNS 指向自己就一定会出错”，而是与林级 `_msdcs.<ForestName>` 区域的权威副本及其记录分发方式有关。典型场景是多台 DC 各自承载了互不完整的标准主区域副本：每台 DC 的 Netlogon 将自己的 DSA GUID CNAME 注册到本地 DNS，但本地权威区域中缺少其他 DC 的 CNAME。这样，DC 在尝试通过 DSA GUID 定位复制伙伴时，可能只能解析自己的记录，无法解析对端记录，最终造成复制失败。该问题在使用独立文件区域或配置不当的旧式 DNS 环境中尤其容易出现。

现代 AD DS 部署应确保 `_msdcs.<ForestName>` 区域采用适当的 AD 集成复制范围（通常为 `ForestDnsZones`），使林中承载该分区且运行 DNS 服务的服务器能够获得一致的 DSA GUID CNAME 数据。DNS 客户端设置也必须遵循 DC 部署顺序：林中第一台且唯一的 DC/DNS 服务器可以将 DNS 客户端指向自身；新增 DC 在提升及初始复制期间，应先使用同一域和站点内另一台健康的 DNS/DC，待入站和出站 AD 复制均确认正常后，再按环境要求选择 DNS 客户端配置。此后可以让每台 DC 优先使用自身 DNS，也可以让 DC 优先使用集中式 DNS；若同时配置本地和远端 DNS，应理解 Windows DNS Client 以首选服务器为主，仅在其无响应时才切换到备用服务器，并不在两者之间做负载均衡。收到错误但有效的权威响应，不会触发自动切换。不要把 ISP DNS 配置为 DC 的 DNS 客户端解析器；外部名称解析应通过内部 DNS 服务器的转发器或根提示完成。参见 [Microsoft：DNS Server becomes an island](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/dns-server-becomes-island) 和 [DNS client settings best practices](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/best-practices-for-dns-client-settings)。

#### 复制影响

AD 集成 DNS 通过目录复制分发区域数据。在 Windows 2000 中，这些区域保存在域命名上下文的 System 容器中，因此该域的 DC 都会接收区域数据，即使它们并未运行 DNS 服务。对于不承担 DNS 服务的 DC，这会增加不必要的复制负载。后续版本提供了应用程序目录分区，可以更精细地控制 DNS 数据的复制范围。

> **注意**：如果您最初是在 Windows 2000 下创建 AD 集成 DNS 区域的，它们可能仍通过域中的 System 容器进行复制。

#### 后台区域加载

Windows Server 2008 引入了 AD 集成区域的后台加载。在此前的实现中，DNS 服务需要完成目录中所有托管区域的加载，才能正常提供服务；区域较大时，这可能导致长时间等待。后台加载使服务不必等待所有目录集成区域全部加载完成后才开始处理请求，而能逐步提供已经可用的区域。

> **注意**：此后台加载行为仅适用于存储在 Active Directory 中的区域。存储在文件系统上的区域仍会在服务可用于处理请求之前按顺序加载。

### 8.7 使用应用程序分区实现 DNS

第 4 章介绍过应用程序目录分区（Application Directory Partition）。与域命名上下文不同，应用程序分区可以配置自己的副本集合，并允许同一个林中不同域的 DC 承载其副本。利用这一机制，AD 集成 DNS 可以将区域数据复制给实际需要托管区域的 DC，而不必将所有 DNS 数据都复制到域中的每一台 DC。

通常每个域具有一个 `DomainDnsZones` 分区，林具有一个 `ForestDnsZones` 分区。配置 AD 集成区域时，可以选择相应的存储位置和复制范围，具体选项见表 8-3。

表 8-3. Active Directory 集成 DNS 区域存储选项

| 可分辨名称                                                   | 复制范围                                                     |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| `cn=System,`*`<DomainDN>`*示例:`cn=System,dc=amer,dc=mycorp,dc=com` | 复制到域中的所有域控制器。这是 Windows 2000 下唯一可用的存储方式。 |
| `dc=DomainDnsZones,` *`<DomainDN>`*示例:`dc=DomainDnsZones,dc=amer,dc=mycorp,dc=com` | 复制到域中同时充当 DNS 服务器的域控制器。                     |
| `dc=ForestDnsZones,` *`<ForestDN>`*示例:`dc=ForestDnsZones,dc=mycorp,dc=com` | 复制到林中同时充当 DNS 服务器的域控制器。                     |
| `AppPartitionDN`示例:`dc=CampusDnsZones,dc=mycorp,dc=com`   | 复制到已登记复制该应用程序分区的域控制器。                   |

表 8-3中的最后一个选项表明,除了默认的 *DomainDnsZones* 和 *ForestDnsZones* 分区之外,你还可以自定义应用程序分区( Application Partition )。有些组织会选择定义额外的应用程序分区,以控制其他 DNS 区域的复制作用域。例如,你的域控制器( Domain Controller ,DC)可能承载着特定楼宇或园区专用的 DNS 区域,此时你可以定义一个名为 *CampusDnsZones* 的应用程序分区,专门用于承载这些区域。相应地,你只需将该园区内的域控制器配置为承载此应用程序分区,即可限制这些区域的复制作用域。

安装新的 Windows Server 2003 Active Directory 林时,系统会自动创建默认的 DNS 应用程序分区。如果你是从 Windows 2000 升级而来,则可以使用 DNS MMC 管理单元或 *dnscmd.exe* 实用工具手动创建 DNS 应用程序分区。若要使用 DNS MMC 管理单元手动创建 DNS 应用程序分区,请右键单击左侧窗格中的服务器,然后单击"创建默认应用程序目录分区"( Create Default Application Directory Partitions )。创建应用程序分区后,必须逐一修改每个区域的复制作用域,才能利用应用程序分区复制,具体步骤如下:

1. 右键单击要更新的区域,然后单击"属性"。
2. 在"常规"选项卡的"复制"部分旁边,单击"更改"按钮。
3. 选择"到本域中所有在域控制器上运行的 DNS 服务器"(*DomainDnsZones*),或"到本林中所有在域控制器上运行的 DNS 服务器"(*ForestDnsZones*),如图 8-14所示。

![Modifying a DNS zone’s replication scope](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663403.webp)

图 8-14. 修改 DNS 区域的复制作用域

### 8.8 DNS 老化与清理

允许客户端动态注册 DNS 记录的环境，需要管理这些记录的生命周期。计算机退出网络、重新命名或更改地址后，旧记录可能没有及时删除。少量记录尚可由管理员手动维护，但在包含大量终端的环境中，这种方式很难保证区域数据长期准确。

Windows DNS 通过老化（Aging）与清理（Scavenging）两个机制管理动态记录的生命周期。老化根据记录时间戳判断记录是否过期；清理任务按服务器配置的周期删除符合条件的记录。Windows DNS Client 默认每隔约 24 小时刷新主机记录；Netlogon 默认每隔约 1 小时重新注册 DC Locator 记录。处于无刷新间隔时，单纯的时间戳刷新不会更新记录时间戳；记录数据发生有效变化时，服务器仍会处理相应更新。

无刷新间隔（No-refresh Interval）用于抑制仅改变时间戳而不改变记录数据的刷新，减少不必要的 AD 复制。如果记录内容发生变化，例如主机地址改变，服务器仍可接受符合授权条件的更新。手动创建的静态记录通常具有零时间戳，因此不会因老化被自动清理。管理员也可以清除动态记录的时间戳，使其不再参与清理。

#### 配置老化与清理

要使自动清理生效，需要同时配置区域级老化与服务器级清理：

1. 在目标 DNS 区域启用老化，并设置无刷新间隔和刷新间隔。

   > **注意**：如果在 DNS MMC 中右键单击 DNS 服务器节点，会看到一个名为“为所有区域设置老化/清理”的选项，它允许你针对该 DNS 服务器上承载的所有 DNS 区域一次性配置这两个值。

2. 至少在一台托管该区域的 DNS 服务器上启用自动清理，并设置清理任务的运行周期。

这两个配置缺一不可：仅在区域启用老化不会自动删除记录，仅开启服务器级清理也不会使未启用老化的区域参与清理。首次为区域启用老化或修改老化参数时，DNS 服务器还会为该区域设置一个“可开始清理时间”，通常在当前服务器时间（向下取整到小时）之后再加一个刷新间隔。这段保护期可让此前没有时间戳更新的动态记录先获得刷新机会，避免刚启用老化就清除合法记录。对于 AD 集成区域，可以指定承担清理的 DNS 服务器。默认情况下，所有对该区域具有主服务器权威副本的 DNS 服务器都可能执行清理；生产环境通常应通过 `ScavengeServers` 为每个区域明确一个主要清理服务器，以便追踪删除操作并降低多个服务器同时清理带来的排障复杂度。

##### 设置区域特定选项

在 DNS 区域属性中，单击“老化”按钮即可配置该区域的老化设置（见图 8-15）。需要区分下面两个连续的时间间隔：

- **无刷新间隔( No-refresh interval )**

从记录最后一次有效更新或刷新时间开始计算。在该间隔内，服务器不写入只涉及时间戳的刷新，从而减少不必要的数据库写入和复制；对记录数据的有效修改则不受这一限制。默认值为 7 天。

- **刷新间隔( Refresh interval )**

刷新间隔在无刷新间隔结束后开始，默认也是 7 天。在此期间，客户端可以通过有效刷新重新设置时间戳。如果始终没有刷新，记录在两个间隔之和结束后才会变为过期候选。采用默认值时，通常意味着距上次有效更新时间超过 14 天；真正删除还要等待后续清理任务运行，并满足其他条件：DNS 服务器级清理已启用、区域级老化已启用、记录时间戳非零，而且记录时间戳加无刷新间隔和刷新间隔早于当前 DNS 服务器时间。静态记录通常使用零时间戳，不会被清理。

![DNS 记录老化与清理时间线](./image/diagrams/dns-aging-scavenging.svg)

*补充示意图：默认无刷新间隔与刷新间隔各 7 天；到达老化期限只意味着符合清理条件，并不代表立即删除。*

##### 在 DNS 服务器上启用清理

![DNS zone scavenging settings](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663404.webp)

图 8-15. DNS 区域清理设置

区域老化负责判定记录是否过期，服务器级清理负责实际执行删除。启用区域老化之后，还必须配置相应服务器的清理任务。

在 DNS 管理控制台中打开服务器属性，在“高级”选项卡启用自动清理，并指定运行间隔（见图 8-16）。默认清理周期为 7 天，最短可配置为 1 小时。清理周期决定检查频率，而不是记录的老化期限。如果 DNS 服务启动时已启用自动清理，首次清理通常安排在服务启动一个完整清理周期之后；后续任务按上一轮清理周期继续安排。服务重启会重置这一调度，因此不能仅根据记录达到 14 天就推断它会在某个固定时刻被删除。对于默认的无刷新间隔、刷新间隔及清理周期，记录可能在符合清理条件后继续保留一段时间，直到下一次清理任务执行。默认的无刷新间隔和刷新间隔均为 7 天，清理周期通常为 7 天；因此记录在 14 天后变为过期候选，并不表示它会在第 14 天立即删除。还应结合 DHCP 最大租约时间设置间隔，通常应确保“无刷新间隔 + 刷新间隔”不短于最大 DHCP 租约期，否则仍可能被使用中的客户端记录过早清理。

![DNS server advanced properties](./image/8.%20Active%20Directory%20and%20DNS/httpatomoreillycomsourceoreillyimages1663405.webp)

图 8-16. DNS 服务器高级属性

### 8.9 使用 Windows PowerShell 管理 DNS

过去，若要通过脚本管理 Windows 域名系统（Domain Name System，DNS），通常需要组合使用 WMI、VBScript 和 `dnscmd` 等工具；部分任务还需要解析命令行输出，自动化过程较为繁琐。

Windows Server 2012 引入了 `DnsServer` PowerShell 模块，提供用于管理 DNS 区域、资源记录、服务器设置和 DNSSEC 等功能的 cmdlet。具体可用命令取决于管理工作站和目标 DNS 服务器的版本。导入模块并列出相关命令，可以使用：

```
Import-Module DnsServer
Get-Command -Module DnsServer
```

此外，`DnsClient` 模块提供用于管理本机 DNS 客户端设置、查看缓存和执行名称查询的 cmdlet。`Resolve-DnsName` 可查询 A、AAAA、SRV、MX、DNSKEY、RRSIG 等记录类型，其功能与 `nslookup` 有重叠，但返回的是结构化的 PowerShell 对象，便于后续筛选和处理。常见的 DNS 服务端检查命令包括：

```powershell
# 查看 GlobalNames 区域功能及查询顺序
Get-DnsServerGlobalNameZone

# 查看服务器级清理设置及指定区域的老化设置
Get-DnsServerScavenging
Get-DnsServerZoneAging -Name "contoso.com"

# 在确认配置无误后，手动启动一次清理并查看详细输出
Start-DnsServerScavenging -Verbose
```

执行清理前，应核对区域老化、服务器清理开关、DHCP 租约和静态记录保护状态。`Start-DnsServerScavenging` 用于手动启动清理周期，不会重置下一轮自动清理的计划时间。清理结果和执行周期可通过 DNS Server 事件日志核实。参见 [Microsoft Learn：DNS aging and scavenging](https://learn.microsoft.com/en-us/windows-server/networking/dns/aging-scavenging)、[DNS scavenging setup](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/dns-scavenging-setup)、[DnsServer Module](https://learn.microsoft.com/en-us/powershell/module/dnsserver/) 和 [DnsClient Module](https://learn.microsoft.com/en-us/powershell/module/dnsclient/)。

### 8.10 小结

Active Directory 高度依赖 DNS。AD DS 使用 DNS 进行域控制器定位和服务发现，尤其依赖 SRV 记录来查找 LDAP、Kerberos、GC 及 PDC 仿真器等服务。DNS 是现代 Windows 网络的首选名称解析基础设施；WINS 和 NetBIOS 则属于仍可能存在于旧环境中的遗留机制，不能将其描述为在所有 Windows 网络中都已完全消失。管理 AD DNS 区域时，需要根据组织的 DNS 架构、委派关系和运维职责选择合适方案。将区域委派给域控制器并使用 AD 集成区域，可以利用目录复制和安全动态更新减少手工维护工作；同时也可以根据需要，在传统 DNS 管理员与 AD 管理员之间划分区域管理权限。

---

## 第 9 章 域控制器

域控制器（Domain Controller，DC）承载 AD DS 的目录数据库及相关服务，是 Active Directory 基础设施的核心组件。本章介绍部署和提升域控制器的过程，以及物理安全、虚拟化等因素对域控制器运维的影响。

域控制器保存域身份、安全策略和凭据验证材料，必须部署在受控的物理安全边界内。分支机构无法提供与中心数据中心相同的机房保护时，应部署只读域控制器（RODC）。RODC 提供本地目录查询和身份验证服务，同时限制目录写入，并通过密码复制策略控制本地缓存的账户秘密。

Windows Server 2012 引入了针对虚拟化域控制器的保护机制，并在满足相关条件时支持域控制器克隆。这些能力使虚拟化环境中的扩容与部分恢复场景更加灵活，但不能替代受支持的 AD 备份与灾难恢复方案。

### 9.1 部署域控制器

部署 AD 时，需要根据所需的域控制器类型和网络条件选择相应的安装方式。可以部署可写域控制器或 RODC，也可以采用从介质安装（Install from Media，IFM），利用已有目录数据减少初始复制的网络流量。安装 AD DS 角色与将服务器配置为域控制器是两个阶段，后一过程称为提升（Promotion）。

> **当前版本补充：Windows Server 2025 域控制器部署要求**
>
> Windows Server 2025 域控制器可以加入 Windows Server 2016 功能级别的现有域，但现有林和域的功能级别都必须至少达到 Windows Server 2016。新建林时，域和林功能级别的最低可选值也是 Windows Server 2016；如果林中所有域控制器都运行 Windows Server 2025，也可以选择 Windows Server 2025 功能级别。Windows Server 2019 和 2022 使用的最高功能级别仍是 Windows Server 2016。
>
> 另外，Windows Server 2025 域控制器所在的域必须使用 DFSR 复制 SYSVOL。Windows Server 2016 是最后一个支持 FRS 的 Windows Server 版本；如果旧域仍使用 FRS，必须先完成 SYSVOL 从 FRS 到 DFSR 的迁移，再部署 Windows Server 2025 域控制器。参见 [Microsoft Learn：AD DS 功能级别](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels) 和 [升级域控制器](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/upgrade-domain-controllers)。

> **ADPrep 准备说明**：通过服务器管理器或 `ADDSDeployment` PowerShell 模块提升新域控制器时，向导会检测是否需要扩展架构或准备域，并可在当前凭据具备相应权限时自动执行所需的 `adprep` 操作。若组织采用分阶段变更流程，也可以先使用新版本安装介质中的 `adprep.exe` 手动准备架构和域。不要将这些常规准备操作与首次部署 RODC 前单独执行的 `adprep /rodcprep` 混为一谈。参见 [Microsoft Learn：AD DS 安装和删除向导页面说明](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-ds-installation-and-removal-wizard-page-descriptions)。

#### 使用服务器管理器进行部署

首先在计划提升为域控制器的服务器上安装 AD DS 角色。在服务器管理器（Server Manager）的仪表板中选择“添加角色和功能”（见图 9-1），按照向导选择目标服务器（见图 9-2）。

![Server Manager Dashboard](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663406.png.webp)

图 9-1. 服务器管理器仪表板

在“选择服务器角色”页面选中“Active Directory 域服务”（见图 9-3）。服务器管理器将检查该角色的依赖组件，并提示安装相关功能（见图 9-4）。确认后完成向导并单击“安装”。此时安装的是角色及其相关组件，尚未完成域控制器提升。

![Select the destination server](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663407.webp)

图 9-2. 选择目标服务器

![Select server roles to install](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663408.webp)

图 9-3. 选择要安装的服务器角色

![Selected role dependencies](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663409.webp)

图 9-4. 所选角色的依赖项

安装 AD DS 角色后，在“结果”窗口中单击“将此服务器提升为域控制器”，启动 AD DS 配置向导。Windows Server 2012 起，服务器管理器和 ADDSDeployment PowerShell 模块取代了 *dcpromo.exe*。在 Windows Server 2012 上运行 `dcpromo` 会显示图 9-5 所示的错误。

![DCPromo error in Windows Server 2012](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663410.webp)

图 9-5. Windows Server 2012 中的 DCPromo 错误

本示例将向现有域添加一台额外的域控制器，如图 9-6 所示。如果要创建新林或在现有林中创建新域，则应在“部署配置”页面选择相应操作，而不是默认的“将域控制器添加到现有域”。不同部署类型会影响后续页面所需的域名、凭据和准备步骤；应根据目标操作完成向导，而不能简单认为所有步骤完全相同。

![Beginning the AD DS Configuration Wizard](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663411.webp)

图 9-6. 启动 AD DS 配置向导

向现有域添加可写 DC，需要目标域的 Domain Admins 权限或已委派的等效权限。在现有林中创建新域，需要 Enterprise Admins 权限。向现有林添加首台运行新 Windows Server 版本的 DC 时，部署向导会检查架构和域准备状态；需要准备时，`adprep /forestprep` 由 Schema Admins、Enterprise Admins 及架构主机所在域的 Domain Admins 执行，`adprep /domainprep` 由目标域的 Domain Admins 执行。向导可以在凭据不足时提示输入相应账户。创建全新林的第一台 DC 时，Enterprise Admins 和 Schema Admins 组尚不存在，应使用目标服务器本地 Administrators 凭据完成安装。预暂存 RODC 账户的创建者与最终执行提升的账户可以不同；执行提升的账户必须拥有使用该预创建账户的委派权限。参见 [Microsoft Learn：AD DS 配置向导页面说明](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-ds-installation-and-removal-wizard-page-descriptions) 和 [AD DS 简化管理](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/ad-ds-simplified-administration)。

接下来，向导要求指定 DC 所属的 Active Directory 站点，以及目录服务还原模式（Directory Services Restore Mode，DSRM）密码（第 18 章介绍 DSRM）。图 9-7 中的选项还决定该 DC 是否安装 DNS、是否承载全局编录（Global Catalog，GC），以及是否部署为 RODC。本例将一台 GC 提升到巴黎站点（Paris Site）。

![The Domain Controller Options screen](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663412.webp)

图 9-7. 域控制器选项屏幕

DNS 选项页面会检查父 DNS 区域是否存在创建委派所需的权限和记录。向现有域添加 DC 时，不需要创建新的 DNS 委派；父区域已经负责将域名委派给现有权威 DNS 服务器。创建新域或新林时，父 DNS 区域必须配置指向新 DNS 服务器的 NS 记录及所需的 glue 记录。若向导无法访问父区域或没有修改权限，应由 DNS 管理员按第 8 章介绍的流程创建委派。图 9-8 展示了向导无法自动创建委派时的提示。

接下来,如图9-9所示,"其他选项"屏幕允许您选择用于初始复制的源域控制器( Domain Controller ,DC)。如果您需要作为初始复制过程的一部分,控制对其他域控制器的网络影响或负载,这将非常有用。您还可以选择使用从介质安装( Install from Media ,IFM)来加速提升。有关 IFM 的详细说明，请参阅《Active Directory》第 4 卷第 18 章。

图 9-10 的页面用于指定 Active Directory 数据库、事务日志和 SYSVOL 的存储路径。本例保留 Windows Server 的默认路径。常规部署采用默认路径即可；当目录数据库、事务日志或 SYSVOL 的容量与 I/O 负载需要独立管理，或组织的存储策略禁止在系统卷保存目录数据时，再将相应组件放到独立卷。数据库、日志和 SYSVOL 的存储规划应分别依据容量、读写延迟、吞吐量、故障恢复和备份要求确定。

![DNS delegation warning](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663413.webp)

图9-8. DNS 委派警告

![Replication and IFM settings](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663414.webp)

图9-9. 复制和 IFM 设置

![Data storage paths](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663415.png.webp)

图9-10. 数据存储路径

在大型环境中，可以根据实际负载将 AD 数据库、事务日志和 SYSVOL 放在不同卷上，但不应仅凭组件名称就指定固定的 RAID 类型。`ntds.dit` 同时承受读取与写入；ESE 缓存可以减少重复磁盘读取，但不能保证整个数据库始终驻留在内存中。规划时应测量数据库容量、随机 I/O、写入延迟、吞吐量、可用空间和故障恢复能力。事务日志承载目录数据库的写入记录，尤其需要关注低延迟、持续写入能力及可靠性。RAID 级别、存储控制器和磁盘布局应结合硬件、虚拟化平台及厂商支持要求进行验证，而不是直接套用通用的 RAID-5、RAID-10 或 RAID-1 建议。

SYSVOL 保存组策略模板（GPT）、登录脚本及其他需要在域控制器之间复制的文件。大量 GPO、脚本和软件部署内容会持续增加 SYSVOL 的容量需求；ADMX 中央存储（Central Store）也位于 SYSVOL 中。拥有 GPO 编辑权限的管理员可以修改该 GPO 在 SYSVOL 中对应的文件，因此应通过权限范围、变更审核、容量监控和备份控制文件增长。SYSVOL 与操作系统、`ntds.dit` 或事务日志共用卷时，卷空间耗尽会影响域控制器可用性。是否使用独立卷，应根据 SYSVOL 容量、复制负载和存储策略确定。

在图 9-11所示的“查看选项”屏幕上，向导以易读的格式汇总您所做的选择。不过，也许更值得一提的是屏幕右下角的“查看脚本”按钮。此按钮提供使用您在向导中选择的选项来提升域控制器( Domain Controller ,DC)所需的 PowerShell 命令。这样，无需尝试弄清使用 PowerShell 提升 DC 所需的所有选项，只需运行一次向导，收集脚本，然后即可快速轻松地使用它构建多个 DC。

![Confirmation and PowerShell script export](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663416.png.webp)

图 9-11. 确认和 PowerShell 脚本导出

向导将检查先决条件，如果服务器通过检查（如图 9-12所示），则可以单击“安装”。单击“安装”后，Active Directory 会将服务器配置为域控制器、执行初始复制，然后自动重新启动。服务器重新启动后，您将拥有一个功能齐全的域控制器。

![Final confirmation](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663417.webp)

图 9-12. 最终确认

#### 在早期 Windows 版本上使用 DCPromo

如果要提升运行 Windows Server 2012 之前 Windows 版本的域控制器( Domain Controller ,DC)，则我们到目前为止讨论的服务器管理器( Server Manager )和 PowerShell 方法将不适用。早期版本的 Windows（可追溯到 Windows 2000）使用名为 *dcpromo* 的工具来安装 Active Directory。您可以通过转到“开始”→“运行”，然后输入 **`dcpromo`** 来启动 *dcpromo*。如果您查看上一节使用服务器管理器部署中的屏幕截图和信息，您会发现 *dcpromo* 向您询问的问题与服务器管理器询问的问题几乎完全相同。

对于 *dcpromo*，我们可以提供的一个提示是：在某些 Windows 版本中，除非以高级模式运行 *dcpromo*，否则诸如“从媒体安装”( Install from Media )之类的选项会被隐藏。为此，请运行 *dcpromo /adv*。

#### 自动化 DC 构建过程

如果要安装大量域控制器，或者只是希望保持一致，可以从 Windows Server 2012 开始使用 Windows PowerShell 自动化构建过程。Active Directory 服务器角色的安装以及提升过程都可以轻松实现自动化。

首先安装 AD DS 服务器角色。当前 Windows Server 推荐使用 `Install-WindowsFeature`：

```powershell
Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools
```

随后使用 `Install-ADDSDomainController` 将服务器提升为目标域中的额外 DC。下面的示例先收集域管理员凭据和 DSRM 密码，再运行可选的先决条件预检：

```powershell
$Credential = Get-Credential
$DSRMPassword = Read-Host "Enter the DSRM password" -AsSecureString

Test-ADDSDomainControllerInstallation `
    -DomainName "cohovines.com" `
    -Credential $Credential `
    -SiteName "Paris" `
    -InstallDns `
    -NoGlobalCatalog:$false `
    -CreateDnsDelegation:$false `
    -DatabasePath "C:\Windows\NTDS" `
    -LogPath "C:\Windows\NTDS" `
    -SysvolPath "C:\Windows\SYSVOL" `
    -SafeModeAdministratorPassword $DSRMPassword
```

只有在预检通过并确认目标站点 `Paris` 已存在、DNS 解析和网络连接正常后，才运行实际提升命令：

```powershell
Install-ADDSDomainController `
    -DomainName "cohovines.com" `
    -Credential $Credential `
    -SiteName "Paris" `
    -InstallDns `
    -NoGlobalCatalog:$false `
    -CreateDnsDelegation:$false `
    -DatabasePath "C:\Windows\NTDS" `
    -LogPath "C:\Windows\NTDS" `
    -SysvolPath "C:\Windows\SYSVOL" `
    -SafeModeAdministratorPassword $DSRMPassword
```

`Install-ADDSDomainController` 本身也会自动执行先决条件检查，因此单独运行 `Test-ADDSDomainControllerInstallation` 是可选步骤。预检成功并不代表部署后无需验证；提升完成后仍应检查 DNS 注册、SYSVOL/NETLOGON 共享、复制状态和事件日志。默认情况下，提升成功后服务器会重新启动；不要为了自动化而随意关闭这一行为。DSRM 密码应通过安全方式输入或从受保护的秘密管理系统读取，不要以明文写入脚本。参见 [Microsoft Learn：Test-ADDSDomainControllerInstallation](https://learn.microsoft.com/en-us/powershell/module/addsdeployment/test-addsdomaincontrollerinstallation) 和 [Install-ADDSDomainController](https://learn.microsoft.com/en-us/powershell/module/addsdeployment/install-addsdomaincontroller)。

若需使用 PowerShell 降级域控制器，可以运行 `Uninstall-ADDSDomainController`。交互式执行时，cmdlet 会提示设置降级后本地 Administrator 账户的密码。命令使用当前 PowerShell 会话的身份；如果需要使用其他域账户，可显式提供 `-Credential`：

```powershell
Uninstall-ADDSDomainController

# 如需指定其他域凭据
Uninstall-ADDSDomainController -Credential (Get-Credential)
```

正常降级与强制删除不是同一操作。只有在 DC 无法联系域中其他 DC、且已评估元数据清理等后续工作时，才考虑 `-ForceRemoval`。降级前还必须处理该 DC 持有的 FSMO 角色、DNS、GC 和最后一台 DC 等情况。参见 [Microsoft Learn：Uninstall-ADDSDomainController](https://learn.microsoft.com/en-us/powershell/module/addsdeployment/uninstall-addsdomaincontroller)。

Windows Server 2012 之前的 DC 部署自动化使用无人参与应答文件或 `dcpromo` 命令行参数。应答文件集中保存提升参数，适合重复部署；`dcpromo` 命令行参数则适用于直接调用安装程序。相关字段语法见 [Microsoft Learn：DCPromo answer file syntax](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/dcpromo)。Windows Server 2012 起，`dcpromo.exe` 已由 ADDSDeployment PowerShell 模块和服务器管理器取代。

### 9.2 虚拟化

Active Directory 复制使用更新序列号（Update Sequence Number，USN）跟踪数据库更改，并使用 Invocation ID 标识产生这些更新的数据库世代。恢复虚拟机快照会使 DC 的数据库回到较早状态，而复制伙伴仍保留恢复前的复制进度。如果恢复后的 DC 沿用原 Invocation ID 并重新使用旧 USN，复制伙伴就会把这些更新识别为已经接收过的更新，造成 USN 回滚（USN Rollback）。

Windows Server 2012 引入了虚拟机生成标识符（VM-Generation ID，VMGenID）保护机制。运行在兼容 Hypervisor 上的虚拟 DC 可以检测 VM 状态世代发生变化，并通过重置 Invocation ID、丢弃旧 RID 池及重新同步 SYSVOL 等措施，降低回滚对目录复制的影响。该机制并不意味着可以任意恢复快照，也不能替代受支持的 AD DS 系统状态备份与恢复流程。

#### 何时虚拟化

虚拟化 DC 前，必须确认 Hypervisor 及其版本支持 AD DS 虚拟化保护，并向来宾系统正确提供 VM-Generation ID。还要验证主机、存储、网络和备份平台的安全边界，规划 DC 在不同物理故障域中的放置方式，并建立 AD 感知的备份与恢复流程。Hypervisor 能够启动 Windows Server，不代表该平台组合已支持虚拟化 DC。参见 [Microsoft Learn：Safely virtualizing AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/introduction-to-active-directory-domain-services-ad-ds-virtualization-level-100)。

虚拟化扩大了 DC 的管理安全边界。拥有 Hypervisor 管理权限、虚拟机磁盘和内存访问权限、快照权限、虚拟机导出权限或备份平台控制权的人员，可以读取或修改 DC 的运行状态和目录数据。虚拟磁盘副本、备份文件及异地复制数据都包含敏感目录信息，必须采用与 DC 本身相同级别的访问控制、加密、审计和保留策略。

大型组织通常由 AD 团队和虚拟化平台团队分别管理目录服务与 Hypervisor。虚拟化平台团队必须执行适用于 DC 的变更、备份、快照和恢复流程，并满足 AD 团队对可用性和恢复时间的要求。若组织无法落实管理权限分离、变更审核和 DC 专项恢复流程，应将 DC 部署在独立管理边界或专用物理平台上。

虚拟化 DC 的冗余必须按物理故障域评估。运行在同一物理主机、存储阵列或网络故障域中的多台 DC 会受到同一次底层故障影响。使用反亲和性（Anti-affinity）或等效放置策略，将承担冗余职责的 DC 分布到独立物理主机、存储和网络故障域，并验证备份与恢复顺序。灾难恢复设计还必须明确 Hypervisor、DNS、网络、身份验证和管理基础设施的启动依赖关系；AD 必须在虚拟化管理平台恢复前提供服务时，应建立独立的恢复路径。

#### 虚拟化对域控制器的影响

虚拟化 DC 的状态回退会影响两类唯一编号。第一类是更新序列号（Update Sequence Number，USN），AD DS 使用它跟踪数据库更新；第二类是相对标识符（Relative Identifier，RID），域安全主体的 SID 由域 SID 与 RID 组合而成。恢复旧快照会回退 DC 的数据库状态和 RID 分配状态；如果 DC 沿用原 Invocation ID 或旧 RID 池，就会分别造成 USN 回滚或 RID 重用。

##### USN 回滚

USN 回滚发生在数据库状态回退、Invocation ID 未改变且旧 USN 被重新使用时。复制伙伴将 Invocation ID 与发起更新的 USN 关联，并通过最新性向量（Up-to-Dateness Vector，UTDV）记录每个 Invocation ID 已见过的最高发起 USN。恢复后的 DC 重新使用低于该记录的 USN 时，复制伙伴会将这些更新识别为已经接收过的内容并跳过。高水位向量（High-Watermark，HWM）记录直接复制源在某个命名上下文中的增量复制进度；UTDV 跟踪发起更新在不同复制路径上的传播状态。两者职责不同。相关机制见《Active Directory》第 1 卷第 6 章。

图 9-13 展示两台域控制器 DC-A 和 DC-B，其中 DC-A 运行在虚拟机中。为便于计算，示例将每次目录更新简化为消耗一个 USN。实际对象创建或修改会产生多项属性更新，因此 USN 增量不等于对象数量。时间线如下：

1. 在 T1，DC-A 的 `highestCommittedUSN` 为 `100`，其调用 ID 为 `{P}`。DC-B 在其 UTDV 中有一个针对 DC-A 的条目，反映了此数据。此时两台域控制器均已同步。
2. 在 T2，虚拟化管理员创建了 DC-A 的快照。
3. 接下来，在 T3，Active Directory 管理员在 DC-A 上执行了 75 次目录更新。DC-A 的 `highestCommittedUSN` 现在为 175。
4. 在 T4，虚拟化管理员还原了 DC-A 的快照。DC-A 现在回到了 T2 状态。
5. 在 T5，管理员在 DC-A 上又执行了 15 次目录更新。DC-A 已恢复到 T2 的数据库状态，因此 `highestCommittedUSN` 从 `100` 增加到 `115`。DC-B 的 UTDV 仍记录着 DC-A 原 Invocation ID 下最高已接收至 USN `175` 的发起更新。DC-A 重新使用 USN `101` 至 `115` 时，DC-B 会依据 UTDV 将这些更新识别为已接收内容并跳过，恢复后产生的 15 项更改无法按正常复制流程传播到 DC-B。HWM 继续跟踪直接复制源的增量复制进度；识别重复发起更新的依据是 UTDV。

这里描述的场景正是构成 USN 回滚的情况。现在 DC-A 上存在一个至少包含 15 处更改的孤岛，这些更改永远不会复制到林( forest )的其余部分。

![USN rollback timeline](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663418.webp)

图 9-13. USN 回滚时间线

Windows Server 2003 SP1 及更高版本的 AD DS 会检测 USN 回滚。当 DC 检测到复制伙伴在同一 Invocation ID 下再次报告已确认过的 USN 时，会在 Directory Service 事件日志中记录事件 ID 2095，并暂停 Netlogon、禁用该 DC 的入站和出站 AD 复制。系统同时将 `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters\Dsa Not Writable`（`REG_DWORD`）设为 `0x4`，阻止该 DC 继续写入目录。该保护标记不得手动清除或修改。发生 USN 回滚后，应先隔离故障 DC，再按照 Microsoft 恢复流程执行强制降级、重新提升或从受支持的系统状态备份恢复。事件 2095 的提供程序为 `Microsoft-Windows-ActiveDirectory_DomainService`。参见 [Microsoft Learn：检测和恢复 USN 回滚](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/detect-and-recover-from-usn-rollback)。

> 在一次 Active Directory 域服务复制请求期间，本地域控制器( DC )识别出一个远程 DC，该远程 DC 曾使用已被确认的 USN 跟踪号从本地 DC 接收复制数据。
>
> 由于该远程 DC 认为自己的 Active Directory 域服务数据库比本地 DC 的更新，因此它不会将后续更改应用到自己的 Active Directory 域服务数据库副本，也不会将其复制到源自此本地 DC 的直接和传递复制伙伴。
>
> USN 回滚会使源 DC 与一个或多个直接及传递复制伙伴的 AD DS 数据库失去一致性。受影响的数据包括用户、计算机、信任关系、密码、安全组和组成员关系，进而影响登录、对象查找和其他目录服务操作。
>
> USN 回滚的诊断依据包括事件 ID 2095、`Dsa Not Writable` 状态，以及复制伙伴报告的 Invocation ID 和 USN。恢复必须遵循 [Microsoft Learn：检测和恢复 USN 回滚](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/detect-and-recover-from-usn-rollback) 中的受支持流程。
>
> USN 回滚由不受支持的 AD DS 数据库还原或虚拟机状态回退引起。
>
> 用户操作：
>
> 如果此情况是由于还原不当或意外还原所致，请强制降级该 DC。
>
> 远程 DC：a2c53d4a-0018-4641-b277-eaecd25ec279
>
> 分区：DC=contoso, DC=com
>
> 远程 DC 报告的 USN：1000
>
> 本地 DC 报告的 USN：900

有关 AD 中 USN 回滚检测机制的更多信息，请参阅 [Microsoft Learn：检测和恢复 USN 回滚](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/detect-and-recover-from-usn-rollback)。

##### 相对标识符( Relative Identifier ,RID)池重用

相对标识符（Relative Identifier，RID）用于构造域安全主体的 SID。域 SID 与 RID 组合后，形成用户、组或计算机账户的 `objectSid`。RID 一经分配，就不能再次用于创建另一个安全主体。不受支持的快照回滚会恢复旧 RID 分配状态，使 DC 重新分配已经使用过的 RID，并在域中产生重复 SID。重复 SID 会破坏安全主体标识的唯一性，使 ACL 中的 SID 引用产生歧义并导致错误授权。VM-Generation ID 保护流程会丢弃旧 RID 池，防止恢复后的 DC 继续使用此前分配的 RID。

##### 系统时钟更改

域控制器使用 Windows 时间服务（W32Time）维护域时间层次。林根域的 PDC Emulator 从可靠的外部时间源同步；其他域控制器和域成员沿域层次向上游同步。Hypervisor 时间同步若覆盖 W32Time 的时间调整，会造成时间源冲突。应为虚拟 DC 明确配置 Hypervisor 与 W32Time 的时间同步职责，并监控 PDC Emulator 与外部时间源之间的偏差。

#### 虚拟化安全还原

Windows Server 2012 及更高版本的虚拟化 DC 支持*虚拟机生成标识符（Virtual Machine Generation ID，VMGenID）*。Hypervisor 将 VMGenID 提供给来宾操作系统；状态世代发生变化时，来宾通过比较 VMGenID 识别虚拟机状态回退或分叉。

VMGenID 最初随 Windows Server 2012 Hyper-V 引入。当前部署还包括其他实现该接口的 Hypervisor；虚拟化 DC 只有在 Hypervisor 正确提供 VMGenID、且该平台组合获得厂商支持时，才能使用这项保护机制。

VMGenID 用于标识虚拟机的状态世代。Hypervisor 在快照恢复、虚拟机导入、克隆及受支持的实时迁移等状态变更操作中更新 VMGenID，来宾系统据此识别数据库状态是否发生回退或分叉。USN 是 AD DS 数据库实例的逻辑更新时钟；VMGenID 变化后，AD DS 会启动虚拟化安全还原流程，并记录相应事件。事件示例如下：

> 事件 ID: 2170
>
> 任务类别: Internal Configuration
>
> 级别: Warning
>
> 描述:
>
> 检测到生成 ID 更改。
>
> DS 中缓存的生成 ID(旧值): 4614786344935980275
>
> VM 中当前的生成 ID(新值): 10595675270371099562
>
VMGenID 变化后，AD DS 会更换 Invocation ID、使现有 RID 池失效，并对 AD DS 和 SYSVOL 执行非权威重新同步。**VMGenID 保护不是虚拟机快照备份或恢复方式。**Microsoft 不支持通过恢复 VM 快照还原虚拟化 DC；受支持的目录恢复方式是使用 AD DS 感知备份应用创建的系统状态备份。VMGenID 安全还原用于处理快照回退、虚拟机导入和受支持迁移引起的状态世代变化，避免 DC 沿用旧 Invocation ID 和 USN。该流程不会恢复快照之后尚未复制到其他 DC 的目录更改；这些更改随回退永久丢失。事件 2170 表示 AD DS 检测到 Generation ID 变化，是该保护流程的预期警告事件。参见 [Microsoft Learn：虚拟化域控制器部署与配置](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/virtualized-domain-controller-deployment-and-configuration) 和 [虚拟化域控制器疑难解答](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/virtual-dc/virtualized-domain-controller-troubleshooting)。

AD DS 会在内存中保存当前 VMGenID，并将其记录在该域控制器计算机对象的本地非复制属性 `msDS-GenerationId` 中。DC 在启动期间以及提交目录数据库更改之前，会将保存的值与 Hypervisor 提供的当前 VMGenID 进行比较。如果检测到值发生变化，域控制器会执行以下保护步骤：

1. 重置域控制器的 Invocation ID，使恢复后的数据库被视为新的复制世代。
2. 丢弃原有 RID 池，避免恢复后重新分配旧 RID。
3. 对 SYSVOL 执行非权威同步，使其从其他健康 DC 获取最新内容。
4. 恢复后应检查 DC 的初始同步状态、复制健康状况及其承载的 FSMO 角色，确认其满足相应的目录服务运行条件。

这些步骤旨在让恢复后的 DC 以新的数据库世代重新加入复制拓扑，降低 USN 回滚、RID 重用和 SYSVOL 不一致的风险。恢复后，DC 仍必须能够联系健康的可写复制伙伴，并完成所需的非权威同步。虚拟化安全还原只处理受支持的 VM-Generation ID 变化场景，不能替代系统状态备份，也不支持通过手工覆盖 VHD/VHDX 或恢复完整磁盘映像来绕过 AD DS 的备份恢复流程。参见 [Microsoft Learn：虚拟化域控制器部署与配置](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/virtualized-domain-controller-deployment-and-configuration)。

#### 克隆域控制器( Domain Controller ,DC )

虚拟化域控制器克隆（Virtualized DC Cloning）允许管理员在满足严格先决条件时，以一台已准备好的虚拟 DC 为源，创建具有独立计算机身份和目录对象的新 DC。它适用于需要快速扩展数据中心 DC 数量或加速特定恢复流程的场景。克隆并不是简单复制 VHD/VHDX 后直接启动：必须使用 VM-Generation ID 兼容的 Hypervisor、`Cloneable Domain Controllers` 授权、`DCCloneConfig.xml` 配置文件及应用程序兼容性检查，并让克隆流程完成必要的身份重建。

克隆前必须满足以下条件：域的 PDC Emulator 角色持有者运行 Windows Server 2012 或更高版本，并且在克隆开始时可用且可被克隆源直接联系；Hypervisor 支持 VM-Generation ID；源 DC 已加入 `Cloneable Domain Controllers` 组；安装在源 DC 上的应用程序和服务已通过兼容性检查，或按要求写入 `CustomDCCloneAllowList.xml`。可写 DC 和 RODC 都支持虚拟化 DC 克隆及安全还原。克隆应按计划部署的 DC 类型选择相同类型的源 DC：需要可写 DC 时使用可写 DC 作为源，需要 RODC 时使用 RODC 作为源。Microsoft 的应用程序兼容性测试指南也要求，按目标 DC 类型验证克隆行为；不要把虚拟化克隆当作将可写 DC 转换为 RODC、或将 RODC 转换为可写 DC 的升级方式。两种类型都应分别验证应用程序兼容性、密码复制策略和服务依赖。随后才可以生成克隆配置文件并执行克隆。参见 [Microsoft Learn：虚拟化域控制器克隆要求](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/virtualized-domain-controller-deployment-and-configuration) 和 [克隆测试指南](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/reference/virtual-dc/virtualized-domain-controller-cloning-test-guidance-for-application-vendors)。

> **克隆授权细节**：当 PDC Emulator 角色由运行 Windows Server 2012 或更高版本的 DC 持有时，系统会创建 `Cloneable Domain Controllers` 组，并在域命名上下文根上为该组授予 `DS-Clone-Domain-Controller` 控制访问权限。克隆源 DC 的计算机账户必须属于该组；源 DC 随后通过 DRSUAPI RPC `IDL_DRSAddCloneDC`（Opnum 28）直接联系 PDC Emulator，请求创建克隆 DC 所需的目录对象。若域命名上下文根上的相应 ACE 被删除或修改，仅把源 DC 加回组中仍不足以完成克隆，还必须恢复相应控制访问权限。参见 [MS-DRSR：IDL_DRSAddCloneDC](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/9b8b5527-29c2-4857-ae8a-d689e7577569) 和 [Microsoft Learn：Virtualized Domain Controller Deployment and Configuration](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/virtualized-domain-controller-deployment-and-configuration)。

克隆域控制器时，AD DS 必须能够区分“创建新 DC”与“恢复现有 DC 的旧状态”。管理员需要创建 `DCCloneConfig.xml`，其中包含新 DC 的计算机名、站点和网络配置等信息，并确保克隆虚拟机首次启动时能够读取该文件。建议使用 `New-ADDCCloneConfigFile` cmdlet 生成配置文件，而不是手工编辑 XML。该 cmdlet 在源 DC 本机运行时会执行克隆先决条件检查；若使用 `-Offline` 从管理计算机为离线介质生成文件，则不会执行这些本机先决条件检查。参见 [Microsoft Learn：New-ADDCCloneConfigFile](https://learn.microsoft.com/en-us/powershell/module/activedirectory/new-addccloneconfigfile)。

克隆配置文件包含将应用于克隆的唯一标识元素，例如计算机名、IP 地址和其他网络信息。配置文件中未提供的任何信息都将在克隆首次启动期间动态生成。例如，如果未指定 IP 信息，将使用 DHCP。如果未指定计算机名，将动态生成一个名称。

未在配置文件中指定计算机名时，AD DS 使用源 DC 名称的前八个字符，加上 `-CL####` 生成克隆名称。`####` 为 `0001` 至 `9999` 之间的编号，由 PDC Emulator 在克隆授权过程中分配。

如果提供像这样的空白配置文件,那么 AD 将在启动时动态生成所有必要参数:

```
<?xml version="1.0"?>
<d3c:DCCloneConfig xmlns:d3c="uri:microsoft.com:schemas:DCCloneConfig">
</d3c:DCCloneConfig>
```

表 9-1 列出了可以为 *New-ADDCCloneConfigFile* 指定的参数。

表 9-1. 克隆配置文件参数

| 名称                  | 描述                                                  |
| --------------------- | ------------------------------------------------------------ |
| `Path`                | 指定 *DCCloneConfig.xml* 的输出路径。未指定时，文件写入源 DC 的 DSA 工作目录，即 `ntds.dit` 所在目录。 |
| `CloneComputerName`   | 克隆的域控制器的名称。                    |
| `SiteName`            | 放置克隆的域控制器的 AD 站点。                    |
| `IPv4Address`         | 分配给克隆的静态 IPv4 地址。                      |
| `IPv4SubnetMask`      | 分配给克隆的静态 IPv4 子网掩码。                      |
| `IPv4DefaultGateway`  | 分配给克隆的静态 IPv4 默认网关。                      |
| `IPv4DNSResolver`     | 分配给克隆的 IPv4 DNS 服务器；最多可指定四个地址。使用数组语法可指定多个 DNS 服务器，例如：`-IPv4DNSResolver @("10.10.10.1", "10.10.10.2")`。 |
| `PreferredWINSServer` | 分配给克隆的主 WINS 服务器。              |
| `AlternateWINSServer` | 分配给克隆的辅助 WINS 服务器。            |
| `IPv6DNSResolver`     | 分配给克隆的 IPv6 DNS 服务器。使用数组语法(如 `IPv4DNSResolver` 示例所示)可指定多个。 |
| `Static` | 指示克隆配置中指定的 TCP/IP 设置采用静态还是动态配置。只有在所选参数集需要静态地址设置时才使用；例如动态 IPv4 配置可以单独指定 `IPv4DNSResolver` 而不带 `-Static`。 |
| `Offline`             | 指示 cmdlet 针对离线克隆介质或离线源生成配置文件。此模式不会在当前管理机上执行源 DC 的在线先决条件检查；不能将其理解为跳过克隆所需的所有安全检查。 |

DC 克隆配置文件支持 IPv4 静态地址设置，不支持指定静态 IPv6 地址。

可以将 DC 克隆配置文件(*DCCloneConfig.xml*)放置在三个位置。选择哪个位置取决于您对克隆功能的使用方式以及部署策略。这些位置按顺序依次为：

- *DSA 工作目录*( *DSA Working Directory* )文件夹(存储 *ntds.dit* 文件的位置)
- *%windir%\ntds* 文件夹
- 某个已装载可移动介质(例如虚拟软盘)的根目录，按驱动器盘符的字母顺序排列



单台或少量克隆 DC 使用 DSA 工作目录或 `%windir%\NTDS` 保存 `DCCloneConfig.xml`。批量克隆且每台 DC 使用独立配置时，将配置文件放在可移动介质根目录，并为每台虚拟机挂载对应的虚拟软盘（Virtual Floppy Disk，VFD）。部署流程也可以在首次启动前挂载克隆 VHD，通过 `Mount-VHD` 将配置文件复制到 DSA 工作目录或 `%windir%\NTDS`。

Windows 资源管理器也可以装载和卸载 VHD。选择 VHD 文件，在“光盘映像工具”功能区单击“装载”；完成文件复制后，选择已装载的驱动器并单击“弹出”，如图 9-14 所示。

![Mounting a VHD with Windows Explorer](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663419.webp)

图 9-14. 使用 Windows 资源管理器装载 VHD

除 `DCCloneConfig.xml` 外，虚拟 DC 克隆还使用克隆允许列表（Cloning Allow List）检查源 DC 上安装的应用程序和服务。备份代理、防病毒软件及其他第三方服务必须通过克隆兼容性检查；允许克隆的非系统组件应写入 `CustomDCCloneAllowList.xml`。AD DS 只会在默认允许列表和自定义允许列表均认可源 DC 的应用程序与服务时继续克隆。自定义允许列表的搜索顺序独立于 `DCCloneConfig.xml`：AD DS 先检查注册表 `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters` 下 `AllowListFolder`（`REG_SZ`）指定的目录，再检查 DSA 工作目录、`%windir%\NTDS`，最后按驱动器号顺序检查可移动读写介质的根目录。参见 [Microsoft Learn：Virtualized Domain Controller Deployment and Configuration](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/virtualized-domain-controller-deployment-and-configuration)。

克隆 DC 首次启动时会运行精简版 *sysprep*，移除源服务器特有的 Windows 标识信息，并为克隆实例生成独立的计算机身份。

你可以通过查看 `%windir%\system32\DefaultDCCloneAllowList.xml`，了解系统默认允许的应用程序和服务，以及相关的克隆处理组件。

首先，在源 DC 上运行 `Get-ADDCCloningExcludedApplicationList`，检查已安装的服务和应用程序。卸载不兼容的软件；通过兼容性测试的软件则写入自定义允许列表。随后使用 `-GenerateXML` 和 `-Path` 生成 `CustomDCCloneAllowList.xml`。

`DCCloneConfig.xml` 和 `CustomDCCloneAllowList.xml` 必须符合各自的 XML 架构。XML 格式错误或字段值无效时，AD DS 会终止克隆流程。

最后一步是,你必须将源 DC 的计算机帐户添加到 Active Directory 中的可克隆域控制器组。这将授予源 DC 克隆自身的权限。

克隆源 DC 不得安装独立托管服务账户（Standalone Managed Service Account，sMSA）；sMSA 不支持虚拟 DC 克隆。使用 `Get-ADComputerServiceAccount` 检查源 DC 的服务账户，卸载所有 sMSA 后再执行克隆。组托管服务账户（Group Managed Service Account，gMSA）支持虚拟 DC 克隆。

##### DC 克隆过程

完成克隆先决条件、复制虚拟硬盘并放置配置文件后，首次启动克隆虚拟机即开始 AD DS 克隆流程。每个关键阶段都会执行配置、权限和兼容性检查；检查失败时，服务器进入目录服务还原模式（Directory Services Restore Mode，DSRM），不会以未完成的克隆身份加入域。

克隆虚拟机首次启动时，AD DS 比较当前 VMGenID 与源 DC 保存的 VMGenID，并检查 `DCCloneConfig.xml`。VMGenID 已变化且配置文件存在时，AD DS 启动克隆流程；缺少任一条件时，不会按虚拟 DC 克隆流程继续。

克隆配置文件存在但 Hypervisor 未提供 VMGenID 时，AD DS 记录事件 2175，并终止克隆流程。源 DC 在复制虚拟磁盘后重新启动、但 VMGenID 未变化时，AD DS 记录事件 2178，并尝试重命名 `DCCloneConfig.xml`；重命名成功时记录事件 2176。该处理阻止源 DC 将自身误识别为克隆实例。参见 [Microsoft Learn：虚拟化域控制器疑难解答](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/virtual-dc/virtualized-domain-controller-troubleshooting)。

首先，Active Directory 完成虚拟化安全还原( Virtualization Safe Restore )一节中描述的所有步骤。接着，克隆过程开始。Active Directory 执行以下步骤来完成克隆过程：

1. 服务器处理 *DCCloneConfig.xml* 文件。如果配置文件中指定的静态 IP 将导致 IP 地址冲突，则克隆将启动进入目录服务还原模式。
2. 所有网络接口卡( Network Interface Card ,NIC)上的 DNS 注册均被禁用，并停止 NetLogon 服务，以确保不会联系到克隆。
3. 根据内置允许列表以及 *CustomDCCloneAllowList.xml* 文件验证已安装应用程序和服务的列表。如果有未列出的应用程序或服务，则克隆将启动进入目录服务还原模式。
4. 通过 RPC 联系 PDC 模拟器( PDC Emulator ) FSMO，以开始克隆过程。
5. PDC 模拟器确保允许克隆的源虚拟机( Virtual Machine ,VM)克隆自身。如果必要的权限未到位，则克隆将启动进入目录服务还原模式。
6. 更改克隆的计算机名，然后在克隆的 Active Directory 站点中创建必要的服务器和 NTDS Settings 对象。
7. 克隆使用从介质安装( Install from Media ,IFM)提升过程将自己提升为域控制器。这样，克隆即可完成提升，而无需复制除自虚拟硬盘被克隆以来对 AD 或 Sysvol 所做的更改以外的任何内容。
8. 克隆运行 *sysprep* 并自行重启。在 `HKLM\System\CurrentControlSet\Services\NTDS\Parameters\VdcCloningDone` 中设置注册表标志，用于记录克隆流程已完成；该标记不能替代后续对 AD DS、DNS、SYSVOL 和复制状态的健康检查。

无论源 DC 是否持有 PDC Emulator 角色，克隆开始时都必须有一台运行 Windows Server 2012 或更高版本的 PDC Emulator 在线，并且克隆虚拟机能够通过 RPC 联系它。如果源 DC 本身就是 PDC Emulator，必须在复制虚拟磁盘后重新启动源 DC，并确认它已恢复在线，再启动克隆虚拟机；不能让唯一的 PDC Emulator 在克隆开始时仍处于关闭状态。若域中只有一台 DC，这一点尤其重要。参见 [Microsoft Learn：虚拟化域控制器克隆要求与流程](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/virtualized-domain-controller-deployment-and-configuration)。

##### 克隆域控制器

为了总结我们关于克隆的讨论，我们将克隆一个名为 *COHO-SFO-ADC01* 的域控制器（ Domain Controller ，DC），并创建一个名为 *COHO-PAR-ADC01* 的新域控制器。为此，我们将复制 *COHO-SFO-ADC01* 的虚拟硬盘文件，挂载该虚拟硬盘，然后注入 *DCCloneConfig.xml* 文件。最后，我们将启动新虚拟机（ *COHO-PAR-ADC01* ）并观察克隆过程的进行。我们的克隆将具有表 9-2 中所示的属性。

表 9-2. 克隆域控制器属性

| 属性              | 值                  |
| --------------------- | ---------------------- |
| 名称                  | COHO-PAR-ADC01         |
| Active Directory 站点 | Paris                  |
| IPv4 地址 | 172.16.4.21 |
| IPv4 子网掩码      | 255.255.255.0          |
| IPv4 默认网关  | 172.16.4.1             |
| IPv4 DNS 服务器 | 172.16.1.21、172.16.1.22 |

以下是完成此操作所需执行的步骤：

1. 在 *COHO-SFO-ADC01* 上，运行 *Get-ADDCCloningExcludedApplicationList*。如果列出了任何不支持克隆的应用程序，请将其卸载。

2. 在 *COHO-SFO-ADC01* 上，先确认输出中列出的程序和服务都已完成兼容性评估，然后运行以下命令，在默认的 `%windir%\NTDS` 目录中生成自定义克隆允许列表；如果已将 DSA 工作目录迁移到其他位置，应将 `-Path` 改为实际目录：

   ```powershell
   Get-ADDCCloningExcludedApplicationList -GenerateXml -Path "$env:windir\NTDS" -Force
   ```

   该命令会生成 `CustomDCCloneAllowList.xml`。如果有应用程序或服务既未被默认允许列表覆盖，也未列入自定义允许列表，克隆过程会失败。参见 [Microsoft Learn：Get-ADDCCloningExcludedApplicationList](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-addccloningexcludedapplicationlist)。

3. 将 *COHO-SFO-ADC01* 添加到可克隆域控制器（ Cloneable Domain Controllers ）组。您可以通过运行以下命令使用 PowerShell 完成此操作：

```powershell
   Add-ADGroupMember "Cloneable Domain Controllers" -Members 'COHO-SFO-ADC01$'
```

4. 正常关闭 *COHO-SFO-ADC01* 并复制该虚拟机，为 *COHO-PAR-ADC01* 创建虚拟机。不要使用非正常断电或崩溃后的磁盘状态制作克隆。

5. 为 `COHO-PAR-ADC01` 创建克隆配置文件。可以在安装了 Active Directory RSAT 工具的管理计算机上运行以下 PowerShell 命令。注意，克隆配置中的 IP 地址必须与目标站点的实际网络规划一致：

```
   New-ADDCCloneConfigFile -CloneComputerName COHO-PAR-ADC01 `
       -SiteName Paris `
       -IPv4Address 172.16.4.21 `
       -IPv4SubnetMask 255.255.255.0 `
       -IPv4DefaultGateway 172.16.4.1 `
       -IPv4DNSResolver @("172.16.1.21", "172.16.1.22") `
       -Static `
       -Offline `
       -Path .\
```

6. 挂载虚拟硬盘文件，将新生成的 *DCCloneConfig.xml* 复制到已挂载系统卷中的 *%windir%\ntds* 目录，然后卸载虚拟硬盘。下面以 Hyper-V 为例：

   ```powershell
   $VhdPath = 'E:\Hyper-V\Virtual Machines\COHO-PAR-ADC01\COHO-PAR-ADC01.vhdx'
   Mount-VHD -Path $VhdPath
   Get-Volume
   ```

   在输出中确认已挂载虚拟硬盘的 Windows 系统卷盘符，然后将下例中的 `X:` 替换为实际盘符：

   ```powershell
   Copy-Item -Path '.\DCCloneConfig.xml' -Destination 'X:\Windows\NTDS\DCCloneConfig.xml'
   Dismount-VHD -Path $VhdPath
   ```

   如果 `CustomDCCloneAllowList.xml` 没有随源 DC 的虚拟磁盘一起保存到 DSA 工作目录或 `%windir%\NTDS`，还需要将该文件复制到克隆虚拟磁盘中允许的位置。不要在 VHD 尚未卸载时启动克隆虚拟机。

   **在启动克隆虚拟机之前，重新启动源 DC，并确认 PDC Emulator 角色持有者在线且可被克隆机联系。**如果源 DC 就是 PDC Emulator，不能跳过这一步；如果它是域中唯一的 DC，更必须先让它恢复在线。

7. 启动 *COHO-PAR-ADC01*。如果您观察启动过程，将会看到克隆过程正在执行，类似于图 9-15 和图 9-16 所示。

克隆流程结束并重新启动后，新的 DC 已拥有独立的计算机身份和目录对象。投入客户端服务前，应验证 DNS 注册、SYSVOL/NETLOGON 共享、AD 复制、GC/DNS 角色及事件日志。

![Abbreviated sysprep during domain controller cloning](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663420.webp)

图 9-15. 域控制器克隆期间的精简 sysprep

![Domain controller cloning in progress](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663421.webp)

图 9-16. 域控制器克隆正在进行中

### 9.3 只读域控制器（Read-Only Domain Controller，RODC）

Windows Server 2008 引入只读域控制器（Read-Only Domain Controller，RODC），用于降低在物理安全薄弱地点部署 DC 的风险。攻击者直接接触可写 DC 时，可以窃取硬件中的凭据材料，或离线修改 `ntds.dit` 后重新接入网络。RODC 限制目录写入，并控制可缓存的账户秘密，从而降低分支服务器被盗或被篡改后对域目录造成的影响。

默认 PRP 不允许普通域用户和成员计算机的密码缓存到 RODC。账户秘密未缓存时，RODC 将身份验证请求转发给可写域控制器（Read-Write Domain Controller，RWDC）。RODC 自身仍持有计算机账户凭据和专属 `krbtgt` 密钥；PRP 控制的是其他用户、计算机和服务账户的秘密缓存。

管理员可以通过本节后面介绍的密码复制策略（Password Replication Policy，PRP），指定哪些账户的密码允许缓存在 RODC 上。还可以查看某台 RODC 当前已经缓存了哪些账户的密码。

RODC 只接收来自可写 DC 的目录复制更新，不向其他 DC 发起普通目录变更复制，也不从另一台 RODC 获取目录数据或密码缓存。RODC 之间仍可通过 DNS、客户端服务发现和其他网络服务通信。客户端向 RODC 提交目录写入时，RODC 将适用请求转发或引用给可写 DC；可写 DC 完成写入后，再通过常规复制将结果传播到 RODC。图 9-17 展示了 RODC 的目录复制方向。

![RODC replication](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663422.webp)

图 9-17. RODC 复制

RODC 常见的部署场景主要有两种。

第一种场景是分支机构。分支机构通常规模较小，通过广域网（Wide Area Network，WAN）连接数据中心或中心站点。WAN 链路的带宽和可用性因站点而异；部分分支机构将服务器放在储物间或临时改造的空间，缺少中心数据中心的物理访问控制。本节以分支机构部署为主要场景。

第二种场景是外围网络（Perimeter Network）。外围网络是组织中相对于内部网络被视为不受信任的区域。许多组织会将面向 Internet 的服务器放在外围网络中。为了让这些服务器加入域，通常需要开放大量防火墙端口。部分组织会选择在外围网络中部署 RODC，为其中的服务器提供域身份验证服务。这样既可以支持本地网络身份验证，又能降低外围网络中的域控制器被入侵后，将恶意目录更改复制到内部网络的风险。

RODC 仍保存域目录中的用户、组、计算机、电话号码和组织关系等信息。攻击者取得 RODC 数据库后，仍可读取这些未被筛选的目录信息；RODC 的只读属性并不等于目录数据保密。

阅读本节时，请始终记住 RODC 的一个核心设计原则：**应当假设 RODC 默认已经遭到入侵**。如果某项功能的行为看起来与可写域控制器不同，可以先从这一安全假设出发，理解其设计原因。

#### 先决条件

在部署 RODC 之前，需要满足几项主要条件。

RODC 的历史最低林功能级别为 Windows Server 2003。部署林中的第一台 RODC 前，必须完成 `adprep /rodcprep`，为相关应用程序目录分区设置复制权限。该准备是林级操作，成功执行一次即可。未预暂存 RODC 账户时，AD DS 配置向导可以在 Preparation Options 页面使用 Enterprise Admins 凭据自动执行 RODCPrep；采用 `Add-ADDSReadOnlyDomainControllerAccount` 预暂存账户的两阶段部署流程不会自动执行此准备，必须在预暂存前手动运行 `adprep /rodcprep`。执行该命令需要 Enterprise Admins 权限，并且必须能够联系林中每个应用程序目录分区对应的 Infrastructure Master。

运行 Windows Server 2025 的 RODC 要求域功能级别和林功能级别至少为 Windows Server 2016。RODC 所在站点的站点链接拓扑必须能够连接到运行 Windows Server 2008 或更高版本的可写 DC。RODC 的密码转发和相关复制请求由该可写 DC 处理。参见 [Microsoft Learn：AD DS 配置向导 — Preparation Options](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-ds-installation-and-removal-wizard-page-descriptions) 和 [Install a Windows Server 2012 RODC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/rodc/install-a-windows-server-2012-active-directory-read-only-domain-controller--rodc---level-200-)。

图 9-18 展示了一个示例拓扑。如果在 Active Directory 站点和服务中启用了“桥接所有站点链接（Bridge all site links）”，RODC 与可写域控制器之间就可以经过多个站点链接。例如，站点 A 中的 RODC 可以连接到站点 C 中的 Windows Server 2008 或更高版本 RWDC。

如果没有启用该选项，则需要创建一个包含站点链接 A-B 和 B-C 的站点链接桥（Site Link Bridge），或者直接在站点 B 部署一台 Windows Server 2008 或更高版本的 RWDC。

![Sample RODC deployment topology](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663423.webp)

图 9-18. RODC 部署拓扑示例

Windows XP 和 Windows Server 2003 等旧平台与 RODC 之间的兼容性由 KB 944043 提供修复。该更新只适用于这些旧版客户端和服务器；Windows Vista、Windows Server 2008 及更新版本不需要安装该更新。参见 [Microsoft Knowledge Base 944043](https://support.microsoft.com/help/944043)。

RODC 在需要立即获取单个目录对象时使用单对象复制（Replicate Single Object，RSO）。RODC 通过 LDAP Modify 向 RootDSE 的只写属性 `replicateSingleObject` 提交请求，属性值包含源 DC 的 DSA 对象 DN 和目标对象 DN；在请求值末尾加入 `SECRETS_ONLY`，即可将复制范围限制为该对象的秘密属性。参见 [MS-ADTS：replicateSingleObject](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/d3d19d15-8427-4d4d-8256-d5fb11333292)。

#### 密码复制策略

前面已经介绍过，RODC 默认不会缓存密码。这样，即使攻击者取得了 RODC 的 Active Directory 数据库副本，也不会直接从中获得已缓存的用户密码。

这种设计的代价是，账户秘密未缓存时，RODC 必须通过 WAN 联系 RWDC 完成身份验证。WAN 中断且没有其他可用的可写 DC 时，未缓存账户的用户无法通过该 RODC 登录。

密码复制策略（Password Replication Policy，PRP）就是为了解决这一问题。PRP 用于指定哪些用户和计算机账户的密码可以复制并缓存在 RODC 上，以及哪些账户不能从未缓存状态转为已缓存状态。

**允许缓存不等于已经缓存。** PRP 首先决定某个账户的秘密是否可以复制到指定 RODC；只有当账户通过该 RODC 完成适用的身份验证并触发密码缓存，或管理员显式执行预填充操作后，秘密才会实际存在于该 RODC。反过来，账户被加入拒绝列表后，策略会阻止后续缓存，但若秘密此前已经复制到 RODC，还必须执行相应的密码缓存清除操作，并确认秘密已从本地缓存中撤销。评估离线登录能力时，应同时检查“有效 PRP 是否允许”和“目标 RODC 是否已经缓存”，不能只看允许组成员身份。参见 [Microsoft Learn：AD DS Configuration Wizard Page Descriptions](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-ds-installation-and-removal-wizard-page-descriptions) 和 [Microsoft Learn：Administering the Password Replication Policy](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/rodc/administering-the-password-replication-policy)。

![RODC 密码复制策略与实际缓存过程](./image/diagrams/rodc-prp-cache-decision.svg)

*补充示意图：先判断账户在这台 RODC 上是否获准缓存，再判断秘密是否已经存在。允许列表不会自动把所有成员的密码复制过来；拒绝策略也不会自动删除此前已缓存的秘密。*

PRP 的允许与拒绝规则保存在 RODC 计算机对象的两个多值属性中：

- **`msDS-RevealOnDemandGroup`**：保存允许其密码按需复制到该 RODC 的用户或安全组，通常称为*允许列表（Allowed List）*。
- **`msDS-NeverRevealGroup`**：保存明确禁止向该 RODC 复制密码的用户或安全组，通常称为*拒绝列表（Denied List）*。它会阻止主体从“未缓存”变为“已缓存”；如果该主体的秘密此前已经缓存，单纯将其加入拒绝列表并不会立即清除本地秘密。

此外，RODC 计算机对象还提供用于查看缓存和身份验证历史的列表：

- **`msDS-RevealedList`**：这是构造属性，以更易读取的 DN-String 形式显示该 RODC 当前持有的秘密属性副本。每个值同时标识对象 DN 和被缓存的秘密属性名称；只有当缓存属性的复制元数据仍与源对象当前属性版本匹配时，该条目才会出现在列表中。因此，它反映当前仍有效的缓存秘密，不是记录所有历史密码复制事件的审计日志。底层由系统维护的 `msDS-RevealedUsers` 属性提供数据。参见 [MS-ADTS：msDS-RevealedList](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/4ffbc8e2-4701-492b-a63b-29f76ec62b15)。
- **`msDS-AuthenticatedToAccountlist`**：显示曾尝试在该 RODC 上进行身份验证的用户或计算机账户，也称为 Authenticated To 列表或 *Auth-2 列表*。它是反向链接属性，不能单独证明身份验证成功，也不能证明账户秘密已经缓存在该 RODC 上。

需要区分 `msDS-AuthenticatedToAccountlist` 与 `msDS-AuthenticatedAtDC`：后者是用户和计算机对象上的正向链接属性，记录该账户曾经在哪些 RODC 上完成身份验证；前者是 RODC 对象上的反向链接。它们不是两个可以互换的属性。参见 [MS-ADTS：msDS-AuthenticatedAtDC](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/092d1e38-6b1f-4a75-beaf-5e2a2a11dd81)。

在域中部署第一台 RODC 时，Active Directory 还会添加两个内置组：

- *Allowed RODC Password Replication Group*
- *Denied RODC Password Replication Group*

默认情况下，*Allowed RODC Password Replication Group* 会加入 `msDS-RevealOnDemandGroup`，*Denied RODC Password Replication Group* 会加入 `msDS-NeverRevealGroup`。允许组默认没有成员；拒绝组默认包含以下高权限组或账户：

- Cert Publishers
- Domain Admins
- Enterprise Admins
- Enterprise Domain Controllers
- Enterprise Read-Only Domain Controllers
- Group Policy Creator Owners
- Schema Admins
- 域级 `krbtgt` 账户

此外，RODC 的默认拒绝策略还会单独拒绝以下内置组：

- Account Operators
- Administrators
- Backup Operators
- Server Operators

这几项默认拒绝设置与 *Denied RODC Password Replication Group* 的成员列表是两个层次，不应混为一谈。评估有效策略时，应同时检查允许列表、拒绝列表及其嵌套组成员关系。**拒绝规则优先于允许规则**：即使某个账户通过组嵌套进入允许列表，只要它也属于拒绝列表，就不能将其密码复制到 RODC。不要为了方便而移除这些默认拒绝项。参见 [Microsoft Learn：Install a Windows Server RODC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/rodc/install-a-windows-server-2012-active-directory-read-only-domain-controller--rodc---level-200-)。

Windows Server 2025 的 `Add-ADDSReadOnlyDomainControllerAccount` 参数定义了预暂存 RODC 账户时使用的默认拒绝组。该默认列表包括 `Cert Publishers`、`Domain Admins`、`Enterprise Admins`、`Enterprise Domain Controllers`、`Enterprise Read-Only Domain Controllers`、`Group Policy Creator Owners`、域级 `krbtgt` 和 `Schema Admins`。RODC 的有效 PRP 以其计算机对象上的 `msDS-NeverRevealGroup` 与 `msDS-RevealOnDemandGroup` 为准；使用 `Get-ADComputer -Properties` 读取这两个属性，并通过 `Get-ADGroupMember -Recursive` 展开嵌套成员。

还需要区分 Kerberos 的两类票据操作：RODC 要在本地验证客户端并签发 TGT，需要缓存相应用户或计算机账户的秘密；若要在本地签发服务票据（TGS），还需要能够取得目标 SPN 所属服务账户的密钥。服务账户或目标计算机账户的密钥未缓存在 RODC 时，相关 TGS 请求仍需转发给可写 DC。因此，规划 PRP 时不仅要考虑用户和工作站账户，也要考虑分支机构服务器及其承载的服务账户。

PRP 必须纳入账户生命周期管理。员工入职、离职和调岗，计算机部署与退役，以及服务账户变更，都会改变各 RODC 所需缓存的账户秘密。RODC 的密码缓存策略分为三种常见模式：

- **不缓存普通账户的秘密**：

  RODC 不缓存普通用户和计算机账户的密码。此类账户的身份验证请求转交给可写 DC。该模式是默认策略，适用于外围网络等物理安全风险较高的部署。RODC 仍持有自身的计算机账户凭据和专属 `krbtgt_<RODC-number>` 密钥；未缓存账户的密码验证必须由可写 DC 完成。

- **广泛缓存账户秘密**：

  该策略允许指定范围内的账户缓存密码，减少逐账户授权工作，并提高 WAN 中断时的本地身份验证可用性。代价是 RODC 保存更多账户秘密；设备或磁盘失窃会扩大凭据暴露范围，因此该模式只适用于具备相应物理安全保护的站点。PRP 允许缓存并不会立即复制密码；账户首次通过该 RODC 完成适用身份验证，或管理员执行密码预填充后，秘密才会写入本地缓存。

- **只缓存指定账户的秘密**：

  管理员为每台 RODC 建立独立允许列表，只包含该站点确有离线身份验证需求的用户、计算机和服务账户。该模式将缓存范围限制在业务必需账户，并要求 PRP 随入职、设备部署、调岗和账户回收同步更新。用户跨站点移动时，应从原站点 RODC 的缓存策略中移除，并按新站点的离线需求更新目标 RODC 的允许列表。

##### 管理密码复制策略

Active Directory 用户和计算机（Active Directory Users and Computers，ADUC）提供了专门的属性页，用于管理 RODC 的密码复制策略，并查看已透露列表和已通过身份验证的列表。

图 9-19 展示了新 RODC 的默认设置。可以在 ADUC 中右键单击该域控制器的计算机账户，打开其属性并查看相应选项卡。

![ADUC Password Replication Policy tab](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663424.webp)

图 9-19. ADUC 中的密码复制策略选项卡

单击“添加”后，可以选择用户、组或计算机，并指定允许还是拒绝在该 RODC 上复制其密码。图 9-20 展示了添加对象时的选择界面。

![Adding to the password replication policy lists](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663425.webp)

图 9-20. 向密码复制策略列表添加对象

单击图 9-19 中的“高级”按钮，可以查看 `msDS-RevealedList` 和 `msDS-AuthenticatedToAccountlist` 列表。

高级对话框顶部的下拉列表用于切换显示的属性：

- “其密码存储在此只读域控制器上的帐户”对应 `msDS-RevealedList`。
- “曾尝试通过此只读域控制器进行身份验证的帐户”对应 RODC 对象上的反向链接 `msDS-AuthenticatedToAccountlist`；相应的正向链接 `msDS-AuthenticatedAtDC` 则保存在用户或计算机对象上。

还可以单击图 9-21 左下角的“导出”按钮，将当前列表保存为逗号分隔值（Comma-Separated Values，CSV）文件。

![Viewing the revealed list](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663426.webp)

图 9-21. 查看已透露列表

高级对话框还可以计算某个账户最终适用的密码复制策略。这在账户密码缓存行为与预期不符时尤其有用。图 9-22 展示了若干用户的“最终策略”选项卡。

ADUC 的“最终策略”选项卡按以下三种结果显示账户在该 RODC 上的有效 PRP：

- **允许（Allowed）**：该账户由 `msDS-RevealOnDemandGroup` 中的允许列表决定。
- **拒绝（显式）（Denied，Explicit）**：该账户由 `msDS-NeverRevealGroup` 中的拒绝列表明确禁止。
- **拒绝（隐式）（Denied，Implicit）**：该账户既没有出现在允许列表中，也没有出现在拒绝列表中。由于 RODC 默认不缓存账户密码，因此最终结果仍然是拒绝。

最终策略分别计算用户账户和计算机账户的密码缓存权限。

![Resultant password replication policy](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663427.webp)

图 9-22. 最终密码复制策略

##### 管理丢失的 RODC

如果 RODC 被盗，或者保存其数据库的驱动器遭到物理入侵，按照最佳实践，应立即重置所有曾在该 RODC 上缓存密码的账户密码。

可以通过 ADUC 删除 Domain Controllers OU 中对应的 RODC 计算机账户来启动这一操作。尝试删除该计算机账户时，系统会显示图 9-23 所示的对话框，并允许你选择重置用户、计算机或两者的密码。

该对话框默认只重置用户密码。计算机账户同样拥有机器密码，并使用该密码建立 Netlogon 安全通道和执行域身份验证；因此，丢失 RODC 时必须同时处理曾缓存的计算机账户密码。

重置缓存密码会使相应账户的旧凭据失效。用户需要使用新密码登录，依赖旧凭据运行的服务和计划任务也必须同步更新。执行批量重置前，应先导出受影响账户清单，并安排用户通知、服务凭据更新和计算机账户修复。

重置计算机账户密码后，相应计算机将无法再通过域身份验证。你需要逐台访问这些工作站，或者在能够集中取得其本地管理员凭据的情况下，使用 `netdom` 或 `nltest` 等工具编写脚本完成修复。

![Deleting an RODC computer account](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663428.webp)

图 9-23. 删除 RODC 计算机账户

删除丢失的 RODC 账户前，应导出受影响账户的 CSV 清单，并将其交给服务台和相关系统负责人。RODC 部署方案必须预先包含设备失窃后的密码重置、用户通知、服务凭据更新和计算机重新加入域的流程。

#### 客户端登录过程

前面介绍了 RODC 的密码缓存以及如何控制缓存范围，但还没有详细说明 RODC 如何从可写域控制器获取密码并将其保存在本地。本节将介绍密码缓存过程，以及 RODC 参与身份验证时客户端和域控制器之间的通信流程。

首先需要了解 RODC 与可写域控制器之间的一项重要区别：**每台 RODC 都拥有独立的 `krbtgt` 账户**。

为隔离单台 RODC 被攻陷后的影响，AD 为每台 RODC 创建独立的 `krbtgt_<编号>` 账户和密钥。KDC 使用相应密钥加密票据授予票据（TGT）；RODC 使用自己的专属密钥签发本地 TGT，可写 DC 则保存各 RODC 的 `krbtgt_<编号>` 账户信息，以验证这些 TGT。

要确定某台 RODC 对应的 `krbtgt` 账户，可以查看 RODC 计算机对象上的 `msDS-KrbTgtLink` 属性，或查看对应 `krbtgt_<编号>` 对象的反向链接属性。参见 [Microsoft Learn：Active Directory Accounts — RODC and KRBTGT](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-default-user-accounts)。

下面以图 9-24 中的网络拓扑为例：

- **RWDC01**：位于数据中心的可写域控制器。
- **RODC01**：位于分支机构的只读域控制器。
- **用户 Brian**：即将登录并访问服务的用户。
- **计算机 PC01**：Brian 使用的工作站。

![Sample network topology](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663429.webp)

图 9-24. 示例网络拓扑

先看计算机 *PC01* 首次通过 RODC 进行 Kerberos 身份验证的过程。假设 PC01 的计算机账户密码尚未缓存在 RODC01 上：

1. *PC01* 向 *RODC01* 发送 Kerberos 身份验证服务请求（`KRB_AS_REQ`）。
2. *RODC01* 检查本地目录，发现没有 PC01 的凭据。在本示例采用的转发路径中，客户端在 `PA-PAC-OPTIONS` 中设置 **Forward to Full DC** 位；RODC01 因此将收到的 AS-REQ 转发给可写域控制器 *RWDC01*。该标志表示应由完整 DC 处理这次初始身份验证，而不是由 RODC 使用本地秘密完成验证。
3. *RWDC01* 验证计算机账户，并生成 `KRB_AS_REP`。此时签发的 TGT 使用域级别 `krbtgt` 账户对应的密钥加密。
4. *RODC01* 将 `KRB_AS_REP` 转发给 *PC01*。可写 DC 同时在 PC01 的 `msDS-AuthenticatedAtDC` 属性中记录本次认证所使用的 RODC；相应的 RODC 计算机对象反向链接 `msDS-AuthenticatedToAccountlist` 会反映这一认证关系。
5. 身份验证成功后，*RODC01* 可以请求将 PC01 的密码复制到本地。*RWDC01* 会在可写端重新检查 PRP；只有策略允许时，才会将相应秘密复制到 RODC，并更新 RODC 的已透露列表。

可写 DC 在复制密码前重新检查 PRP，以防止已被攻陷的 RODC 篡改本地策略或伪造请求，将不允许缓存的账户秘密复制到本地。最终授权始终由可写 DC 根据 Active Directory 中保存的策略作出。

接下来，假设计算机 PC01 已经完成上述过程，用户 Brian 在该工作站上登录。此时 Brian 的密码尚未缓存在 RODC01 上：

1. Brian 在 *PC01* 上输入凭据，客户端向 *RODC01* 发送针对 Brian 的 `KRB_AS_REQ`。
2. *RODC01* 检查本地缓存，发现没有 Brian 的密码。在本示例采用的转发路径中，客户端在 `PA-PAC-OPTIONS` 中设置 **Forward to Full DC** 位；RODC01 因此将收到的 AS-REQ 转发给 *RWDC01*，由可写 DC 完成初始身份验证。
3. *RWDC01* 验证 Brian 的凭据，生成 `KRB_AS_REP`，并使用域级别 `krbtgt` 密钥加密 TGT。
4. *RODC01* 将响应转发给 *PC01*。可写 DC 同时更新 Brian 对象上的 `msDS-AuthenticatedAtDC`，记录该账户通过 RODC01 完成身份验证。
5. 身份验证成功后，RODC01 请求复制 Brian 的密码。RWDC 根据 PRP 再次判断是否允许缓存；如果允许，就复制相应秘密并更新 RODC 的已透露列表。

此时，Brian 获得的仍是由域级别 `krbtgt` 密钥加密的 TGT。RODC01 不持有域级别 `krbtgt` 密钥，因此不能在本地解密这张 TGT。Microsoft 对 RODC 的说明是：如果 TGT 由其他域控制器签发，RODC 会把相关请求转交给可写域控制器。于是，客户端随后提交包含该 TGT 的 `KRB_TGS_REQ` 时，RWDC01 负责验证 TGT、处理目标 SPN 请求并生成 `KRB_TGS_REP`，响应再沿该转发路径返回客户端。这里要区分两个状态：密码秘密后来被缓存，不会改写已经签发的 TGT；只有在后续新的 AS 交换中，RODC 才能在本地验证已缓存的凭据，并使用自己的 `krbtgt_<编号>` 密钥签发新的 RODC TGT。参见 [Microsoft Learn：Active Directory Accounts — RODC and KRBTGT](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-default-user-accounts)。

在后续身份验证中，如果 Brian 的密码仍然缓存在 RODC01 上，RODC01 就可以直接验证其凭据，并使用自己的专属 `krbtgt` 密钥签发新的 TGT。客户端之后提交这张由 RODC01 签发的 TGT 时，RODC01 能够在本地解密并验证它；能否继续在本地签发服务票据，则取决于目标服务主体是否能在该 RODC 的目录副本中解析，以及 KDC 是否具备完成该请求所需的服务密钥。

Windows Kerberos 客户端还会使用 `PA-PAC-OPTIONS` 表达对 RODC 及 PAC 处理的请求。MS-KILE 定义的三个基础标志为：Claims（bit 0）、**Branch Aware**（bit 1）和 **Forward to Full DC**（bit 2）。Branch Aware 用于标识客户端能够理解 RODC 的分支处理行为；Forward to Full DC 用于请求完整的可写 DC 处理 AS 请求。MS-SFU 在资源型约束委派场景中扩展该结构，定义 **Resource-Based Constrained Delegation**（bit 3），由 S4U2Proxy 请求使用。参见 [MS-KILE：PA-PAC-OPTIONS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/99721a01-c859-48d1-8310-ec1bab9b2838) 和 [MS-SFU：PA-PAC-OPTIONS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/aeecfd82-a5e4-474c-92ab-8df9022cf955)。

在 Branch Aware 路径中，如果 RODC 收到带有 Branch Aware 位的 `KRB_TGS_REQ`，而请求的目标服务主体（`sname`）不在该 RODC 的目录数据库中，RODC 会返回 `KDC_ERR_S_PRINCIPAL_UNKNOWN`，并附带 `STATUS_NO_SECRETS`。客户端随后向完整 DC 发送带有 Forward to Full DC 位的 AS-REQ，取得完整 DC 签发的 TGT，再把新的 TGS-REQ 直接发送给完整 DC。这是由客户端执行的回退路径，不应描述成 RODC 将同一个 TGS-REQ 透明地转发给完整 DC。参见 [MS-KILE：TGS Exchange](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/2c42487d-2572-4090-999d-0a2d73d8c946)。

该流程要求同时缓存用户密码和计算机机器密码。WAN 中断时，分支用户要通过 RODC 完成本地登录，RODC 必须同时持有用户账户和该用户工作站计算机账户的凭据。只缓存其中一方，登录流程仍需联系可写 DC，无法在断网时完成。



##### 填充密码缓存

RODC 的离线身份验证能力取决于本地密码缓存。分支站点无法稳定连接可写 DC 时，必须在部署阶段预填充所需用户、计算机和服务账户的密码，并在账户生命周期内持续维护缓存。

可以使用图 9-21 中的“预填充密码”按钮执行此操作。单击按钮后，可以在 Active Directory 中搜索用户和计算机，并选择希望预先缓存密码的对象。确认后，系统会显示类似图 9-25 的对话框。

如果预填充过程中出现错误，系统会显示类似图 9-26 的错误信息。成功预填充密码的安全主体会出现在图 9-21 所示的列表中。

**使用 repadmin 管理缓存密码**

Windows Server 2008 及更高版本附带的 `repadmin` 工具提供了多个开关，用于管理 RODC 的密码缓存和 PRP。`repadmin /prp` 可以从管理工作站或可写 DC 运行；命令中的 RODC 参数用于指定要查询或管理哪一台 RODC。`view` 等只读操作用于检查策略和缓存状态；`add`、`delete`、`move` 等修改操作必须写入可写 DC，不能尝试将 PRP 变更写入 RODC 的只读目录副本。

使用 `repadmin /rodcpwdrepl` 可以指定一个或多个用户或计算机账户，将其密码预填充到目标 RODC。源可写 Hub DC 会依据目标 RODC 的 PRP 检查每个账户；只有策略允许缓存的秘密才会复制。命令语法如下：

~~~
repadmin /rodcpwdrepl <RODC> <Hub DC> <user/computer distinguished name 1> <[user/computer distinguished name 2]...>
~~~

例如，要将用户 *bdesmond* 的密码从名为 *K8DEVDC01* 的 RWDC 复制到 *K8DEVRODC01*，可以运行：

~~~
repadmin /rodcpwdrepl K8DEVRODC01 K8DEVDC01 cn=bdesmond,cn=users,dc=k8dev01,dc=brianlab,dc=local
~~~

`repadmin /prp move` 可以将 RODC 的 Auth-2 列表（`msDS-AuthenticatedToAccountlist`）中的用户和/或计算机账户移动到指定组，并将该组加入允许列表（`msDS-RevealOnDemandGroup`）。命令语法如下：

> **操作风险**：Auth-2 列表记录的是曾尝试在该 RODC 上进行身份验证的账户，并不等于这些账户都需要在分支机构缓存密码。执行 `move` 前应先审核列表，只把确有离线登录需求且符合组织策略的账户纳入允许列表。

~~~
repadmin /prp move <RODC> <Group Name>
~~~

这里的组名使用组的 `sAMAccountName`。如果找不到指定组，工具会在域的 Users 容器下创建该组。

例如，要将 *K8DEVRODC01* 的 Auth-2 列表中的所有用户移动到 *RODC01-Allow* 组，可以运行：

~~~
repadmin /prp move K8DEVRODC01 RODC01-Allow
~~~

如果只希望移动用户或计算机，可以分别追加 `/users_only` 或 `/comps_only`。默认情况下，移动操作完成后会清理 Auth-2 列表；如需保留该列表，可以使用 `/noauth2cleanup`。

本章介绍的其他大多数 PRP 管理任务也可以通过 `repadmin` 完成。运行以下命令可以查看完整的 PRP 参数列表：

~~~
repadmin /prp /?
~~~

![Password cache prepopulation confirmation](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663430.webp)

图 9-25. 密码缓存预填充确认

![Password prepopulation errors](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663431.webp)

图 9-26. 密码预填充错误

#### RODC 与写入请求

RODC 包含大量专门的逻辑，用于处理从客户端收到的写入请求。最常见的例子是用户或计算机更改密码；其他例子还包括动态 DNS 注册，以及更新登录时间戳等属性。

##### 用户密码更改

RODC 不提供可写目录端点。用户密码变更和管理性重置由可写 DC 执行；RODC 根据客户端使用的协议转发相应请求，并按照 PRP 更新本地密码缓存。下文分别说明不同客户端和协议路径。

先看最常见的场景：用户在工作站上按下 Ctrl-Alt-Delete，然后选择“更改密码”。

Windows Vista 及更高版本的客户端通过 Ctrl-Alt-Delete 更改域账户密码时，使用 Kerberos change-password protocol。RODC 专项转发路径处理的是 Netlogon 和 SAMR 密码设置请求：Netlogon 的 `NetrServerPasswordSet` / `NetrServerPasswordSet2` 通过 `PasswordUpdateForward` 转发；SAMR 的 `SamrOemChangePasswordUser2` / `SamrUnicodeChangePasswordUser2` 则由 RODC 转发相同的 SAMR 请求给同域可写 DC。两条 RODC 转发路径不能与客户端直接使用的 Kerberos change-password protocol 混为一谈。参见 [Microsoft：Description of password-change protocols in Windows](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/password-change-mechanisms) 和 [MS-ADOD：Change User Account Password Against an RODC](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/84f88bd0-ba4d-4d27-83ec-5d6149e3390b)。

如果客户端运行的是 Windows XP 或更早版本，或者 Windows Server 2003 或更早版本，客户端会直接联系可写域控制器更改密码，RODC 不会收到此次密码更改的通知。下一次 RODC 与 RWDC 进行复制时，RODC 会删除该用户密码的本地副本。等用户下次尝试登录时，前面介绍的身份验证流程会再次尝试缓存密码，前提是 PRP 允许缓存。

安装 KB 944043 后，受支持的 Windows XP 和 Windows Server 2003 客户端可以将密码更改请求发送到 RODC，由 RODC 转发给可写 DC。该兼容路径不会另外触发密码的单对象复制；RODC 在后续目录复制中取得密码变更状态。Windows Vista 和 Windows Server 2008 及更高版本的 Kerberos 密码更改路径与此不同。

通过 LDAP 进行的密码修改同样必须由适用的可写 DC 执行，例如原书讨论的 Outlook Web Access 密码修改场景。只读副本会通过正常复制获知相应变化，并按照其缓存失效及密码复制策略处理本地旧凭据；不能仅凭客户端的修改成功响应，就认为所有 RODC 的密码缓存已经更新。

还存在一条不同的 SAMR 密码更改路径：如果客户端向 RODC 发送 `SamrOemChangePasswordUser2` 或 `SamrUnicodeChangePasswordUser2`，RODC 会将相同的 SAMR 请求转发给同域可写 NC 副本，由该副本执行密码更改。Windows 实现随后会尝试通过 Replicate Single Object（RSO）立即将更改从目标可写 DC 复制回 RODC，作为缩短缓存收敛时间的优化；若这次即时复制因暂时性错误失败，常规 AD 复制仍可在 PRP 允许的前提下传播更改。如果 PRP 不允许该账户的秘密缓存在 RODC 上，则不会因为这次密码更改而绕过策略。这个优化属于 SAMR 用户密码更改路径，不应套用到下文 Netlogon `PasswordUpdateForward` 计算机账户机器密码轮换路径。参见 [MS-SAMS：Forwarding a Password-Change Request](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sams/e173cbaf-7181-4120-8dcf-7e0a3d799d01)、[MS-SAMS：Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sams/8c9b0a00-52f7-43d7-ad0c-724fcec00d98) 和 [MS-ADOD：Change User Account Password Against an RODC](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/84f88bd0-ba4d-4d27-83ec-5d6149e3390b)。

RODC 使本地密码副本失效时，会更新对应属性的复制元数据。数据库页中残留的旧字节不再属于该属性的有效值；目录查询将该密码属性返回为 Null。

##### 补充原理：密码变更、密码重置与 PDC Emulator

密码变更（Password Change）和管理性密码重置（Password Reset）是两类不同的操作。普通密码变更需要验证当前密码以及用户的变更权限，并执行适用的密码更新约束，例如最短使用期限。管理性重置则需要执行者具备 Reset Password 等相应授权，不以知道用户旧密码为前提；它也具有相应的密码设置约束与账户状态处理。二者都不是简单写入一个普通字符串属性。

以 AD DS 的 LDAP 密码修改语义为例，unicodePwd 的变更与重置由服务端根据请求类型区分，并检查相应的扩展权限（User-Change-Password 或 User-Force-Change-Password）及受保护连接等条件。这个属性不能通过普通 LDAP 搜索读取密码值。LDAP 修改、Windows 密码界面、Kerberos 密码修改协议等可以为密码操作提供不同接口，最终仍由适用的权威账户服务实施验证和更新。

密码更新会改变账户的密码验证材料，并影响由该密码派生的长期密钥。NTLM 使用密码派生材料完成质询—响应；Kerberos 使用账户密钥加密和验证票据。密码更新不会自动撤销所有已经签发的 Kerberos 票据；票据是否仍可使用取决于票据有效期、服务端密钥状态和相应的票据验证规则。

![密码更新通知及 PDC 的辅助验证](./image/diagrams/ad-password-pdc-validation.svg)

*补充示意图：普通域用户在可写 DC A 上成功修改密码；PDC 接收优先通知，而 DC B 尚未取得新状态。后续出现密码不匹配时，DC B 可在默认条件下咨询 PDC。图中不表示所有认证都会经过 PDC，也不表示通知一定成功。*

可写 DC 在本地完成密码变更或重置后，会通过 Netlogon RPC 通知域的 PDC Emulator；正常 AD 复制同时将密码更新传播到其他 DC。另一台 DC 使用旧密码状态验证失败时，可以向 PDC 咨询新密码状态，以处理复制延迟造成的登录失败。PDC 不可达时，其他 DC 依靠正常 AD 复制取得新密码状态。

因此，“修改密码必须联系 PDC”和“修改成功后每台 DC 立即使用新密码”均不准确。PDC 的辅助验证是一种处理分布式状态差异的机制，而不是域中每次密码身份验证的唯一入口。实际行为还需考虑账户类型；例如计算机账户的密码处理与普通用户账户有不同规则。

参考：[MS-ADTS：Password Modify Operations](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/3983110d-4d24-4a59-baeb-db5b863a92c6)、[unicodePwd](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6e803168-f140-4d23-b2d3-c3a8ab5917d2)、[Microsoft：Password change processing and conflict resolution](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/password-change-processing-conflict-resolution-function)、[MS-ADTS：PDC Emulator FSMO Role](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f96ff8ec-c660-4d6c-924f-c0dbbcac1527)。

##### 计算机账户密码更改

计算机账户通过 Netlogon 安全通道定期更改机器密码。计算机已与 RODC 建立安全通道时，会向 RODC 发送 `NetrServerPasswordSet` 或 `NetrServerPasswordSet2`。RODC 通过 MS-SAMS 的 `PasswordUpdateForward` 请求，将操作转发给与其建立安全通道的同域可写 DC。可写 DC 必须承载该域的可写 NC 副本，并检查该 RODC 是否获准缓存计算机账户凭据；PRP 拒绝时，密码更新失败并将错误返回给客户端。PRP 允许时，可写 DC 将机器密码更新作为 originating update 写入目录，再通过 AD 复制传播。该路径不使用 SAMR 用户密码更改流程中的 RSO 优化。计算机尚未与 RODC 建立安全通道时，机器密码更改请求由客户端直接发送给可写 DC；预暂存账户和密码预填充用于建立后续 RODC 安全通道。参见 [MS-SAMS：PasswordUpdateForward Request](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sams/6ac9099e-406d-4cc2-8341-2869fa4ffb2c) 和 [MS-SAMS：PasswordUpdateForward 响应端规范](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sams/6cc64c4a-166e-454a-959f-9f6241c6fee4)。

##### `lastLogonTimestamp` 属性

`lastLogonTimestamp` 是具有自身更新与复制规则的目录属性，与非复制的 lastLogon 不同。它不用于精确记录每一次登录的时间。

当用户或计算机账户的凭据已缓存在 RODC、并由该 RODC 本地完成身份验证时，如果登录时间戳算法判断需要更新，RODC 不会直接在本地只读目录副本中写入 `lastLogonTimestamp`，而是向同域可写 NC 副本发送 `LastLogonTimeStampUpdatesForward` 请求。可写 DC 会根据账户 SID 定位对象，并再次检查该 RODC 是否获准缓存该对象的凭据；只有通过检查，才会按属性自身的更新算法将 `lastLogonTimestamp` 写入目录，且该更新必须作为 originating update 产生。之后，该更新通过常规 AD 复制传播到其他副本，包括发起请求的 RODC。如果凭据未缓存在 RODC、身份验证请求已转发给可写 DC，则由处理身份验证的可写 DC 按自身的登录处理逻辑更新该属性，不走上述 RODC 转发路径。这个属性有意采用节流更新机制，不能用来精确记录每一次身份验证，也不能替代安全审计日志。参见 [MS-SAMS：LastLogonTimeStampUpdatesForward Request](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sams/61916f3d-7843-40cb-a2a5-bb5cdd5367b2) 和 [MS-SAMS：LastLogonTimeStampUpdatesForward 响应端规范](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sams/33b0c6b1-22e8-497d-9a41-561c80ab7fe2)。

`LastLogonTimeStampUpdatesForward` 只负责更新登录时间戳，不参与凭据验证。可写 DC 无法联系或转发请求失败时，RODC 保留本地登录结果，时间戳更新留待后续复制处理；该请求失败不会使原本成功的身份验证失败。参见 [MS-SAMS：LastLogonTimeStampUpdatesForward Request](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sams/61916f3d-7843-40cb-a2a5-bb5cdd5367b2)。

##### 上次登录统计信息

如果按照第 16 章介绍的方法启用了上次登录统计信息跟踪，RODC 会在本地写入这些属性的更新。但与 lastLogonTimestamp 的适用转发行为不同，这些统计信息按原书所述机制在 RODC 本地处理。

##### 登录成功与失败信息

RODC 成功处理登录时，会在本地更新用户或计算机对象的 `lastLogon`、`logonCount` 和 `badPwdCount` 属性。这些属性的更改不会作为目录属性复制，也不会通过链式转发发送到 RWDC。不过，如果成功的 Kerberos 或 Netlogon 登录使 RODC 本地非零的 `badPwdCount` 重置为零，RODC 仍会按照非 PDC DC 的通用规则，尽力向 PDC Emulator 发送专门的 `ResetBadPwdCount` 请求。该请求是独立的状态通知，不是复制或转发 `badPwdCount`、`badPasswordTime` 属性本身；如果 PDC 不可达或请求失败，错误会被忽略。

RODC 在本地处理错误密码时，会更新本机目录副本中的 `badPasswordTime` 和 `badPwdCount`。这两个属性的本地计数不会作为普通目录更新复制到可写 DC；身份验证请求仍按照凭据缓存状态和认证协议由 RODC 或可写 DC 处理。

##### Netlogon 安全通道更新

计算机账户的某些属性，例如计算机名称、`dNSHostName` 和操作系统信息，会通过计算机的 Netlogon 安全通道发送给域控制器。

RODC 收到这些更新后，会将其链式转发给可写域控制器，并请求立即复制对应的计算机对象。如果该计算机的密码允许缓存在 RODC 上，请求就可以成功。

##### 复制连接对象

RODC 上的知识一致性检查器（Knowledge Consistency Checker，KCC）会在本地创建连接对象，以满足从可写 DC 向 RODC 复制目录数据的需要。这些连接对象属于 RODC 自身的入站复制拓扑，不会作为普通目录更改从 RODC 复制到其他域控制器。

##### DNS 更新

RODC 利用 DNS 协议已有的功能，将客户端引导到能够执行动态 DNS 更新的可写域控制器。

客户端准备执行动态 DNS 更新时，会先联系 DNS 服务器（本例中是 RODC），并通过查询区域的 SOA（Start of Authority，授权起始）记录，请求获取该区域的权威名称服务器信息。

当 RODC 为只读 DNS 区域生成 SOA 记录时，会尝试查找一个邻近且可达的可写域控制器。该域控制器必须运行 Windows Server 2008 或更高版本，并且同时是该区域的名称服务器。RODC 通过域控制器定位器（DC Locator）调用完成这一查找。如果找不到合适的可写域控制器，RODC 就会从可用名称服务器列表中随机选择一个非自身的名称服务器，并将其指定为 SOA 记录中的主服务器。

为了使 RODC 本地 DNS 区域的数据保持更新，RODC 会将从 SOA 记录所选主服务器复制客户端 DNS 记录的请求加入队列。这种队列处理采用尽力而为（Best Effort）方式：如果复制请求失败，RODC 不会再次为同一条记录重新排队，而是等待下一个正常复制周期获取更新。

同一条 DNS 记录在复制队列中只保留一个待处理请求；该记录尚未处理完成时，后续更新不会创建重复队列项。

默认情况下，DNS 服务的 `MaximumRodcRsoAttemptsPerCycle` 为 100，限制每个五分钟运行区间内最多尝试的单对象复制操作数；这不等于队列只在每五分钟时才处理一次。队列条目还受 `DsRemoteReplicationDelay` 的最小等待时间约束（默认 30 秒），实际处理时机取决于 DNS 服务轮询、队列状态和延迟设置。默认队列上限为 300 条记录；达到上限后，RODC 不再接受新的条目，直到队列深度降到上限以下。

`DsPollingInterval` 同时控制 DNS 服务轮询 AD 集成区域配置和处理相关复制状态的频率。调整该值会同时改变区域配置检测与 RODC DNS 对象复制的调度。

可以通过五个注册表设置控制 RODC DNS 服务复制动态更新记录的行为。它们都位于：

~~~
HKLM\System\CurrentControlSet\Services\DNS\Parameters
~~~

表 9-3 中的五项注册表设置均为 `REG_DWORD` 类型。

表 9-3. RODC DNS 注册表设置

| 注册表值 | 说明 | 单位 | 默认值 | 规范范围 |
| --- | --- | --- | --- | --- |
| `DsPollingInterval` | 控制 DNS 服务轮询 Active Directory 中 AD 集成 DNS 配置的频率。 | 秒 | `180` | `30–3600` |
| `EnableRsoForRodc` | 控制 DNS 服务是否在常规目录复制前尝试复制更新的 DNS 对象。 | 布尔值 | `TRUE` | `FALSE` / `TRUE` |
| `MaximumRodcRsoQueueLength` | RSO 队列允许包含的最大条目数；`0` 表示不限制队列长度。 | 条目 | `300` | `0–1000000` |
| `MaximumRodcRsoAttemptsPerCycle` | 每个五分钟运行区间内最多尝试的单对象复制操作数；`0` 表示不限制尝试次数。 | 条目 | `100` | `0–1000000` |
| `DsRemoteReplicationDelay` | DNS 记录进入复制队列后，至少需要等待多长时间才会被处理。 | 秒 | `30` | `5–3600` |

`DsPollingInterval` 控制 DNS 服务轮询 AD 集成区域配置的频率；`MaximumRodcRsoAttemptsPerCycle` 限制每个五分钟运行区间内的 RSO 尝试次数。两项设置控制不同的调度机制。MS-DNSP 规范允许将 `MaximumRodcRsoQueueLength` 设为 `0`，表示不限制队列长度；将 `MaximumRodcRsoAttemptsPerCycle` 设为 `0`，表示不限制尝试次数。WMI `DnsServerSetting` 类将该尝试次数参数的最小值列为 `1`，因此通过 DNS Server 管理提供程序配置时应遵循该提供程序的参数范围。参见 [MS-DNSP：DNS Server Integer Properties](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dnsp/8903e50a-9183-4a7d-9640-53f6f5a91481) 和 [DnsServerSetting class](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/dnsserverpsprov/dnsserversetting)。

`MaximumRodcRsoAttemptsPerCycle` 限制每个五分钟运行区间内的 RSO 请求数量，防止 RODC 通过大量单对象复制请求使可写 DC 承受突发负载。提高该值会增加可写 DC 的复制处理压力；调整前应评估源 DC 的处理能力和请求规模。

DNS 服务的 RSO 队列达到上限时，RODC 会停止接收新的 DNS 对象复制请求，直到队列深度降至上限以下。该限制只影响 DNS 对象的即时单对象复制，不会停止常规 AD 目录复制。

队列深度降到配置上限以下之前，新的复制请求不会加入队列。如果频繁出现这种情况，可以考虑调整 `MaximumRodcRsoQueueLength`，但应先确认队列积压是否源于 WAN 可达性、源 DNS 服务器负载或单对象复制失败，而不是单纯提高上限。

#### W32Time 服务

RODC 的 W32Time 服务承担两项独立职责：自身向上游时间源同步，以及为分支客户端提供 NTP 服务。RODC 自身按照 Windows 域时间层次与可写 DC 同步；客户端能否通过 RODC 完成时间同步，则由客户端计算机账户密码是否已缓存，以及 W32Time 时间请求链接（chaining）是否启用决定。

当 RODC 收到来自客户端的时间同步请求时，其处理方式会因 RODC 是否缓存了该客户端计算机账户的密码而有很大差异。如果 RODC 在本地缓存了该密码，就可以在本地验证并处理该客户端的时间同步请求。如果没有缓存该密码，只有在 W32Time 链接机制启用且能够联系合适的可写 DC 时，RODC 才能代理该请求；如果链接机制被禁用，未缓存密码的客户端就不能通过这台 RODC 完成时间同步。

当 RODC 收到无法自行处理的客户端请求，且时间请求链接机制已启用时，涉及以下多个步骤：

1. RODC 将请求转发到 Windows Server 2008 或更高版本的可写域控制器。
2. 可写域控制器处理该请求，使用客户端计算机的密码对其进行签署，然后将响应返回给 RODC。
3. RODC 依次接收响应并将其转发给客户端，由客户端处理该响应。

为了处理请求和响应的转发，RODC 维护一个已转发客户端时间服务请求的本地表。此表称为*链接表*( chaining table )。该表包含三个字段:

- 客户端的 IP 地址（ IPv4 或 IPv6 ）
- 来自 NTP 请求的时间戳
- 客户端的 RID

当 RODC 收到来自可写域控制器的回复时，它会根据 RID 和请求时间戳在表中搜索匹配的请求。一旦 RODC 找到匹配项，就将响应转发回源 IP。

RODC 收到可写 DC 的响应后，会使用客户端 RID 和请求时间戳查找对应的链接表项。找到匹配项时，RODC 将响应转发给该客户端；没有匹配项时，RODC 将响应视为发给自身的请求，并仅在响应使用 RODC 计算机账户密码签名时更新本地时钟，否则丢弃响应。

当前 Microsoft Windows Time Service 文档将 `ChainEntryTimeout` 的默认值列为 16 秒，且适用于所有受支持的 Windows 版本。较早参数参考中出现的 4 秒是可配置范围的下限，不应误认为另一个默认值。任何给定客户端（由客户端 IP 地址定义）在任何给定时间最多可在链接表中拥有 4 个条目；默认情况下，链接表总共最多可包含 128 个条目。如果相应上限已满且没有可清理的过期条目，新请求将被丢弃，直到链接表有额外空间为止。参见 [Microsoft Learn：Windows Time Service Tools and Settings](https://learn.microsoft.com/en-us/windows-server/networking/windows-time-service/windows-time-service-tools-and-settings) 和 [ADMX_W32Time Policy CSP：RODC parameters](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-w32time)。前者说明 W32Time 注册表参数的运行时行为及默认值，后者列出对应策略定义中的 RODC 链接参数；配置组策略时还应注意策略注册表路径与服务运行时参数路径并不相同。

链接表清理会移除超过 `ChainEntryTimeout` 的过期请求项。当前 Windows Time Service 参数文档规定了条目超时、总容量和单客户端容量，不将 75% 使用率定义为所有受支持 Windows Server 版本的统一清理阈值；本章因此只描述由超时参数控制的清理行为。

所有这些默认值均可通过多个注册表设置进行配置,如表 9-4所示。这些注册表设置位于 `HKLM\System\CurrentControlSet\Services\W32Time\TimeProviders\NtpServer` 下。

表 9-4. 链接表配置设置

| 注册表值 | 描述 | 单位 | 默认值 |
| --- | --- | --- | --- |
| `ChainDisable` | 控制是否禁用 RODC 对客户端时间请求的链接。`0` 表示禁用，`1` 表示启用。 | 布尔值 | `0` |
| `ChainEntryTimeout` | 控制链接表中条目的最长生存时间。过期条目可在下一次处理请求或响应时移除。 | 秒 | `16` |
| `ChainMaxEntries` | 控制链接表中的最大条目数。 | 条目 | `128` |
| `ChainMaxHostEntries` | 指定任何给定主机可在链接表中拥有的条目数。 | 条目 | `4` |
| `ChainLoggingRate` | 控制将成功和失败的链接尝试写入系统事件日志的时间间隔。 | 分钟 | `30` |


`ChainEntryTimeout`、`ChainMaxEntries` 和 `ChainMaxHostEntries` 分别控制链接表条目的超时、总容量和单客户端容量。Microsoft 当前 Windows Time Service 文档规定的默认值为 16 秒、128 条和每客户端 4 条。链接表容量用于限制 RODC 为待处理时间请求保留的内存。

`ChainDisable=0` 表示禁用时间请求链接，也是默认值；`ChainDisable=1` 表示启用链接。链接禁用时，RODC 仍按照域时间层次与可写 DC 同步，但未在该 RODC 缓存计算机账户密码的客户端不能通过它完成时间同步。链接启用时，RODC 会将这类客户端的时间请求转发给可写 DC。参见 [Microsoft Learn：Windows Time Service Tools and Settings](https://learn.microsoft.com/en-us/windows-server/networking/windows-time-service/windows-time-service-tools-and-settings)。

#### 应用程序兼容性

RODC 的只读目录模型会改变应用程序的目录写入、读取和复制时序。部署前应逐项验证应用程序使用的 LDAP、SAMR、RPC 和 DNS 操作，并确认应用能够处理写入引用、跨 DC 读取延迟及 WAN 中断。

尝试使用 LDAP 写入 Active Directory 的应用程序将从 RODC 收到指向可写域控制器的 LDAP 引用。只要应用程序能够*追踪*该引用,写入就会成功,并且下次 RODC 复制时,该写入将反映到本地。如果 WAN 中断,引用将失败。应用程序需要能够处理这种情况。

`RODCMode` 是 Windows Server 2008 引入的应用程序兼容性注册表值。将 `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters\RODCMode`（`REG_DWORD`）设为 `1` 时，RODC 不返回 LDAP 写入引用；它仍然拒绝目录写入。应用程序必须直接连接可写 DC 才能完成写入。该设置只用于明确要求隐藏写入引用目标的旧版应用程序兼容场景，不作为 RODC 的通用部署配置。

应用程序若假定目录写入完成后，结果会立即出现在当前连接的 DC 上，就无法正确处理 RODC 的只读行为。Windows 打印后台处理程序曾存在这一兼容性问题：服务通过 LDAP 将打印机发布到 AD，RODC 将写入请求引用到可写 DC；打印机对象尚未复制回 RODC 时，后台处理程序立即从 RODC 读取对象并判定发布失败。RODC 兼容更新修复了这一类读取时序问题。

如果应用程序使用旧版 RPC 调用来更改 Active Directory,而这些调用指向只读域控制器,那么这些 RPC 调用将会失败。要让写入操作成功,应用程序必须显式指向一台可写域控制器。只读域控制器随后会通过常规复制过程复制这些更改。

加入筛选属性集（Filtered Attribute Set，FAS）的属性不会复制到 RODC。需要读取这些属性的应用程序必须联系承载可写目录副本的 DC。FAS 在复制源端生效，源 DC 在向 RODC 复制时就会排除这些属性；RODC 不会先接收属性再删除。FAS 的设计与版本要求见《Active Directory》第 1 卷第 5 章及 [Microsoft Open Specifications：FAS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/46683629-4da3-4f0d-b5f9-4950d87f54d8)。

RODC 本身可以配置为全局编录（GC），但 Exchange 不会将 RODC 当作可写域控制器，也不能用只读 GC 替代其所需的可写目录服务。部署 Exchange 的 AD 站点必须能够访问受支持的可写 DC 和可写 GC；该站点可以同时部署 RODC，但不能只部署 RODC。Exchange 可以与 RODC 共存，但必须按 Exchange 版本的 AD 访问和 DC/GC 选择规则规划站点与网络连通性。参见 [Microsoft Learn：Planning Global Catalog Server Placement](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/planning-global-catalog-server-placement) 和 [Exchange Server：Access to Active Directory](https://learn.microsoft.com/en-us/exchange/plan-and-deploy/active-directory/ad-access)。

#### 只读域控制器( Read-Only Domain Controller ,RODC)放置注意事项

RODC 只从可写 DC 接收目录复制数据，不从其他 RODC 获取目录更新或密码缓存。RODC 之间仍可通过 DNS、客户端服务发现和其他网络服务通信；目录复制方向限制不等于网络隔离。

同一站点部署多台 RODC 时，每台 RODC 都维护独立的密码缓存，不会从另一台 RODC 获取用户或计算机密码。假设分支机构部署 RODC01 和 RODC02，Brian 的密码只缓存在 RODC01。WAN 中断且客户端选中 RODC02 时，RODC02 无法从 RODC01 取得 Brian 的密码，也无法联系可写 DC 完成远程验证，因此 Brian 无法通过 RODC02 登录。多台 RODC 提供服务器可用性冗余，不共享离线身份验证能力。要在 WAN 中断时保证用户能够登录，必须将所需用户和计算机账户的密码预填充到该站点的每一台 RODC，并持续维护各自的缓存范围。

域信任由 `trustedDomain` 对象表示，其中保存用于域间身份验证的信任秘密。RODC 不缓存信任秘密。分支用户访问受信任域中的资源时，RODC 必须联系本域可写 DC，由其使用信任密钥处理跨域 Kerberos 票据请求。即使目标资源位于同一物理站点，该请求仍依赖本域可写 DC；WAN 中断时，RODC 无法完成这类跨域票据处理。

如果将 RODC 放置在外围网络中，必须在设计阶段明确哪些应用程序需要写入 Active Directory。RODC 会将适用的 LDAP 写入请求引用到可写 DC；如果外围网络中的应用程序无法联系该可写 DC，写入就会失败。`RODCMode=1` 可以在特定兼容性或隔离设计中抑制 LDAP 写入引用，避免应用程序通过该 LDAP 写入响应收到内部可写 DC 的引用目标；它不会隐藏 DNS 或其他服务发现中公布的 DC 信息，也不会使 RODC 获得写入能力或让写入成功。只有在明确接受写入失败、且确实需要抑制引用时，才应考虑这一设置。需要写入目录的应用应保持只读，或通过经过严格防火墙和身份验证控制的专用服务路径访问可写 DC；如果安全边界不允许任何此类路径，就不能假定该应用能够在 RODC 上完成目录写入。

若要使外围网络中的成员服务器完成动态 DNS 注册，需要允许其通过 TCP 和 UDP 端口 53 联系相应的权威 DNS 服务器。域加入则是另一项操作，除了 DNS，还依赖域加入流程所需的身份验证、LDAP、SMB、RPC 等网络通信；开放 53 端口本身并不足以完成域加入。如果防火墙策略不允许成员服务器联系内部可写 DC，可以考虑在可写 DC 上预先创建计算机账户，确认该账户符合 RODC 的密码复制策略，并预先将其计算机密码复制到 RODC。具体端口与流程应按所采用的域加入方式和安全边界单独规划。

预填充计算机账户密码前，必须先在可写 DC 上创建计算机账户并设置目标计算机将使用的机器密码，再将该账户加入目标 RODC 的允许缓存策略。随后使用 `repadmin /rodcpwdrepl` 将机器密码复制到 RODC。该命令的参数依次为目标 RODC、提供密码的可写 Hub DC，以及计算机账户的 distinguished name：

```cmd
repadmin /rodcpwdrepl RODC01 RWDC01 "CN=WS01,OU=Workstations,DC=cohovines,DC=com"
```

源可写 DC 会在执行前检查目标 RODC 的 PRP；若策略不允许缓存该计算机账户的密码，该项预填充操作就会失败。完成预填充后，可以在目标计算机上使用 `netdom join` 的只读加入模式：

```cmd
netdom join <ComputerName> /domain:<DomainFQDN> /PasswordM:* /ReadOnly
```

`/PasswordM:*` 会安全提示输入预创建计算机账户的机器密码；该参数必须与 `/ReadOnly` 一起使用。`/ReadOnly` 使用预创建账户加入域，不向域控制器写入计算机账户，也不要求可写 DC；命令仍需使用 `/Domain` 指定目标域。它与执行加入操作的域用户密码不是同一个凭据。参见 [Microsoft Learn：netdom join](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-join)。

对于较新 Windows 客户端，也可以采用离线域加入（Offline Domain Join，`djoin /provision` 与 `djoin /requestODJ`）；但离线加入不会绕过 RODC 的 PRP，若客户端只能联系 RODC，仍须事先将其计算机账户秘密复制到该 RODC。

#### 管理员角色分离

可写 DC 上的本地 Administrators 成员能够控制域控制器操作系统，并通过修改目录服务配置或访问敏感系统数据影响整个域和林。因此，不能将可写 DC 的操作系统管理权限委派给不具备相应域级信任的第三方。RODC 提供独立的本地管理员委派机制，允许将该 RODC 的操作系统管理权限交给专用管理组，而不授予这些成员域级或林级管理权限。

RODC 应按已被攻陷的主机进行安全设计。若管理员使用 Domain Admins 等高权限账户登录已被攻陷的 RODC，攻击者就能窃取凭据，并利用这些凭据控制可写 DC 和目录服务。RODC 的本地管理应使用专用账户；域级管理任务应从受保护的管理工作站执行。

RODC 支持委派多个本地角色。最常配置的是本地 Administrators 角色；其他可委派角色包括：

- 管理员( Administrators )
- 用户( Users )
- 来宾( Guests )
- 远程桌面用户( Remote Desktop Users )
- 网络配置操作员( Network Configuration Operators )
- 性能监视器用户( Performance Monitor Users )
- 性能日志用户( Performance Log Users )
- 分布式 COM 用户( Distributed COM Users )
- IIS_IUSRS
- 加密操作员( Cryptographic Operators )
- 事件日志读取者( Event Log Readers )
- 证书服务 DCOM 访问( Certificate Service DCOM Access )
- 传入林信任构建者( Incoming Forest Trust Builders )
- 终端服务器许可证服务器( Terminal Server License Servers )
- Windows 2000 之前版本兼容访问( Pre-Windows 2000 Compatible Access )
- Windows 授权访问组( Windows Authorization Access Group )
- 服务器操作员( Server Operators )
- 复制器( Replicator )
- 帐户操作员( Account Operators )
- 备份操作员( Backup Operators )
- 打印操作员( Print Operators )

要在 RODC 上配置本地管理员( Administrators )角色,您既可以使用 *ntdsutil*,也可以使用 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC)工具。ADUC 只允许您通过在 RODC 计算机帐户的 `managedBy` 属性中指定用户或组来配置该角色。图 9-27 展示了这一配置。当更新后的 `managedBy` 属性复制到 RODC 后,该更改即在该 RODC 上生效。

![Configuring RODC local administrators in ADUC](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663432.webp)

图 9-27. 在 ADUC 中配置 RODC 本地管理员

如果要配置 Administrators 角色以外的角色，或者希望通过命令提示符完成此配置，则需要使用 *ntdsutil*。若要将名为 *COHOVINES\RODC01-Admins* 的组添加到 *RODC01* 上的本地 Administrators 角色，可在启动 *ntdsutil* 后运行以下命令：

1. *local roles*
2. *connections*
3. *connect to server RODC01*
4. *quit*
5. *add COHOVINES\RODC01-Admins Administrators*

更改复制到 RODC 后，RODC01-Admins 组成员将获得该服务器的本地 Administrators 权限。这项委派只授予 RODC 操作系统管理权，不会将组成员加入 Domain Admins、Enterprise Admins 或域内置 Administrators 组。

RODC 本地 Administrators 组成员拥有本机角色管理权，可以修改 Administrators 及其他本地角色的成员关系。

为每台 RODC 建立专用的本地管理员委派组，并只将不具备域级或林级管理权限的专用管理账户加入该组。使用这些账户执行 RODC 本地维护；Domain Admins、Enterprise Admins 和其他域级管理操作必须从受保护的管理工作站远程执行。RODC 管理账户不得复用域级高权限凭据，避免 RODC 被攻陷后造成域或林级凭据泄露。

#### 提升只读域控制器

将服务器提升为只读域控制器( Read-Only Domain Controller ,RODC )时,需要在提升过程中回答几个额外的问题。图 9-28 展示了提升新的 RODC 时,服务器管理器( Server Manager )向您提出的问题。

![RODC promotion options](./image/9.%20Domain%20Controllers/httpatomoreillycomsourceoreillyimages1663433.webp)

图 9-28. RODC 提升选项

其中三个问题需要特别回答。首先,可以选择性地指定一个组(或用户),将 RODC 的管理权限委派给该组或用户,如管理员角色分离一节所述。如果在提升时还不确定,可以稍后随时进行更改。接下来,可以预先配置允许在 RODC 上缓存其密码的用户组。向导会为您预先配置此列表。同样,向导会预先填充不能缓存密码的用户组列表。当然,您也可以自定义此设置。

如果希望通过 PowerShell 提升 RODC，并使用表 9-5 中列出的参数，可以使用以下命令。示例将域凭据与 DSRM 密码分别通过安全提示收集，避免将密码以明文写入脚本：

```powershell
$Credential = Get-Credential
$DSRMPassword = Read-Host "Enter the DSRM password" -AsSecureString

Install-ADDSDomainController `
    -AllowPasswordReplicationAccountName @("COHOVINES\Allowed RODC Password Replication Group") `
    -NoGlobalCatalog:$false `
    -CreateDnsDelegation:$false `
    -CriticalReplicationOnly:$false `
    -DatabasePath "C:\Windows\NTDS" `
    -DelegatedAdministratorAccountName "COHOVINES\COHO-TOK-ADC01 Delegated Admins" `
    -DenyPasswordReplicationAccountName @("BUILTIN\Administrators", "BUILTIN\Server Operators", "BUILTIN\Backup Operators", "BUILTIN\Account Operators", "COHOVINES\Denied RODC Password Replication Group") `
    -DomainName "cohovines.com" `
    -InstallDns `
    -LogPath "C:\Windows\NTDS" `
    -ReadOnlyReplica:$true `
    -SiteName "Tokyo" `
    -SysvolPath "C:\Windows\SYSVOL" `
    -SafeModeAdministratorPassword $DSRMPassword `
    -Credential $Credential
```


表 9-5. RODC PowerShell 提升参数

| 参数                                  | 描述                                                         |
| ------------------------------------- | ------------------------------------------------------------ |
| `AllowPasswordReplicationAccountName` | 允许在只读域控制器( Read-Only Domain Controller ,RODC )上缓存密码的用户或组数组。 |
| `NoGlobalCatalog`                     | `$true` 表示不将此 RODC 配置为全局编录；`$false` 表示允许其承载全局编录。 |
| `CreateDnsDelegation`                 | 指示是否应创建DNS委派。                                      |
| `CriticalReplicationOnly`             | 指示升级操作是执行所有复制还是仅执行关键复制。若将 `CriticalReplicationOnly` 设置为 `$true`,则一旦活动目录数据库的最低内容在本地完成复制,服务器将立即重启。重启后复制将继续,域控制器会尽快宣告自身可用。 |
| `DatabasePath`                        | *ntds.dit* 文件的存储位置。                                  |
| `DelegatedAdministratorAccountName`   | 被委派管理只读域控制器的用户或组。                           |
| `DenyPasswordReplicationAccountName`  | 不允许在只读域控制器上缓存密码的用户或组数组。               |
| `DomainName`                          | 要将只读域控制器提升到的域。                                 |
| `InstallDns`                          | 指示是否应在本地安装DNS服务器角色。                          |
| `LogPath`                             | 数据库事务日志文件的存储位置。                               |
| `NoRebootOnCompletion`                | 指示升级完成后是否重启服务器。若设置为 `$true`,则服务器在完成后不会重启。 |
| `SiteName`                            | 域控制器应提升到的活动目录站点( Active Directory Site )。   |
| `SysvolPath`                          | Sysvol共享的存储位置。                                       |
| `SafeModeAdministratorPassword`       | 目录服务还原模式( DS Restore Mode )的密码。                 |
| `Credential`                          | 用于访问目标域的凭据。                                       |

##### 预暂存 RODC 域控制器账户

使用 Domain Admins 账户直接提升 RODC 会把域级高权限凭据带到分支服务器。Active Directory 提供两阶段预暂存流程：管理员先使用 `Add-ADDSReadOnlyDomainControllerAccount` 创建 RODC 计算机账户并指定 `DelegatedAdministratorAccountName`，再由被委派的用户或组在目标服务器上完成附加安装。该流程将目录级准备工作与现场服务器安装分离，现场安装人员无需使用 Domain Admins 凭据。

以下命令在 *cohovines.com* 域的 Tokyo 站点中为 *COHO-TOK-ADC01* 预创建 RODC 账户。它还将提升职责委派给 COHOVINES\COHO-TOK-ADC01 Delegated Admins 组。

```
Add-ADDSReadOnlyDomainControllerAccount `
 -AllowPasswordReplicationAccountName `
@("COHOVINES\Allowed RODC Password Replication Group") `
 -DomainControllerAccountName COHO-TOK-ADC01 `
 -DomainName cohovines.com `
 -DelegatedAdministratorAccountName "COHOVINES\COHO-TOK-ADC01 Delegated Admins" `
 -SiteName Tokyo `
 -DenyPasswordReplicationAccountName `
@("BUILTIN\Administrators", "BUILTIN\Server Operators", `
 "BUILTIN\Backup Operators", "BUILTIN\Account Operators", `
 "COHOVINES\Denied RODC Password Replication Group")
```

预创建 RODC 账户后，`DelegatedAdministratorAccountName` 指定的委派用户或组成员可以在目标服务器上使用 `-UseExistingAccount` 参数运行 `Install-ADDSDomainController`，将服务器附加到预创建账户。该委派使指定用户或组成员获得这台 RODC 的本机管理员权限，并允许其完成附加；不会把他们加入 `Domain Admins` 或域内置 `Administrators` 组。目标服务器必须处于工作组状态，计算机名必须与预创建账户完全一致，不能预先加入目标域。附加时，站点、DNS/GC 选项和 PRP 等设置从预创建账户读取，不能在这一参数集中重新配置。参见 [Microsoft Learn：Install-ADDSDomainController](https://learn.microsoft.com/en-us/powershell/module/addsdeployment/install-addsdomaincontroller)。

例如，在目标服务器上使用被委派的账户执行：

```powershell
$Credential = Get-Credential
$DSRMPassword = Read-Host 'Enter the DSRM password' -AsSecureString

Install-ADDSDomainController `
    -DomainName 'cohovines.com' `
    -Credential $Credential `
    -UseExistingAccount `
    -SafeModeAdministratorPassword $DSRMPassword
```

`-UseExistingAccount` 使用专用参数集；不要在该命令中再次传入 `-ReadOnlyReplica`、`-SiteName` 或 `-DelegatedAdministratorAccountName`。这些 RODC 属性已在预创建阶段写入账户。参见 [Microsoft Learn：Install-ADDSDomainController](https://learn.microsoft.com/en-us/powershell/module/addsdeployment/install-addsdomaincontroller)。

Windows Server 2012 之前的系统使用 Active Directory 用户和计算机（ADUC）预暂存 RODC 账户：在 Domain Controllers OU 上单击右键，选择“预创建只读域控制器帐户”。Windows Server 2012 及更高版本使用 `Add-ADDSReadOnlyDomainControllerAccount`。

在 Windows Server 2008 / 2008 R2 的旧版部署流程中，可以使用 `dcpromo /UseExistingAccount:Attach` 附加预暂存账户。Windows Server 2012 及之后版本应使用前面的 `Install-ADDSDomainController -UseExistingAccount` 示例或服务器管理器向导；`dcpromo` 不再是现代 Windows Server 的部署方式。

### 9.4 小结

本章介绍可写域控制器和 RODC 的部署、虚拟化安全还原、虚拟 DC 克隆及分支机构运行模型。部署 DC 时，必须完成 AD DS 角色安装、目录提升、DNS 与站点配置，并验证数据库、事务日志和 SYSVOL 的存储布局。

虚拟化 DC 依赖 VM-Generation ID 识别虚拟机状态世代变化。检测到变化后，AD DS 会重置 Invocation ID、丢弃旧 RID 池，并对 AD DS 和 SYSVOL 执行非权威重新同步，以降低 USN 回滚风险。该机制不替代 AD DS 感知的系统状态备份，也不允许将 VM 快照作为常规恢复手段。满足 PDC Emulator、VMGenID、克隆授权和应用程序兼容性条件后，可以使用虚拟 DC 克隆流程创建具有独立身份的新 DC。

RODC 为物理安全较弱的分支机构和外围网络提供只读目录服务。其目录写入由可写 DC 执行，密码复制策略控制本地缓存的账户秘密，独立的 `krbtgt_<编号>` 密钥隔离各台 RODC 的 Kerberos TGT。部署和运维 RODC 时，必须同时规划离线登录所需的用户、计算机和服务账户缓存，以及本地管理员委派和 WAN 故障处理。

**相关章节**：域控制器所在站点、站点链接及 AD DS 复制拓扑的设计，参见[《Active Directory》第 1 卷第 6 章：站点拓扑与 Active Directory 复制](./Active%20Directory%2C%205th%20%E4%B8%AD%E6%96%87%E7%89%88%EF%BC%88%E7%AC%AC1%E5%8D%B7%EF%BC%9A%E6%A0%B8%E5%BF%83%E6%A6%82%E5%BF%B5%E4%B8%8E%E6%9E%B6%E6%9E%84%E5%9F%BA%E7%A1%80%EF%BC%89.md)；域控制器恢复与升级维护，参见[《Active Directory》第 4 卷第 18、19 章](./Active%20Directory%2C%205th%20%E4%B8%AD%E6%96%87%E7%89%88%EF%BC%88%E7%AC%AC4%E5%8D%B7%EF%BC%9A%E6%9D%83%E9%99%90%E5%AE%A1%E6%A0%B8%E4%B8%8E%E8%BF%90%E7%BB%B4%E7%BB%B4%E6%8A%A4%EF%BC%89.md)。

---

## 第 10 章 身份验证与安全协议

Active Directory 是企业网络中重要的安全基础设施。Kerberos 是其中一项关键协议，它既安全又灵活，本章将详细介绍它在 Active Directory 环境中的工作方式。

Active Directory 将 Kerberos 集成到域登录、服务发现和目录管理流程中。管理员需要掌握的配置重点包括服务主体名称（SPN）、服务账户密钥、加密类型和 Kerberos 约束委派。

本章最后还会介绍 Active Directory 提供的其他安全功能，包括身份验证机制保证（Authentication Mechanism Assurance）和托管服务账户（Managed Service Account）。

### 10.1 Kerberos

Kerberos 是 Active Directory 网络中的核心身份验证协议，支持用户登录、应用程序访问和域控制器（Domain Controller，DC）之间的安全通信。

AD DS 将 Kerberos 与目录账户、KDC 和 Windows 登录流程集成。客户端通过 DNS 和 DC Locator 定位 KDC，完成初始身份验证后取得 TGT，再使用 TGT 获取服务票据。服务账户的 SPN、长期密钥和委派配置决定服务票据能否正确签发与使用。

Kerberos 使用票据和会话密钥实现单点登录（Single Sign-On，SSO）。普通密码身份验证通过密码派生的密钥证明客户端掌握账户凭据，不会把明文密码发送给 KDC。Kerberos 还为支持相应功能的应用协议提供完整性和机密性保护；应用是否保护后续数据，由应用协议及其安全上下文配置决定。

#### 用户登录

用户在工作站按下 Ctrl-Alt-Delete 并提交域凭据后，Windows 登录流程调用 Kerberos 身份验证包，与域控制器上的 KDC 完成初始身份验证。

Kerberos 单点登录从获取*票据授予票据*（Ticket-Granting Ticket，TGT）开始。Windows 将 TGT 及其会话密钥缓存在登录会话中。客户端随后使用 TGT 获取不同服务的服务票据（Service Ticket），访问这些服务时无需再次向用户索取密码。

初始身份验证从客户端发送身份验证服务请求（Authentication Service Request，AS-REQ）开始。普通密码登录的 AS-REQ 包含预身份验证数据（Pre-authentication Data），用于证明客户端掌握该用户的长期密钥。图 10-1 展示 AS-REQ 的主要字段：

- **客户端名称（Client Name）**

  用户的账户名称。

- **服务名称（Service Name）**

  域控制器上 `krbtgt` 服务的服务主体名称（Service Principal Name，SPN）。

- **预身份验证数据（Pre-authentication Data）**

  普通密码登录时，客户端在 AS-REQ 的 `padata` 中发送 `PA-ENC-TIMESTAMP`。时间戳由账户长期密钥保护，位于预身份验证数据中，而不是 `KDC-REQ-BODY` 的独立字段。KDC 使用目录中的账户密钥解密并验证时间戳，以确认请求者掌握该密钥。Windows 域默认允许五分钟时钟偏差；时间戳用于限制请求的新鲜度，本身不是独立的防重放机制。

![身份验证服务请求数据包](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663434.webp)

图 10-1. 身份验证服务请求数据包

智能卡登录使用公钥初始身份验证（PKINIT），不使用普通密码登录的 `PA-ENC-TIMESTAMP` 路径。客户端使用智能卡等设备保护的私钥签署身份验证数据；KDC 验证签名、证书链和账户映射，并通过密钥协商或公钥保护建立 AS 回复密钥。后续 TGS 和 AP 交换仍使用对称会话密钥。

域控制器验证 AS-REQ 后，使用 AS-REP 返回 TGT。TGT 的加密部分包含客户端身份、票据时间和标志、客户端与票据授予服务共享的会话密钥，以及 Windows Kerberos 的授权数据 PAC。PAC 不是 Windows 内核访问令牌。

![身份验证服务响应数据包](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663435.webp)

图 10-2. 身份验证服务响应数据包

AS-REP 消息中的字段包括：

- **客户端名称（Client Name）**

  用户的账户名称。

- **会话密钥（Session Key）**

  这是 KDC 生成的随机会话密钥，用于后续 TGS 交换。它位于 AS-REP 单独的加密回复部分；普通密码方式下，该部分由客户端账户长期密钥保护，而不是由 krbtgt 密钥保护。

- **票据时间字段（Ticket Times）**

  AS-REP 的客户端加密回复部分包含 `flags`、`authtime`、`starttime`、`endtime`，以及适用时的 `renew-till`。Windows 域默认 TGT 最大生存期为 10 小时、最大续订期限为 7 天，实际取决于策略和票据标志。可续订的有效票据可在允许期限内续订；失效且不能续订时需重新进行 AS 交换。

- **票据授予票据（Ticket-Granting Ticket，TGT）**

  客户端将 TGT 缓存在登录会话中，并使用它请求不同服务的票据。在普通同域身份验证中，TGT 的 `enc-part` 使用本域 `krbtgt` 账户的 Kerberos 长期密钥保护。票据外层的 Realm、服务主体名称和加密类型等元数据可读取；客户端没有 `krbtgt` 密钥，不能解密 TGT 的受保护内容。

  TGT 的加密部分包含会话密钥、客户端身份、票据时间和标志，以及 PAC。PAC 携带组成员身份、SID 和适用的声明数据；目标系统根据这些授权信息和本地策略建立安全上下文或访问令牌。

客户端收到 AS-REP 后，使用初始身份验证建立的回复密钥解密客户端回复部分，检查请求随机数（Nonce）、服务名称等关联信息，并将会话密钥与 TGT 一起缓存。后续常规 TGS 交换不必重新提交用户密码。

**预身份验证的安全作用**

预身份验证要求客户端在 KDC 签发 AS-REP 前，先证明自己掌握账户对应的长期密钥。普通密码登录使用 `PA-ENC-TIMESTAMP`：客户端用密码派生的密钥保护当前时间，KDC 使用目录中的账户密钥验证。AS-REQ 不包含明文密码。

账户启用“不需要 Kerberos 预身份验证”后，KDC 会在未收到预身份验证证明的情况下返回 AS-REP。攻击者可离线猜测 AS-REP 中由用户长期密钥保护的加密部分，这就是 AS-REP Roasting。该攻击不需要对每次密码猜测都向 KDC 发起在线验证。域账户应保持预身份验证要求；兼容性问题应通过修复旧应用处理，不应关闭该保护。

`KDC_ERR_PREAUTH_REQUIRED` 表示 KDC 要求客户端补充预身份验证数据。客户端随后应按响应中的方法提示重新发送 AS-REQ；该状态本身不是密码错误，也不是最终登录失败。

#### 服务访问

客户端获得 TGT 后，就可以为所需服务请求服务票据，并透明地访问网络中的 Kerberos 服务。由于 TGT 已经证明用户通过了域身份验证，因此客户端不必再次向用户索取凭据。

支持 Kerberos 身份验证的服务，有时称为 *Kerberos 化服务（Kerberized Service）*。它们可以是网络中的各种服务，例如文件服务器、打印服务器、网站和数据库。实际限制在于应用程序是否支持 Kerberos 身份验证。客户端使用*服务主体名称*（Service Principal Name，SPN）标识自己要访问的服务。

##### 服务主体名称

用户账户可以使用用户主体名称（User Principal Name，UPN）作为登录名称；服务则使用服务主体名称（Service Principal Name，SPN）标识。客户端请求服务票据时，将目标 SPN 放入 TGS-REQ 的服务名称字段。

SPN 由服务类和主机名组成，基本格式为：

~~~
service/host
~~~

服务部分是客户端与服务实现约定的名称，例如文件共享使用 `cifs`。主机名可以使用短名称或完全限定域名（Fully Qualified Domain Name，FQDN）。客户端构造的 SPN 必须与服务账户上注册的 SPN 完全匹配；客户端会以短名称和 FQDN 访问同一服务时，应分别注册对应 SPN。

名为 *WEB01.cohovines.com* 的 Web 服务器在 Active Directory 中注册以下 SPN：

- `http/WEB01`
- `http/WEB01.cohovines.com`

SQL Server 等服务会在 SPN 中包含端口号。名为 *DB01.cohovines.com*、监听 TCP 1433 的 SQL Server 注册以下 SPN：

- `MSSQLSvc/DB01:1433`
- `MSSQLSvc/DB01.cohovines.com:1433`

理解 SPN 时需要记住：其中的服务部分和主机名部分本质上都是由客户端和服务端约定的标识。客户端构造的 SPN 只要与服务器在 Active Directory 中注册的 SPN 相匹配即可。

SPN 保存在 Active Directory 对象的多值属性 `servicePrincipalName` 中。用户、计算机和托管服务账户都具有该属性。服务的 SPN 必须注册在实际运行该服务的账户上：

- 如果应用程序以普通用户账户或托管服务账户运行，SPN 应注册在对应账户对象上。
- 如果应用程序以 *Local System* 或 *Network Service* 身份运行，SPN 应注册在计算机账户对象上。

可以使用 ADSI Edit 或 Active Directory 用户和计算机中的属性编辑器，将 SPN 添加到目标对象的 `servicePrincipalName` 属性。也可以使用命令行工具 `setspn.exe`。

`setspn.exe` 的一个优势是：在注册 SPN 之前，可以先检查目录中是否已经存在重复项。`-S` 会在添加前执行重复检查；默认搜索范围是当前域。由于 SPN 应在林范围内保持唯一，如果需要在注册前检查整个林，应同时使用 `-F`。例如，SQL Server 运行在服务器 *DB01* 上，并使用域账户 *COHOVINES\svc.DB01SQL*，可以运行以下命令：

~~~
setspn -F -S MSSQLSvc/DB01:1433 COHOVINES\svc.DB01SQL
setspn -F -S MSSQLSvc/DB01.cohovines.com:1433 COHOVINES\svc.DB01SQL
~~~

此外，`setspn.exe` 还可以删除 SPN、搜索现有 SPN，或检查整个林中是否存在重复的 SPN。例如，`setspn -X -F` 可执行林范围的重复项检查；`setspn -Q -F <SPN>` 可在林范围查询指定 SPN。完整参数列表请参阅 [Microsoft：setspn 命令参考](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/setspn)。

重复 SPN 会使 KDC 无法唯一确定服务账户，并导致服务票据请求失败。林范围的唯一性要求和重复项检测方法见 [Microsoft：SPN 和 UPN 唯一性](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/spn-and-upn-uniqueness)。

##### 服务票据

当用户首次访问某项服务时，客户端会在票据授予服务请求（Ticket-Granting Service Request，TGS-REQ）中请求相应的服务票据。图 10-3 展示了 TGS-REQ 消息的主要字段：

- **服务主体（Service Principal）**

  用于唯一标识客户端希望访问的服务的 SPN。

- **客户端名称（Client Name）**

  用户的账户名称位于 TGS-REQ 携带的认证器（Authenticator）中，由 TGT 会话密钥保护。

- **时间戳（Timestamp）**

  认证器包含时间戳及微秒字段，由 TGT 会话密钥保护。接收方检查允许的时钟偏差及适用的重放检测条件。

- **票据授予票据（Ticket-Granting Ticket，TGT）**

  请求包含 TGT 及由其会话密钥保护的认证器。KDC 解密 TGT 的受保护部分，检查票据条件，再验证认证器及其与请求体绑定的校验和，然后按适用策略处理服务票据请求。

![票据授予服务请求数据包](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663436.webp)

图 10-3. 票据授予服务请求数据包

域控制器收到 TGS-REQ 后，首先尝试将服务名称与 Active Directory 中的 `servicePrincipalName` 属性值匹配。这个过程分为两步：先执行标准搜索，查找显式注册的 SPN；如果没有找到显式匹配项，再检查是否存在隐式匹配。

每个具有一个或多个 `HOST` 服务 SPN 的账户，例如 `HOST/SRV01.cohovines.com`，都会通过隐式映射自动获得一组额外的 SPN。这样做是为了减少目录中的重复数据。如果没有这种隐式映射，表 10-1 中列出的 52 个 SPN 就需要重复存储在 Active Directory 的每一个计算机账户上。

隐式 SPN 映射由配置命名上下文（Configuration Naming Context，NC）中 `CN=Directory Service,CN=Windows NT,CN=Services` 对象的 `sPNMappings` 属性定义。管理员可以修改该属性，为 `HOST` 或其他服务名称配置隐式映射。

SPN 查找产生以下三种结果：

- 找到唯一匹配项，可以继续签发服务票据。
- 找到多个匹配项，即林中存在重复的 `servicePrincipalName` 值。此时会返回错误，因为 Active Directory 无法确定应使用哪个对象。
- 没有找到匹配项。此时同样会返回错误。

表 10-1 列出默认 `sPNMappings` 中隐式映射到 `HOST` 的 52 项服务类。隐式映射由 Configuration 命名上下文中的 `sPNMappings` 属性定义；管理员可以修改该属性，因此实际林中的映射集合以目录中的属性值为准。排查 SPN 时，应读取目标林的 `sPNMappings`，并按 Microsoft 定义的映射规则判断。参见 [Microsoft：sPNMappings 属性](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada3/9e3f418e-9b1b-4a31-a88a-71336d811f65) 和 [MS-DRSR：MapSPN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/77063286-8864-438e-9a71-74e1efac2a9e)。

表 10-1. 隐式 HOST SPN 映射

以下映射由 `sPNMappings` 属性定义。域中的实际映射以该属性值为准。

| `alerter` | `fax` | `plugplay` | `schedule` |
| --- | --- | --- | --- |
| `appmgmt` | `http` | `policyagent` | `scm` |
| `browser` | `ias` | `protectedstorage` | `seclogon` |
| `cifs` | `iisadmin` | `rasman` | `snmp` |
| `cisvc` | `messenger` | `remoteaccess` | `spooler` |
| `clipsrv` | `msiserver` | `replicator` | `tapisrv` |
| `dcom` | `mcsvc` | `rpc` | `time` |
| `dhcp` | `netdde` | `rpclocator` | `trksvr` |
| `dmserver` | `netddedsm` | `rpcss` | `trkwks` |
| `dns` | `netlogon` | `rsvp` | `ups` |
| `dnscache` | `netman` | `samss` | `w3svc` |
| `eventlog` | `nmagent` | `scardsvr` | `wins` |
| `eventsystem` | `oakley` | `scesrv` | `www` |

如果 TGS-REQ 中的服务名称通过了检查，域控制器就会验证 TGT，例如确认它没有过期，然后继续为客户端签发服务票据。服务票据通过票据授予服务响应（Ticket-Granting Service Reply，TGS-REP）消息返回，如图 10-4 所示。

![票据授予服务响应数据包](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663437.webp)

图 10-4. 票据授予服务响应数据包

TGS-REP 包含以下字段：

- **服务主体（Service Principal）**

  这是服务票据所针对的 SPN。客户端可从加密回复部分确认目标服务；票据外层的服务主体名称也可见。

- **票据时间字段与 Nonce（Ticket Times and Nonce）**

  TGS-REP 的客户端加密回复部分包含 `nonce`、`authtime`、`starttime`、`endtime`，以及适用时的 `renew-till` 和票据标志。`nonce` 将回复与请求关联；时间字段定义票据的有效期和续订窗口。这里不是一个名为 `Timestamp` 的单独字段。

- **服务会话密钥（Service Session Key）**

  这是 KDC 为客户端与目标服务生成的新的会话密钥。它由 TGT 会话密钥或请求中提供的适用子会话密钥保护。

- **服务票据（Service Ticket）**

  客户端向服务出示的 Kerberos 凭据。服务票据的加密部分由目标 SPN 对应的服务账户长期密钥保护，包含客户端身份、服务会话密钥、票据时间和标志。客户端没有服务账户密钥，不能解密该部分；目标服务使用自己的密钥解密。目标 SPN 同时出现在票据外层。

  Windows 域服务票据携带由 KDC 根据目录授权数据和适用策略生成的 PAC，而不是访问令牌的副本。服务依据 PAC 建立本机安全上下文，再执行资源授权检查。服务票据具有独立有效期；过期后，客户端必须取得新的服务票据。

#### 应用程序访问

客户端取得服务票据和服务会话密钥后，使用该密钥生成新的认证器，并将两者封装进 AP-REQ。服务使用自身长期密钥解密票据，再使用票据中的会话密钥验证认证器，以确认客户端掌握相应凭据。应用协议负责承载 AP-REQ：HTTP Negotiate 将其放在 `Authorization` 请求头中，LDAP 则在 SASL GSS-SPNEGO 或 Kerberos Bind 中传递。

##### Authenticator 中的附加授权数据

Kerberos 服务票据的 `EncTicketPart.authorization-data` 与 AP-REQ Authenticator 中的 `authorization-data` 是两个不同字段。前者承载票据授权信息，例如 PAC；后者承载 Windows KILE 在 AP 交换中使用的平台特定数据。

MS-KILE 的 AP Exchange 定义了以下 Authenticator 附加授权数据类型：`KERB_AUTH_DATA_TOKEN_RESTRICTIONS`（141）、`KERB_AUTH_DATA_LOOPBACK`（142）、`AD-AUTH-DATA-AP-OPTIONS`（143，用于 Channel Binding 等 AP 选项）和 `KERB_AUTH_DATA_CLIENT_TARGET`（144）。

MS-KILE 50.0（2026 年 11 月 10 日发布）还定义了 `AD-IF-RELEVANT` 容器中的 `ad-type 145`。该类型保留给只能在客户端与服务端位于同一台计算机时解释的实现专用数据；其他实现不得填充该类型，服务端在客户端不是本机时必须忽略它。MS-KILE 产品行为附录指出，未安装 [CVE-2026-85844](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-85844) 更新的 Windows 8 至 Windows 11 26H2，以及 Windows Server 2012 至 Windows Server 2025，不会设置该条目。分析本机回环身份验证时，应区分 Authenticator 中的本机实现数据与票据中的 PAC。参见 [MS-KILE：AP Exchange](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b15648e2-439a-4d04-b8a2-2f34c45690f9)、[MS-KILE：Appendix A Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/1163bb03-7035-433e-b5a4-802247262d18) 和 [MS-KILE 50.0 发布记录](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/)。

Kerberos 支持*相互身份验证（Mutual Authentication）*。客户端在 AP-REQ 中请求相互身份验证时，服务返回 AP-REP，并使用票据会话密钥保护认证器对应的时间信息及可选子密钥。客户端验证 AP-REP 后，确认服务端掌握票据会话密钥。应用是否执行相互身份验证，由所使用的协议和安全上下文选项决定。

##### 票据结构：外层字段与加密部分

Kerberos 票据并不是一个完全不透明的二进制块。RFC 4120 将票据定义为外层结构和一个加密的 `EncTicketPart`。理解这两个层次，可以解释为什么客户端能读取目标服务名称，却不能直接读取票据中的客户端身份、会话密钥和 PAC。

**Ticket 外层结构**

| 字段 | 是否可直接读取 | 含义 |
| --- | --- | --- |
| `tkt-vno` | 是 | Kerberos 协议版本，当前为版本 5。 |
| `realm` | 是 | 票据目标服务所属的 Realm。 |
| `sname` | 是 | 目标服务主体名称（SPN 对应的 Kerberos 主体）。 |
| `enc-part` | 加密内容不可读；加密类型等封装元数据可见 | 加密后的 `EncTicketPart`。普通 TGT 使用 `krbtgt` 密钥，Referral TGT 使用相应域间信任密钥，服务票据使用目标服务账户密钥。 |

**EncTicketPart 加密内容**

| 字段 | 含义 |
| --- | --- |
| `flags` | 票据标志，例如 `FORWARDABLE`、`RENEWABLE`、`INITIAL` 和 `OK-AS-DELEGATE`。 |
| `key` | KDC 为客户端与票据接收方生成的会话密钥。 |
| `crealm` / `cname` | 客户端所属 Realm 与客户端主体名称。 |
| `transited` | 跨 Realm 票据经过的 Realm 路径信息；同 Realm 票据不包含跨域路径。 |
| `authtime` / `starttime` / `endtime` / `renew-till` | 初始身份验证时间、开始生效时间、当前票据过期时间和可续订期限；部分字段按协议条件可省略。 |
| `caddr` | 可选的客户端网络地址信息。 |
| `authorization-data` | 授权数据字段；Windows KDC 在适用的域票据中通过 `AD-IF-RELEVANT` 容器承载 PAC。 |

还要区分两个同名但用途不同的加密部分：`AS-REP`/`TGS-REP` 自身的 `enc-part` 是发给客户端的加密回复，负责把会话密钥等信息交给客户端；其中嵌套的 `ticket.enc-part` 则面向 TGS 或目标服务，保护票据本身。客户端能解开 KDC 回复部分，不代表它也能解开 TGT 或服务票据。

参考：[RFC 4120：The Kerberos Network Authentication Service (V5)](https://www.rfc-editor.org/rfc/rfc4120)。

#### 登录和服务访问摘要

图 10-5 总结了用户登录工作站并访问网络服务的 Kerberos 流程：

1. 客户端发送 AS-REQ，普通密码预身份验证使用账户长期密钥保护时间戳，而不是传输密码本身。
2. KDC 验证请求并返回 AS-REP，其中包括 TGT 和独立的客户端加密回复部分。客户端缓存 TGT 及其会话密钥。
3. 客户端通过 TGS-REQ 提交目标 SPN、TGT 和由 TGT 会话密钥保护的认证器。
4. KDC 验证请求，生成目标服务票据与新的服务会话密钥，通过 TGS-REP 将两者分发给客户端。
5. 客户端通过 AP-REQ 向服务提交服务票据与新的认证器。服务验证身份和凭据，处理 PAC，再进行资源授权。
6. 若客户端要求相互身份验证，服务通过 AP-REP 证明对会话密钥的持有。

![Kerberos 消息流摘要](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663438.webp)

图 10-5. Kerberos 消息流摘要

Kerberos 单点登录依赖缓存的票据及其对应的会话密钥，而非单独一张 TGT。在有效期和策略允许的范围内，客户端使用同一组 TGT 凭据获取不同服务的票据；已有可用服务票据时，可以不再联系 KDC 而直接发起新的 AP 交换。

##### 补充原理：从密钥分配理解 Kerberos

Kerberos 的密钥分配由 KDC 完成。客户端和每个服务分别与 KDC 共享长期密钥；KDC 使用这些长期密钥保护同一个随机会话密钥的不同副本，使客户端和目标服务在不交换长期密钥的情况下取得共同会话密钥。票据加密部分只由目标接收方解密，客户端负责保存并转交票据。

以下以普通同域密码身份验证为例，暂不考虑跨域、RODC、PKINIT、用户到用户身份验证或委派等扩展。假设用户 Alice 在 EXAMPLE.TEST 域的 CLIENT01 上登录，并访问 FILE01.example.test 上的 SMB 文件共享。

**参与者与信任关系**

- 客户端（Client）：代表 Alice 进行身份验证。Windows 由 LSA 中的 Kerberos 身份验证包负责协议交换，并在相应登录会话中缓存 TGT、服务票据和会话密钥。
- 密钥分发中心（Key Distribution Center，KDC）：运行于域控制器上，以 AD DS 的账户数据库作为密钥及身份信息来源。身份验证服务（AS）和票据授予服务（TGS）是 KDC 的两个逻辑职能，并不要求两台不同的服务器。
- 应用服务（Application Service）：本例为 FILE01 的 SMB 服务，对应 SPN `cifs/FILE01.example.test`。该 SPN 注册在 FILE01 计算机账户或实际承载 SMB 服务身份的账户上；HOST 隐式映射按 `sPNMappings` 规则解析。

客户端和服务都信任 KDC。双方不必预先为每一对用户与服务配置共享密钥。

**五类密钥**

下表中的符号只是教学记号，并非协议字段名。

| 符号 | 密钥含义 | 普通场景中的持有者 | 用途 |
| --- | --- | --- | --- |
| K_user | 用户账户长期密钥 | 客户端、KDC | 普通密码预身份验证及保护 AS 回复 |
| K_krbtgt | 本域 krbtgt 长期密钥 | 本域 KDC | 保护 TGT 的加密部分 |
| K_service | 目标服务账户长期密钥 | KDC、目标服务安全上下文 | 保护服务票据的加密部分 |
| K_c,tgs | TGT 会话密钥 | 客户端、KDC | TGS 请求的持有证明及回复保护 |
| K_c,s | 服务会话密钥 | 客户端、服务；签发时由 KDC 生成 | AP 交换与应用安全上下文 |

长期密钥由账户凭据和所选加密类型决定，在账户密钥轮换前保持不变。会话密钥由 KDC 在票据签发过程中随机生成。RC4-HMAC Kerberos 密钥与 NT 密码哈希相关；AES Kerberos 密钥则通过密码、盐值和密钥派生算法生成。明文密码、NT 哈希、Kerberos 长期密钥和随机会话密钥属于不同数据。

![Kerberos 的密钥与票据保护关系](./image/diagrams/kerberos-key-relationships.svg)

*补充示意图：同一个会话密钥分别置于面向客户端的加密回复和面向票据接收方的加密部分。*

**第一阶段：AS 交换——获得 TGT 及其会话密钥**

客户端登录后取得面向本域票据授予服务的 TGT，其服务主体为 `krbtgt/EXAMPLE.TEST@EXAMPLE.TEST`。

1. 客户端构造 AS-REQ，描述客户端主体、目标主体、期望的票据时间、支持的加密类型和随机数（Nonce）等。在普通密码预身份验证中，客户端使用 K_user 保护当前时间。
2. KDC 要求预身份验证而首次 AS-REQ 未携带相应数据时，返回 `KDC_ERR_PREAUTH_REQUIRED` 和可用的预身份验证机制提示。客户端根据提示重新构造 AS-REQ；该响应表示交换尚未完成，不表示密码错误。
3. KDC 验证预身份验证数据、时间和账户策略，生成随机的 K_c,tgs。
4. AS-REP 返回两个不同的结构：TGT 的加密部分由 K_krbtgt 保护，面向客户端的独立回复部分由 K_user 保护（这里仅考虑密码场景）。两者包含同一个 K_c,tgs。
5. 客户端用初始身份验证的回复密钥打开自己的回复部分，检查 Nonce 等信息，缓存 TGT 和 K_c,tgs。它不需要解密 TGT。

双重封装解决的是密钥分发问题。如果只把 K_c,tgs 放入 TGT，客户端无法读取；如果只把它交给客户端，TGS 将来就无法从票据恢复密钥。采用不同长期密钥分别保护同一个随机值，双方即可取得共同的会话密钥，而无需交换各自的长期密钥。

**Windows 登录会话、TGT 缓存与访问令牌**

在 Windows 域登录过程中，Winlogon 负责交互式登录流程，LSA 中的 Kerberos 身份验证组件负责相应的 Kerberos 交换。KDC 验证身份并签发 TGT 后，客户端将 TGT 及其会话密钥保存在相应的登录会话凭据缓存中。后续访问服务时，Kerberos 客户端可以在该登录会话中复用票据，或按需向 KDC 申请服务票据。

Kerberos 票据、PAC 和 Windows 访问令牌属于三个不同层次：

- **TGT / Service Ticket**：Kerberos 协议凭据，用于向 KDC 或目标服务证明身份。
- **PAC**：随 Windows Kerberos 票据传递的授权数据，包含用户和组等信息。
- **访问令牌（Access Token）**：Windows 在本机安全上下文中建立的安全对象，供本地访问检查使用。

KDC 不会向客户端发送已经构建好的 Windows 访问令牌。Kerberos 凭据缓存保存 TGT、服务票据和会话密钥；访问令牌由 Windows 本机安全组件根据登录结果及 PAC 等授权数据建立。`klist` 显示当前登录会话的 Kerberos 票据，`whoami /groups` 显示当前进程访问令牌中的组 SID。

**第二阶段：TGS 交换——为指定服务分配会话密钥**

用户访问文件共享时，客户端根据目标名称构造 SPN，并先检查登录会话中是否已有可用服务票据。没有可用票据时，客户端发送 TGS-REQ。请求的 `padata` 中包含面向 TGS 的 AP-REQ，其中携带 TGT 和认证器；认证器由 K_c,tgs 保护，并通过校验和绑定本次 TGS 请求体。

KDC 用 K_krbtgt 打开 TGT，恢复 K_c,tgs，再验证认证器、请求体绑定、票据时间和适用策略。这证明请求者掌握与票据相配的会话密钥，而不只是复制了票据外壳。KDC 在这个阶段不必再用 Alice 的长期密钥进行解密。

KDC 解析目标 SPN，确定对应服务账户的长期密钥，并生成新的 K_c,s。TGS-REP 同样包含两个独立结构：

- 服务票据的加密部分使用 K_service 保护，其中包含 K_c,s、客户端身份和票据有效期。Windows 域服务票据按适用 KILE 规则携带 PAC。
- 客户端回复部分使用 K_c,tgs（或请求中提供的适用子会话密钥）保护，其中也包含 K_c,s。

此时客户端取得了 K_c,s，却不知道 K_service；目标应用服务尚未参与交换。KDC 已经准备好让双方安全地取得同一个服务会话密钥。

**第三阶段：AP 交换——向应用服务证明身份**

客户端使用 K_c,s 生成新的认证器，并将认证器与服务票据封装到 AP-REQ。SMB、HTTP/SPNEGO 等应用协议负责承载该请求。

服务使用 K_service 解密服务票据并恢复 K_c,s，再验证认证器的客户端身份、时间戳和重放状态。通过验证后，服务确认请求方掌握该票据对应的会话密钥；仅复制服务票据不能通过认证器验证。

若要求相互身份验证，服务返回 AP-REP，以票据会话密钥保护与客户端认证器对应的时间和微秒字段等数据。客户端验证回复后，可以确认对端持有相应会话密钥。应用随后可按协议建立支持完整性保护、机密性保护或子密钥的安全上下文，但 Kerberos 身份验证成功不代表所有后续应用数据必然加密。

![AS、TGS、AP 三次交换的完整流程](./image/diagrams/kerberos-as-tgs-ap-flow.svg)

*补充示意图：AS/TGS 交换发生在客户端和 KDC 之间，AP 交换发生在客户端与应用服务之间。省略可选预身份验证协商及子密钥。*

**Kerberos 消息、票据与认证器**

| 名称 | 作用 |
| --- | --- |
| AS-REQ / AS-REP | 初始身份验证及获取 TGT 凭据 |
| TGS-REQ / TGS-REP | 使用已有票据凭据请求目标服务票据 |
| TGT | 面向票据授予服务的票据 |
| Service Ticket | 面向指定应用服务的票据 |
| Authenticator | 对票据会话密钥的本次持有证明 |
| AP-REQ / AP-REP | 向目标服务进行身份验证以及按需执行相互身份验证 |

票据在有效期内可以重复使用；每次新的 AP 交换都必须生成新的认证器。认证器时间戳用于检查新鲜度，接收方的重放缓存用于识别重复认证器，Nonce 用于将 KDC 回复与对应请求关联。三者承担不同职责。票据外层元数据可以读取，`enc-part` 的内容仍由目标接收方的长期密钥保护。

**PAC、访问令牌和资源权限**

特权属性证书（Privilege Attribute Certificate，PAC）是 Microsoft Kerberos 扩展定义的授权数据结构。Windows 将 PAC 放入 Kerberos 票据的 `AuthorizationData`，并通过 `AD-IF-RELEVANT` 容器承载。PAC 不是 X.509 证书，也不是 Windows 内核中的访问令牌。

**PAC 的主要缓冲区**

PAC 由多个带类型标识的缓冲区（PAC_INFO_BUFFER）组成。缓冲区组合由票据类型、身份验证场景和启用的 Windows 功能决定。下表列出理解域身份与授权所需的主要缓冲区：

| PAC 缓冲区 | `PAC_INFO_BUFFER.ulType` | 主要内容与适用场景 |
| --- | ---: | --- |
| `PAC_LOGON_INFO` | `0x00000001` | 核心登录授权信息，包括用户 SID、主组、组 RID、额外 SID、资源组及账户信息。 |
| `PAC_CLIENT_INFO` | `0x0000000A` | 客户端账户名称与初始身份验证时间，用于将 PAC 身份与票据客户端信息关联。 |
| `PAC_DELEGATION_INFO` | `0x0000000B` | 承载 `S4U_DELEGATION_INFO`，记录 S4U2Proxy 的目标服务及经过的委派服务；仅在相关委派场景中出现。 |
| `PAC_UPN_DNS_INFO` | `0x0000000C` | UPN、DNS 域名及相关标志。 |
| `PAC_CLIENT_CLAIMS_INFO` / `PAC_DEVICE_CLAIMS_INFO` | `0x0000000D` / `0x0000000F` | 适用动态访问控制场景中的用户声明或设备声明。 |
| `PAC_DEVICE_INFO` | `0x0000000E` | 与设备身份和设备组有关的授权数据。 |
| `PAC_SERVER_CHECKSUM` | `0x00000006` | Server Signature；在 TGS 交换签发的服务票据 PAC，以及 AP-REQ 所使用的服务票据 PAC 中必须存在；其他 PAC 不包含。 |
| `PAC_PRIVSVR_CHECKSUM` | `0x00000007` | KDC Signature，即对 Server Signature 的反签名；在 TGS 交换签发的服务票据 PAC，以及 AP-REQ 所使用的服务票据 PAC 中必须存在；其他 PAC 不包含。 |
| `PAC_TICKET_CHECKSUM` | `0x00000010` | Ticket Signature；校验排除 PAC 授权数据后的票据部分。MS-PAC 的 PAC_INFO_BUFFER 结构规定，TGS 交换签发的服务票据 PAC 必须包含一个该类型缓冲区，非 TGS 场景的 PAC 不包含该缓冲区；签名生成章节另以 **SHOULD** 说明未使用 `krbtgt` 或信任账户密钥加密的票据应包含该签名。 |
| `PAC_ATTRIBUTES_INFO` | `0x00000011` | PAC 属性标志，包括 `PAC_WAS_REQUESTED` 与 `PAC_WAS_GIVEN_IMPLICITLY`；Windows KDC 在 TGT PAC 中使用该缓冲区。 |
| `PAC_REQUESTOR_SID` | `0x00000012` | TGT 中的请求者 SID；Windows KILE 在后续 TGS 交换中用它检查 TGT 请求者与账户身份是否匹配。 |
| Extended KDC Checksum | `0x00000013` | Extended KDC Signature；对整个 PAC 计算校验值。PAC_INFO_BUFFER 结构规定，TGS 交换签发的服务票据 PAC 必须包含一个该类型缓冲区，非 TGS 场景的 PAC 不包含该缓冲区；签名生成章节另以 **SHOULD** 说明未使用 `krbtgt` 或信任账户密钥加密的票据应包含该签名。 |
| `PAC_REQUESTOR_GUID` | `0x00000014` | 发起 PAC 请求的安全主体 GUID；是否出现取决于相应实现和票据场景。 |

这里的 `ulType` 是 `PAC_INFO_BUFFER` 用来标识缓冲区类型的字段。它与签名缓冲区内部 `PAC_SIGNATURE_DATA.SignatureType` 的含义不同：前者说明“这是哪一种 PAC 缓冲区”，后者说明“使用哪一种校验算法”。两者即使出现相同数值，也不能互相替代。

`PAC_REQUESTOR_SID` 与 PAC 中表示用户身份的 SID 承担不同职责：

- `PAC_REQUESTOR_SID` 保存**发起票据请求的安全主体 SID**。普通 AS 登录中，它与 TGT `cname` 对应账户的 SID 相同；S4U 委派场景中，请求者是代表用户请求票据的委派服务，因此该 SID 与票据中的用户客户端身份不同。
- Windows KILE 规范规定，KDC 应将 `PAC_REQUESTOR_SID` 放在 TGT 中，包括 Referral TGT 和发给 RODC 的 TGT。收到后续 TGS 请求时，如果客户端属于当前 KDC 所在 Realm，KDC 会检查**请求中用于证明客户端身份的 TGT**：解析该 TGT 的 `cname`，并确认对应账户 SID 与 TGT PAC 中的 `PAC_REQUESTOR_SID` 相同；不匹配时返回 `KDC_ERR_TGT_REVOKED`。这里检查的是 TGS 请求所携带的 TGT，而不是把 S4U2Self/S4U2Proxy 中用户的 evidence ticket `cname` 与委派服务的请求者 SID 直接比较。参见 [MS-KILE：TGS Exchange](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/2e5dcf34-4b51-44a0-b45a-277ed616ca39) 和 [MS-PAC：PAC_REQUESTOR_SID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c34adc61-80e1-4920-8923-22ef5054c4b2)。
- `PAC_REQUESTOR_SID` **不是组成员关系清单，也不负责逐项验证 `GroupIds` 或 `ExtraSids` 是否真实**。它绑定的是票据请求者与账户身份，不能替代 PAC 签名，也不能证明 PAC 中每个授权 SID 都来自当前目录组成员关系。
KILE 要求 KDC 为 TGS 请求签发普通服务票据时（跨 Realm TGT 除外）执行 Domain Local Group Membership 处理。完成该处理后，KDC 必须从新服务票据的 PAC 中移除 `PAC_REQUESTOR_SID` 和 `PAC_ATTRIBUTES_INFO` 结构。因此，不能因为这些缓冲区不出现在最终服务票据中，就推断其源 TGT 从未包含它们。参见 [MS-KILE：PAC Requestor and Attributes Info Structures](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/0cac21f1-ec8a-4d58-9071-92dff376932e)。
- `PAC_REQUESTOR_GUID` 是请求者的 GUID 标识，不是 SPN，也不是 SID。它与 `PAC_REQUESTOR_SID` 属于不同数据类型；不要把它解释为额外的组授权信息。

`PAC_INFO_BUFFER.ulType` 标识缓冲区类型。每种票据包含哪些缓冲区，由 MS-PAC 的结构要求和 MS-KILE 对 AS、TGS、委派及 RODC 场景的规定共同决定；TGT、Referral TGT 和服务票据不能套用同一份固定缓冲区清单。

CVE-2021-42287 的 PAC 请求者检查也经历过分阶段部署：2021 年 11 月开始引入，2022 年 7 月移除禁用值，2022 年 10 月进入强制阶段。强制阶段开始后，域控制器不再读取 `PacRequestorEnforcement` 注册表值；它不是当前可用于关闭或切换该安全检查的配置开关。

**PAC 签名与票据加密不是一回事**

Kerberos 服务票据的加密部分由目标服务账户长期密钥保护。服务使用相应密钥解密票据，才能取得其中的服务会话密钥和授权数据。PAC 签名则是另一层完整性保护：它让拥有相应密钥的服务或 KDC 检查 PAC 或票据内容是否被非授权主体修改。

先明确四种签名各自保护什么：

| 签名 | 由谁生成 | 使用的密钥 | 校验覆盖范围 | 主要验证方 |
| --- | --- | --- | --- | --- |
| Ticket Signature（`PAC_TICKET_CHECKSUM`） | 签发 KDC | 签发 KDC 的 `krbtgt` 主体密钥 | 最终票据的 `EncTicketPart`；计算时将 PAC 的授权数据替换为单个零字节 | 能取得相应 KDC 密钥的 KDC |
| Extended KDC Signature | 签发 KDC | 签发 KDC 的 `krbtgt` 主体密钥 | 整个 PAC | 其他 KDC / 域支持的验证流程 |
| Server Signature | 签发 KDC | KDC 与目标服务共享的长期密钥 | 整个 PAC；按规范将 Server 与 KDC Signature 字段置零后计算 | 目标服务 |
| KDC Signature | 签发 KDC | 签发 KDC 的 `krbtgt` 主体密钥 | 仅对 Server Signature 字段计算反签名 | KDC / 域支持的验证流程 |

四种签名的 Key Usage Number 均为 `KERB_NON_KERB_CKSUM_SALT`（17）。`Ticket Signature` 与 `Extended KDC Signature` 使用签发 KDC 的 `krbtgt` 密钥，其 `SignatureType` 必须与 KDC Signature 的 `SignatureType` 一致；`Server Signature` 使用保护服务票据加密部分的服务密钥，校验算法类型与该密钥相对应（DES 场景按规范使用 HMAC-MD5）；`KDC Signature` 则由 KDC 使用 `krbtgt` 密钥对 Server Signature 字段生成反签名。

MS-PAC 的 `PAC_SIGNATURE_DATA.SignatureType` 定义了以下校验算法标识：

| `SignatureType` | 数值 | 签名长度 |
| --- | ---: | ---: |
| `KERB_CHECKSUM_HMAC_MD5` | `0xFFFFFF76` | 16 字节 |
| `HMAC_SHA1_96_AES128` | `0x0000000F` | 12 字节 |
| `HMAC_SHA1_96_AES256` | `0x00000010` | 12 字节 |

KDC Signature 的校验算法选择取决于 KDC 支持的算法：支持 RC4-HMAC 时使用 HMAC-MD5；否则在支持 AES256 时使用 HMAC-SHA1-96-AES256；否则在支持 AES128 时使用 HMAC-SHA1-96-AES128；若没有可用算法，校验操作失败。这里的 `SignatureType` 是 PAC 签名算法标识，不是 Kerberos 票据的加密类型，也不是外层 `PAC_INFO_BUFFER.ulType`。即使数值相同，也属于不同字段和编号空间。

当前 MS-PAC 的 `PAC_SIGNATURE_DATA.SignatureType` 表只定义上述三种校验类型；即使 KILE 支持 AES-SHA2 票据加密类型，也不能据此推断 PAC 签名自动采用 AES-SHA2 校验类型。票据加密 Etype 与 PAC 签名算法必须分别核对。

**Ticket Signature** 不覆盖 PAC 本身。KDC 先构造最终票据，将 PAC 授权数据替换为一个零字节，再对采用 ASN.1 DER 编码的 `EncTicketPart` 计算 keyed hash。它用于检测票据中除 PAC 外的内容是否被非 KDC 主体修改。由于该签名使用 `krbtgt` 密钥，普通应用服务不能仅凭自己的服务密钥验证它。按照 MS-PAC 规范，Ticket Signature 应包含在未使用 `krbtgt` 账户密钥或信任账户密钥加密的票据中；这也是它主要出现在服务票据中的原因。

**Extended KDC Signature** 是完整 PAC 的 keyed hash，由 KDC 使用 `krbtgt` 密钥生成。它用于检测 PAC 是否被非 KDC 主体修改。Microsoft 将其作为 Extended KDC Checksum 定义在 `PAC_INFO_BUFFER.ulType = 0x00000013` 中。它与 Ticket Signature 不同：前者覆盖 PAC，后者覆盖排除 PAC 后的票据部分。按照 MS-PAC 规范，Extended KDC Signature 也应包含在未使用 `krbtgt` 账户密钥或信任账户密钥加密的票据中。

**Server Signature** 由签发 KDC 使用它与目标服务共享的长期密钥生成。目标服务持有相应服务密钥，因此能够验证这项签名。它覆盖整个 PAC；计算时按照规范将 Server Signature 与 KDC Signature 对应的签名字段置零。它不是“由服务自己签发”，而是 KDC 生成、服务验证。

**KDC Signature** 是对 Server Signature 字段计算的 keyed hash，也称为 KDC countersignature。它使用 `krbtgt` 密钥，由 KDC 最后生成。普通应用服务不持有 `krbtgt` 密钥，因此不能独立验证这一反签名；在需要时，Windows 可以通过 Netlogon 等域支持机制请求域控制器执行验证。

**签名生成顺序**

Microsoft 的 MS-PAC 规范明确规定了处理顺序。不能只记住四个名称，还要理解它们之间的依赖：

1. **Ticket Signature**：先完成最终票据的构造，计算不包含 PAC 内容的票据签名。由于它不覆盖 PAC，可以在 PAC 签名之前生成。
2. **Extended KDC Signature**：准备完整 PAC，并将 Extended KDC、Server 和 KDC 签名字段按规范置为零；使用 `krbtgt` 密钥对整个 PAC 计算签名。
3. **Server Signature**：Extended KDC Signature 已经生成后，使用服务账户长期密钥对 PAC 计算 Server Signature；计算时按规范将 Server Signature 与 KDC Signature 字段置零。
4. **KDC Signature**：最后使用 `krbtgt` 密钥，对 Server Signature 字段计算反签名。

当票据因续订等操作发生修改时，MS-PAC §2.8.2 和 §2.8.3 规定 KDC 应（SHOULD）检查已有签名的完整性，再重新计算适用的四种签名，而不是直接沿用旧签名。参见 [Ticket Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/76c10ef5-de76-44bf-b208-0d8750fc2edd) 和 [Extended KDC Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/9cf6f6ad-6b76-44b3-aefa-901aa1ff5a08)。

可以把这个过程理解为：Ticket Signature 保护票据主体（不含 PAC），Extended KDC Signature 保护 PAC 整体，Server Signature 让目标服务验证 PAC，KDC Signature 再由 KDC 对服务签名进行背书。

![PAC 四种签名的生成顺序与密钥边界](./image/diagrams/kerberos-pac-signature-coverage.svg)

*补充示意图：四种签名的生成顺序、密钥来源和覆盖范围。图中将 Ticket Signature 与三种 PAC 签名分开，避免把票据完整性与 PAC 完整性混为一谈。*

还要注意缓冲区的适用范围：`PAC_SERVER_CHECKSUM` 和 `PAC_PRIVSVR_CHECKSUM` 是 Windows Kerberos 服务票据及 AP 验证所依赖的 Server Signature 与 KDC Signature 结构；`PAC_TICKET_CHECKSUM` 和 Extended KDC Checksum 则由 MS-PAC 规定为对未使用 `krbtgt` 或信任账户密钥加密的票据 **SHOULD** 包含的签名。Windows 针对 CVE-2020-17049 与 CVE-2022-37967 的安全更新，在适用场景中进一步强化了这些签名的生成和验证要求。这里的 TGS 指 KDC 处理 TGS-REQ 并在 TGS-REP 中返回服务票据的交换，不是客户端发出的请求消息本身。其他票据场景不应机械套用这一要求。因此，不能把服务票据中的四种签名结构直接当成所有 TGT 的固定布局。

PAC 中的 `PAC_INFO_BUFFER` 数组本身没有规定固定顺序；但是，一旦 KDC 和服务器签名生成，缓冲区排列顺序就不能再改变，否则签名验证会失败。PAC 签名也只适用于使用 Microsoft Kerberos 协议（MS-KILE）的场景，不能把它当作任意协议都能复用的通用 PAC 校验机制。

**Ticket Signature 与 CVE-2020-17049：票据完整性不等于 PAC 完整性**

Ticket Signature 虽然作为 PAC 缓冲区传递，但它校验的不是 PAC 内容，而是排除 PAC 后的 Kerberos 票据主体。它的一个重要安全用途，是保护 KDC 在处理约束委派（KCD）请求时所依赖的票据字段。

CVE-2020-17049 是 Kerberos S4U/KCD 处理中的安全功能绕过漏洞。攻击者控制已配置 KCD 的服务后，可以篡改服务票据中的目标服务信息，使 KDC 将不符合委派条件的票据用于 S4U2Proxy。Microsoft 的修复强化了 KDC 对 KCD 证据票据的验证，并使用 Ticket Signature 检测非 KDC 主体对票据的篡改。

因此，Ticket Signature 与后来的 Full PAC Signature 必须区分：

- **CVE-2020-17049 / Ticket Signature**：保护排除 PAC 后的票据内容，重点是防止 KCD 处理过程中票据字段被篡改。
- **CVE-2022-37967 / Extended KDC Signature**：保护整个 PAC，防止服务密钥持有者伪造或修改 PAC 授权数据而冒充 KDC 签发的内容。
- **Server Signature**：仍然由 KDC 使用服务账户密钥生成，供目标服务验证；它本身不能替代 KDC 密钥所生成的签名。

Microsoft 为 CVE-2020-17049 分阶段部署更新：

| 阶段 | 时间 | 行为 |
| --- | --- | --- |
| 初始部署 | 2020 年 12 月 8 日起 | 更新 DC 与 RODC；支持 `PerformTicketSignature` 部署模式，开始为相关票据添加 Ticket Signature。 |
| 第二阶段 | 2021 年 4 月 13 日起 | 移除 `PerformTicketSignature=0` 的禁用行为，避免环境继续停留在不签名状态。 |
| 强制阶段 | 2021 年 7 月 13 日起 | 进入强制执行；域内 DC 必须满足更新要求，`PerformTicketSignature` 注册表设置不再用于覆盖强制行为。 |

启用强制前，必须更新林中的所有域控制器（包括 RODC），并等待已签发的 S4U2Self 服务票据不再有效。Microsoft 的 CVE-2020-17049 部署指南要求至少等待一周；如果环境修改了该指南所指的 Kerberos 服务票据过期设置，则必须按实际配置等待更长时间。这里的一周是该安全更新的专门部署等待窗口，不应与 Kerberos Policy 中普通 TGT/服务票据的默认 10 小时最大有效期混为一谈。

**RODC 的 `krbtgt` 密钥与 PAC 签名标识**

可写域控制器（Writable DC）使用域的 `krbtgt` 账户密钥保护 TGT 和生成相应 KDC 签名。只读域控制器（Read-Only Domain Controller，RODC）则拥有自己的专用账户，名称形如 `krbtgt_<RODC-number>`，并使用独立密码派生密钥。RODC 不会直接使用可写 DC 的普通域 `krbtgt` 密钥来签发自己的 TGT。

这种设计提供了密码学隔离：单台 RODC 的专用密钥与域中其他 DC 的 `krbtgt` 密钥不同。RODC 只会缓存密码复制策略（Password Replication Policy，PRP）允许缓存的凭据；若用户凭据不在其缓存范围内，身份验证需要依照 RODC 的转发机制交由可写 DC 处理。

`PAC_SIGNATURE_DATA` 结构中可以带有一个 2 字节的 `RODCIdentifier`：

- 当签发 KDC 是 RODC 时，该字段保存 KILE Key Version Number（KVNO）的前 16 位，用于标识签发票据的 RODC。
- KILE 的 KVNO 为 32 位：前 16 位标识 RODC，后 16 位表示该密钥的版本。
- 当签发 KDC 不是 RODC 时，`RODCIdentifier` 字段不存在。

因此，RODC 标识属于**签名密钥与签发 DC 的来源信息**，不是用户 SID，也不是 `PAC_REQUESTOR_SID`。排查 RODC 签名时，应同时检查 `krbtgt_<RODC-number>` 专用账户、KVNO 和签名结构中的 RODCIdentifier；不能只查看域的普通 `krbtgt` 账户。

**Golden Ticket 与 Silver Ticket：密钥决定信任边界**

Golden Ticket 和 Silver Ticket 分别利用域 `krbtgt` 长期密钥与目标服务账户长期密钥伪造 Kerberos 票据。前者伪造 TGT，后者伪造指定服务的 Service Ticket；两者的信任范围和验证路径由所掌握的密钥决定。

| 比较项 | Golden Ticket | Silver Ticket |
| --- | --- | --- |
| 伪造对象 | Ticket-Granting Ticket（TGT） | 面向特定服务的 Service Ticket |
| 关键密钥 | 域的 `krbtgt` 长期密钥 | 目标服务账户的长期密钥 |
| 影响范围 | 影响该域基于相应 `krbtgt` 密钥建立的 TGT 信任 | 影响被攻陷服务账户及其注册 SPN 所代表的服务 |
| 是否需要 KDC 参与签发伪造票据 | 构造伪造 TGT 不需要 KDC；客户端随后请求服务票据时需要与 KDC 交互 | 构造伪造服务票据不需要 KDC；客户端可直接向目标服务提交 AP-REQ |
| 关键签名边界 | 攻击者掌握 KDC 的 `krbtgt` 密钥，可以构造能够通过相应密钥检查的 TGT，并伪造其中的 PAC 授权数据 | 攻击者掌握服务密钥，可以构造服务票据加密部分和 Server Signature，但无法据此生成有效的 KDC Signature、Ticket Signature 或 Extended KDC Signature |
| 主要防护重点 | 保护域控制器与 `krbtgt` 密钥；发生泄露时按恢复流程重置 | 保护服务账户密钥、限制服务账户权限、强制执行 PAC 完整性验证 |

**Golden Ticket：伪造 TGT**

TGT 的加密部分由域的 `krbtgt` 密钥保护。取得该密钥的攻击者可以构造通过相应密钥验证的 TGT，并在 PAC 中伪造客户端身份及组授权数据。

这里有一个容易忽略的细节：初始 TGT 与后续 Service Ticket 的 PAC 缓冲区要求不同。初始 TGT 的信任主要来自由 `krbtgt` 密钥保护的票据加密；不能把服务票据阶段使用的 Ticket Checksum、Extended KDC Checksum 等缓冲区要求直接套用到初始 TGT。这里需要区分 MS-PAC 的结构要求与签名生成规则。PAC_INFO_BUFFER 对缓冲区数量的规定是：TGS 请求所涉及的 PAC 必须各包含一个 Ticket Checksum 和 Extended KDC Checksum 缓冲区，非 TGS 请求的 PAC 则不包含这两类缓冲区；而签名生成章节针对未使用 `krbtgt` 账户密钥或信任账户密钥加密的票据，使用 **SHOULD** 描述应包含相应签名。前者规定 PAC 结构在 TGS 请求中的缓冲区要求，后者说明签名在不同票据加密场景中的适用建议，不能把两种规范语句混为一谈。Windows 针对 CVE-2020-17049 与 CVE-2022-37967 的安全更新，还会在各自适用场景中进一步强化相应签名的生成和验证。初始 TGT 不应机械套用服务票据的结构要求。

当 KDC 接受 TGT 并为某个服务签发新的 Service Ticket 时，KDC 会根据目标服务账户密钥重新生成 Server Signature，并使用 `krbtgt` 密钥生成 KDC Signature、Ticket Signature 和 Extended KDC Signature 等适用签名。也就是说，Golden Ticket 的核心信任根是域的 `krbtgt` 密钥，而后续由 KDC 正常签发的服务票据仍会使用目标服务的密钥保护。

Golden Ticket 不能绕过 KDC 的所有检查和目标资源的授权。KDC 仍检查票据时间、请求者身份及适用信任策略；目标服务仍执行 PAC 处理和资源授权。`PAC_REQUESTOR_SID` 将 TGT 请求者与账户身份关联，但不会重新计算 PAC 中的每一项组成员关系。因此，请求者 SID 匹配不能证明 PAC 中的所有组 SID 都是当前目录成员关系。Golden Ticket 的核心风险是攻击者取得了域级 TGT 签发信任所依赖的 `krbtgt` 密钥。

**Silver Ticket：伪造 Service Ticket**

Silver Ticket 针对特定服务。攻击者取得服务账户长期密钥后，可以构造面向该账户所注册 SPN 的服务票据，并直接向目标服务发送 AP-REQ；伪造票据不需要经过 KDC 的 TGS 签发流程。

服务账户密钥能够支持服务票据加密部分的构造，也能够生成目标服务可以验证的 Server Signature。但它并不等于 `krbtgt` 密钥：

- 攻击者不能仅凭服务账户密钥生成有效的 KDC Signature。
- 攻击者不能仅凭服务账户密钥生成有效的 Ticket Signature。
- 攻击者不能仅凭服务账户密钥生成有效的 Extended KDC Signature。

Silver Ticket 是否被接受，取决于目标服务的 PAC 验证路径。只解密服务票据并验证 Server Signature、未执行 KDC 签名验证的旧版服务处理路径会接受能够通过服务密钥验证的伪造 PAC；执行 KDC 签名验证的服务或域支持流程会拒绝缺失或无效的 KDC 签名。

Silver Ticket 的 AP-REQ 不需要重新向 KDC 请求服务票据，但服务端 PAC 验证仍会通过 Netlogon 等机制联系域控制器。是否触发该验证由服务类型、Windows 版本和安全更新状态决定；不能将 Silver Ticket 描述为必然绕过域控制器。

Silver Ticket 的影响范围由被攻陷的服务账户决定。一个服务账户注册多个 SPN 时，同一密钥泄露会影响这些 SPN 对应的服务；服务使用计算机账户作为身份时，影响范围覆盖该计算机账户承载的全部相关服务。

**CVE-2022-37967 与 Extended KDC Signature 强制验证**

2022 年 11 月的 Windows 安全更新开始分阶段部署与 PAC Full Signature 有关的 Kerberos 安全变更。其目标之一是防止仅由服务密钥构造的伪造 PAC 被当作可信的 KDC 授权数据。

Microsoft 的部署阶段包括审计与强制执行；自 2023 年 10 月 10 日起进入完整强制阶段。完整强制阶段会拒绝缺少所需新 PAC 签名的服务票据。这里所说的 Full PAC Signature 与 Extended KDC Signature 有关，不能与普通 Server Signature 混为一谈。

因此，在现代、已安装相应安全更新并完成强制阶段的 Windows 域中，Silver Ticket 不能仅凭“知道服务账户密钥”就被假定可以成功。服务账户密钥仍然是敏感凭据，但 KDC 签名及完整 PAC 签名的验证构成了额外的信任边界。

不要照搬早期文章中通过修改 `KrbtgtFullPacSignature` 注册表值关闭保护的做法。Microsoft 的完整强制阶段已经移除了旧的审计/兼容控制方式；排查时应使用当前支持的安全更新和事件日志。

**如何识别与处置**

Golden Ticket 和 Silver Ticket 的票据伪造都绕过了正常的票据签发记录；调查必须同时检查 KDC 日志和目标服务端的身份验证记录。

| 观察位置 | Golden Ticket 重点 | Silver Ticket 重点 |
| --- | --- | --- |
| 域控制器安全日志 | 检查 4768/4769 中异常的账户、服务、来源地址、票据属性和加密类型 | 伪造服务票据不经过正常 TGS 签发，因此不会产生与该伪造票据对应的正常 4769 签发事件 |
| 目标服务器 | 检查异常的 Kerberos 登录、用户 SID 与组授权、异常票据时间，以及资源访问行为 | 重点检查目标服务的 AP-REQ、登录事件、PAC 验证失败及异常服务访问 |
| 身份检测平台 | Microsoft Defender for Identity 提供 Golden Ticket 相关异常检测 | Microsoft Defender for Identity 提供可疑 Kerberos AP-REQ 检测，可帮助发现 Silver Ticket 相关行为 |
| 密钥处置 | 对受影响域执行 `krbtgt` 密钥轮换与恢复流程 | 轮换被泄露的服务账户密钥，检查同一账户关联的全部 SPN 与服务实例 |

事件 4768 表示 KDC 收到 TGT 请求，事件 4769 表示 KDC 收到服务票据请求。离线伪造的 TGT 或 Service Ticket 不一定对应一次正常的签发事件，但事件缺失本身不能证明发生了伪造：日志采集不完整、缓存票据及其他身份验证路径也会影响事件关联。应将域控制器日志、服务端身份验证日志、源地址、账户历史和票据属性综合分析。

如果怀疑 `krbtgt` 密钥泄露，不能只修改一次密码就认为 Golden Ticket 风险已经消除。Microsoft 的域恢复指南要求将 `krbtgt` 密码重置两次，并在两次重置之间等待至少 10 小时；若域中的最大用户票据或服务票据生命周期被配置为更长时间，则等待时间应大于相应配置值。还必须确认域控制器之间的目录复制已经完成。每台 RODC 使用独立的 `krbtgt_<RODC-number>` 账户；其专用密钥轮换与可写域控制器的域 `krbtgt` 账户轮换是不同的管理对象，不能把它们当作同一个账户处理。

若怀疑服务账户密钥泄露，应轮换受影响服务账户凭据，审查它关联的 SPN 和所有服务实例，并检查该账户是否拥有不必要的高权限。对于适用服务，可以规划迁移到 gMSA，以降低人工密码管理和长期静态凭据暴露的风险。

**Kerberos 安全事件：按漏洞机制和记录位置解读**

Windows 的 Kerberos 安全更新分阶段引入了不同检查，因此 Event ID 35–44 并不是一组连续、含义相同的“PAC 验证事件”。尤其要记住：Event 42 与 PAC Full Signature 无关；Event 43 和 44 才是 CVE-2022-37967 的 Full PAC Signature 事件。

| 事件 ID | 日志来源 | 对应机制 | 事件含义与排查方向 |
| --- | --- | --- | --- |
| 35 | `Microsoft-Windows-Kerberos-Key-Distribution-Center` / System | CVE-2021-42287 | KDC 收到另一台 KDC 签发、但缺少 PAC Attributes 字段的 TGT；优先检查 DC 更新状态和混合版本兼容问题。 |
| 36 | 同上 / System | CVE-2021-42287 相关 PAC 检查 | KDC 在处理后续票据请求时收到不含 PAC 的 TGT 或证据票据；部署阶段为警告，强制阶段为错误。 |
| 37 | 同上 / System | CVE-2021-42287 / PAC_REQUESTOR_SID | TGT 或证据票据缺少请求者信息；部署阶段为警告，强制阶段为错误。检查签发该票据的 DC 是否更新，以及已知的密码设置、密码重置、账户创建或集群 CNO/VCO 操作问题。 |
| 38 | 同上 / System | CVE-2021-42287 / PAC_REQUESTOR_SID | 目录中按票据 `cname` 解析出的账户 SID 与 `PAC_REQUESTOR_SID` 不匹配。该结果由票据签发后账户被重命名，或票据中的请求者 SID 与目录账户不一致引起；结合账户变更记录和票据来源确定原因。 |
| 42 | `Kdcsvc` / System | CVE-2022-37966 | KDC 缺少账户强密钥。该账户仍依赖 RC4-HMAC 等弱加密密钥；**此事件不是 PAC 签名失败事件**。账户为 `krbtgt` 时，按 Microsoft 指南轮换密钥，再检查 Full PAC Signature 强制要求。 |
| 43 | `Microsoft-Windows-Kerberos-Key-Distribution-Center` / System | CVE-2022-37967 | Full PAC Signature Failed：票据带有 Full PAC Signature，但 KDC 无法验证。 |
| 44 | 同上 / System | CVE-2022-37967 | Full PAC Signature Missing：票据没有 Full PAC Signature。 |

Event 37 与 Event 38 检查的是请求者身份，不是 PAC 中的组成员关系。旧版 DC 曾在特定密码设置、密码重置、账户创建及集群 CNO/VCO 操作中产生 Event 37；Microsoft 后续更新已修复这些兼容性问题。调查 Event 37 时，应核对 DC 更新状态、第三方 Kerberos 实现和密码操作记录。

Event 42 由 `Kdcsvc` 记录，表示 KDC 缺少账户强密钥。排查时检查 `msDS-SupportedEncryptionTypes`、账户是否仍允许 RC4/DES，以及 `krbtgt` 是否拥有适用的 AES 密钥。Event 42 对应 CVE-2022-37966 的加密协商与密钥强度；Event 43/44 对应 CVE-2022-37967 的 Full PAC Signature。

Event 43/44 由 KDC 在处理票据并执行 Full PAC Signature 验证时记录。客户端将伪造服务票据直接作为 AP-REQ 提交给目标服务，不会单独触发 KDC 的 TGS 事件；只有服务端 PAC 验证流程调用 KDC 检查时，域控制器才会记录相应事件。调查 Silver Ticket 时，必须同时收集目标服务端的身份验证与 PAC 验证事件。

**CVE-2024-26248 / CVE-2024-29056：Network Ticket Logon 与服务端 PAC 验证**

2024 年 4 月的安全更新进一步改变了 Windows 对入站 Kerberos 身份验证的 PAC 验证流程。Windows 服务器在适用场景下执行 PAC Validation 时，会通过 Netlogon 发起 Network Ticket Logon 请求，由域控制器验证服务票据的 PAC 签名，并将用户与设备身份信息返回给执行验证的服务器。

传统 PAC 验证通过 Netlogon 传递 PAC 签名相关数据，而 Network Ticket Logon 使用 NETLOGON_TICKET_LOGON_INFO 请求及 NETLOGON_VALIDATION_TICKET_LOGON 响应，将票据验证与授权数据提取纳入 DC 的处理流程。应区分 RPC 调用成功与票据验证成功：MS-APDS §3.2.5.3 允许调用正常返回但验证结果标记登录失败，因此调用方仍须检查返回的验证状态。参见 [MS-APDS §3.2.5.3](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-apds/c496d33c-2828-4702-8267-5b40f9b26047) 和 [MS-NRPC §3.2.4.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/6e6a6d1b-465a-458a-9f37-ccf2b2cdddb7)。

服务账户与接收身份验证的计算机账户位于不同域时，Network Ticket Logon 请求沿信任路径转发到服务账户所在域。在适用的跨域返回路径中，Netlogon 按信任边界处理授权数据。筛除部分组 SID 或移除复合身份不一定导致登录失败；用户身份未通过信任边界检查则可能导致登录失败。响应结构中的 Results、KerberosStatus、NetlogonStatus 和 SourceOfStatus 分别提供结果标志、KDC 验证状态、Netlogon 传递状态及状态来源。票据验证与授权数据提取也是不同操作：MS-APDS §3.2.5.3 允许仅返回验证结果而不提取授权数据。因此不能假定每次成功验证都返回完整的用户、设备和声明信息。参见 [MS-NRPC §2.2.1.4.20](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/97ff55d3-6bf3-4123-8d41-d419275ecd3d)。

相关事件不再只出现在域控制器的 KDC 日志中：

| 事件 ID | 提供程序 / 日志 | 记录位置 | 含义 |
| --- | --- | --- | --- |
| 21 | `Security-Kerberos` / System | 接收入站 Kerberos 身份验证并执行 PAC Validation 的服务器 | DC 在 Network Ticket Logon 中执行了非致命操作，例如筛除用户 SID、设备 SID，或因筛选规则移除复合身份。 |
| 22 | `Security-Kerberos` / System | 同上 | DC 拒绝 Network Ticket Logon 请求；查看事件中的 `Reason` 和 `ErrorCode`，确定是签名验证、跨域过滤还是其他策略检查失败。 |
| 23 | `Security-Kerberos` / System | 同上 | Network Ticket Logon 请求无法转发到 DC。兼容阶段按旧行为回退；强制阶段拒绝无法完成 PAC 验证的身份验证。 |
| 5842 | `Netlogon` / System | 执行 Network Ticket Logon 的服务器或转发链中的 DC | Netlogon 处理 Network Ticket Logon 时发生意外错误；当 `AuditKerberosTicketLogonEvents` 为 1 或更高时记录。 |
| 5843 | `Netlogon` / System | 同上 | Netlogon 无法将 Network Ticket Logon 请求转发到指定 DC；通过 `AuditKerberosTicketLogonEvents=2` 记录所有 Netlogon 事件时可见。 |

这些事件不能与 Event 43/44 混淆：Event 43/44 由 KDC 记录 Full PAC Signature 缺失或无效；Event 21/22/23 由执行入站 PAC Validation 的服务器记录 Network Ticket Logon 结果；5842/5843 则记录 Netlogon 转发层的问题。Event 22 应结合具体 `Reason` 和 `ErrorCode` 判断，不能直接等同于某一种 PAC 签名错误。

**2024–2025 年 PAC Validation 强制阶段**

Microsoft 对 CVE-2024-26248 和 CVE-2024-29056 的部署阶段已经结束：

| 时间 | 阶段 | 行为 |
| --- | --- | --- |
| 2024 年 4 月 9 日 | 初始部署 / Compatibility | 加入新的 Network Ticket Logon 与 PAC Validation 行为；需要同时更新 DC 和 Windows 客户端。 |
| 2025 年 1 月 | Enforced by default | 更新后的 DC 与客户端默认进入强制模式；管理员显式配置的 `PacSignatureValidationLevel` 或 `CrossDomainFilteringLevel` 注册表值优先于默认值。 |
| 2025 年 4 月 | Enforcement | 移除 `PacSignatureValidationLevel` 与 `CrossDomainFilteringLevel` 的兼容性控制，不再支持 Compatibility mode。 |

因此，在当前受支持的 Windows 环境中，不应再把 `PacSignatureValidationLevel` 或 `CrossDomainFilteringLevel` 当作可长期切换的兼容性开关，也不应照搬早期部署文章中回退到旧验证行为的做法。`AuditKerberosTicketLogonEvents` 是 Netlogon 事件详细程度的日志控制项，不是 PAC 验证强制模式开关：1 记录关键事件，2 记录所有 Netlogon 事件，0 关闭这些 Netlogon 事件记录。

Windows 的 PAC Validation 覆盖范围由服务类型和安全上下文决定。Microsoft 文档列出的跳过情形包括具有 `SeTcbPrivilege` 的服务以及由 Task Scheduler 启动的服务。判断时应结合实际服务进程令牌和启动路径，而不是仅依据账户名称或服务协议。其他适用的入站 Kerberos 身份验证路径执行 PAC Validation。服务端安全上下文与本地访问令牌的建立机制参见《Windows Security Internals》第 3 卷第 14 章。因此，Network Ticket Logon 事件缺失不能证明没有使用 Kerberos，也不能证明 PAC 已通过验证。

![Kerberos PAC 与 Ticket 安全更新、事件编号和记录位置](./image/diagrams/kerberos-pac-hardening-events.svg)

*补充示意图：Kerberos 安全强化时间线。Ticket Signature、PAC_REQUESTOR_SID、Full PAC Signature 与 Network Ticket Logon 分别对应不同的安全检查和事件来源。*

参考：[MS-PAC：PAC_INFO_BUFFER](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/3341cfa2-6ef5-42e0-b7bc-4544884bf399)、[MS-PAC：PAC_REQUESTOR_SID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c34adc61-80e1-4920-8923-22ef5054c4b2)、[MS-KILE：PAC_REQUESTOR SID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/26d10175-16e6-4d52-9450-d56a692b0d55)、[MS-KILE：PAC Requestor and Attributes Info Structures](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/0cac21f1-ec8a-4d58-9071-92dff376932e)、[MS-PAC：PAC_SIGNATURE_DATA](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/6e95edd3-af93-41d4-8303-6c7955297315)、[MS-PAC：Generation of PAC Signatures](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/e64cd395-0177-48cc-9b8f-57b5f55c5afa)、[MS-PAC：Ticket Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/76c10ef5-de76-44bf-b208-0d8750fc2edd)、[MS-PAC：Extended KDC Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/9cf6f6ad-6b76-44b3-aefa-901aa1ff5a08)、[MS-PAC：Server Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/a194aa34-81bd-46a0-a931-2e05b87d1098)、[MS-PAC：KDC Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/3122bf00-ea87-4c3f-92a0-91c0a99f5eec)、[MS-KILE：TGS Exchange](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/2e5dcf34-4b51-44a0-b45a-277ed616ca39)、[MS-KILE：Key Version Numbers](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/31411d28-7ad5-4237-a1f9-50738a08aa82)、[Microsoft：Active Directory Accounts — RODC and KRBTGT](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-default-user-accounts)、[KB4598347：CVE-2020-17049 / Kerberos S4U changes](https://support.microsoft.com/en-us/servicing/os/windows-server/2021/01/kb4598347-managing-deployment-of-kerberos-s4u-changes-for-cve-2020-17049)、[KB5008380：CVE-2021-42287 Authentication updates](https://support.microsoft.com/en-us/servicing/os/windows-server/2021/11/kb5008380-authentication-updates-cve-2021-42287)、[KB5021131：CVE-2022-37966 Kerberos changes](https://support.microsoft.com/zh-cn/servicing/os/windows/2022/10/kb5021131-how-to-manage-the-kerberos-protocol-changes-related-to-cve-2022-37966)、[KB5020805：CVE-2022-37967 Kerberos changes](https://support.microsoft.com/zh-cn/servicing/os/windows-server/2022/10/kb5020805-how-to-manage-kerberos-protocol-changes-related-to-cve-2022-37967)、[KB5037754：CVE-2024-26248 / CVE-2024-29056 PAC Validation changes](https://support.microsoft.com/zh-cn/servicing/os/windows/2024/04/how-to-manage-pac-validation-changes-related-to-cve-2024-26248-and-cve-2024-29056)、[MS-APDS：PAC Validation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-apds/e578677f-9a02-4f70-a03b-ee345c47ac7a)、[Microsoft Defender for Identity：Golden Ticket 与 Silver Ticket 检测](https://learn.microsoft.com/en-us/defender-for-identity/alerts-xdr)、[Microsoft：Reset the krbtgt password](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/ad-forest-recovery-resetting-the-krbtgt-password)。

**从 AP-REQ 到 Windows 安全上下文**

对于 AD 管理和 Kerberos 排障，需要掌握这条基本关系：服务票据中的 PAC 携带域身份与授权数据；目标 Windows 系统在处理 Kerberos 身份验证时，根据适用的验证结果和本机策略建立安全上下文；应用访问资源时，再使用相应的安全上下文执行授权检查。

这几个对象属于不同层次：

- **Kerberos Ticket**：网络身份验证凭据，面向特定服务，由相应服务密钥保护。
- **PAC**：Microsoft Kerberos 扩展中的授权数据，携带用户、组及其他适用信息。
- **Access Token**：Windows 本地安全上下文对象，供进程或线程执行访问操作时使用。
- **Security Descriptor**：资源侧的安全描述信息，包含所有者、DACL 等控制数据。

因此，PAC 不是 Access Token，Kerberos 身份验证成功也不代表文件、数据库或目录对象访问必然成功。对于 AD 场景，最重要的是理解 KDC 如何把目录中的账户和组信息放入 PAC、信任边界如何影响这些授权信息，以及目标服务如何使用它们。

![PAC 从 KDC 到 Windows 访问令牌的处理关系](./image/diagrams/kerberos-pac-token-authorization.svg)

*补充示意图：从 AD/KDC 签发票据，到目标系统处理 PAC，再到本机资源访问检查的整体关系。具体 Windows 登录会话、LSA 令牌构造、模拟令牌、PAC 验证调用路径及 SRM 访问检查属于 Windows 内部安全机制，不在本章重复展开。*

**延伸阅读：Windows 内部安全机制**

PAC 如何参与 Windows 登录安全上下文的建立、Kerberos 凭据缓存如何关联登录会话，以及 SSPI、LSA 和访问令牌之间如何衔接，参见《Windows Security Internals》第 3 卷《本地安全机构与身份验证》第 14 章“Kerberos”，尤其是“从 Kerberos 凭据到 Windows 安全上下文”一节。

访问令牌的主令牌与模拟令牌、组 SID 属性、安全描述符、DACL/ACE 和 SRM 访问检查，参见《Windows Security Internals》第 2 卷《Windows 安全参考监视器 SRM》第 4—7 章。AD 教材在这里仅保留理解域身份与 PAC 所需的概念；底层 Windows 机制以对应卷的系统讲解为准。

**跨信任边界时的 PAC**

跨域或跨林票据不能被理解为“把源域 PAC 原样带到任何目标域”。KDC 会依据适用信任关系、SID Filtering、名称路由和授权策略处理跨边界授权数据。选择性身份验证（Selective Authentication）还可以进一步限制外部主体能够向哪些目标服务进行身份验证。通过 Kerberos 身份验证、PAC 验证、目标身份验证许可和资源 ACL，是彼此独立但连续相关的判断。

参考：[MS-PAC：PAC_INFO_BUFFER](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/3341cfa2-6ef5-42e0-b7bc-4544884bf399)、[PAC_CLIENT_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/e465cb27-4bc1-4173-8be0-b5fd64dc9ff7)、[Server Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/a194aa34-81bd-46a0-a931-2e05b87d1098)、[KDC Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/3122bf00-ea87-4c3f-92a0-91c0a99f5eec)、[MS-APDS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-apds/94f5bd9a-762b-4039-ad5c-1f44881a4e38)。

**缓存、续订与实际网络行为**

AS、TGS 和 AP 是 Kerberos 的三个协议阶段，不表示每次文件访问都重新发送六条消息。登录会话缓存有效 TGT 和服务票据时，客户端直接复用；应用持有可复用的安全上下文时，不必重新执行 AP 交换。Windows 域默认 TGT 最大生存期为 10 小时、续订期限为 7 天、服务票据最大生存期为 600 分钟、时钟偏差容限为 5 分钟。实际时间以域策略和票据中的 `authtime`、`endtime`、`renew-till` 为准。

**票据的时间字段与续订窗口**

Kerberos 票据不仅具有一个过期时间，还记录初始身份验证、开始生效及允许续订的相关时间。理解这些字段时，应当区分“本张票据能用多久”与“在不重新进行初始身份验证的情况下，最长可以维持凭据多久”。

| 字段 | 含义 |
| --- | --- |
| authtime | 客户端主体完成初始身份验证的时间；后续票据可保留该初始身份验证时间 |
| starttime | 本张票据开始有效的时间；字段省略时，按 Kerberos 规则使用 `authtime` |
| endtime | 本张票据的有效期上限 |
| renew-till | 可续订票据的最终续订上限，仅在适用情况下出现 |

以默认 Windows 域策略为例，周一 09:00 取得的可续订 TGT，其 `endtime` 最晚为当日 19:00，`renew-till` 最晚为下一周周一 09:00。KDC 按账户状态、策略和请求条件签发票据；签发时间字段是实际有效期限的权威值。

![TGT 有效期、续订与重新进行身份验证](./image/diagrams/kerberos-ticket-lifetime.svg)

*补充示意图：续订发生在当前可续订票据仍有效、尚未达到 renew-till 且策略允许时。每张续订后的票据有自己的 endtime，但不会因续订而无限推迟原有的 renew-till。图中时间仅用于解释默认策略下的示例。*

续订与重新进行身份验证是两种不同的交换。续订使用仍有效的可续订 TGT 向 KDC 申请新 TGT；`renew-till` 只限定最后续订时间，不延长已过期 TGT 的可用性。当前 TGT 过期后，客户端必须重新执行 AS 交换并完成初始身份验证，才能取得新的 TGT。

还应区分票据失效与现有应用连接失效。例如，已经通过 SMB 或 HTTP 建立的应用会话有自己的生命周期。票据到期不会必然使所有已经建立的安全上下文、访问令牌和应用连接在同一时刻全部失效；需要再次进行身份验证时，则应取得满足条件的凭据。

**票据标志（Ticket Flags）**

票据标志是 KDC 在签发过程中确定的属性，而不是客户端可以随意改动的权限列表。请求中的 KDC Options、已签发票据中的 Ticket Flags，以及应用身份验证中的 AP Options 是三个不同层次的字段。

| 常见标志 | 说明 |
| --- | --- |
| INITIAL | 票据由初始 AS 交换签发，而不是通过已有 TGT 取得 |
| PRE-AUTHENT | 与初始身份验证中的预身份验证相关 |
| FORWARDABLE | 允许在适用协议及策略条件下进行后续转发；并不单独授权委派 |
| FORWARDED | 表示票据由转发相关流程产生或继承相应属性 |
| RENEWABLE | 票据可以在规定条件及最终期限内续订 |
| OK-AS-DELEGATE | KDC 提供的有关目标服务适合接受委派的信任提示，不等于任何委派请求都获准 |

这些标志应结合票据的服务主体、签发路径、有效期与域安全策略理解。例如，INITIAL 不等于 TGT 的唯一识别条件，FORWARDABLE 不等于资源访问权限，RENEWABLE 也不表示当前票据永不过期。

域管理员通过域级 Kerberos Policy 配置最大票据生存期、最长续订时间和时钟偏差。KDC 按域策略、账户条件和请求参数确定每张票据的实际时间字段；排查时应读取票据的 `authtime`、`starttime`、`endtime` 和 `renew-till`。细粒度密码策略（Fine-Grained Password Policy，FGPP）及密码设置对象（Password Settings Object，PSO）只管理密码和账户锁定策略，不设置 Kerberos 票据有效期。关于域级 GPO 的作用范围及 FGPP/PSO 的应用规则，参见[《Active Directory》第 3 卷：组策略与目录设计](./Active%20Directory%2C%205th%20%E4%B8%AD%E6%96%87%E7%89%88%EF%BC%88%E7%AC%AC3%E5%8D%B7%EF%BC%9A%E7%BB%84%E7%AD%96%E7%95%A5%E4%B8%8E%E7%9B%AE%E5%BD%95%E8%AE%BE%E8%AE%A1%EF%BC%89.md)第 11、12 章。

排查时先区分失败阶段：初始账户身份验证、KDC 目标服务解析与票据签发、服务端票据验证，还是身份验证后的资源授权。DNS 和时间同步是重要前提，却不能替代身份验证和授权机制。

#### 补充原理：Kerberos 加密类型、长期密钥与 RC4 迁移

Kerberos 的一次身份验证交换会使用多种加密类型（Encryption Type，Etype）和密钥用途。AS-REQ 预身份验证数据、AS-REP 客户端回复、TGT 加密部分、TGS-REP 客户端回复、服务票据和会话密钥分别按各自字段及密钥用途处理。排查时应读取具体票据或加密字段的 Etype，不能用“该会话使用 AES”概括整个交换。

**Kerberos 长期密钥的派生与存储**

- **RC4-HMAC**：历史 Windows Kerberos 中的 RC4 密钥与账户的 NT 密码哈希存在直接关系。这使得 NT 哈希在某些旧式 Kerberos 场景中也能充当长期密钥材料。
- **AES128 / AES256**：AES Kerberos 密钥通过密码到密钥（String-to-Key）派生过程产生，涉及密码、盐值和派生参数；它们不是把 NT 哈希简单改名为 AES 密钥。
- **AES-SHA2**：RFC 8009 定义了 AES128-CTS-HMAC-SHA256-128 和 AES256-CTS-HMAC-SHA384-192。Windows KILE 在 Windows 11 24H2 和 Windows Server 2025 及更高版本中支持这两种类型，但默认禁用；实际使用还取决于客户端、KDC、服务账户密钥及加密类型配置。对应 `msDS-SupportedEncryptionTypes` 位掩码分别为 `0x40` 和 `0x80`。这与 `0x18` 不同：`0x18` 仅表示 AES128/AES256 CTS-HMAC-SHA1。启用 AES-SHA2 时，应确认相关客户端、KDC 与服务账户都具备相应密钥材料；仅设置位掩码不会凭空生成缺失的密钥。参见 [MS-KILE：Encryption Types](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b3fa11e2-a878-4734-a9e2-2d77a5a06108)、[Supported Encryption Types Bit Flags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/6cfc7b50-11ed-4b4d-846d-6f08f0812919) 和 [MS-KILE：Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/1163bb03-7035-433e-b5a4-802247262d18)。

`msDS-SupportedEncryptionTypes` 是账户的加密能力标志位，不是密钥本身。KDC 选择 Etype 时，同时检查账户已生成的密钥、客户端和服务支持的算法、DC 版本及域策略。账户密码在 AES 密钥派生机制启用前设置、此后从未重置时，目录中没有 AES 密钥；重置账户密码会按适用的 Kerberos 密钥派生算法生成 AES 密钥。修改 `msDS-SupportedEncryptionTypes` 不会生成缺失的密钥。

**RC4 的安全现状**

RC4-HMAC 已属于需要迁移的旧式加密类型。Kerberoasting 等离线密码猜测风险与服务账户密钥强度直接相关：攻击者获得服务票据后，可以针对其加密部分离线猜测服务账户密码。AES 并不会让弱密码自动变得安全，但相较 RC4，现代 AES 密钥派生与加密类型提供了更强的防护基础。优先使用高熵服务账户密码或 gMSA，并确保服务账户具备适当的 AES 密钥。

还应区分 Windows Server 2025 对 **TGT 加密**与 2026 年对**服务票据签发**的两项变化。Windows Server 2025 的 KDC 已不再使用 RC4-HMAC 加密新签发的 TGT；但这不等于所有 RC4 服务票据都已在所有域控制器上自动禁用。CVE-2026-20833 及其 2026 年更新针对的是 KDC 为服务账户签发服务票据时对 RC4 等弱加密类型的使用，适用范围和强制阶段应按后续时间线单独判断。参见 [Microsoft：What's new in Windows Server 2025](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-windows-server-2025) 和 [KB5073381：CVE-2026-20833](https://support.microsoft.com/en-us/servicing/os/windows/2025/11/how-to-manage-kerberos-kdc-usage-of-rc4-for-service-account-ticket-issuance-changes-related-to-cve-2)。

CVE-2026-20833 是 Kerberos KDC 服务票据签发中的信息泄露漏洞。KDC 在默认加密配置下为仅支持 RC4 等弱加密类型的客户端签发服务票据时，攻击者可以获取弱加密票据并离线猜测服务账户密码。Microsoft 从 2026 年 1 月 13 日的 Windows 更新开始部署审计与强制执行机制。1 月更新不会自动启用完整防护；域管理员必须检查 KDCSVC 审计事件、清理 RC4 依赖，并将所有 DC 配置为 Enforcement mode。参见 [Microsoft KB5073381](https://support.microsoft.com/en-us/servicing/os/windows/2025/11/how-to-manage-kerberos-kdc-usage-of-rc4-for-service-account-ticket-issuance-changes-related-to-cve-2)。

| 时间 | Windows Kerberos 变化 |
| --- | --- |
| 2022 年 11 月安全更新 | 针对 CVE-2022-37966 的更新调整了未显式配置账户的默认加密行为，减少对 RC4 的依赖，但仍存在旧账户和兼容性场景 |
| 2026 年 1 月 13 日 | 初始部署阶段：更新增加 KDCSVC 审计事件，并引入 `RC4DefaultDisablementPhase` 部署控制；默认先记录风险，不自动启用强制模式。 |
| 2026 年 4 月 14 日 | 带手动回滚的 Enforcement 阶段：未显式设置 `msDS-SupportedEncryptionTypes` 的账户，KDC 默认加密类型改为 AES-SHA1（`0x18`）；管理员仍可使用临时部署控制回退。 |
| 2026 年 7 月 | 最终 Enforcement 阶段：Windows 更新移除 `RC4DefaultDisablementPhase` 注册表控制，并强制执行 RC4 加固；未显式配置兼容加密类型的 RC4 依赖服务将无法取得 RC4 服务票据。 |

KDC 将相关诊断事件写入域控制器的 **System** 日志，提供程序为 `Kdcsvc`。下表概括事件之间的关系；实际事件还包含账户、目标服务、域控制器、客户端地址、通告的 Etype 及可用密钥等字段：

| 事件 ID | 阶段与含义 | 主要触发条件 |
| --- | --- | --- |
| `201` | 审计警告；强制阶段对应 `203` | 客户端只通告 RC4，目标服务和 KDC 均依赖默认加密配置。 |
| `202` | 审计警告；强制阶段对应 `204` | 目标服务缺少 AES 密钥，且服务账户和 KDC 仍依赖默认配置。 |
| `203` | Enforcement 错误 | 客户端只通告 RC4，默认配置路径已不再允许 KDC 按旧方式签发票据。 |
| `204` | Enforcement 错误 | 目标服务没有可用 AES 密钥，KDC 因默认配置收紧而拒绝旧式票据签发。 |
| `205` | KDC 配置警告 | `DefaultDomainSupportedEncTypes` 被显式配置为包含 AES-SHA1 以外的加密类型；在 KDC 服务启动时记录，**不会升级为错误**。 |
| `206` | 审计警告；强制阶段对应 `208` | 客户端只通告 RC4，但目标服务或 KDC 已显式配置为仅支持 AES-SHA1。 |
| `207` | 审计警告；强制阶段对应 `209` | 服务账户显式配置为仅支持 AES-SHA1，但账户缺少相应 AES 密钥。 |
| `208` | Enforcement 错误 | 客户端未通告 AES-SHA1，而服务或 KDC 已显式配置为仅支持 AES-SHA1。 |
| `209` | Enforcement 错误 | 服务账户缺少 AES-SHA1 密钥，但服务或 KDC 的显式配置要求使用 AES-SHA1。 |

请求类事件按收到的 Kerberos 请求记录；Event 205 在 KDC 服务启动时检查并记录加密配置。

自 2026 年 7 月最终 Enforcement 阶段起，Windows DC 不再使用 RC4 作为未显式配置账户的默认加密类型。实际票据加密由 DC 更新状态、`DefaultDomainSupportedEncTypes`、账户 `msDS-SupportedEncryptionTypes` 和已生成的账户密钥共同决定。迁移前应审计用户、计算机、服务账户和非 Windows 集成，定位 RC4 请求，再更新账户密钥和服务配置。

Event 201、202、206 和 207 是审计阶段的警告事件；进入相应强制条件后，会分别对应 Event 203、204、208 和 209。Event 205 与具体票据请求不同，它提示 KDC 的显式默认加密配置仍包含非 AES-SHA1 类型；Microsoft 明确说明该事件不会转为错误，KDC 也会继续遵循管理员显式配置的值。审计阶段没有出现请求类事件，并不能证明所有非 Windows 设备和第三方服务都能顺利完成 AES 互操作，因为这些信号只覆盖特定的票据签发条件。对这类系统仍应在强制执行前进行实际兼容性测试。

还要区分两个经常被混为一谈的配置项：

- `msDS-SupportedEncryptionTypes` 是账户对象上的属性，表示该账户声明支持的加密类型；它不是实际密钥。
- `DefaultDomainSupportedEncTypes` 是 KDC 侧的默认配置，用于处理没有显式设置账户加密类型的情况。它不是 `msDS-SupportedEncryptionTypes`，也不是客户端的 `SupportedEncryptionTypes` 策略。

2026 年 4 月 14 日起，受影响 KDC 对未显式设置账户加密类型的默认支持值调整为 AES-SHA1（`0x18`）；2026 年 7 月更新进入最终强制阶段。不要为了让旧服务继续工作而全域恢复 RC4 默认值；如确有兼容需求，应先识别依赖，再按 Microsoft 指南仅对必要账户显式配置 `msDS-SupportedEncryptionTypes`。Windows Server 2025 不再读取旧注册表值 `REG_DWORD SupportedEncryptionTypes`（`HKLM\SYSTEM\CurrentControlSet\Control\Lsa\Kerberos\Parameters`）；应使用组策略“[Network security: Configure encryption types allowed for Kerberos](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/network-security-configure-encryption-types-allowed-for-kerberos)”。这一策略配置与账户属性 `msDS-SupportedEncryptionTypes`、KDC 默认值 `DefaultDomainSupportedEncTypes` 属于不同层次，不能互相替代。

非 Windows 服务仅支持 RC4 服务票据时，应先在对应服务账户的 `msDS-SupportedEncryptionTypes` 中显式配置 `0x24`，表示允许 RC4 服务票据并使用 AES 会话密钥；同时更新服务端 Kerberos keytab，使其包含与账户一致的密钥。该配置只应用于仍依赖 RC4 的服务账户。`DefaultDomainSupportedEncTypes = 0x24` 是 KDC 全域默认设置，会让所有未显式配置加密类型的账户继续使用 RC4，扩大离线密码猜测风险；只有账户级配置无法实施时，才按 Microsoft KB5073381 将其作为最后的兼容措施。长期方案是升级服务端设备和 Kerberos 实现，使其支持 AES-SHA1。参见 [KB5073381：RC4 与 AES 会话密钥兼容配置](https://support.microsoft.com/en-us/servicing/os/windows/2025/11/how-to-manage-kerberos-kdc-usage-of-rc4-for-service-account-ticket-issuance-changes-related-to-cve-2)。

参考：[MS-KILE：Encryption Types](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/fc59342d-e93c-498c-b030-53bbd6da9a11)、[MS-PAC：Generation of PAC Signatures](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/e64cd395-0177-48cc-9b8f-57b5f55c5afa)、[Extended KDC Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/9cf6f6ad-6b76-44b3-aefa-901aa1ff5a08)、[Server Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/a194aa34-81bd-46a0-a931-2e05b87d1098)、[KDC Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/3122bf00-ea87-4c3f-92a0-91c0a99f5eec)、[Microsoft：Detect and Remediate RC4 Usage](https://learn.microsoft.com/en-us/windows-server/security/kerberos/detect-remediate-rc4-kerberos)、[Kerberos KDC Configuration Keys](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-protocol-registry-kdc-configuration-keys)、[Windows Message Center：July 2026 RC4 Enforcement](https://learn.microsoft.com/en-us/windows/release-health/windows-message-center)、[KB5073381：CVE-2026-20833 Kerberos RC4 KDC 使用变更](https://support.microsoft.com/en-us/servicing/os/windows/2025/11/how-to-manage-kerberos-kdc-usage-of-rc4-for-service-account-ticket-issuance-changes-related-to-cve-2)、[Windows Server 2025：What's new](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-windows-server-2025)。

#### 补充原理：跨域 Kerberos 身份验证与 Referral TGT

跨域访问由客户端沿 Kerberos Realm 信任路径逐跳获取票据。账户域 KDC 不持有目标服务账户的长期密钥，因此不会替目标服务签发最终服务票据。客户端先取得引用票据（Referral TGT），再将其提交给下一跳 Realm 的 KDC，直至取得目标服务票据。

理解跨域身份验证时，先固定两个角色：

- **账户域（Account Domain）**：保存用户或计算机账户，是该安全主体的身份来源。
- **资源域（Resource Domain）**：保存用户要访问的服务和资源，负责为目标服务签发服务票据，并执行资源侧授权。

假设 Alice 属于 `ENG.EXAMPLE.TEST`，要访问 `SALES.EXAMPLE.TEST` 中的文件服务。两个域属于同一林，林根域为 `EXAMPLE.TEST`。本例使用经林根域转发的信任路径；建立快捷信任（Shortcut Trust）后，客户端可以沿更短的 Referral 路径请求目标域票据。

1. **取得本域 TGT**：Alice 已经通过 AS 交换取得 `ENG.EXAMPLE.TEST` 的 TGT。该票据由账户域的 `krbtgt` 密钥保护。
2. **请求跨域服务**：客户端向账户域 KDC 发送 TGS-REQ，目标 SPN 属于 SALES 域。账户域 KDC 根据 Active Directory 中的受信任域对象（Trusted Domain Object，TDO）及适用的名称路由信息，确定下一跳为林根域，并返回面向 `EXAMPLE.TEST` 的 Referral TGT。
3. **请求下一跳**：客户端把 Referral TGT 和新的认证器提交给林根域 KDC。若还需要继续转发，林根域 KDC 会签发下一张面向 `SALES.EXAMPLE.TEST` 的 Referral TGT。
4. **取得最终服务票据**：客户端将下一跳 Referral TGT 提交给 SALES 域 KDC。该 KDC 验证适用的域间信任凭据、票据及授权数据，解析目标 SPN，最后签发由目标服务账户密钥保护的 Service Ticket。
5. **访问服务**：客户端使用最终服务票据构造 AP-REQ，直接向目标服务证明身份。后续资源授权仍由目标服务及其本地安全策略执行。

![跨域 Kerberos Referral TGT 的逐跳处理](./image/diagrams/kerberos-cross-domain-referral.svg)

*补充示意图：Referral TGT 由当前 Realm 的 KDC 签发，客户端携带它向下一跳 KDC 请求；不是 KDC 之间直接转发用户的明文密码。*

**Referral TGT 与 Service Ticket 的区别**

| 凭据 | 目标接收方 | 加密保护 |
| --- | --- | --- |
| 本域 TGT | 本域 TGS | 本域 `krbtgt` 长期密钥 |
| Referral TGT | 下一跳 Realm 的 TGS | 对应的域间信任密钥 |
| 最终 Service Ticket | 指定的应用服务 | 目标 SPN 对应的服务账户长期密钥 |

Referral TGT 的服务主体为 `krbtgt/TARGET.REALM`。票据中的客户端身份仍是 Alice，不会因跨越 Realm 而变成中间域的普通用户账户。Kerberos 票据的 `transited` 字段记录跨 Realm 路径；Windows KDC 和应用服务器不检查该字段中的域，应用服务器还必须忽略 `TRANSITED-POLICY-CHECKED` 标志。因此，Windows 的跨域信任判断依据是 TDO、域间信任密钥、Referral 处理和 PAC SID Filtering，而不是 `transited` 字段。参见 [MS-KILE：Ticket Flag Details](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/de260077-1955-447c-a120-af834afe45c2) 和 [MS-KILE：Cross-Domain Trust and Referrals](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/bac4dc69-352d-416c-a9f4-730b81ababb3)。

**域间信任方向**

信任方向表示哪一方接受另一方域中主体的身份验证结果。以下从资源访问方向说明：

- 如果资源域信任账户域，账户域中的主体可以在其他条件满足时向资源域的服务进行身份验证。
- 这种信任不意味着账户域也自动信任资源域中的账户；单向信任不会自动变成双向信任。
- 双向信任表示双方都接受对方域的身份验证结果，但仍不表示双方用户自动获得彼此资源的访问权限。

本例中，`SALES.EXAMPLE.TEST` 是资源域，`ENG.EXAMPLE.TEST` 是账户域。SALES 域信任 ENG 域后，资源域 KDC 才会沿该信任路径处理 Alice 的 Referral TGT，并签发目标服务票据。

**PAC 在跨域过程中并不是原样转发**

账户域 KDC 在初始 TGT 的 PAC 中放入账户域身份和组信息。客户端携带 Referral TGT 向资源域 KDC 请求最终服务票据时，资源域 KDC 根据域间信任、SID Filtering、Claims Transformation 和资源域组成员关系重新处理授权数据，并构造最终服务票据使用的 PAC。

`KERB_VALIDATION_INFO` 中的以下字段分别表示账户域身份、额外 SID 和资源域组：

| PAC 字段 | 表示什么 | 所属范围 |
| --- | --- | --- |
| `LogonDomainId`、`UserId` | 账户域标识与用户 RID，可组合成用户 SID | 用户账户所在域 |
| `GroupIds` | 用户在账户域中的组 RID 及其属性 | 账户域组 |
| `ExtraSids` | 额外 SID 列表，例如其他域中的组 SID，以及符合条件的历史 SID 等 | 不同来源的附加身份 |
| `ResourceGroupDomainSid` | 资源域的 SID | 目标资源域 |
| `ResourceGroupIds` | 资源域中适用于该用户的域本地组 RID 及其属性 | 资源域本地组 |

`KERB_VALIDATION_INFO` 的 `UserFlags` 使用 `LOGON_EXTRA_SIDS` 标志表示 `ExtraSids` 中包含额外 SID，使用 `LOGON_RESOURCE_GROUPS` 标志表示 `ResourceGroupIds` 中包含资源域组成员关系。分析 PAC 时应结合这些语义标志和相应字段判断，不要只根据 `ExtraSids` 是否为空推断资源组是否存在。

**资源域 Domain Local Group 成员资格的计算**

用户的账户域全局组成员关系由账户域目录维护；目标文件服务器的权限则由资源域 Domain Local Group 授予。账户域 KDC 不维护资源域的域本地组成员关系，因此资源域 KDC 在签发最终服务票据时负责解析并写入相应资源组信息。

对于 TGS 请求签发的每张服务票据，除跨 Realm TGT 外，MS-KILE 要求 KDC 必须在 PAC 中填充用户在资源域的 Domain Local Group 成员关系。使用 Active Directory 作为账户数据库时，KDC 必须调用 `GetResourceDomainInfo`，以用户 SID、账户域 `GroupIds` 中的组 SID，以及 `ExtraSids` 中来自其他域的组 SID 为输入，查询目标资源域中与这些主体相关的域本地组。

查询完成后，KDC 必须将 TGT PAC 中已经填充的字段复制到新 PAC，再把返回的资源域组成员关系追加到相应字段。新加入的资源组记录，其 `Attributes` 按规范将 A、B、C、E 位设为 1，其余位清零。采用压缩表示时，`ResourceGroupDomainSid` 标识资源域，`ResourceGroupCount` 表示资源组条目数量，`ResourceGroupIds` 保存相应组 RID 与属性。

例如：

1. Alice 的账户位于 `ENG.EXAMPLE.TEST`，属于账户域中的 `GG-Finance-Users` 全局组。
2. `SALES.EXAMPLE.TEST` 中存在 `DL-Finance-Reports-Read` 域本地组。
3. 资源域将 `GG-Finance-Users` 或 Alice 本人加入 `DL-Finance-Reports-Read`。
4. 当 SALES 域 KDC 为文件服务签发最终服务票据时，会根据相应的跨域 SID 和资源域成员关系解析资源组。
5. 这些资源域组信息进入新 PAC 的 `ResourceGroupDomainSid` 与 `ResourceGroupIds` 字段；目标服务器随后可以在访问令牌构建和资源访问检查中使用相应身份。

资源组采用哪种 PAC 表示方式，取决于资源 SID 压缩禁用位：只有当应用服务器服务账户和 `krbtgt` 账户的 `KerbSupportedEncryptionTypes` 都未设置该位时，KDC 才使用 `ResourceGroupDomainSid` 与 `ResourceGroupIds` 的压缩表示；只要其中任一账户设置了该位，资源域组 SID 就会加入 `ExtraSids`。该标志对应 `msDS-SupportedEncryptionTypes` 中的 Resource-SID-compression-disabled（I）位，数值为 `0x00080000`（即 `0x80000`，第 19 位）。因此，分析 PAC 时不能只搜索 `ExtraSids`，也不能假设所有资源域组都一定出现在该字段中。

**Foreign Security Principal 与资源域组**

将外部域用户或组加入资源域的 Domain Local Group 时，Active Directory 会在资源域的 `ForeignSecurityPrincipals` 容器中创建外部安全主体对象（Foreign Security Principal，FSP）。FSP 的 `objectSid` 保存外部主体的 SID，使该主体能够成为资源域组的成员。

FSP 不是复制到资源域中的普通用户账户：

- 它不为外部用户创建新的本地密码。
- 它不改变外部账户的 `objectSid`。
- 它本身不授予文件或应用访问权限。
- 它的作用是让资源域的组成员关系能够引用外部安全主体。

资源域 KDC 在处理目标服务票据时，会沿 FSP 所表示的 SID 解析资源域组成员关系。最终参与授权的是 PAC 中的组 SID 和目标资源上的访问控制规则；FSP 对象本身不授予资源访问权限。

**sIDHistory 与 ExtraSids 不是同一个概念**

`sIDHistory` 是 Active Directory 安全主体对象上的多值目录属性，用于保存该对象从其他域迁移时的历史 SID。对象迁移到新域后会取得新的 `objectSid`；旧 SID 可以保留在 `sIDHistory` 中，以便迁移后的账户继续访问仍使用旧 SID 配置 ACL 的资源。

`ExtraSids` 是 PAC 中承载额外 SID 的协议字段，内容包括适用的其他域组 SID 和从目录授权信息取得的历史 SID。它与目录属性 `sIDHistory` 的区别如下：

| 项目 | sIDHistory | ExtraSids |
| --- | --- | --- |
| 所属层次 | Active Directory 目录属性 | Kerberos PAC 数据结构 |
| 存储位置 | 用户、组等安全主体对象 | 票据中的 PAC |
| 主要作用 | 保留迁移前的 SID 身份 | 在身份验证过程中传递额外 SID |
| 生命周期 | 随目录对象及其属性维护 | 随 KDC 签发的票据及 PAC 生命周期变化 |

`sIDHistory` 是目录属性，`ExtraSids` 是 PAC 字段；`ExtraSids` 中的 SID 不都来自 `sIDHistory`。历史 SID 使迁移后的主体继续匹配旧资源 ACL。攻击者向高权限账户写入未经授权的 `sIDHistory` 时，会将旧 SID 对应的权限带入新账户。跨信任边界传递时，历史 SID 还要接受 SID Filtering 检查。

**SID Filtering（SID 筛选）**

SID Filtering 根据信任边界类型和 SID 类别决定接收方采信哪些 SID。它不会统一删除所有非账户域 SID；同一个 SID 在不同信任边界下按照不同规则处理。

常见信任边界可以概括如下：

| 信任边界 | 主要处理原则 |
| --- | --- |
| 同一域内边界（WithinDomain） | 同一域中的域控制器相互信任；这不是跨域信任边界。 |
| 同一林中的普通域信任（WithinForest） | 林内父子域和快捷信任属于同一林边界；林内域控制器相互信任，SID 筛选规则与跨林信任不同。 |
| 隔离的林内信任（QuarantinedWithinForest） | 对来自被隔离域的 SID 采用更严格限制，仅允许协议规定的企业域控制器 SID 和受信任域对象所描述的 SID 等。 |
| 林信任（CrossForest） | 允许来自受信任林域的适用 SID 通过，但不会允许将资源林本地的 SID 冒充为来自另一林的授权身份。 |
| 外部域信任（External） | 允许受信任域的适用 SID 通过，同时过滤资源林本地身份及其他不符合边界规则的 SID。 |
| 隔离的外部信任（QuarantinedExternal） | 只允许来自受信任域的 SID 通过，边界限制比普通外部信任更严格。 |
| 特权身份管理信任（PrivilegedIdentityManagement，PIM） | 一种特殊的外部管理信任；信任方允许来自受信任 PIM 域的 PAC 携带本地林 SID，但仍会过滤 EDC SID，并要求对入站声明执行转换。这里的 PIM 是 MS-PAC 定义的信任边界类型，不是 Microsoft Entra Privileged Identity Management 产品，也不是普通跨林信任。 |
| 成员服务器边界（Member） | 除始终需要过滤的 SID 外，还会过滤带有本机 SID 前缀的 SID，防止远程 PAC 冒充本机身份。 |

MS-PAC 进一步将 SID 分为不同处理类别：

| 类别 | 含义 |
| --- | --- |
| `AlwaysFilter` | 不允许通过任何信任边界的 SID。 |
| `ForestSpecific` | 与特定林相关的特殊 SID；在 `QuarantinedWithinForest`、`CrossForest`、`External` 和 `QuarantinedExternal` 边界中会被过滤，但 **PAC 来源域自身的 ForestSpecific SID 适用规范例外**。例如，在普通 `CrossForest` 或 `External` 信任中，来自受信任外部林的 PAC 可以携带其来源域自己的 Domain Admins SID；不能借此携带该林其他域（尤其是接收方林）的 ForestSpecific SID。`QuarantinedWithinForest` 仍受其更严格的独立允许列表约束，只允许 EDC SID 和 TDO 所描述的 SID。该规则阻止的是跨边界冒充其他域的林级或域级特殊身份，而不是一概删除来源域自身的特殊组 SID。 |
| `EDC` | 企业域控制器 SID（`S-1-5-9`）；在 `CrossForest`、`External`、`QuarantinedExternal` 和 `PIM` 边界中被过滤，在适用的林内边界中保留。 |
| `DomainSpecific` | 与正在处理 PAC 的本地域有关、格式为 `S-1-5-21-<Domain>-<ConstantRid>` 的特殊 SID；当 SID 的域部分匹配本地域且 RID 属于该类别的常量 RID，或 PAC 中的 SID 不匹配 `LogonDomainId` 时，会按规范被过滤。对于 `CrossForest` 和 `External` 边界，如果 PAC 的 `LogonDomainId` 指向本地林中的域，跨越该信任边界的身份验证会因授权数据无效而失败。 |
| `NeverFilter` | SID Filtering 不会删除该类别的 SID；这并不表示该 SID 自动获得授权。 |

除了上述 SID 类别，MS-PAC 的 SID pattern 表还定义了两种与信任配置有关的附加筛选规则。它们不是新的 SID 语义类别，而是信任方选择更严格筛选模式时使用的匹配规则：

- **All Except on trusted domain object（TDO）**：如果信任方配置为“除 TDO 外全部筛选”，域控制器会筛除所有不属于该受信任域的 SID。
- **All Except on Forest Trust Information（FtInfo）**：如果信任方配置为“除 FtInfo 外全部筛选”，域控制器会筛除所有不属于受信任林中已信任域 SID 集合的 SID。FtInfo 默认包含受信任林的全部域 SID，也可以配置为其中的子集。

这两种规则应与 `ForestSpecific`、`DomainSpecific` 等 SID 类别区分：前者由信任配置决定筛选范围，后者根据 SID 本身的类别及其与 PAC 来源域的关系决定处理方式。

`Domain Admins` 和 `Enterprise Admins` 等特殊域组 SID，必须结合 PAC 来源域及信任边界判断。SID 文本前缀本身不能决定其是否通过筛选。

SID Filtering 对不允许通过的 SID 执行筛除；当 PAC 的关键域标识或授权结构违反协议要求时，KDC 会拒绝跨域身份验证。处理结果由信任边界和 SID 类别决定。

**限时成员资格与授权信息有效期**

AD DS 的 PAM 可选功能同时支持限时成员链接与 Shadow Principal 扩展。`msDS-ShadowPrincipal` 表示外部林主体，`msDS-ShadowPrincipalSid` 保存对应的外部 SID。MS-ADTS 的 GetUserLogonInfo 将普通成员资格扩展与影子主体扩展的结果汇总，并处理两者的 MaxValidityTimeHint。其中 ExpandShadowPrincipal 返回相关成员资格最早的过期时间；全部为永久成员资格时返回 0。参见 [MS-ADTS §3.1.1.13.5](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/23b503c1-1db4-4d15-9cfa-35372e52feb5)。该提示表示授权信息的有效性时间边界，不是访问令牌的过期字段，也不直接等同于 Kerberos 票据的 EndTime。KDC 的票据期限处理与资源服务的会话管理仍属于不同层次。跨林授权仍需考虑信任策略与资源访问检查。参见第1卷 PAM 可选功能，以及 [MS-ADTS §3.1.1.13.3](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/2a1025fe-23a7-4320-b79a-001f99c28ed8) 和 [MS-ADSC §2.151](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adsc/5e4a3007-10de-479e-b0a4-3a96271e2640)。

**Claims Transformation（声明转换）**

声明转换与 SID Filtering 有联系，但不是同一种机制。

SID Filtering 主要根据 SID 的来源、类别和信任边界决定哪些 SID 可以继续传递。声明转换则针对 PAC 中的声明（Claims），按照管理员配置的规则检查声明类型和值，并执行过滤、映射或重新签发。

声明类型是在林范围内定义的。两个林即使都使用名为 `Department` 的声明，也不能假设它们具有相同的定义和值语义。跨林访问时，资源林可以配置声明转换规则：

- 允许来自账户林的特定声明。
- 丢弃不符合要求的声明类型或值。
- 将账户林的声明类型映射到资源林能够识别的声明类型。
- 根据输入声明生成资源林认可的新声明。

Microsoft 的跨林声明转换规范进一步明确：如果信任关系没有关联声明转换策略，出站方向（账户林向外发送）会原样保留输入声明；入站方向（资源林接收外部声明）则会丢弃这些声明。配置了策略后，才按照策略规则执行允许、拒绝或转换。换言之，账户侧林默认允许适用的出站声明通过，而资源侧信任林默认不会采信未经过策略处理的入站声明。参见 [MS-ADTS：TransformClaimsOnTrustTraversal](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/ad56132d-3f53-494e-93c6-4899e828c7ef)。

还需要区分未配置策略与策略无效：入站转换的输出若包含资源林未定义的声明类型，这些声明将被丢弃；若转换策略存在语法或存储错误，则该信任关系对应方向不产生输出声明，包括出站方向。这是故障安全处理，并非回退到未配置策略时的默认行为。参见 [Claims Transformation Rules Language](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/claims-transformation-rules-language)。

因此，SID Filtering 解决的是 SID 授权身份跨边界的问题；Claims Transformation 解决的是声明类型和值如何跨边界被认可的问题。二者都不能替代最终资源 ACL 检查。这里的 Claims Transformation 发生在 AD DS 林信任和 Kerberos PAC 的处理链路上，不是 AD FS 信赖方（RP）令牌签发时的声明规则。后者在本书第 5 卷第 21 章中讨论，处理的是 AD FS 输入声明与面向应用程序输出令牌之间的映射。

**Selective Authentication（选择性身份验证）**

选择性身份验证将外部主体的身份验证范围限制在资源林中明确授权的计算机或服务。建立林信任不会自动授予外部用户向资源林所有服务进行身份验证的权限。

启用选择性身份验证后，外部主体需要在目标服务对应的 Active Directory 账户安全描述符上获得 `Allowed to Authenticate`（允许进行身份验证）扩展权限。该权限由目录控制访问权定义，GUID 为：

`68b1d179-0d15-4d4f-ab71-46152e79a7bc`

KDC 在目标服务 SPN 对应的 Active Directory 账户对象上检查 `Allowed to Authenticate` 权限。SPN 注册在计算机账户时，检查该计算机账户；SPN 注册在域用户或托管服务账户时，检查对应服务账户。授权对象由 SPN 的实际注册位置决定，不由服务进程所在主机名称决定。

这里要区分三种权限：

- **Allowed to Authenticate**：允许主体向指定计算机或服务进行身份验证。
- **登录权利（Logon Rights）**：控制主体能否采用某种登录类型登录计算机。
- **资源 DACL 权限**：控制主体是否可以读取文件、修改目录对象或执行应用程序操作。

这三者不是同一个授权检查。允许外部用户向 FILE01 的服务进行身份验证，不等于允许该用户读取 FILE01 上的文件。

这两个 SID 表达互斥的组织边界：`OTHER_ORGANIZATION`（`S-1-5-1000`）表示主体来自其他组织；`THIS_ORGANIZATION`（`S-1-5-15`）表示主体属于当前组织。如果 PAC 中存在 `OTHER_ORGANIZATION`，就不得同时出现 `THIS_ORGANIZATION`。在适用的同组织身份验证上下文中，Windows 可以在访问令牌中加入 `THIS_ORGANIZATION`；这两个 SID 都不是普通域组，也不会单独授予文件或应用访问权限。

**把跨域身份验证与资源授权串起来**

继续使用 Alice 的例子：

1. Alice 在账户域通过 Kerberos 初始身份验证，取得本域 TGT。
2. 客户端沿适用信任路径取得 Referral TGT，并向资源域 KDC 请求文件服务票据。
3. 资源域 KDC 根据 TDO、信任边界及适用名称路由处理跨域请求。
4. KDC 对 PAC 执行 SID Filtering，并在适用环境中执行 Claims Transformation。
5. KDC 根据 Alice 的账户域 SID 和组成员关系，解析资源域中的 Domain Local Groups，并把相应信息写入最终 PAC。
6. 如果资源林启用了 Selective Authentication，目标服务账户还必须满足 `Allowed to Authenticate` 的权限检查。
7. 资源域 KDC 签发最终服务票据。目标服务验证票据并建立安全上下文。
8. 文件服务结合有效访问令牌、共享权限、NTFS DACL 和本次请求的访问掩码，决定是否允许 Alice 读取文件。

![跨域 PAC、SID 筛选、资源组扩展与选择性身份验证](./image/diagrams/kerberos-pac-trust-boundary.svg)

*补充示意图：跨域 PAC 的逻辑处理关系。SID 筛选、声明转换、资源域组成员资格扩展和选择性身份验证是不同的策略检查；图示表达它们与最终服务票据的依赖关系，不表示 KDC 内部固定的逐条执行顺序。*

跨域访问必须同时满足以下条件：存在可用的信任和 Referral 路径；资源域接受相应身份与授权数据；目标服务通过选择性身份验证等身份验证许可；最终资源 ACL 授予请求所需的访问权。任一条件不满足，访问即失败。

关于林与域信任的基本结构，参见[《Active Directory》第 1 卷：核心概念与架构基础](./Active%20Directory%2C%205th%20%E4%B8%AD%E6%96%87%E7%89%88%EF%BC%88%E7%AC%AC1%E5%8D%B7%EF%BC%9A%E6%A0%B8%E5%BF%83%E6%A6%82%E5%BF%B5%E4%B8%8E%E6%9E%B6%E6%9E%84%E5%9F%BA%E7%A1%80%EF%BC%89.md)第 2 章；关于目录对象安全描述符、ACE 和扩展权限，参见[《Active Directory》第 4 卷：权限审核与运维维护](./Active%20Directory%2C%205th%20%E4%B8%AD%E6%96%87%E7%89%88%EF%BC%88%E7%AC%AC4%E5%8D%B7%EF%BC%9A%E6%9D%83%E9%99%90%E5%AE%A1%E6%A0%B8%E4%B8%8E%E8%BF%90%E7%BB%B4%E7%BB%B4%E6%8A%A4%EF%BC%89.md)第 16 章。

参考：[RFC 4120：Cross-Realm Operation](https://datatracker.ietf.org/doc/html/rfc4120#section-1.2)、[RFC 6806：Kerberos Principal Name Canonicalization and Cross-Realm Referrals](https://www.rfc-editor.org/rfc/rfc6806.html)、[MS-KILE：Cross-Domain Trust and Referrals](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/bac4dc69-352d-416c-a9f4-730b81ababb3)、[MS-PAC：SID Filtering and Claims Transformation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280)、[MS-PAC：KERB_VALIDATION_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73)、[MS-KILE：Domain Local Group Membership](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/e55ad922-4940-432d-a253-41919d6efd24)、[MS-PAC：Rules for SID Inclusion in the PAC](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/6dd1b247-2a81-4450-8844-35fd5f3e7ac4)、[MS-ADTS：Foreign Security Principals Container](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/5aa09c90-c5db-4e97-98d0-b7cdd6bc1bfe)、[MS-ADA3：sIDHistory](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada3/1c47c6a0-e614-49e5-bef3-f42f71f5eeb2)、[Allowed-To-Authenticate extended right](https://learn.microsoft.com/en-us/windows/win32/adschema/r-allowed-to-authenticate)、[Deploy Claims Across Forests](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/deploy-claims-across-forests)、[Forest.GetSelectiveAuthenticationStatus](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.forest.getselectiveauthenticationstatus?view=netframework-4.8.1)。

#### 委派与协议转换

在具有 Web 前端和独立数据库后端的应用中，用户先向 Web 应用完成身份验证，再由 Web 应用访问数据库。数据库连接使用的身份由应用的身份传递模型决定：可以是 Web 服务账户，也可以是经过 Kerberos 委派的用户身份。

Web 应用使用自身服务账户连接数据库时，数据库看到的是应用账户；应用负责执行每位用户的业务授权，这称为受信任子系统（Trusted Subsystem）模型。数据库需要识别具体用户时，前端必须在 KDC 策略允许的范围内代表用户取得后端服务票据，再使用该票据访问数据库。Kerberos 委派解决的就是这一身份传递问题。

理解委派时，先区分四个参与身份：

| 身份 | 在流程中的作用 | 安全边界 |
| --- | --- | --- |
| 用户（User） | 发起业务请求，并由前端完成第一跳身份验证 | 用户身份必须先经过可信验证，不能只相信客户端提交的用户名 |
| 前端服务（Front-end Service） | 接收用户请求，并以自己的服务身份向 KDC 申请票据 | KDC 检查的是这个服务主体是否获准代表用户委派 |
| 后端服务（Back-end Service） | 接收前端提交的 Kerberos 服务票据 | 它根据票据识别用户，再执行自己的资源授权 |
| KDC | 验证票据、检查委派策略并签发后端服务票据 | 它不会因为前端声称某用户已登录，就无条件接受该身份断言 |

这里有三个容易混淆的动作：

- **身份验证（Authentication）**：确认请求者是谁。例如，Web 应用验证用户提交的密码、证书或其他登录凭据。
- **模拟（Impersonation）**：进程或线程在本机安全上下文中以另一个身份执行操作。它本身不意味着该身份可以被带到另一台服务器使用。
- **委派（Delegation）**：在 KDC 和目录策略允许的范围内，使前端能够取得代表用户访问指定后端服务的 Kerberos 凭据。

因此，前端即使已经在本机模拟了用户，也不代表它自然拥有访问远程 SQL Server 的用户凭据。Windows 的本地模拟令牌与 Kerberos 服务票据属于不同层次；委派机制负责解决跨服务边界的身份传递问题。反过来，取得代表用户的服务票据也不等于数据库一定允许该用户查询数据，后端仍需执行数据库角色和对象权限检查。

协议转换（Protocol Transition）将第一跳身份验证与后端 Kerberos 身份验证分离。前端通过表单、证书或其他受信任机制验证用户，再通过 S4U 扩展向 KDC 请求代表该用户的 Kerberos 服务票据。协议转换不使用用户密码派生 Kerberos 密钥，也不把用户 TGT 交给前端。KDC 验证发起请求的服务主体身份，并按委派策略决定是否签发代表用户的票据。

##### 委派（Delegation）

受信任子系统（Trusted Subsystem）模型如图 10-6 所示。用户先向 Web 应用完成身份验证，应用根据业务规则判断用户可访问的数据。连接数据库时，应用使用自身服务身份，数据库识别的是应用账户，而不是终端用户的域身份。数据库仍会对应用账户执行自身的权限检查。

![受信任子系统模型](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663439.webp)

图 10-6. 受信任子系统模型

受信任子系统模型由前端应用执行用户级授权，数据库连接身份本身不能区分终端用户。图 10-7 展示了委派模型：前端以代表用户的 Kerberos 身份连接后端，SQL Server 据此执行数据库级授权。前端仍须执行自身的业务授权检查。

![对后端服务的委派访问](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663440.webp)

图 10-7. 对后端服务的委派访问

传统 Kerberos 约束委派使 Web 服务取得一张面向 SQL 服务、代表当前用户的服务票据（Service Ticket）。图 10-8 展示其逻辑流程：

1. 用户请求一张面向前端服务的服务票据。
2. 用户将这张服务票据作为请求的一部分提交给前端服务器。
3. 前端服务将用户提供的、面向前端自身的服务票据作为证据票据提交给 KDC，并请求签发一张代表该用户、面向后端服务的服务票据。KDC 验证证据票据，并检查前端服务是否获得相应的委派权限。
4. 前端服务使用签发给后端的服务票据和相应会话凭据完成后端 Kerberos 身份验证。后端依据所识别的用户身份及自身安全规则判断访问权限。

![委派期间的 Kerberos 消息流](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663441.webp)

图 10-8. 委派期间的 Kerberos 消息流

上述过程称为委派（Delegation）。KDC 根据目录中的委派配置判断前端服务是否有权代表用户访问指定后端。前端身份验证、本地模拟和取得后端服务凭据是三个独立的安全条件，必须分别满足。

在传统约束委派（Constrained Delegation）中，允许的后端服务范围与前端服务账户关联。管理员可以通过 Active Directory 用户和计算机（ADUC）的“委派”选项卡管理这种配置。后面还将介绍以资源账户为中心的约束委派模型。

传统约束委派将一个或多个目标服务主体名称（SPN）关联到前端服务账户。配置委派时，前端主体必须与实际向 KDC 请求票据的网络身份一致：使用专用域账户或托管服务账户运行的服务，以该服务账户作为前端主体；使用 Local System 或 Network Service 的域成员机服务，以计算机账户作为前端主体。

假设有一个场景：在 *COHO-CHI-WEB01* 服务器上以*网络服务( Network Service )*运行的 Web 应用程序需要委派到一台 SQL 服务器，该服务器以 *svc.DB01Service* 用户账户运行，SPN 为 `MSSQLSvc/DB01.cohovines.com:1433`。要配置此委派，请在 ADUC 中找到 *COHO-CHI-WEB01* 计算机账户：

1. 选择图 10-9 中所示的"委派"选项卡。

   ADUC 只在账户具备相应服务身份条件时显示“委派”选项卡。用户账户配置委派前，先确认该账户确实承载服务 SPN；不要为显示选项卡添加虚假 SPN。传统 KCD 的目标 SPN 列表保存在前端服务账户的 `msDS-AllowedToDelegateTo` 属性中。

2. 选择"信任此计算机以委派给指定服务"。

   图 10-9 中的“信任此计算机以委派给任何服务（仅 Kerberos）”选项启用*无约束委派（Unconstrained Delegation）*。Windows 2000 只支持这种委派模式。启用后，前端服务可以代表已通过身份验证的用户访问网络中的任意服务，委派范围不再受目标 SPN 列表限制；前端主机被攻陷时，攻击者也可能滥用该主机持有的可转发用户 TGT。现代域环境应优先使用传统 KCD 或 RBCD，将委派范围限制在明确授权的后端服务。

3. 单击"添加"，然后单击"用户或计算机"。

4. 找到 *svc.DB01Service*。单击"确定"。

5. 选择要委派到的 SPN，如图 10-10 所示。

6. 单击"确定"。

![服务委派配置](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663442.png.webp)

图 10-9. 服务委派配置

![添加委派目标服务](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663443.png.webp)

图 10-10. 添加委派的服务

要让 *COHO-CHI-WEB01* 服务器能够委派到 `MSSQLSvc/DB01.cohovines.com:1433` 这个 SPN,以上设置就已足够。如果您运行的是 Windows Server 2012 并满足以下要求,还可以使用 Windows PowerShell 以另一种方式配置委派:

- 前端服务运行在 Windows Server 2012 或 Windows 8 计算机上。
- 后端服务运行在 Windows Server 2003 或更高版本的计算机上。
- 前端服务所在域中至少存在一台 Windows Server 2012 域控制器( Domain Controller ,DC)。
- 后端服务所在域中至少存在一台 Windows Server 2012 域控制器。

传统 KCD 将允许访问的后端 SPN 列表保存在前端账户；基于资源的约束委派（Resource-Based Constrained Delegation，RBCD）则将允许代表用户访问资源的前端主体保存在后端资源账户。RBCD 使资源管理员能够直接管理指向自身资源的委派授权。

若要配置前面讨论的场景,您可以运行以下 PowerShell 命令:

```
Set-ADUser svc.DB01Service -PrincipalsAllowedToDelegateToAccount COHO-CHI-WEB01$
```

RBCD 支持符合域间信任和 KDC 协议要求的跨域服务场景。与传统 KCD 不同，RBCD 将委派授权存储在后端资源账户上。跨域信任、Referral 路径和资源访问权限仍分别执行检查。

##### 协议转换（Protocol Transition）

协议转换（Protocol Transition）使前端服务在用户未使用 Kerberos 完成第一跳身份验证时，仍可在委派策略允许的范围内代表该用户访问后端服务。典型场景是 Web 应用使用表单或证书验证用户，而后端资源要求 Kerberos 用户身份。

协议转换不把用户密码转换成 Kerberos 密钥，也不把用户 TGT 交给前端。它使用 S4U（Service for User）扩展：前端服务以自己的 Kerberos 身份向 KDC 请求代表用户的服务票据。前端必须先可靠地验证用户；KDC 再独立检查该前端是否获准代表用户访问指定后端。

###### S4U2Self：取得代表用户、面向前端自身的服务票据

S4U2Self 允许服务使用自己的 TGT 向 KDC 发起 TGS 请求，取得一张目标为服务自身、但客户端身份为指定用户的服务票据。它常用于两类场景：

- 前端已经通过表单、证书或其他可信机制验证用户，希望取得该用户的 PAC 和组身份，以便在本机执行授权检查。
- 前端需要先取得一张代表用户、面向自身的证据票据（Evidence Ticket），再将其用于后续 S4U2Proxy 请求。

S4U2Self 使用的身份断言数据有两种格式：`PA-FOR-USER`（padata type `129`）和 `PA-S4U-X509-USER`（padata type `130`）。二者都用于告诉 KDC 服务希望代表哪位用户取得面向自身的服务票据，但它们的字段布局、校验方式和现代 Windows 客户端的优先顺序不同。**不要再把 `PA-S4U-X509-USER` 简化成“只有拿到用户证书时才使用的格式”。**

**`PA-FOR-USER`（129，旧式兼容格式）**

该结构以用户名和 Realm 标识用户，主要字段包括：

- `userName`：用户主体名称。
- `userRealm`：用户所属 Kerberos Realm。
- `auth-package`：认证包名称，必须为 `Kerberos`。
- `cksum`：对身份标识字段计算的带密钥校验值。MS-SFU 对这一旧式结构定义 `KERB_CHECKSUM_HMAC_MD5`，密钥为发起 S4U2Self 请求的服务 TGT 会话密钥，Kerberos Key Usage Number 为 `17`（`KERB_NON_KERB_CKSUM_SALT`）。校验输入不是整段 ASN.1 DER，而是按协议构造的 `S4UByteArray`：先将 `userName.name-type` 编码为 4 字节小端整数，再依次连接 `userName.name-string` 中按 KerberosString 编码的字符串、`userRealm` 和 `auth-package` 字符串；字符串连接时不包含结尾的空字符。这保护服务提交的身份断言，不能将其理解为用户凭据的证明。

**`PA-S4U-X509-USER`（130，当前优先格式）**

该结构的 `S4UUserID` 包含 `nonce`、可选的 `cname`、`crealm`、可选的 `subject-certificate` 和可选的 `options`。其中，用户身份可以由**用户名与 Realm** 表示，也可以由用户证书表示；`subject-certificate` 是可选字段，存在时装载的是**用户证书**，不是服务证书。因此，即使服务没有用户证书，也可以通过 `cname` 和 `crealm` 使用这一结构。名称中的 X509 不表示每次 S4U2Self 都必须提供 X.509 证书。

它的校验值覆盖 `S4UUserID` 的 DER 编码，使用服务 TGT 的会话密钥及与该会话密钥加密类型相匹配的 Kerberos checksum，默认 Key Usage 为 `26`。如果请求设置 `KERB_S4U_OPTIONS_use_reply_key_usage`，且 KDC 支持该选项，KDC 会使用 Key Usage `27` 对响应签名，并在响应中返回相同选项；否则响应继续使用 `26`。这与旧式 `PA-FOR-USER` 的 HMAC-MD5 / Key Usage `17` 算法不是同一套校验规则。参见 [MS-SFU：PA-S4U-X509-USER](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/cd9d5ca7-ce20-4693-872b-2f5dd41cbff6)。

**2026 年客户端行为与旧式 S4U 兼容性**

Microsoft 在 2026 年 1 月 13 日更新 MS-SFU 客户端行为：Windows 客户端默认在 `KRB_TGS_REQ` 中发送 `PA-S4U-X509-USER`，只有在确有兼容性需要时才发送 `PA-FOR-USER`。当 KDC 支持 type `130` 时，会在 `KRB_TGS_REP` 中返回相应 padata，并提供规范化后的用户 `cname`；服务在继续追逐跨 Realm Referral 时，必须使用响应中的规范化 `cname` 更新后续 S4U 请求中的身份字段。若服务只发送 `PA-S4U-X509-USER`，却没有在响应中收到该 padata，协议要求服务登录失败，而不能把响应默认为成功。参见 [MS-WINPROTLP：What’s New and Changed](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-winprotlp/e168a474-7de2-421c-b460-91adf87692a3)、[MS-SFU：Service Sends S4U2Self KRB_TGS_REQ](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/169d1301-0a0b-430e-9f01-628870a0dc8a) 和 [MS-SFU：Service Receives S4U2Self KRB_TGS_REP](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/e0bd7475-d420-466b-9e6d-a8321297fc96)。

MS-SFU 的 2026 年 12 月 8 日发布版本为 26.0。其产品行为附录在 **3.1.1（SFU 客户端的数据模型）**中记录了 `PhaseOutOldStyleS4U`：未安装 [CVE-2026-20849](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-20849) 更新的 Windows 10 及以后版本、Windows Server 2008 及以后版本，将该开关设为 `FALSE`。这属于发起 S4U 请求的服务（Service 1）一侧的客户端行为，不是 KDC 的注册表策略。判断旧式 `PA-FOR-USER` 是否仍会被发送，应检查服务主机的更新状态、该客户端开关及实际 padata；判断 KDC 是否接受 type `129`，则是另一项服务器端兼容性检查。不要把它与后文 KDC 端的 `NonForwardableDelegation` 强制检查混为一谈。参见 [MS-SFU：Published Versions and Appendix A — Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/)。

旧式 `PA-FOR-USER` 还存在特定的实现互操作差异。Impacket PR #2192 于 2026 年 5 月提出，报告部分 Windows Server 2025 KDC 在服务 TGT 使用 AES 会话密钥时，会拒绝采用 HMAC-MD5 `cksumtype` 的旧式 `PA-FOR-USER` 请求，并要求校验类型与 TGT 会话密钥的加密类型匹配。该问题针对 padata type `129`，属于第三方实现互操作问题，不是 Microsoft 对 MS-SFU 规范的修改，也不能套用到 type `130`；`PA-S4U-X509-USER` 按 TGT 会话密钥加密类型选择 checksum。排查旧式请求时，应同时检查 TGT 会话密钥的 enctype、`PA-FOR-USER` 的 `cksumtype` 和 KDC 返回的错误。Impacket PR #2192 截至 2026 年 12 月 23 日仍处于 Open 状态。参见 [MS-SFU：PA-FOR-USER](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/aceb70de-40f0-4409-87fa-df00ca145f5a) 和 [Impacket PR #2192：PA-FOR-USER checksum interoperability fix](https://github.com/fortra/impacket/pull/2192)。

当被代表用户位于另一个 Realm 时，服务还需要定位用户账户所在 Realm，并沿适用信任路径取得面向该 Realm 的 TGT。S4U2Self 数据会随沿途的 TGS 请求继续传递；现代客户端默认使用 `PA-S4U-X509-USER`，并依据 KDC 响应返回的规范化 `cname` 构造后续 Referral 请求。旧式 `PA-FOR-USER` 只在兼容路径需要时使用。不要把普通 Kerberos Referral TGT 流程与 S4U 的用户身份断言混为一谈。参见 [MS-SFU：Sending the S4USelf KRB_TGT_REQ](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/36a72c74-7995-4cba-a2d2-6c9471a2a6af)。

S4U2Self 不验证用户提交的第一跳凭据。它验证的是请求由持有服务 TGT 的前端主体发起，并允许该主体声明要代表的用户。前端应用必须在发起 S4U2Self 前完成可信的用户身份验证；前端服务被攻陷或身份验证逻辑被绕过时，攻击者即可滥用该服务的 S4U 权限。

KDC 返回的 S4U2Self 服务票据面向前端服务自身，但票据中的 `cname`、`crealm` 和 PAC 对应被代表的用户。该票据是 Kerberos 凭据，不是 Windows 访问令牌，也不会创建本机登录会话。应用需要本机用户令牌时，应通过 LSA S4U 登录路径创建，例如调用 `LsaLogonUser` 并使用 `KERB_S4U_LOGON`；访问后端服务时，则将该票据作为符合委派策略的 S4U2Proxy 证据票据。参见 [Microsoft：LsaLogonUser](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsalogonuser) 和 [KERB_S4U_LOGON](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ns-ntsecapi-kerb_s4u_logon)。

###### S4U2Proxy：取得代表用户、面向后端服务的票据

S4U2Proxy 允许前端服务代表用户向 KDC 请求另一项服务的服务票据。请求仍然由前端服务使用自己的 TGT 发起，但还必须携带代表用户、面向前端自身的证据票据。

典型请求包含：

- `additional-tickets`：前端取得的用户证据票据。
- `CNAME-IN-ADDL-TKT`：KDC Options 中的标志，表示目标服务票据的客户端身份应从附加票据中取得。
- `sname` 和领域信息：要访问的后端服务 SPN 及其 Realm。
- 在使用 RBCD 时，`PA-PAC-OPTIONS` 中还应包含资源型约束委派标志（Resource-Based Constrained Delegation，bit 3）。

KDC 不会仅因为前端提交了证据票据就签发后端票据。它还要检查前端服务主体、证据票据、目标 SPN、委派策略、用户是否允许被委派，以及跨领域信任路径是否满足要求。

请求成功时，KDC 返回一张面向后端服务的服务票据。票据中的客户端身份仍然是被代表的用户，而不是前端服务账户；票据中的授权数据来自相应证据票据，并可包含 S4U 委派信息。前端随后将该服务票据放入 AP-REQ，向后端服务发起 Kerberos 身份验证。后端看到的是用户身份，并根据自身数据库角色、文件 ACL 或应用授权规则决定是否允许操作。

如果客户端在第一跳已经通过 Kerberos 身份验证，并向前端提供了适用于委派的可转发服务票据，前端可以直接将该票据作为 S4U2Proxy 的证据票据，不一定要先执行 S4U2Self。S4U2Self 主要用于前端需要自行取得用户授权数据或把非 Kerberos 第一跳身份转换为 Kerberos 票据的场景。

![S4U2Self 与 S4U2Proxy 的消息关系](./image/diagrams/kerberos-s4u-delegation.svg)

*图 10-8A. S4U2Self 取得用户证据票据，S4U2Proxy 再根据 KCD 或 RBCD 策略请求后端服务票据。*

###### FORWARDABLE 标志与 RBCD 的例外

理解 S4U2Proxy 时，不能只记住“证据票据必须可转发”，还要区分传统 KCD 和 RBCD 的处理规则。

传统 KCD 的 S4U2Proxy 要求证据票据带有 `FORWARDABLE` 标志。前端通过 S4U2Self 取得传统 KCD 证据票据时，必须在前端服务账户上启用“信任此用户进行委派”（Trusted to Authenticate for Delegation）。该设置对应 `userAccountControl` 的 `TRUSTED_TO_AUTH_FOR_DELEGATION` 标志，控制 KDC 是否为该服务签发带有 `FORWARDABLE` 标志的 S4U2Self 票据。

RBCD 的客户端协议允许使用**由 S4U2Self 生成且不带 `FORWARDABLE` 标志的证据票据**，前提是用户未设置禁止委派标志。MS-SFU 通过 PAC 的 `KERB_VALIDATION_INFO.UserAccountControl` 检查 `USER_NOT_DELEGATED` 位。KDC 端的 `NonForwardableDelegation` 强制检查会进一步限制这一请求：强制检查启用时，KDC 拒绝非可转发证据票据；强制检查禁用时，符合用户限制和 RBCD 资源端授权条件的请求可以继续处理。

客户端使用非可转发 S4U2Self 证据票据发起 S4U2Proxy 时，应将请求发送到支持 Windows Server 2012 域行为（`DS_BEHAVIOR_WIN2012`）的 KDC。该能力标志只表示 KDC 支持 RBCD 协议，不表示关闭了安全强制检查；`NonForwardableDelegation` 启用时，KDC 仍拒绝非可转发证据票据。

RBCD 的资源端授权不依赖前端账户的 `TRUSTED_TO_AUTH_FOR_DELEGATION` 标志。KDC 根据 `PA-PAC-OPTIONS` 中的 RBCD 标志进入资源端授权路径，再检查目标服务账户的 `ServicesAllowedToReceiveForwardedTicketsFrom` 安全描述符（AD 属性 `msDS-AllowedToActOnBehalfOfOtherIdentity`），确认其中是否允许前端服务主体。`NonForwardableDelegation` 强制检查启用时，KDC 拒绝非 `FORWARDABLE` 证据票据；此时使用 S4U2Self 进行协议转换，必须取得可转发证据票据，`TRUSTED_TO_AUTH_FOR_DELEGATION` 控制 KDC 是否为服务签发此类票据。该 UAC 标志不替代资源端 RBCD ACL，也不能覆盖用户的禁止委派限制。参见 [MS-SFU：Using ServicesAllowedToSendForwardedTicketsTo](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/6d76bf10-3c48-4e14-9992-df1bd456455e) 和 [MS-SFU：Using ServicesAllowedToReceiveForwardedTicketsFrom](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/dd1b47f9-580c-4c4e-8f34-4485b9728331)。

用户启用“账户敏感，无法被委派”（Account is sensitive and cannot be delegated）或属于 Protected Users 时，KDC 必须按禁止委派规则处理该用户。CVE-2020-16996 修复前的旧版 KDC，以及未启用 `NonForwardableDelegation` 强制检查的 KDC，曾允许非可转发 S4U2Self 票据进入 RBCD 路径，造成 Protected Users 保护被绕过。部署 RBCD 前，必须将所有相关 DC 更新到包含 CVE-2020-16996 修复的版本，并确认 `NonForwardableDelegation` 强制模式已启用。

**KDC 端的 `NonForwardableDelegation` 强制检查（CVE-2020-16996）**

Windows Server 2012 及以后版本的 KDC 在安装相应安全更新后支持 `NonForwardableDelegation` 强制检查。启用后，KDC 拒绝将不带 `FORWARDABLE` 标志的 Kerberos 服务票据继续用于委派；对非可转发证据票据，KDC 按 MS-SFU 返回 `KRB-ERR-BADOPTION`，并带有 `STATUS_ACCOUNT_RESTRICTION`。该检查关闭旧式 RBCD 非可转发证据票据例外，保护 Protected Users 等禁止委派账户。

Protected Users 是 Windows Server 2012 R2 引入的域全局安全组（RID 525）。客户端保护从 Windows 8.1 和 Windows Server 2012 R2 开始支持，主要限制可重用凭据的缓存；域控制器侧的 NTLM 拒绝、Kerberos 预身份验证禁用 DES/RC4、禁止委派及 TGT 四小时不可续订限制，则要求账户所在域达到 Windows Server 2012 R2 域功能级别。服务账户和计算机账户不应加入此组。

认证策略（Authentication Policy）及认证策略孤岛（Authentication Policy Silo）同样引入于 Windows Server 2012 R2，可对用户、计算机及托管服务账户施加可配置的认证约束。策略在 Kerberos AS 或 TGS 交换中实施，孤岛用于组织账户并关联策略；审核模式记录潜在违规而不实施对应拒绝，强制模式才实施限制。内置域 Administrator（RID 500）不受认证策略限制，这一例外不能推广到所有 Domain Admins 成员。认证策略并不替代目标资源的 DACL 访问检查。

参考：[Protected Users](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group)、[Authentication Policies and Authentication Policy Silos](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/authentication-policies-and-authentication-policy-silos)、[How to Configure Protected Accounts](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/how-to-configure-protected-accounts)。

Microsoft 的部署要求如下：

1. 在所有承载 AD DS 域控制器角色的服务器上安装 2020 年 12 月 8 日或之后的更新，包括 RODC。
2. 在所有相关 DC 上一致启用强制模式。2021 年 3 月 9 日及之后的更新进入强制阶段；除非注册表值显式设为 `1`（禁用），否则 DC 处于强制模式。
3. 注册表位置为 `HKLM\\System\\CurrentControlSet\\Services\\Kdc`，值名 `NonForwardableDelegation`，类型 `REG_DWORD`：`0` 表示启用强制模式，`1` 表示禁用强制模式。安装更新本身不会创建该值；需要结合目标系统的更新阶段和实际注册表配置判断。
4. 启用强制模式前，先更新所有 DC，并等待至少一天，使此前签发的 S4U2Self 服务票据过期。林和域内的 DC 必须完成统一更新，避免不同 KDC 的委派处理规则不一致。
5. Windows Server 2008 SP2 和 Windows Server 2008 R2 SP1 的部署方式另有兼容说明，应按 KB4577252 对应版本部分处理，不能直接套用 Server 2012 及以后版本的默认行为。

参见 [Microsoft KB4577252：管理 CVE-2020-16996 的 RBCD / Protected Users 保护部署](https://support.microsoft.com/en-us/servicing/os/windows-server/2020/12/kb4577252-managing-deployment-of-rbcd-protected-user-changes-for-cve-2020-16996) 和 [MS-SFU：Appendix A Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/a47e0084-d6c3-40ba-8c3c-f1eeb3d85ecf)。

###### 传统 KCD 与 RBCD 的区别

| 委派方式 | 策略配置位置 | KDC 的主要检查 | 协议转换与证据票据 |
| --- | --- | --- | --- |
| 无约束委派（Unconstrained Delegation） | 前端账户的委派控制设置 | 前端服务是否被允许接收和使用可转发的用户 TGT | 前端可将用户 TGT 用于访问其他网络服务，委派范围最宽 |
| 传统约束委派（KCD） | 前端账户的 `msDS-AllowedToDelegateTo` 属性 | 目标 SPN 是否位于前端允许委派的服务列表中 | S4U2Proxy 要求可转发证据票据；S4U2Self 协议转换使用 `TRUSTED_TO_AUTH_FOR_DELEGATION` |
| 基于资源的约束委派（RBCD） | 后端资源账户的 `msDS-AllowedToActOnBehalfOfOtherIdentity` 安全描述符 | 资源端安全描述符是否允许前端服务主体 | 资源端授权不要求前端 UAC 标志；KDC 的 `NonForwardableDelegation` 强制检查仍决定是否接受非可转发证据票据 |

传统 KCD 将允许委派的目标 SPN 存储在前端服务账户的 `msDS-AllowedToDelegateTo` 属性中。该模式的 KDC 检查以同域前端账户和目标服务 SPN 为基础。

RBCD 则把委派决策移到后端资源账户。后端资源所有者可以在自己的资源账户上配置 `msDS-AllowedToActOnBehalfOfOtherIdentity` 安全描述符，明确允许哪些前端服务主体代表用户访问该资源。KDC 会根据前端服务的安全上下文执行访问检查，而不是只检查前端账户中的目标 SPN 列表。RBCD 支持适用信任关系下的跨域服务场景，但并不意味着可以绕过域间信任、名称路由或 SID 过滤要求。

**RBCD 的配置示例**

假设 Web 前端运行在 `COHO-CHI-WEB01`，后端 SQL 服务以域用户账户 `svc.DB01Service` 运行，后端 SPN 为 `MSSQLSvc/DB01.cohovines.com:1433`。RBCD 应配置在拥有该后端 SPN 的资源账户上，而不是配置在前端账户上：

~~~powershell
Set-ADUser -Identity "svc.DB01Service" `
    -PrincipalsAllowedToDelegateToAccount "COHO-CHI-WEB01$"
~~~

查看配置结果：

~~~powershell
Get-ADUser -Identity "svc.DB01Service" `
    -Properties PrincipalsAllowedToDelegateToAccount |
    Select-Object SamAccountName, PrincipalsAllowedToDelegateToAccount
~~~

后端服务使用 `Local System` 或 `Network Service` 时，其网络身份是后端计算机账户，SPN 注册在该计算机账户上。此时使用 `Set-ADComputer` 配置资源端委派权限：

~~~powershell
Set-ADComputer -Identity "DB01" `
    -PrincipalsAllowedToDelegateToAccount "COHO-CHI-WEB01$"
~~~

`PrincipalsAllowedToDelegateToAccount` 是 Active Directory PowerShell 对资源端委派安全描述符的管理接口，对应目录属性 `msDS-AllowedToActOnBehalfOfOtherIdentity`。它不是一个普通的多值 SPN 列表。配置前应确认目标 SPN 实际注册在哪个账户上，并且操作者具有修改该资源账户安全描述符的权限。

###### PAC 中的身份断言与委派审计信息

RBCD 的协议转换能力比传统 KCD 更灵活，因此资源所有者还需要知道用户身份是如何被证明或断言的。Windows 在相关 PAC 场景中使用两个特殊 SID 表达身份来源：

| SID | 名称 | 含义 |
| --- | --- | --- |
| `S-1-18-1` | `AUTHENTICATION_AUTHORITY_ASSERTED_IDENTITY` | 用户身份由认证机构基于用户凭据证明进行断言 |
| `S-1-18-2` | `SERVICE_ASSERTED_IDENTITY` | 用户身份由服务主体代表用户进行断言 |

在 S4U2Self 生成的用户服务票据中，KDC **不得**在 `ExtraSids` 中加入 `AUTHENTICATION_AUTHORITY_ASSERTED_IDENTITY`（`S-1-18-1`），并且**应当**加入 `SERVICE_ASSERTED_IDENTITY`（`S-1-18-2`）。这表示用户身份由服务主体提出，而不是用户直接向 KDC 证明了自己的凭据。资源所有者可以通过 ACL 或应用授权策略检查这些 SID，决定是否接受服务断言的身份。

PAC 还可以包含 `S4U_DELEGATION_INFO` 结构，用于记录委派路径。它包含：

- `S4U2proxyTarget`：本次 S4U2Proxy 所指向的目标服务主体。
- `S4UTransitedServices`：本次客户端身份在委派过程中经过的服务列表。

当请求经过多个服务时，这些信息有助于后端审计委派路径，也可以帮助服务判断当前票据是否由其他服务代表客户端取得。它们是 PAC 中的委派信息，不应被误认为用户的普通组成员关系。

###### 委派的安全边界

S4U2Self 和 S4U2Proxy 不是普通的服务登录功能。允许某个服务调用 S4U2Proxy，意味着该服务在 KDC 策略允许的范围内能够代表用户访问其他服务。Microsoft 的协议安全说明指出，允许调用 S4U2Proxy 的服务应当受到接近 KDC 级别的保护，并且只应授予行为经过充分验证、确实需要委派的服务。

实际部署时，应当遵守以下原则：

- **先验证用户，再请求 S4U2Self**：表单登录、证书登录或其他第一跳身份验证必须有可靠的验证过程。不得仅凭客户端提交的用户名就构造可信用户上下文。
- **优先使用约束委派**：尽量采用传统 KCD 或 RBCD，避免无约束委派。只允许访问确实需要的后端服务，不要把委派范围扩大到整个域。
- **保护前端服务身份**：服务账户、计算机账户、gMSA、其密码检索权限以及服务主机本身都属于高价值安全边界。
- **保留用户禁止委派策略**：不要通过更改服务端配置来绕过用户的敏感账户标志或 Protected Users 限制。
- **审查资源端 ACL**：RBCD 的配置权掌握在后端资源所有者手中。能够修改资源账户安全描述符的主体，可以为其他前端服务授予代表用户访问该资源的能力。
- **检查委派链**：结合 PAC 中的 `S4U_DELEGATION_INFO`、前端服务日志、KDC 事件和后端访问日志审计实际的委派路径。

S4U 委派对客户端透明。客户端不会把 TGT 交给前端，也不会直接发起 S4U2Self 或 S4U2Proxy；前端服务使用自身 TGT 与 KDC 完成这些交换。委派是否成功由前端服务配置、KDC 策略、用户委派限制和资源端授权共同决定，不能从客户端是否发出委派请求推断。

参考：[MS-SFU：Service for User Protocol Specification（2026-12-08 发布版本 26.0）](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/)、[S4U Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/36d103d2-61a6-42d5-a725-74de3205cdaf)、[S4U2Self](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/02636893-7a1f-4357-af9a-b672e3e3de13)、[S4U2Proxy](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/bde93b0e-f3c9-4ddf-9f44-e1453be7af5a)、[S4U2Proxy 请求与非可转发票据](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/ddb2cafd-1f01-4834-b52a-d4a5b34cd960)、[KDC 的传统 KCD 检查](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/6d76bf10-3c48-4e14-9992-df1bd456455e)、[资源端 RBCD 安全描述符检查](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/dd1b47f9-580c-4c4e-8f34-4485b9728331)、[PA-FOR-USER](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/aceb70de-40f0-4409-87fa-df00ca145f5a)、[PA-S4U-X509-USER](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/cd9d5ca7-ce20-4693-872b-2f5dd41cbff6)、[MS-WINPROTLP：2026 年 S4U 请求行为更新](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-winprotlp/e168a474-7de2-421c-b460-91adf87692a3)、[MS-SFU：Service Receives S4U2Self KRB_TGS_REP](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/e0bd7475-d420-466b-9e6d-a8321297fc96)、[S4U_DELEGATION_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/fce87259-b958-4617-9758-c4cd5ed47e5a)、[Kerberos Constrained Delegation Overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-constrained-delegation-overview)、[LsaLogonUser](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsalogonuser)、[KERB_S4U_LOGON](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ns-ntsecapi-kerb_s4u_logon)、[KB4577252：CVE-2020-16996 RBCD / Protected Users 强制部署](https://support.microsoft.com/en-us/servicing/os/windows-server/2020/12/kb4577252-managing-deployment-of-rbcd-protected-user-changes-for-cve-2020-16996)。

##### 补充原理：双跳问题与后端身份

以 Alice 通过 Web 应用查看数据库中的个人记录为例。客户端到 Web 是第一跳，Web 到 SQL Server 是第二跳。第一次身份验证建立的安全上下文只能直接用于该服务的处理，并不意味着前端获得了用户的长期密钥或面向任意服务的有效网络凭据。

![受信任子系统与用户身份委派的比较](./image/diagrams/kerberos-backend-identity.svg)

*补充示意图：两种模型采用相同的应用拓扑，但 SQL Server 所见的身份以及用户级授权的实施位置不同。图中两条路径表示不同设计选择，并非一次请求连续经过的两个阶段。*

| 概念 | 所解决的问题 |
| --- | --- |
| 第一跳身份验证 | Web 如何确认当前请求属于哪位用户 |
| 本地模拟（Impersonation） | Web 所在系统能否使用相应安全上下文执行本地操作 |
| 第二跳身份验证 | Web 如何向 SQL Server 证明其网络请求所代表的身份 |
| 委派（Delegation） | 在规定信任和策略范围内，前端能否代表用户取得后端身份验证凭据 |
| 后端授权 | SQL Server 允许该已完成身份验证的用户身份执行哪些操作 |

在受信任子系统模型中，应用以自己的数据库账户连接，负责将每位用户的业务授权约束落实到查询与修改操作中。在委派模型中，数据库能够识别用户身份，但仍必须验证其数据库角色、对象权限和其他业务限制。两种模型都需要前端妥善验证用户，并不能仅凭身份验证方式保证业务数据安全。

“约束”指对代表用户访问其他服务的信任范围加以限制，不等于数据库授权。它也不意味着前端将用户第一次登录时的密码传给数据库。理解传统 KCD 与 RBCD 时，应先区分前端身份、被代表的用户、后端服务身份以及制定委派策略的主体。

参考：[Kerberos constrained delegation overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-constrained-delegation-overview)、[MS-SFU](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/8ee85a47-7526-4184-a7c5-25a5e4155d7d)。

### 10.2 身份验证机制保证

身份验证机制保证（Authentication Mechanism Assurance，AMA）将证书身份验证所采用的颁发策略映射为 Active Directory 授权数据。该功能从 Windows Server 2008 R2 域功能级别开始受支持。管理员将证书颁发策略（Certificate Issuance Policy）的对象标识符（Object Identifier，OID）映射到 Active Directory 通用安全组。用户通过包含该策略 OID 的证书完成受支持的 Kerberos 证书登录后，KDC 将关联组 SID 加入本次登录的 PAC。

AMA 不修改用户的永久组成员关系。它让资源根据本次 Kerberos 登录使用的证书策略区分用户身份验证保证级别。例如，组织可以要求管理资源只接受使用指定身份核验流程签发的智能卡证书登录。资源通过 PAC 中的 AMA 组 SID 执行授权检查。

#### 工作机制

AMA 映射的是证书 `Certificate Policies` 扩展中的**颁发策略 OID**，不是证书模板 OID。证书模板配置颁发策略，CA 签发证书时将相应 OID 写入 `Certificate Policies` 扩展。KDC 只在受支持的 Kerberos 证书身份验证（PKINIT）过程中读取该 OID 并执行 AMA 映射。普通 TLS 客户端证书身份验证不会触发 Kerberos AMA。

1. **CA 配置颁发策略**：企业 CA 定义证书颁发策略，并在相应证书模板中配置该策略。CA 的注册、审批和模板权限决定了谁能够取得包含该策略的证书。
2. **用户使用证书登录**：用户通过智能卡或其他受支持的证书凭据执行 Kerberos 公钥初始身份验证（Public Key Cryptography for Initial Authentication，PKINIT）。客户端向 KDC 提交证书及协议要求的证明数据。
3. **KDC 验证证书并读取策略**：KDC 完成证书链、用途、账户映射等必要检查，然后读取证书 `Certificate Policies` 扩展中的颁发策略 OID。
4. **KDC 查询目录映射**：KDC 在林的 Configuration 命名上下文中查找相应的 `msPKI-Enterprise-Oid` 对象，并读取其 `msDS-OIDToGroupLink` 属性。该属性指向一个通用安全组（Universal Security Group）。
5. **组 SID 进入 PAC**：如果证书中的颁发策略 OID 与目录映射匹配，KDC 会将关联组的 SID 纳入本次 Kerberos 登录的特权属性证书（Privilege Attribute Certificate，PAC）。随后，Windows 根据 PAC 等授权数据建立相应的安全上下文和访问令牌。
6. **资源执行访问检查**：文件服务器、应用程序或其他资源可以在 ACL 或应用授权规则中引用该组 SID，从而允许或拒绝本次登录会话访问资源。

![AMA 证书颁发策略 OID 到 PAC 组 SID 的映射](./image/diagrams/kerberos-ama-policy-group.svg)

*图 10-11. 证书颁发策略 OID 经由 Active Directory 映射后进入 Kerberos PAC。*

#### 部署要求与安全边界

- 映射目标必须是**空的通用安全组（Universal Security Group）**，并且必须启用安全属性。AMA 辅助脚本会检查组作用域、组类型和成员列表；映射组不得包含普通用户或计算机成员。
- AMA 不会把用户写入该组的 `member` 属性，也不会因此永久改变用户对象的 `memberOf`。关联组 SID 是在符合条件的证书登录上下文中动态加入 PAC 的。
- Windows Server 2012 域控制器还可以在支持声明（Claims）的场景中将颁发策略映射为声明。传统的通用安全组 SID 映射与基于声明的处理方式应当区分，不能把二者视为同一种 PAC 字段。
- AMA 不验证 CA 的身份核验流程是否严格。高保证身份来自证书模板、注册审批、身份核验、CA 私钥和证书生命周期管理。低权限主体能够申请高保证策略证书，或修改 OID 映射对象时，就能取得不应授予的授权 SID。
- AMA 不强制本机交互式登录使用智能卡。AMA 组 SID 标识本次证书身份验证上下文，供网络资源授权使用；它不会阻止用户使用密码登录本机，也不会在锁定或解锁时重建现有交互式登录访问令牌。本机交互式登录需要智能卡时，应另行配置 `Interactive logon: Require smart card` 策略，并要求用户注销后重新登录。参见 [Microsoft KB3101129：Description of AMA usage in interactive logon scenarios](https://support.microsoft.com/en-us/topic/description-of-authentication-mechanism-assurance-usage-in-interactive-logon-scenarios-in-windows-3101129)。
- 应保护证书模板的注册权限、颁发策略 OID 对象及其 `msDS-OIDToGroupLink` 属性，并定期审计映射组的权限。AMA 是身份验证上下文到授权条件的桥梁，不是独立的多因素身份验证机制。

Microsoft 提供 `get-IssuancePolicy.ps1` 和 `set-IssuancePolicyToGroupLink.ps1` 两个 PowerShell 辅助脚本，用于枚举颁发策略并建立 OID 到通用安全组的映射。将官方文档附录中的脚本保存到具备 AD CS/AD DS 管理权限的管理主机，先检查林中的颁发策略：

~~~powershell
.\get-IssuancePolicy.ps1 -LinkedToGroup:All
.\get-IssuancePolicy.ps1 -LinkedToGroup:No
~~~

确认目标颁发策略的名称或显示名称唯一，并确认该策略用于 Kerberos 证书登录后，建立映射：

~~~powershell
.\set-IssuancePolicyToGroupLink.ps1 `
    -IssuancePolicyName "High Assurance" `
    -groupOU "OU_FOR_IPol_linked_groups" `
    -groupName "HighAssuranceGroup"
~~~

脚本根据 `-groupOU` 创建映射 OU 和空的通用安全组，再将颁发策略 OID 对象的 `msDS-OIDToGroupLink` 指向该组。脚本拒绝将颁发策略链接到非空组；策略已链接到其他组时，会要求管理员确认替换。配置后，重新枚举映射并验证目标策略只关联预期组；同时确认组的 `GroupScope` 为 `Universal`、`GroupCategory` 为 `Security`，成员列表为空。AMA 组 SID 由 KDC 在符合条件的证书登录中动态加入 PAC，不通过目录 `member` 链接授予永久成员资格。证书模板注册权限、自动注册权限、颁发策略 OID 对象和 `msDS-OIDToGroupLink` 的写入权限必须受到保护；通过实际 PKINIT 登录验证 PAC 和访问令牌中的组 SID。证书模板和 CA 审批流程决定高保证策略证书的签发范围。

参考：[Microsoft Learn：Additional mitigations — How a certificate issuance policy can be used for access control](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/additional-mitigations)、[Authentication Mechanism Assurance for AD DS in Windows Server 2008 R2 Step-by-Step Guide](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/dd378897%28v%3Dws.10%29)、[msDS-OIDToGroupLink schema](https://learn.microsoft.com/en-us/windows/win32/adschema/a-msds-oidtogrouplink)、[msPKI-Enterprise-Oid schema](https://learn.microsoft.com/en-us/windows/win32/adschema/c-mspki-enterprise-oid)。

### 10.3 托管服务账户

服务账户用于运行 Windows 服务、IIS 应用程序池、计划任务和其他后台组件。将多个应用绑定到同一服务账户、重复使用密码或设置永不过期密码，会扩大凭据泄露后的影响范围。服务账户密码还经常被人工保存和分发，离职人员掌握的凭据也会成为持续访问风险。

托管服务账户（Managed Service Account，MSA）将密码生成、保存和轮换交给 Active Directory，减少人工管理长期服务凭据的工作。Windows 提供三种主要类型：

| 类型 | 适用主机 | 凭据管理方式 |
| --- | --- | --- |
| 独立托管服务账户（Standalone Managed Service Account，sMSA） | 一台已加入域的计算机 | 默认由系统生成并管理密码；创建时也可指定密码 |
| 组托管服务账户（Group Managed Service Account，gMSA） | 多台获授权的域成员计算机 | 域控制器管理密码，获授权主机自动检索 |
| 委派托管服务账户（Delegated Managed Service Account，dMSA） | 与指定机器身份关联的服务主机 | Windows Server 2025 引入；身份验证与机器身份绑定 |

sMSA 默认由 Windows 生成和管理密码。`New-ADServiceAccount` 也支持在创建时通过 `-AccountPassword` 指定密码；安装 sMSA 的主机可以使用 `Reset-ADServiceAccountPassword` 重置该密码。该 cmdlet 只适用于 sMSA，不适用于 gMSA。gMSA 密码由域控制器生成和管理，再由获授权主机检索；管理员不直接设置或重置 gMSA 密码。参见 [Microsoft：Service Accounts in Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts)。

原书第五版（2013 年）将 MSA/gMSA 的默认密码轮换周期写为 90 天。Windows Server 2012 gMSA 文档和当前 Microsoft Learn 均将默认值列为 30 天。本章采用 30 天作为 gMSA 默认轮换周期；创建账户时通过 `ManagedPasswordIntervalInDays` 指定的值优先。参见 [Microsoft：Getting Started with Group Managed Service Accounts（Windows Server 2012）](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-R2-and-2012/jj128431%28v%3Dws.11%29) 和 [Microsoft：Service Accounts in Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts)。

sMSA 随 Windows Server 2008 R2 引入，适合只在一台服务器上运行的服务。Windows Server 2012 引入的 gMSA 扩展了这一模型，使同一服务身份可以供多台获授权主机使用，因此适用于负载均衡或服务器场。dMSA 则是 Windows Server 2025 引入的另一种身份模型，不能简单视为 gMSA 的新版本；具体机制和迁移限制见本节后文。

Windows Failover Cluster 的集群服务账户不支持 gMSA。运行在集群节点上的独立 Windows 服务、IIS 应用程序池和计划任务属于不同的服务身份场景；这些组件可在各自服务类型支持 MSA 的前提下使用 gMSA 或 sMSA。

#### 准备组托管服务账户

gMSA 本身不要求域或林功能级别至少为 Windows Server 2012；目录架构必须支持 gMSA 对象及相关属性，并具备可用的 KDS 根密钥。Microsoft 当前部署指南建议将域和林功能级别设为 Windows Server 2012 或更高，以支持所有设备上的相关功能，但这不是 gMSA 基础机制的强制功能级别门槛。参见 [Windows Server 2012 gMSA Overview](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-R2-and-2012/hh831782%28v%3Dws.11%29)、[Windows 容器 gMSA 部署要求](https://learn.microsoft.com/virtualization/windowscontainers/manage-containers/manage-serviceaccounts) 和 [当前 gMSA 管理指南](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts)。运行 gMSA 的客户端或服务主机需要 Windows 8、Windows Server 2012 或更高版本。域中还必须至少有一台运行 Windows Server 2012 或更高版本的域控制器，以提供 KDS 密码管理功能；gMSA 可以向域内其他域控制器完成身份验证，Windows Server 2012 或更高版本的域控制器主要负责密码生成与分发。管理 gMSA 的 PowerShell 命令属于 Active Directory 模块；如果从非域控制器管理，可以安装相应的远程服务器管理工具（Remote Server Administration Tools，RSAT）。

gMSA 密码由密钥分发服务（Key Distribution Service，KDS）根据林级 KDS 根密钥和账户信息派生。KDS 根密钥存储在林的 Configuration 命名上下文中；每个林使用一套根密钥，不按域或 gMSA 分别创建。域控制器取得该根密钥后，才能为 gMSA 生成托管密码。

首先使用以下命令检查林中是否已有 KDS 根密钥：

~~~powershell
Get-KdsRootKey
~~~

如果尚未创建，则在域控制器上运行：

~~~powershell
Add-KdsRootKey -EffectiveImmediately
~~~

省略 `-EffectiveImmediately` 和 `-EffectiveTime` 时，`Add-KdsRootKey` 将根密钥的生效时间设为 10 天后，以留出目录复制时间。使用 `-EffectiveImmediately` 时，创建该根密钥的 DC 可以立即使用；林内其他 DC 必须先复制到该根密钥，才能生成 gMSA 密码。多 DC 生产林应等待至少 10 小时，并确认目录复制已收敛后再创建 gMSA。KDS Operational 日志中的事件 ID 4004 用于确认根密钥已准备就绪。

单 DC 实验环境可以使用以下命令，将 KDS 根密钥的生效时间设为当前时间之前 10 小时：

~~~powershell
Add-KdsRootKey -EffectiveTime ((Get-Date).AddHours(-10))
~~~

该命令只适用于没有其他 DC 需要复制根密钥的实验环境。多 DC 生产林必须等待根密钥复制到所有相关 DC，并确认复制收敛后再部署 gMSA。

KDS 根密钥不作为常规故障排除对象删除或重建。根密钥会被 DC 缓存；重新创建根密钥后，应按照 Microsoft 恢复流程在所有 DC 上重启 KDC 服务，清除旧密钥缓存。

2026 年 4 月 Windows Server 2022 及更高版本累积更新改变了 DC 内部排序 KDS 根密钥的方式。受影响环境同时满足以下条件：林中存在多把 KDS 根密钥；这些根密钥按不同有效时间创建；DC 混合运行 Windows Server 2022 及更高版本与 Windows Server 2019 及更早版本，或 DC 的 2026 年 4 月累积更新状态不一致。该组合会使 DC 按不同顺序选择根密钥，导致 gMSA 密码轮换后身份验证失败。只有一把 KDS 根密钥，或所有 DC 均运行 Windows Server 2022 及更高版本的林，不属于 Microsoft 列出的受影响范围。排查时检查根密钥数量、创建命令、创建时间、有效时间、DC 操作系统版本和更新状态。受影响环境的缓解方法是在一台 DC 上额外运行一次不带参数的 `Add-KdsRootKey`，创建第三把根密钥并保留现有根密钥。该操作只用于符合受影响条件的林。参见 [Microsoft：Troubleshoot gMSA authentication failures with multiple KDS root keys](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/gmsa-auth-failures-multiple-keys)。

![gMSA KDS 根密钥与托管密码生命周期](./image/diagrams/gmsa-password-lifecycle.svg)

*图 10-12. KDS 根密钥、gMSA 对象、主机授权和托管密码轮换之间的关系。*

#### 创建与配置 gMSA

创建 gMSA 前，应先规划服务身份、SPN 和允许使用该账户的主机。下面的示例假设：

- Web 服务以 `HTTP/www.cohovines.com` 作为客户端访问时使用的 SPN。
- `GG-gMSA-CohoWeb-Hosts` 是一个安全组，其中只包含允许运行该 Web 服务的计算机账户。
- `svc.cohowebsite.cohovines.com` 是 gMSA 对象自身使用的 DNS 主机名，与 Web 应用对外使用的 `www.cohovines.com` 不同。

创建 gMSA：

~~~powershell
New-ADServiceAccount `
    -Name "svc.cohowebsite" `
    -DNSHostName "svc.cohowebsite.cohovines.com" `
    -ServicePrincipalNames "HTTP/www.cohovines.com" `
    -KerberosEncryptionType AES128,AES256 `
    -ManagedPasswordIntervalInDays 30 `
    -PrincipalsAllowedToRetrieveManagedPassword "GG-gMSA-CohoWeb-Hosts"
~~~

这里的参数分别表示：

- **Name**：Active Directory 对象名称。
- **DNSHostName**：gMSA 对象自身的 DNS 主机名。它不是客户端访问 Web 应用时使用的 SPN。
- **ServicePrincipalNames**：注册到 gMSA 的 SPN。客户端请求 `HTTP/www.cohovines.com` 服务票据时，KDC 根据该 SPN 定位到 gMSA。
- **KerberosEncryptionType**：设置账户声明支持的 Kerberos 加密类型。本例选择 AES128 和 AES256。该属性是加密能力标志，不等于实际密钥；客户端、服务端和域控制器仍须支持相应加密类型。
- **ManagedPasswordIntervalInDays**：指定托管密码的轮换周期。本例设为 30 天，也是默认值。该参数只能在创建账户时设置，创建后不能直接修改；若要改变轮换周期，需要创建新的 gMSA。
- **PrincipalsAllowedToRetrieveManagedPassword**：设置允许使用该 gMSA 的主机授权策略，对应目录中的 `msDS-GroupMSAMembership` 属性。应指定包含获授权计算机账户的安全组；该属性控制主机检索托管密码的资格，不是服务访问资源的 ACL。只有获授权的主机才能取得托管密码并以该服务身份运行。

`msDS-GroupMSAMembership` 是单值 NT 安全描述符属性，不是 LDAP `member` 多值链接。目录访问检查依据该安全描述符判断请求主机是否有权检索托管密码。PowerShell 的 `PrincipalsAllowedToRetrieveManagedPassword` 参数用于管理该授权描述符；指定安全组时，组成员资格仍由安全组的 `member` 属性维护，直接指定计算机账户时，授权 ACE 则针对该计算机主体。参见 [MS-ADA2：msDS-GroupMSAMembership](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/c651f64d-5e92-4d12-9011-e6811ed306aa)。

gMSA 名称在林范围内必须唯一。若显式指定 `SamAccountName`，托管服务账户的 SAM 登录名称以美元符号（`$`）结尾；当指定值未包含 `$` 时，cmdlet 会在需要时自动追加。

将计算机账户加入允许使用 gMSA 的安全组后，应等待 AD 复制完成，并让目标主机刷新其计算机账户的 Kerberos 票据。之后在每台获授权的主机上安装并验证 gMSA：

~~~powershell
Install-ADServiceAccount -Identity "svc.cohowebsite"
Test-ADServiceAccount -Identity "svc.cohowebsite"
~~~

`Test-ADServiceAccount` 返回 `True`，表示当前主机具备使用该 gMSA 的条件。若返回 `False`，应检查 KDS 根密钥是否可用、计算机账户是否属于授权组、目录复制是否完成，以及主机和域控制器是否支持所需的 Kerberos 加密类型。

#### 在服务、IIS 和计划任务中使用 gMSA

gMSA 可用于 Windows 服务、IIS 应用程序池和计划任务。安装向导未提供 gMSA 选项时，先按应用要求完成安装，再通过 Windows 服务管理器或应用管理界面更换运行身份。应用安装程序若将服务账户 SID 或用户名写入本地配置，切换账户后必须同步更新这些配置，否则服务会因身份不匹配而启动失败。因此，切换前应检查应用对服务账户身份的依赖，并在测试环境中验证。

安装成功后，可以将 Windows 服务的登录身份设置为 `COHOVINES\svc.cohowebsite$`，并将密码字段留空。IIS 应用程序池也可以使用同样的账户格式。系统会按 gMSA 机制获取和维护托管密码，管理员不需要在服务配置中保存一份人工设置的静态密码。

![IIS 应用程序池凭据配置](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663444.png.webp)

图 10-13. IIS 应用程序池凭据配置

Microsoft 当前文档将 Task Scheduler 列为支持 gMSA 的服务类型。任务计划程序图形界面的服务账户选择和保存行为因 Windows 版本而异；无法通过图形界面正确配置托管账户时，使用 PowerShell 配置任务主体：

~~~powershell
$taskAction = New-ScheduledTaskAction -Execute "C:\Scripts\ScheduledBatch.bat"
$taskSchedule = New-ScheduledTaskTrigger -Daily -At 3AM
$taskIdentity = New-ScheduledTaskPrincipal `
    -UserId 'COHOVINES\svc.BatchJob$' `
    -LogonType Password

Register-ScheduledTask -TaskName "Scheduled Batch" `
    -Action $taskAction `
    -Trigger $taskSchedule `
    -Principal $taskIdentity
~~~

此处的 `-LogonType Password` 是 Task Scheduler 主体的登录类型配置。在 gMSA 场景中，不应为账户设置或保存人工管理的静态密码；应由系统使用托管服务账户机制处理凭据。任务还需要目标主机授予“作为批处理作业登录”（Log on as a batch job，SeBatchLogonRight）登录权利。如果该登录权利由组策略管理，应在相应 GPO 中配置，而不是只修改某台服务器的本地策略。

Task Scheduler 支持使用 gMSA 运行计划任务。注册任务时，主体的 `LogonType` 必须与目标 Windows Server 版本的 Task Scheduler 实现兼容；本例使用 `Password` 登录类型，并且不为 gMSA 保存人工设置的静态密码。注册后应实际运行任务验证身份。若任务注册或运行失败，先确认 `Test-ADServiceAccount` 返回 `True`，并确认主机已获得“作为批处理作业登录”（Log on as a batch job）权限，再检查 Task Scheduler 的 Operational 日志。参见 [Microsoft：Manage Group Managed Service Accounts](https://learn.microsoft.com/en-us/windows-server/security/group-managed-service-accounts/getting-started-with-group-managed-service-accounts)。

相关 cmdlet 参考：[New-ScheduledTaskAction](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtaskaction?view=windowsserver2025-ps)、[New-ScheduledTaskTrigger](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtasktrigger?view=windowsserver2025-ps)、[New-ScheduledTaskPrincipal](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtaskprincipal?view=windowsserver2025-ps) 和 [Register-ScheduledTask](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/register-scheduledtask?view=windowsserver2025-ps)。

如果需要在本地服务器上授予“作为批处理作业登录”权利，可以打开本地安全策略编辑器（`secpol.msc`），依次进入“本地策略”→“用户权限分配”，如图 10-14 所示。若该登录权利由域 GPO 定义，则应在 GPO 中维护，避免本地设置被策略刷新覆盖。

![本地安全策略编辑器](./image/10.%20Authentication%20and%20Security%20Protocols/httpatomoreillycomsourceoreillyimages1663445.png.webp)

图 10-14. 本地安全策略编辑器

参考：[Microsoft：Getting Started with Group Managed Service Accounts](https://learn.microsoft.com/en-us/windows-server/security/group-managed-service-accounts/getting-started-with-group-managed-service-accounts)、[Manage group Managed Service Accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts)、[Create a Key Distribution Service (KDS) Root Key](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/create-the-key-distribution-services-kds-root-key)、[Add-KdsRootKey](https://learn.microsoft.com/en-us/powershell/module/kds/add-kdsrootkey?view=windowsserver2025-ps)、[New-ADServiceAccount](https://learn.microsoft.com/en-us/powershell/module/activedirectory/new-adserviceaccount?view=windowsserver2025-ps)。

#### Windows Server 2025：委派托管服务账户（dMSA）

委派托管服务账户（Delegated Managed Service Account，dMSA）是 Windows Server 2025 引入的托管服务账户类型。名称中的“委派”不表示它是 Kerberos 约束委派（KCD）或基于资源的约束委派（RBCD）；dMSA 解决的是服务身份与凭据管理问题。

**CVE-2025-53779（BadSuccessor）：dMSA 迁移链接的权限边界**

dMSA 随 Windows Server 2025 引入后，CVE-2025-53779 揭示了利用 dMSA 迁移链接实施权限提升的风险。Microsoft 于 2025 年 8 月 12 日发布修复。域或林中所有运行 Windows Server 2025 并承担域控制器角色的服务器都必须安装包含该修复的安全更新，例如 KB5063878；Azure Edition 热补丁环境按适用的 KB5064010 更新路径维护。

补丁不会替代目录权限管理。`msDS-GroupMSAMembership` 决定哪些计算机主体获准使用 dMSA；`msDS-ManagedAccountPrecededByLink` 与旧账户上的 `msDS-SupersededManagedAccountLink` 建立新旧服务账户的迁移关联；`msDS-SupersededServiceAccountState` 记录旧账户的替换状态。迁移链接和状态属性不直接授予主机检索 dMSA 秘密的权限，但对这些属性的不当写入会影响 KDC 对迁移关系的判断。应限制 dMSA 对象及相关 OU 的创建和写入权限，并审计 dMSA 创建、迁移链接及状态属性的变更。参见 [Microsoft Security Response Center：CVE-2025-53779](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-53779)、[KB5063878：Windows Server 2025 安全更新](https://support.microsoft.com/en-us/servicing/os/windows-server/2025/08/august-12-2025-kb5063878-os-build-26100-4946)、[KB5064010：Windows Server 2025 Hotpatch](https://support.microsoft.com/en-us/servicing/os/hotpatch/windows-server-2025/2025/august-12-2025-hotpatch-kb5064010-os-build-26100-4851) 和 [Microsoft：Schema updates in Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/schema-updates)。

gMSA 的托管密码由 KDS 管理，并允许多台获授权主机检索。dMSA 则将服务身份与指定的计算机身份关联：域控制器根据机器账户凭据派生随机化秘密，并在域控制器侧持有该秘密。该秘密会像 gMSA 一样按周期（epoch）更新，但不会以 gMSA 托管密码的方式提供给服务主机检索；dMSA 的 Kerberos 身份验证与指定设备身份绑定。dMSA 可作为独立账户创建，也可以用于替换传统用户服务账户。

| 比较项 | gMSA | dMSA |
| --- | --- | --- |
| 主要适用范围 | 多台获授权的域成员主机 | 与指定机器身份绑定的服务主机 |
| 凭据来源 | KDS 管理的托管密码 | 基于机器账户凭据派生的随机化秘密 |
| 主机身份约束 | 通过 `PrincipalsAllowedToRetrieveManagedPassword` 控制检索资格 | 身份验证与指定机器身份绑定 |
| 典型用途 | 服务场、负载均衡、多实例服务 | 单台服务器上的高安全服务身份 |
| 迁移关系 | 可从传统服务账户迁移为 gMSA | 可替换传统服务账户；不能直接从 sMSA 或 gMSA 迁移 |

**部署前提**

- 环境中必须至少有一台 Windows Server 2025 域控制器，并且客户端或服务主机能够发现并使用该域控制器。仅升级 AD 架构、但没有可发现的 Windows Server 2025 域控制器，并不足以启用 dMSA。
- 当前 Microsoft 部署指南注明，dMSA 的创建和迁移管理操作只能在运行 Windows Server 2025 的设备上执行。实际运行服务的所有客户端和服务器也必须属于 dMSA 支持的操作系统范围；Microsoft FAQ 明确指出，不能让同一服务账户的部分主机运行 Windows Server 2022、部分主机运行 Windows Server 2025 后直接完成迁移。`DelegatedMSAEnabled` 注册表值只启用相应系统支持的 dMSA 功能，不能把不受支持的旧版操作系统变成兼容主机。部署前应逐台确认操作系统版本和更新状态。
- 创建或迁移 dMSA 需要 Domain Admins、Enterprise Admins 或等效的目录权限。
- 创建 dMSA 前必须已有 KDS 根密钥。
- 跨林使用 dMSA 时，相关林之间需要建立双向林信任（Two-way Forest Trust）。
- 在混合域环境中，dMSA 还支持通过 **dMSA realms** 指定认证边界，使运行较旧版本域控制器的子域能够与 Windows Server 2025 域中的 dMSA 协同。例如，主域运行 Windows Server 2025、旧子域运行 Windows Server 2022 时，可以按 Microsoft 指南配置相应 Realm。该机制解决的是域/林之间的认证边界兼容问题，不会让不受支持的服务主机操作系统自动获得 dMSA 运行能力。相关组策略位于“计算机配置”→“管理模板”→“系统”→“Kerberos”→“Enable Delegated Managed Service Account logons”。参见 [Microsoft：dMSA realms](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview)。
- 使用 dMSA 的客户端或服务主机需要启用 dMSA 支持。Microsoft 当前部署指南使用以下注册表值：

~~~powershell
$path = "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Kerberos\Parameters"
New-Item -Path $path -Force | Out-Null
New-ItemProperty -Path $path -Name "DelegatedMSAEnabled" -Value 1 -PropertyType DWORD -Force
~~~

**RODC 环境中的 dMSA 主机授权与秘密缓存**

服务主机只能联系 RODC、无法联系可写 DC 时，dMSA 部署必须同时满足两项独立条件：RODC 的密码复制策略（PRP）允许缓存 dMSA 秘密；dMSA 的 `PrincipalsAllowedToRetrieveManagedPassword` 安全描述符允许服务主机检索该秘密。应先通过可写 DC 配置 dMSA 的主机授权，再确认 RODC 的 PRP 允许缓存该账户秘密。

以下命令将 dMSA 的主机授权范围设置为 WEB01：

~~~powershell
Set-ADServiceAccount -Identity "svc.CohoWebsite" -PrincipalsAllowedToRetrieveManagedPassword "WEB01$"
~~~

`-PrincipalsAllowedToRetrieveManagedPassword` 设置的是 dMSA 的完整主机授权策略，不是向现有列表追加一项。dMSA 由多台主机使用时，必须在同一次配置中包含全部获授权计算机主体或相应安全组。PRP 决定 RODC 能否缓存 dMSA 秘密；主机授权安全描述符决定 WEB01 能否检索该秘密。两项检查不能互相替代。参见 [Microsoft：Delegated Managed Service Accounts FAQ](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-faq)。
这项主机授权与 RODC 的 PRP 是两个不同检查：前者允许 WEB01 使用 dMSA，后者决定 RODC 是否能缓存该账户的秘密。应在隔离服务主机之前，通过可写 DC 完成 dMSA 主机授权，并确认 RODC 的密码复制策略允许缓存该 dMSA 秘密；不能把 RODC 当作可写目录服务器使用。部署前应分别验证。参见 [Microsoft：Delegated Managed Service Accounts FAQ](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-faq)。

**创建独立 dMSA**

如果不迁移传统服务账户，也可以直接创建一个独立 dMSA：

~~~powershell
$params = @{
    Name = "svc.CohoWebsite"
    DNSHostName = "svc.CohoWebsite.cohovines.com"
    Enabled = $True
    CreateDelegatedServiceAccount = $True
    KerberosEncryptionType = "AES256"
}
New-ADServiceAccount @params
~~~

随后，将允许使用该 dMSA 的计算机账户加入其主机授权范围（由 `msDS-GroupMSAMembership` 安全描述符表达），并将独立 dMSA 的 `msDS-DelegatedMSAState` 状态属性设为 `3`。独立创建 dMSA 使用状态值 `3`；服务账户迁移流程则将状态设为 `1`（迁移开始），完成后设为 `2`（迁移完成）：

~~~powershell
Set-ADServiceAccount -Identity "svc.CohoWebsite" -PrincipalsAllowedToRetrieveManagedPassword "WEB01$"
Set-ADServiceAccount -Identity "svc.CohoWebsite" -Replace @{"msDS-DelegatedMSAState" = 3}
Get-ADServiceAccount -Identity "svc.CohoWebsite" -Properties msDS-DelegatedMSAState | Select-Object Name, msDS-DelegatedMSAState
~~~

这里的 `WEB01$` 表示获授权的计算机账户。不要将 dMSA 的主机授权理解为应用程序访问资源的授权；后端文件、数据库和其他服务仍需通过自己的 ACL 或应用权限控制访问。

**将传统服务账户迁移到 dMSA**

迁移目标是传统用户服务账户。不能直接将 sMSA 或 gMSA 迁移为 dMSA；每个传统服务账户也需要单独对应一个 dMSA。迁移前必须盘点所有使用旧账户的服务实例，并确认这些主机均支持 dMSA。若旧账户被多台服务器共用，还必须检查每台服务器的操作系统、目录复制和身份刷新行为。

创建 dMSA 后，使用 `Start-ADServiceAccountMigration` 启动迁移。下面的示例假设旧服务账户的 DN 为 `CN=svc.CohoWebsiteLegacy,OU=Service Accounts,DC=cohovines,DC=com`：

~~~powershell
$params = @{
    Identity = "svc.CohoWebsite"
    SupersededAccount = "CN=svc.CohoWebsiteLegacy,OU=Service Accounts,DC=cohovines,DC=com"
}
Start-ADServiceAccountMigration @params
~~~

迁移状态与目录链接属性：迁移开始后，目录中会建立新旧账户的关联：dMSA 的 `msDS-DelegatedMSAState` 设为 `1`，并通过 `msDS-ManagedAccountPrecededByLink` 指向被替换的旧服务账户；旧账户的 `msDS-SupersededServiceAccountState` 设为 `1`，并通过 `msDS-SupersededManagedAccountLink` 指向 dMSA。迁移流程还会为旧服务账户授予读取 dMSA 相关属性及更新 dMSA 的 `msDS-GroupMSAMembership` 所需的权限。该属性是保存授权安全描述符的单值属性，不是普通的 `member` 链接；它定义哪些主体可以检索 dMSA 的秘密。随后，原服务账户在后续登录和 TGT 更新过程中会帮助 dMSA 识别实际运行服务的机器身份，并把相应计算机主体加入该安全描述符允许的检索范围。不要手动伪造这些链接或状态属性来代替迁移 cmdlet；这些属性也应纳入 dMSA 权限审计。



账户关联后，应在所有实际运行该服务的主机上启用 dMSA 支持，并按 Microsoft 部署流程重启受影响的服务，以触发原服务账户的登录和 TGT 更新，让迁移流程识别实际运行服务的机器身份并更新 dMSA 的允许主机成员资格。**此时服务尚未切换为使用 dMSA 身份**：服务只有在 `Complete-ADServiceAccountMigration` 完成迁移、旧账户被禁用后，才开始使用新 dMSA。若旧服务账户被多台服务器共用，必须确保每台主机都运行受支持的 dMSA 操作系统。迁移完成后，还要检查并按实际部署更新 `PrincipalsAllowedToRetrieveManagedPassword`，再逐台验证服务身份和资源访问。

旧服务账户被多台服务器共用时，必须在每台实际运行服务的主机上启用 `DelegatedMSAEnabled=1`，并逐台执行服务重启和迁移准备。每台主机都必须完成原服务账户登录及 TGT 更新，使迁移流程将该计算机身份加入 dMSA 的允许检索范围。所有主机完成迁移准备、目录复制收敛且旧服务账户的票据生命周期结束后，才能执行 `Complete-ADServiceAccountMigration`。该注册表值只启用主机端 dMSA 功能，不替代 `PrincipalsAllowedToRetrieveManagedPassword` 授权。

迁移必须能够访问可写域控制器（RWDC），因为迁移流程需要查询并修改旧服务账户的安全描述符；仅能访问 RODC 的环境不能完成这项迁移。迁移过程也不能只根据命令是否成功返回来判断是否可以完成。修改服务账户安全描述符（Security Descriptor，SD）后，至少应等待两个票据生命周期（约 14 天）；Microsoft 建议让服务保持在迁移开始状态四个票据生命周期（约 28 天）。如果域控制器分区、目录复制中断，或站点间复制延迟超过服务账户 TGT 的默认续订间隔（10 小时），应推迟完成迁移，避免机器成员资格信息在复制期间丢失。这里的 10 小时是 dMSA 迁移期间服务账户刷新 TGT 的默认续订间隔，不是 Kerberos Policy 中 TGT 的最长续订期限（默认 7 天）。

确认所有主机都已完成迁移准备并且目录复制稳定后，运行：

~~~powershell
Complete-ADServiceAccountMigration @params
~~~

完成后，dMSA 的 `msDS-DelegatedMSAState` 变为 `2`，旧账户的 `msDS-SupersededServiceAccountState` 也设为 `2`。迁移流程会将旧账户的 SPN、适用的传统 KCD 目标（`msDS-AllowedToDelegateTo`）、RBCD 安全描述符（`msDS-AllowedToActOnBehalfOfOtherIdentity`）、已分配的身份验证策略及策略孤岛成员关系迁移到 dMSA，并按需复制 `TRUSTED_TO_AUTH_FOR_DELEGATION` UAC 位。旧服务账户随后被禁用，SPN 从旧账户移除。具体迁移项目取决于旧账户原有配置；完成后仍须逐台验证服务和后端访问，不要只以状态值 `2` 判断所有服务已正常切换。

若旧账户曾使用无约束委派，迁移完成后该无约束委派行为不再继续工作；必须在迁移前审查服务的委派依赖。

迁移完成后，服务配置中的登录账户名称仍保留旧服务账户名称；Windows 根据新旧账户之间的目录关联，将适用的身份验证请求映射到 dMSA。旧服务账户对象必须保留，删除该对象会破坏迁移关联并导致服务身份验证失败。完成迁移后，逐台验证服务实际使用的 dMSA 身份及资源访问权限。参见 [Microsoft：Delegated Managed Service Accounts FAQ](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-faq) 和 [Setting up dMSA](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-set-up-dmsa)。


如果迁移对象选错或迁移过程需要回退，应先确认当前迁移阶段，再选择对应 cmdlet；`Undo` 与 `Reset` 不能当作同义命令使用：

从协议层看，AD DS 的 `migrateADServiceAccount` 操作明确区分四种操作值：`0` 为 Reset Migration state，`1` 为 Start migration，`2` 为 Complete migration，`3` 为 Undo a migration step。这里的数值是目录迁移操作类型，不是 `msDS-DelegatedMSAState` 属性值；不要把两组数字混为一谈。参见 [MS-ADTS：migrateADServiceAccount](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e3f1ba0e-d5f7-4571-b4a8-2b0c93ced776)。

- **`Undo-ADServiceAccountMigration`**：撤销上一个迁移阶段。若迁移仍处于 Start 阶段，Undo 会解除 dMSA 与旧服务账户的关联；若迁移已经处于 Completed 阶段，Undo 只会把迁移退回 Start 阶段，并不会直接解除关联。
- **`Reset-ADServiceAccountMigration`**：直接将迁移状态重置为初始状态，并解除 dMSA 与旧服务账户之间的关联。它与 Undo 不同，不是逐阶段回退；如果目标是彻底取消迁移并重新开始，应使用 Reset，而不必先执行 Undo。

两条命令都不会替管理员自动恢复每台主机的服务配置、资源权限或运行状态。执行后应检查旧账户是否需要重新启用、dMSA 与旧账户的链接和状态属性、SPN/委派配置，并逐台验证服务；不要把命令返回成功等同于业务已回滚。

调用这两条命令时，都必须提供 dMSA 的 `-Identity` 和旧服务账户的 `-SupersededAccount` DN。它们会修改新旧账户之间的目录迁移状态和链接，因此应明确指定可写 DC（RWDC）作为 `-Server`，并在操作前核对目标对象和迁移状态；不要把 RODC 的只读目录副本作为写入目标。参见 [Microsoft：Setting up delegated Managed Service Accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-set-up-dmsa)、[Undo-ADServiceAccountMigration](https://learn.microsoft.com/en-us/powershell/module/activedirectory/undo-adserviceaccountmigration?view=windowsserver2025-ps) 和 [Reset-ADServiceAccountMigration](https://learn.microsoft.com/en-us/powershell/module/activedirectory/reset-adserviceaccountmigration?view=windowsserver2025-ps)。

**dMSA 迁移与密钥获取事件**

dMSA 的操作记录位于事件查看器的 `Applications and Services Logs\Microsoft\Windows\Security-Kerberos\Operational`。该日志默认未启用；需要排查迁移、主机授权或密钥获取问题时，应先启用该日志，再检查以下事件：

| 事件 ID | 含义 | 排查用途 |
| --- | --- | --- |
| `307` | dMSA Migration | 记录 dMSA 迁移活动及旧服务账户与新 dMSA 之间的关联信息。 |
| `308` | dMSA Permission Add | 记录机器尝试将自身加入 dMSA 的 `PrincipalsAllowedToRetrieveManagedPassword` 允许列表。 |
| `309` | dMSA Key Fetch | 记录 Kerberos 客户端尝试从域控制器获取 dMSA 密钥。 |

这些事件可帮助区分迁移是否发生、机器授权是否被添加，以及客户端是否实际向 DC 请求 dMSA 密钥；它们不能替代对目录对象 ACL 和迁移链接属性的审计。

![dMSA 独立创建与传统服务账户迁移生命周期](./image/diagrams/dmsa-migration-lifecycle.svg)

*图 10-15. dMSA 的独立创建与传统服务账户迁移生命周期。*

**Credential Guard 与 Machine Identity Isolation 的版本状态**

dMSA 将服务身份绑定到指定机器账户。Credential Guard protected machine accounts（Credential Guard 保护的机器账户）是独立的增强功能，用于隔离机器账户秘密；它不是 dMSA 的启用条件，也不决定 dMSA 是否可用。

Microsoft 的 Windows Server 2025 文档注明，KB5055523（2025 年 4 月）暂时禁用了 Windows Server 2025 和 Windows 11 24H2 中的 Credential Guard protected machine accounts，原因是 Kerberos 机器密码轮换问题。该功能在 Microsoft 发布永久修复前保持禁用；这不影响 dMSA 本身，也不代表 Windows Credential Guard 整体被禁用。

Windows 11 客户端上的 Machine Identity Isolation（MII）强制执行采用独立的更新路径。KB5124012（Windows 11 26H1）和 KB5124008（Windows 11 24H2/25H2）于 2026 年 9 月 8 日调整客户端对 MII 策略的处理；KB5124006（26H1）和 KB5124010（24H2/25H2/26H2）于 2026 年 9 月 22 日完全禁用 MII enforcement，以便继续改进。该客户端变更不恢复 Windows Server 2025 的 Credential Guard protected machine accounts 功能。MII 的设计支持范围要求设备连接到 Windows Server 2025 域功能级别（DFL）或更高的域；其他域功能级别不支持该功能。

部署 dMSA 时，应分别检查服务主机操作系统、域功能级别、DC 更新状态、Credential Guard protected machine accounts 状态和 Windows 11 客户端 MII 策略。参见 [Microsoft：September 8, 2026—KB5124012](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/09/kb5124012-windows-11-26h1-security-update)、[September 8, 2026—KB5124008](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/09/kb5124008-windows-11-24h2-25h2-security-update)、[September 22, 2026—KB5124006](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/09/kb5124006-windows-11-26h1-update)、[September 22, 2026—KB5124010](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/09/kb5124010-windows-11-24h2-25h2-update) 和 [Credential Guard protected machine accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/credential-guard-protected-machine-accounts)。

参考：[Delegated Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview)、[Setting up delegated Managed Service Accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-set-up-dmsa)、[Delegated Managed Service Accounts FAQ](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-faq)、[Credential Guard protected machine accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/credential-guard-protected-machine-accounts)、[Microsoft：Schema updates in Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/schema-updates)。

### 10.4 小结

本章介绍了 Kerberos 在 Active Directory 环境中的身份验证与授权机制。首先，沿着 AS、TGS 和 AP 三组交换，理解客户端如何取得 TGT、申请服务票据并向目标服务证明身份；同时说明 SPN、长期密钥、会话密钥、票据生命周期、加密类型，以及跨域访问时 Referral TGT 的作用。

随后，本章重点讨论 PAC 如何随 Kerberos 票据传递授权数据，以及它与访问令牌（Access Token）、安全描述符（Security Descriptor）之间的区别。通过 PAC 缓冲区、PAC_REQUESTOR_SID、SID Filtering、资源域组扩展和声明转换，理解域内及跨域授权信息的来源；通过 Ticket Signature、Server Signature、KDC Signature 和 Extended KDC Signature，区分票据完整性与 PAC 完整性，并了解 CVE-2020-17049、CVE-2021-42287、CVE-2022-37966、CVE-2022-37967 及 CVE-2024-26248、CVE-2024-29056 的 PAC Validation 更新，以及 2026 年 CVE-2026-20833 RC4 KDC 加固所对应的安全检查和事件日志。

最后，本章介绍了无约束委派、传统 KCD、RBCD、S4U2Self 与 S4U2Proxy，说明前端服务如何在受限策略下代表用户访问后端资源；并进一步介绍身份验证机制保证（AMA）、独立托管服务账户（sMSA）、组托管服务账户（gMSA）和委派托管服务账户（dMSA），包括 dMSA 的迁移状态、主机绑定、RODC 部署限制，以及 CVE-2025-53779（BadSuccessor）所揭示的迁移链接权限风险。还补充了 2026 年 S4U 请求优先使用 `PA-S4U-X509-USER`、旧式 `PA-FOR-USER` 的兼容性阶段、CVE-2026-20849 对旧式 S4U 行为的影响，以及 CVE-2026-85844 后 AP-REQ Authenticator 本机附加授权数据的变化。
