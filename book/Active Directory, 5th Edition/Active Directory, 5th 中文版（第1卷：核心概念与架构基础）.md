---
summary: Active Directory（第5版·第1卷），系统阐述Active Directory基础概念、对象存储机制、系统管理工具、命名上下文与应用程序分区、Schema架构体系、站点拓扑与复制原理，以及目录高级搜索技术。
---



## 第 1 章 简要介绍

### 1.1 Microsoft NOS 的演进

*网络操作系统*（Network Operating System，NOS）是指一种网络化的运行环境：用户、组和计算机账户等资源集中存储在由管理员管理、供终端用户访问的中央存储库中。典型的 NOS 环境由一台或多台服务器组成，负责提供身份验证、授权和账户管理等服务；终端用户通过这些服务访问网络资源。

Microsoft 的早期网络操作系统产品包括约于 1990 年推出的 LAN Manager 2.0，它以 OS/2 为基础，提供文件和打印等网络服务。1993 年，Microsoft 发布 Windows NT Advanced Server 3.1，将 NT 操作系统与服务器网络服务结合起来，并逐步发展为后续 Windows Server 产品线的基础。此后，基于 NT 的网络操作系统持续演进，直到 Active Directory 于 1997 年首次以 Beta 版形式发布。

Windows NT 引入了“域（domain）”这一概念，用于按照管理边界和安全边界对资源进行分组。NT 域采用扁平结构，对象数量上限约为 40,000 个，包括用户、组和计算机。对于大型组织，这一限制会迫使管理员在域结构设计中划分出一些人为边界。域的范围也常受到地理位置限制：域控制器（Domain Controller，DC）负责向终端用户提供 NOS 服务，而域控制器之间的数据复制在高延迟或低带宽链路上表现不佳。NT NOS 还存在一个重要问题：域级别的管理委派通常是“全有或全无”的，难以精细地分配管理权限。

Microsoft 清楚地认识到这些局限，也意识到必须重新设计 NOS 模型，使其具备更好的可扩展性和灵活性。因此，Microsoft 开始关注基于 LDAP 的目录服务，并将其视为解决这些问题的一种可能方案。

#### 目录服务简史

从广义上说，目录服务（Directory Service）是供多个应用程序或用户共同使用的信息存储库，其中可以保存网络、应用程序或 NOS 相关信息。按这一宽泛定义，Windows NT NOS 也属于目录服务。目录服务的形式并不局限于传统目录服务器：互联网黄页、电子邮件系统，甚至域名系统（Domain Name System，DNS）都具有目录服务的某些特征。不过，X.500 和轻型目录访问协议（Lightweight Directory Access Protocol，LDAP）为目录服务的实现和访问提供了标准。

1988 年，国际电信联盟（International Telecommunication Union，ITU）与国际标准化组织（International Organization for Standardization，ISO）联合制定了一系列目录服务标准，后来统称为 X.500。X.500 为目录结构设计提供了良好的模型，也支持许多高级操作和安全功能；但客户端要完整实现并使用这些功能并不容易。其中一个原因是，X.500 建立在开放系统互连（Open Systems Interconnection，OSI）协议栈之上，而不是当时已成为互联网主流的 TCP/IP。X.500 的目录访问协议（Directory Access Protocol，DAP）也相当复杂，包含许多大多数客户端并不需要的功能，因此难以得到广泛采用。为降低客户端实现和使用目录服务的门槛，密歇根大学牵头的团队开始开发一种面向 X.500 的轻量级访问协议。

轻型目录访问协议（Lightweight Directory Access Protocol，LDAP）的第一个版本于 1993 年以 RFC 1487 的形式发布。由于当时的 LDAP 尚未提供 X.500 的许多功能，因此最初并未广泛普及。1995 年发布的 RFC 1777 定义了 LDAPv2，此后 LDAP 才逐渐得到广泛采用。在 LDAPv2 之前，LDAP 主要作为访问 X.500 目录服务器的网关协议：客户端向 LDAP 网关发送请求，由网关将请求转换为 X.500 服务器能够处理的形式，再转发给服务器。密歇根大学团队认为，如果 LDAP 本身能够提供大多数客户端实际需要的功能，就可以省去这一中间网关，直接开发支持 LDAP 的目录服务器。这样的服务器仍可沿用 X.500 的许多概念（包括其数据模型），同时避免实现大量客户端并不需要的复杂功能。1995 年末，密歇根大学团队发布了第一个 LDAP 目录服务器，为后来的许多目录服务器奠定了基础。

1997 年发布的 RFC 2251 定义了 LDAPv3，并引入了多项新功能，使 LDAP 更加健壮、可扩展，也更适合不同厂商实现。此后，Netscape、Sun、Novell、IBM、OpenLDAP 基金会和 Microsoft 等组织陆续开发了基于 LDAP 的目录服务器。随后发布的 RFC 3377 汇总了当时 LDAPv3 的主要规范。

> **当前规范说明**：上面列出的 RFC 2251 和 RFC 3377 用于说明 LDAPv3 的历史发展。RFC 2251 已由 RFC 4511 取代，RFC 3377 也已由 RFC 4510 系列取代。阅读当前 LDAPv3 协议时，应以 [RFC 4511：LDAPv3](https://www.rfc-editor.org/rfc/rfc4511.html) 及 [RFC 4510：LDAP 技术规范路线图](https://www.rfc-editor.org/rfc/rfc4510.html) 为准。

### 1.2 总结

至此，我们已经回顾了 Active Directory 的发展背景。接下来的章节将进一步介绍其目录结构、核心组件、管理方式和设计原则，帮助读者掌握支持和规划 Active Directory 环境所需的基础知识。

---

## 第 2 章 Active Directory 基础

### 2.1 对象的存储与标识

Active Directory 将目录数据组织成层次化的目录信息树（Directory Information Tree，DIT）。每个目录条目对应一个对象，具有自身的名称、属性与架构类。为了便于理解树结构，可以将有子对象的节点视为容器，将没有子对象的节点视为叶节点。但某类对象是否允许包含其他对象，需要由架构中的父子关系约束决定，不能只凭其名称或管理界面中的图标判断。

> [!NOTE]
>
> 尽管 Active Directory 中的数据以层次结构的形式呈现，但实际存储方式并不是树形文件结构，而是数据库中的行和列。目录信息树（Directory Information Tree，DIT）文件是一个可扩展存储引擎（Extensible Storage Engine，ESE）数据库文件。这也回答了“Active Directory 使用 JET 还是 ESE 数据库技术？”这个问题：ESE 本身就是 JET 技术的一种。

图 2-1 展示了容器与叶节点之间的父子关系。树的根节点有两个子节点：Finance 和 Sales。它们都是可以容纳其他对象的容器。Sales 下面还有两个子节点：Pre-Sales 和 Post-Sales。图中只展开了 Pre-Sales 容器，展示其中包含的用户、组和计算机对象。

> [!NOTE]
>
> 从目录对象的实际结构来看，用户、组和计算机对象也可以作为容器，因为它们能够包含打印机等其他对象。不过，在这类域结构图中，通常不会将它们绘制为容器。

图中这些子对象的父对象都是 Pre-Sales。图 2-1 所示的这种层次结构，就是 Active Directory 中的一个*域*。

![A hierarchy of objects](./image/2.%20Active%20Directory%20Fundamentals/httpatomoreillycomsourceoreillyimages1663327.png.webp)

图 2-1. 对象层次结构

Active Directory 中最常用的容器类型是组织单位（Organizational Unit，OU）。此外，还有一种名为 `container` 的容器类型。不同类型的容器各有用途，本书后续会介绍它们之间的区别；在日常管理中，最常使用的是组织单位。

#### 对象的唯一标识

##### 补充原理：同一个账户的不同标识

以 `example.test` 域中的人事用户 Alice 为例。下表中的值仅用于说明各属性的用途，并非来自实际目录查询。

| 属性 | 示例或含义 | 主要用途 |
| --- | --- | --- |
| `distinguishedName` | `CN=Alice,OU=HR,DC=example,DC=test` | 表示对象在目录中的当前位置 |
| `objectGUID` | 系统分配的 128 位 GUID | 在对象生命周期内稳定标识该对象 |
| `objectSid` | 域 SID 与账户 RID 的组合 | 标识 Windows 安全主体，供访问控制使用 |
| `sAMAccountName` | `alice` | 域账户名称，也用于兼容旧式登录方式 |
| `userPrincipalName` | `alice@example.test` | 用户主体名称，常用作登录名 |
| `servicePrincipalName` | 注册在服务账户上的服务名称 | 定位 Kerberos 服务主体 |
| `mail` | 邮件地址（如果已配置） | 供应用程序和邮件服务使用 |

移动或重命名对象可能改变其 DN，但通常不会改变 `objectGUID`。安全主体跨域移动时则可能获得新的 `objectSid`。因此，需要区分目录对象标识是否延续，以及安全主体的 SID 是否发生变化。SID 用于标识授权主体，并不是 LDAP 路径；不同 GUID 属性也各有用途：`objectGUID` 标识目录对象实例，`schemaIDGUID` 标识架构定义，二者不能互相替代。

LDAP DN 由一个或多个相对可分辨名称（Relative Distinguished Name，RDN）组成。RDN 必须在其父对象的命名范围内保持唯一。DN 的字符串表示还需要遵守 LDAP 定义的转义规则，因此不能简单地按逗号拆分任意 DN。相关规范可参阅 [RFC 4514](https://www.rfc-editor.org/rfc/rfc4514.html)；Active Directory 常见命名属性见 [User Naming Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties)。

Active Directory 可能需要存储数百万个对象，因此必须能够可靠地区分和定位每个对象。创建对象时，系统会为其分配一个全局唯一标识符（Globally Unique Identifier，GUID）。GUID 是一个 128 位值，是 Windows 中对通用唯一标识符（Universally Unique Identifier，UUID）概念的一种实现形式。

尽管名称中包含“唯一”，UUID/GUID 也不能从数学上保证绝不重复。更准确地说，在公元 3400 年之前，生成重复值的概率在统计意义上极低。Microsoft 在 GUID 创建 API 的文档中同样采用了谨慎的措辞：“To a very high degree of certainty, this function returns a unique value.”（该函数以极高的确定性返回一个唯一值。）

对象在目录信息树（Directory Information Tree，DIT）中被重命名或移动时，其 `objectGUID` 会保持不变，并在对象被删除前持续标识该对象。即使对象在同一林内从一个域移动到另一个域，`objectGUID` 通常也会保留。

如果使用 Microsoft Active Directory Migration Tool（ADMT）等工具，将安全主体从一个林迁移到另一个林，目标林中会创建新的目录对象，因此不会沿用原对象的 `objectGUID`。

`objectGUID` 提供稳定的对象标识，但不包含对象在目录树中的位置信息，也不便于人工阅读。因此，LDAP 还使用可分辨名称（Distinguished Name，DN）表示对象在目录中的层次位置。理解 Active Directory 对象时，应将对象标识、名称和目录位置区分开来。

##### 可分辨名称

在 Active Directory 中，用于表示对象在目录层次结构中位置的名称称为可分辨名称（Distinguished Name，DN）。DN 遵循 LDAP 标准定义的语法，可用于唯一引用目录条目。

Active Directory 对象的 DN 遵循 LDAP 标准规定的语法。先看图 2-1 所示域根对象的 DN：

```
dc=mycorp,dc=com
```

上面的 DN 使用逗号分隔各个组成部分，并在每个部分前加上 `dc`。如果域名是 *mydomain.mycorp.com*，那么域根的 DN 就是：

```
dc=mydomain,dc=mycorp,dc=com
```

`dc` 是*域组件*（domain component）的缩写，用于表示域名中的各个组件，也可用于应用程序分区对象的命名。应用程序分区将在第 4 章中介绍。

*相对可分辨名称*（Relative Distinguished Name，RDN）用于在父容器范围内唯一引用其中的对象。例如，*mycorp.com* 域的 Users 容器中，默认 Administrator 账户的 DN 是：

```
cn=Administrator,cn=Users,dc=mycorp,dc=com
```

该用户的 RDN 则是：

```
cn=Administrator
```

`RDN` 只需在其父对象范围内保持唯一。因此，目录中可以存在多个 `cn=Administrator` 对象，但它们必须位于不同的父容器中；同一个 Users 容器内则不能存在两个相同的 `cn=Administrator` RDN。

DN 中的名称与前缀通过等号（`=`）分隔。另一个常见前缀是 `ou`，代表组织单位。下面是一个示例：

```
cn=Keith Cooper,ou=Northlight IT Ltd,dc=mycorp,dc=com
```

RDN 的属性类型由前缀表示。对于没有专用缩写的名称属性，常见的表示方式是使用 `cn`，即通用名称（Common Name）。表 2-1 列出了一些目录服务实现中常见的属性类型缩写。该表依据 RFC 2253《轻量级目录访问协议（v3）：可分辨名称的 UTF-8 字符串表示》整理；完整规范可参阅 http://www.ietf.org/rfc/rfc2253.txt。

表 2-1. RFC 2253 中的属性类型

| 键       | 属性       |
| -------- | ---------- |
| `CN`     | 通用名称   |
| `L`      | 地点名称   |
| `ST`     | 州或省名称 |
| `O`      | 组织名称   |
| `OU`     | 组织单位名称 |
| `C`      | 国家名称   |
| `STREET` | 街道地址   |
| `DC`     | 域组件     |
| `UID`    | 用户 ID    |

Active Directory 支持使用 `CN`、`L`、`O`、`OU`、`C` 和 `DC`。在实际使用中，最常见的是 `CN` 和 `OU`。

##### 示例

回到图 2-1。假设图中的所有容器均为组织单位（OU），那么 Pre-Sales 和 Post-Sales 的 DN 分别为：

```
ou=Pre-Sales,ou=Sales,dc=mycorp,dc=com
ou=Post-Sales,ou=Sales,dc=mycorp,dc=com
```

如果要引用 Pre-Sales OU 中名为 Richard Lang 的用户、名为 My Group 的组，以及名为 PC1 的计算机，可以使用以下 DN：

```
cn=Richard Lang,ou=Pre-Sales,ou=Sales,dc=mycorp,dc=com
cn=My Group,ou=Pre-Sales,ou=Sales,dc=mycorp,dc=com
cn=PC1,ou=Pre-Sales,ou=Sales,dc=mycorp,dc=com
```

### 2.2 Active Directory 的基本组成

了解对象的组织方式和引用方法后，下面进一步介绍 Active Directory 的核心结构与组成。

#### 域和域树

一个域控制器（Domain Controller，DC）只能对**一个域具有权威性**。单个 DC 无法同时承载多个域。

Active Directory 域可以按照 DNS 命名空间的层次关系组成**域树（domain tree）**。一个域只有在以另一个域作为其父域、加入该域的命名空间后，才成为同一域树中的子域；作为最顶层父域的域，则是该域树的**根域**。

例如：

```
mycorp.com
├── europe.mycorp.com
├── asia.mycorp.com
└── americas.mycorp.com
```

这里，`europe.mycorp.com`、`asia.mycorp.com` 和 `americas.mycorp.com` 都是 `mycorp.com` 的子域，它们共同构成一棵以 `mycorp.com` 为根域的域树。即使整个环境中只有一个域，也可以将它视为一棵仅包含一个域的域树。




![The mycorp.com domain tree](./image/2.%20Active%20Directory%20Fundamentals/httpatomoreillycomsourceoreillyimages1663328.webp)


图 2-2. mycorp.com 域树

域树中的域通过*传递信任（Transitive Trust）*建立信任关系，使跨域身份验证和资源访问成为可能。例如，域 A 信任域 B，而域 B 又信任域 C 时，域 A 可以沿信任路径接受来自域 C 的身份验证。图 2-3 展示了这一关系。以 `asia.mycorp.com` 为例，该域的管理员可以向同一域树中其他域的用户授予资源访问权限，因此用户和资源不必位于同一个域中。




![The mycorp.com domain tree](./image/2.%20Active%20Directory%20Fundamentals/httpatomoreillycomsourceoreillyimages1663329.webp)


图 2-3. mycorp.com 域树



信任关系（Trust Relationship）本身不会自动授予资源访问权限，它只是为跨域身份验证和访问建立前提。用户最终能否访问资源，仍取决于资源上的权限配置。因此，在存在域间信任的环境中，应谨慎向 Everyone 或 Authenticated Users 等范围较广的主体授予权限，否则受信任域中的用户也可能因此获得访问权限。



#### 林

理解域树（Domain Tree）之后，还需要了解 Active Directory 更高一层的组织结构：林（Forest）。域树由一个或多个具有连续 DNS 命名空间的域组成；林则可以包含一棵或多棵域树。同一林中的所有域共享架构（Schema）和配置命名上下文（Configuration Naming Context），并通过林内信任关系连接。创建第一个域时，系统也就创建了一个林。此后，无论是在现有域树中添加子域，还是在林中创建新的域树，只要新域加入该林，它就仍属于同一个林。

林的 DNS 名称由林根域（Forest Root Domain）的 DNS 名称确定。林根域是创建林时首先建立的域，在林的命名和管理中具有特殊地位。

> [!WARNING]
>
> 在 Active Directory 中，永远不能删除林根域。如果尝试删除，林将被彻底破坏且无法恢复。在 Windows Server 2003 及更新版本的 Active Directory 中，可以重命名林根域，但不能更改其作为林根域的状态，也不能让其他域成为根域。

继续以 Mycorp 为例。假设 Mycorp 还有一家名为 Othercorp 的子公司，其 DNS 域名为 `othercorp.com`。可以在现有林中创建一棵以 `othercorp.com` 为根的新域树，使 `othercorp.com` 与 `mycorp.com` 两棵域树共存于同一个林，并在信任关系和权限配置允许的范围内共享资源，如图 2-4 所示。由于 `mycorp.com` 是林根域，这个林仍称为 `mycorp.com` 林。




![Transitive trusts illustrated](./image/2.%20Active%20Directory%20Fundamentals/httpatomoreillycomsourceoreillyimages1663330.webp)


图 2-4. 传递信任示意图

> [!WARNING]
>
> 虽然一个林（Forest）可以包含多棵域树（Domain Tree），但在采用这种设计之前，应充分评估其管理和运维影响。例如，排查 `othercorp.com` 域的问题时，可能需要同时检查存储在 `cn=configuration,dc=mycorp,dc=com` 中的林级配置。对于不熟悉这种部署结构的外部团队或服务提供商而言，这种安排尤其容易增加理解和排障成本。

某些场景确实需要在同一个林中部署多棵域树（Multitree Forest），但作者建议尽量简化 Active Directory 设计：优先采用单棵域树，并尽可能减少域的数量。

对于新建的林，作者通常建议采用单域林（Single-Domain Forest）。本书虽然介绍了多域林的各种设计方案，但一般不建议在没有明确需求时采用这些方案，包括空根域（Empty Root）设计。

不同公司通常会分别部署自己的林。如果 Othercorp 建立独立的 Active Directory 林，就可以在 Mycorp 与 Othercorp 之间建立林信任（Forest Trust），为跨林身份验证和资源访问提供信任基础。

林信任允许管理员在两个林的林根域之间建立可传递的单向或双向信任。该信任关系可以延伸至两个林中的各个域；具体哪些方向的身份验证可以通过信任路径，取决于信任的方向设置。

如果各业务部门（Business Unit）彼此独立，并且需要真正的安全隔离，就不应仅依靠在同一个林中划分多个域来实现。为各部门分别创建域可以提供一定程度的管理自主权，但不能形成独立林所提供的安全边界。组织在满足法规或法律规定的隔离要求时，也应充分考虑这一差异。此外，一些组织会将 Microsoft Exchange 部署在独立的资源林（Resource Forest）中，以满足资源与管理架构隔离方面的需求。

#### 组织单位（OU）

前面介绍了域、域树和林的整体结构，下面转向单个域内部的组织方式。域中的目录对象按层次结构排列，其中既有可以包含其他对象的容器对象（Container Object），也有不能包含子对象的叶节点。组织单位（Organizational Unit，OU）是最常用的目录容器类型之一。此外，Active Directory 还定义了名为 `container` 的对象类，同样可以包含其他对象和下级容器。

这两种对象都可以用于组织目录层次结构，但 OU 可以链接组策略（Group Policy），普通 `container` 对象则不能（组策略的详细机制见第 11 章）。因此，在设计供日常管理使用的域内对象结构时，通常优先选择 OU。

例如，假设你负责管理图 2-2 所示的 `asia.mycorp.com` 域，其中包含 500 个用户账户和 500 个计算机账户。日常的用户与计算机管理原本并不复杂，但制造部门正在重组并大量招聘，员工不断从其他部门调入，也有新员工加入。你希望赋予该部门一定的管理自主权，让一名高级管理员能够自行管理部门对应的目录对象。

制造部门既不需要独立的安全边界，规模也不足以支持单独建立一个域并维护相应的域控制器，因此可以在现有域中创建名为 `Manufacturing` 的 OU。随后，将管理该 OU 所需的权限委派给这名高级管理员，使其能够在 `Manufacturing` OU 中创建和删除账户、重置密码，以及创建下级 OU。委派时应明确限定权限的作用范围，确保该管理员只能管理指定 OU，而不能管理整个 `asia.mycorp.com` 域。管理员可以手动配置这些权限，也可以使用控制委派向导（Delegation of Control Wizard）。第 16 章将进一步介绍权限委派。

安装 Active Directory 域时，系统会自动创建许多默认容器( Container )和组织单位( Organizational Unit ,OU)，包括 Users 和 Computers 容器以及 Domain Controllers OU。如果尝试新建容器，你会发现，在 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC) MMC 管理单元中并没有相应的选项。对于组织( Organization )、位置( Locality )和国家/地区( Country )容器对象也是如此。这是有意设计的；在几乎所有情况下，你都应创建组织单位，而不是容器。可以通过脚本和其他 LDAP 工具创建其他类型的容器，但通常并无必要。因此，本书通篇在建议于域内创建层次结构时，始终推荐使用组织单位。毕竟，组织单位只是容器的超集。容器能做的任何事情，组织单位都能做。

#### 全局编录

全局编录（Global Catalog，GC）是 Active Directory 支持林范围搜索的重要机制。GC 保存林中各域目录对象的部分属性副本，使客户端即使不知道目标对象所属的域，也可以先进行搜索。客户端可以通过 TCP 端口 3268 使用 LDAP 查询 GC，也可以通过 TCP 端口 3269 使用 TLS 保护的 LDAP 连接。GC 查询接口用于读取目录信息，不能通过该接口直接修改目录对象。

在多域林中，如果事先不知道目标对象位于哪个域，可以先查询 GC，确定对象及其所属域。若还需要读取 GC 部分属性集中未包含的属性，则应进一步向对象所属域的域控制器发起 LDAP 查询。

GC 中保存的这组属性称为*部分属性集（Partial Attribute Set，PAS）*。管理员可以使用 Active Directory 架构管理工具，或修改相应的 `attributeSchema` 对象，将属性加入 PAS 或从中移除。

> [!NOTE]
>
> 在 Windows 2000 中，向 PAS 添加属性会导致林中的所有全局编录重新同步 GC 的全部内容。这可能对复制和网络流量产生重大影响。幸运的是，此问题已在 Windows Server 2003 中解决；向 PAS 添加属性后，不再发生 GC 重新同步。

#### FSMO 角色

Active Directory 采用多主复制机制，但并非所有目录操作都适合由多台域控制器同时执行。对于需要集中协调的特定操作，系统会指定一台域控制器负责处理，以避免产生难以解决的冲突。这些特殊职责统称为灵活单主机操作（Flexible Single Master Operations，FSMO）；承担相应职责的域控制器称为该角色的持有者。

Active Directory 定义了五种 FSMO 角色：其中三种以域为作用范围，另外两种以林为作用范围。因此，一个包含四个域的林共有 14 个 FSMO 角色实例：

- 2 个林范围的 FSMO
- 4 组、每组 3 个域范围的 FSMO

FSMO 角色实例的数量并不等于承载这些角色的域控制器数量。一台 DC 可以同时持有多个 FSMO 角色，这在实际部署中很常见。

![FSMO 角色的作用范围](./image/diagrams/fsmo-role-scope.svg)

*补充示意图：林级角色每个林各一个；域级角色每个域各一个。一台 DC 可以承担多个角色。*

各种 FSMO 角色如下:

- **架构主机(林范围)**

架构主机（Schema Master）负责处理对架构命名上下文的修改。整个林只有一台 DC 承担这一职责，架构更新完成后，再通过目录复制传播到其他 DC。如果客户端向非架构主机提交架构修改请求，服务器可以返回指向角色持有者的引用。建立新林时，默认由林中的第一台域控制器承担此角色。

- **域命名主机(林范围)**

  域命名主机角色的持有者负责控制林范围命名空间的更改。这台服务器负责添加和删除域,而且在林中重命名或移动域,以及授权创建应用程序分区、添加或删除其副本时,都必须由它执行。与架构主机一样,该角色持有者默认为林中提升的第一台 DC。注意有一种常见的误解,认为架构主机和域命名主机不能由林根域之外的服务器承担。事实上,林中的任何域控制器(来自任何域)都可以承担架构主机和域命名主机这两个 FSMO 角色。一般情况下,除非有特殊理由将它们放在别处,否则我们建议将这些 FSMO 角色保留在林根域的域控制器上。

- **PDC 仿真器(域范围)**

PDC 仿真器（PDC Emulator）最初用于兼容 Windows NT 的主域控制器（Primary Domain Controller，PDC）及旧版客户端、主浏览器等机制。即使环境中已不再使用这些旧系统，PDC 仿真器仍承担现代 AD 所需的重要职责。

密码更新的优先复制是 PDC 仿真器的重要职责之一。当可写 DC 处理账户密码修改时，会优先尝试将新密码通知 PDC 仿真器。如果另一台 DC 在身份验证时发现用户提供的密码与本地副本不符，可以向 PDC 仿真器进一步验证，以减少密码尚未完成复制所造成的登录失败。这种行为通常称为 PDC 链接（PDC Chaining）。PDC 并不是普通密码修改的唯一入口，网络中断或相关配置也可能影响这一过程。

> [!NOTE]
>
> 将注册表值 `AvoidPdcOnWan` 设置为 `1`，可以禁用 PDC 密码验证请求跨 Active Directory 站点边界转发的相关行为。该值位于 `HKLM\SYSTEM\CurrentControlSet\Services\Netlogon\Parameters` 注册表项下。如果怀疑 PDC 仿真器未按预期参与密码验证，应检查是否配置了该值。有关这一设置的详细信息，请参阅[Microsoft 支持文档](http://support.microsoft.com/kb/225511)。

许多组策略管理工具默认连接 PDC 仿真器，以降低管理员在不同 DC 上并发修改同一 GPO 所导致的冲突。PDC 仿真器还承担域时间同步层次结构中的重要职责，其中林根域的 PDC 仿真器通常位于整个林的时间同步层次结构顶端。受保护账户的 AdminSDHolder 权限维护过程及 Windows Server 2012 引入的域控制器克隆机制也涉及 PDC 仿真器，分别见第 16 章和第 9 章。

- **RID 主机(域范围)**

每个域拥有一个相对标识符主机（Relative Identifier Master，RID Master）。域用户、组和计算机等安全主体通过安全标识符（SID）在身份验证及授权过程中被识别。域 SID 与 RID 共同构成域安全主体的 SID。与用于标识目录对象的 GUID 不同，SID 用于表示安全身份。尽管用户可以使用 SAM 账户名或 UPN 登录，授权检查使用的仍是相应安全主体的 SID。

为避免不同可写 DC 在独立创建安全主体时分配相同的 SID，RID 主机统一管理域内 RID 的分配范围，并向各 DC 发放互不重叠的 RID 池。默认分配块通常为 500 个 RID。可写 DC 创建安全主体时，从已分配的 RID 池取得尚未使用的 RID，并与域 SID 组合，形成该安全主体的 SID。

当本地 RID 池逐渐耗尽时，DC 会在现有池完全用尽之前向 RID 主机申请新的分配块。预先申请可以降低 RID 主机短暂不可用对账户创建的影响。如果 DC 已用尽可用 RID 且无法联系 RID 主机，它就不能继续创建需要分配域 SID 的新安全主体。

> [!NOTE]
>
> 可以在 RID 主机 FSMO 角色持有者上，通过注册表项 `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\RID` 中的 `RID Block Size` 值调整 RID 池分配块的大小。对于域控制器分布较广、与 RID 主机之间可能出现长时间网络中断的环境，这项设置可能具有一定用途。
> 如果您决定使用此注册表设置,建议在*任何*可能成为 RID 主机的域控制器上设置该值,这样在发生 RID 主机 FSMO 转移后,就不会出现 RID 池大小不一致的情况。

##### 安全标识符（SID）包含哪些内容？

SID 是用于标识安全主体或受托人的可变长度标识符。了解 SID 的字段结构，有助于理解 Windows 如何表示身份，以及系统如何在访问控制过程中匹配这些身份。

SID 的字符串表示由版本号、标识符颁发机构以及最多 15 个子颁发机构值组成，各部分以连字符分隔，如下所示：

`S-v-id-s1-s2-s3-s4-s5-s6-s7-s8-s9-s10-s11-s12-s13-s14-s15`

第一个字段 `v` 表示 SID 结构的修订版本，Windows 当前使用的版本值为 1。

第二个字段 `id` 表示标识符颁发机构（Identifier Authority），例如 Null Authority（0）、World Authority（1）、Local Authority（2）和 NT Authority（5）。

`s1` 至 `s15` 表示可变数量的子颁发机构（Subauthority）。对于常见的域账户 SID，最后一个子颁发机构值就是相对标识符（RID），用于在同一域 SID 所表示的范围内区分不同安全主体。并非所有 SID 都具有域账户 SID 的结构。

掌握这些信息后，就可以分析诸如 `S-1-5-10` 这样的 SID：它是版本 1 的 SID，由 NT Authority 颁发。这个特殊的 SID 称为*众所周知的 SID*（Well-Known SID），表示 `NT AUTHORITY\SELF`。另一个常见示例是 `S-1-1-0`，它属于 World Authority，表示 `Everyone`。

此外还有许多其他众所周知的 SID，它们各自对应特定的安全主体或身份范围。这些 SID 通常不同于普通计算机账户或域账户的 SID。普通域账户 SID 通常采用以下结构：`S-1-5-21-xxx-yyy-zzz-r`。其中，`xxx`、`yyy` 和 `zzz` 构成域或计算机的标识部分；末尾的 `r` 是 RID，用于区分该域中的安全主体。RID 可以由 RID 分配机制动态分配，也可以是为内置安全主体预留的固定值。例如，RID `500` 对应内置 Administrator 账户。

- **基础结构主机( Infrastructure Master ,域范围)**

基础结构主机（Infrastructure Master）负责维护本域中指向其他域对象的跨域引用。这类引用在 Active Directory 的内部实现中称为*幻影*（Phantom）。例如，域 A 中的某个组包含域 B 的用户时，域 A 的目录副本需要保存对这些用户对象的引用。幻影并不是供管理员直接管理的普通目录对象，而是系统用于维护跨域引用的一种内部结构。引用信息包含全局唯一标识符（Globally Unique Identifier，GUID）、安全标识符（Security Identifier，SID；适用于安全主体）以及被引用对象的可分辨名称（Distinguished Name，DN）等信息。

在传统的多域部署中，基础结构主机负责检查本域保存的跨域引用是否仍然有效。当被引用对象在所属域中移动或重命名时，本域中的引用信息可能随之过期。基础结构主机会利用全局编录（Global Catalog，GC）获取相关对象信息，并协调更新本域其他 DC 上的引用。如果基础结构主机本身也是 GC，它通常已经持有其他域对象的部分属性副本，因而可能无法按照传统机制发现需要更新的引用。在未启用 Active Directory 回收站、且本域并非所有 DC 都是 GC 的多域环境中，这也是通常建议不要将基础结构主机放在 GC 上的原因。

启用 Active Directory 回收站后，相关跨域引用的维护机制会发生变化，不再完全依赖基础结构主机执行传统的更新工作。不过，这并不意味着可以删除或忽略该 FSMO 角色。

在本书介绍的 Windows Server 升级流程中，域准备（Domain Preparation）也涉及基础结构主机。例如，运行 `adprep /domainprep` 时，需要按照相应版本的升级要求在指定的角色持有者上执行。第 19 章将进一步讨论 ADPrep。

基础结构主机的放置应结合林中的域数量、GC 的部署方式，以及是否启用 Active Directory 回收站综合判断。单域林不涉及跨域对象引用更新；在本域所有 DC 都是 GC，或已启用回收站的环境中，也不必遵循传统的 GC 放置限制。表 2-2 概括了未启用回收站时的典型角色放置规则。

表 2-2. 基础结构主机（Infrastructure Master）放置规则（未启用 AD 回收站）

| 判断条件 | 单域林 | 多域林：本域所有 DC 均为 GC | 多域林：本域并非所有 DC 均为 GC |
| --- | --- | --- | --- |
| 是否需要基础结构主机维护跨域引用 | 否 | 否 | 是 |
| 能否将基础结构主机放在 GC 上 | 可以 | 可以 | 不建议，应放在非 GC 的 DC 上 |


> [!NOTE]
>
> 从技术层面讲，除域之外，林中的每个应用程序分区都存在一个基础结构主机。在 Windows Server 2008 之前，基础结构主机不执行任何应用程序分区功能。不过，Windows Server 2008 及更高版本的安装程序现在会强制执行一致性检查，以确保为每个应用程序分区指定的基础结构主机有效。有关此内容的更多信息，请参阅 [microsoft.com](http://bit.ly/16oUveC)。应用程序分区在第 4 章中详细讲解。

FSMO 角色可以在符合条件的域控制器之间正常转移（Transfer）。域命名主机可通过“Active Directory 域和信任关系”管理单元转移，架构主机可通过“Active Directory 架构”管理单元转移，域范围的三个角色可以通过“Active Directory 用户和计算机”管理单元管理。也可使用 Windows PowerShell 或 *ntdsutil* 完成转移。第 18 章将进一步介绍相关操作。

如果原角色持有者无法恢复或正常转移角色，可以在确认有必要的情况下夺取（Seize）FSMO 角色。夺取前应考虑原 DC 的故障状态与恢复方案，避免两个服务器同时按照旧的角色归属执行单主机操作。对于永久故障并被移除的 DC，应进行元数据清理，并在需要时重新部署，而不是直接将其恢复为原有状态。有关角色夺取的详细过程，请参阅《Active Directory》第 4 卷第 18 章。

##### 补充原理：FSMO 不可用究竟影响什么

FSMO 角色用于协调特定的目录操作，并不是普通 LDAP 查询、Kerberos 票据签发或所有目录写入操作的中央入口。判断某个角色暂时不可用会造成什么影响，应先确认当前操作是否依赖该角色、相关 DC 是否已有可用的本地资源，以及目录复制和其他 DC 是否正常。

| 角色 | 暂时不可用时的主要影响 |
| --- | --- |
| Schema Master | 需要更新架构的操作无法正常完成 |
| Domain Naming Master | 增删域、部分目录分区管理操作受到影响 |
| RID Master | DC 无法申请新的 RID 分配块；已有可用 RID 时通常仍可创建安全主体 |
| PDC Emulator | 密码变更后的优先通知、密码不匹配时的进一步验证、时间同步及其他依赖该角色的操作受到影响 |
| Infrastructure Master | 在仍依赖其传统职责的环境中，部分跨域引用的维护可能延迟 |

表中列举的是主要依赖关系，并不意味着角色离线一定立即导致所列功能全部失败。正常的认证与目录访问仍取决于可达 DC、适用的目录副本、复制状态和相关服务。角色恢复、转移或夺取也不等于自动修复已经存在的复制问题。

角色归属由相应目录对象上的 fSMORoleOwner 属性表达，其值指向角色持有者的 NTDS Settings 对象。林级角色与域级角色分别保存在相应作用域的目录对象上。正常转移（Transfer）需要原持有者参与协调；夺取（Seizure）则用于原持有者无法正常参与的恢复场景。角色归属本身会通过复制传播，而角色实际生效还可能依赖相应 NC 的初始同步等条件。

因此，短时网络故障不应直接等同于必须夺取角色。应先评估角色依赖业务、复制健康状态和原服务器能否正常恢复，并依据受支持的运维流程处理。

参考：[FSMO roles in Windows](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-roles)、[Transfer and seize FSMO roles](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-transfer-seizure-process)。

> [!NOTE]
>
> 如果您使用的是 Windows Server 2008 或更高版本的 Active Directory 用户和计算机，则可以从 Domain Controllers 组织单位( Organizational Unit ,OU)中删除域控制器( Domain Controller ,DC)，并执行元数据清理。
>
> 对于早期版本，若在 *dcpromo* 失败后需要从目录中删除元数据，或者域控制器因任何原因无法重新联机，则需使用 *NTDSUTIL*。有关使用 *NTDSUTIL* 执行元数据清理的详细步骤，请参阅 [microsoft.com](http://bit.ly/14OksrL)。
>
> 如果域的某个 FSMO 角色持有者丢失，应始终确保掌控局面，并执行以下操作之一：将新 DC 提升为相关角色持有者、强制将该角色转移到现有 DC，或迅速恢复作为相关角色持有者的 DC。



> [!WARNING]
>
> 如果承载某个角色的服务器变为不可用,系统不会自动将另一台服务器提升以承担该角色。管理员必须手动将该角色转移到新的所有者。

许多 Active Directory 管理员花费大量时间担忧其 FSMO 角色所有者的健康状况,以及"如果某个角色持有者离线,该如何仓促将其恢复服务"的假设场景。值得思考的是,每个 FSMO 角色所有者的即时可用性对您的环境究竟有多重要:

- **架构主机( Schema Master )**

  只有在更改架构时才需要架构主机。此类操作通常会提前充分规划,因此即使架构主机离线,您也完全可以稍后再将其恢复在线。

- **域命名主机( Domain Naming Master )**

  只有在添加域和应用程序分区时才需要域命名主机。这同样是一项会提前充分规划的更改,因此,如果域命名主机离线,您很可能也可以稍后再将其恢复在线。

- **基础结构主机( Infrastructure Master )**

  如果基础结构主机离线,您将无法运行 *adprep /domainprep*,并且跨域的幻影更新( phantom update )将会停止。当然,第一项任务会提前充分规划。第二项乍看之下似乎很重要,但基础结构主机是在几天的时间内更新幻影的,因此如果您稍等片刻再将其恢复在线,多半不会出现问题。如果您启用了 Active Directory 回收站( Active Directory Recycle Bin ),基础结构主机停机将只会影响您运行 *adprep* 的能力。

- **RID 主机( RID Master )**

  如果 RID 主机离线,当域控制器( Domain Controller ,DC)请求 RID 池时,您将无法向其发放。回顾前面对 RID 主机的描述:域控制器会在剩余 RID 数量降至 250 个时,按每批 500 个的方式请求 RID 池。因此,除非您预计域控制器上的 RID 池会非常迅速地耗尽(这里的"迅速"指比您恢复 RID 主机还快),否则 RID 主机离线一段时间很可能不会造成任何问题。RID 主机可用性可能更为重要的一个场景是:您需要预配大量新的安全主体(用户、组或计算机),而预配系统会将此项任务定向到单个域控制器或一组域控制器。有关 RID 池耗尽的详细信息,请参阅[此文](http://bit.ly/Y1uCBy)。

- **PDC 仿真器( PDC Emulator )**

PDC 仿真器( PDC Emulator )可用性的重要程度因环境而异。PDC 仿真器是使用旧版 API 的应用程序经常联系的域控制器( Domain Controller ,DC);它还负责解析信任路径、串联密码更改、作为时间同步层次结构的根,等等。是否需要尽快将 PDC 仿真器恢复联机,很大程度上取决于你的具体环境;但总体而言,在五种灵活单主机操作( Flexible Single Master Operations ,FSMO)角色中,PDC 仿真器可能是你环境中最重要的一种角色持有者。



##### fSMORoleOwner 属性

FSMO 角色持有者的信息存储在 Active Directory 中的不同位置,具体取决于角色。持有该角色的服务器的 DN 实际上存储在各个对象的 `fSMORoleOwner` 属性中。对于 *mycorp.com* 域,各 FSMO 角色对应的属性所在容器如下:

- PDC 仿真器 - `dc=mycorp,dc=com`
- 基础结构主机( Infrastructure Master )- `cn=Infrastructure,dc=mycorp,dc=com`
- RID 主机( RID Master )- `cn=RID Manager$,cn=System,dc=mycorp,dc=com`
- 架构主机( Schema Master )- `cn=Schema,cn=Configuration,dc=mycorp,dc=com`
- 域命名主机( Domain Naming Master )- `cn=Partitions,cn=Configuration,dc=mycorp,dc=com`

fSMORoleOwner 属性中存储的值是一串 DN（专有名称）。这个 DN 并不是直接指向那台域控制器的计算机账户，而是精确指向该域控制器上的 NTDS Settings 对象（代表该服务器上运行的 Active Directory 目录服务实例）。因此,该属性的内容示例可能如下:


```
CN=NTDS Settings, CN=MYSERVER1, CN=Servers, CN=My Site,
CN=Sites, CN=Configuration, DC=mycorp, DC=com
```

> [!NOTE]
>
> 多年来，灵活单主机操作( Flexible Single Master Operations ,FSMO)角色的放置一直存在一些争议。有些管理员主张将每个角色放在不同的域控制器( Domain Controller ,DC)上，而另一些管理员则主张将所有角色放在一起。为简单起见，可以在每个域中将所有角色保留在单个 DC 上，除非 FSMO 角色持有者 DC 上的负载要求将这些角色分散到不同服务器上。如果决定拆分这些角色，请参阅 [Microsoft 支持页面](http://support.microsoft.com/kb/223346)，获取有关如何最佳放置这些角色的最新指南。
>
> 如果担心能够从备份中还原 FSMO 角色持有者，则应相应地拆分角色。尤其不建议从备份中还原 RID 主机，因此，如果希望能够从备份中还原其他 FSMO 角色持有者，应将 RID 主机保留在单独的域控制器上。



#### Active Directory 中的时间同步

Active Directory 要求域控制器（Domain Controller，DC）和域成员的系统时钟保持同步。Kerberos 是 Active Directory 客户端常用的身份验证协议，它会检查认证数据中的时间信息，以降低重放攻击风险。默认情况下，Kerberos 允许客户端与服务端之间存在一定的时钟偏差，通常为正负五分钟。若时间偏差超过允许范围，客户端可能无法完成身份验证；域控制器之间的复制也可能受到影响。部分较新版本的 Windows 对时间偏差的处理有所改进，具体情况可参阅[相关说明](http://bit.ly/Yb6bnr)。

Active Directory 和 Windows 提供了基于*网络时间协议*（Network Time Protocol，NTP）的时间同步机制，用于保持林内计算机的时钟一致。Windows Time（`w32time`）服务负责实现这一机制，并运行在 Windows 2000 及更高版本的域成员计算机上。下面列出了典型的域时间同步层次结构，图 2-5 展示了其中一种配置：

1. 林根域的 PDC 仿真器( PDC Emulator )将其时钟与可靠的外部时间源(例如硬件时钟、政府时间源或其他可靠的 NTP 服务器)同步。
2. 每个子域的 PDC 仿真器将其时钟与其域或父域中的可靠时间源同步。
3. 每个域控制器将其时钟与其域或父域的 PDC 仿真器同步。
4. 每个域成员将其时钟与其进行身份验证的域控制器同步。

> [!NOTE]
>
> 网络时间协议( Network Time Protocol ,NTP)定义于 RFC 1305，可通过[此链接](http://www.faqs.org/rfcs/rfc1305.html)获取。

除林根域的 PDC 仿真器外，不应将其他域成员计算机单独配置为使用外部时间源。域成员和其他域控制器通常应遵循 Active Directory 的域时间层次结构，而不是各自直接向本地路由器或专用 NTP 服务器同步时间。擅自改变这一层次结构，可能导致域内时钟不一致，进而引发 Kerberos 身份验证问题。有关如何在 PDC 仿真器上配置 `w32time` 服务，请参阅下文“在 PDC 仿真器上配置 W32Time”。

##### 在 PDC 仿真器上配置 W32Time

配置 PDC 仿真器时，需要先确定一个或多个可靠的外部时间源。本例使用 NTP Pool Project（[www.pool.ntp.org](https://www.pool.ntp.org/)）提供的 NTP 服务器：


```
w32tm /config /update 
  /manualpeerlist:"0.pool.ntp.org,1.pool.ntp.org,2.pool.ntp.org" 
  /syncfromflags:manual /reliable:YES
w32tm /resync /rediscover /nowait
```


有些组织会使用路由器或交换机等本地网络设备作为时间源，而不是让 PDC 仿真器直接连接外部 NTP 服务器。只要这些网络设备本身与可靠的权威时间源保持同步，这种配置同样有效。

有关在此场景中配置 `w32time` 服务的详细信息，请参阅 [Microsoft 支持文档](http://support.microsoft.com/kb/816042)。更多时间服务相关信息可参考 [Windows Time 博客](http://blogs.msdn.com/w32time/)。

若要排查时间同步问题，*w32time* 服务会将事件记录到系统事件日志中。

```
w32tm /config /update 
  /manualpeerlist:"0.pool.ntp.org,1.pool.ntp.org,2.pool.ntp.org" 
  /syncfromflags:manual /reliable:YES
w32tm /resync /rediscover /nowait
```

命令通常也有助于故障排除。


![Sample time synchronization hierarchy](./image/2.%20Active%20Directory%20Fundamentals/httpatomoreillycomsourceoreillyimages1663331.webp)


图 2-5. 时间同步层次结构示例



> [!WARNING]
>
> 请注意，在林根域中转移 PDC 仿真器 FSMO 角色时，无论角色转入还是转出某台域控制器，都应检查并相应调整相关 DC 的 `w32time` 配置。
>
> 我们建议您考虑主动将所有可能持有 PDC 仿真器 FSMO 角色的候选服务器提前配置为与可靠的外部时间源同步。这样，在转移该角色时就无需再记住执行手动配置步骤。

#### 域和林功能级别

在 Windows Server 2003 版 Active Directory 中，Microsoft 引入了*功能级别*，扩展了早期的域模式概念。域模式只适用于域，而功能级别分别作用于域和林。与域模式类似，功能级别规定了哪些版本的 Windows Server 可以在相应域或林中充当域控制器。每个功能级别还对应一组可用功能；只有当域或林达到相应级别后，才能启用这些功能。附录 A 将进一步介绍不同功能级别所支持的功能。

功能级别可以通过“Active Directory 域和信任关系”管理单元或 Active Directory PowerShell 模块进行设置。提升功能级别前，应先确认所有 DC 的操作系统版本、复制健康状况和依赖功能。功能级别提升并非在所有版本中都绝对不可回退，但可降级的目标受到 DC 版本和已启用功能的限制：如果林或域中仍有 Windows Server 2025 DC，当前支持的最低回退级别为 Windows Server 2016；如果 DC 运行 Windows Server 2022 或更早版本，最低回退级别为 Windows Server 2008。已启用的目录功能也可能进一步限制回退。应检查可选功能对象的 msDS-RequiredForestBehaviorVersion、msDS-RequiredDomainBehaviorVersion（适用时）以及 msDS-OptionalFeatureFlags：前两者描述功能级别要求，后者中的 DISABLABLE_OPTIONAL_FEATURE 标志决定功能能否禁用。例如，已启用回收站的林不能降至 Windows Server 2008 R2 以下，但回收站本身并不阻止降至仍满足其要求的较高功能级别。已启用 32 KB 数据库页功能的林则不能通过降低功能级别回到 8 KB 模拟模式。降低 DFL 时还必须保证目标 DFL 不低于当前 FFL。参见 [MS-ADTS：Optional Features](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/9ae2a9ad-970c-4938-a6bf-9c1fdc0b8b3e)。参见 [Microsoft：Lower AD DS Domain and Forest Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/lower-domain-forest-functional-levels)。

**补充原理：PAM 可选功能与限时成员资格**

PAM（Privileged Access Management）可选功能要求至少 Windows Server 2016 林功能级别，在林范围启用且不可禁用。限时组成员资格将有效期关联到目录成员链接，而不是用户账户本身。链接的过期时间随复制传播；到期后 LDAP 不再返回该链接，而底层记录至少再经过一个 tombstone lifetime 才会清理。LDAP 使用 TTL-DN 表示限时链接，查询时可通过 LDAP_SERVER_LINK_TTL_OID 请求剩余秒数；修改链接时 TTL 为 0 表示移除有效期限制，而不是立即删除链接。参见 [MS-ADTS §3.1.1.9.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/d079eee8-1bac-4b03-86e4-506a21450905) 和 [Alternative Forms of DNs](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/92a54869-38d7-4e71-a3be-5f67a0dcdd7e)。成员关系到期后，已收到该链接的 DC 在计算有效成员资格时排除过期链接，无须等待另一条删除操作的复制。KDC 签发的 TGT 有效期也受到临时成员资格期限约束，但已经建立的访问令牌或应用会话并不会因此自动撤销；资源服务仍需管理自身会话生命周期。AD DS 的限时成员资格机制与 MIM PAM 的审批、隔离林和工作流属于不同层次；Microsoft 不建议在联网环境中新部署 MIM PAM 架构。参见 [AD DS PAM](https://learn.microsoft.com/en-us/microsoft-identity-manager/pam/privileged-identity-management-for-active-directory-domain-services) 和 [MIM PAM components](https://learn.microsoft.com/en-us/microsoft-identity-manager/pam/principles-of-operation)。

表 2-3和表 2-4列出了各种域功能级别和林功能级别( Forest Functional Level ,FFL)支持的操作系统。



表 2-3. 域功能级别

| 域模式或功能级别 | 功能级别编号 | 说明 |
| --- | ---: | --- |
| Windows 2000 混合模式 | 不适用 | 旧式兼容模式，允许 Windows NT 4.0 BDC 继续参与域环境。 |
| Windows 2000 本机模式 | 0 | Windows 2000 原生域功能级别。 |
| Windows Server 2003 过渡模式 | 1 | 用于从 Windows NT 域迁移的过渡级别。 |
| Windows Server 2003 | 2 | Windows Server 2003 域功能级别。 |
| Windows Server 2008 | 3 | Windows Server 2008 域功能级别。 |
| Windows Server 2008 R2 | 4 | Windows Server 2008 R2 域功能级别。 |
| Windows Server 2012 | 5 | Windows Server 2012 域功能级别。 |
| Windows Server 2012 R2 | 6 | Windows Server 2012 R2 域功能级别。 |
| Windows Server 2016 | 7 | Windows Server 2016 功能级别；Windows Server 2019 和 2022 没有各自独立的新功能级别，仍使用此级别。 |
| Windows Server 2025 | 10 | Windows Server 2025 域功能级别。 |

表 2-4. 林功能级别

| 林功能级别 | 功能级别编号 | 说明 |
| --- | ---: | --- |
| Windows 2000 | 0 | Windows 2000 林功能级别。 |
| Windows Server 2003 过渡模式 | 1 | 用于从 Windows NT 林迁移的过渡级别。 |
| Windows Server 2003 | 2 | Windows Server 2003 林功能级别。 |
| Windows Server 2008 | 3 | Windows Server 2008 林功能级别。 |
| Windows Server 2008 R2 | 4 | Windows Server 2008 R2 林功能级别。 |
| Windows Server 2012 | 5 | Windows Server 2012 林功能级别。 |
| Windows Server 2012 R2 | 6 | Windows Server 2012 R2 林功能级别。 |
| Windows Server 2016 | 7 | Windows Server 2016 林功能级别；Windows Server 2019 和 2022 仍使用此级别。 |
| Windows Server 2025 | 10 | Windows Server 2025 林功能级别。 |

> **当前版本兼容性说明**：不要将旧版资料中按当时 Windows Server 版本列出的兼容范围，当作当前完整的 DC 互操作性矩阵。Microsoft 当前支持的主要组合如下：

| 域控制器操作系统 | Windows Server 2012 R2 功能级别 | Windows Server 2016 功能级别 | Windows Server 2025 功能级别 |
| --- | --- | --- | --- |
| Windows Server 2025 | 不支持 | 支持 | 支持 |
| Windows Server 2022 | 支持 | 支持 | 不支持 |
| Windows Server 2019 | 支持 | 支持 | 不支持 |
| Windows Server 2016 | 支持 | 支持 | 不支持 |
| Windows Server 2012 R2 | 支持 | 不支持 | 不支持 |

Windows Server 2019 和 Windows Server 2022 使用 Windows Server 2016 功能级别。Windows Server 2025 功能级别只支持 Windows Server 2025 DC；Windows Server 2016 功能级别则支持 Windows Server 2016、2019、2022 和 2025 DC。要将 Windows Server 2025 DC 提升到现有林中，域功能级别和林功能级别都必须至少达到 Windows Server 2016。使用 Windows Server 2025 新建 AD DS 林或 AD LDS 配置集时，最低功能级别为 Windows Server 2016；此限制不应推广到早期操作系统版本。AD LDS 使用配置集功能级别，而非 AD DS 的 DFL 和 FFL。域功能级别可以高于林功能级别，但不能低于林功能级别。

参考：[Microsoft：Active Directory Domain Services Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels)、[Raise Domain and Forest Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/raise-domain-forest-functional-levels)、[MS-ADTS：DC Functional Level Values](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8f0d9838-d9f2-44b8-b018-b41b62c0580c)。

> **注意**：有关升级 Active Directory 的更多信息，请参阅《Active Directory》第 4 卷第 19 章。

##### Windows 2000 域模式

Windows 2000 Active Directory 域有两种模式：默认的混合模式（Mixed Mode）和本机模式（Native Mode）。混合模式允许早期版本的 Windows NT 服务器继续作为域控制器运行；本机模式则只支持 Windows 2000 或更高版本的域控制器。混合模式是从 Windows NT 域升级到 Active Directory 后，为兼容旧版域控制器而保留的过渡机制。

在早期 Windows NT 域中，通常由一台主域控制器（Primary Domain Controller，PDC）保存可写的账户数据库副本，并由零台或多台备份域控制器（Backup Domain Controller，BDC）保存从 PDC 复制而来的只读副本。为了兼容这些旧版域控制器，混合模式的 Active Directory 域需要指定一台且仅有一台 AD DC 承担 PDC 角色。Windows NT PDC 发生账户数据库更改时，会通知 BDC；随后 BDC 再向 PDC 请求数据库副本。通过这一机制，旧版 BDC 可以获取 Active Directory 中的用户、组和计算机账户信息。不过，复制给旧版 BDC 的对象属性数量，远少于 Active Directory 本身所维护的完整属性集。

从混合模式切换到本机模式是一个简单但单向的更改。由于这是单向更改，您应在实验室中进行测试并做好相应规划。一旦决定继续执行此过程，只需使用 Active Directory 域和信任关系管理单元连接到 DC，然后在“常规”选项卡下将模式更改为本机模式。完成此操作后，唯一的回退方法是重新安装该域的所有域控制器，并从升级前所做的备份进行还原。

> **范围说明**：这里描述的是 Windows 2000 混合模式向本机模式的历史转换规则，不应推广为所有现代域或林功能级别的通用回退规则。Windows Server 2003 及更高版本的功能级别回退条件，请参阅上文的版本兼容性与降级说明。

> [!NOTE]
>
> 除非确定该域中任何位置都不需要存在任何备份域控制器( Backup Domain Controller ,BDC)，否则切勿升级到 Windows 2000 本机模式。

混合模式与本机模式的具体区别见表 2-5。

表 2-5. 混合模式与本机模式的区别

| 操作 | Windows 2000 混合模式 | Windows 2000 本机模式 |
| ----------------- | ------------------------------------------------------------ | ------------------------------------------------------------ |
| 复制 | 主域控制器( Primary Domain Controller ,PDC) FSMO 主机向 Windows NT BDC 发送更新；同一台域控制器( Domain Controller ,DC)在与其他 Active Directory DC 通信时，其行为与普通 Active Directory DC 相同。所有 Active Directory DC 之间使用多主机复制。 | 仅允许 Active Directory DC，因此所有 DC 都使用多主机复制。 |
| NetBIOS | 无法禁用。 | 可以禁用。 |
| 组功能 | 安全组遵循 Windows NT 的嵌套限制：全局安全组只能包含本域账户，不能嵌套其他全局组或通用组；域本地安全组可以包含来自任意域或林的账户和全局组，但不能包含其他域本地组。混合模式不支持通用安全组；通讯组的嵌套规则与安全组不同，按本机模式规则处理。域本地组只能在域控制器上用于授权。不能在组类型或作用域之间转换。 | 采用 AD DS 本机模式的组嵌套规则，允许符合组作用域约束的同作用域组嵌套。域本地组可用于域成员计算机上的资源授权；通用组可以启用为安全组，并允许在满足成员资格限制时转换组类型和作用域。 |
| 帐户迁移 | 无法使用 `sIDHistory`；不能使用 `Movetree` 或 `ADMT` 将对象移入域中。 | 可以使用 `sIDHistory`。可以使用 `Movetree` 和 `ADMT`。 |

> [!NOTE]
>
> 将任意域从混合模式转换为本机模式，不会以任何方式影响其他任何域。无论转换的是根域还是子域，都没有关系，因为这样做只是移除该域向域内旧版 Windows NT BDC 复制数据的能力，并不会影响其与其他域中的 Windows 2000 域控制器进行复制和交互的能力。

> **跨卷关联**：`sIDHistory` 用于迁移期间保留旧 SID 的访问兼容性，但它不构成绕过信任边界的机制。Kerberos PAC 可以通过 `ExtraSids` 携带适用的历史 SID；跨域或跨林时，这些 SID 仍受 SID Filtering 规则约束，详见《Active Directory》第2卷第10章。

#### 组

Active Directory 支持三种组作用域（Group Scope）：*域本地（Domain Local）*、*全局（Global）*和*通用（Universal）*。各作用域的具体行为可能随域功能级别和林功能级别有所变化。除了作用域之外，组还具有类型，分为*通讯组（Distribution Group）*和*安全组（Security Group）*。组类型和组作用域是两个不同的概念。

先看组类型。通讯组的 SID 不会在登录过程中加入用户的安全访问令牌，因此不能直接用于 Windows 的标准访问控制机制。通讯组通常用于邮件或消息分发，使发送者能够一次向组内的多个用户发送邮件或即时消息。不过，对于基于 LDAP 或其他不采用标准 Windows 安全模型的应用程序，也可以由应用程序自行使用通讯组来管理访问权限。Microsoft Exchange 使用 Active Directory 通讯组表示邮件分发列表。安全组则不同：登录时，系统会根据用户的安全组成员资格构建访问令牌，将相应的组 SID 加入令牌。Exchange 同样可以将安全组用于邮件分发。

如果安全主体所属的安全组过多，组 SID 会同时影响 Kerberos 票据中的授权数据和 Windows 登录时构建的访问令牌，但这两个对象不是同一结构，也不受同一个大小限制。Kerberos 的 `MaxTokenSize` 限制 Kerberos 身份验证上下文令牌缓冲区：Windows Server 2008 R2 / Windows 7 及更早版本的默认值为 12,000 字节；Windows Server 2012 / Windows 8 及更高版本的默认值为 48,000 字节。用户的组 SID、`sIDHistory` 以及适用的声明等信息会占用 PAC 和票据空间，导致 Kerberos 票据无法装入传输协议所分配的缓冲区。另一方面，LSA 访问令牌还存在独立的组 SID 数量限制；Microsoft 文档将其列为 1,010 个组 SID。这个问题既可能影响 Kerberos，也可能影响 NTLM，不能通过增大 `MaxTokenSize` 解决。两类故障常被统称为令牌膨胀（Token Bloat），排查时应先判断问题发生在 Kerberos 票据/缓冲区，还是 LSA 创建访问令牌的阶段。参见 [Microsoft Learn：Kerberos authentication problems when a user belongs to many groups](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-problems-if-user-belongs-to-groups)。通讯列表和安全组的三种不同作用域源自 Windows NT 的历史遗留以及全局编录( Global Catalog ,GC )的引入。全局组和域本地组是 Windows NT 组的直接继承者；这些组的成员身份只能从创建它们的域中的域控制器( Domain Controller ,DC )上获取。通用组的成员身份既可以从创建它们的域中的域控制器上获取，也可以从林中的所有全局编录上获取。通用组和全局组可用于林中或信任域中任何资源的访问控制列表( Access Control List ,ACL )中。域本地组只能用于创建它们的域中的 ACL。

为了帮助你全面了解组在 Active Directory 中的工作方式，本节将说明以下内容：

- 每种组类型可以包含哪些安全主体
- 如何跨域边界嵌套组
- 在不同组作用域之间转换时有哪些可用选项

首先，我们来看看域内组嵌套受哪些规则约束。表 2-6 显示了哪些类型的组可以嵌套在其他类型的组中。

表 2-6. 基于组作用域（Group Scope）和组类型（Group Type）的嵌套限制

| 外层组作用域 | 外层组类型 | 成员组：域本地通讯组 | 成员组：域本地安全组 | 成员组：全局通讯组 | 成员组：全局安全组 | 成员组：通用通讯组 | 成员组：通用安全组 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 域本地 | 通讯组 | 是 | 是 | 是 | 是 | 是 | 是 |
| 域本地 | 安全组 | 是 | 是 | 是 | 是 | 是 | 是 |
| 全局 | 通讯组 | 否 | 否 | 是 | 是 | 否 | 否 |
| 全局 | 安全组 | 否 | 否 | 是 | 是 | 否 | 否 |
| 通用 | 通讯组 | 否 | 否 | 是 | 是 | 是 | 是 |
| 通用 | 安全组 | 否 | 否 | 是 | 是 | 是 | 是 |

此表按支持通用组的原生模式规则展示嵌套关系。Windows 2000 混合模式不支持通用组，安全组嵌套也受到额外限制；分发组的嵌套规则与安全组不同，不能将本表不加区分地套用于混合模式域。 |

尽管此表已经足够清晰，但还需要考虑另一个复杂因素：跨域组成员身份( Cross-Domain Group Membership )。

##### 补充原理：组作用域与跨域资源授权

组作用域描述成员可以来自哪里、该组可以在哪些资源范围内用于授权，以及允许的嵌套关系。它不是对象在 LDAP 查询中是否可见的开关。

| 作用域 | 常见允许的成员来源 | 用于资源授权的范围 |
| --- | --- | --- |
| Global | 本域账户、本域全局组 | 本林及信任该域的适用资源域 |
| Universal | 同一林中的账户、全局组、通用组 | 本林及适用的信任林 |
| Domain Local | 本林及受信任域中的适用主体、本域域本地组 | 定义该组的域中的资源 |

默认 Builtin 容器中的内置本地组具有特殊作用域与固定类型，不应机械地视为可自由转换的普通组。

![多域环境中组作用域与资源授权](./image/diagrams/ad-group-scope-authorization.svg)

*补充示意图：账户域中的用户加入本域全局组；多个域的角色组可汇集为林内通用组；资源域的域本地组承担资源授权。箭头表示成员关系或 DACL 授权关系，不是票据传递。*

AGDLP（Accounts → Global groups → Domain Local groups → Permissions）与 AGUDLP（Accounts → Global → Universal → Domain Local → Permissions）是便于组织角色和资源授权的常见管理模型，并非 AD 协议要求每次访问必须经过的固定流程。只有跨域汇集角色等实际需求存在时，才需要额外考虑通用组层次。

例如，财务域中的 Alice 与销售域中的 Bob 可以各自加入本域的报表读取角色组，再通过林内通用组汇集，最后由资源所在域的域本地组承接文件读取规则。目录服务维护这些组的成员关系；KDC 与目标系统在适用阶段根据安全组及资源域规则处理授权信息；实际读取文件时仍由有效令牌和文件的安全描述符决定结果。

member 是常见的组正向成员链接，memberOf 表达对应的直接反向关系；后者不等于递归嵌套组全集，也不包括通过 primaryGroupID 表达的主要组。`tokenGroups` 等构造属性可以提供展开后的适用安全组 SID 信息，但它既不是某台资源服务器上现存的完整访问令牌，也不是 Kerberos PAC。PAC 是 Kerberos 票据携带的授权数据；Windows 在验证票据并建立登录安全上下文时，再结合账户和本机安全信息构建访问令牌。访问令牌还可能包含本地组、登录 SID、特权及其他限制信息。PAC 与访问令牌的关系见《Active Directory》第2卷第10章。

参考：[Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups)、[User Security Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/security-properties)。

##### 跨域组成员资格

各类组的成员资格限制见表 2-7 和表 2-8。需要注意，通用组虽然可以包含来自不同域的成员，但不能跨越林的边界。其成员必须来自同一个林。

表 2-7. 基于组作用域的组成员身份限制

| 组作用域 | 成员用户/计算机：同一域 | 成员用户/计算机：其他域 | 成员域本地组：同一域 | 成员域本地组：其他域 |
| --- | --- | --- | --- | --- |
| 域本地组 | 是 | 是 | 是 | 否 |
| 域全局组 | 是 | 否 | 否 | 否 |
| 通用组 | 是 | 是 | 否 | 否 |

表 2-8. 基于域的组成员身份限制

| 组作用域 | 成员全局组：同一域 | 成员全局组：其他域 | 成员通用组：同一域 | 成员通用组：其他域 |
| --- | --- | --- | --- | --- |
| 域本地组 | 是 | 是 | 是 | 是 |
| 域全局组 | 是 | 否 | 否 | 否 |
| 通用组 | 是 | 是 | 是 | 是 |

> **说明**：表中的“其他域”对全局组和通用组而言，指同一林中的其他域；域本地组则可以包含来自受信任域或林的适用账户和全局组。通用组只能包含同一林中的账户、全局组和通用组，不能跨林嵌套。

表 2-7 和表 2-8 应与表 2-6 结合使用。通常可以先根据表 2-6 确定组能够包含哪些类型的成员，再查阅表 2-7 和表 2-8，确认这些成员是否可以来自其他域。

##### 组的转换

组转换受到现有成员资格、组类型和组作用域的限制。转换后，组中的成员仍必须符合新类型和新作用域的成员资格规则；如果现有成员不符合这些规则，转换就无法完成。具体限制如下：

- 安全组( Security Group )可以转换为分发组( Distribution Group )。
- 分发组可以转换为安全组。
- 域本地组( Domain Local Group )可以转换为通用组( Universal Group )，前提是该域本地组尚未成为另一个域本地组的成员。
- 域全局组( Domain Global Group )可以转换为通用组，前提是该域全局组不包含任何其他域全局组。
- 通用组可以转换为域全局组，前提是组中的所有成员均为该组原先所在域中的用户。
- 通用组可以转换为域本地组。

> **注意**：将通讯组转换为安全组的好处显而易见：你可以将该组用于 Windows 安全目的。而将安全组转换为通讯组的好处通常不那么明显。这种转换最有用的一点是，你可以安全地禁用一个安全组，以验证它是否被用于 Windows 安全用途。

以前，如果你不知道某个组是否被用于 Windows 安全用途，你只能删除它，并期望不会出问题。如果真出了问题，你就得设法恢复该组，或者想办法使用一个新组。现在，你只需将该组转换为通讯组；如果出了问题，只需再将组改回安全组，就能恢复原有的功能。

### 2.3 本章小结

本章介绍了 Active Directory 的主要结构和部分内部机制，包括域（Domain）、域树（Domain Tree）、林（Forest）、组织单位（Organizational Unit，OU）、全局编录（Global Catalog，GC）、FSMO 角色，以及域和林功能级别。随后，本章进一步说明了组的类型、作用域、成员资格和嵌套规则，以及不同域模式和功能级别下可用的功能。

掌握这些基础概念后，下一章将介绍管理 Active Directory 时常用的工具及其用途。

---

## 第 3 章 Active Directory 管理工具

Windows 已内置大量用于管理 Active Directory 的工具。不过，如果不了解每种工具的适用场景，就很难判断应该使用哪个控制台完成具体任务。更复杂的是，有些管理操作根本没有图形用户界面（Graphical User Interface，GUI），需要管理员自行找到合适的命令行工具或 PowerShell 命令。

本章将概述 Active Directory 提供的各类管理工具，帮助你了解不同任务通常应使用哪些工具。后续章节会根据具体操作介绍相应的图形界面工具和命令行工具。本章不再重复讲解其他章节已经详细介绍过的工具，而会在需要时指向相应章节。

> [!NOTE]
>
> **版本说明：** 本章的界面截图、菜单名称和操作路径主要来自 Windows Server 2012/2012 R2 时代。ADAC、ADUC、ADSI Edit 和 LDP 等管理工具在后续 Windows Server 版本中仍可通过相应 RSAT/AD DS 管理工具组件使用，但界面细节、安装方式和可用功能会随客户端及服务器版本变化。涉及具体版本的功能、命令和限制均以文中标注的版本为准；不要将旧版截图或旧版 BPA 检查项当作当前版本的完整说明。

### 3.1 管理工具

Windows 2000 首次提供了多种 Microsoft 管理控制台（Microsoft Management Console，MMC）管理单元，可通过图形界面管理 Active Directory 的大部分内容。此后，这些管理单元不断改进，但传统的 Active Directory 管理界面整体变化不大。Windows Server 2008 R2 引入了新一代管理工具——Active Directory 管理中心（Active Directory Administrative Center，ADAC）。Windows Server 2012 又对 ADAC 进行了改进，增加了功能并提升了性能。

对于当前受支持的 Windows 管理工作站，AD DS 管理工具通过远程服务器管理工具（Remote Server Administration Tools，RSAT）提供。在 Windows Server 上，可使用 `Install-WindowsFeature RSAT-AD-Tools -IncludeAllSubFeature` 安装；在 Windows 10/11 客户端，可通过“设置”中的“可选功能”安装，也可运行 `Add-WindowsCapability -Online -Name Rsat.ActiveDirectory.DS-LDS.Tools~~~~0.0.1.0`。安装后，ADAC、ADUC、ADSI Edit 和 LDP 等工具是否出现，取决于所安装的组件和系统版本。具体安装方式参见 Microsoft 的 [RSAT 安装说明](https://learn.microsoft.com/en-us/windows-server/administration/install-remote-server-administration-tools)。

ADAC 首次随 Windows Server 2008 R2 引入，Windows Server 2012 对其进行了明显增强。ADAC 与传统 MMC 管理单元 Active Directory 用户和计算机（ADUC）至今仍并存，两者的功能覆盖不同。本章分别介绍两种工具，并说明各自适用的管理任务。

#### Active Directory 管理中心( Active Directory Administrative Center ,ADAC)

Active Directory 管理中心是 Microsoft 提供的新一代图形管理工具。首个版本随 Windows Server 2008 R2 发布，也包含在 Windows 7 的远程服务器管理工具（Remote Server Administration Tools，RSAT）中。初始版本存在一些功能和体验方面的不足，Microsoft 在 Windows Server 2012 以及 Windows 8 的 RSAT 中修正了其中许多问题。

ADAC 与传统图形管理工具的一个重要区别在于，它建立在 Windows PowerShell 之上。在 ADAC 中执行管理操作时，控制台会调用 Windows PowerShell Active Directory 模块中的相应 cmdlet；这些 cmdlet 再通过目标服务器上的 Active Directory Web Services（ADWS）与目录服务通信。ADWS 随 Windows Server 2008 R2 及更高版本的 AD DS/AD LDS 角色安装，默认使用 TCP 9389。若需管理 Windows Server 2003 SP2、Windows Server 2003 R2 SP2 或 Windows Server 2008 SP1/SP2 上的目录实例，当时可在目标服务器安装独立的 Active Directory Management Gateway Service（KB968934），由它提供与 ADWS 兼容的服务接口。该网关服务是面向旧版系统的兼容组件，不会把 ADAC 或 Active Directory PowerShell 模块安装到旧服务器上；管理端仍需安装相应 RSAT。第 9 章将进一步介绍 ADWS 及其在目录管理中的作用。

图 3-1 标注了 ADAC 界面的主要区域，包括导航窗格（Navigation Pane）和任务窗格（Task Pane）等。本节不再逐项介绍如何通过右键菜单和上下文操作管理对象，而是重点说明 ADAC 中一些不太直观、但值得了解的功能。




![Active Directory Administrative Center diagram](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663332.webp)


图 3-1. Active Directory 管理中心示意图

##### PowerShell 历史记录

Windows Server 2012 版 ADAC 新增了 PowerShell 历史记录功能，可以显示你在控制台中执行操作时实际调用的 PowerShell 命令。这对学习 PowerShell 很有帮助：你可以先通过图形界面完成任务，再查看对应的命令，并以此为基础编写自动化脚本。




![The PowerShell History pane](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663333.webp)


图 3-2. PowerShell 历史记录窗格

图 3-2 展示了 PowerShell 历史记录窗格，其中记录了创建 `North America` OU，并将一个用户对象移动到该 OU 的操作。你可以使用左侧的加号和减号按钮展开或折叠 cmdlet 的详细信息。工具栏中的“复制”按钮可以将命令复制到剪贴板，方便后续在脚本中重用。

如果要查看 ADAC 执行的所有只读 PowerShell 调用，可以勾选“显示全部”（见图 3-2 右上角）。例如，搜索操作所调用的命令也会显示出来。该选项默认关闭，因为启用后可能产生大量记录。

##### 全局搜索

ADAC 的全局搜索功能既可以用于查找 Active Directory 对象，也可以帮助你理解 LDAP 搜索过滤器。打开导航窗格中的“全局搜索”节点后，可以通过图形界面构建查询条件，也可以直接输入 LDAP 过滤器。

要通过图形界面添加查询条件，单击搜索框右侧的下拉箭头，展开搜索条件区域，如图 3-3 所示。“添加条件”按钮会列出多种常见条件；继续向下滚动，还可以选择其他常用的 Active Directory 属性。




![Global Search filter builder](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663334.webp)


图 3-3. 全局搜索过滤器生成器

构建查询后，可以单击“转换为 LDAP”选项（见图 3-3 左上角），查看对应的 LDAP 过滤器。图 3-4 展示了一个示例：搜索已启用但当前处于锁定状态的用户账户。你可以将生成的过滤器复制到剪贴板，稍作修改后再次使用，也可以将其用于其他 LDAP 搜索工具。




![Global Search LDAP filter view](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663335.webp)


图 3-4. 全局搜索 LDAP 过滤器视图

全局搜索界面还提供了几个值得注意的选项。首先是右上角的“范围”下拉菜单，你可以在其中选择要搜索的域，或将全局编录（Global Catalog，GC）作为搜索目标，以查询整个林。需要注意，对于其他域中的对象，全局编录只保存部分属性集（Partial Attribute Set，PAS）中的属性副本；它适合林范围内的对象定位和基于 PAS 属性的查询，但不能据此假定对象的所有属性都可在 GC 中读取。若要读取其他域对象的完整属性，应连接到该对象所属域的域控制器。带有软盘图标的按钮用于保存查询，之后可以直接在 ADAC 中重新使用，无需再次构建。

> [!NOTE]
>
> 如果在“转换为 LDAP”视图中输入自定义 LDAP 筛选器，则无法保存此查询以供日后使用。只有使用条件生成器构建的查询才能保存以供日后使用。

##### 多域支持

与 Active Directory 用户和计算机（Active Directory Users and Computers，ADUC）相比，ADAC 的一个优势是能够在同一控制台中管理林内的多个域。不过，添加域的入口并不十分明显：在导航窗格的空白处单击右键，然后选择“添加导航节点”。

在“添加导航节点”对话框的右下角（见图 3-5），单击“连接到其他域”，然后输入要管理域的完全限定域名（Fully Qualified Domain Name，FQDN）。




![Add Navigation Nodes dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663336.webp)


图 3-5. 添加导航节点对话框

> [!NOTE]
>
> 还可以使用“添加导航节点”屏幕将组织单位( Organizational Unit ,OU)固定到导航窗格。

##### 可扩展性

如果你使用过 Active Directory 用户和计算机（ADUC），可能已经了解如何为其添加列或扩展属性选项卡。ADAC 并未提供同样的扩展机制。为 ADUC 注册的扩展属性页会显示在 ADAC 对象属性窗口的“扩展”区域中，如图 3-6 所示。其中尤其值得关注的是“安全性”和“属性编辑器”选项卡，因为 ADAC 的其他位置没有提供完全相同的入口。




![Extensions section of an object in ADAC](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663337.webp)


图 3-6. ADAC 中对象的扩展部分

#### Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC )

ADUC 自 Windows 2000 起便已提供。图 3-7 展示的是 Windows Server 2012 中的版本。对于有经验的 Active Directory 管理员而言，ADUC 的界面可能已经非常熟悉，因为它在十多年间并未发生太大变化。即使 Microsoft 引入了 ADAC，ADUC 仍然是许多管理员日常使用的主要工具。你可以从控制面板或开始菜单的“管理工具”中启动 ADUC，也可以直接运行 `dsa.msc`。

![Active Directory Users and Computers (Windows Server 2012 version)](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663338.webp)

图 3-7. Active Directory 用户和计算机（Windows Server 2012 版本）

ADUC 主要用于管理用户和组，也适合搜索、浏览目录以及维护 OU 等目录层次结构。它还提供了一些其他实用功能，但对于超出这些范围的管理任务，通常有更合适的工具。本节不会逐步讲解对象的创建和编辑过程，而是介绍一些有助于充分利用 ADUC 的功能和技巧。

在 ADUC 中查找某项对象管理功能时，通常可以先查看右键菜单。ADUC 会根据当前选中的目录位置以及你的权限，动态显示可用的创建和管理操作。查看对象属性时，如果你没有权限修改某个属性，ADUC 也会将相应文本框或控件设为只读。例如，图 3-8 中的管理员无权修改用户账户的电子邮件属性，因此该字段被显示为只读。

![Dynamically disabling fields based on permissions](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663339.webp)

图 3-8. 基于权限动态禁用字段

##### 高级功能

默认情况下，ADUC 不会显示全部管理功能。要查看这些功能，需要在“查看”菜单中启用“高级功能”。启用后，目录中会显示更多容器，对象属性窗口也会出现额外的选项卡。比较图 3-8 和图 3-9，可以看到启用高级功能后，用户账户属性中增加了哪些选项。

![User properties with Advanced Features enabled](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663340.webp)

图 3-9. 启用高级功能后的用户属性

其中尤其值得关注的是“安全性”（Security）和“属性编辑器”（Attribute Editor）选项卡。图 3-10 展示了安全性选项卡中的权限编辑界面，其操作方式与管理文件系统权限的界面类似。第 16 章将详细介绍 Active Directory 权限管理。属性编辑器选项卡则允许你查看对象的全部属性，包括那些没有显示在常规属性页中的属性。本章后面的 ADSI Edit 小节还会进一步介绍属性编辑器。

![The ACL editor on the Security tab](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663341.webp)

图 3-10. 安全选项卡上的 ACL 编辑器

##### 保存的查询

如果你经常需要查找同一类目录对象，保存的查询功能会很有用。它可以创建目录的自定义“视图”，并由 ADUC 在不同会话之间保留。要创建查询，右键单击“保存的查询”节点（见图 3-7 左上角），然后选择“新建”→“查询”。

![New Query dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663342.webp)

图 3-11. 新建查询对话框

在“新建查询”窗口（图 3-11）中，需要指定查询名称、查询根（Query Root）以及用于筛选目标对象的 LDAP 过滤器。查询根用于确定搜索的起点。默认情况下，搜索范围是整个域；你也可以单击“浏览”，将查询限定在某个 OU 内。

要构建搜索条件，单击“定义查询”。如图 3-12 所示，ADUC 提供了图形化过滤器生成器，因此即使不熟悉 LDAP 过滤器语法，也可以构建常见查询。如果预定义模板不符合需求，可以在窗口顶部的“查找”下拉列表中切换对象类型，或选择“自定义搜索”并直接输入 LDAP 过滤器。第 7 章将详细介绍 LDAP 过滤器的构建方法。

![LDAP filter builder](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663343.webp)

图 3-12. LDAP 筛选器生成器

保存的查询定义保存在本地计算机上，因此在另一台计算机上打开 ADUC 时，不会自动看到这些查询。你可以右键单击某个已保存的查询，选择“导出查询定义”，将其保存为 XML 文件；之后便可在其他计算机上导入该文件，或与同事共享。

##### 控制拖放移动

ADUC 还支持通过拖放操作，将对象或整个对象层次结构移动到目录中的新位置。底层的 LDAP 操作由 ADUC 自动完成。不过，这项功能也有风险：管理员可能在无意中移动对象。为降低误操作的概率，Microsoft 在后续版本的 ADUC 中加入了一些防护措施。

其中一项防护措施是在移动对象前显示确认对话框，提醒管理员注意移动操作可能带来的风险（图 3-13）。但如果管理员习惯性地直接单击“确定”，警告本身就很难发挥作用。为避免误操作，还可以在 Active Directory 中设置相应选项，完全禁用 ADUC 的拖放移动功能。




![Drag-and-drop move object confirmation](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663344.webp)


图 3-13. 拖放移动对象确认

要了解如何禁用拖放移动，请参阅 Microsoft 知识库文章 [827687](http://support.microsoft.com/kb/827687)。你需要使用 ADSI Edit 进行更改；如果你还不熟悉此工具，请参阅下一节中关于 ADSI Edit 的讨论。

##### 任务板

ADUC 是 Microsoft 管理控制台（Microsoft Management Console，MMC）的一个管理单元（Snap-in），因此也支持 MMC 的任务板（Taskpad）功能。任务板可以为 ADUC 创建自定义视图，只显示一组经过筛选的管理任务。这种方式适合为帮助台人员或负责特定 OU 的受委派管理员提供简化的管理控制台。

要创建任务板，先启动一个新的 MMC 控制台（“开始”→“运行”→`mmc.exe`），然后添加 ADUC 管理单元。选择“文件”→“添加/删除管理单元”，在左侧列表中找到“Active Directory 用户和计算机”，再单击“添加”。完成后，在希望作为任务板起点的位置单击右键，选择“新建任务板视图”（见图 3-14）。




![Context menu in ADUC](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663345.webp)


图 3-14. ADUC 中的上下文菜单

完成向导中的自定义后，记得通过“文件”→“保存”保存 MMC 控制台。如果只希望创建一个从指定 OU 开始、其他功能与普通 ADUC 相同的简化控制台，可以使用“从这里新建窗口”选项（见图 3-14）。保存生成的 MMC 文件后，每次打开它，ADUC 都会从指定位置开始显示。对于需要为初级管理员或技术人员提供简化视图的场景，这种方式尤其方便。不过，任务板只改变 MMC 的界面呈现，不会创建新的安全边界，也不会限制用户通过其他工具访问目录。实际授权仍由目录对象和容器上的 ACL 及委派权限决定；不能只依赖保存的 MMC 控制台文件限制管理员的操作范围。

#### ADSI Edit

ADSI Edit 是一款历史较久的 Active Directory 管理工具，最初属于早期 Windows 资源工具包（Resource Kit）。如今，它已包含在 Active Directory 相关的远程服务器管理工具（Remote Server Administration Tools，RSAT）中。你可以从控制面板的“管理工具”中启动它，也可以直接运行 `adsiedit.msc`。

ADSI Edit 的主要优势在于，它能够以较为直观、可读的形式显示目录对象的属性，并允许你像使用 ADUC 或 ADAC 一样浏览目录、定位对象。它还提供图形界面，可用于查看和编辑配置命名上下文（Configuration Naming Context）中的数据。

需要注意，ADSI Edit 是直接操作目录数据的低层工具，不会像某些管理向导那样替管理员完成业务规则检查。错误地修改对象属性、命名上下文或安全描述符，可能影响目录服务的正常运行。执行写入前，应确认连接的服务器和目标对象 DN，了解目标属性的语义及约束，并准备好相应的恢复方案；日常用户、组和 OU 管理应优先使用适合该任务的标准管理工具。

首次启动 ADSI Edit 时，需要先选择“操作”→“连接到”。在图 3-15 所示的“连接设置”对话框中，可以从“选择已知命名上下文”下拉列表中选择要连接的命名上下文（Naming Context）。如果要连接 AD LDS 实例，也可以直接输入该实例中命名上下文的可分辨名称（Distinguished Name，DN）。此外，还可以指定要连接的域控制器（Domain Controller，DC）或 AD LDS 服务器，或者让 ADSI Edit 自动选择服务器。“高级”按钮则允许你连接到全局编录（Global Catalog，GC），或指定用于绑定的其他凭据。




![ADSI Edit Connection Settings](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663346.webp)


图 3-15. ADSI Edit 连接设置

连接后，您可以像使用任何其他工具一样浏览结构。要查看对象的属性，请右键单击该对象，然后单击“属性”。您将看到类似于 图 3-16 的对话框。




![ADSI Edit Attribute Editor with Filter menu](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663347.webp)


图 3-16. 带筛选器菜单的 ADSI Edit 属性编辑器

> [!NOTE]
>
> 从技术上讲，你应该能够使用 ADSI Edit 连接到第三方 LDAP 服务器并对其进行管理，但根据我们的经验，这通常效果不佳。

图 3-16 中还显示了“筛选”按钮的菜单。通过这些选项，可以限制属性列表的显示范围，使 ADSI Edit 的输出更易于查看。各选项的含义如下：

- **仅显示有值的属性**

  筛选列表，仅显示已填充数据的属性。

- **仅显示可写属性**

  仅显示 Active Directory 根据当前用户的权限判断为可写的属性。

- **显示属性：必需**

  显示架构中标记为对象类（例如 user）必需（必须填充）的属性。

- **显示属性：可选**

  显示架构中标记为对象类（例如 user）可选（无需填充）的属性。

- **显示只读属性：构造**

  显示由 Active Directory 在查询时动态计算的属性。

- **显示只读属性：反向链接**

  显示链接属性关系中的反向链接。反向链接属性由 Active Directory 根据正向链接构造，不能直接修改。例如，在组成员关系中，组对象上的 `member` 属性可以修改，而用户对象上的反向链接属性 `memberOf` 则不能直接更改。

你也可以通过“安全性”选项卡编辑对象的 ACL。ADSI Edit 使用的 ACL 编辑器与 ADUC 和 ADAC 中的界面相同。右键单击用户对象时，还可以选择重置密码；在管理 AD LDS 实例时，这一操作尤其方便。此外，你还可以通过上下文菜单删除、移动或创建对象。与 ADUC 不同，ADSI Edit 不支持通过拖放来移动对象。

与直接使用 LDAP 命令相比，通过 ADSI Edit 创建对象可能更方便，但整个过程仍不算直观。单击“创建”后，ADSI Edit 会列出根据当前架构和所选位置允许创建的对象类。选择对象类后，需要为该类定义的必需属性填写值；在最后一步，还可以通过“更多属性”按钮设置可选属性。

ADSI Edit 还提供 LDAP 查询功能。右键单击相应节点，选择“新建”→“查询”即可打开查询界面。你既可以输入原始 LDAP 查询，也可以使用 Windows LDAP 查询生成器，通过图形界面构建搜索条件。

#### LDP

有时，排查目录问题最直接的方法是查看底层数据本身，而不是依赖图形工具提供的抽象界面。Microsoft 从 Windows 2000 起便提供了名为 LDP 的工具。LDP 最初包含在 Windows Resource Kit Tools 中，后来成为 Active Directory RSAT 工具的一部分。你可以使用 LDP 连接到 LDAP 服务器，包括非 Microsoft 平台上的 LDAP 服务，并执行搜索、查看和修改操作。

开始菜单中可能没有 LDP 的快捷方式，但可以在命令提示符或“运行”对话框中输入 `ldp` 启动它。启动后，需要先连接到域控制器（Domain Controller，DC）、AD LDS 实例或其他 LDAP 服务器。依次选择 Connection→Connect，打开图 3-17 所示的 Connect 对话框。如果要建立受 TLS 保护的 LDAP 连接，请勾选 SSL 选项，并将端口设置为 636。




![LDP Connect dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663348.webp)


图 3-17. LDP Connect 对话框

连接成功后，LDP 会显示 RootDSE 中可匿名读取的目录服务信息。若要读取目录中的其他数据，通常需要先进行身份验证。选择 Connection→Bind，即可打开图 3-18 所示的 Bind 对话框。




![LDP Bind dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663349.webp)


图 3-18. LDP Bind 对话框

Bind 对话框中提供了多个选项可供选择。具体而言，绑定类型包括：

- **Bind as currently logged on user**

  该选项会传递你当前的凭据。如果你登录所使用的域账户在目标服务器/目录上具有足够的权限，通常可以选择此默认选项。

- **Bind with credentials**

  该选项允许你指定另一组账户凭据来绑定到服务器。如果当前登录账户没有足够的权限，可以使用具备相应访问权限的账户进行连接。

- **Simple bind**

简单绑定（Simple Bind）是许多 LDAP 应用程序支持的认证方式，但它本身不提供凭据保护。如果连接未使用 TLS（例如 LDAPS），绑定时提交的用户名和密码就可能以未加密形式在网络上传输。现代 AD DS 环境还可能要求 LDAP signing；当域控制器拒绝未签名的简单绑定时，LDP 会返回 `Strong Authentication Required`。需要区分：LDAP signing 用于保护 LDAP 消息完整性，并不等同于加密；要保护简单绑定中的凭据，应使用 TLS 保护的连接。AD DS 的 LDAPS 使用 TCP 636，全局编录的 LDAPS 使用 TCP 3269。LDP 对话框中的 SSL 选项沿用旧称，现代协议应称为 TLS。有关签名要求，参见 Microsoft 的 [LDAP signing 配置说明](https://learn.microsoft.com/en-us/windows-server/identity/manage-ldap-signing-group-policy)。

在本节的示例中，使用默认选项“以当前登录用户身份绑定”（Bind as currently logged on user）即可。绑定完成后，LDP 会在右下角的信息窗格中显示结果。成功的绑定操作可能产生如下输出：




```
0 = ldap_set_option(ld, LDAP_OPT_ENCRYPT, 1)
res = ldap_bind_s(ld, NULL, &NtAuthIdentity, NEGOTIATE (1158)); // v.3
    {NtAuthIdentity: User='NULL'; Pwd=<unavailable>; domain = 'NULL'}
Authenticated as: 'COHOVINES\briandesmond'.
-----------
```


绑定尝试失败可能会生成多种不同类型的错误，具体取决于失败原因。如果是凭据错误，你可能会收到类似于以下内容的错误：




```
res = ldap_simple_bind_s(ld, 'BadUsername', <unavailable>); // v.3
Error <49>: ldap_simple_bind_s() failed: Invalid Credentials
Server error: 80090308: LdapErr: DSID-0C0903C5, comment: AcceptSecurityContext 
  error, data 52e, v23f0
Error 0x80090308 The token supplied to the function is invalid
-----------
```


绑定到目录后，就可以开始利用 LDP 的功能了。如果你只是想浏览目录并找到所需的对象，请转到“视图”→“树”，然后输入或选择要从中浏览的根。LDP 将在屏幕左侧构建一棵可浏览的树。




![LDP main view](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663350.webp)


图 3-19. LDP 主视图

若要查看对象的属性，请双击该对象。图 3-19 显示了双击用户对象后的输出。可以看到，LDP 以原始格式显示对象的所有属性。LDP 还会在某些属性旁边提供有用的提示。例如，`userAccountControl` 属性是一个位掩码，用于控制给定对象的多个设置。在图 3-19 中，LDP 解码值(`0x10200`)，并告诉你该对象是普通(已启用)帐户，且配置为密码永不过期。

如果你的目录很大，或者你确切知道要查找什么，可以单击“浏览”→“搜索”，向目录发出轻型目录访问协议( Lightweight Directory Access Protocol ,LDAP )查询。图 3-20 显示了为名为 *COHO-CHI-ADC01* 的计算机构造搜索的过程。你需要指定希望搜索返回的属性，也可以输入星号(*)，以返回所有属性。还可以通过“选项”按钮控制许多高级搜索选项，如排序、超时以及特殊 LDAP 控件的使用。我们将在第 7 章深入讨论活动目录( Active Directory ,AD)搜索时，讨论其中许多选项。




![LDP Search dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663351.webp)


图 3-20. LDP 搜索对话框

若要更改对象，请在 LDP 左侧的树中右键单击该对象，然后单击“修改”。输入属性名称和值，然后单击“Enter”按钮，即可一次修改一个或多个属性，如图 3-21 所示。在图 3-21 中，我们将用户账户( User Account )上的 `title` 属性更改为 `Author`。

操作类型的选择很重要，而且可能有点令人困惑。如果要更新普通属性，请使用“替换”操作。如果要向多值属性( Multivalued Attribute )追加值，请使用“添加”操作。最后，如果要清除属性或从多值属性中删除特定值，请使用“删除”操作。准备好提交更改后，单击“运行”。




![LDP Modify dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663352.webp)


图 3-21. LDP 修改对话框

如果修改成功，LDP 将报告成功，并输出类似以下内容：




```
***Call Modify...
ldap_modify_s(ld, 'CN=Brian Desmond,OU=People,DC=cohovines,DC=com',[1] attrs);
Modified "CN=Brian Desmond,OU=People,DC=cohovines,DC=com".
-----------
```


如果修改失败，LDP 将提供错误代码，你可以重新提交请求。

LDP 还提供许多其他实用功能，例如删除对象或对象树（Browse→Delete）、重命名对象（Browse→Modify DN）、创建子对象（Browse→Add Child）、查看复制元数据（Browse→Replication→Replication Metadata Descriptor，或右键单击对象并选择 Advanced→Replication Metadata），以及查看对象的 ACL（访问控制列表，Access Control List；也称安全描述符，Security Descriptor）（Browse→Security→Security Descriptor，或右键单击对象并选择 Advanced→Security Descriptor）。第 21 章将进一步介绍如何使用 LDP 查看安全描述符。

LDP 是一款功能强大的工具，几乎可以用于执行 LDAP 目录中的所有常见操作。要充分发挥它的作用，有时需要对 LDAP 协议有较深入的理解。不过，当你需要查看原始目录数据，或希望绕过图形管理工具提供的抽象层直接操作目录时，LDP 是非常实用的选择。

### 3.2 自定义活动目录管理单元

ADAC 不支持以这种方式自定义控制台中显示的数据，而 ADUC 等传统管理单元则具有较强的可扩展性。常见的扩展方式之一，是在界面中显示其他属性，包括管理员自行添加的属性。例如，假设你在 Active Directory 架构（Active Directory Schema）中新增了一个名为 `myCorp-LanguagesSpoken` 的属性，希望在 ADUC 中显示它，以便管理员查看用户掌握的语言。传统管理单元（例如 ADUC 和 Active Directory 站点和服务）可以通过修改 Active Directory 中的相关属性进行自定义。此外，还可以使用 Windows 脚本宿主（Windows Script Host，WSH）、Visual Basic（VB）或其他支持 COM 的语言扩展管理单元功能。

本节将介绍 Active Directory 管理单元使用的相关组件，以及如何修改它们以满足特定需求。这些组件包括：

- **显示说明符( Display specifiers )**

  活动目录中包含本地化用户界面信息的对象

- **属性页( Property pages )**

  用于显示信息的选项卡式对话框

- **上下文菜单( Context menus )**

  右键单击某个对象(例如用户)后显示的菜单

- **图标( Icons )**

  查看特定类时显示的图像

- **显示名称( Display names )**

  为属性和类显示的易读名称(例如"姓氏")

- **创建向导( Creation wizard )**

  用于创建对象的向导界面

#### 显示说明符( Display Specifier )

显示说明符（Display Specifier）是存储在 Active Directory 中的一类对象，用于定义管理单元如何显示和管理特定对象类。它们保存在配置命名上下文（Configuration Naming Context）的 `DisplaySpecifiers` 容器下。该容器中为每种受支持的区域设置（Locale）分别建立一个子容器，路径示例如下：

```
LDAP://cn=409,cn=DisplaySpecifiers,cn=Configuration,dc=mycorp,dc=com
```

上面的路径指向美国英语区域设置（LCID `0x0409`）对应的显示说明符容器。若要为其他区域设置创建或管理显示说明符，需要使用相应的十六进制 LCID 创建子容器，并在其中放置对应的显示说明符对象。例如，英国英语的 LCID 为 `0x0809`（十进制 2057），法语（法国）的 LCID 为 `0x040C`（十进制 1036）。管理应用选择哪个显示说明符容器，取决于其使用的界面语言和相应的 LCID。不要将注册表路径 `HKLM\SYSTEM\CurrentControlSet\Control\ContentIndex\Language` 当作 Active Directory 管理界面的区域设置来源；该路径属于 Windows Search 的语言组件配置，与 Display Specifiers 的 LCID 选择不是同一机制。定位实际显示说明符时，应先通过 RootDSE 读取 `configurationNamingContext`，再按目标 LCID 的十六进制表示选择相应容器。按区域设置分别提供显示说明符，可以让不同地区的客户端使用本地化界面。

每个区域设置容器中都包含一组 `displaySpecifier` 对象，其名称通常采用 `ObjectClass-Display` 的形式。例如，`user` 类对应 `User-Display` 对象，`computer` 类对应 `Computer-Display` 对象。若要为某种语言自定义特定对象类的界面，只需修改相应区域设置容器中该 `displaySpecifier` 对象的相关属性。

来看一个简单示例。每个 `displaySpecifier` 对象都包含 `classDisplayName` 属性。假设我们使用 Support Tools 中的 ADSI Edit 打开 `Group-Display` 对象，并将该属性的值从 `Group` 改为 `Moose`。在 ADUC 中右键单击容器时，上下文菜单通常会提供创建用户、组和 OU 等对象的选项。修改并重新打开 ADUC 后，菜单中的“组”便会显示为 *Moose*。这说明 `group` 类在管理界面中的显示名称已经改变。若要为法语界面应用相同的修改，则需要在法语区域设置对应的 `40C` 容器中修改 `Group-Display` 对象；也可以只修改法语区域设置，而保留美国英语界面的原有名称。

现在，我们来看看你还可以进行哪些其他自定义设置。

#### 属性页( Property Pages )

在 ADUC 中打开任意对象的属性窗口，都可以看到一组现有的属性页。你也可以添加自定义属性页。不过，自定义属性页必须实现为组件对象模型（Component Object Model，COM）对象，并支持 `IShellExtInit` 和 `IShellPropSheetExt` 接口。因此，需要先使用 Visual Basic、Visual C++ 或类似开发环境创建相应的属性页组件。

创建属性页组件通常是整个过程中的难点；组件完成后，将它注册到 Active Directory 管理界面中则相对简单。每个属性页 COM 对象都有一个全局唯一标识符（Globally Unique Identifier，GUID）。接下来，使用 ADSI Edit 打开要扩展的对象类对应的 `displaySpecifier` 对象，并修改 `adminPropertyPages` 或 `shellPropertyPages` 多值属性。属性值采用以下格式：

```
2, {AB4909C2-6BEA-11D2-B1B6-00C04F9914BD}
1, {AB123CDE-ABCD-1124-ABAB-00CC4DD11223}
```

第一项是属性页的显示顺序编号，第二项是属性页 COM 对象的 GUID。第三项为可选参数，可用于保存扩展信息，例如在打开属性页时传递给组件的数据。

若要为某个对象类添加自定义属性页，需要根据目标界面修改相应属性：默认用户界面使用 `shellPropertyPages`，管理界面使用 `adminPropertyPages`。按上述格式添加一项即可。你也可以调整已有属性页的顺序，或在允许的情况下替换现有配置。

#### 上下文菜单( Context Menus )

在 ADUC 中右键单击对象时，会显示相应的上下文菜单。你可以向其中添加自定义菜单项。这些菜单项保存在对象类对应的 `displaySpecifier` 对象中：默认界面使用 `shellContextMenu`，管理界面使用 `adminContextMenu`。`contextMenu` 也是 `displaySpecifier` 的可用属性，但其具体使用取决于调用它的管理应用。若要分别为管理应用和 Windows shell 定义菜单，应根据目标客户端支持情况使用 `adminContextMenu` 和 `shellContextMenu`；不要假定不同管理工具都会以完全相同的方式解释或合并这些属性。

上下文菜单项可以用于启动应用程序，也可以用于创建 COM 对象实例。相关属性中的数据格式如下：




```
1,Extra &Data..., E:\MYPROG.EXE
2,&Extended Attributes...,C:\MYSCRIPT.VBS
3,{DB4909C2-6BEA-11D2-B1B6-00C04F9914BD}
```


最后一项表示 COM 对象，其 GUID 用于标识该对象。该 COM 对象必须支持 `IShellExtInit` 和 `IContextMenu` 接口。若要向 COM 对象传递额外数据，可以将数据作为该行的第三个参数提供。前两项更直观：它们分别向菜单中添加一个可执行程序和一个 VBScript 脚本，当然也可以指定其他类型的应用程序。第二个参数是菜单中显示的文本；在某个字母前添加 `&`，即可将该字母设为快捷键。因此，按照示例中的菜单项，按 D 可以选择第一项，按 E 可以选择第二项。

能够在上下文菜单中调用脚本和程序，为管理单元提供了很大的扩展空间。结合 ADSI 使用这些脚本，可以根据组织的实际需求为 Microsoft 管理工具添加自定义操作。例如，假设你扩展了架构，为 `user` 类添加了一个名为 `myCorp-LanguagesSpoken` 的可选属性。可以打开相应区域设置下的 `User-Display` 对象，并修改 `contextMenu` 属性，使用户界面和管理界面都能显示该菜单项。菜单项可以调用一个 ADSI 脚本，在消息框（Message Box）中显示该属性。示例代码如下：




```
Option Explicit
Dim wshArgs, objUser
Set wshArgs = WScript.Arguments
Set objUser = GetObject(wshArgs(0))
MsgBox objUser.Get("myCorp-LanguagesSpoken"),,"Languages Spoken"
```


该脚本根据传入的对象可分辨名称（Distinguished Name，DN）绑定到相应的目录对象，然后通过 `MsgBox` 显示 `myCorp-LanguagesSpoken` 属性，并设置对话框标题，如图 3-22 所示。




![Viewing the languages spoken by a user](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663353.webp)


图 3-22. 查看用户所使用的语言

图中右键单击了 `guest` 用户对象，弹出的上下文菜单中包含 “Languages Spoken” 项。窗口左下角显示的实际菜单文本为 `&Languages Spoken...`。单击该菜单项或按 L 键后，脚本就会打开相应的对话框。通常，对话框和上下文菜单不会同时显示；此处同时展示它们，是为了说明整个操作过程。

你还可以编写另一个脚本或程序，用于修改 `mycorp-LanguagesSpoken` 属性，并将其仅添加到管理界面的上下文菜单中。这样，管理员就可以继续使用 ADUC 管理用户及这一自定义属性，而不必专门开发一套全新的管理界面。

#### 图标

在 ADUC 中浏览对象容器时，每个对象都会显示与其对象类（Object Class）相对应的图标。例如，OU、普通容器、用户和打印机对象使用不同的图标。图标还可以表示对象的状态：例如，用户或计算机账户被禁用后，界面会显示相应的禁用图标。每个对象类最多可以定义 16 种状态图标（State Icon）。其中前三种分别表示关闭（默认状态）、打开和已禁用；其余状态值（3–15）由具体应用程序定义；不能在没有客户端支持的情况下自行赋予它们含义。

要修改对象类的图标，只需使用 `iconPath` 属性存储以下形式的多值数据：




```
0, c:\windows\system32\myicon.ico
1, c:\windows\system32\myicons.dll, 0
2, c:\windows\system32\myicons.dll, 2
3, c:\windows\system32\myicons.dll, 7
```


上述配置设置了前四种图标状态。请记住，`0` 表示关闭（默认状态），`1` 表示打开，`2` 表示已禁用；`3` 至 `15` 尚未定义。第一行直接引用 `.ico` 文件，因此不需要第三个参数。其余三行引用 `myicons.dll` 中的图标，索引分别为 `0`、`2` 和 `7`；DLL 图标索引从 `0` 开始计算。客户端只有在本地能够访问指定的图标文件时，才能正确显示这些图标。因此，如果希望企业中的所有客户端都能看到自定义图标，就需要将相应文件部署到这些计算机上。

#### 显示名称

如前所述，可以自定义类和属性在图形用户界面（GUI）中的显示名称。若要更改对象类的名称，修改相应 `displaySpecifier` 对象的 `classDisplayName` 属性即可。若要更改属性的显示名称，则需要修改多值属性 `attributeDisplayNames`。其值采用逗号分隔的字符串格式，例如：




```
mobile,Mobile Number
physicalDeliveryOfficeName,Office Location
extensionAttribute1,My First Extended Attribute
```


第一个值是该属性在架构中的 LDAP 显示名称，第二个值是希望在管理界面中显示的文本。注意，除非确实需要在显示名称前保留空格，否则不要在逗号与第二个值之间添加空格。



叶子对象或容器对象

在 ADUC 中浏览目录时，有些对象显示为容器，有些则显示为叶节点。需要注意，部分在界面中显示为叶节点的对象，实际上仍可以包含其他对象。例如，如果计算机上的打印机以 `printQueue` 对象的形式发布到 Active Directory，该打印机对象就会显示在发布它的计算机对象之下；此时，计算机对象充当打印队列对象的容器。默认情况下，用户、计算机和组对象不会在界面中显示为容器。你可以在 ADUC 的“查看”菜单中启用“将用户、组和计算机视为容器”，改变这一显示方式；但该选项会统一影响所有这些对象。若只想调整特定对象类的默认行为，也可以修改对应 `displaySpecifier` 对象中的布尔属性 `treatAsLeaf`，将其设置为 `TRUE` 或 `FALSE`。需要注意，`treatAsLeaf` 只控制管理应用如何显示对象，并不会改变对象的目录结构或 Schema。`TRUE` 强制按叶节点显示；`FALSE` 则允许应用根据对象是否包含子对象决定是否将其显示为容器。

#### 对象创建向导( Object Creation Wizard )

创建用户、组或 OU 时，ADUC 会启动相应的向导，供管理员填写对象所需的信息。管理员可以通过两种方式自定义该向导：完全替换现有向导，或仅向现有向导添加额外页面。对于同一对象类，只能使用一个主向导；因此，你需要选择创建新的向导，或扩展现有向导。

例如，假设你希望在创建 `user` 对象时，同时要求填写 `myCorp-LanguagesSpoken` 属性。默认的用户创建向导不包含该字段，因此可以用自定义向导替换原有向导，也可以为现有向导添加一个新页面。与属性页类似，新向导或创建向导扩展（Creation Wizard Extension，即现有向导中的附加页面）都必须实现为支持 `IDsAdminNewObjExt` 接口的 COM 对象。用于替换默认向导的组件称为*主扩展（Primary Extension）*，它负责提供创建对象所需的核心页面。主扩展也支持创建向导扩展，因此可以先定义一个适用于所有用户的主扩展，再按需添加额外页面。

如果要通过主扩展替换默认向导，需要修改相应 `displaySpecifier` 对象的 `creationWizard` 属性，并将自定义 COM 对象的 GUID 写入其中。如果只想添加创建向导扩展，则应在多值属性 `createWizardExt` 中指定每个页面的显示顺序及其 UUID，格式与前面介绍的属性页配置相同。

### 3.3 Active Directory PowerShell 模块

Active Directory PowerShell 模块最初随 Windows Server 2008 R2 提供，并在 Windows Server 2012 中增加了多项功能，包括用于管理 AD DS 复制拓扑的 cmdlet。该模块此后持续维护，仍是管理 AD DS 域、AD LDS 配置集以及 AD DS 数据库挂载工具实例的重要接口。ADAC 本身建立在该模块之上，因此，通常可以通过相应的 Active Directory cmdlet 完成 ADAC 中提供的管理操作；不过，模块并未覆盖所有目录管理场景，仍需结合 LDAP 工具和其他管理组件使用。模块安装后，可以在 PowerShell 会话中运行 `Import-Module ActiveDirectory` 显式加载它。当前命令列表和适用性见 Microsoft 的 [ActiveDirectory 模块参考](https://learn.microsoft.com/en-us/powershell/module/activedirectory/?view=windowsserver2025-ps)。

本书会通过一些示例展示如何使用 AD PowerShell 模块完成常见管理任务。建议你仔细阅读这些示例，并尝试在此基础上扩展脚本，以便更高效地完成日常 Active Directory 管理工作。Microsoft 持续投入资源发展 PowerShell，尤其是在 Windows Server 2012 中进一步强化了相关能力，这表明 PowerShell 已成为 Windows 管理自动化的重要方向。

即使你此前没有编写脚本的经验，也值得尝试使用 PowerShell。ADAC 的 PowerShell 历史记录窗格可以帮助你发现相应的 AD PowerShell cmdlet；同时，PowerShell 已经相当成熟，网上也有丰富的文档和学习资源。

如果你希望进一步学习 PowerShell，可以参考 Lee Holmes 所著的 [*Windows PowerShell Cookbook, Second Edition*](http://oreil.ly/Win_PowerShell_CB2)（O’Reilly）。

### 3.4 最佳实践分析器( Best Practices Analyzer ,BPA)

Active Directory 的运行状况是管理员持续关注的问题。不过，对于怎样才算健康的域控制器（Domain Controller，DC）或林（Forest），不同资料可能有不同的判断标准。Microsoft 长期在 Windows 中提供 `dcdiag` 工具，其中包含多项测试，可帮助管理员主动检查域控制器、域和林的运行状况，并在发现问题时辅助排障。

dcdiag 的不足在于输出不够直观，运行特定测试时往往需要记住较多参数，而且发现问题后通常不会提供足够具体的修复建议。为改善这一情况，Microsoft 从 Windows Server 2008 R2 开始为多个服务器角色提供最佳实践分析器（Best Practices Analyzer，BPA）。Windows Server 2012 的 AD DS BPA 模型包含 41 项测试；这个数量只代表该版本的规则集，不能当作所有系统版本的固定数量。Microsoft 当前的 BPA 使用说明正文列出的可用服务器版本包括 Windows Server 2008 R2、2012、2012 R2、2016 和 2019，未将 Windows Server 2022/2025 列入该可用版本清单。因此，在较新的系统上不要假定 `Microsoft/Windows/DirectoryServices` 模型一定存在；在支持 BPA 的系统上，可先用 `Get-BpaModel` 检查本机安装的模型。BPA 结果是最佳实践建议，不等于功能故障判定；某项偏离是否需要修复，仍应结合业务需求、风险和版本条件评估。有关 BPA 的适用版本和使用方式，参见 Microsoft 的 [BPA 扫描与结果管理说明](https://learn.microsoft.com/en-us/windows-server/administration/server-manager/run-best-practices-analyzer-scans-and-manage-scan-results)。

要打开 BPA，在服务器管理器（Server Manager）左侧选择 AD DS 节点，然后向下滚动到“最佳实践分析器”。若要启动扫描，在右侧选择“任务”→“启动 BPA 扫描”。如图 3-23 所示，可以选择一台或多台域控制器作为扫描目标。

![Selecting BPA target servers](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663354.webp)

图 3-23. 选择 BPA 目标服务器

扫描完成后，BPA 会显示检查结果（图 3-24）。每条结果都包含相关服务器、严重性级别、问题名称和类别。选中某个问题后，窗口下方会显示问题说明，以及指向详细信息和修复步骤的链接。图 3-24 中选中的问题提供了以下指导：

> **问题：**
>
> 此域中的部分组织单位（Organizational Unit，OU）尚未启用“防止意外删除”保护。
>
> **影响：**
>
> 如果域中的 OU 未启用“防止意外删除”保护，管理员就可能因误操作而删除重要目录对象，进而影响 Active Directory 环境的正常运行。
>
> **解决方法：**
>
> 为该域中需要保护的 OU 启用“防止意外删除”选项。

![BPA results](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663355.webp)

图 3-24. 最佳实践分析器( Best Practices Analyzer ,BPA)结果

除了通过服务器管理器手动运行 BPA，也可以使用 Windows PowerShell 调用 BPA。这种方式适合批量检查多台服务器，或定期扫描林中的域控制器。调用 Active Directory BPA 时，可以使用 `Invoke-BpaModel` cmdlet：

```
Invoke-BpaModel -ModelId 'Microsoft/Windows/DirectoryServices'
```

扫描完成后，使用 `Get-BpaResult` 查看结果：

```
Get-BpaResult -ModelId 'Microsoft/Windows/DirectoryServices'
```

利用 BPA 的 PowerShell cmdlet，可以创建计划任务，定期检查扫描结果中是否存在警告或错误，并在发现问题时发送电子邮件通知。除 Active Directory 外，Windows Server 的许多其他组件也提供 BPA 模型。可以使用 `Get-BpaModel` 列出当前可用的 BPA 模型：

```
Get-BpaModel | ft Id,Name
```

### 3.5 基于活动目录的计算机激活

Windows Vista 和 Windows Server 2008 发布时，Microsoft 改变了企业环境中 Windows 批量许可的激活方式。此前，企业通常使用专门的批量许可安装介质和密钥，无需逐台计算机进行在线激活。引入密钥管理服务（Key Management Service，KMS）后，企业需要部署 KMS 主机，并使用相应的批量许可密钥激活该主机；网络中的客户端随后连接 KMS 完成激活。

KMS 的设计目标是为批量许可设备提供集中激活服务，而不是对每台设备执行与 AD DS 域成员身份等价的身份认证和授权。客户端通过网络联系 KMS 主机，KMS 主机根据请求信息、产品类型和激活阈值等规则处理请求。因此，KMS 可以为域成员和工作组设备提供服务，但组织必须部署并维护 KMS 主机及相关 DNS/网络配置。能够连接 KMS 主机不等于设备已经通过 AD DS 身份验证，KMS 的激活结果也不代表设备获得了目录资源访问权限。

Windows 8 和 Windows Server 2012 开始支持基于 Active Directory 的激活（Active Directory-Based Activation，ADBA）。ADBA 将激活对象存储在 Active Directory 域服务（AD DS）林中。首次配置 ADBA 需要根据目标系统版本更新林架构并在林中创建激活对象。加入域、运行受支持版本且配置了通用批量许可密钥（Generic Volume License Key，GVLK）的客户端，可以在许可服务启动后自动从域控制器获取匹配的激活对象并完成激活。ADBA 因而适合主要由域成员计算机组成的环境，但它并不意味着 KMS 已经失去用途：工作组计算机、较旧的批量许可系统或不受 ADBA 支持的产品，仍可能需要 KMS。

在当前 Microsoft 文档列出的适用范围内，ADBA 可用于 Windows 10、Windows 11、Windows Server 2016、2019、2022 及受支持的 Microsoft Office 批量许可版本；具体仍须核对产品版本、许可渠道和 GVLK。客户端在最近一次成功联系域后可保持激活状态最长 180 天，并会定期尝试重新获取激活对象。如果无法从 AD DS 获取激活对象，且环境中配置了 KMS，客户端可以尝试回退到 KMS。

在当前受支持的 Windows Server 上，推荐通过“批量激活服务”（Volume Activation Services）角色提供的“批量激活工具”（Volume Activation Tools）向导配置 ADBA：选择 Active Directory-Based Activation，提交组织的 KMS 主机密钥（CSVLK），完成密钥激活并创建林级激活对象。较早版本的 Windows Server 曾使用 VAMT 完成此类配置；VAMT 仍可用于批量管理激活，但不应再把旧版 VAMT 3.0 和历史下载链接当作当前部署步骤。参见 Microsoft 的 [ADBA 配置说明](https://learn.microsoft.com/en-us/windows/deployment/volume-activation/activate-using-active-directory-based-activation-client)和 [VAMT 安装说明](https://learn.microsoft.com/en-us/windows/deployment/volume-activation/install-vamt)。

### 3.6 总结

本章介绍了 Active Directory 管理员可以使用的主要工具，以及这些工具各自的优势和局限。ADUC 与 ADAC 并未形成简单的替代关系：两者在对象管理、搜索和扩展能力方面各有侧重，管理员应根据具体任务选择工具。LDP 和 ADSI Edit 更接近底层 LDAP 数据，适合诊断和执行特定的目录操作，但也要求操作者准确理解目标对象、属性和权限边界。

本章还介绍了传统 MMC 管理单元使用的显示说明符扩展机制，以及 Active Directory PowerShell 模块在自动化管理中的作用。显示说明符主要影响支持该机制的传统管理界面，不能假定 ADAC 会自动呈现相同的自定义内容。PowerShell 模块、RSAT 组件和 ADWS 共同构成了现代 AD DS 管理工作流的重要部分。

最后，本章介绍了 BPA 和基于 Active Directory 的激活。BPA 的可用性及规则集受 Windows Server 版本影响，扫描结果应作为评估依据，而不是无条件执行的修复清单。ADBA 则通过 AD DS 中的激活对象为受支持的域成员设备提供批量激活；在混合环境中，KMS 仍可能承担工作组设备或旧版产品的激活需求。

---

## 第 4 章 命名上下文与应用程序分区

Active Directory 是一种分布式目录服务，需要将目录数据划分为不同的分区。如果不进行划分，林中的每台域控制器都必须复制全部目录数据。根据数据的用途和管理范围进行分区，可以避免不必要的复制。域本身就是一种大型目录分区，也称为*命名上下文（Naming Context，NC）*。每个域的完整目录数据只需复制到该域的域控制器；属于整个林的数据，则需要复制到林中相应的域控制器。Active Directory 预定义了以下三类命名上下文：

- 每个域的*域命名上下文*( Domain naming context )
- 林的*配置命名上下文*( Configuration naming context )
- 林的*架构命名上下文*( Schema naming context )

每类命名上下文都保存特定范围的目录数据。配置命名上下文（Configuration NC）保存林级配置信息，例如分区引用、LDAP 策略、站点（Site）、子网（Subnet）和部分应用程序配置。架构命名上下文（Schema NC）保存对象类与属性的定义。林中的每个域都有自己的域命名上下文（Domain NC），用于保存本域的账户、组、计算机和 OU 等对象。命名上下文是逻辑上的目录分区和复制范围，并不意味着每个分区都使用独立的数据库文件。

从 Windows Server 2003 开始，Microsoft 扩展了命名上下文机制，允许管理员创建自定义的*应用程序分区（Application Partition）*。应用程序分区可以保存安全主体以外的目录对象。它的主要优势是允许管理员自行选择承载该分区副本的域控制器，从而控制数据的复制范围。与域命名上下文不同，应用程序分区的复制范围不受域边界限制；林中运行 Windows Server 2003 或更高版本的域控制器，无论属于哪个域，都可以承载其副本。

查询特定域控制器（Domain Controller，DC）的 `RootDSE` 条目，可以获取该服务器所承载的命名上下文（Naming Context）和应用程序分区（Application Partition）等信息。你可以使用 LDP 查看 `RootDSE` 的属性。具体步骤见下文“使用 LDP 查询 RootDSE”。

使用 LDP 查询 RootDSE

`ldp.exe` 随 Windows Server 2008 及更高版本提供；在 Windows 2000、Windows XP 和 Windows Server 2003 中，它属于相应的 Support Tools。LDP 可以显示 LDAP 服务器返回的原始目录数据。本书会在适当场景中使用该工具；除非另有说明，示例均以 Windows Server 2012 附带的 LDP 版本为准。

`RootDSE` 是 LDAP 服务器提供的特殊根条目，本身不属于任何命名上下文。AD DS 通常允许客户端在尚未完成身份验证时读取其中公开的信息；不过，实际能够读取的属性以及连接条件仍取决于服务器实现和配置。使用 LDP 查看这些信息的步骤如下：

1. 通过运行 *ldp.exe* 启动 LDP。
2. 单击“连接”→“连接”，输入域控制器的名称，然后单击“确定”。图 4-1 显示了连接到端口 389（LDAP 端口）上的域控制器 *k8devdc01*。
3. LDP 将连接到域控制器，并立即显示所有可匿名查看的 *RootDSE* 输出，如图 4-2 所示。

界面中显示了许多属性，本书会在相关章节中逐步介绍。这里先关注表 4-1 所列的命名上下文相关属性。

例如，输出中包含该林根域的可分辨名称（Distinguished Name，DN）`DC=k8dev01,DC=brianlab,DC=local`，以及此域控制器承载的应用程序分区 DN，例如 `DC=DomainDnsZones,DC=k8dev01,DC=brianlab,DC=local`。

这些信息在编写查询 Active Directory 的脚本或程序时尤其有用。通过读取 `RootDSE` 属性，程序可以动态获取相关命名上下文，而不必将目录路径硬编码在代码中。

![LDP connection dialog](./image/4.%20Naming%20Contexts%20and%20Application%20Partitions/httpatomoreillycomsourceoreillyimages1663356.webp)

图 4-1. LDP 连接对话框

![LDP RootDSE output on a Windows Server 2008 domain controller](./image/4.%20Naming%20Contexts%20and%20Application%20Partitions/httpatomoreillycomsourceoreillyimages1663357.webp)

图 4-2. Windows Server 2008 域控制器上的 LDP RootDSE 输出

表 4-1. 与命名上下文( Naming Context ,NC)相关的 RootDSE 属性

| 属性名称 | 说明 |
| --- | --- |
| `namingContexts` | 由该域控制器( Domain Controller ,DC)维护的所有命名上下文和应用程序分区( Application Partition )的可分辨名称( Distinguished Name ,DN)列表 |
| `defaultNamingContext` | 该 DC 对其具有权威性的域命名上下文( Domain NC )的 DN |
| `configurationNamingContext` | 配置命名上下文( Configuration NC )的 DN |
| `schemaNamingContext` | 架构命名上下文( Schema NC )的 DN |
| `rootDomainNamingContext` | 林根域的域命名上下文（Domain NC）的 DN |

本章将依次介绍这三类预定义命名上下文及其保存的数据，随后讨论应用程序分区的用途和配置示例。

#### 补充原理：命名上下文、RootDSE 与全局编录

假设一个林包含根域 `example.test` 和子域 `eu.example.test`，并分别部署可写域控制器。两个域各自拥有独立的 Domain NC，而配置和架构命名上下文则由整个林共享。每台 DC 保存本域的完整目录副本及林级命名上下文；如果该 DC 同时承担全局编录（Global Catalog，GC）角色，还会保存其他域目录对象的部分属性副本，以支持林范围搜索。

![AD 林中的命名上下文及复制范围](./image/diagrams/ad-naming-context-replicas.svg)

*补充示意图：两台示例 DC 均为可写 GC；完整副本和部分副本具有不同用途。DNS 应用分区的实际副本范围由具体配置决定，图中分别以各域的 DomainDnsZones 为例。*

| RootDSE 属性 | 应如何理解 |
| --- | --- |
| defaultNamingContext | 当前服务器所属域的 NC 根 DN |
| rootDomainNamingContext | 林根域的 NC 根 DN |
| configurationNamingContext | 林级配置 NC 根 DN |
| schemaNamingContext | 林级架构 NC 根 DN |
| namingContexts | 该目录服务器承载的命名上下文信息 |
| isGlobalCatalogReady | GC 是否已准备好提供相应服务 |

例如，连接到 `eu.example.test` 域控制器时，`defaultNamingContext` 指向子域的 Domain NC，而 `rootDomainNamingContext` 仍指向林根域的 Domain NC。尽管 Schema NC 的 DN 在字符串层次上包含 Configuration NC 的 DN，但二者仍是独立的命名上下文和复制分区。

GC 可以帮助客户端定位林中的目录对象，但对其他域对象通常只返回部分属性。某个属性是否包含在部分属性集（Partial Attribute Set，PAS）中，可以通过架构定义中的 `isMemberOfPartialAttributeSet` 等信息判断。如果需要读取 PAS 之外的属性，或修改目录对象，应连接到适当的目录副本，并满足相应的访问权限和可写性要求。GC 是由域控制器提供的一项目录服务，而不是独立的中央数据库。

参考：[RootDSE](https://learn.microsoft.com/en-us/windows/win32/adschema/rootdse)、[Global Catalog](https://learn.microsoft.com/en-us/windows/win32/ad/global-catalog)、[Including Attributes in the Global Catalog](https://learn.microsoft.com/en-us/windows/win32/ad/attributes-included-in-the-global-catalog)。

### 4.1 域命名上下文

每个 AD DS 域都有独立的域命名上下文（Domain Naming Context），用于保存该域的目录数据。分区根对象称为 NC Head，可通过域的 DN 标识。例如，`mycorp.com` 的 Domain NC 根 DN 为 `DC=mycorp,DC=com`。本域的可写 DC 保存该分区的可写副本；只读域控制器（RODC）保存受密码复制策略等规则约束的只读副本；其他域的 GC 则可以保存该域对象的部分属性副本。需要区分分区根 DN、副本所在的服务器，以及副本本身是否可写。

表 4-2 列出了 Domain NC 中的默认顶级容器。若要通过 Active Directory 用户和计算机（Active Directory Users and Computers，ADUC）查看其中的全部容器，需要在“查看”菜单中启用“高级功能”。也可以使用 LDP 或 ADSI Edit 浏览这些容器。

要启动 ADSI Edit，请依次点击“开始”→“运行”→**`adsiedit.msc`**。

表 4-2. 域命名上下文（Domain NC）的默认顶级容器

| 相对可分辨名称 | 描述 |
| ------------------------------ | ------------------------------------------------------------ |
| `cn=Builtin` | 预定义内置本地安全组的容器。例如，Administrators、Account Operators 和 Backup Operators。`Domain Users` 是域全局组，位于 `CN=Users` 容器中，而不是 `CN=Builtin`。 |
| `cn=Computers` | 代表成员服务器和工作站的计算机对象的默认容器。您可以使用 *redircmp.exe* 实用工具更改默认容器。 |
| `ou=Domain Controllers` | 代表域控制器的计算机对象的默认组织单位。 |
| `cn=ForeignSecurityPrincipals` | 用于存放外部安全主体占位符对象，表示被添加到本域组中的外部域安全主体。 |
| `cn=LostAndFound` | 用于存放孤立对象的容器。这类对象通常是在复制期间，因其父容器已在另一台域控制器上删除而无法按原层次结构放置的对象。 |
| `cn=Managed Service Accounts` | 托管服务账户对象的默认容器。sMSA、gMSA 和 dMSA 通过不同机制自动管理服务凭据或密钥，降低人工维护和轮换密码的负担；dMSA 的身份验证还与指定机器身份绑定。有关各类型的适用范围和机制，参见《Active Directory》第2卷第10章。 |
| `cn=NTDS Quotas` | 用于存储配额对象的容器，配额对象用于限制安全主体可以在分区或容器中创建的对象数量。 |
| `cn=Program Data` | 供应用程序存储数据的容器，而非使用自定义顶级容器。 |
| `cn=System` | 用于存放各类域配置对象的容器。例如，信任对象、DNS 对象和组策略对象。 |
| `cn=TPM Devices` | 用于存放受信任平台模块（TPM）密钥恢复信息的容器。 |
| `cn=Users` | 用户和组对象的默认容器。您可以使用 *redirusr.exe* 实用工具更改默认容器。 |

### 4.2 配置命名上下文( Configuration Naming Context ,NC)

配置命名上下文保存林范围的主要配置信息，并复制到林中的所有域控制器。每台可写 DC 都保存一份可写的配置 NC 副本。配置命名上下文的根对象是 `Configuration` 容器；从 DN 的层次结构看，它位于林根域之下。例如，`mycorp.com` 林的配置命名上下文 DN 为 `cn=configuration,dc=mycorp,dc=com`。

表 4-3 列出了配置 NC 中的默认顶级容器。

表 4-3. 配置命名上下文的默认顶级容器

| 相对可分辨名称( Relative Distinguished Name ,RDN) | 描述 |
| ---------------------------------- | ------------------------------------------------------------ |
| `cn=DisplaySpecifiers`             | 包含显示说明符( display specifier )对象的容器，这些对象为 Active Directory MMC 管理单元定义各种显示格式。 |
| `cn=Extended-Rights`               | 扩展权限( extended rights )对象(`controlAccessRight`)的容器。 |
| `cn=ForestUpdates`                 | 包含用于表示林功能级别和域功能级别更改状态的对象。 |
| `cn=LostAndFoundConfig`            | 孤立对象( orphaned object )的容器。 |
| `cn=NTDS Quotas`                   | 用于存储配额对象( quota object )的容器，这些对象用于限制安全主体( security principal )可以在分区( partition )或容器中创建的对象数量。 |
| `cn=Partitions`                    | 包含每个命名上下文、应用程序分区( application partition )和外部 LDAP 目录引用的对象。 |
| `cn=Physical Locations`            | 包含位置对象( location object )(`physicalLocation`)，这些对象可以与其他对象关联，以表示该对象的位置。 |
| `cn=Services`                      | 存储有关服务的配置信息，例如文件复制服务( File Replication Service ,FRS)、Exchange 和 Active Directory 自身。 |
| `cn=Sites`                         | 包含所有站点拓扑( site topology )和复制对象。这包括 `site`、`subnet`、`siteLink`、`server` 和 `nTDSConnection` 对象等。 |
| `cn=WellKnown Security Principals` | 包含表示常用外部安全主体( foreign security principal )的对象，例如 Everyone、Interactive 和 Authenticated Users。 |

### 4.3 架构命名上下文

架构命名上下文（Schema Naming Context，Schema NC）保存定义 Active Directory 对象类和属性的架构对象。架构作用于整个林，因此 Schema NC 会复制到林中的每台域控制器（Domain Controller，DC）。不过，架构修改由持有架构主机 FSMO 角色的 DC 协调处理。Schema NC 的根对象是 `Schema` 容器，它在 DN 层次结构上是配置命名上下文（Configuration NC）的子项。例如，`mycorp.com` 林的 Schema NC DN 为 `cn=schema,cn=configuration,dc=mycorp,dc=com`。虽然从 DN 字符串看，Schema 容器位于 Configuration 容器之下，但它本身是一个独立的命名上下文。图 4-3 展示了在 ADSI Edit 中这两个命名上下文的分离情况。




![ADSI Edit view of the Configuration and Schema naming contexts](./image/4.%20Naming%20Contexts%20and%20Application%20Partitions/httpatomoreillycomsourceoreillyimages1663358.webp)


图 4-3. ADSI Edit 中配置与架构命名上下文的视图

为什么不直接将架构数据存储在 Configuration NC 中？如第 2 章所述，架构主机（Schema Master）负责协调架构对象的修改。架构定义会影响整个目录的数据结构，因此必须对其变更进行集中协调。依赖新架构定义的目录更新，需要在相应架构变更复制到位后才能正确处理。将 Schema NC 设计为独立的命名上下文，使架构数据拥有独立的命名上下文标识和复制状态。它的副本范围是整个林，与 Configuration NC 一样分发到林中的所有 DC；KCC 通常为这两个 NC 使用相同的连接拓扑，但它们的目录更新和复制状态仍分别维护。

与 Domain NC 和 Configuration NC 不同，Schema NC 不用于组织常规目录对象的层次结构。它主要包含 `classSchema`、`attributeSchema` 和 `subSchema` 等架构对象。`classSchema` 对象定义目录中的对象类及其相关特性；`attributeSchema` 对象定义可供这些对象类使用的属性。此外，Schema NC 中还包含一个 `subSchema` 对象，用于表示 LDAP 目录服务所支持的抽象架构。

> **注意**：第 5 章和第 17 章将更深入地讨论架构。

### 4.4 应用程序分区( Application Partitions )

应用程序分区允许管理员在 Active Directory 中创建自定义目录分区，并指定由哪些域控制器保存其副本（Replica），而不必将数据复制到域或林中的每台 DC。副本的承载范围不受域或站点成员身份的直接限制：林中运行 Windows Server 2003 或更高版本的域控制器，都可以配置为承载相应的应用程序分区副本。现有站点拓扑（Site Topology）会用于自动创建必要的连接对象（Connection Object），以便在这些服务器之间复制数据。域控制器还会注册相应的服务定位（Service Location，SRV）记录（第 8 章将详细介绍），使客户端能够通过 DC Locator 过程，为应用程序分区定位合适的域控制器。

关于应用程序分区，有几个限制需要注意：

- 应用程序分区不能包含安全主体（Security Principal），例如用户、`inetOrgPerson`、组和计算机对象。可以在应用程序分区中创建其他类型的目录对象。
- **跨分区 DN 引用受到限制**：应用程序分区中的对象不能建立指向其他应用程序分区或域分区对象的持久 DN 值引用；域、配置和架构分区中的对象也不能建立指向应用程序分区中普通对象的此类引用。应用程序分区中的对象可以引用同一分区中的对象、配置和架构分区中的对象，以及其他命名上下文的根对象。设计应用程序数据模型时，不能假设不同目录分区之间可以建立任意 DN 链接。
- 应用程序分区中包含的对象不会作为全局编录（Global Catalog，GC）数据的一部分复制。

> **范围说明**：以上限制针对 **AD DS 的应用程序目录分区**，不要与第 20 章介绍的 **AD LDS 应用程序分区**混为一谈。AD LDS 实例拥有独立的目录数据和安全主体模型，可以在其应用程序分区中存储应用程序所需的用户、组及其他对象。即使保留应用程序分区副本的域控制器同时也是全局编录服务器，该域控制器在全局编录搜索期间也不会返回应用程序分区中的任何对象。
- 应用程序分区中的对象不能移动到该分区之外。这与域中包含的对象不同，域中的对象可以在域之间移动。

应用程序分区的命名方式与域类似。例如，如果在 `mycorp.com` 域下创建名为 `apps` 的应用程序分区，其 DNS 名称为 `apps.mycorp.com`，DN 则为 `dc=apps,dc=mycorp,dc=com`。应用程序分区可以直接位于域命名空间下，也可以嵌套在其他应用程序分区之下，例如 `dc=sales,dc=apps,dc=mycorp,dc=com`；还可以位于独立的 DNS 命名空间中，例如 `dc=apps,dc=local`。创建和管理应用程序分区的具体步骤见下文侧栏。

创建应用程序分区

应用程序分区（Application Partition）通常使用 `ntdsutil` 管理。通过该工具，可以管理 Active Directory（AD）和 Active Directory Lightweight Directory Services（AD LDS）中的应用程序分区，包括创建或删除分区，以及向副本列表中添加或移除域控制器（Domain Controller，DC）和 AD LDS 实例。

本例将在 `cohovines.com` 域下创建一个名为 `MyAppPart` 的应用程序分区。该域处于 Windows Server 2008 功能级别（Functional Level），并计划将该分区复制到域控制器 `dc01` 和 `dc02`。

创建应用程序分区的步骤如下：

1. 在命令提示符下，启动 *ntdsutil*。

2. 输入 **`partition management`** 进入分区管理模式。

3. 输入应用程序分区的可分辨名称（Distinguished Name，DN），并指定要在其上创建分区的服务器：

   

   
```
   create nc "dc=MyAppPart,dc=cohovines,dc=com" dc01.cohovines.com
```


4. 输入 **`quit`** 退出 `partition management` 菜单，然后再次输入 **`quit`** 退出 *ntdsutil*。

以下是添加 *dc02* 副本的方法：

1. 在命令提示符下，启动 *ntdsutil*。

2. 输入 **`partition management`** 进入分区管理模式。

3. 输入 **`connections`** 转到 `connections` 子菜单。

4. 输入 `connect to server dc02`。添加副本时，应先连接到目标域控制器。

5. 输入 **`quit`** 返回 `partition management` 菜单。

6. 输入以下命令，将该命名上下文（Naming Context，NC）的副本添加到 `dc02`：

   

   
```
   add nc replica "dc=MyAppPart,dc=cohovines,dc=com" dc02.cohovines.com
```


7. 输入 **`quit`** 退出 `partition management` 菜单，然后再次输入 **`quit`** 退出 *ntdsutil*。

在 Windows Server 2003 上，应将 *partition management* 命令替换为 *domain management* 命令。其余语法完全相同。

应用程序分区常用于存储生命周期较短、需要控制复制范围的动态数据（更多内容见下文“存储动态数据”）。例如，DNS 和动态主机配置协议（Dynamic Host Configuration Protocol，DHCP）等网络服务，可以将动态数据存储在 Active Directory 应用程序分区中。这样，应用程序就能通过统一的目录接口访问数据，同时只将数据复制到指定服务器，而不必复制到域中的每台 DC。应用程序分区还可用于隔离不同 COM+ 应用程序实例所需的数据，从而更灵活地管理服务器应用程序。

Active Directory Lightweight Directory Services（AD LDS）为管理员提供了另一种选择：在保留 Windows 安全机制和身份验证能力的同时，将应用程序目录数据存储在常规域命名上下文之外。此类数据可以放在专用的 AD LDS 实例中，而不必全部放入 AD DS 的应用程序分区。这样，应用程序所有者或其他管理员便可以独立管理相关目录数据，同时降低应用程序对域控制器核心目录服务造成影响的风险。第 20 章将详细介绍 AD LDS。

#### 存储动态数据

应用程序分区让管理员能够更精细地控制应用程序数据的复制范围，但并不能自动解决数据清理问题。向 Active Directory 写入数据的应用程序，并不总能在数据失效时及时将其删除。为此，Windows Server 2003 中的 Active Directory 引入了动态对象（Dynamic Object）。动态对象具有生存时间（Time-to-Live，TTL）值，用于指定对象在被目录服务自动删除前可以保留多久。动态对象通常用于保存生命周期较短的数据，例如电子商务网站中的临时用户会话信息。若用户配置文件等其他信息已经存储在目录中，将临时会话数据也保存在目录中可能更便于应用程序统一访问。动态对象的默认 TTL 为 1 天，也可以配置为短至 15 分钟。

> **注意**：默认 TTL 和最小 TTL 可以通过修改配置命名上下文中 `CN=Directory Service,CN=Windows NT,CN=Services,CN=Configuration,DC=...` 对象的 `ms-DS-Other-Settings` 属性进行调整。相关设置名称为 `DynamicObjectDefaultTTLSeconds` 和 `DynamicObjectMinTTLSeconds`。

创建动态对象时，需要在 `objectClass` 属性中包含 `dynamicObject`。出于安全考虑，Microsoft 不允许将该类添加到已经存在的静态对象上，因此不能直接把现有对象转换为动态对象。创建对象时，还可以设置 `entryTTL` 属性，将生存时间指定为不同于默认值的一段时间。若要延长动态对象的生命周期，可以更新其 `entryTTL` 属性，为对象设置新的 TTL（以秒为单位），从而刷新其有效期。

> **警告**：动态对象到期后，不会像普通对象那样转换为墓碑，而是从目录中删除。由于 TTL 机制会使该对象在相关副本上按其生存时间到期，因此不需要通过普通对象删除流程保留墓碑。有关墓碑及其属性保留机制的更多信息，请参阅第 5 章“在墓碑中保留属性”一节。

### 4.5 小结

本章介绍了 Active Directory 如何通过命名上下文（Naming Context，NC）和应用程序分区组织目录数据，并将它们作为复制边界（Replication Boundary）。域 NC 保存特定域的数据，例如用户、组和计算机对象；配置 NC 保存林范围的配置信息，例如站点拓扑对象，以及用于描述命名上下文和应用程序分区的对象；架构 NC 则保存定义 Active Directory 数据结构的架构对象（Schema Object）。

应用程序分区允许管理员定义自定义目录数据集合，并控制哪些域控制器（Domain Controller，DC）承载和复制这些数据。AD 集成 DNS 区域（AD-integrated DNS Zone）就是应用程序分区的典型应用。动态对象（Dynamic Object）则允许为目录对象设置生存时间（Time to Live，TTL）；TTL 到期后，Active Directory 会自动删除相应对象。

---

## 第 5 章 Active Directory 架构（Schema）

架构（Schema）定义了 Active Directory 的数据模型，包括目录支持哪些对象类和属性、对象类可以包含哪些属性，以及对象位置和属性值受到哪些约束。例如，普通用户对象属于 `user` 类；属性定义描述数据语法以及属性是单值还是多值，类定义则规定哪些属性适用于该类。对于可选的布尔属性，`TRUE`、`FALSE` 和属性未设置是三种不同状态。应用程序可以为未设置状态定义默认行为，但不能将属性缺失等同于存储了 `FALSE`，也不能将其简单理解为 LDAP 的 `NULL` 值。

Active Directory 的默认架构包含大量类和属性，其中一部分源自相关标准，另一部分由 Microsoft 根据产品需求定义。随着 Active Directory 版本演进，默认架构也可能随之更新。此外，管理员还可以扩展架构，添加自定义类或属性。执行架构扩展本身并不复杂；真正需要谨慎考虑的是扩展内容的设计及其长期影响。第 17 章将讨论架构设计，本章则重点介绍理解架构所需的基础知识。

### 架构版本

Microsoft 发布 AD DS 默认架构更新时，会通过架构命名上下文（Schema NC）根对象的 `objectVersion` 属性标识相应的默认架构版本。表 5-1 保留了原书出版时的版本记录。需要注意，这个版本号不同于域功能级别、林功能级别，也不是每个自定义架构对象各自的版本号。

普通的自定义架构扩展不会自动改变这个默认架构版本号。因此，`objectVersion` 可以帮助识别 Microsoft 提供的默认架构版本，但不能完整反映林中已经添加的所有自定义扩展，也不能单独用于判断各 DC 的操作系统版本或域、林功能级别。

可以使用命令行工具 *adfind* 查询架构版本：

~~~
adfind -schema -s base objectVersion
~~~

表 5-1. Active Directory 默认架构版本

| 架构版本（objectVersion） | 发布版本 |
| ---: | --- |
| 13 | Windows 2000 |
| 30 | Windows Server 2003 |
| 31 | Windows Server 2003 R2 |
| 39 | Windows Server 2008 Beta 架构[a] |
| 44 | Windows Server 2008 |
| 47 | Windows Server 2008 R2 |
| 56 | Windows Server 2012 |
| 69 | Windows Server 2012 R2 |
| 87 | Windows Server 2016 |
| 88 | Windows Server 2019、Windows Server 2022 |
| 91 | Windows Server 2025 |

[a] 有关此架构版本的更多信息，请参阅[此链接](http://bit.ly/Y1K9kT)。

#### 补充原理：架构定义与实例对象

不要把某个用户实例中的属性值与 Schema NC 中的属性定义混在一起。例如，用户实例中的 telephoneNumber 可以是实际电话号码，而架构中的 attributeSchema 对象描述这个属性的类型、语法、取值数量等约束。

| 定义层 | 主要字段或概念 |
| --- | --- |
| classSchema | lDAPDisplayName、governsID、schemaIDGUID、subClassOf、mustContain、mayContain、possSuperiors 等 |
| attributeSchema | lDAPDisplayName、attributeID、schemaIDGUID、attributeSyntax、oMSyntax、isSingleValued 等 |
| 实例对象 | objectClass、objectCategory、distinguishedName、objectGUID 及适用的属性值 |

类的有效属性集合不仅来自当前类自身，还需要考虑继承的类和适用的辅助类。mustContain 与 systemMustContain 描述必需属性，mayContain 与 systemMayContain 描述可选属性。system 前缀在此约束相应架构定义的修改方式，并不表示其中列举的每个实例属性都只能由系统写入；实例属性是否可写还需要检查属性定义、服务器语义和实际权限。

objectClass 表示对象的类及相关类层次，objectCategory 则是指向适用类别定义的单值属性。两者用途不同，例如 computer 类继承 user 类，因此只根据对象具有 user 类成员来判断它一定是普通用户账户可能产生误解。

Schema 决定目录对象可以具有怎样的数据结构；LDAP 是读取、搜索和修改目录数据的协议；ACL 决定特定主体是否有权执行相应操作。这三个层面彼此衔接，但不能替代。即使架构允许某类对象包含某个属性，LDAP 客户端也不一定具有读取或修改该属性的权限。

参考：[Characteristics of Object Classes](https://learn.microsoft.com/en-us/windows/win32/ad/characteristics-of-object-classes)、[The Abstract Schema](https://learn.microsoft.com/en-us/windows/win32/ad/the-abstract-schema)、[MS-ADTS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/)。

### 5.1 架构的结构

架构容器位于 Active Directory 配置容器（Configuration Container）之下。例如，在 *contoso.com* 林中，架构容器的可分辨名称（Distinguished Name，DN）为：

~~~
cn=schema,cn=Configuration,dc=contoso,dc=com
~~~

可以使用 ADSI Edit 或 LDP 等 Active Directory 查看工具，直接查看该容器中的内容。也可以使用 Active Directory Schema MMC 管理单元。该管理单元将类和属性分别显示在不同的容器中，便于浏览；但实际上，所有架构对象都直接存储在同一个架构容器内。

> **注意**：默认情况下，Active Directory Schema MMC 管理单元并未完全启用。若要在域控制器（Domain Controller，DC）上启用该管理单元，必须先注册它所依赖的 DLL。运行以下命令即可完成注册：`regsvr32 schmmgmt.dll`。

Active Directory 架构由两类对象组成：类和属性。在目录中，它们分别由 `classSchema` 对象和 `attributeSchema` 对象表示。

这两种对象名称的形式不同，是因为它们使用了不同的属性来保存名称。类的 `cn`（Common-Name）属性保存带连字符、便于阅读的名称；而 `lDAPDisplayName`（LDAP-Display-Name）属性保存 LDAP 或 ADSI 查询 Active Directory 时使用的名称。通常，`lDAPDisplayName` 的生成方式是：将 Common-Name 中每个单词的首字母大写，移除单词之间的连字符，再将各单词连接起来，最后将整个名称的首字母改为小写。[1] 例如，这种规则会生成 `user`、`sAMAccountName` 和 `lDAPDisplayName` 等名称。下文将主要使用更常见的 LDAP 显示名称。

创建新的对象类型时，需要先在架构中定义相关 classSchema，并在需要新属性时定义相应的 attributeSchema，再按照架构规则关联属性和类。架构变更经适用的更新、复制及缓存处理后，实例创建才可以使用相应的新定义。给已有类增加属性也需要遵守允许的架构修改规则；不能仅因某项属性已在 Schema NC 中定义，就认为所有类的实例都可以使用它。

在进一步分析类和属性的具体组成之前，还需要了解如何确保所创建的架构对象不仅在本组织的 Active Directory 架构中唯一，而且在全球范围内也具有唯一标识。

#### X.500 与 OID 命名空间

Active Directory 基于轻型目录访问协议（Lightweight Directory Access Protocol，LDAP），而 LDAP 最初源自国际标准化组织（International Organization for Standardization，ISO）和国际电信联盟（International Telecommunication Union，ITU）于 1988 年制定的 X.500 标准。要理解 Active Directory 架构的工作方式，需要先了解 X.500 的一些基本概念。

X.500 标准规定，可以通过一套专门的标识机制唯一标识组织中的对象类（Object Class）。这套机制既要支持类之间的继承关系，也要允许世界各地的组织定义并发布自己设计的类。

为此，X.500 标准定义了对象标识符（Object Identifier，OID），用于唯一标识每个架构对象。OID 是由整数构成的分层标识符。每个数字表示树形命名空间中的一个分支，后续数字继续标识该分支下的子分支或具体对象。完整的 OID 路径用于唯一标识相应的架构定义。

OID 使用整数表示各级分支和对象。例如：

~~~
1.3.6.1.4.1.3385.12.497
~~~

这个 OID 表示位于 `1.3.6.1.4.1.3385.12` 分支下的对象 `497`。该分支又属于 `1.3.6.1.4.1.3385`，并继续向上连接到更高层的 OID 分支。

> **注意**：OID 编号中的每个分支也都有对应的名称。例如，点分表示法 `1.3.6.1.4.1` 等价于 *iso.org.dod.internet.private.enterprise*。这些名称对本书讨论 Active Directory 的内容没有实际帮助，因此不再展开介绍。

这种编号方式沿用至今，也用于 Active Directory 架构。若要创建自定义架构对象，组织需要先获得一个唯一的 OID 分支，再以此作为根节点，根据自身需要在其下创建更多分支和叶节点。

IANA（Internet Assigned Numbers Authority，互联网号码分配机构）负责协调多种互联网协议参数的唯一编号分配。企业编号（Private Enterprise Number，PEN）位于 OID 分支 `1.3.6.1.4.1` 之下。IANA 将自身描述为“为互联网协议分配唯一参数值的中心协调机构”，并对其职责作出如下说明：

> IANA 由互联网协会（Internet Society，ISOC）和联邦网络委员会（Federal Network Council，FNC）特许成立，作为信息交换中心，负责分配和协调众多互联网协议参数的使用。由互联网工程任务组（Internet Engineering Task Force，IETF）及其指导组（Internet Engineering Steering Group，IESG）定义的互联网协议套件包含众多参数，例如互联网地址、域名、自治系统编号（用于某些路由协议）、协议号、端口号、管理信息库对象标识符（包括私有企业编号）以及许多其他参数。互联网社区对互联网协议的普遍使用，要求这些参数字段中使用的特定值必须唯一分配。IANA 的任务是按请求进行这些唯一分配，并维护当前已分配值的注册表。IANA 位于南加州大学（University of Southern California，USC）的信息科学研究所（Information Sciences Institute，ISI），并由该研究所运营。

IANA 网站位于 [iana.org](http://www.iana.org/)。

组织可以向 IANA 申请一个企业编号，作为自身 OID 命名空间的根节点，并在该节点下创建所需的子分支。完整的企业编号列表可在 [IANA 网站](http://bit.ly/Z9H9pk) 查看；分配新的编号后，IANA 会更新该列表。

在 IANA 的企业编号列表中，可以看到 Microsoft 获得了该分支下的 `311` 编号，因此 Microsoft 的企业 OID 命名空间为 `1.3.6.1.4.1.311`。列表还提供各编号对应的联系人信息，可以据此查询某个组织是否已经获得企业编号。部署过 X.500 目录，或开发过简单网络管理协议（Simple Network Management Protocol，SNMP）管理信息库（Management Information Base，MIB）的大型组织，很可能已经拥有自己的 OID 命名空间。

> **注意**：除了企业编号（Enterprise Number），组织还可以获得特定国家或地区分配的 OID。是否注册了企业编号，与是否拥有国家或地区级别的 OID 命名空间是两回事。如果在企业编号列表中找不到某家公司，并不意味着该公司没有可用的 OID 命名空间。

例如，Microsoft 已获得企业编号 `1.3.6.1.4.1.311`，但其 Active Directory 架构对象使用的根 OID 是 `1.2.840.113556`。其中，`1.2.840` 属于分配给美国的 OID 分支。也就是说，Microsoft 拥有企业编号对应的命名空间，同时也使用美国国家 OID 命名空间下的另一个分支来标识 Active Directory 架构对象。

如需申请企业编号，可以填写 [IANA 在线申请表](http://pen.iana.org/pen/PenApplication.page)。如果该 URL 发生变化，也可以从 IANA 主页导航到相应表格。

Microsoft 过去曾根据客户请求分配唯一的 OID 命名空间，但现在已不再提供这项服务。取而代之的是，Microsoft 提供了一个脚本，每次运行时都会生成一个在统计意义上唯一的 OID 分支。该脚本可从 http://go.microsoft.com/fwlink/?LinkId=100725 获取。虽然使用脚本生成编号是一种可行方案，但最佳实践仍然是申请一个全球唯一的 OID 命名空间，并从该命名空间分配 OID。

获得 OID 命名空间后，组织可以根据自身需求在根节点下继续创建分支和叶节点。例如，可以不设置中间层级，直接从根节点开始为新对象分配递增编号；也可以先创建一组编号从 1 开始的子分支，再让每个分支分别对应一类对象或属性。按照后一种方式，位于第三个分支下的第五个对象，其 OID 就会以 `.3.5` 结尾。图 5-1 展示了一个组织规划 OID 命名空间的示例。

> **警告**：在 Active Directory 架构中，OID 各层级的整数值必须处于 1 至 268,435,455 的范围内，即 (2^0) 至 (2^{28}-1)。

这一限制曾给澳大利亚一些公司的架构扩展带来问题。澳大利亚的 OID 为 `1.2.36`。根据澳大利亚标准文件 MP-75，公司可以使用其澳大利亚公司编号（Australian Company Number，ACN，去掉前导零）构造自己的 OID，而不必另行申请。但 ACN 是九位数字，因此很容易超出上述取值范围。

![Sample OID namespace organizational tree](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663359.webp)

图 5-1. OID 命名空间组织结构树示例

下面通过几个直接取自 Active Directory 架构的例子进一步说明。打开 Active Directory Schema 管理单元后，可以查看各个架构类的 OID。浏览类列表并打开 `printQueue` 类的属性页，就会看到图 5-2 所示的信息。该类的 OID 为 `1.2.840.113556.1.5.23`，说明它属于 Microsoft 定义的对象类层次结构。

![printQueue schema class properties](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663360.webp)

图 5-2. printQueue 架构类属性

图 5-3 展示了 `organizationalPerson` 类的属性页。它的 OID 为 `2.5.6.7`，与前一个例子不同。这是因为 X.500 最初就定义了一组基础对象类，而 `organizationalPerson` 正是其中之一。Active Directory 包含了整套基础 X.500 类，因此这里看到的是其中一个类在 Active Directory 架构中的定义。

#### OID 编号与继承无关

OID 的编号方式与类的继承关系无关。为一组对象分配编号，只是建立一种可以引用这些对象的结构；编号本身并不表示对象之间如何继承。

接下来，我们将分析一个具体的属性和类，了解它们分别包含哪些信息。理解这些内容后，就能知道创建新的架构对象时需要提供哪些信息。

![organizationalPerson schema class properties](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663361.webp)

图 5-3. organizationalPerson 架构类属性


### 5.2 属性（attributeSchema 对象）

Active Directory 使用 `classSchema` 类的实例表示对象类，使用 `attributeSchema` 类的实例表示属性定义。与其他目录对象一样，每个 `attributeSchema` 实例本身也包含一组属性，用于描述该属性的名称、语法和其他特性。`attributeSchema` 类继承自 `top` 类，但 `top` 中的大多数属性与这里的讨论无关。`attributeSchema` 类的完整属性列表可参阅[相关文档](http://bit.ly/Y1LQie)。

#### 剖析一个 Active Directory 属性示例

userPrincipalName（UPN）是用户登录名属性，通常采用 user@suffix 的形式。UPN 后缀可以与账户所在 DNS 域名不同，例如 europe.contoso.com 中的用户可以使用经过适当配置的 contoso.com 登录后缀。UPN 采用类似电子邮件地址的表示形式，但它不是 mail 属性，也不要求存在对应邮箱。UPN 应在林范围内满足唯一性要求；具体登录还取决于后缀识别、信任和登录策略。

> **版本说明（补充）**：原书描述的是较早版本中可能产生重复 UPN 的情况。Windows Server 2012 R2 引入林范围的 UPN、SPN 唯一性检查，现代 AD DS 在适用条件下会拒绝产生重复值的写入。旧版 DC、既有重复值或不同配置等情况仍需结合实际环境判断。重复名称可能导致登录、服务定位或同步问题，但不能保证所有环境均产生相同事件。参见 [SPN and UPN uniqueness](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/spn-and-upn-uniqueness)。

若要剖析该属性，我们需要查明已为其设置哪些值。表 5-2 显示了为 `userPrincipalName` `attributeSchema` 实例设置的属性值的一个子集。



表 5-2. userPrincipalName 的属性

| 属性的 LDAP 显示名称（lDAPDisplayName） | 属性语法（原表表示） | 属性值 |
| --- | --- | --- |
| `adminDescription` | `CASE_IGNORE_STRING` | `User-Principal-Name` |
| `adminDisplayName` | `CASE_IGNORE_STRING` | `User-Principal-Name` |
| `attributeID` | `CASE_IGNORE_STRING` | `1.2.840.113556.1.4.656` |
| `attributeSyntax` | `CASE_IGNORE_STRING` | `2.5.5.12` |
| `cn` | `CASE_IGNORE_STRING` | `User-Principal-Name` |
| `isMemberOfPartialAttributeSet` | `BOOLEAN` | `True` |
| `isSingleValued` | `BOOLEAN` | `True` |
| `lDAPDisplayName` | `CASE_IGNORE_STRING` | `userPrincipalName` |
| `name` | `CASE_IGNORE_STRING` | `User-Principal-Name` |
| `objectCategory` | `DN_STRING` | `CN=Attribute-Schema,CN=Schema,CN=Configuration,DC=mycorp,DC=com` |
| `objectClass` | `CASE_IGNORE_STRING` | `top`、`attributeSchema`（多值属性中的两个值） |
| `oMSyntax` | `INTEGER` | `64` |
| `searchFlags` | `INTEGER` | `1`（建立索引） |
| `showInAdvancedViewOnly` | `BOOLEAN` | `True` |
| `systemFlags` | `INTEGER` | `18`（类别 1 基础架构属性，属于 GC 部分属性集） |
| `systemOnly` | `BOOLEAN` | `False` |

表 5-2 描述的是 Schema NC 中定义 UPN 的 attributeSchema 对象，并不是某个用户实例的实际 UPN。该定义的管理名称为 `User-Principal-Name`（adminDescription、adminDisplayName、cn、name），其 objectCategory 指向 Attribute-Schema 类定义，objectClass 列出 top 与 attributeSchema。表中的 showInAdvancedViewOnly 用于有关管理界面的显示行为，不是 LDAP 访问权限，也不表示用户的 UPN 值不能通过普通目录查询读取。

根据该定义，可以看出 userPrincipalName 具有以下特征：

- 属于全局编录的部分属性集（Partial Attribute Set，PAS），由 isMemberOfPartialAttributeSet 和 systemFlags 表达。
- searchFlags 的最低位为 1，表示该属性建立索引。
- attributeID 是该属性定义的 OID：`1.2.840.113556.1.4.656`。
- LDAP 查询和属性访问使用 lDAPDisplayName，即 `userPrincipalName`。
- systemOnly 为 False，表示该属性并非被定义为仅由系统维护；实际写入仍需通过访问控制及服务器约束检查，不能理解为任何人都有权设置 UPN 或创建架构对象。
- isSingleValued 为 True，attributeSyntax 为 2.5.5.12 且 oMSyntax 为 64，表示实例上的 UPN 是单值 Unicode 字符串。

**补充原理：如何从架构定义推导属性行为**

表中第二列描述的是各项架构元数据字段自身的语法，而不是 UPN 实际值的语法。例如 attributeSyntax 字段用于保存语法标识；它的值与 oMSyntax 一起决定 userPrincipalName 实例属性的数据类型。区分这两个层次，才能正确理解架构对象中的布尔值、整数以及 OID。

systemFlags 是按位组合的标志。原表中的十进制 18 等于十六进制 0x12，由基础架构标志 FLAG_SCHEMA_BASE_OBJECT（0x10）与必须属于部分属性集的标志 FLAG_ATTR_REQ_PARTIAL_SET_MEMBER（0x02）组成。因此，即使不考虑 isMemberOfPartialAttributeSet 的单独设置，该必需标志也表达了 UPN 在 PAS 中的成员资格。

微软的 MS-ADA3 还给出了 UPN 属性定义的 schemaIDGUID（28630ebb-41d5-11d1-a9c1-0000f80367c1）以及适用版本中的 rangeUpper 等字段。前者是架构属性的安全描述符标识，可以用于对象特定 ACE 中表示属性级访问范围，而不是某个用户对象的 objectGUID。索引影响查询处理，PAS 影响全局编录可返回的属性范围，systemOnly 和 ACL 则涉及不同层次的写入条件，不能相互替代。

参见 [MS-ADA3：userPrincipalName](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada3/1f730d08-4f9a-44fc-b638-a5d4a7f19bc3)、[MS-ADTS：attributeSchema 的属性](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9) 和 [MS-ADA3：systemFlags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada3/e6c50dab-f1b5-44f6-ba21-0c28c9cb5f36)。

图 5-4 展示了 UPN 的架构属性设置。管理单元以复选框等控件表示有关标志或布尔属性的当前状态。




![UserPrincipalName attribute settings](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663362.png.webp)


图 5-4. UserPrincipalName 属性设置

### 5.3 属性特性

属性的若干特性会直接影响其存储方式、查询行为和安全处理。本节将介绍设计或修改架构（Schema）时需要理解的几个重要属性。

#### 属性语法

属性语法（Attribute Syntax）规定了属性可以保存的数据类型。具有编程经验的读者可以将它理解为数据类型（Data Type）。与类和属性的架构定义不同，AD 支持的语法本身并不是目录中的架构对象，而是由 Microsoft 在目录服务实现中预先定义的。因此，创建新属性时，只能从 Active Directory 已支持的语法中选择。

创建属性时，必须为其指定语法。表 5-3 列出了 22 种语法及其名称（括号中为别名）。Active Directory 使用对象标识符（OID）和 OM 语法（OM Syntax）等信息描述属性语法，分别对应架构属性 `attributeSyntax` 和 `oMSyntax`。由于 Microsoft 扩展了 X.500 原有的语法体系，不同语法可能使用相同的 OID，因此不能只根据 OID 判断数据类型；某些对象类型还需要结合 `oMObjectClass` 属性进行区分。创建属性时，应使用 Active Directory 支持的语法组合。

表 5-3. 语法定义

| 语法                                 | OID      | OM 语法 | 描述                                                         |
| ------------------------------------ | -------- | --------- | ------------------------------------------------------------ |
| 地址( Address )                      | 2.5.5.13 | 127       | 由系统内部使用。                                             |
| 布尔值( Boolean )                    | 2.5.5.8  | 1         | 真或假。                                                     |
| 不区分大小写的字符串( Case-Insensitive String ) | 2.5.5.4  | 20        | 不区分大写与小写的字符串。                                   |
| 区分大小写的字符串( Case-Sensitive String ) | 2.5.5.3  | 27        | 区分大写与小写的字符串。                                     |
| 可分辨名称（Distinguished Name，DN） | 2.5.5.1 | 127 | 用于标识 Active Directory 中目录对象的完整可分辨名称。 |
| DN-Binary | 2.5.5.7 | 127 | 同时包含二进制数据和 DN 的值。格式为 `B:<字符数>:<二进制值>:<对象 DN>`。 |
| DN-String | 2.5.5.14 | 127 | 同时包含字符串和 DN 的值。格式为 `S:<字符数>:<字符串值>:<对象 DN>`。 |
| 通用时间（Generalized-Time） | 2.5.5.11 | 24 | ASN.1 GeneralizedTime 格式，例如 `20040625234417.0Z`。 |
| 整数(枚举)( Integer (enumeration) )  | 2.5.5.9  | 10        | 32 位数字。                                                  |
| 整数( Integer )                      | 2.5.5.9  | 2         | 32 位数字。                                                  |
| 大整数( Large Integer )              | 2.5.5.16 | 65        | 64 位数字。                                                  |
| NT 安全描述符( NT Security Descriptor ) | 2.5.5.15 | 66        | 安全描述符( Security Descriptor ,SD)。                      |
| 数字字符串( Numeric String )         | 2.5.5.6  | 18        | 由数字构成的字符串。                                         |
| 对象标识符( Object ID )              | 2.5.5.2  | 6         | 一个 OID。                                                   |
| 八位字节字符串( Octet String )       | 2.5.5.10 | 4         | 字节字符串。                                                 |
| IA5 字符串（IA5-String） | 2.5.5.5 | 22 | 使用 IA5 字符集表示的字符串。 |
| 可打印字符串（Printable-String） | 2.5.5.5 | 19 | 使用 ASN.1 PrintableString 字符集表示的字符串。 |
| 副本链接( Replica-Link )             | 2.5.5.10 | 127       | 复制信息。                                                   |
| SID                                  | 2.5.5.17 | 4         | 安全标识符( Security Identifier ,SID)。                     |
| 未定义( Undefined )                  | 2.5.5.0  | 不适用    | 不是有效的语法。                                             |
| Unicode                              | 2.5.5.12 | 64        | 宽字符串。                                                   |
| UTC 时间（UTC-Time） | 2.5.5.11 | 23 | ASN.1 UTCTime 格式的时间字符串，年份使用两位数字表示。 |

多数语法都可以对应到常见的编程数据类型。如果不确定新属性应该使用哪种语法，可以参考用途相近的现有属性。例如，`userPrincipalName` 的 `attributeSyntax` 为 `2.5.5.12`，`oMSyntax` 为 `64`，因此它保存的是 Unicode 字符串。

`UTC-Time`（OM 语法 23）和 `Generalized-Time`（OM 语法 24）都是 ASN.1 时间字符串格式：前者使用两位数年份，后者使用四位数年份。Microsoft 对新建的时间属性建议使用 `Generalized-Time`。参见 [Microsoft Learn：ADSI Attribute Syntax](https://learn.microsoft.com/en-us/windows/win32/adsi/adsi-attribute-syntax) 和 [String(Generalized-Time) syntax](https://learn.microsoft.com/en-us/windows/win32/adschema/s-string-generalized-time)。

#### systemFlags

`systemFlags` 是一个重要但容易被忽略的位掩码（Bit Mask），用于指示目录服务应如何处理相应对象或属性。关于位掩码的基本原理，请参阅下文“如何使用位掩码”。Microsoft 可以在更新目录服务实现时定义新的标志位。`systemFlags` 不仅出现在类和属性的架构定义中，也可能出现在林中的其他目录对象上。需要注意，同一属性在不同类型对象上的位值可能具有不同含义。表 5-4 仅列出 `attributeSchema` 和 `classSchema` 对象中 `systemFlags` 的取值。完整列表可参阅[相关文档](http://bit.ly/Yu8rjU)。

表5-4. 类和属性对象的系统标志值

| 值 | 说明 |
| ----------------------- | ------------------------------------------------------------ |
| 1 (0x0001) | 属性( Attribute )不会被复制。 |
| 2 (0x0002) | 属性将复制到全局编录( Global Catalog ,GC)。此值应仅由 Microsoft 设置；请勿使用。而应使用 `isMemberOfPartialAttributeSet` 属性将属性添加到部分属性集( Partial Attribute Set ,PAS)。 |
| 4 (0x0004) | 该属性为构造属性，不会存储在数据库中。此值应仅由 Microsoft 设置；请勿使用。 |
| 16 (0x0010) | 类别 1 属性或类( Class )。类别 1 对象( Object )是随系统提供的基础架构( base schema )中包含的类和属性。注意：并非基础架构中的所有类和属性都标记为类别 1。 |
| 33554432 (0x02000000) | 删除对象时，不会将其移动到已删除对象容器( Deleted Objects container )。相反，墓碑( tombstone )仍保留在原始容器中。 |
| 134217728 (0x08000000) | schema对象不能重命名。 |
| 268435456 (0x10000000) | 对于配置分区( Configuration Partition )中的对象，如果设置了此标志( flag )，则可以有限制地移动对象；否则，无法移动对象。默认情况下，在配置分区下创建的新对象上不会设置此标志。此标志只能在创建对象期间设置。 |
| 536870912 (0x20000000) | 对于配置分区中的对象，如果设置了此标志，则可以移动对象；否则，无法移动对象。默认情况下，在配置分区下创建的新对象上不会设置此标志。此标志只能在创建对象期间设置。 |
| 1073741824 (0x40000000) | 对于配置分区中的对象，如果设置了此标志，则可以重命名对象；否则，无法重命名对象。默认情况下，在配置分区下创建的新对象上不会设置此标志。此标志只能在创建对象期间设置。 |
| 2147483648 (0x80000000) | 无法删除对象。 |

如何使用位掩码

掩码（Mask）是计算机科学中的基本概念，位掩码（Bit Mask）是其中常见的一种。Active Directory 中有许多属性采用位掩码表示一组开关或标志。每一位分别代表一个设置，多个设置可以同时存在。管理工具有时会将位掩码显示为十进制整数，但其底层含义仍是一组独立的二进制位，因此修改时需要特别谨慎。

下面通过一个简化示例说明位掩码的含义。假设我们使用一组标志来描述不同动物的特征：

| 描述         | 存活 | 哺乳动物 | 鸟类 | 猫  | 狗  | 鹦鹉 | 老虎 | 猴子 |
| ---------------------- | ----- | ------ | ---- | ---- | ---- | ------ | ----- | ------ |
| 位编号             | 0     | 1      | 2    | 3    | 4    | 5      | 6     | 7      |
| 位                    | 0     | 1      | 0    | 0    | 0    | 0      | 0     | 1      |
| 十进制表示 | 1     | 2      | 4    | 8    | 16   | 32     | 64    | 128    |

在此例中，我们设置了必要的位，用来描述一只尚未存活的猴子。该掩码的二进制表示为 `10000010`，十进制值为 `130`（2 + 128）。每一位代表动物的一种特征；要完整描述这只猴子，需要将“哺乳动物”和“猴子”对应的两位设为 1。

假设这只猴子最初尚未存活，因此掩码中“存活”这一位为 0。猴子出生后，需要将该位设置为 1。可以通过二进制 OR 运算完成这一操作；在本例中，两个操作数没有重叠的置位，因此 OR 的结果也等于相应数值之和：




```
10000010 OR 00000001 = 10000011 (130 + 1)
```


可以使用 Windows 计算器的程序员模式执行二进制运算。运算结果对应的十进制值为 `131`。

这看起来很简单，但管理员修改位掩码时经常会犯一个错误：直接用另一个十进制数替换管理工具中显示的值。这样可能无意中清除原有标志，或设置不相关的标志。例如，假设你要更新猴子的掩码以表示它已经存活，却误用了存活鹦鹉的十进制值 `37`。这样一来，原有的猴子标志就会丢失，掩码也会错误地描述成鹦鹉。

这里的寓意是：应始终将位掩码视为二进制数据，并据此进行修改。

##### 构造属性( Constructed Attributes )

大多数 Active Directory 属性的值直接存储在目录数据库中。构造属性（Constructed Attribute）则不同：目录服务会根据目录状态和查询上下文动态计算其值，以提供特定功能。例如，`msDS-Approx-Immed-Subordinates` 用于估算容器对象的直接子对象数量；`possibleInferiors` 列出给定对象下允许创建的对象类型；`allowedAttributesEffective` 则反映当前主体对对象具有写入权限的属性。使用构造属性时，需要注意以下限制：

- 构造属性的值不会作为普通属性值复制；每台域控制器会根据本地目录状态分别计算。
- 构造属性不能用于服务器端排序( Server-Side Sorting )。
- 通常不能在 LDAP 搜索过滤器中直接使用构造属性。`anr` 是一个特殊例外，它会触发模糊名称解析（Ambiguous Name Resolution，ANR）查询；本章后文将进一步介绍 ANR。
- 某些构造属性的计算开销较高，或只在特定查询范围内返回，因此必须使用基本范围查询（Base Scope Query）读取。例如，`tokenGroups` 需要通过针对单个对象的基本范围查询获取。

##### 类别 1 对象( Category 1 Objects )

类别 1 对象（Category 1 Object）是随 Active Directory 或 Active Directory Lightweight Directory Services（AD LDS）默认架构提供的一组类和属性。它们通过特定的架构标志进行标记，使 Microsoft 能够识别这些基础架构定义，并限制某些类型的修改。

#### schemaFlagsEx

`schemaFlagsEx` 属性从 Windows 2000 起便已存在，但直到 Windows Server 2008 才开始实际使用。该属性用于保存进一步描述架构属性特性的标志位。目前，此位掩码只定义了一个标志，见表 5-5。

表 5-5. schemaFlagsEx 的值

| 位编号 | 值     | 描述                                                         |
| ------ | ------ | ------------------------------------------------------------ |
| 1      | 1 (0x1) | 将属性标记为关键属性。无论 `searchFlags` 属性第十位的值为何，关键属性均不可添加至过滤属性集中。 |

#### searchFlags

`searchFlags` 是另一个位掩码。它最常见的用途是控制属性索引，但还可以指定其他属性处理行为。与 `systemFlags` 一样，`searchFlags` 由多个标志位组成；不同之处在于，它设置在 `attributeSchema` 定义上，用于描述相应属性的处理方式。各标志位见表 5-6。



表 5-6. SearchFlags 位

| 位编号 | 值 | 描述 |
| ---------- | ------------ | ------------------------------------------------------------ |
| 1          | 1 (0x0001)   | 为该属性创建索引。所有其他基于索引的标志都要求同时启用此标志。将链接属性标记为可索引不会产生任何效果。 |
| 2          | 2 (0x0002)   | 在每个容器中为该属性创建索引。这仅对单层 LDAP 查询有用。 |
| 3          | 4 (0x0004)   | 将属性添加到模糊名称解析( Ambiguous Name Resolution ,ANR)集。ANR 查询主要用于 Exchange 和其他通讯簿工具。ANR 属性必须已建立索引,并且必须采用 UNICODE 或 Teletex 字符串属性语法。将属性添加到此集可能会影响 Microsoft Exchange 的性能。 |
| 4          | 8 (0x0008)   | 在墓碑对象中保留此属性。此标志用于控制删除对象时保留哪些属性。 |
| 5          | 16 (0x0010)  | 复制对象时复制此值。此标志在 Active Directory 中不起任何作用;诸如 Active Directory 用户和计算机这类复制对象的工具,可以查看此标志来确定应复制哪些属性。 |
| 6          | 32 (0x0020)  | 创建元组索引。元组索引对中间搜索很有用。中间搜索的通配符位于搜索字符串的开头或中间。例如,中间搜索(`drink=*coke`)将匹配 Cherry Coke、Diet Coke 等。 |
| 7          | 64 (0x0040)  | 创建子树索引。此索引旨在提高虚拟列表视图( Virtual List View ,VLV)查询的性能。 |
| 8          | 128 (0x0080) | 将该属性标记为机密。只有对如此标记的属性同时拥有读取属性( Read Property )和控制访问( Control Access )权限的用户,才能查看它。 |
| 9          | 256 (0x0100) | 从不审核对此属性的更改。此标志是 Windows Server 2008 中的新增标志。审核相关内容参见《Active Directory》第 4 卷第 16 章。 |
| 10         | 512 (0x0200) | 将此属性包含在只读域控制器( Read-Only Domain Controller ,RODC)筛选属性集中。RODC 和筛选属性集参见《Active Directory》第 2 卷第 9 章。 |

##### 索引属性( Indexed Attributes )

属性索引（Attribute Indexing）可以提高 LDAP 查询性能。启用索引后，目录服务会为属性值维护专门的索引结构，使查询能够缩小需要检查的对象范围，而不必扫描整个目录。索引类型还可以通过 `searchFlags` 中的其他标志位进行调整。使用索引时，需要注意以下几点：

- 对索引属性执行按位匹配的查询，通常无法直接利用普通属性值索引。目录服务需要检查候选值中的标志位，因此可能仍需枚举大量对象。例如，针对 `systemFlags` 或 `userAccountControl` 等位掩码属性进行按位 LDAP 匹配时，就可能出现这种情况。

- 对索引属性使用逻辑非（NOT）条件，通常会使该条件无法有效利用索引。为了确定哪些对象不满足指定条件，目录服务可能需要检查搜索范围内的大量对象。

- 链接属性（Linked Attribute）具有隐式索引行为，因此单独修改该标志通常不会改变其索引方式。

- 人们常认为，对于具有多值或非唯一值的属性，无法构建索引或索引无法很好地工作。这种观点是错误的。在最初的 Active Directory 测试版中，曾对多值和非唯一值存在顾虑，但围绕这些问题已经得到解决。这个话题最常针对 `objectClass` 属性提出，并被说成是 Microsoft 在 Windows Server 2008 之前默认不对该属性编制索引的原因。

  如果在林( Forest )中安装了 Exchange Server 2007 schema扩展( Schema Extension )，则 `objectClass` 会作为此schema扩展的一部分编制索引。

Windows Server 2008 及更高版本的域控制器（Domain Controller，DC）对 `objectClass` 采用了特殊的索引处理方式。即使 `searchFlags` 中没有显式设置普通索引标志，这些版本的 DC 也会为 `objectClass` 建立索引。较旧的 Windows 2000 或 Windows Server 2003 DC 不一定具有相同的行为，因此在混合版本环境中，应用程序连接到不同 DC 时，查询性能可能出现差异。规划架构更新和 DC 升级时，应考虑这种版本差异。

为属性建立索引通常可以提高 LDAP 查询性能，但索引也会占用额外的磁盘空间。尤其是当某个属性在大量目录对象上都有值时，其索引可能显著增加数据库体积。

生成索引也会消耗域控制器的 CPU、磁盘 I/O 和内存资源。索引本身不会作为普通目录数据进行复制，因此林中的每台 DC 都需要根据本地数据库独立构建相应索引。构建时间取决于待索引的数据量以及域控制器的硬件性能。

Windows Server 2012 的 DC 支持*延迟索引（Deferred Indexing）*。启用该功能后，DC 不会立即构建新索引，而是在重新启动或收到 `UpdateSchemaNow` LDAP 请求时再执行索引生成。要启用延迟索引，需要修改林范围的 `dsHeuristics` 值，将第 19 个字符设置为 `1`。有关 `dsHeuristics` 的修改方法，请参阅《Active Directory》第 4 卷第 16 章。

##### 模糊名称解析( Ambiguous name resolution ,ANR )

*模糊名称解析*（Ambiguous Name Resolution，ANR）常用于通讯簿搜索。它允许客户端提交一个较简单的查询，由 Active Directory 将其扩展为针对多个属性的组合搜索。这样，用户只需输入姓名或其他部分信息，就可能找到与该信息匹配的目录对象。例如，提交 `(anr=Joe Richards)` 时，目录查询处理器会将该条件扩展为包含多个 ANR 属性的 OR 查询，并在适用字段上使用前缀匹配。在安装了 Exchange Server 2010 的 Windows Server 2012 Active Directory 环境中，该查询可能扩展为：




```
 (
 (|
   (displayName=joe richards*)
   (givenName=joe richards*)
   (legacyExchangeDN=joe richards)
   (msDS-AdditionalSamAccountName=joe richards*)
   (msDS-PhoneticCompanyName=joe richards*)
   (msDS-PhoneticDepartment=joe richards*)
   (msDS-PhoneticDisplayName=joe richards*)
   (msDS-PhoneticFirstName=joe richards*)
   (msDS-PhoneticLastName=joe richards*)
   (physicalDeliveryOfficeName=joe richards*)
   (proxyAddresses=joe richards*)
   (name=joe richards*)
   (sAMAccountName=joe richards*)
   (sn=joe richards*)
   (&
     (givenName=joe*)
     (sn=richards*)
   )
   (&
     (givenName=richards*)
     (sn=joe*)
   )
 )
 )
```


由此可见，一个简短的 ANR 查询可能被扩展为包含许多条件的 LDAP 过滤器。因此，向 ANR 属性集添加自定义属性前，应评估查询规模和对通讯簿搜索性能的影响。



##### 在墓碑( tombstone )中保留属性

对象删除并转换为墓碑（Tombstone）时，哪些属性值会被保留，取决于 `searchFlags` 中的相应设置以及目录服务内部定义的保留规则。管理员可以通过“在墓碑中保留”（Preserve on Tombstone）标志，指定额外需要保留的属性。墓碑中保留的属性越多，后续恢复对象时需要从其他来源重建的数据就越少。不过，启用 Active Directory 回收站后，对象会先进入可恢复的已删除对象状态；此时不应将回收站对象与传统墓碑的属性保留机制混为一谈。

即使设置了正确的 `searchFlags` 标志，也并非所有属性都能保留在墓碑中。链接属性（Linked Attribute），例如组成员关系，具有不同的存储和复制机制，不能通过该标志强制保留。如果对链接属性设置了墓碑保留标志，Active Directory 会忽略这一设置。

有关墓碑和活动目录回收站的详细信息，请参阅《Active Directory》第 4 卷第 18 章。

##### 子树索引( Subtree Index )

子树索引可以提高以特定属性排序的虚拟列表视图（Virtual List View，VLV）查询效率，也有助于避免大型目录中常见的“关键扩展不可用”（Critical Extension Unavailable）错误。默认情况下，目录服务执行 VLV 查询后，会将结果集放入内部临时表，再进行排序。临时表的大小受查询策略中的 `MaxTempTableSize` 限制，默认值为 10,000 条记录。如果结果集超过该限制，查询就可能失败并返回上述错误。启用子树索引后，AD 可以减少对临时表的依赖，从而改善性能并降低触发该限制的可能性。

##### 元组索引( Tuple Index )

普通属性索引主要针对精确匹配以及属性语法支持的尾部通配符查询进行优化，例如 `(name=joe*)`。如果通配符出现在字符串开头或中间，例如 `(name=*oe)`，查询性能可能较差。若关键应用程序频繁执行此类中间匹配查询，可以考虑为该属性启用元组索引（Tuple Index）。配置方法与普通索引类似，只需在属性的 `searchFlags` 位掩码中设置相应标志。

元组索引的开销通常高于普通索引，会使 Active Directory 数据库（`ntds.dit`）增长更多。此外，写入或更新属性值时也需要维护相应索引，因此会带来一定的性能成本。单次更新的影响可能不明显，但批量写入大量属性时，额外开销会更加突出。

##### 机密性

Windows Server 2003 Service Pack 1 为 `searchFlags` 增加了机密属性（Confidential Attribute）标志。启用该标志后，主体若要读取该属性，除了需要读取属性（Read Property）权限，还必须拥有相应的控制访问（Control Access）权限。此功能主要用于保护敏感用户信息，例如社会安全号码（Social Security Number，SSN）及其他个人数据。默认情况下，Administrators 和 Account Operators 等高权限组对用户对象具有广泛权限，因此仍可能读取机密属性。任何其他拥有相应完全控制权限的主体也可能读取这些数据，这再次说明不应随意授予目录对象过宽的权限。还需注意，未运行 Windows Server 2003 SP1 或更高版本的 DC，以及林中处理部分属性集（Partial Attribute Set，PAS）的旧版 GC，可能不会按预期执行机密属性访问检查。

机密属性功能是为弥补 Active Directory 原有访问控制模型中的某些限制而引入的。目录对象上可能存在大量显式的读取属性授予 ACE，逐一调整这些权限既困难又容易出错。通过机密属性标志，管理员可以在保留现有 ACL 结构的同时，为特定属性增加额外的读取条件。

机密属性功能受到一项重要限制：类别 1 属性（Category 1 Attribute）不能通过该标志设置为机密。类别 1 属性属于默认 AD 架构中的基础属性，其中也包括电话号码、地址和员工 ID 等组织可能希望保护的信息。该功能主要用于保护通过架构扩展添加的自定义属性，因此对于只使用默认架构的组织，其适用范围会受到限制。

> **警告**：严禁修改 `searchFlags` 以在 Category 1 属性上启用机密性。如果尝试更改这些属性之一的 `searchFlags` 以设置机密标志，将收到错误消息。

AD LDS 默认架构对象的安全描述符通常不包含大量显式的读取属性授予 ACE。因此，实例化对象后，属性访问更多依赖继承的权限设置。管理员可以利用这一特点，通过适当的继承拒绝 ACE 保护属性，而不必完全依赖机密属性标志。

接下来需要讨论如何管理对机密属性的访问。遗憾的是，Microsoft 并未提供专门用于配置这类权限的独立管理工具。若要允许某个主体读取对象上的特定机密属性，需要在对象的访问控制列表（Access Control List，ACL）中添加相应的授予 ACE，并为该主体授予针对该属性的控制访问（Control Access）权限。

常见的图形用户界面（Graphical User Interface，GUI）工具既不能直接授予这种细粒度权限，也无法完整显示由其他工具设置的权限。命令行工具 `dsacls.exe` 稍有不同：它可以显示部分权限信息，但不能方便地创建所需的属性级控制访问 ACE。通过 GUI 或 `dsacls.exe` 授予对象完全控制或所有控制访问权限，虽然可以绕过配置困难，却违反最小权限原则，并不适合作为常规方案。

Windows Server 2008 及更高版本的远程服务器管理工具（Remote Server Administration Tools，RSAT）所附带的 LDP 版本能够正确修改 ACL，因此可用于配置机密属性的访问权限。即使林中的 DC 运行较旧版本的 Windows Server，也可以从管理工作站使用相应版本的 LDP。有关修改对象 ACL 的详细信息，请参阅《Active Directory》第 4 卷第 16 章。

##### 属性更改审核

从 Windows Server 2008 开始，目录服务审核机制相较早期版本有了较大改进。在 Windows 2000 和 Windows Server 2003 中，目录服务审核主要由一项域范围的策略“审核目录服务访问”控制。启用后，系统会记录大量目录服务访问事件。在繁忙环境中，这可能导致安全日志迅速增长，使审计结果难以管理，因此很难有选择地启用所需事件。

Windows Server 2008 及更高版本的域控制器（Domain Controller，DC）将目录服务审核细分为四个子类别：

- 目录服务访问( Directory Service Access )
- 目录服务更改( Directory Service Changes )
- 目录服务复制( Directory Service Replication )
- 详细目录服务复制( Detailed Directory Service Replication )

我们目前特别关注的是目录服务更改子类别。我们将在第 16 章中更详细地讨论新的审核基础结构。

默认情况下，属性更改是否生成审核事件仍取决于系统访问控制列表（System Access Control List，SACL）中的审核规则。为了减少日志噪声，可以在属性的 `searchFlags` 位掩码中设置第 9 位，禁用该属性的更改审核。Windows Server 2008 的图形管理工具没有提供便捷的交互方式来设置这一标志；具体方法见下文侧栏。

控制属性更改审核

若不手动执行二进制运算,GUI 工具并未提供控制属性 `searchFlags` 掩码中位 9 的简便机制。幸运的是,通过组合使用 *adfind* 和 *admod* 工具,即可轻松实现此更改。

在下面的示例中,我们将禁用 `description` 属性的更改审核:




```
adfind -sc s:description searchFlags -adcsv | admod -safety 1 -expand
searchFlags::{{searchFlags:SET:0x0100}}
```


在下面的示例中,我们将启用 `description` 属性的更改审核:




```
adfind -sc s:description searchFlags -adcsv | admod -safety 1 -expand
searchFlags::{{searchFlags:CLR:0x0100}}
```


请注意,您可以将此模式用于切换 Active Directory 中的任意位掩码标志。

##### 筛选属性集( Filtered Attribute Set )

筛选属性集（Filtered Attribute Set）是 Windows Server 2008 引入的只读域控制器（Read-Only Domain Controller，RODC）安全机制之一。管理员可以配置 RODC，使其不复制 Active Directory 架构中指定的某些属性。第 9 章将详细介绍 RODC；这里先结合筛选属性集说明相关概念。

RODC 的设计理念是:默认情况下,运行 RODC 的服务器被视为已遭入侵。因此,有些属性我们可能不希望存储在 RODC 上,因为它们可能包含敏感信息。例如,包含应用程序特定机密的schema扩展、社会安全号码等机密数据,等等。

你可以应用侧栏控制属性更改审核中所示的过程,以控制属性是否包含在筛选属性集中。应切换位 `0x200`,而不是位 `0x100`。

> **警告**：不能将 `schemaFlagsEx` 属性中定义为关键属性的特性包含在筛选属性集中。

#### 属性集与 attributeSecurityGUID

属性集（Property Set）将在第 16 章讨论 Active Directory 权限时详细介绍。这里先说明，它的定义和成员关系涉及配置命名上下文与架构命名上下文。属性集的部分信息保存在配置容器（Configuration Container）的 `cn=extended-rights` 子容器中，其他关联信息则保存在架构中。

属性集在 `cn=extended-rights` 容器中以 `controlAccessRight` 对象表示。该对象通过两个属性与架构定义建立关联：`appliesTo` 和 `rightsGuid`。`appliesTo` 保存适用对象类的 `schemaIDGUID` 字符串；`rightsGuid` 则对应属性集的 GUID。属于该属性集的 `attributeSchema` 对象，会在 `attributeSecurityGUID` 属性中保存相应的 GUID，以标识其成员身份。

#### 链接属性

链接属性（Linked Attribute）用于表示目录对象之间的关联，由正向链接（Forward Link）和反向链接（Back Link）组成。AD 支持以 `attributeSyntax` 为 `2.5.5.1`、`2.5.5.7` 或 `2.5.5.14` 的属性作为正向链接，与语法为 `2.5.5.1` 的反向链接配对。典型例子是组的 `member` 属性和成员对象的 `memberOf` 属性：前者记录成员关系，后者由目录服务根据相应的正向链接维护。

两个 `attributeSchema` 对象通过各自的 `linkID` 建立配对关系。链接 ID 在架构中必须唯一。正向链接使用正偶数，反向链接使用该正向链接 ID 加一所得的正奇数。链接关系必须在首次定义属性时建立。

虽然理论上可以自行分配一对不冲突的 `linkID`，但更稳妥的做法是让目录服务自动分配。需要兼容 Windows 2000 的旧式架构扩展时，自动分配方式可能不适用；原书记录的历史流程是通过 [schemreg@microsoft.com](mailto:schemreg@microsoft.com) 申请唯一的链接 ID。该邮箱属于原书出版时期的联系信息，实际操作前应确认当前申请流程是否仍然有效。

要让目录服务自动分配一对链接 ID，请按以下步骤操作：

1. 创建正向链接属性，并将 `linkID` 属性填充为值 `1.2.840.113556.1.2.50`。
2. 重新加载schema缓存。
3. 创建反向链接属性，并将 `linkID` 属性填充为在步骤 1 中创建的正向链接属性的 `lDAPDisplayName`。
4. 重新加载schema缓存。

#### MAPI 标识符( MAPI ID )

若要在 Exchange 全局地址列表（Global Address List，GAL）中显示某个属性，该属性必须在 Active Directory 架构中具有对应的 MAPI ID。将 MAPI ID 写入 `attributeSchema` 对象的 `mAPIId` 属性后，Exchange 管理员便可以使用详细信息模板编辑器（Details Template Editor，见图 5-5）将该属性添加到通讯簿。MAPI ID 没有统一的中央分配机构，因此手动分配时可能发生冲突。如果架构主机（Schema Master）运行 Windows Server 2008 或更高版本，Active Directory 可以在创建属性时自动分配 MAPI ID。操作步骤如下：

1. 创建新属性，并将 `mAPIId` 属性的值设置为 `1.2.840.113556.1.2.49`。
2. 重新加载schema缓存。

AD 会在 `61,440` 至 `65,520` 的范围内分配下一个可用的 MAPI ID。

![The details Template Editor](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663363.png.webp)

图 5-5. 详细信息模板编辑器

> **注意**：如果尝试创建新属性并显式指定保留范围 `61,440` 到 `65,520` 内的 MAPI ID，则 AD 将返回“Will not perform”错误。

### 5.4 类( classSchema 对象)

架构中的每个对象类都由一个 `classSchema` 对象表示。`classSchema` 类的完整属性列表可参阅[相关文档](http://bit.ly/11l2Y1u)。

#### 对象类类别( Object Class Category )与继承

对象类（Class）可以通过继承复用其他类定义的属性。假设我们要在架构中定义两种新对象，分别表示营销部门用户和财务部门用户。两者都需要现有 `user` 类的全部属性，但财务用户还需要三个专用属性，营销用户则需要另外七个属性，而且两组新增属性互不相同。我们可以分别创建 `marketing-user` 和 `finance-user` 两个类，并为它们定义各自的属性。为了避免重复列出 `user` 类已有的所有属性，只需将两个新类的 `subClassOf` 属性都设置为 `user`。这样，它们就会继承 `user` 类的属性，再分别增加各自需要的属性。图 5-6 概括了这一结构。

![Marketing and finance subclasses](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663364.webp)

图 5-6. 营销和财务子类

可以将 Active Directory 架构中的类关系理解为一棵继承树。树的根类是 `top`，它最初由 X.500 规范定义，包含所有目录对象共有的基础属性。部分类直接继承自 `top`，其他类则位于继承树的更下层。每个类通过 `subClassOf` 指定其父类，并由此继承父类的属性。Active Directory 使用 `objectClassCategory` 将类分为三种类型：

- **结构型( Structural )**

  结构型类（Structural Class）可以直接用于创建 Active Directory 对象。例如，`user` 和 `group` 都是结构型类。

- **抽象型( Abstract )**

抽象类（Abstract Class）用于定义可供其他类继承的属性，但不能直接创建该类的实例。抽象类本身也可以继承其他类，并在自身定义额外属性。它与结构型类的主要区别在于，Active Directory 不允许直接实例化抽象类。如果熟悉面向对象编程，可以将其理解为编程语言中的抽象类。

- **辅助类( auxiliary class )**

  辅助类（Auxiliary Class）用于定义一组可附加到其他类的属性。结构型类和抽象类可以通过辅助类继承这些属性，而不必将属性直接定义在自身的类对象中。因此，辅助类也可以看作对相关属性的一种分组机制。

按照 X.500 的类继承规则，辅助类不能继承结构型类；抽象类则只能继承其他抽象类。

> **注意**：为兼容早期 X.500 定义，`objectClassCategory` 实际上还包含第四种类别。1993 年版 X.500 规范将对象类划分为结构型、抽象型和辅助型；但在 1988 年版规范下定义的旧对象类并不完全符合这三种分类。此类对象在架构中使用一种称为 *88-Class* 的特殊类别表示。

以用户和计算机账户为例，`user` 类与 `computer` 类都是结构型类，可以直接在 Active Directory 中创建相应对象。`computer` 类继承自 `user` 类，因此计算机对象也拥有用户类定义的属性。`user` 类则继承自 Type-88 类 `organizationalPerson`；后者又继承自抽象类 `person`，而 `person` 最终继承自根类 `top`。因此，`computer` 对象可用的属性不仅包括 `computer` 和 `user` 类直接定义的属性，也包括沿继承链从 `organizationalPerson`、`person` 和 `top` 继承的属性。图 5-7 展示了这一关系。

Microsoft 的 `user` 类并不只是 X.500 标准中相关类的简单组合。例如，Windows 使用安全标识符（Security Identifier，SID）标识安全主体，而早期 X.500 模型并未包含这一机制。为补充用户对象所需的属性，Microsoft 定义了多个辅助类，并将它们纳入 `user` 类的组成中，包括 `mailRecipient`、`securityPrincipal`、`posixAccount` 和 `shadowAccount`。`mailRecipient` 提供与电子邮件地址和邮件账户相关的属性；`securityPrincipal` 则提供 SID 及其他安全属性。`shadowAccount` 和 `posixAccount` 是 Windows Server 2003 R2 中为支持 Microsoft Services for UNIX（SFU）而加入的辅助类。

使用 ADSI Edit 可以直观地查看这些继承关系。例如，查看用户对象的 `objectClass` 属性，通常会看到 `top`、`person`、`organizationalPerson` 和 `user` 等值。这表示该对象属于继承链中的这些类。计算机对象的 `objectClass` 属性还会包含 `computer`。如果查看架构中 `computer` 类的 `subClassOf` 属性，会发现它指向 `user`；而 `user` 类的 `subClassOf` 又指向 `organizationalPerson`，后续继承关系依此类推。图 5-7 展示了这一继承链。




![Inheritance relationships](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663365.webp)


图 5-7. 继承关系

#### 剖析一个 Active Directory 类示例

下面进一步分析 `user` 类。使用 ADSI Edit 等工具，可以查看对应 `classSchema` 对象的属性和值。表 5-7 列出了其中一部分。



表 5-7. `user` 类部分属性及值列表

| 用户属性的 LDAP 显示名称( LDAP-Display-Name ) | 用户属性的语法( Syntax ) | 用户属性中包含的值 |
| ---------------------------------- | ----------------------- | ------------------------------------------------------------ |
| `adminDescription`                 | `CASE_IGNORE_STRING`    | `User`                                                       |
| `adminDisplayName`                 | `CASE_IGNORE_STRING`    | `User`                                                       |
| `auxiliaryClass`                   | `CASE_IGNORE_STRING`    | `posixAccount shadowAccount`                                 |
| `cn`                               | `CASE_IGNORE_STRING`    | `User`                                                       |
| `defaultHidingValue`               | `BOOLEAN`               | `False`                                                      |
| `defaultSecurityDescriptor`        | `CASE_IGNORE_STRING`    | 默认安全描述符( Security Descriptor )的 SDDL 文本编码表示       |
| `governsID`                        | `CASE_IGNORE_STRING`    | `1.2.840.113556.1.5.9`                                       |
| `lDAPDisplayName`                  | `CASE_IGNORE_STRING`    | `user`                                                       |
| `name`                             | `CASE_IGNORE_STRING`    | `User`                                                       |
| `nTSecurityDescriptor`             | `SECURITY_DESCRIPTOR`   | 该类安全描述符的二进制表示                                     |
| `objectCategory`                   | `DN_STRING`             | `cn``=``Class-Schema`,`cn``=``Schema`,`cn``=``Configuration`, `dc``=``mycorp`,`dc``=``com` |
| `objectClass`                      | `CASE_IGNORE_STRING`    | `top; classSchema`(多值属性的两个值)                          |
| `objectClassCategory`              | `INTEGER`               | `1`                                                          |
| `rDNAttID`                         | `CASE_IGNORE_STRING`    | `cn`                                                         |
| `schemaIDGUID`                     | `OCTET_STRING`          | 唯一标识此类的 GUID                                            |
| `showInAdvancedViewOnly`           | `BOOLEAN`               | `True`                                                       |
| `subClassOf`                       | `CASE_IGNORE_STRING`    | `organizationalPerson`                                       |
| `systemAuxiliaryClass`             | `CASE_IGNORE_STRING`    | `securityPrincipal mailRecipient`                            |
| `systemMayContain`                 | `CASE_IGNORE_STRING`    | 各种属性(参见相关讨论)                                        |
| `systemPossSuperiors`              | `CASE_IGNORE_STRING`    | `builtinDomain organizationalUnit domainDNS`                 |

通过检查以下属性值，可以了解 `user` 类的以下信息：

- 该类的管理描述、管理显示名称、CN 和名称均为 `User`（`adminDescription`、`adminDisplayName`、`cn`、`name`）。
- 该对象本身是 `classSchema` 类的实例（`objectCategory` 和 `objectClass`）。
- 该对象类定义继承自 `top`，并由 `classSchema` 类表示（`objectClass`）。
- 该类定义对象具有安全描述符（Security Descriptor），用于控制谁可以访问和修改该架构对象（`nTSecurityDescriptor`）。
- 创建 `user` 类的新实例时，如果没有显式指定安全描述符，目录服务会使用 `defaultSecurityDescriptor` 中定义的默认安全描述符。
- `user` 类的实例默认不会隐藏（`defaultHidingValue`）。
- `user` 类的架构定义仅在启用“高级功能”后显示（`showInAdvancedViewOnly`）。
- `user` 类的 OID 为 `1.2.840.113556.1.5.9`（`governsID`）。
- 除了继承链上的 `top` 等类，`user` 类还通过系统辅助类继承 `securityPrincipal` 和 `mailRecipient` 的属性（`objectClass` 和 `systemAuxiliaryClass`）。
- `shadowAccount` 和 `posixAccount` 也可以作为辅助类与用户对象关联。
- `user` 类直接继承自 `organizationalPerson`（`subClassOf`）。
- 创建该类实例的 RDN 时，使用的属性类型为 `cn`（`rDNAttID`）。
- Active Directory 允许将该类的实例直接创建在 `systemPossSuperiors` 列出的三种父对象之下。
- 该类属于结构型类（Structural Class）（`objectClassCategory`）。
- `user` 类的实例可以包含 `systemMayContain` 所列的多种属性。

##### 继承如何影响 mustContain、mayContain、possSuperiors 和 auxiliaryClass

下面来看 `mustContain`、`mayContain`、`auxiliaryClass`、`possSuperiors` 及其系统属性。示例中，`user` 类定义了 `systemPossSuperiors`、`systemMayContain` 和 `systemAuxiliaryClass`，这些系统属性在创建该类时确定，管理员不能直接修改。这里没有列出 `systemMustContain`，说明该类没有通过这一系统属性定义额外的强制属性。若要为 `user` 类增加属性，可以使用 `mayContain` 添加可选属性，或通过 `auxiliaryClass` 关联辅助类。例如，安装 Exchange 架构扩展时，`user` 类可能会在 `auxiliaryClass` 中加入以下三个 Exchange 相关辅助类：

- `msExchMailStorage`
- `msExchCustomAttributes`
- `msExchCertificateInformation`

创建用户对象时所需的某些属性，并不会直接出现在 `user` 类的 `mustContain` 列表中。这是因为 `objectSid`、`sAMAccountName` 等属性可能来自该类继承的其他类或辅助类。强制属性既可以在 `auxiliaryClass` 或 `systemAuxiliaryClass` 引用的辅助类中定义，也可以定义在继承树上层的父类中。例如，`sAMAccountName` 和 `objectSid` 都由 `securityPrincipal` 类提供。

> **警告**：不要将“类必须包含某项属性”与“创建对象实例时必须由调用者显式设置该属性”混为一谈。某些必需属性由系统管理，只能由目录服务设置；另一些属性会自动填充；只有部分属性需要由创建对象的应用程序或管理员提供。不同 Windows 和 AD LDS 版本对这些要求也可能有所不同，因此不能仅凭类的 `mustContain` 定义，就断定创建对象时必须手动提交哪些属性。

同样的原则也适用于 `mayContain`。要确定某个类最终允许包含哪些属性，必须沿继承链向上检查所有父类，并汇总各级继承的 `mayContain` 定义。

`possSuperiors` 的有效值也会受到继承关系影响。它可以包含当前类自身定义的父对象类型，也可以包含其父类及更高层祖先类所定义的父对象类型。以 `user` 类为例，其有效 `possSuperiors` 不仅来自自身定义，还包括 `organizationalPerson`、`person` 和 `top` 等继承链上的类。

##### 使用 Active Directory 架构管理单元( Active Directory Schema snap-in )查看 user 类

图 5-8 展示了在 Active Directory 架构管理单元中查看 `user` 类时的常规属性页。

![User class schema entry general settings](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663366.webp)

图 5-8. user 类架构条目常规设置

`user` 类的许多核心架构属性在定义后不能随意修改，包括：

- `governsID`
- `subClassOf`
- `schemaIDGUID`
- `systemMustContain`
- `rDNAttID`
- `systemPossSuperiors`
- `objectClassCategory`
- `systemMayContain`
- `systemOnly`
- `systemAuxiliaryClass`
- `objectClass`
- `subClassOf`

图 5-9 展示了 `user` 类的关系设置（Relationship Settings），包括 `subClassOf`、`auxiliaryClass`、`possSuperiors`、`systemAuxiliaryClass` 和 `systemPossSuperiors`。在该示例中，`user` 类通过五个辅助类继承属性。

![User class schema entry relationship settings](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663367.webp)

图 5-9. user 类架构条目的关系设置

第三个也是最后一个需要查看的页面是 `user` 类的“属性”（Attributes）选项卡，如图 5-10 所示。该页面列出了 `mustContain`、`systemMustContain`、`mayContain` 和 `systemMayContain` 等属性。

> **注意**：您还可以通过浏览 Active Directory 架构 MMC 管理单元左侧树中的类( class )，来查看附加到该类的属性( attribute )。该类的所有属性都将列在右侧的主窗格中。

#### 动态链接辅助类( Dynamically Linked Auxiliary Classes )

动态链接辅助类（Dynamically Linked Auxiliary Class）是许多 LDAP 目录支持的功能：管理员可以将辅助类关联到单个目录对象，而不必将其添加到架构中某个对象类的全局定义中。这为应用程序开发人员提供了更大的灵活性，使其能够复用现有的结构型类和辅助类，而无需修改整个架构中的类关系。

![User class schema entry attribute settings](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663368.webp)

图 5-10. 用户类架构条目属性设置

> **注意**：动态链接辅助类( auxiliary class )要求林( forest )运行在 Windows Server 2003 林功能级别( forest functional level )或更高版本。

要将辅助类动态链接到某个对象，需要修改该对象的 `objectClass` 属性，将辅助类名称添加进去。使用前，必须确保辅助类要求的 `mustContain` 和 `systemMustContain` 属性均已满足。若要移除动态链接的辅助类，应先清除该辅助类所引入属性的值，再从对象的 `objectClass` 属性中删除相应的辅助类名称。

来看一个示例。假设一个林包含多个域，每个域分别对应公司中的一个部门，各部门负责管理自己的用户对象。其中，名为 Toasters 的部门希望为本部门员工添加一组专用属性。在 Windows 2000 中，通常需要先在架构中创建这些属性和相应的辅助类，再将辅助类加入 `user` 类的 `auxiliaryClass` 属性。这样一来，林中的所有用户对象都可以使用这些属性。若每个部门都采用相同做法，整个林中的用户对象就会暴露大量并非所有部门都需要的属性。Windows Server 2003 引入动态链接辅助类后，仍然需要在架构中定义属性和辅助类，但不必修改 `user` 类的全局 `auxiliaryClass` 定义；各部门可以只将自己的辅助类动态链接到本部门的用户对象，从而减少不必要的属性暴露。

> **警告**：动态链接到对象的辅助类会出现在该对象的 `objectClass` 属性中；静态关联的辅助类则不会以相同方式出现在该属性值列表中。因此，某些应用程序如果只检查对象类的架构定义或对象的 `objectClass` 属性，可能无法正确判断对象当前实际可用的属性。

### 5.5 小结

本章介绍了 Active Directory 的内部数据模型——架构（Schema），以及它与 X.500 目录服务模型之间的关系。我们说明了 OID 编号体系的用途和使用方式，也介绍了架构扩展时必须保持唯一的标识符，例如属性前缀和链接 ID。

随后，我们以 `userPrincipalName` 为例，说明属性及其语法如何通过 `attributeSchema` 对象定义；并介绍对象类如何以 `classSchema` 对象的形式存储，以及如何将属性关联到类。通过分析 `user` 类，我们进一步说明了类继承和辅助类的组成方式。最后，本章介绍了 Windows Server 2003 引入的动态链接辅助类，以及这一机制对架构扩展的意义。

第 17 章将在本章内容的基础上，进一步介绍如何规划、设计和实施架构扩展。

------

[1] X.500 标准定义的名称通常不遵循此方法。例如,Common-Name 属性的 LDAP-Display-Name 为 `cn`,而 Surname 属性的 LDAP-Display-Name 为 `sn`。

---

## 第 6 章 站点拓扑与 Active Directory 复制

本章介绍 Active Directory 的一项核心机制：多主复制（Multimaster Replication）。AD 是较早采用多主复制的 LDAP 目录服务之一。传统目录通常采用单主复制（Single-master Replication）：所有更新先提交给唯一的主服务器，再由主服务器复制到其他服务器，Windows NT 4.0 就采用了这种模式。单主模式容易形成更新路径上的单点故障；远端客户端访问主服务器时还会受到网络延迟影响，而且所有更新都从同一位置发起，也会限制复制效率。AD 通过多主复制缓解了这些问题，但同时需要合理规划站点拓扑（Site Topology），描述网络连接情况，为域控制器之间的复制提供依据。在大型环境中，这项规划可能相当复杂。

本章先介绍站点与复制的基本概念。第 14 章将进一步讨论网络的物理布局、知识一致性检查器（Knowledge Consistency Checker，KCC）如何建立和维护复制连接，以及站点、站点链接和复制拓扑的设计与调整。

### 6.1 站点拓扑

AD 站点拓扑（Site Topology）是对网络连接关系的逻辑描述，用于规划目录复制，并帮助客户端定位林中的分布式资源。其主要组件包括站点（Site）、子网（Subnet）、站点链接（Site Link）、站点链接桥（Site Link Bridge）和连接对象（Connection Object）。这些组件都是存储在配置命名上下文中的目录对象，其定义会复制到林中的域控制器，使各 DC 能够据此建立复制连接并定位资源。

![Active Directory 站点内与站点间复制拓扑](./image/diagrams/ad-site-replication-topology.svg)

*补充示意图：站点链接、桥头服务器与 KCC/ISTG 在站点间复制拓扑中的关系。站点链接描述复制拓扑的逻辑成本和计划，不等于物理网络路由；图中成本仅为示例。*

#### 站点和复制管理工具

Microsoft 提供了 Active Directory 站点和服务 MMC 管理单元（`dssite.msc`），用于管理复制拓扑。通过该管理单元，可以浏览站点容器（Sites Container），查看其中的站点拓扑对象和连接对象。站点容器位于配置命名上下文（Configuration Naming Context）的 Configuration 容器之下。管理员可以使用该工具创建站点、子网、站点链接、站点链接桥和连接对象，也可以配置复制计划及站点链接的成本等参数。

除了站点和服务管理单元，`repadmin` 命令行工具也是管理和排查复制问题的重要工具，值得熟悉。Windows Server 2012 还新增了许多用于管理复制的 PowerShell cmdlet。若要列出这些 cmdlet，可以在 Windows PowerShell 中运行 `Get-Command *-ADReplication*`。

> **注意**：如果要在 Windows 2000 或 Windows Server 2003 上查找 *repadmin*，可以在 Microsoft 提供的 Windows 支持工具( Windows Support Tools )下载中找到它。

#### 子网

子网（Subnet）是 IP 地址空间中的一个网络范围，由网络地址和子网掩码（Subnet Mask）共同定义。子网掩码通常用掩码位数表示。例如，`255.255.255.0` 是 24 位掩码；如果网络地址为 `10.5.20.0`，则可表示为 `10.5.20.0/24`。Active Directory 中的子网对象是对网络子网的逻辑描述，不一定要与物理网络划分完全一致。例如，某栋建筑可能实际使用两个 /24 子网：`10.5.20.0/24` 和 `10.5.21.0/24`；在 AD 中，也可以将它们汇总为一个 `10.5.20.0/23` 子网对象。

> **注意**：这些示例都表示 IP 版本 4( IPv4 )子网( Subnet )。Windows Server 2008 引入了对 IP 版本 6( IPv6 )子网以及 Active Directory 中域控制器( Domain Controller ,DC)的支持。子网划分的相同概念仍然适用；不过，其地址和子网要大得多。IPv4 使用 32 位寻址，而 IPv6 使用 128 位寻址。

必须在 Active Directory 中定义子网信息，因为客户端通常依据自身的 IP 地址判断网络位置，而子网对象正是将 IP 地址范围映射到站点（Site）的依据。缺少这些映射时，客户端就难以准确判断应优先使用哪个站点中的分布式资源。默认情况下，Active Directory 不会预先定义任何子网。有关添加子网映射的步骤，请参阅下文侧栏。



向站点添加子网

通过 Active Directory 站点和服务( Active Directory Sites and Services )管理单元向站点添加子网时，必须按 *网络地址/掩码位数( bits masked )* 格式输入子网名称；例如，10.186.149.0/24 是网络地址 10.186.149.0，子网掩码为 255.255.255.0。从 Windows Server 2008 开始，该对话框支持输入 IPv4 和 IPv6 子网。

子网名称中的“掩码位数”部分是指该子网的子网掩码中置位的位数。其值可以介于 0 到 32 之间。子网掩码由四个 *八位组( Octet )* 或字节(四组八位)组成。要将子网掩码转换为位数，请将子网掩码中的每个八位组转换为二进制。子网掩码 `255.255.255.0` 的二进制表示为 `11111111.11111111.11111111.00000000`，其中共有 24 个连续的 `1`，因此前缀长度为 `/24`。子网掩码 `255.255.248.0` 的二进制表示为 `11111111.11111111.11111000.00000000`，其中共有 21 个连续的 `1`，因此前缀长度为 `/21`。

如果对子网和 IP 地址知之甚少，请查看 Chuck Semeria 的白皮书《Understanding IP Addressing: Everything You Ever Wanted to Know》，网址为 http://holdenweb.com/static/docs/3comip.pdf。该白皮书涵盖 IPv4 和 IPv6。

在多站点环境中，必须确保 Active Directory 中的子网映射准确且及时更新。如果映射不正确，域成员可能会连接到与其实际网络位置不匹配的站点中的 DC，从而增加广域网（WAN）流量并降低身份验证和资源访问效率。DC 还会在事件日志中记录子网映射缺失或不完整的情况。

一种处理子网定义不完整的方法，是使用较大的地址前缀作为兜底映射；这种做法有时称为*超网（Supernet）*。例如，可以定义 `10.0.0.0/8`，同时为其中更具体的网络创建子网对象，如 `10.1.0.0/16`、`10.1.2.0/24`，甚至为单个 IPv4 地址创建 `10.1.2.209/32`。当客户端地址匹配多个子网对象时，Active Directory 会采用前缀最长、范围最具体的匹配项。因此，`10.1.2.209` 会匹配 `/32` 对象，而 `10.2.56.3` 则会匹配 `10.0.0.0/8`。

这种做法的目的是为尚未单独定义的地址范围提供明确的默认站点。较大的汇总前缀可以关联到中心站点（Hub Site），而更具体的子网仍关联到各自的分支站点。客户端只有在没有匹配到更具体的子网时，才会使用汇总前缀对应的站点。规划时必须谨慎，避免将本应属于其他站点的地址范围错误地映射到中心站点。

图 6-1 展示了一个适合使用超网的组织网络拓扑。图中有三个中心站点：芝加哥、圣保罗和伦敦。芝加哥站点下的子网可以汇总为 `10.1.0.0/16`，伦敦的子网可以汇总为 `10.2.0.0/16`，圣保罗的子网则可以汇总为 `10.3.0.0/16`。在 Active Directory 中创建这些汇总子网，并分别关联到对应的中心站点，就能为各地未来新增、尚未单独登记的子网提供默认站点映射。




![Sample site and subnet topology](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663369.webp)


图 6-1. 示例站点和子网拓扑

##### 管理子网( Subnet )

可以使用 Active Directory 站点和服务管理单元或 Windows PowerShell 创建子网。若使用图形界面，请在“站点”下找到“子网”容器，右键单击并选择“新建子网”。在图 6-2 所示的对话框中，可以在 Prefix 文本框中输入 IPv4 或 IPv6 子网地址，并将其关联到相应站点。示例中，子网 `172.16.1.0/24` 被关联到 Chicago 站点。




![Creating a subnet with Active Directory Sites and Services](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663370.webp)


图 6-2. 使用 Active Directory 站点和服务创建子网

若要通过 Windows PowerShell 创建同一个子网，需要在 Windows Server 2012 上运行命令，或在 Windows 8 中安装相应的远程服务器管理工具（Remote Server Administration Tools，RSAT）。使用的 cmdlet 如下：




```
New-ADReplicationSubnet -Name "172.16.1.0/24" -Site "Chicago"
```


如果以后需要更改子网关联的站点，可以在子网属性中修改，也可以使用 `Set-ADReplicationSubnet` cmdlet。



##### 排查子网数据问题

如果林中的子网映射不完整或已经过时，就可能出现一系列问题。客户端可能会连接到与其实际网络位置不匹配的域控制器，导致广域网（WAN）流量增加，并降低客户端访问服务的性能。与此同时，DC 会定期在事件日志中记录类似以下内容的事件：




```
Event ID: 5807
Source: NETLOGON
User: N/A
Computer: DC01
Description:
During the past %1 hours there have been %2 connections to this Domain Controller
from client machines whose IP addresses don't map to any of the existing sites in 
the enterprise. Those clients, therefore, have undefined sites and may connect to 
any Domain Controller including those that are in far distant locations from the 
clients.

A client's site is determined by the mapping of its subnet to one of the existing
sites. To move the above clients to one of the sites, please consider creating sub-
net object(s) covering the above IP addresses with mapping to one of the existing 
sites.

The names and IP addresses of the clients in question have been logged on this
computer in the following log file '%SystemRoot%\debug\Netlogon.log' and, poten-
tially, in the log file '%SystemRoot%\debug\netlogon.bak' created if the former log 
becomes full. The log(s) may contain additional unrelated debugging information.

To filter out the needed information, please search for lines which contain text 
  'NO_CLIENT_SITE:'. The first word after this string is the client name and the 
second word is the client IP address.
The maximum size of the log(s) is controlled by the following registry DWORD value 
  'HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\Netlogon\Parameters\
LogFileMaxSize'; the default is %3 bytes. The current maximum size is %4 bytes.

To set a different maximum size, create the above registry value and set the 
desired maximum size in bytes.
```


此外，凡是从未映射到 AD 子网的 IP 地址连接到 DC 的客户端，其相关信息都会记录在该 DC 的 `netlogon.log` 文件中，默认路径为 `%windir%\debug\netlogon.log`。缺少子网映射的日志条目如下所示：




```
11/12 05:45:29 BRIANLAB: NO_CLIENT_SITE: PC06 192.168.4.111
11/12 06:06:12 BRIANLAB: NO_CLIENT_SITE: PC03 192.168.4.113
```


在这个示例中，`PC06` 和 `PC03` 分别从 `192.168.4.111` 和 `192.168.4.113` 连接到 DC，但 Active Directory 中没有与这些地址匹配的子网对象。日志条目的格式为 `Date Time Domain: NO_CLIENT_SITE: Machine-Name IP-Address`。

> **注意**：前面的日志片段中的 IP 地址可能是 IPv4 或 IPv6 地址。

如果网络已部署 IPv6，且客户端同时配置了 IPv4 和 IPv6 地址（即双栈），则必须确保 AD 中同时存在对应的 IPv4 和 IPv6 子网映射。若只配置其中一种地址映射，DC 就可能定期记录以下事件：

```
Event ID: 5810
Source: NETLOGON
User: N/A
Computer: DC01
Description:
During the past %1 hours, this domain controller has received %2 connections
from dual-stack IPv4/IPv6 clients with partial subnet-site mappings. A client
has a partial subnet-site mapping if its IPv4 address is mapped to a site but
its global IPv6 address is not mapped to a site, or vice versa. To ensure correct
behavior for applications running on member computers and servers that rely on
subnet-site mappings, dual-stack IPv4/IPv6 clients must have both IPv4 and global
IPv6 addresses mapped to the same site. If a partially mapped client attempts
to connect to this domain controller using its unmapped IP address, its mapped
address is used for the client's site mapping.

The log files %SystemRoot%\debug\netlogon.log or %SystemRoot%\debug\netlogon.bak
contain the name, unmapped IP address and mapped IP address for each partially
mapped client. The log files may also contain unrelated debugging information.
To locate the information pertaining to partial-subnet mappings, search for
lines that contain the text 'PARTIAL_CLIENT_SITE_MAPPING:'. The first word after
this text is the client name. Following the client name is the client's unmapped
IP address (the IP address that does not have a subnet-site mapping) and the
client's mapped IP address, which was used to return site information.

USER ACTION
Use the Active Directory Sites and Services management console (MMC) snap-in
to add the subnet mapping for the unmapped IP addresses to the same site being
used by the mapped IP addresses. When adding site mappings for IPv6 addresses,
you should use global IPv6 addresses and not for instance temporary, link-local
or site-local IPv6 addresses.

The default maximum size of the log files is %3 bytes. The current maximum
size is %4 bytes. To set a different maximum size, create the following registry
DWORD value to specify the maximum size in bytes:
HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services
  \Netlogon\Parameters\LogFileMaxSize
```

此外，`netlogon.log` 中还可能出现包含 `PARTIAL_CLIENT_SITE_MAPPING`（而不是 `NO_CLIENT_SITE`）的记录。这表示双栈客户端的 IPv4 和 IPv6 地址中，只有一个地址匹配了 Active Directory 子网对象。例如，客户端通过 IPv6 地址连接，但只有其 IPv4 地址与 AD 中的子网匹配时，日志就会指出未映射的 IPv6 地址。为确保站点定位一致，应将客户端使用的全局 IPv4 和 IPv6 地址映射到同一站点。

> **注意**：请访问[此网站](http://bit.ly/XsQzpt)，获取可用于排查子网映射问题的示例脚本。

#### 站点

Active Directory 站点（Site）是由一个或多个 TCP/IP 子网组成的逻辑区域，这些子网之间通常具有快速且可靠的网络连接。站点信息用于描述网络的逻辑布局，帮助 AD 优化目录复制和资源定位。客户端根据 IP 地址匹配子网对象，再由子网确定所属站点。域控制器定位器（DC Locator）会结合站点信息执行 DNS 查询，优先查找本地站点中的域控制器（DC）或全局编录（GC）。这里的“本地”或“最近”指站点拓扑中的逻辑邻近关系，并不一定等同于地理距离。定位过程见第 8.3 节。

域成员通常会在启动或定位 DC 时，根据当前 IP 地址和子网映射确定所属站点，并在后续运行过程中重新获取站点信息。因此，管理员调整子网映射后，客户端会在重新定位时采用新的站点信息。域控制器也属于某个 AD 站点，其站点位置由目录中的服务器对象和 NTDS Settings 对象体现。若 DC 的网络位置发生变化，管理员应检查子网映射，并在必要时通过 Active Directory 站点和服务管理单元将其移动到正确的站点。

创建新林时，AD 会自动建立名为 `Default-First-Site-Name` 的初始站点。在只有一个站点、且尚未建立子网映射的简单环境中，客户端通常会使用这个唯一站点。该站点没有特殊的目录服务角色，可以重命名；如果已经建立其他站点，并将其中的 DC 迁移到新站点，也可以在确认不再使用后删除。部署多个站点时，应为实际网络前缀创建子网对象并关联到正确站点，不能依赖默认站点替代完整的子网规划。

一个物理位置也可以包含多个 AD 站点，以便按资源用途或访问需求进行逻辑划分。例如，在 Exchange 2000/2003 时代，部分大型企业会为 Exchange 服务器及其使用的全局编录（Global Catalog，GC）单独建立站点，以控制服务器优先使用哪些 GC。这属于特定产品版本下的历史部署方式，不应直接套用到现代 Exchange 环境。必要时，AD 子网可以划分得非常精细，甚至使用单个 IPv4 地址对应的 `/32` 前缀，将特定服务器映射到指定站点。

> **警告**：从 Exchange 2007 开始，Exchange 邮件路由机制发生了变化，因此不再建议仅为了控制 GC 选择而将 Exchange 服务器放在独立站点。如果要部署 Exchange，应与 Exchange 管理员共同规划站点拓扑，并确保承载 Exchange 的站点具有足够的全局编录（Global Catalog，GC）容量。

##### 管理站点

与子网非常相似，你可以使用名称恰如其分的“Active Directory 站点和服务”MMC 管理单元创建站点，也可以使用 Windows PowerShell 创建站点。创建站点时，如图 6-3所示，系统会提示你选择一个站点链接( Site Link )，用于定义将该站点连接到拓扑其余部分的路径。使用 GUI 时，会有点“第22条军规”式的矛盾：要创建站点，就需要选择一个站点链接；但正如你将看到的，当你准备创建站点链接时，又需要选择要链接的站点。因此，创建站点时，临时选择一个站点链接（例如图 6-3中所示的默认链接）没有问题，等站点链接准备就绪后再进行更改即可。




![Creating a site with AD Sites and Services](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663371.webp)


图 6-3. 使用 AD 站点和服务创建站点

要使用 Windows PowerShell 创建相同的站点，可以运行以下命令：




```
New-ADReplicationSite -Name "Paris"
```


请注意，使用 Windows PowerShell 时，创建站点无需指定站点链接。这种循环依赖是 MMC 管理单元的特性，而不是 Active Directory 的特性。

如果要查看与某个站点关联的子网列表，可以在 AD 站点和服务 MMC 管理单元的站点属性中看到它们。

#### 站点链接

站点链接（Site Link）是用于描述站点间逻辑连接的目录对象。它指定参与连接的站点、所使用的复制传输方式，以及该连接的相对开销（Cost）。KCC 会根据站点链接和开销计算站点间复制拓扑。 Microsoft 当前的站点拓扑文档也明确说明，站点链接反映站点间的逻辑连接和复制传输方式，而不是数据包在物理网络中的实际路径；参见 [Microsoft Learn：Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts)。以图 6-4 为例，站点 A、B 和 C 在网络上能够通信，但网络设计希望 B 与 C 的复制通过 A 所在的中心位置进行，此时可以分别创建 A—B 和 A—C 两条站点链接。需要注意，站点链接只描述 AD 复制拓扑，不会配置或改变底层 IP 路由。




![Sample site topology](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663372.png.webp)


图 6-4. 示例站点拓扑

如果后来在 B 和 C 之间建立了新的物理连接，可以再创建一条 B—C 站点链接。假设三条链接的开销均为 100，那么 B 与 C 之间直接连接的开销为 100，而经 A 中转的路径累计开销为 200。KCC 会根据较低的路径开销选择复制拓扑，如图 6-5 所示。




![Sample site topology with equal costs](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663373.webp)


图 6-5. 开销相等的示例站点拓扑

如果仍希望 AD 优先采用经站点 A 的复制路径，应将 B—C 链接的开销设置为高于经 A 中转的累计开销 200，例如 300（见图 6-6）。这样，在正常情况下经 A 的路径更受优先考虑，而直接链接可以作为替代路径。实际复制连接还取决于拓扑计算与连接可用性。




![Sample site topology with unequal costs](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663374.webp)


图 6-6. 开销不等的示例站点拓扑

站点链接支持两种传输类型：IP 和 SMTP。IP 站点链接使用基于 IP 的远程过程调用（Remote Procedure Call，RPC）复制，是现代 AD DS 环境中的标准方式。新建林时，Active Directory 通常会创建名为 `DEFAULTIPSITELINK` 的默认 IP 站点链接。另一种类型是 SMTP 站点链接，但它属于旧式复制机制。

SMTP 站点链接使用简单邮件传输协议（Simple Mail Transfer Protocol，SMTP）传输目录复制数据。历史上，它曾用于无法建立可靠 RPC over IP 连接的站点，但功能受到严格限制。每台参与复制的 DC 都必须具备适用的目录复制证书、私钥，并且证书必须由共同信任的根 CA 签发；在典型 Windows 企业环境中，这通常需要企业证书颁发机构（Enterprise CA）支持。

SMTP 复制可以用于配置命名上下文（Configuration NC）、架构命名上下文（Schema NC）和应用程序目录分区。域命名上下文（Domain NC）的限制更严格：SMTP 不能用于同一站点内的 DC 之间，也不能用于两个持有完整可写域副本的 DC 之间；它只适用于该域的完整副本与 GC 部分副本之间，或两个 GC 部分副本之间。GC 只接收该域的只读部分副本，而不是完整域分区。此限制由 [MS-SRPL 适用性声明](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-srpl/9b72f83c-5674-4552-99a0-01381ce69fe9)明确规定。SMTP 不是通用的邮件传输替代方案，而是仅承载部分 DRS 复制消息的旧式传输机制。Microsoft 已明确表示，未来版本的 AD DS 将不再支持 SMTP 复制，因此不建议在新环境中创建 SMTP 站点链接。现代部署应优先使用受 Kerberos 身份验证和加密保护的 RPC over IP 复制。

站点链接除了描述站点间复制路径和传输方式，还会影响 DC Locator 对远端站点的覆盖判断。若某个站点没有承载特定域的 DC，客户端仍可能通过自动站点覆盖（Automatic Site Coverage）定位到其他站点中合适的 DC 或 GC。该机制会结合站点链接拓扑和开销，为没有本地 DC 或 GC 的站点确定可用的服务位置。

图 6-7 展示了站点 A、B 和 C 的示例拓扑。站点 A 同时部署了 Dom1 和 Dom2 的域控制器；站点 B 只有 Dom1 的 DC；站点 C 只有 Dom2 的 DC。当客户端位于站点 C，却需要向 Dom1 进行身份验证时，本地站点没有 Dom1 的 DC，客户端就需要定位其他站点中的合适服务器。自动站点覆盖机制会结合站点链接及其开销，确定哪些 DC 可以为缺少本地域控制器的站点提供服务，并据此发布相应的 DNS 记录。

可写 DC 可以根据站点链接和网络拓扑，为没有相应同域 DC 或 GC 的站点注册站点专用的 DC Locator DNS SRV 记录，使客户端能够定位到其他站点中合适的服务端点。RODC 默认只为自身所在站点注册站点专用记录，不会像可写 DC 那样自动覆盖其他站点。自动站点覆盖只影响服务定位记录，不会改变 DC 的实际站点归属或复制拓扑。DNS 与 DC Locator 的关系将在第 8 章详细介绍，自动站点覆盖的设置与限制也会在第 14 章进一步讨论。是否调整覆盖行为，应结合实际站点拓扑和资源部署进行评估；相关配置说明见 [Microsoft 文档](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/optimize-dc-location-global)。




![Sample site topology requiring automatic site coverage](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663375.webp)


图 6-7. 需要自动站点覆盖的示例站点拓扑

##### 管理站点链路

在 Active Directory 站点和服务（Active Directory Sites and Services）MMC 管理单元中，创建站点链接的入口位于“Sites\Inter-Site Transports\IP”容器下，如图 6-8 所示。

> **注意**：如果使用 SMTP 复制并且需要创建 SMTP 站点链接( Site Link )，则需要在图 6-8所示的 *SMTP* 文件夹内创建站点链接。

![Managing IP site links with AD Sites and Services](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663376.webp)

图 6-8. 使用 AD 站点和服务( AD Sites and Services )管理 IP 站点链接

找到正确的容器后，右键单击并选择“新建站点链接”。为链接指定名称，再选择要包含的站点。一个站点链接可以包含两个或多个站点；如果包含多个站点，这些站点会被视为通过该链接形成全互连的逻辑网络，而不是自动形成中心辐射式拓扑。若希望清晰表达具体的站点间连接关系，通常使用每条链接连接两个站点的设计更容易理解和排障。

在图 6-9中，我们在 Chicago 和 Paris 之间创建了一个站点链接。创建站点链接后，可考虑添加一个与名称顺序相反的描述。例如，在图 6-9中，我们创建了一个名为 *Chicago-Paris* 的站点链接。如果将描述设置为 *Paris-Chicago*，则通过按“名称”或“描述”列排序，就能按站点链接的任一端进行排序（如图 6-8所示）。

要使用 Windows PowerShell 创建相同的站点链接，请运行以下命令：

```
New-ADReplicationSiteLink -Name "Chicago-Paris" -Description "Paris-Chicago" `
-SitesIncluded @("Chicago","Paris") -Cost 100 -ReplicationFrequencyInMinutes 15
```

这里有一处语法您可能还不熟悉。在 *SitesIncluded* 参数中，必须向 PowerShell 提供一个*数组*( array )。数组使您能够将列表传递给特定实参。PowerShell 提供了一种创建数组的快捷方式，即如本例所示，将列表包裹在 *@()* 语法中。

创建站点链接( Site Link )之后,你很可能需要设置该站点链接的一些属性,例如开销、复制频率,或者计划。图 6-10 显示了 Chicago-Paris 站点链接的属性。在本场景中，我们将开销设置为 100，将复制间隔设置为 15 分钟。你可以使用图 6-10 中所示的“更改计划（Change Schedule）”按钮管理计划。需要区分两个属性：**复制间隔**决定站点间复制按多长时间间隔进行一次；**复制计划**决定站点链接在哪些时间段允许承载复制流量。新建站点链接的默认复制间隔为 180 分钟，默认计划为每天 24 小时、每周 7 天开放；本例通过参数显式将间隔设置为 15 分钟。

如果复制路径需要经过多条站点链接，则这些链接计划的重叠时间段决定了端到端连接可用的时间窗口。计划窗口不是复制完成时间的保证：当窗口过短、更新量过大或网络性能不足时，复制队列可能无法在可用窗口内清空，进而造成持续延迟。站点内复制则主要依赖变化通知等机制，不应把站点链接计划套用到站点内复制。有关计划与可用窗口的说明，参见 [Microsoft Learn：Determining the Schedule](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/determining-the-schedule)。




![Creating a site link between Chicago and Paris](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663377.webp)


图 6-9. 在 Chicago 和 Paris 之间创建站点链接




![Site link properties](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663378.webp)


图 6-10. 站点链接属性

#### 站点链接桥

默认情况下，同一传输类型下的站点链接会被视为可传递连接（Transitive），KCC 可以组合多条站点链接，为并非直接相连的站点计算复制路径。这一假设适用于站点之间能够通过底层网络路由互通的环境。如果网络并非完全路由，或防火墙规则不允许某些站点之间直接通信，就不能简单地依赖默认桥接行为。此时可以在 Active Directory 站点和服务中打开“Sites\Inter-Site Transports\IP”的属性，取消“桥接所有站点链接”（Bridge all site links），再按实际网络可达性创建站点链接桥。SMTP 传输容器也有独立的桥接设置。

禁用自动桥接后，可以根据实际网络可达性定义站点链接桥（Site Link Bridge）。站点链接桥将多条站点链接组合为一个逻辑上的传递路径，告诉 KCC 哪些站点之间能够通过中间网络位置进行通信。以图 6-4 为例，将 A—B 与 A—C 两条站点链接放入同一个桥，表示 B 与 C 之间存在经过 A 的可达路径。站点链接桥只描述这种逻辑可达关系，不会创建 IP 路由，也不会让原本被防火墙阻断的流量自动通过。

第 14 章将进一步讨论站点链接桥的设计。可以在创建站点链接的同一位置创建链接桥，也可以通过 Windows PowerShell 的 *New-ADReplicationSiteLinkBridge* cmdlet 创建。

#### 连接对象

连接对象（Connection Object）表示从源 DC 到目标 DC 的单向入站复制连接。它是目标服务器 NTDS Settings 对象的子对象，记录复制源、复制计划和传输方式等信息。是否能够复制某个命名上下文，还取决于源和目标 DC 是否承载该分区及相应复制配置。与通常由管理员定义的站点、子网和站点链接不同，连接对象通常由知识一致性检查器（KCC）自动创建和维护。管理员负责描述网络拓扑，KCC 再据此计算站点内和站点间的复制连接。

在少数特殊环境中，管理员可能需要手动创建或调整复制连接，但通常不应把手动管理连接对象作为首选方案。KCC 会根据站点拓扑、目录分区承载情况和 DC 可用性自动生成复制连接，并在拓扑变化时进行调整。手动创建的连接对象，以及由管理员修改过的自动生成对象，不再由 KCC 按原方式自动维护。因此，除非有明确的设计和排障理由，否则应优先修正站点、子网、站点链接及其开销，让 KCC 负责生成连接。

可以通过 Active Directory 站点和服务管理单元，或 PowerShell 的 `Get-ADReplicationConnection` cmdlet 查看连接对象。管理单元也允许创建和修改连接对象，但手动创建或修改后的对象不会再由 KCC 按自动生成对象的方式维护。在管理单元中，自动生成的连接通常显示为 `<automatically generated>`；如果对象具有管理员指定的名称，或已被管理员修改，就应将其视为手动管理的连接。

#### 知识一致性检查器

配置好站点、子网和站点链接后，知识一致性检查器（Knowledge Consistency Checker，KCC）会根据这些信息自动生成并维护复制拓扑。KCC 是运行在每台域控制器（DC）上的内置进程，会分别计算站点内（Intrasite）和站点间（Intersite）复制拓扑，并在 DC 加入、移除或移动站点，站点链接成本或计划发生变化，以及复制伙伴暂时不可用时调整连接。 KCC 维护的是每个命名上下文（NC）的副本图及其复制连接；有关 NC 副本图和 KCC 算法的正式定义，参见 [MS-ADTS：NC Replica Graph](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/27231c40-91cc-4883-803e-757ba1ee31c5) 和 [MS-ADTS：KCC Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/5bb30944-0b70-42b5-a014-ce9cd385617f)。

需要特别区分 **KCC 与 ISTG**：

- **KCC** 是运行在每台 DC 上的拓扑生成进程。它负责根据目录中的拓扑配置生成复制连接，并在环境变化时重新计算。
- **站点间拓扑生成器（Inter-Site Topology Generator，ISTG）** 是每个 AD 站点中被指定的一台 DC。它不是独立的 Windows 服务，也不是 FSMO 角色，而是由站点配置指定的站点级职责。ISTG 负责为该站点内承载的各个命名上下文（NC）副本计算站点间复制图，并创建、更新或删除从其他站点指向本地 NC 副本的入站连接对象。
- 每台 DC 上的 KCC 仍会参与站点内连接的生成；负责站点间拓扑的工作则由该站点当前指定的 ISTG 承担。ISTG 不可用时，站点会通过选举机制确定新的 ISTG。

可以在“Active Directory 站点和服务”中打开站点下的“NTDS Site Settings”，查看“Inter-Site Topology Generator”属性。底层对应的是 `interSiteTopologyGenerator` 属性；也可以使用 `repadmin /istg` 查看林中各站点的 ISTG。排查站点间复制问题时，应同时检查 ISTG 是否可用、它能否联系远端站点的桥头服务器，以及相关站点链接和网络路径是否正确。

可写 DC 之间的站点内连接始终以双向环形结构为基础，并在较大的站点中按需增加快捷连接，以降低复制延迟。这里的环形结构描述的是 KCC 生成连接的逻辑形态，不意味着每个更新都必须沿固定环路逐台转发；KCC 会根据 DC 数量、状态和目录分区承载情况调整连接。RODC 的复制具有单向性：可写 DC 向 RODC 复制，RODC 不会把本地目录更改反向复制给可写 DC。

站点间拓扑通常按目录分区构建分层生成树（Spanning Tree），ISTG 根据站点链接成本、计划、目录分区承载情况和可达性计算复制路径。KCC 的目标不是单纯追求最少跳数，而是在拓扑约束下建立可用且成本合理的复制连接。某些站点之间可能需要经过中间站点才能形成逻辑路径，这不一定表示 KCC 出错。如果生成的连接与实际网络不符，应先检查站点链接、开销、桥接设置、桥头服务器和网络可达性，而不是立即手动重建连接对象。

> **Windows Server 2025 补充：复制优先级提升**
>
> 较新的 AD DS 版本提供了 Replication Priority Boost，用于在特定命名上下文（NC）中提高某个复制伙伴的系统计算优先级。它调整的是目标 DC 处理入站复制任务时的优先顺序，不会改变站点链接成本、KCC 生成的拓扑，也不会替代 HWM 或 UTDV。该功能适用于需要优先使用特定复制伙伴的特殊场景；常规环境通常应先采用系统默认的优先级规则。Microsoft 文档说明，目标端使用 Windows Server 2025 时，可以与运行 Windows Server 2022 的源 DC 配合使用。配置入口涉及 RootDSE 修改器 `setPriorityBoost` 和读取属性 `msDS-PriorityBoost`，不应在不了解复制队列和拓扑的情况下随意调整。参见 [Microsoft Learn：Active Directory Domain Services Replication Priority Boost](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/replication-priority-boost)。

第 14 章将进一步介绍站点内外拓扑的计算过程、ISTG、桥头服务器和站点链接设计。

### 6.2 复制的工作原理

Microsoft 使用一组专门的术语描述 AD 复制。初学者不仅需要理解目录更新如何在 DC 之间传播，还需要掌握这些术语所对应的数据结构和处理过程，因为官方文档及管理工具都会使用它们。阅读本章后续内容时，可以随时回顾这里的定义。复制机制涉及多个相互关联的概念，往往需要结合具体示例反复理解。

本节讨论将使用图 6-11中的示例复制拓扑。




![Sample replication topology for “How Replication Works” discussion](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663379.webp)


图 6-11. “复制的工作原理”讨论所用的示例复制拓扑



#### 复制元数据

复制元数据（Replication Metadata）用于跟踪目录更新的来源、版本及各副本掌握的更新范围。Active Directory 的可写 DC 可以独立接受适用的目录更新，再通过复制使各副本逐步趋于一致。复制机制能够过滤重复更新并处理冲突，但不能理解为在任意网络中断、故障或恢复条件下都保证不丢失任何已提交数据。

复制以命名上下文（Naming Context，NC）为单位组织。每个 NC 副本需要维护相应的复制伙伴及进度信息，其中某些状态保存在 NC 根对象的非复制属性中。此外，对象及其属性本身具有相应的复制元数据，用于识别发起更新与版本。两类信息分别解决复制进度与更新比较问题。

> **警告**：时间并不是 Active Directory 复制的基础，但仍然非常重要。域控制器之间的复制身份验证使用 Kerberos，而 Kerberos 对主机之间允许的时间偏差（time skew）有严格要求。在采用默认设置的域中，如果某台域控制器与其他域控制器的时间偏差超过五分钟，就无法继续与它们进行复制。

##### 更新序列号（USN）与 highestCommittedUSN

每台 DC 的目录数据库实例都维护自己的更新序列号（Update Sequence Number，USN）。创建、修改、删除对象，以及将复制更新应用到本地数据库时，目录服务都会分配本地 USN 来跟踪变化。USN 是 64 位序列值，其含义只在分配它的数据库实例中成立，并不是林范围内共享的全局序号。

一次目录更新可能涉及一个或多个属性。假设在同一台 DC 上，两次读取 RootDSE 的 `highestCommittedUSN` 分别得到 `1000` 和 `1056`，这说明该数据库实例的最高已提交 USN 向前推进了 56。它并不表示恰好完成了 56 次用户操作、对象修改或数据库事务。USN 可能存在间隔，而且本地应用复制更新也会推进该序列。`highestCommittedUSN` 是该 DC 本地数据库的最高已提交序列值，不是某个 NC 独立的复制进度值。

有些目录系统使用时间戳来判断复制顺序，以及哪些更改需要传播到其他服务器。Microsoft 选择使用 USN。由于 USN 按顺序递增，复制过程不必依赖域控制器的系统时钟，也就避免了时钟被调慢或与复制伙伴不同步所带来的问题。

在同一个数据库世代内，USN 应持续向前递增。如果通过不受支持的方式将域控制器恢复到较早状态，却继续沿用原来的数据库实例标识，就可能发生 USN 回滚（USN Rollback）：旧的 USN 数值会被重新分配给恢复后产生的新更新。每台 DC 都可以通过 RootDSE 的 `highestCommittedUSN` 查看本地数据库的最高已提交 USN。有关查看方法，请参阅第 4 章“使用 LDP 查询 RootDSE”侧栏。

USN 的分配范围是本地数据库实例，而复制进度按 NC 分别维护。两个不同数据库实例上的 USN 即使数值相同，也没有天然的身份对应关系；同一项更新传播到其他 DC 后，可以获得不同的本地 USN。因此，可以根据某台域控制器上的特定 USN 请求相应的更改，但不能直接比较不同域控制器上的 USN 大小来判断哪项更改更新。例如，将名为 *Cerberus* 的计算机账户描述修改为“joe’s computer”，在一台域控制器上可能对应 USN 23865，在另一台上可能是 USN 4078，在第三台上则可能是 USN 673459234。

##### 发起更新与复制更新

复制过程区分两种更新：

- **发起更新（Originating Update / Write）**

  指某项更改最初发生的域控制器。也就是说，该域控制器是这项更改的来源。

- **复制更新（Replicated Update / Write）**

  指从其他域控制器接收并应用到本地的更改。该更改并非起源于当前域控制器，而是从另一台域控制器复制而来。

例如，如果使用“Active Directory 用户和计算机”管理单元在 DC A 上创建五个用户，DC A 的 USN 就会递增五次，因为每次创建操作都会产生一项发起更新。随后，这五项更改被复制到 DC B，DC B 的 USN 也会递增五次。反过来，如果 DC A 接收到来自 DC B 的一项更改，DC A 的 USN 同样会递增一次。表 6-1 汇总了这一过程。

> **注意**：如果某个 Active Directory 数据库事务被中止，即事务未能完成，那么与该事务相关的 USN 不会分配给任何对象，也不会被重新使用。后续更改仍会继续使用更大的 USN。

表 6-1. USN 递增示例

| 操作 | 命名上下文 | 发起域控制器 | 域控制器 | USN |
| --- | --- | --- | --- | --- |
| 初始 USN 值 | 域 NC | 不适用 | DC A | 1000 |
| 初始 USN 值 | 域 NC | 不适用 | DC B | 2500 |
| 创建 5 个新用户（发起更新） | 域 NC | DC A | DC A | 1005 |
| 接收 5 个新用户（复制更新） | 域 NC | DC A | DC B | 2505 |
| 修改用户描述属性（发起更新） | 域 NC | DC B | DC B | 2506 |
| 接收修改后的用户描述属性（复制更新） | 域 NC | DC B | DC A | 1006 |

##### DSA GUID 与调用 ID

DSA GUID（Directory Service Agent GUID）标识目录服务代理对象，对应配置 NC 中该 DC 的 NTDS Settings（`nTDSDSA`）对象的 `objectGUID`。只要该目录对象没有被删除并重建，其 GUID 就保持不变。它不同于域控制器计算机账户的 `objectGUID`，也不同于计算机账户或用户账户的 `objectSid`。

调用 ID（Invocation ID）用于标识目录数据库当前的复制实例或世代，保存在 NTDS Settings 对象的 `invocationId` 属性中。属性复制元数据会记录发起更新时使用的 Invocation ID，使接收方能够将发起 USN 关联到正确的数据库世代，而不是将其误认为服务器永久不变的身份标识。

在受支持的恢复流程中，如果目录数据库从备份还原，或检测到虚拟机生成 ID（VM Generation ID）发生变化，AD DS 可能会重置 Invocation ID，使恢复后的数据库被视为新的复制世代。Invocation ID 与 DSA GUID 是不同标识，不能认为其中一个变化就必然意味着另一个也变化。有关 VM Generation ID 的详细说明，请参阅《Active Directory》第 2 卷第 9 章。

> **注意**：重置调用 ID 后，网络中的其他域控制器会将其识别为一个新的数据库实例，并在各自维护的表中为其创建新的高水位向量（High-Watermark Vector）和最新性向量（Up-to-Dateness Vector）条目。

这样，备份之后发生的更改就能够重新复制到还原后的数据库，使其恢复到最新状态。如果没有这一步骤，那么在备份完成后由该域控制器发起、并已复制到目录其他部分的更改，就可能永远不会再复制回这台域控制器。复制伙伴会认为该域控制器已经拥有这些更改，因为这些更改最初就是由它发起的。

表 6-2 汇总了 DSA GUID 和调用 ID 的作用。

表 6-2. DSA GUID 与调用 ID 汇总

| 对象 | 属性 | 描述 |
| --- | --- | --- |
| NTDS Settings | `objectGUID` | 标识配置命名上下文中该 DC 的 NTDS Settings（`nTDSDSA`）对象。此属性值称为 DSA GUID；只要该目录对象存在，其值就保持稳定。 |
| NTDS Settings | `invocationId` | 标识该 DC 当前的 Active Directory 数据库复制世代。此属性值称为 Invocation ID；在受支持的数据库恢复或 VM Generation ID 变化处理过程中可能被重置。 |

##### 高水位向量（High-Watermark Vector）

高水位向量（High-Watermark Vector，HWMV）用于记录目标 DC 从某个**直接复制源**获取某个命名上下文（NC）更新的进度。它按 NC 和直接入站复制源分别维护，不是整个林共享的一张全局表。

在协议实现中，与直接复制源相关的状态保存在 NC 根对象的非复制多值属性 `repsFrom` 中。每个条目包含源 DC 的 DSA GUID、源 Invocation ID、网络地址、传输方式、复制计划以及 USN 进度状态等信息。其中的 `usnVec` 保存上一次 `IDL_DRSGetNCChanges` 请求响应中的 `usnvecTo` 值，作为后续从同一源 DC 继续复制时使用的进度状态。

`USN_VECTOR` 不是一个普通的单一整数。其结构包含 `usnHighObjUpdate`、`usnReserved` 和 `usnHighPropUpdate` 三个 USN 字段；不过，MS-DRSR 规范明确指出，为了互操作性，标准化的是该结构的总长度和空值表示，不能将三个字段简单解释成通用的业务进度计数器。实际分析应将它视为与复制周期关联的续传状态，而不是把不同 DC 的 USN 直接比较。参见 [MS-DRSR：repsFrom](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/3ef27d3c-b9c9-4404-8e53-ebf3a64a9a10) 和 [MS-DRSR：USN_VECTOR](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/595d11b8-6ca7-4a61-bd56-3e6a2b99b76b)。

##### 最新性向量（Up-to-Dateness Vector）

最新性向量（Up-to-Dateness Vector，UTDV）记录一个 NC 副本已经应用过哪些**发起数据库实例**产生的更新。它同样按 NC 分别维护，但与 HWM 不同，UTDV 不以直接复制伙伴为索引，而是以发起更新时的 Invocation ID 为索引。

UTDV 保存在 NC 根对象的非复制属性 `replUpToDateVector` 中。每个条目主要包含：

- 发起更新的 DC 数据库实例 Invocation ID；
- 该实例的发起更新 USN 上界（`usnHighPropUpdate`）；
- 最近一次从该实例成功复制的时间（`timeLastSyncSuccess`），该时间仅用于复制延迟报告。

如果某个 NC 副本中的 UTDV 条目为 `(I, N)`，表示该副本已经应用了由 Invocation ID `I` 发起、USN 不大于 `N` 的更新。这里的 `N` 是已覆盖的发起更新上界，不是接收 DC 上的本地 USN。数据库恢复后可能产生新的 Invocation ID，因此同一台物理 DC 在不同复制世代中的更新可以对应不同的 UTDV 条目。参见 [MS-DRSR：replUpToDateVector](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/8cb40d62-a51d-47e3-9b4e-0837edffd61c)。

##### HWM 与 UTDV 的区别

HWM 和 UTDV 解决的是两个不同的问题：

| 比较维度 | HWM | UTDV |
| --- | --- | --- |
| 记录对象 | 直接复制源 | 发起更新的数据库实例 |
| 主要作用 | 记录从某个直接伙伴取得更新的续传进度 | 记录本副本已经应用的发起更新范围 |
| 关键标识 | 源 DSA GUID、源 Invocation ID 及 USN_VECTOR | 发起更新的 Invocation ID 与发起 USN 上界 |
| 典型用途 | 确定下一次从同一复制源继续检查的位置 | 过滤经其他路线已经收到的更新，减少重复传播 |

下面继续使用 DC A、DC B 和 DC C 的例子。假设三台 DC 最初的本地 USN 分别为 1000、2500 和 3750。DC A 创建五个用户，A 的本地 USN 推进到 1005；DC B 和 DC C 分别接收这些更新后，本地 USN 推进到 2505 和 3755。随后，DC B 修改一个用户的描述属性，B 的本地 USN 推进到 2506；DC A 和 DC C 接收该更改后，本地 USN 分别推进到 1006 和 3756。具体过程见表 6-3。

表 6-3. 包含 DC C 的 USN 值

| 操作 | 命名上下文 | 发起域控制器 | 域控制器 | USN |
| --- | --- | --- | --- | --- |
| 初始 USN 值 | 域 NC | 不适用 | DC A | 1000 |
| 初始 USN 值 | 域 NC | 不适用 | DC B | 2500 |
| 初始 USN 值 | 域 NC | 不适用 | DC C | 3750 |
| 创建 5 个新用户（发起更新） | 域 NC | DC A | DC A | 1005 |
| 接收 5 个新用户（复制更新） | 域 NC | DC A | DC B | 2505 |
| 接收 5 个新用户（复制更新） | 域 NC | DC A | DC C | 3755 |
| 修改用户描述属性（发起更新） | 域 NC | DC B | DC B | 2506 |
| 接收已修改的用户描述属性（复制更新） | 域 NC | DC B | DC A | 1006 |
| 接收已修改的用户描述属性（复制更新） | 域 NC | DC B | DC C | 3756 |

如果 DC A 已经分别从 DC B 和 DC C 完成复制，那么它的 HWM 状态会分别记录从 B 和 C 获取更新的进度。与此同时，A 的 UTDV 会记录发起更新的来源：A 发起的更新覆盖到 A/1005，B 发起的更新覆盖到 B/2506。假设 DC C 在这个示例中只转发了 A 和 B 的更新，没有发起自己的目录更改，那么 A 的 UTDV 不需要仅因为 C 的本地 USN 已推进到 3756，就增加一个 C/3756 条目。

| DC A 上的复制状态 | 标识维度 | 示例进度 | 含义 |
| --- | --- | --- | --- |
| HWM：来自 DC B | B 的 DSA GUID 与 Invocation ID | 源端进度约至 2506 | A 已从直接复制源 B 处理到相应源端进度 |
| HWM：来自 DC C | C 的 DSA GUID 与 Invocation ID | 源端进度约至 3756 | A 已从直接复制源 C 处理到相应源端进度 |
| UTDV：DC A 发起的更新 | A 的 Invocation ID | 1005 | A 已应用 A 发起、USN 不大于 1005 的更新 |
| UTDV：DC B 发起的更新 | B 的 Invocation ID | 2506 | A 已应用 B 发起、USN 不大于 2506 的更新 |
| UTDV：DC C 发起的更新 | — | 本例无条目 | 本例假设 C 没有发起目录更新 |

表中的 HWM 进度值是为了说明来源不同而采用的简化数字，不代表实际 `USN_VECTOR` 只有一个字段。尤其要注意：DC C 的本地 USN 3756 与发起更新 A/1005、B/2506 处于不同的序列空间，不能把 3756 当作 C 发起的更新上界。

##### 补充原理：为什么同时需要 HWM 与 UTDV？

![发起更新、本地 USN 与两个复制向量](./image/diagrams/ad-replication-usn-vectors.svg)

*补充示意图：一项在 A 上发起的更新经过不同路径传播；B 向 C 请求增量时，HWM 允许该更新成为候选，但 UTDV 表明 B 已拥有它。图中箭头表示更新传播或增量请求的方向，不代表固定站点拓扑。*

假设 A 发起一项更新，其来源标识为 A/101。B 和 C 分别复制这项变化，并以自己的本地 USN 记录应用过程，例如 B 的本地 USN 为 501，C 的本地 USN 为 901。属性的发起更新元数据仍然指向 A/101，而不会因为被 B、C 接收就变成 B/501 或 C/901。

随后 B 向 C 请求增量复制。B 的 HWM 表示它从 C 这个直接伙伴处理到的源端进度，例如 C 的本地 USN 进度为 900；因此 C 上本地 USN 为 901 的更新可能进入候选范围。但 C 还会利用 B 提供的 UTDV 判断目标是否已经通过其他路径获得相同的发起更新。既然 B 的 UTDV 已记录 A/101，就没有必要再次发送这项更新。

这就是两种向量需要同时存在的原因：HWM 帮助复制双方维护直接源的续传进度；UTDV 则帮助判断目标是否已经通过任何复制路径获得某项发起更新。二者索引维度不同，不能把同一行的数值机械地设为相同。

##### 回顾

- Active Directory 按命名上下文分别维护复制状态。
- HWM 以直接复制源为维度，保存与上次复制响应关联的 USN_VECTOR 进度。
- UTDV 以发起更新的 Invocation ID 为维度，保存已经应用的发起 USN 上界。
- 接收 DC 会为复制更新分配自己的本地 USN，但不会因此改变属性更新的原始 Invocation ID 和发起 USN。
- 通过 UTDV 进行传播抑制，可以避免同一发起更新经不同复制路径反复传输。

#### 复制过程中对象元数据的修改方式

> **注意**：为尽量减少缩写，本节中术语 *域控制器( Domain Controller ,DC)* 和 *服务器( server )* 可互换使用。术语 *属性( property )* 和 *特性( attribute )* 在此也可互换使用。

要了解复制过程中实际数据是如何修改的，请考虑一个四步示例：

1. 在 DC A 上创建一个对象（一个用户）。
2. 该对象被复制到 DC B。
3. 该对象随后在 DC B 上被修改。
4. 对该对象的新更改被复制回 DC A。

此四步过程如 图 6-12 所示。该图描绘了在代表每个步骤的四个时间段内，用户对象在 DC A 和 DC B 上的状态。

现在，请结合 图 6-12 来阅读对每个步骤的讨论。

##### 步骤 1：在服务器 A 上初始创建用户

当在域控制器( Domain Controller ,DC ) A 上创建用户时，DC A 就是源服务器( originating server )。在 Active Directory 数据库中表示在 DC A 上创建新用户的事务期间，会为该事务分配一个更新序列号( Update Sequence Number ,USN )，其值为 1000。该用户的 `uSNCreated` 和 `uSNChanged` 属性会自动设置为 `1000`（对应用户创建事务的 USN）。该用户的所有属性也会用一组数据进行初始化，如下所示：

- 该属性的值（一个或多个）根据系统默认值或创建用户时给定的参数进行设置。
- 该属性在 DC A 上的本地 USN 设置为 1000（此事务的 USN）。
- 该属性的版本号设置为 1。
- 该属性的时间戳设置为对象的创建时间。
- 该属性的发起数据库实例标识设置为 DC A 当前的 Invocation ID。
- 该属性的发起 USN（Originating USN）设置为 1000（此事务的 USN）。

这些信息可以说明有关该用户的几件事：

- 该用户是在此域控制器上的事务 1000 期间创建的（`uSNCreated` `= 1000`）。
- 该用户最后一次更改是在事务 1000 期间（`uSNChanged` `= 1000`）。
- 该用户的属性从未修改过其原始值（属性版本号 = 1），并且这些值是在事务 1000 期间设置的（各属性的 USN = 1000）。
- 每个属性最后一次由 DC A 在事务 1000 期间发起更新（发起数据库实例的 Invocation ID 和发起 USN）。

前面的讨论展示了两个对象级值( per-object values )和五个属性级值( per-attribute values )发生了更改。虽然 `uSNChanged` 和 `uSNCreated` 是 Active Directory 中每个对象上的实际属性，但对象的属性只能拥有值，不能包含其他属性，例如版本号。

实际上，对于对象的每个属性，其复制元数据（包括属性版本、发起更改时间、发起数据库实例的 Invocation ID、发起 USN，以及接收 DC 上的本地 USN）会编码为结构化数据，并存储在对象的非复制属性 `replPropertyMetaData` 中。需要区分发起 USN 与本地 USN：前者属于最初发起更新的数据库实例，后者记录该更新在当前 DC 上应用时的本地序列值。Microsoft 的 `DS_REPL_ATTR_META_DATA` 结构将发起服务器标识明确表示为 `uuidLastOriginatingDsaInvocationID`，而不是 DSA GUID。参见 [MS-DRSR：DS_REPL_ATTR_META_DATA](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/f7a10e53-9c45-4719-a641-4db15e385297)。

> **注意**：可使用 PowerShell、*repadmin*、*adfind*、ADSI Edit 或 LDP 查看属性元数据。有关如何查看复制元数据的示例，请参阅侧边栏查看复制元数据。



查看复制元数据

复制元数据( Replication Metadata )可通过多种工具轻松查看，并且可能是故障排除过程中的关键组成部分，尤其是在尝试确定活动目录( Active Directory ,AD)中的数据何时何处发生更改时。在本示例中，我们将使用 *repadmin* 显示 Administrator 帐户的复制元数据：




```
repadmin /showobjmeta "DC01" "CN=Administrator,CN=Users,DC=contoso,DC=com"
```


*repadmin* 在此示例中需要两个参数：

- 要在其上查询元数据的域控制器( Domain Controller ,DC)
- 要显示其元数据的对象的可分辨名称( Distinguished Name ,DN)

下面显示了部分结果输出。您将注意到，每个复制的属性都存储本地 USN 和原始 USN、原始域控制器、更改的日期和时间以及版本号。




```
Loc.USN  Originating DSA Org.USN   Org.Time/Date        Ver Attribute
=======  =============== ========= ===================  === ============
8194     SiteA\DC01      8194      2008-03-24 21:27:24   1  objectClass
8194     SiteA\DC01      8194      2008-03-24 21:27:24   1  cn
8194     SiteA\DC01      8194      2008-03-24 21:27:24   1  description
8194     SiteA\DC01      8194      2008-03-24 21:27:24   1  instanceType
8194     SiteA\DC01      8194      2008-03-24 21:27:24   1  whenCreated
8194     SiteA\DC01      8194      2008-03-24 21:27:24   1  displayName
8194     SiteA\DC01      8194      2008-03-24 21:27:24   1  name
15987    SiteA\DC02      12117     2008-04-14 11:07:42   2  pwdLastSet
```


您还可以使用 *Get-ADReplicationAttributeMetadata* cmdlet 通过 Windows PowerShell 检索相同信息。Windows PowerShell 为处理此类数据提供了更强大的接口。以下命令（全部在一行中输入）对数据进行排序，以匹配 *repadmin* 的输出：




```
Get-ADReplicationAttributeMetadata `
-Object "CN=Administrator,CN=Users,DC=contoso,DC=com" `
-Server dc01 | Select LocalChangeUsn, `
LastOriginatingChangeDirectoryServerIdentity, `
LastOriginatingChangeUsn, LastOriginatingChangeTime, `
Version, AttributeName | ft
```




##### 步骤 2：将原始写入复制到 DC B

稍后，当此对象复制到 DC B 时，DC B 会将该用户作为复制写入添加到其 Active Directory 副本中。在此事务期间，将分配 USN 2500，并且用户的 `uSNCreated` 和 `uSNChanged` 属性会修改为对应于 DC B 的事务 USN (2500)。

由此我们可以了解到几个关键点：

- 该用户是在此服务器上的事务 2500 期间创建的（`uSNCreated` `= 2500`）。
- 该用户上次更改是在事务 2500 期间（`uSNChanged` `= 2500`）。
- 该用户的属性从未修改过其原始值（属性版本号 = 1），并且这些值是在事务 2500 期间设置的（属性的 USN = 2500）。
- 每个属性最后一次由发起服务器 DC A 在事务 1000 期间设置（发起数据库实例的 Invocation ID 和发起 USN）。




![How metadata is modified during replication](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663380.webp)


图 6-12. 复制期间元数据如何修改

##### 步骤 3:在域控制器 B( Domain Controller B ,DC B )上更改用户密码

现在，DC B 上已复制且可写的用户对象发生了一次原始写入( Originating Write )，即密码更改。由于距最初创建该用户已过去一段时间，因此分配给此密码更改事务的更新序列号( Update Sequence Number ,USN )为 3777。更改密码时，用户的 `uSNChanged` 属性被修改为 `3777`。此外，密码属性(且仅密码属性)按以下方式修改:

- 设置密码值。
- 该属性在 DC B 上的本地 USN 设置为 3777（此事务的 USN）。
- 该属性的版本号设置为 2。
- 该属性的时间戳设置为事务 3777 发生的日期/时间。
- 该属性的发起数据库实例标识设置为 DC B 当前的 Invocation ID。
- 该属性的发起 USN 设置为 3777（此事务的 USN）。

查看该用户对象时，现在可以看到该对象上次更改是在事务 3777 期间，并且该事务表示一次源自 DC B 的密码更改。

##### 步骤 4:将密码更改复制到 DC A

此步骤与步骤 2 类似。当 DC A 在复制期间收到密码更新时，它会为该更改事务分配 USN 1333。

> **注意**：请记住，更新发生在属性级别而非对象级别，因此仅发送密码，而不发送整个用户对象。

在事务 1333 期间，用户的 `uSNChanged` 属性被修改为与服务器 A 的事务 USN 相对应。

> **注意**：如果你在实际的域控制器上重现此分步演练，你会注意到两处差异。

第一处差异是，在从 DC A 复制到 DC B 之后，`cn` 属性实际上会显示始发写入来自 DC B。这是一个影响任何给定对象的 RDN 属性的后端实现细节，也是此类差异唯一出现的情况。

第二处差异是，密码更改实际上会更新多个属性，而不仅仅是一个。涉及的属性包括 `dBCSPwd`、`unicodePwd`、`pwdLastSet`、`ntPwdHistory` 和 `lmPwdHistory`。这是另一个后端实现细节。对于大多数属性，当你专门更新单个属性时，只有该属性会被修改和复制；密码则作为特殊情况处理。

由此，我们可以了解到以下几点:

- 该用户是在此服务器上的事务 1000 期间创建的(`uSNCreated` `= 1000`)。
- 该用户最后一次更改是在事务 1333 期间(`uSNChanged` `= 1333`)。
- 除一个属性外，该用户的所有属性都保留了其原始值(属性版本号 = 1)，并且这些值是在事务 1000 时设置的(属性的 USN = 1000)。
- 除一个属性外，所有属性最后一次均由发起服务器 DC A 在事务 1000 期间设置（发起数据库实例的 Invocation ID 和发起 USN）。
- 密码自创建以来首次被修改（密码版本号 = 2）是在 DC A 的事务 1333 期间应用的；该更改最初是在 DC B 的事务 3777 期间发起的（发起数据库实例的 Invocation ID 和发起 USN）。

以上就是复制期间对象和属性元数据的修改方式。现在让我们来看看复制究竟是如何发生的。

#### 两个服务器之间命名上下文（Naming Context，NC）的复制

Active Directory 复制按 NC 分别进行。一次复制连接表示一个方向上的入站复制：目标 DC 向源 DC 请求更新，由源 DC 返回目标尚未获得的更改。即使两台 DC 彼此都是复制伙伴，也需要分别建立两个方向的入站复制关系；一次从 B 到 A 的复制周期不会自动把 A 的新更改反向发送给 B。

站点内复制通常会结合变化通知触发后续拉取；站点间复制则受站点链接计划和复制间隔控制。无论触发方式如何，实际的数据传输仍由目标 DC 发起复制请求并从源 DC 拉取更新。下面以目标 DC A 从源 DC B 获取某个 NC 的更新为例，说明一个复制周期的主要阶段。

##### 步骤 1：目标 DC 发起复制请求

当复制计划或变化通知触发复制时，目标 DC A 针对某个 NC 向源 DC B 发起请求。请求通过目录复制服务远程协议（Directory Replication Service Remote Protocol，MS-DRSR）的 `IDL_DRSGetNCChanges` 方法发送。请求中包含的关键信息包括：

- 要复制的 NC；
- 目标 DSA 的 GUID，以及源 DC 当前的 Invocation ID；
- 目标 DC 上次从该源获取更新时保存的 `usnvecFrom` 续传状态；
- 目标 DC 的 UTDV，用于说明它已经应用过哪些发起更新；
- 本次响应的对象数近似上限（`cMaxObjects`）和字节数近似上限（`cMaxBytes`）；
- 与复制方式、初始化同步及其他行为有关的标志。

这里的 `usnvecFrom` 不是“目标 DC 的全局最高 USN”，而是与这个 NC 和直接复制源相关联的复制状态。目标 DC 会把先前响应中的 `usnvecTo` 作为后续请求的续传依据。请求结构可参见 [MS-DRSR：Appendix A Full IDL](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/3f5d9495-9563-44de-876a-ce6f880e3fb2)。

此步骤如图 6-13 所示。图中表示 A 为命名上下文 `xxxx` 向 B 发起复制请求；实际更新数据随后由 B 返回给 A。




![Initiating replication with Server B for NC xxxx](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663381.webp)


图 6-13. 为 NC xxxx 发起与服务器 B 的复制

##### 步骤 2：源 DC 确定需要返回的更新

源 DC B 接收请求后，会结合目标提供的续传状态和 UTDV，确定本轮需要返回的对象更新。HWM 用于限定从 B 这个直接源继续检查的范围；UTDV 则用于识别目标是否已经从其他复制路径获得某项发起更新。

例如，假设 A 从 B 保存的高水位进度约为 1108，而 B 的本地更新序列已经推进到 1112。B 在该范围内有以下候选更新：

表 6-4. 可能要发送的更新

| 服务器 B 的本地 USN | 发起数据库实例的 Invocation ID | 发起 USN |
| --- | --- | --- |
| 1109 | 服务器 E 的 Invocation ID | 567 |
| 1110 | 服务器 E 的 Invocation ID | 788 |
| 1111 | 服务器 B 的 Invocation ID | 1111 |
| 1112 | 服务器 D 的 Invocation ID | 2345 |

假设 A 的 UTDV 已记录服务器 D 的 Invocation ID，覆盖到发起 USN 2350；但 A 对服务器 E 的条目只覆盖到 540。于是，B/1109 对应的 E/567、B/1110 对应的 E/788，以及 B/1111 对应的 B/1111，都是 A 尚未覆盖的发起更新，需要返回。B/1112 对应的 D/2345 已被 A 的 UTDV 覆盖，不必重复传输。

这就是传播抑制（Propagation Dampening）：即使某项更新出现在源 DC 的本地候选范围内，只要目标已经通过其他复制路径获得该发起更新，源端就可以避免再次发送相同的更新。这里比较的是发起 Invocation ID 和发起 USN，而不是直接比较两台 DC 的本地 USN。

##### 步骤 3：源 DC 返回更新和复制状态

B 将需要发送的对象更新放入响应，并返回复制状态信息。协议响应中的重要字段包括：

- `pObjects`：本次返回的对象更新；
- `usnvecFrom` 与 `usnvecTo`：用于关联和推进本次复制周期的 USN_VECTOR 状态；
- `pUpToDateVecSrc`：源 DC 的最新性向量信息；
- `fMoreData`：布尔值，表示当前响应是否为本次复制周期的最后一批数据。

`cMaxObjects` 和 `cMaxBytes` 用于限制单次响应的大小。当本次响应达到限制、但仍有更新需要返回时，源 DC 会将 `fMoreData` 设为 `TRUE`；目标 DC 随后使用返回的续传状态继续请求下一批数据。只有在复制周期完成后，目标才会将该源端进度作为后续复制的续传依据。不要将 `usnvecTo` 简化成“最后一个实际传输对象的 uSNChanged”：即使某个候选更新因目标 UTDV 已覆盖而被过滤，源端进度仍可能推进到该更新之后。

响应结构可参见 [MS-DRSR：DRS_MSG_GETCHGREPLY_V1](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/bd70a9c3-c1d3-48cf-9c24-503a5567d09c)。

如图 6-14 所示，B 将本批对象更新和复制状态返回给 A。




![Server B sends the updates to Server A for NC xxxx](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663382.webp)


图 6-14. 服务器 B 向服务器 A 发送 NC xxxx 的更新

##### 步骤 4：目标 DC 应用更新

A 接收响应后，将其中的对象和属性更新应用到自己的 NC 副本。复制更新在 A 上提交时，会分配 A 自己的本地 USN，并更新相应对象的本地 `uSNChanged` 等属性。与此同时，属性复制元数据会保留原始发起更新的信息，例如属性版本、发起时间、发起 Invocation ID 和发起 USN。

因此，同一项更新在 A、B 和 C 上可以分别对应不同的本地 USN，但其发起更新元数据仍然指向同一个 Invocation ID 和发起 USN。接收端本地 USN 用于跟踪本地数据库状态；发起 USN 用于识别更新最初来自哪个数据库实例。两者不能互换。

##### 步骤 5：完成复制周期并更新向量

如果响应中的 `fMoreData` 为 `TRUE`，A 会继续向 B 请求下一批更新，直到源端表示本轮数据已经返回完毕。完成复制周期后，A 保存源端返回的续传状态，并将其用于更新 `repsFrom` 中与 B 对应的 `usnVec`。这就是 HWM 记录的直接源复制进度。

A 还会根据 B 返回的 UTDV 信息更新自己的 `replUpToDateVector`。它不会用 B 的向量简单覆盖自己的向量，而是合并各个发起 Invocation ID 的已知进度：如果 B 已经掌握某个发起实例更高的 USN 上界，A 在完成复制后也可以记录这个已知范围。

表 6-5 展示了 A 完成与 B 的复制周期前后，A 所记录的示意状态。这里的 UTDV 列表示 A 对各个发起实例的了解程度，不是“B 自己的 UTDV 表”：

表 6-5. 复制前后 DC A 的 HWM 与 UTDV 状态

| DC A 上的记录 | 步骤 1 之前 | 步骤 5 之后 |
| --- | --- | --- |
| HWM：来自服务器 B 的源端进度 | 1108 | 1112 |
| UTDV：服务器 B 发起的更新 | 1108 | 1111 |
| UTDV：服务器 C 发起的更新 | 100 | 100 |
| UTDV：服务器 D 发起的更新 | 2350 | 2350 |
| UTDV：服务器 E 发起的更新 | 540 | 788 |

在这个例子中，A 的 HWM 从 B 的源端进度推进到 1112；但 A 的 UTDV 对 B 发起的更新只推进到 1111，因为 B/1112 实际上是由 D/2345 发起、且 A 早已掌握的更新。与此同时，A 从 B 的 UTDV 获知 B 已经掌握 E/788，因此也可以将自己对 E 的发起更新覆盖范围推进到 788。HWM 和 UTDV 的数值不同，正是因为它们分别描述直接源端进度和发起更新覆盖范围。

##### 小结

- HWM 用于记录从某个直接复制伙伴获取 NC 更新的续传进度。
- UTDV 用于识别目标已经通过任意复制路径应用过哪些发起更新，减少重复传输。
- 每个 NC 都独立维护复制状态；不同 NC 的 HWM 和 UTDV 不能混为一谈。
- 目标 DC 会为复制更新分配本地 USN，但保留属性的原始发起元数据。
- 一次入站复制连接只描述一个方向；反方向的更新需要由另一端发起自己的入站复制请求。

#### 复制冲突的解决机制

多主复制允许管理员在不同域控制器上同时进行修改，但这些修改在复制之前可能彼此冲突。例如，服务器 A 创建了一个对象，服务器 B 又在同一个父容器中创建了名称相同的另一个对象。由于同一父容器中的对象不能具有相同的相对可分辨名称（RDN），目录必须在复制过程中解决这一命名冲突，而不能简单地保留两个完全相同的名称。

另一种情况是，管理员在服务器 D 上将对象移动到某个组织单位（OU），而服务器 B 上的另一项操作恰好删除了该 OU。复制完成后，需要决定原本位于该 OU 中的对象应如何处理：是随父对象一同删除，还是转移到其他容器。

第三种情况是，管理员通过服务器 B 更改用户的密码，而用户自己又通过服务器 C 修改密码。当两次更新汇合时，AD 必须决定哪一次属性更新成为最终结果。

这些冲突会在各域控制器接收并处理复制更新时得到解决。具体的冲突协调规则及结果传播方式取决于冲突的类型。

##### 同一属性的修改冲突

如果同一对象的同一个普通属性在不同域控制器上被修改，而两次修改在发生时尚未完成相互复制，接收更新的 DC 会按照属性复制元数据中的优先顺序判断应保留哪个值：

1. 首先根据协议规定的版本比较规则比较属性更新的版本号（Version Number）。在常见、不涉及计数回绕的情形中，版本号较高的更新优先。
2. 如果版本号相同，则比较发起更新时间戳（Originating Change Time），时间较晚的更新优先。
3. 如果版本和时间戳均相同，则按照协议规定的 GUID 比较规则比较发起数据库实例的 Invocation ID，确定最终采用的属性更新。发起 USN 与接收方的本地 USN 都不是这个冲突比较过程的第四个排序条件。参见 [MS-DRSR：AttributeStamp](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/2973bb80-c8ed-450d-a981-59639e09820b)。

![普通属性复制冲突的比较顺序](./image/diagrams/replication-conflict.svg)

*补充示意图：仅示意普通单值属性发生并发修改时的元数据比较；链接值复制等其他情况具有各自规则。*

> **注意**：复制元数据中的时间戳以协调世界时（UTC）为基准。时间戳只是冲突比较的一个因素，并不是 AD 跟踪所有复制进度的主要依据。

##### 补充原理：链接值复制（Linked Value Replication，LVR）

普通单值属性的并发修改可能需要选出一个最终值，但多值属性的复制粒度并不总是整个属性。对于适用的链接属性，AD DS 支持以单个链接值为单位维护复制元数据。这种机制称为链接值复制（LVR），从 Windows Server 2003 interim 林功能级别或 Windows Server 2003 林功能级别开始支持。需要注意，提高林功能级别不会自动把组中所有既有成员值转换为 LVR；在升级前已经存在的成员值仍可能保留旧的整属性复制形式。若要将这些历史成员值转换为链接值复制，需要按 Microsoft 的说明将相应成员移除后再重新添加。参见 [Microsoft Learn：Active Directory 最大限制与可伸缩性](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/active-directory-domain-services-maximum-limits)。

例如，一个组的 member 属性已经包含 Alice。DC A 上的管理员添加 Bob；与此同时，DC B 上的另一位管理员添加 Carol。两次操作都涉及同一个组的 member 属性，但操作的是两个不同的成员链接。启用适用的 LVR 后，不需要在“包含 Bob 的整组列表”和“包含 Carol 的整组列表”之间选出一个胜者；不同链接值可以分别传播并保留下来。

![不同链接值的并发更新与复制收敛](./image/diagrams/ad-linked-value-replication.svg)

*补充示意图：两台 DC 最初都包含 Alice，之后分别增加 Bob 和 Carol；在没有其他并发变更、复制正常完成的条件下，两台 DC 均收敛到三个成员。*

| 比较维度 | 普通属性复制 | 适用的链接值复制 |
| --- | --- | --- |
| 元数据粒度 | 属性的更新 | 单个链接值的更新 |
| 并发修改 | 同一属性的不同更新按适用规则解决冲突 | 不同链接值可独立合并 |
| 删除处理 | 按属性更新及相应删除语义处理 | 链接删除具有自身状态与复制元数据 |
| 典型示例 | description | group 对象的 member |

不能把 LVR 理解为任意多值属性都会自动合并。组的 member 是正向链接，memberOf 则是目录服务维护的反向关系；两者不是两份需要由管理员分别修改并同步的成员列表。不同成员链接之间的并发操作与对同一个链接的并发添加、删除也不同。后者涉及该链接自身的创建时间、版本及其他复制元数据，不能直接套用普通单值属性的简化比较规则。

MS-DRSR 的 LinkValueStamp 在 AttributeStamp 基础上增加链接创建、删除与到期相关信息。删除状态在适用期限内保留，是为了让其他副本有机会得知链接已被移除，而不是将该链接立即从整个林的状态中抹去。即使所有 DC 的目录成员关系已经收敛，现有 Kerberos 票据及访问令牌也可能仍反映先前状态；目录复制与认证上下文更新是两个独立过程。

参考：[MS-DRSR：LinkValueStamp](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/6a951789-7afa-47dd-a96c-83fc0e30aa3d)。

##### 父对象删除引起的冲突

例如，一台 DC 在名为 People 的 OU 中创建或移动对象，而另一台 DC 在相近时间删除了该 OU。复制之后，新对象原本所属的父容器已经不存在。

处理这类冲突时，父对象保持删除状态，而仍需保留的子对象会被放入对应命名上下文的 LostAndFound（丢失和找到）容器，以免目录中出现没有有效父对象的孤立对象。mycorp.com 域中该容器的 DN 如下：

```
cn=LostAndFound,dc=mycorp,dc=com
```

配置命名上下文也具有专门的 LostAndFoundConfig 容器。对于 mycorp.com 林，其位置如下：

```
cn=LostAndFoundConfig,cn=Configuration,dc=mycorp,dc=com
```

##### 对象命名冲突

同一父容器中每个对象的相对可分辨名称（RDN）必须唯一。如果不同 DC 在尚未同步时分别创建了同名对象，复制过程就需要确定哪个对象保留原名称，哪个对象使用冲突名称。这里比较的是对象命名相关的复制元数据，而不是整个对象具有一个统一的版本号：

1. 比较命名属性更新的版本号，较高版本优先。
2. 如果版本相同，则比较相关更新的发起时间戳，较晚的更新优先。
3. 如果时间戳也相同，则依据发起数据库实例标识符的确定性比较规则选择优先更新。

未能保留原名称的对象不会仅因命名冲突而被删除，而是获得一个包含自身 GUID 的唯一冲突名称。因此，协调完成后两个对象仍可同时存在。冲突名称的格式为 *<ObjectName><LineFeed>CNF:<ObjectGUID>*。

> **警告**：这里讨论的冲突处理针对对象的 RDN（通常对应 `cn` 等命名属性），不等同于其他属性的唯一性检查。例如，`sAMAccountName` 的重复值需要通过独立机制处理，相关内容见下面的说明。

在以下示例中，一台名为 *PC04* 的计算机因冲突而被重命名。这很可能发生在管理员在将该计算机加入域时遇到错误，然后随后再次尝试之后。在随后的尝试中，管理员在复制发生之前连接到了另一台域控制器( Domain Controller ,DC)：




```
CN=PC04\0ACNF:41968ad2-717e-4ffc-a876-04798d288ede,CN=Computers,DC=contoso,DC=com
```




##### 重复的 sAMAccountName 与 objectSID

重复的 `sAMAccountName` 和 `objectSID` 属于安全账户管理（SAM）层面的异常，不应与对象 RDN 冲突混为一谈。正常情况下，AD DS 会在账户创建和名称解析过程中执行相应的唯一性检查；如果因多主并发、异常恢复或目录数据不一致出现重复值，管理员应先确认对象的 DN、SID、所属域和实际使用情况，再决定如何修复。

对于同一域内重复的 `sAMAccountName`，SAM 在检测到冲突时可能将其中一个账户的名称改写为 `$DUPLICATE-<RID>`，其中 RID 是该对象 SID 的相对标识符部分。不要将这一自动处理行为当作账户命名策略，也不要只凭前缀推断哪个对象应该保留。应结合事件日志、对象 DN、SID、组成员关系和服务依赖关系核查，并为需要保留的账户设置明确且唯一的登录名。

重复的 `objectSID` 更为严重。每个安全主体都应具有唯一 SID。RID 池由 RID 主控（RID Master）分配给各 DC；在极少数异常情况下，例如管理员在原 RID 主控仍在线但暂时隔离时强行夺取 RID 主控角色，可能造成同一 RID 池被分配给不同 DC，进而产生重复 SID。不能把这种情况描述为“域控制器一发现重复 SID 就自动删除所有相关账户”。

Microsoft 提供 `ntdsutil` 用于检查和清理重复 SID。清理操作可能删除具有重复 SID 的账户对象，因此具有破坏性；执行前必须先识别重复账户、确认业务影响并准备恢复方案。不要在未确认根因和对象归属时直接执行清理。具体步骤见 [Microsoft Learn：使用 Ntdsutil 查找和清理重复安全标识符](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/ntdsutil-find-clean-duplicate-security-identifiers)。

##### 复制冲突解决方案

假设服务器 A 首先从服务器 B 拉取更新，再从服务器 C 拉取更新。当 A 处理 C 发来的更新时，发现它与此前从 B 接收的更新发生冲突。根据相应的复制元数据，A 判定 C 发起的更新优先。此时 A 与 C 的对应属性值已经一致，但 B 的副本还需要更新。

在后续复制过程中，B 从 A 获得 C 发起的更新。由于复制元数据保留了更新的原始发起信息，B 可以采用与 A 相同的规则解决冲突，并最终采用一致的属性值。这样，各个目录副本能够逐渐收敛，而不需要由一个中央服务器重新裁决每次冲突。

如果某台 DC 在本地写入完成后、尚未将更新复制给其他 DC 之前永久损坏，这些仅存在于该副本中的更新可能丢失。

> **注意**：另一种情况是，如果该服务器很久之后才重新上线，并尝试将这些更改复制回 Active Directory，那么发生冲突解决的可能性就会大得多（如果该服务器上所做的许多更改，后来在其他服务器上以更近的时间点已对 Active Directory 做了相同更改，则该服务器会在冲突中失败）。这不是什么问题，但属于您需要了解的情况。

### 6.3 常见复制问题

在实际的 Active Directory 环境中，复制故障可能导致不同域控制器保存不一致的目录数据。本节介绍两类需要重点理解的问题：残留对象（Lingering Object）和 USN 回滚（USN Rollback）。掌握它们的成因与表现，有助于判断复制异常，并选择合适的恢复方式。

#### 残留对象

残留对象（Lingering Object）是指某个目录副本中仍然存在，但其他副本已经删除该对象，并在墓碑生存期（Tombstone Lifetime）结束后清除了相应删除记录。典型情况是某台 DC 长期无法与复制拓扑中的其他 DC 同步，离线时间超过墓碑生存期，之后又重新接入网络。由于它没有收到对象删除操作，也没有收到后续的删除记录清理信息，因此可能继续保留该对象。第 18 章将详细介绍删除记录的生命周期。墓碑生存期取决于林的历史配置；新建的受支持 Windows Server 林通常使用 180 天，但较早建立的林可能保留 60 天或管理员自定义的值。升级域控制器不会自动改写现有林的墓碑生存期。

如果 DC 错过了对象删除操作，而其他副本已经清除了相应的墓碑，该 DC 就可能继续保留本应不存在的对象。这会造成目录副本不一致：不同 DC 可能返回不同的用户、联系人或打印机对象；Exchange 地址列表可能出现已删除的条目，用户也可能看到已经取消发布的打印队列。若残留对象是安全主体，还可能影响身份管理和资源访问，因此不能将其仅视为显示异常。

残留对象通常会伴随目录服务复制事件或 Repadmin 错误。处理时，应先防止残留对象重新传播，再确认受影响的目录分区、源 DC 和目标 DC，并清理不一致对象。

应在林中的所有 DC 上启用*严格复制一致性（Strict Replication Consistency）*，以阻止残留对象重新进入目录。当目标 DC 收到一个本地副本中不存在的对象更新时，严格复制一致性会阻止它从源 DC 请求该对象的完整副本，并停止该目标 DC 从相应源 DC 入站复制该目录分区。若未启用严格复制一致性，目标 DC 可能会向源 DC 请求完整对象，从而将残留对象重新引入林中，使已经完成的删除操作看起来被撤销。这里停止的是目标 DC 与该源 DC 之间相关目录分区的入站复制，并不是在整个林中全局隔离源 DC。该设置位于以下注册表项：




```
Path: HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\NTDS\Parameters
Value Name: Strict Replication Consistency
Value Type: REG_DWORD
Value: 1
```

> **注意**：可以使用 `repadmin` 在林中的所有 DC 上启用严格复制一致性：
>
> ```
> repadmin /regkey * +strict
> ```
>
> 新建林中该设置通常默认启用，但如果林最初由 Windows 2000 Server 建立，默认值可能为禁用。升级域或林功能级别不会自动改变现有 DC 上的该设置，因此仍应逐台检查并确认。

清理残留对象时，应先识别受影响的目录分区和包含权威数据的源 DC。Microsoft 当前推荐优先使用 Lingering Object Liquidator v2（LoLv2）；如果无法使用该工具，可以使用 `repadmin /removelingeringobjects`。该命令会将目标 DC 上的对象与指定权威源 DC 的相应目录分区进行比较，以识别并删除目标端多出的对象。执行删除前，应先运行咨询模式，并核对对象 DN、目录分区、权威源 DC 和影响范围。参见 [Microsoft Learn：如何检测和删除残留对象](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/information-lingering-objects)。

下面以 `contoso.com` 域为例，说明如何先检查、再清理 DC17 上的域分区残留对象。此处使用 DC05 作为权威源：

1. 运行 `repadmin /showrepl DC05`，从输出中找到 DC05 的 DSA object GUID。注意，命令需要的是 DSA object GUID，而不是下面同时显示的 Invocation ID：

   

   
```
   SiteA\DC05
   DSA Options: IS_GC
   Site Options: (none)
   DSA object GUID: 67c1ee19-4706-4c56-b1cb-3a299541376e
   DSA invocationID: 54770948-f0d3-44ed-ae26-291ab6200ed4
```


2. 在咨询模式下对 *DC17* 运行“删除残留对象命令”，以获取将要删除的对象列表：

   

   
```
   repadmin /removelingeringobjects DC17 67c1ee19-4706-4c56-b1cb-3a299541376e 
   dc=contoso,dc=com /advisory_mode
```


   命令中的参数依次为目标 DC（`DC17`）、权威源 DC 的 DSA object GUID，以及需要检查的目录分区 DN（`dc=contoso,dc=com`）。

3. 检查 DC17 的目录服务事件日志，并查看咨询模式输出所报告的对象。残留对象相关事件可能包括 1988、1388 或 2042；具体事件取决于残留对象被检测到的阶段和系统版本。不要仅依赖事件编号判断清理范围，应核对对象 DN、目录分区和源 DC。

4. 再次运行删除残留对象命令，但不要使用 */advisory_mode* 开关，以从 *DC17* 的域分区中删除残留对象：

   

   
```
   repadmin /removelingeringobjects DC17 67c1ee19-4706-4c56-b1cb-3a299541376e 
   dc=contoso,dc=com
```


对 DC17 承载的每个目录分区，都需要分别评估是否存在残留对象。这可能包括域 NC、Configuration NC、Schema NC、DNS 应用程序分区，以及 GC 所承载的只读部分副本。清理前应确认每个分区对应的权威源 DC。

#### USN 回滚

随着虚拟化技术的普及，USN 回滚（USN Rollback）成为域控制器维护中必须理解的问题。它可能导致目录更新无法被其他 DC 正常复制，并造成账户、密码和其他目录数据不一致。传统风险主要来自不受支持的虚拟机快照回退、磁盘映像恢复或其他未遵循 AD 感知恢复流程的操作。Windows Server 2012 引入了基于 VM-Generation ID 的虚拟化域控制器保护机制，第 9 章将进一步介绍。本节先说明在没有这些保护机制时，USN 回滚会如何破坏复制进度。

此前介绍过，USN 是域控制器本地用于标记数据库更新的递增序列。它可以理解为数据库实例的逻辑时钟，而不是实际日期和时间。如果将数据库恢复到过去的状态，却继续沿用原来的 Invocation ID，已经使用过的 USN 就可能被重新分配给恢复后产生的新更新。复制伙伴会把这些新更新误认为旧数据库世代中已经处理过的更新。图 6-15 展示了这一过程：

1. 在 USN 为 5 时，管理员创建虚拟机( Virtual Machine ,VM )的快照。
2. 在本地进行多次更改，USN 递增到 9。
3. 接下来，管理员回滚快照。USN 现在为 5。
4. 再次进行多次更改，它们被分配 USN 6 到 9。

关键在于第 4 步：回退后产生的新更新重新使用了旧 USN。如果其他 DC 仍将这些 USN 与原来的 Invocation ID 关联，就可能认为相应更新早已复制，从而跳过恢复后新产生的更改。




![Active Directory’s logical clock—the USN](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663383.webp)


图 6-15. Active Directory 的逻辑时钟——USN

为了更好地理解，回想一下我们之前讨论过，DC 会在其高水位标记向量表( high-watermark vector tables )中跟踪它们从其他 DC 复制的更改。让我们再次审视前面的场景，考虑图 6-16中所示的复制过程：

1. 在 T1，DC-A 的 `highestCommittedUSN` 为 `100`。DC-B 的高水位标记向量( High-Watermark Vector ,HWMV )反映了这一点，且这两个 DC 处于同步状态。
2. 在 T2，管理员在虚拟机监控程序( Hypervisor )中对 DC-A 创建快照。
3. 在 T3，管理员在 DC-A 上创建 75 个用户，使 DC-A 的 `highestCommittedUSN` 增加到 `175`。DC-B 复制这些更改并更新其 HWMV，以反映它已从 DC-A 复制到更改 175。
4. 在 T4，管理员将 DC-A 回滚到创建快照之前的状态。DC-A 的 `highestCommittedUSN` 现在再次为 `100`。
5. 在 T5，管理员在 DC-A 上创建 15 个用户，使 DC-A 的 `highestCommittedUSN` 增加到 `115`。如果没有回滚检测机制，DC-B 仍会根据旧的 HWMV 请求 USN `175` 之后的更新；但 DC-A 当前只到 `115`，可能因此报告没有更高 USN 的更新可发送。这样，DC-A 在恢复点之后产生的新更改就不会按预期传播到 DC-B。

在这个示例中，DC-A 回退后产生的更新无法被已经记录了更高复制水位的 DC-B 正常获取，目录副本因此可能失去一致性。受支持的 Windows Server 版本包含检测 USN 回滚的机制；检测到异常时，系统会记录目录服务事件并限制相关复制操作。在支持 VM-Generation ID 的虚拟化平台上，Windows Server 2012 及更高版本的虚拟化 DC 可以检测虚拟机代际标识变化，并触发保护流程，例如重置 Invocation ID 和丢弃旧 RID 池，使复制伙伴能够识别新的数据库世代。该保护依赖受支持的虚拟化平台和 AD 感知恢复流程，不意味着可以任意回滚快照或直接还原底层数据库文件。

![Active Directory replication with USN rollback](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663384.webp)

图 6-16. USN 回滚时的 Active Directory 复制

##### 补充原理：数据库世代与虚拟机恢复

USN 回滚的核心并不是 USN 数值变小这一现象本身，而是旧序列值在同一数据库 Invocation ID 下被重新使用。复制伙伴无法仅根据数值判断该序列对应的是原来的更新，还是恢复后新产生的更新。

在受支持的虚拟化环境中，虚拟机监控程序提供 VM-Generation ID，AD DS 保存其已知值。检测到代际标识发生变化时，目录服务可以重置 Invocation ID 并丢弃此前分配的 RID 池。这样新的发起更新属于新的数据库复制世代，后续安全主体创建也不会继续使用可能已在恢复点之后消耗的旧 RID 分配状态。

| 情形 | 数据库标识与复制状态 |
| --- | --- |
| 正常运行 | 当前 Invocation ID 下的本地序列持续推进 |
| 不受支持的旧状态恢复 | 可能保留旧 Invocation ID 并复用旧 USN，导致其他副本误判已知更新范围 |
| 受支持的虚拟化保护触发 | Invocation ID 发生变化，旧 RID 池被丢弃，随后按照适用恢复规则重新同步 |

VM-Generation ID、DSA GUID 与 Invocation ID 是三种不同标识：前者来自虚拟化平台，用于感知虚拟机世代变化；DSA GUID 标识目录服务代理对象；Invocation ID 标识复制数据库世代。重置 Invocation ID 不要求把 DC 的所有目录对象标识都重新生成。

安全恢复也不意味着能找回尚未复制且已经随回退丢失的写入。支持 VM-Generation ID 的平台仍需要正常的 AD 感知备份和森林恢复计划。如果出现 Directory Service 事件 2095，应将其作为严重复制异常处理，按微软支持的恢复流程评估；普通复制状态显示成功并不足以证明所有副本均一致。

参考：[Virtualized domain controller architecture](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/virtualized-domain-controller-architecture)、[Detect and recover from USN rollback](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/detect-and-recover-from-usn-rollback)。

### 6.4 小结

本章介绍了站点拓扑（Site Topology）及其与底层网络之间的关系，包括站点、子网、站点链接、站点链接桥、连接对象、KCC 和 ISTG。随后，本章说明了 Active Directory 复制所使用的元数据与进度机制，解释 USN、DSA GUID、Invocation ID、高水位向量（HWM）和最新性向量（UTDV）如何共同跟踪更新，并介绍属性元数据、链接值复制、冲突解决、残留对象和 USN 回滚等问题。

第 14 章将在此基础上进一步介绍站点拓扑设计，以及 Active Directory 如何管理和自动生成站点内、站点间的复制连接。

---

## 第 7 章 搜索 Active Directory

Active Directory 中保存的目录数据，是生成报告和支持业务应用的重要信息来源。无论是一次性报表、周期性业务流程，还是与 AD 集成的应用，都可以通过 LDAP Search 获取所需数据。要正确完成这类工作，需要掌握 LDAP 筛选器（LDAP Filter）的语法，并理解搜索基点、搜索范围和 LDAP 控件等请求参数。

掌握筛选器语法只是第一步。管理员和应用程序开发人员还应了解如何设计高效查询、避免给域控制器带来不必要的负载，以及如何分析应用程序实际发出的查询，并通过合理的查询设计、架构和索引配置改善性能。

#### 补充原理：LDAP 查询的组成与边界

LDAP Search 不是简单的数据库全表查询。客户端需要指定基准 DN（Base DN）、搜索范围（Scope）、筛选器（Filter）和希望返回的属性，还可以请求相关控制（Controls），例如分页。目录服务根据连接的认证上下文、命名上下文、副本状态和访问控制处理请求。

以 HR OU 为例，Base 只检查 OU 自身；One Level 检查它的直接子对象；Subtree 则检查该 OU 及其后代，但跨命名上下文的实际查询还要结合服务器的引用处理方式。筛选器决定符合条件的对象，属性选择决定请求哪些字段，两者都不是授权机制。

LDAP Bind 用于建立认证状态，Search 用于读取目录条目。使用 Kerberos、NTLM 或其他适用机制认证成功，不代表任意 LDAP 查询或修改都会成功。LDAP 签名、TLS、身份验证及对象 ACL 也分别处理消息完整性、传输保护、身份和授权等不同问题。

参考：[RFC 4511](https://www.rfc-editor.org/rfc/rfc4511.html)、[RFC 4515](https://www.rfc-editor.org/rfc/rfc4515.html)。

![LDAP Search 请求的组成与处理](./image/diagrams/ldap-search-request-flow.svg)

*补充示意图：Base DN 和 Scope 确定候选范围，Filter 筛选对象，Attributes 指定返回字段，Controls 改变搜索或响应行为；目录 ACL 仍决定实际可读取的数据。*

### 7.1 目录信息树

每台域控制器都在本地的 `ntds.dit` 数据库文件中保存其承载的 Active Directory 目录分区副本。DIT 是目录信息树（Directory Information Tree）的缩写，描述的是目录对象的逻辑层次结构，而不是数据库文件本身。`ntds.dit` 使用可扩展存储引擎（Extensible Storage Engine，ESE）管理底层数据，其内部组织方式与典型的关系数据库表结构有所不同。

#### 数据库结构

从逻辑上看，AD 数据库的核心数据结构可概括为三个主要表：

- 数据表( Data Table )
- 链接表( Link Table )
- 隐藏表( Hidden Table )

此外，Windows Server 2003 及更高版本还引入了安全描述符表（Security Descriptor Table），用于实现安全描述符的单实例存储（Single Instance Store）；数据库中也包含用于对象配额等功能的其他内部结构。

##### 隐藏表

隐藏表（Hidden Table）是一个内部单行表，Active Directory 在启动和初始化过程中使用它来定位数据库中的关键配置数据。其中包括指向本 DC 的 NTDS Settings 对象等内部引用，以及其他数据库初始化所需的信息。

##### 数据表

数据表（Data Table）保存 Active Directory 数据库中的大部分目录对象数据。无论对象属于用户、组、计算机还是组织单位（Organizational Unit，OU），每个目录对象都由数据表中的一条记录表示，架构中定义的属性则对应数据库中的字段。图 7-1 展示了这一概念结构。




![The data table](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663385.webp)


图 7-1. 数据表

> **注意**：并不是每个对象都会为架构中的每个属性保存实际值。未设置的属性不会像一个完整的非空值那样占用相同的存储空间。ESE 会以适合数据库记录的方式处理缺失值和空值，因此不应将图 7-1 中的字段示意图理解为每个对象都必须存储一整行固定长度的空字段。

除了 SID、`objectGUID` 等目录对象标识符外，数据表还会为每条记录分配一个数据库内部标识符，称为*可分辨名称标记（Distinguished Name Tag，DNT）*，如图 7-1 第一列所示。创建对象时，当前数据库实例会分配一个可用的 DNT。DNT 属于本地数据库实现细节，不会随目录对象复制，因此同一对象在不同 DC 上通常具有不同的 DNT。对象删除后，该 DNT 也不会重新分配给其他对象。

> **注意**：在单个数据库实例中，DNT 的可用范围受到 32 位标识空间及 Active Directory 内部保留值的限制。DNT 值范围为 0 至 2,147,483,393（`2^31 - 255`）。该上限按单台 DC 的整个数据库累计计算，包括它承载的 Domain NC、Configuration NC、Schema NC 和应用程序目录分区中的对象，也包括本地创建和从其他 DC 复制而来的对象。这是数据库内部实现上限，不代表一个域或林在正常部署中可以达到的实际对象容量。参见 [Microsoft Learn：Active Directory Domain Services 最大限制和可伸缩性](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/active-directory-domain-services-maximum-limits)。

> **当前版本补充**：Windows Server 2012 及更高版本的 DC 在 RootDSE 中提供操作属性 `approximateHighestInternalObjectID`，用于查看当前数据库已提交的最高 DNT 近似值。它不是精确的对象总数，也不能在不检查 DC 版本的情况下假定所有旧版 DC 都支持。可通过 ADSI 读取：

> ```powershell
> $root = [ADSI]"LDAP://RootDSE"
> $root.RefreshCache("approximateHighestInternalObjectID")
> $root.approximateHighestInternalObjectID[0]
> ```

除 DNT 列之外，图 7-1 中还显示了若干引用。父 DNT（Parent DNT，PDNT）列保存父对象的 DNT，也就是指向该对象直接父记录的内部引用。对象在目录树中移动时，其 PDNT 会更新为新的父对象 DNT。命名上下文 DNT（Naming Context DNT，NCDNT）则指向该对象所属命名上下文的根对象（NC Head）的 DNT。NCDNT 也说明了命名上下文是逻辑复制分区：同一台 DC 的 `ntds.dit` 中可以同时保存 Domain NC、Configuration NC 和 Schema NC 等多个分区的副本。

图 7-1 还显示了 Ancestors（祖先）列。该列记录从目录树根部到当前对象之间的祖先对象 DNT，供目录服务在搜索和层次关系判断中使用。对象移动到新的父容器后，相关祖先信息也需要随之更新。

如前所述，属性值保存在数据表对应的字段中，图中以 A1、A2、A3 等列表示。另一个细节是，RDNType 列并不是直接保存 RDN 字符串，而是引用架构中定义该对象相对可分辨名称（Relative Distinguished Name，RDN）属性的内部标识。图 7-1 为便于阅读，省略了这一层实现细节。

##### 链接表

链接表（Link Table）用于保存链接属性（Linked Attribute）的值，组成员关系就是典型示例。链接表记录链接关系两端对象的 DNT，以及架构中用于标识正向链接属性的 `linkID`。表中还包含其他内部字段，用于跟踪链接值复制（Linked Value Replication，LVR）的元数据、回收站启用时链接值是否已停用，以及 DN-Binary 或 DN-String 属性所需的附加数据。




![The link table](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663386.webp)


图 7-2. 链接表

> **注意**：严格来说,LinkBase 列中的值并不是直接指向该属性的正向链接 ID 值。我们在图中简化了这一细节,因为它与本文的讨论无关。

图 7-3 中链接表的图示使内容解释起来更为容易。在本例中,我们可以看到所显示的行正在跟踪 Domain Admins 组中的一个成员身份。具体来说,用户 Brian Desmond(DNT 9601)是 Domain Admins(DNT 5615)的成员。LinkBase 列告诉我们,对应属性的链接 ID 为 2。




![Link table references to the data table](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663387.webp)


图 7-3. 链接表对数据表的引用

##### 安全描述符表

安全描述符表（Security Descriptor Table）用于实现安全描述符的单实例存储（Single Instance Store）。该机制从 Windows Server 2003 开始提供，目的是减少多个对象重复保存相同安全描述符所造成的数据库开销。目录服务将安全描述符内容及其校验信息存储在该表中，数据表中的对象记录则保存相应引用。这样，多个对象可以共享同一份安全描述符数据，而不必在每个对象记录中重复存储完整内容。

### 7.2 搜索数据库

客户端通常通过 LDAP 搜索操作查询 AD。LDAP 筛选器（LDAP Filter）用于描述目标对象必须满足的条件。域控制器上的查询处理器会结合搜索基点、搜索范围、筛选器和请求属性，确定需要检查哪些目录对象以及返回哪些数据。本节将介绍常见筛选器运算符及其组合方式。

你可以使用任意数量的工具来实际执行搜索。我们推荐 [AdFind](https://www.joeware.net/freetools/tools/adfind/usage.htm) 以及 Windows 附带的 LDP。我们在第 3 章中介绍了 LDP，因此这里假定你在使用 LDP 之前已花几分钟复习了第 3 章。

#### 筛选器运算符

最基本的筛选器指定一个属性及其匹配条件。例如，要查找 `department` 属性值为 `Accounting` 的对象，可以使用 `(department=Accounting)`。这里的 `department` 是属性名称，`Accounting` 是待匹配的值。除了相等运算符（`=`），表 7-1 还列出了其他常用运算符。

Active Directory 虽然支持 LDAP 的 `~=`（Approximate Match）语法，但其行为与相等匹配（Equality Match）相同，不会执行拼写容错、Soundex 或其他模糊匹配算法。不要将它当作名称相似度搜索使用。相关行为见 [Microsoft Open Specifications：Search Filters](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/0bb88bda-ed8d-4af7-9f7b-813291772990)。

表 7-1. LDAP 筛选器运算符

| 运算符 | 描述 |
| --- | --- |
| `=` | 相等匹配 |
| `~=` | 近似匹配（Approximate Match）。在 Active Directory 中，该运算符与 `=` 等价，不执行模糊或语音相似度匹配。 |
| `<=` | 小于或等于 |
| `>=` | 大于或等于 |
| `&` | 逻辑 AND，要求所有子筛选器均匹配 |
| `\|` | 逻辑 OR，要求至少一个子筛选器匹配 |
| `!` | 逻辑 NOT，对一个子筛选器取反 |

大于或等于运算符可用于比较支持排序匹配的属性值。例如，`(pwdLastSet>=1)` 可以匹配 `pwdLastSet` 大于或等于 1 的对象；它本身并不表示账户是否锁定。否定筛选器使用 `!` 包裹一个子筛选器，例如 `(!(department=Accounting))` 表示匹配 `department` 不等于 `Accounting` 的对象。

> **注意**：否定条件通常难以直接利用属性索引。如果缺少其他能够缩小候选集的条件，域控制器可能需要扫描大量记录。因此，构造筛选器时应关注完整查询的执行代价，而不能仅依据某个属性是否建立了索引来判断效率。

`*` 还可用于构造存在性筛选器（Presence Filter）。例如，`(description=*)` 匹配设置了 `description` 属性的对象；`(!(description=*))` 则匹配未设置该属性的对象。

在属性值中使用 `*` 可以构造子字符串筛选器（Substring Filter）。例如，`(givenName=a*)` 匹配 `givenName` 以字母 A 开头的对象；`(title=*vice*)` 则匹配 `title` 中包含 `vice` 的对象，例如 `Vice President`。后者属于中间匹配（Medial Search）。

LDAP 筛选器值中的特殊字符必须按照 RFC 4515 进行转义。`*`、`(`、`)`、反斜杠和 NUL 字符不能直接作为普通文本插入筛选器，应使用反斜杠加两位十六进制数编码。例如，字面量 `*` 应写为 `\2a`。如果应用程序根据用户输入动态生成筛选器，必须先转义输入值，不能直接拼接未经处理的文本。具体语法参见 [RFC 4515：LDAP String Representation of Search Filters](https://www.rfc-editor.org/rfc/rfc4515.html)。

#### 连接筛选器组件

此前的示例都只针对单个属性设置一个条件。实际查询往往需要组合多个条件，此时可以使用逻辑与（AND）和逻辑或（OR），也可以将两者嵌套使用。表 7-2 列出了相应的布尔运算符。



表 7-2. 布尔运算符

| 运算符 | 说明 |
| -------- | ----------- |
| `&`      | 布尔 AND |
| `\|`      | 布尔 OR  |

上一节的 `(department=Accounting)` 没有限定对象类，因此也可能返回联系人、组等具有该属性值的对象。若要进一步限定对象类，可以使用 `(&(objectClass=user)(department=Accounting))`。不过，`objectClass` 会反映对象的类继承关系；例如，`computer` 类继承自 `user`，因此该条件也可能匹配计算机对象，并不等同于只查找人员用户。

逻辑或运算符用于匹配多个条件中的任意一个。例如，`(|(department=Accounting)(department=Marketing))` 匹配属于会计部门或市场部门的对象。

最后，如果你想把搜索范围限定为在会计部门或市场部门工作的用户，可以同时使用 AND 和 OR 运算符。为此，你可以使用这样的筛选器：`(&(objectClass=user)(|(department=Accounting)(department=Marketing)))`。按线性顺序阅读时，这可能有点难以理解。处理复杂 LDAP 筛选器的一个技巧是将其展开为多行并缩进，类似下面这个示例：




```
(&
    (objectClass=user)
    (|
          (department=Accounting)
          (department=Marketing)
    )
)
```


这里我们构造的是同一个筛选器，但通过将每个组件放在单独一行并缩进表达式，使其可读性大大提高。如果你有一个复杂的查询，想快速将其整理成更易读的格式，可以使用 AdFind。要格式化前面的查询，可以运行以下命令：




```
adfind -filterbreakdown "(&(objectClass=user)(|(department=Accounting)(department=Marketing)))"
```


再举一个示例，展示将 AND 和 OR 运算符与 NOT 运算符叠加使用的另一种复杂查询，请看下面这个例子：




```
(|
    (&
          (objectClass=user)
          (|
               (department=Sales)
               (department=Marketing)
          )
          (!
               (employeeType=Contractor)
          )
    )
    (&
          (objectClass=contact)
          (|
               (company=Coho Vines)
               (company=Tailspin Toys)
          )
    )
)
```

在此查询中，我们要求 Active Directory 返回满足以下条件的对象：

- 位于 Sales 或 Marketing 部门且 `employeeType` 不为 Contractor 的用户类对象。
- 来自 Coho Vines 或 Tailspin Toys 公司的联系人对象。

供参考，此查询写成一行时如下：`(|(&(objectClass=user)(|(department=Sales)(department=Marketing))(!(employeeType=Contractor))(&(objectClass=contact)(|(company=Coho Vines)(company=Tailspin Toys))))`。

#### 搜索基点与搜索范围

LDAP Search 除了筛选器，还必须指定搜索基点（Search Base）和搜索范围（Search Scope）。搜索基点确定从目录树中的哪个对象开始搜索；搜索范围则决定要检查该对象本身、其直接子对象，还是整个后代层次。LDAP 定义了三种范围：基级（Base）、单层级（One Level）和子树级（Subtree），如图 7-4 所示。许多查询工具默认使用子树搜索，但具体默认值取决于工具和调用方式。




![Search bases](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663388.webp)


图 7-4. 搜索基点

基级搜索（Base）只检查搜索基点自身；单层级搜索（One Level）只检查该基点的直接子对象，不包括基点自身，也不会继续进入更深层容器；子树搜索（Subtree）则检查基点自身及其所有后代对象。搜索范围决定哪些对象有资格参与筛选，最终是否返回某个对象，还取决于筛选器、访问权限和目录服务的处理结果。

回顾图 7-1 可以看到，PDNT（父对象的 DNT）和 Ancestors（祖先对象）列为这类层次结构查询提供了依据，使 AD 能够根据对象的父子关系和祖先关系缩小搜索范围。

要用 AdFind 指定搜索基点,请使用 *-b* 参数。如果你想对 People OU 中的用户执行子树搜索(默认方式),可以使用以下语法:




```
adfind -f "(objectClass=user)" -b "OU=People,DC=cohovines,DC=com"
```


如果你只想对 USA OU 根部的用户执行单层级搜索,可以使用类似下面这样的语法(全部写在一行):




```
adfind -f "(objectClass=user)" -b "OU=USA,OU=People,DC=cohovines,DC=com" -s onelevel
```

#### 选择返回属性

LDAP SearchRequest 中的属性列表（Attribute Selection）决定服务器尝试返回哪些属性。它与筛选器承担不同职责：筛选器决定哪些对象符合条件，属性列表决定对符合条件的对象请求哪些字段。即使对象通过筛选器匹配，服务器仍会依据目录对象及属性级访问控制决定哪些属性值可以返回。

属性列表支持几种特殊选择符：

| 选择符 | 含义 |
| --- | --- |
| `*` | 请求所有用户属性（User Attributes），不包含仅供服务器内部或协议使用的操作属性 |
| `+` | 请求所有操作属性（Operational Attributes）；该选择符由 RFC 3673 定义，具体返回内容仍取决于服务器支持和调用者权限 |
| `1.1` | 不请求任何属性，只返回匹配对象的 DN 等协议要求的信息 |

`*` 与 `+` 可以组合使用，以同时请求用户属性和操作属性；`1.1` 则用于明确表示不需要返回属性值。它们是属性选择列表中的特殊描述符，不是 LDAP Filter，也不是 LDAP Control。

有些属性需要额外指定请求方式。例如，读取 `ntSecurityDescriptor` 时，可以使用 `LDAP_SERVER_SD_FLAGS_OID` 控件选择 Owner、Group、DACL 或 SACL 等组成部分。该控件只指定要读取的安全描述符部分，不会绕过目录 ACL 或 SACL 读取权限。

多值属性还可能受到单次响应大小限制。此时，服务器可以返回类似 `member;range=0-1499` 的属性描述，客户端再从下一段范围继续读取。客户端应检查服务器实际返回的属性描述和结束索引，不能假定所有 DC、所有属性都使用相同的固定范围。范围检索使用的是属性选项，而不是普通的 LDAP 搜索控件；相关支持由 RootDSE 中的 `LDAP_SERVER_RANGE_OPTION_OID` 能力标识。

参考：[RFC 3673：扩展 LDAP 搜索请求以支持操作属性](https://www.rfc-editor.org/rfc/rfc3673.html)、[RFC 4511：LDAP SearchRequest](https://www.rfc-editor.org/rfc/rfc4511.html)。

#### 使用 LDAP 控件修改行为

除了筛选器、搜索基点和范围，LDAP 请求还可以携带 LDAP 控件（LDAP Control），用于请求服务器采用特定的操作或返回结果方式。控件通常由唯一的 OID 标识，并可附带相应参数。常见用途包括分页返回、服务器端排序和增量同步等。

有些查询工具会自动附加控件，因此使用者未必能直接察觉。例如，AdFind 通常会为搜索添加分页控件。下面列出 AD 支持的部分搜索相关控件，并说明其中一些控件在 AdFind 中的用法。需要注意，RootDSE 的 `supportedControl` 属性除了列出可附加到请求的扩展控件，也可能包含用于声明服务器支持某项能力的 OID；例如，范围检索 OID 并不是一个需要直接附加的请求控件。

- **`LDAP_PAGED_RESULT_OID_STRING` (1.2.840.113556.1.4.319)**

  分页控件允许客户端分多次获取大型结果集，而不是要求域控制器一次返回所有匹配对象。分页请求与服务器返回的 Cookie 配合使用，直至结果全部取回。

- **`LDAP_SERVER_DIRSYNC_OID` (1.2.840.113556.1.4.841)**

  DirSync 是一种用于增量同步的 LDAP 控件，允许客户端查询某个命名上下文副本中自上次查询以来发生变化的对象。服务器通过不透明 Cookie 记录同步位置，客户端应保存并在下一次请求中回传该 Cookie。DirSync 用于监视整个 NC 副本，不能将搜索范围限定为 NC 内的任意子树；请求必须以 NC 根为基点，且服务器按子树范围处理。如果请求指定了其他搜索范围，DC 会按子树范围处理。普通 DirSync 返回所请求属性中发生变化的属性值；Windows Server 2012 及更高版本还支持 `LDAP_SERVER_DIRSYNC_EX_OID`（`1.2.840.113556.1.4.2090`）。该扩展允许客户端在请求属性名后添加 `;dirSyncAlwaysReturn`，使对象因其他请求属性发生变化而入选时，也一并返回指定的未更改属性。它并不会无条件返回对象的所有属性。Microsoft Forefront Identity Manager（FIM）等同步应用会使用 DirSync 跟踪目录变化。参见 [Microsoft Learn：LDAP_SERVER_DIRSYNC_OID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/2213a7f2-0a36-483c-b2a4-8574d53aa1e3) 和 [LDAP_SERVER_DIRSYNC_EX_OID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/a568cbbe-5082-45ca-9427-0a6793646b89)。

- **`LDAP_SERVER_DOMAIN_SCOPE_OID` (1.2.840.113556.1.4.1339)**

  `LDAP_SERVER_DOMAIN_SCOPE_OID` 用于要求 DC 在响应搜索请求时不生成 LDAP Referral，并将本次搜索限制在单个命名上下文（Naming Context，NC）内。它适用于应用程序希望自行处理跨域查询、不希望服务器返回续接引用的场景。该控件本身并不等同于将搜索基点或搜索范围改成某个单独的目录分区。参见 [Microsoft Learn：LDAP_SERVER_DOMAIN_SCOPE_OID](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/ldap/ldap-server-domain-scope-oid)。

- **`LDAP_SERVER_EXTENDED_DN_OID` (1.2.840.113556.1.4.529)**

  启用此控件后，Active Directory 会以扩展 DN 格式返回对象的可分辨名称，并在 DN 前附加该对象的 `objectGUID` 和 `objectSid` 信息。客户端可以据此在处理查询结果时获得更稳定的对象标识。有关格式和用法，请参阅[相关文档](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/57056773-932c-4e55-9491-e13f49ba580c)。

- **`LDAP_SERVER_GET_STATS_OID` (1.2.840.113556.1.4.970)**

  该控件要求 Active Directory 返回本次搜索的执行统计信息，例如使用的索引、访问的记录数和相关 I/O 指标。本章后面的“优化搜索”一节将进一步介绍如何使用这些数据分析查询性能。

- **`LDAP_SERVER_NOTIFICATION_OID` (1.2.840.113556.1.4.528)**

  此控件用于注册异步目录更改通知。请求提交后，DC 保持 LDAP 请求处于活动状态；搜索范围内的对象发生修改时，服务器向客户端发送该对象的 SearchEntry 响应。请求筛选器必须为 `(objectClass=*)`，响应属性列表沿用原请求指定的属性。Base、One Level 和 Subtree 三种搜索范围均可使用该控件；Windows 2000 DC 的 Subtree 请求必须以 NC 根为基点，Windows Server 2003 及更高版本取消了这一限制。客户端结束通知时，发送 LDAP Abandon 终止请求。

Notification 控件依赖当前 LDAP 连接传递实时变更，不保存持久化变更日志，也不提供断线续传 Cookie。连接中断期间发生的更改不会由该控件补发。需要跨连接追踪目录变更时，使用带 Cookie 的 DirSync。参见 [Microsoft Learn：LDAP_SERVER_NOTIFICATION_OID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f14f3610-ee22-4d07-8a24-1bf1466cba5f)。

- **`LDAP_SERVER_RANGE_OPTION_OID` (1.2.840.113556.1.4.802)**

  `LDAP_SERVER_RANGE_OPTION_OID`（`1.2.840.113556.1.4.802`）与前面列出的控件不同：它本身并不是一个可附加到 LDAP 请求的扩展控件。该 OID 出现在 DC 的 RootDSE `supportedControl` 属性中，表示服务器支持对多值属性进行范围检索（Range Retrieval）。当多值属性的值数量超过单次响应限制时，客户端可以通过 `member;range=0-1499` 这类属性描述分批读取后续值。另一个真正的扩展控件 `LDAP_SERVER_RANGE_RETRIEVAL_NOERR_OID`（`1.2.840.113556.1.4.1948`）用于调整范围检索的边界行为：当请求的起始索引超出实际值数量时，服务器不返回相应错误。参见 [Microsoft Learn：LDAP_SERVER_RANGE_OPTION_OID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/83fa0a7f-e3cb-48d9-be74-43c95f96ad45)。

- **`LDAP_SERVER_SD_FLAGS_OID` (1.2.840.113556.1.4.801)**

  此控件用于指定从 `ntSecurityDescriptor`（安全描述符）中读取哪些组成部分，例如所有者（Owner）、主组（Primary Group）、DACL 和 SACL。控件只决定请求哪些部分，并不会绕过访问控制；调用者是否有权读取相应部分，仍取决于目录服务的权限检查。

- **`LDAP_SERVER_SEARCH_OPTIONS_OID` (1.2.840.113556.1.4.1340)**

  此控件提供的一个重要功能标志称为*虚拟根（Phantom Root）*。启用后，DC 会在搜索基点之下，对自己承载的多个命名上下文副本执行搜索；即使搜索基点本身不是该 DC 上某个 NC 的根，也可以跨越其下属的 NC 副本。应用程序分区只有在其 DN 位于搜索基点之下、且当前 DC 承载该分区副本时，才会参与搜索。

Phantom Root 不等同于林范围的全局编录搜索，也不会自动联系其他 DC。若要跨域查找，通常应连接到 GC，并注意 GC 对其他域只保存部分属性集（PAS）。对于具有不连续 DNS 命名空间的多域林，应根据实际 NC 命名空间和 DC 承载的副本选择搜索基点。AdFind 可通过 `-pr` 开关启用 Phantom Root。该控件的协议行为见 [MS-ADTS：LDAP Extended Controls](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/3c5e87db-4728-4f29-b164-01dd7d7391ea)。

- **`LDAP_SERVER_SHOW_DELETED_OID` (1.2.840.113556.1.4.417)**

此控件要求 DC 在搜索结果中包含已删除对象和墓碑，不包含已回收对象。要同时返回已回收对象，加入 `LDAP_SERVER_SHOW_RECYCLED_OID`（`1.2.840.113556.1.4.2064`）。`LDAP_SERVER_SHOW_DEACTIVATED_LINK_OID`（`1.2.840.113556.1.4.2065`）使已停用的链接值（例如指向已删除对象的成员关系）参与筛选和返回；读取已删除对象自身保存的链接值时，还需使用 Show Deleted 或 Show Recycled 控件。三个控件分别控制已删除对象/墓碑、已回收对象和已停用链接值。在 AdFind 中，`-showdel` 包含已删除对象和墓碑，`-showrecycled` 包含已回收对象，`-showdelobjlinks` 包含已停用的链接值。参见 [Show Deleted](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/4b8f2a0e-9ea6-4be3-b639-4b019948c568)、[Show Recycled](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b96e43b0-2783-4597-b7a0-f3f3f458cbf6) 和 [Show Deactivated Link](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/059e33fc-c7af-451e-92a9-fcb33d828f0f)。

- **`LDAP_SERVER_SORT_OID` (1.2.840.113556.1.4.473)**

  此控件要求服务器在返回结果前，按指定属性对结果集排序。AdFind 可以使用 `-sort` 和 `-rsort`（反向排序）参数请求服务器端排序。[相关文档](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6b7b93f1-7c1a-45c2-9544-c067b94bba20)还介绍了语言相关的排序规则，以及日语域控制器上的语音排序行为。**注意：**如果排序属性未建立索引，服务器端排序可能需要在 AD 数据库中创建临时结果表。临时表受到查询策略限制，因此对大型结果集按未索引属性排序，可能因临时表容量不足而失败。

- **`LDAP_CONTROL_VLVREQUEST` (2.16.840.1.113730.3.4.9)**

  虚拟列表视图（Virtual List View，VLV）适用于大型有序结果集的窗口化浏览。客户端可以请求排序结果中的某一位置附近的一段记录，而不必一次性接收整个结果集。**VLV 必须与服务器端排序控件 `LDAP_SERVER_SORT_OID` 一起使用**；如果请求中缺少排序控件，DC 会在 VLV 响应中返回 `sortControlMissing`。VLV 请求还可以使用偏移量或排序键值定位目标记录；返回的 `contextID` 是不透明状态，只能用于同一 DC 上、同一 LDAP 连接中的同一结果列表，不能当作可跨服务器或断线续传的通用 Cookie。某些版本的 Microsoft Exchange 曾使用 VLV 为邮件客户端提供通讯簿浏览功能。参见 [MS-ADTS：LDAP_CONTROL_VLVREQUEST 和 LDAP_CONTROL_VLVRESPONSE](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/2667823e-dfd3-422b-b055-40e5b8779b0b)。

- **`LDAP_SERVER_ASQ_OID` (1.2.840.113556.1.4.1504)**

  属性范围查询（Attribute Scoped Query，ASQ）适用于沿着某个对象的链接属性值继续查询。ASQ 请求以源对象 DN 为搜索基点，并且**必须使用 Base 搜索范围**；指定的链接属性用于定位关联对象，筛选器则进一步限制要返回的关联对象。例如，要返回名为 `All Users` 的组中符合条件的用户对象，可以将该组 DN 作为搜索基点，并指定 `member` 属性作为 ASQ 属性。AdFind 示例：

```shell
adfind -asq member -b "cn=All Users,ou=Groups,dc=cohovines,dc=com" -f "(&(objectCategory=person)(objectClass=user))"
```

ASQ 的协议约束和响应状态见 [MS-ADTS：LDAP_SERVER_ASQ_OID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/77d880bf-aadd-4f6f-bb78-076af8e22cd8)。

对于前文没有通过 AdFind 演示的 LDAP 控件，可以使用 LDP 测试其中许多功能。通常依次选择“Browse”→“Search”，再单击“Options”，并在对话框中打开“Controls”页面，如图 7-5 所示。配置所需控件后，单击“Check In”将其加入当前搜索请求。虚拟列表视图（Virtual List View，VLV）搜索则可通过“Browse”→“Virtual List View”下的专用选项执行。




![LDP Controls dialog](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663389.webp)


图 7-5. LDP"控件"对话框

### 7.3 属性数据类型

有些属性的数据类型比普通字符串更复杂。例如，`pwdLastSet` 使用 64 位整数表示 Windows FILETIME，`userAccountControl` 则通过位掩码在一个整数中保存多个账户标志。查询这些属性时，必须理解其底层语法和编码方式，不能直接套用字符串比较的思路。



#### 日期和时间

查找在指定时间之前创建的对象，或根据账户的密码时间属性进行查询时，必须先了解 AD 使用哪种时间格式。常见的两类表示方式是 64 位 Windows `FILETIME` 和通用时间（Generalized Time）。

`FILETIME` 是一个 64 位整数，表示自 1601 年 1 月 1 日 UTC 起经过的 100 纳秒间隔数。Generalized Time 则使用类似 `YYYYMMDDHHMMSS.0Z` 的字符串，依次表示四位年份、月份、日期、小时、分钟和秒，并可包含秒的小数部分。`Z` 表示 UTC（Zulu Time）；格式也允许使用明确的时区偏移。Active Directory 中的时间值应按其语法和时区信息解释，不能将 UTC 时间直接当作本地时间。

为筛选条件编码时间值时，可以采用几种方式。对于 `pwdLastSet` 这类以 `FILETIME` 格式存储的属性，您可以请 AdFind 替您完成转换。例如，若要检索所有密码最后更改时间早于 2012 年 10 月 1 日的计算机，可以使用以下 AdFind 命令：




```
adfind -f "(&(objectClass=computer)(pwdLastSet<={{UTC:2012/10/01-12:00:00}}))" -binenc
```


如果使用 AdFind 以外的工具执行搜索，就需要自行将日期转换为 FILETIME 整数。不要使用依赖系统区域设置的 `DateTime.Parse("10/01/2012")`，因为不同区域设置可能将日期解释为不同的月份和日期。可以使用明确指定 UTC 的 PowerShell 表达式：

```powershell
$cutoff = [datetime]::ParseExact(
    '2012-10-01 12:00:00',
    'yyyy-MM-dd HH:mm:ss',
    [Globalization.CultureInfo]::InvariantCulture
)
$cutoff = [datetime]::SpecifyKind($cutoff, [DateTimeKind]::Utc)
$cutoff.ToFileTimeUtc()
```

本例得到 `129935664000000000`。由于这里使用的是 `UTC` 转换，结果不受执行命令的计算机时区影响。若改用 AdFind 的 `LOCAL` 转换标记，得到的 FILETIME 会随本地时区变化。随后可以按如下方式构造筛选条件：




```
(&(objectClass=computer)(pwdLastSet<=129935664000000000))
```


对于 `whenCreated` 和 `whenChanged` 等采用 Generalized Time 语法的属性，应按照前面介绍的四位年份时间格式构造筛选条件。

返回结果时，所用的格式将与活动目录要求提供值的格式相同。使用 AdFind 时，可以用 *-tdcs* 参数解码 `FILETIME` 字段（例如 `pwdLastSet`），用 *-tdcgts* 参数解码通用时间字段（例如 `whenChanged` 和 `whenCreated`）。默认输出会采用本地时间；若要统一显示为 UTC，可同时使用 `-utc` 参数。

要将 FILETIME 转换回可读时间，可以使用 PowerShell：

```powershell
[datetime]::FromFileTimeUtc(129935664000000000)
```

使用 `FromFileTimeUtc()` 可以明确按 UTC 解释结果，避免将其转换为当前计算机的本地时区。

#### 位掩码( Bit Mask )

在 LDAP 筛选器中使用位掩码的常见场景，是查找已启用或已禁用的用户账户。`userAccountControl` 属性中的 `ACCOUNTDISABLE` 标志值为 `0x0002`，即十进制 `2`。Active Directory 支持两种特殊匹配规则（Special Matching Rule），用于对位掩码执行按位 AND 和按位 OR 检查：`1.2.840.113556.1.4.803` 表示按位 AND，`1.2.840.113556.1.4.804` 表示按位 OR。

例如，要查找已禁用的用户，请使用以下筛选器：




```
(&
    (objectCategory=person)
    (objectClass=user)
    (userAccountControl:1.2.840.113556.1.4.803:=2)
)
```


相反，要查找已启用的用户，需要使用 NOT 运算符：




```
(&
    (objectCategory=person)
    (objectClass=user)
    (!
          (userAccountControl:1.2.840.113556.1.4.803:=2)
    )
)
```




> **注意**：若要检查某个掩码中是否设置了任意一个指定标志位，可以使用按位 OR 匹配规则 OID `1.2.840.113556.1.4.804`。它与按位 AND 匹配规则的区别在于：AND 要求掩码中的所有指定位都已设置，OR 则只要求至少有一位已设置。

如果使用 AdFind，可以通过 *-bit* 参数大幅简化这些搜索。更具体地说，可以执行以下命令查找所有已禁用的用户：




```
adfind -f "(&(objectCategory=person)(objectClass=user)(userAccountControl:AND:=2))" -bit
```




#### 链内匹配规则( In-Chain Matching Rule )

最后值得一提的一个 LDAP 筛选器技巧是*链内匹配规则*。此修饰符可要求 Active Directory 沿组的成员身份链向前或向后遍历，以确定用户所属的所有组，或判断用户是否间接属于某个组（例如，通过组嵌套( Group Nesting )）。

链内匹配规则（In-Chain Matching Rule）的语法与前面介绍的扩展匹配规则类似。它可以沿链接属性递归遍历对象关系。例如，要判断某个用户是否直接或间接属于 `Important People` 组，可以针对用户对象的 `memberOf` 属性执行基级搜索（Base Search）。AdFind 示例：




```
adfind -s base -b "cn=Brian,OU=People,DC=cohovines,DC=com" -f "(memberOf:1.2.840.113556.1.4.1941:=(cn=Important People,OU=Groups,DC=cohovines,DC=com))"
```


也可以执行实际上相反的操作，使用类似搜索返回用户 *Brian* 直接或间接所属的所有组：




```
adfind -f "(member:1.2.840.113556.1.4.1941:=(cn=Brian,OU=People,DC=cohovines,DC=com))"
```


AdFind 中的 `INCHAIN` 是该匹配规则的快捷写法；对应的 LDAP 匹配规则 OID 为 `1.2.840.113556.1.4.1941`。该规则只适用于支持链接语义的 DN 属性，不能用于任意字符串属性。

> **主要组（Primary Group）的限制：** Active Directory 使用 `primaryGroupID` 保存用户的主要组 RID，而不是通过 `member`/`memberOf` 链接属性表示。因此，基于组的 `member` 属性执行 ASQ 查询，或使用链内匹配规则遍历 `member`/`memberOf`，都不会自动包含仅通过 `primaryGroupID` 建立的主要组关系。若需要完整计算用户的组成员关系，必须另外读取 `primaryGroupID`，并与目标组 SID 的 RID 部分进行比较。

### 7.4 优化搜索

前面介绍了 LDAP 查询的多种构造方法，接下来需要考虑查询性能。即使查询返回了正确结果，如果它让域控制器承受过重负载，也不是理想的实现。实际环境中，低效的应用程序查询可能消耗大量 CPU 资源，严重时甚至会影响其他目录服务请求。

#### 高效搜索

高效查询的关键在于域控制器能否利用合适的索引快速缩小候选对象范围。索引是数据库层面的辅助结构，可以减少逐条检查目录记录的工作量。如果筛选器没有可用索引，或索引无法有效缩小候选范围，服务器就可能需要检查大量记录才能得到结果。

在第 5 章中，我们详细讨论了如何为属性( Attribute )编制索引，以及可用的不同索引类型。为简便起见，我们在表 7-3中复现了第 5 章中某个表的一部分，其中详细说明了可添加到属性的不同索引类型。

表 7-3. searchFlags 位

| 位编号 | 值       | 描述                                                  |
| ---------- | ----------- | ------------------------------------------------------------ |
| 1          | 1 (0x0001)  | 为该属性创建索引。所有其他基于索引的标志也需要启用此标志。将链接属性( Linked Attribute )标记为要编制索引不会产生任何效果。 |
| 2          | 2 (0x0002)  | 在每个容器( Container )中为该属性创建索引。这仅对单级 LDAP 查询有用。 |
| 6          | 32 (0x0020) | 创建元组索引( Tuple Index )。元组索引对中间搜索( Medial Search )有用。中间搜索的通配符位于搜索字符串的开头或中间。例如，中间搜索 (`drink=*coke*`) 将匹配属性值中任意位置包含 `coke` 的条目，例如 `Cherry Coke` 和 `Diet Coke`。 |
| 7          | 64 (0x0040) | 创建子树索引( Subtree Index )。此索引旨在提高虚拟列表视图( Virtual List View ,VLV )查询的性能。 |

一般来说，最常添加的索引类型是表 7-3 中列出的第一种标准索引。如果要执行中间搜索，应考虑添加元组索引(第 6 位)。诸如 `(title=*vice*)` 的中间搜索会查找职务名称中包含 *vice* 一词的任何对象(例如副总裁)。

若要查看域控制器处理 LDAP 搜索时使用的统计信息，可以使用 `LDAP_SERVER_GET_STATS_OID` 控件。AdFind 提供了 `-stats+` 开关来请求这些数据。是否能够获得完整统计信息，取决于目标 DC 的版本、请求方式和调用账户的权限；在生产环境中，应使用具备相应管理权限的账户进行测试。

> **注意**：如果当前账户没有足够权限，服务器可能拒绝返回统计信息。使用提升权限的命令提示符并不等于自动获得域权限；实际权限仍由用于 LDAP 绑定的账户决定。

`stats` 控件会返回多个数据点，包括查询使用的索引、检查过的记录数、返回的结果数，以及数据库页访问和处理时间等信息。下面是一个搜索运行 Windows XP 的计算机对象时得到的示例输出：




```
Statistics
=================================
Elapsed Time: 156 (ms)
Returned 1267 entries of 3630 visited - (34.90%)

Used Filter:
 ( & (objectClass=computer) (operatingSystem=*XP*) )

Used Indices:
 idx_objectClass:3798:N

Pages Referenced          : 83092
Pages Read From Disk      : 1
Pages Pre-read From Disk  : 0
Pages Dirtied             : 0
Pages Re-Dirtied          : 21
Log Records Generated     : 0
Log Record Bytes Generated: 0


Analysis
---------------------------------
Hit Rate of 34.90% is Ok

Indices used:

Index Name  : idx_objectClass
Record Count: 3798  (estimate)
Index Type  : Normal Attribute Index


Filter Breakdown:

(
 (&
   (objectClass=computer)
   (operatingSystem=*XP*)
 )
)
```


从这个列表中，我们可以了解到关于所提交搜索查询的很多信息：

- **Elapsed Time**

  域控制器处理搜索花了多长时间？

- **Returned X entries of Y visited**

  该字段表示服务器检查了多少条候选记录，以及其中有多少条最终符合筛选器。AdFind 输出的 Hit Rate 是返回记录数与检查记录数之间的比例。它可以帮助判断筛选条件是否有效缩小结果集，但不能单独视为索引覆盖率或数据库缓存命中率；应结合 `Used Indices` 和实际耗时一起分析。

- **Used Indices**

  该字段列出查询实际使用的属性索引。本例中，DC 使用 `objectClass` 索引定位计算机对象；随后还需要检查这些候选对象的 `operatingSystem` 属性，以判断是否匹配筛选条件。由于 `(operatingSystem=*XP*)` 使用了前导通配符，普通属性索引通常无法直接定位所有匹配值。

- **Pages Referenced 等指标**

  这些字段用于观察查询访问了多少数据库页，以及其中有多少页需要从磁盘读取。传统 AD DS 数据库在 Windows Server 2022 及更早版本中通常使用 8 KB 页；Windows Server 2025 的新安装则支持默认使用 32 KB 页格式。 参见 [Microsoft Learn：Database 32k pages for Active Directory](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/32k-pages-optional-feature)。因此，不应将数据库页固定理解为 4 KB。`Pages Read From Disk` 越低，通常表示所需数据越多地已存在于 ESE 缓存中。本例中该值为 1，说明绝大多数被访问的数据页已在内存中。

这个示例说明了 `stats` 控件在查询调优中的价值。索引信息可以帮助判断服务器如何缩小候选范围；访问记录数与返回记录数的比例，则能显示筛选器对候选集的进一步筛选效果。数据库页访问和磁盘读取统计信息有助于分析缓存及存储 I/O 对性能的影响。不过，这些指标必须结合查询耗时、目录规模、硬件配置和其他 DC 负载综合判断，不能仅凭单个百分比评价查询是否高效。

本例中的域规模较小，只有几千台计算机。在更大的目录中，候选对象数量可能显著增加。由于筛选器对 `operatingSystem` 使用中间匹配，可以评估是否为该属性建立元组索引；但元组索引会增加数据库空间和写入维护成本，应先确认此类查询确实是性能瓶颈，再决定是否启用。

建议您花几分钟时间,在启用 `stats` 控件的情况下运行本章中的示例查询。观察查询结果,并思考查询的各个组成部分可能如何影响了活动目录( Active Directory )的处理选择。在思考这一问题时,请回顾本章前面关于活动目录数据库结构的讨论。

#### objectClass 与 objectCategory 的对比

关于 `objectClass` 和 `objectCategory` 的性能差异，存在一个源自早期 Active Directory 版本的历史背景。`objectClass` 是多值属性，早期版本默认没有为其建立常规索引；与此同时，Active Directory 使用单值且已建立索引的 `objectCategory` 属性，帮助查询更快地限定对象类别。早期设计者曾担心多值属性索引的性能成本，但这并不意味着多值属性在技术上无法建立索引。Windows Server 2008 及更高版本的 DC 对 `objectClass` 采用了特殊的索引处理方式。

因此，过去常见的建议是，在筛选器中同时使用 `objectClass` 和 `objectCategory`，以兼顾对象类别的精确性与索引效率。对于包含 Windows 2000、Windows Server 2003 等旧版 DC 的混合环境，这一做法仍有助于保持查询性能的一致性。如果林中的 DC 均运行 Windows Server 2008 或更高版本，且已确认 `objectClass` 在这些 DC 上采用相应的索引行为，则可以根据查询目的单独使用 `objectClass`。不过，`objectCategory` 仍是一个有用的单值分类属性；选择哪种写法，应同时考虑对象继承语义、筛选精度和目标环境中的 DC 版本。

### 7.5 小结

本章介绍了如何使用 LDAP 从 Active Directory 检索目录数据。我们首先了解了 `ntds.dit` 的内部数据组织方式，以便理解目录服务如何定位对象和属性；随后介绍了 LDAP 筛选器、搜索基点、搜索范围及常见 LDAP 控件，并说明了 FILETIME、Generalized Time、位掩码和链内匹配规则等特殊数据类型与查询方式。最后，本章讨论了索引、查询统计信息和对象类别筛选等性能问题。无论是生成目录报告，还是开发与 AD 集成的应用程序，这些知识都能帮助管理员构造更准确、更高效的 LDAP 查询。
