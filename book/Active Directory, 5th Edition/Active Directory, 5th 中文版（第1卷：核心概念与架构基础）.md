---
summary: Active Directory（第5版·第1卷），系统阐述Active Directory基础概念、对象存储机制、系统管理工具、命名上下文与应用程序分区、Schema架构体系、站点拓扑与复制原理，以及目录高级搜索技术。
---



## 第 1 章 简要介绍

### 1.1. Microsoft NOS 的演进

*网络操作系统*（Network Operating System，NOS）是指一种网络化的运行环境：用户、组和计算机账户等资源集中存储在由管理员管理、供终端用户访问的中央存储库中。典型的 NOS 环境由一台或多台服务器组成，负责提供身份验证、授权和账户管理等服务；终端用户通过这些服务访问网络资源。

Microsoft 的首个集成式 NOS 环境于 1990 年随 Windows NT 3.0 发布，其中融合了 LAN Manager 协议和 OS/2 操作系统的多项特性。此后，NT NOS 在接下来的八年中逐步演进，直到 Active Directory 于 1997 年首次以 Beta 版形式发布。

Windows NT 引入了“域（domain）”这一概念，用于按照管理边界和安全边界对资源进行分组。NT 域采用扁平结构，对象数量上限约为 40,000 个，包括用户、组和计算机。对于大型组织，这一限制会迫使管理员在域结构设计中划分出一些人为边界。域的范围也常受到地理位置限制：域控制器（Domain Controller，DC）负责向终端用户提供 NOS 服务，而域控制器之间的数据复制在高延迟或低带宽链路上表现不佳。NT NOS 还存在一个重要问题：域级别的管理委派通常是“全有或全无”的，难以精细地分配管理权限。

Microsoft 清楚地认识到这些局限，也意识到必须重新设计 NOS 模型，使其具备更好的可扩展性和灵活性。因此，Microsoft 开始关注基于 LDAP 的目录服务，并将其视为解决这些问题的一种可能方案。

#### 目录服务简史

从广义上说，目录服务（Directory Service）是供多个应用程序或用户共同使用的信息存储库，其中可以保存网络、应用程序或 NOS 相关信息。按这一宽泛定义，Windows NT NOS 也属于目录服务。目录服务的形式并不局限于传统目录服务器：互联网黄页、电子邮件系统，甚至域名系统（Domain Name System，DNS）都具有目录服务的某些特征。不过，X.500 和轻型目录访问协议（Lightweight Directory Access Protocol，LDAP）为目录服务的实现和访问提供了标准。

1988 年，国际电信联盟（International Telecommunication Union，ITU）与国际标准化组织（International Organization for Standardization，ISO）联合制定了一系列目录服务标准，后来统称为 X.500。X.500 为目录结构设计提供了良好的模型，也支持许多高级操作和安全功能；但客户端要完整实现并使用这些功能并不容易。其中一个原因是，X.500 建立在开放系统互连（Open Systems Interconnection，OSI）协议栈之上，而不是当时已成为互联网主流的 TCP/IP。X.500 的目录访问协议（Directory Access Protocol，DAP）也相当复杂，包含许多大多数客户端并不需要的功能，因此难以得到广泛采用。为降低客户端实现和使用目录服务的门槛，密歇根大学牵头的团队开始开发一种面向 X.500 的轻量级访问协议。

轻型目录访问协议（Lightweight Directory Access Protocol，LDAP）的第一个版本于 1993 年以 RFC 1487 的形式发布。由于当时的 LDAP 尚未提供 X.500 的许多功能，因此最初并未广泛普及。1995 年发布的 RFC 1777 定义了 LDAPv2，此后 LDAP 才逐渐得到广泛采用。在 LDAPv2 之前，LDAP 主要作为访问 X.500 目录服务器的网关协议：客户端向 LDAP 网关发送请求，由网关将请求转换为 X.500 服务器能够处理的形式，再转发给服务器。密歇根大学团队认为，如果 LDAP 本身能够提供大多数客户端实际需要的功能，就可以省去这一中间网关，直接开发支持 LDAP 的目录服务器。这样的服务器仍可沿用 X.500 的许多概念（包括其数据模型），同时避免实现大量客户端并不需要的复杂功能。1995 年末，密歇根大学团队发布了第一个 LDAP 目录服务器，为后来的许多目录服务器奠定了基础。

1997 年发布的 RFC 2251 定义了 LDAPv3，并引入了多项新功能，使 LDAP 更加健壮、可扩展，也更适合不同厂商实现。此后，Netscape、Sun、Novell、IBM、OpenLDAP 基金会和 Microsoft 等组织陆续开发了基于 LDAP 的目录服务器。随后发布的 RFC 3377 汇总了当时 LDAPv3 的主要规范。有关 Microsoft LDAPv3 实现及其符合性白皮书的信息，可参阅[Microsoft 的相关白皮书](http://bit.ly/11k4B38)。

### 1.2. 总结

至此，我们已经回顾了 Active Directory 的发展背景。接下来的章节将进一步介绍其目录结构、核心组件、管理方式和设计原则，帮助读者掌握支持和规划 Active Directory 环境所需的基础知识。

---

## 第 2 章 Active Directory 基础

### 2.1. 对象的存储与标识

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

### 2.2. Active Directory 的基本组成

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
> RID 池的大小可以通过在 RID 主机 FSMO 角色持有者上设置注册表项 `HKLM\SYSTEM\CurrentControlSet\``Services\NTDS\RID` 中的 `RID Block Size` 值来配置。可能需要使用此注册表设置的常见场景是:您的环境为分布式环境,域控制器与 RID 主机之间可能出现长时间的连接问题。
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

如果原角色持有者无法恢复或正常转移角色，可以在确认有必要的情况下夺取（Seize）FSMO 角色。夺取前应考虑原 DC 的故障状态与恢复方案，避免两个服务器同时按照旧的角色归属执行单主机操作。对于永久故障并被移除的 DC，应进行元数据清理，并在需要时重新部署，而不是直接将其恢复为原有状态。有关角色夺取的详细过程，请参阅第 18 章。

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

功能级别可以通过“Active Directory 域和信任关系”管理单元进行设置。对于 Windows Server 2003 和 Windows Server 2008 域功能级别（Domain Functional Level，DFL），一旦将级别提升到更高状态，就无法回退。Windows Server 2008 R2 引入了可独立于功能级别启用的可选功能，从而在特定条件下支持回退功能级别。

表 2-3和表 2-4列出了各种域功能级别和林功能级别( Forest Functional Level ,FFL)支持的操作系统。



表 2-3. 域功能级别

| 功能级别                    | 功能级别编号            | 支持的域控制器操作系统                                       |
| --------------------------- | ----------------------- | ------------------------------------------------------------ |
| Windows 2000 混合模式       | 不适用                  | Windows NT 4.0Windows 2000Windows Server 2003                |
| Windows 2000 本机模式       | 0                       | Windows 2000Windows Server 2003Windows Server 2008Windows Server 2008 R2 |
| Windows Server 2003 过渡模式 | 1                       | Windows NT 4.0Windows Server 2003                            |
| Windows Server 2003         | 2                       | Windows Server 2003Windows Server 2008Windows Server 2008 R2Windows Server 2012 |
| Windows Server 2008         | 3                       | Windows Server 2008Windows Server 2008 R2Windows Server 2012 |
| Windows Server 2008 R2      | 4                       | Windows Server 2008 R2Windows Server 2012                    |
| Windows Server 2012         | 5                       | Windows Server 2012                                          |



表 2-4. 林功能级别

| 功能级别                    | 功能级别编号            | 支持的域控制器操作系统                                     |
| --------------------------- | ----------------------- | ---------------------------------------------------------- |
| Windows 2000                | 0                       | Windows NT 4.0Windows 2000Windows Server 2003Windows Server 2008Windows Server 2008 R2 |
| Windows Server 2003 过渡模式 | 1                       | Windows NT 4.0Windows Server 2003                          |
| Windows Server 2003         | 2                       | Windows Server 2003Windows Server 2008Windows Server 2008 R2Windows Server 2012 |
| Windows Server 2008         | 3                       | Windows Server 2008Windows Server 2008 R2Windows Server 2012 |
| Windows Server 2008 R2      | 4                       | Windows Server 2008 R2Windows Server 2012                  |
| Windows Server 2012         | 5                       | Windows Server 2012                                        |

> **注意**：有关升级 Active Directory 的更多信息，请参阅第 19 章。

##### Windows 2000 域模式

Windows 2000 Active Directory 域有两种模式：默认的混合模式（Mixed Mode）和本机模式（Native Mode）。混合模式允许早期版本的 Windows NT 服务器继续作为域控制器运行；本机模式则只支持 Windows 2000 或更高版本的域控制器。混合模式是从 Windows NT 域升级到 Active Directory 后，为兼容旧版域控制器而保留的过渡机制。

在早期 Windows NT 域中，通常由一台主域控制器（Primary Domain Controller，PDC）保存可写的账户数据库副本，并由零台或多台备份域控制器（Backup Domain Controller，BDC）保存从 PDC 复制而来的只读副本。为了兼容这些旧版域控制器，混合模式的 Active Directory 域需要指定一台且仅有一台 AD DC 承担 PDC 角色。Windows NT PDC 发生账户数据库更改时，会通知 BDC；随后 BDC 再向 PDC 请求数据库副本。通过这一机制，旧版 BDC 可以获取 Active Directory 中的用户、组和计算机账户信息。不过，复制给旧版 BDC 的对象属性数量，远少于 Active Directory 本身所维护的完整属性集。

从混合模式切换到本机模式是一个简单但单向的更改。由于这是单向更改，您应在实验室中进行测试并做好相应规划。一旦决定继续执行此过程，只需使用 Active Directory 域和信任关系管理单元连接到 DC，然后在“常规”选项卡下将模式更改为本机模式。完成此操作后，唯一的回退方法是重新安装该域的所有域控制器，并从升级前所做的备份进行还原。

> [!NOTE]
>
> 除非确定该域中任何位置都不需要存在任何备份域控制器( Backup Domain Controller ,BDC)，否则切勿升级到 Windows 2000 本机模式。

混合模式与本机模式的具体区别见表 2-5。

表 2-5. 混合模式与本机模式的区别

| 操作 | Windows 2000 混合模式 | Windows 2000 本机模式 |
| ----------------- | ------------------------------------------------------------ | ------------------------------------------------------------ |
| 复制 | 主域控制器( Primary Domain Controller ,PDC) FSMO 主机向 Windows NT BDC 发送更新；同一台域控制器( Domain Controller ,DC)在与其他 Active Directory DC 通信时，其行为与普通 Active Directory DC 相同。所有 Active Directory DC 之间使用多主机复制。 | 仅允许 Active Directory DC，因此所有 DC 都使用多主机复制。 |
| NetBIOS | 无法禁用。 | 可以禁用。 |
| 组功能 | Windows NT 组嵌套规则；全局组和域本地组不允许进行同作用域组嵌套。域本地组仅限 DC 使用。通用组不能启用为安全组，但可嵌套在其他通用组中。不能在组类型或作用域之间转换。 | Windows AD 组嵌套规则；允许同作用域组嵌套。所有域成员上均可使用域本地组。通用组可以启用为安全组。允许在组类型和作用域之间转换。 |
| 帐户迁移 | 无法使用 `sIDHistory`；不能使用 `Movetree` 或 `ADMT` 将对象移入域中。 | 可以使用 `sIDHistory`。可以使用 `Movetree` 和 `ADMT`。 |

> [!NOTE]
>
> 将任意域从混合模式转换为本机模式，不会以任何方式影响其他任何域。无论转换的是根域还是子域，都没有关系，因为这样做只是移除该域向域内旧版 Windows NT BDC 复制数据的能力，并不会影响其与其他域中的 Windows 2000 域控制器进行复制和交互的能力。

#### 组

Active Directory 支持三种组作用域（Group Scope）：*域本地（Domain Local）*、*全局（Global）*和*通用（Universal）*。各作用域的具体行为可能随域功能级别和林功能级别有所变化。除了作用域之外，组还具有类型，分为*通讯组（Distribution Group）*和*安全组（Security Group）*。组类型和组作用域是两个不同的概念。

先看组类型。通讯组的 SID 不会在登录过程中加入用户的安全访问令牌，因此不能直接用于 Windows 的标准访问控制机制。通讯组通常用于邮件或消息分发，使发送者能够一次向组内的多个用户发送邮件或即时消息。不过，对于基于 LDAP 或其他不采用标准 Windows 安全模型的应用程序，也可以由应用程序自行使用通讯组来管理访问权限。Microsoft Exchange 使用 Active Directory 通讯组表示邮件分发列表。安全组则不同：登录时，系统会根据用户的安全组成员资格构建访问令牌，将相应的组 SID 加入令牌。Exchange 同样可以将安全组用于邮件分发。

如果安全主体( Security Principal )所属的组过多，所有支持 Kerberos 的 Windows 版本都会遇到问题。问题在于，安全主体的令牌会变得过大，以致 Windows 无法处理，用户可能会遇到身份验证问题或其他 Kerberos 问题。这种现象通常称为*令牌膨胀( Token Bloat )*。有关令牌大小问题的详细信息，请参阅[此链接](http://support.microsoft.com/kb/327825)。通讯列表和安全组的三种不同作用域源自 Windows NT 的历史遗留以及全局编录( Global Catalog ,GC )的引入。全局组和域本地组是 Windows NT 组的直接继承者；这些组的成员身份只能从创建它们的域中的域控制器( Domain Controller ,DC )上获取。通用组的成员身份既可以从创建它们的域中的域控制器上获取，也可以从林中的所有全局编录上获取。通用组和全局组可用于林中或信任域中任何资源的访问控制列表( Access Control List ,ACL )中。域本地组只能用于创建它们的域中的 ACL。

为了帮助你全面了解组在 Active Directory 中的工作方式，本节将说明以下内容：

- 每种组类型可以包含哪些安全主体
- 如何跨域边界嵌套组
- 在不同组作用域之间转换时有哪些可用选项

首先，我们来看看域内组嵌套受哪些规则约束。表 2-6 显示了哪些类型的组可以嵌套在其他类型的组中。

表 2-6. 基于组作用域( Group Scope )的组成员身份限制

|                 |                     | 可包含域本地组( Domain Local Group ) | 可包含域全局组( Domain Global Group ) | 可包含通用组( Universal Group ) |                 |                     |                 |
| --------------- | ------------------- | ------------------------ | ------------------------- | --------------------- | --------------- | ------------------- | --------------- |
| 作用域 | 类型 | 通讯组( Distribution Group ) | 安全组( Security Group ) | 通讯组 | 安全组 | 通讯组 | 安全组 |
| 域本地 | 通讯组 | 是 | 是 | 是 | 是 | 是 | 是 |
| 安全组 | **是** | **是** | 是 | 是 | 是 | **是** | |
| 域全局 | 通讯组 | 否 | 否 | 是 | 是 | 否 | 否 |
| 安全组 | 否 | 否 | **是** | **是** | 否 | 否 | |
| 通用 | 通讯组 | 否 | 否 | 是 | 是 | 是 | **是** |
| 安全组 | 否 | 否 | **是** | **是** | **是** | **是** | |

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

member 是常见的组正向成员链接，memberOf 表达对应的直接反向关系；后者不等于递归嵌套组全集，也不包括通过 primaryGroupID 表达的主要组。tokenGroups 等构造属性可以提供展开后的适用安全组 SID 信息，但它不是某台资源服务器上现存的完整访问令牌，不能涵盖所有本地组、登录状态和令牌限制。

参考：[Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups)、[User Security Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/security-properties)。

##### 跨域组成员资格

各类组的成员资格限制见表 2-7 和表 2-8。需要注意，通用组虽然可以包含来自不同域的成员，但不能跨越林的边界。其成员必须来自同一个林。

表 2-7. 基于组作用域的组成员身份限制

| 组作用域 | 可以包含来自以下域的用户和计算机 | | 可以包含来自以下域的域本地组 | |
| --- | --- | --- | --- | --- |
| | 同一域 | 不同域 | 同一域 | 不同域 |
| 域本地组 | 是 | 是 | 是 | 否 |
| 域全局组 | 是 | 否 | 否 | 否 |
| 通用组 | 是 | 是 | 否 | 否 |

表 2-8. 基于域的组成员身份限制

| 组作用域 | 可以包含来自以下域的域全局组 | | 可以包含来自以下域的通用组 | |
| --- | --- | --- | --- | --- |
| | 同一域 | 不同域 | 同一域 | 不同域 |
| 域本地组 | 是 | 是 | 是 | 是 |
| 域全局组 | 是 | 否 | 否 | 否 |
| 通用组 | 是 | 是 | 是 | 是 |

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

### 2.3. 本章小结

本章介绍了 Active Directory 的主要结构和部分内部机制，包括域（Domain）、域树（Domain Tree）、林（Forest）、组织单位（Organizational Unit，OU）、全局编录（Global Catalog，GC）、FSMO 角色，以及域和林功能级别。随后，本章进一步说明了组的类型、作用域、成员资格和嵌套规则，以及不同域模式和功能级别下可用的功能。

掌握这些基础概念后，下一章将介绍管理 Active Directory 时常用的工具及其用途。

---

## 第 3 章 Active Directory 管理工具

Windows 开箱即用,内置了大量用于管理 Active Directory 的工具。遗憾的是,除非你知道哪种工具适合手头任务,否则不翻遍各种控制台,就很难弄清楚该如何完成某项工作。更糟糕的是,有时执行任务根本没有图形用户界面( Graphical User Interface ,GUI),只能由你自行找出合适的命令行实用工具或 PowerShell 命令。

本章旨在带你概览 Active Directory 附带的各类管理工具,让你对如何完成任务有总体认识。在本书中,你会看到对各种管理工具——包括 GUI 和命令行工具——的引用,以及使用这些工具执行特定任务的说明。对于本书其他章节已充分讲解的工具,本章不再介绍,而会指引你查阅相应章节,以获取所需信息。

### 3.1. 管理工具

Windows 2000 中最初发布的 Active Directory 附带了一系列微软管理控制台( Microsoft Management Console ,MMC)管理单元,支持对目录的大部分内容进行基于 GUI 的管理。随着时间的推移,这些管理单元不断改进,但 Windows 2000 附带的 Active Directory GUI 并未发生重大演变。Windows Server 2008 R2 引入了用于管理 Active Directory 的新一代 GUI 工具的第一个版本:Active Directory 管理中心( Active Directory Administrative Center ,ADAC)。随后在 Windows Server 2012 中,ADAC 得到了进一步改进,增加了更多功能并提升了性能。

我们知道,并非所有人都会在短期内运行 Windows Server 2012,因此本章同时涵盖旧版 MMC 管理单元(如 Active Directory 用户和计算机)和新的 ADAC 控制台。在 ADAC 能够完全取代所有旧版管理单元之前,你很可能会在较长一段时间内同时使用这两套工具。

#### Active Directory 管理中心( Active Directory Administrative Center ,ADAC)

Active Directory 管理中心是 Microsoft 的新 GUI 工具。ADAC 的第一个版本随 Windows Server 2008 R2 和 Windows 7 远程服务器管理工具( Remote Server Administration Tools ,RSAT)一起提供。ADAC 初始版本存在许多不足之处，Microsoft 在 Windows Server 2012 和 Windows 8 RSAT 工具中修正了其中的许多问题。

与旧版 GUI 相比，ADAC 的独特之处在于它构建在 Windows PowerShell 之上。每当在 ADAC 中执行操作时，ADAC 都会调用适用于 Windows PowerShell 的 Active Directory 模块中的 PowerShell cmdlet。这些 Windows PowerShell cmdlet 转而连接到 Windows Server 2008 R2 中引入的 Active Directory Web 服务( Active Directory Web Service ,ADWS)。如果要将 ADAC 用于某个域( domain )，而该域中没有任何 Windows Server 2008 R2 或更高版本的域控制器( Domain Controller ,DC)，则需要下载并安装适用于 Windows Server 2003 或 Windows Server 2008 的 ADWS。我们将在第 9 章中更详细地讨论 ADWS，包括如何将其添加到较旧域控制器的详细信息。

图 3-1 显示了带标注的 ADAC 界面示意图，可帮助你熟悉本节中使用的术语（例如，导航窗格( navigation pane )、任务窗格( task pane )等）。任务窗格中直观的右键菜单和上下文选项可让你轻松快速熟悉该界面，因此我们不会花太多时间介绍使用 ADAC 管理对象( object )的基础知识。相反，我们将重点介绍 ADAC 中一些可能并非显而易见的功能。




![Active Directory Administrative Center diagram](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663332.webp)


图 3-1. Active Directory 管理中心示意图

##### PowerShell 历史记录

Windows Server 2012 中 ADAC 的新增功能之一是能够查看在使用控制台时 ADAC 执行的 Windows PowerShell 命令。这对于学习 PowerShell 极为有用，因为您可以先通过图形界面执行一次任务，然后便可掌握基础，进而高效地将其编写为脚本。




![The PowerShell History pane](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663333.webp)


图 3-2. PowerShell 历史记录窗格

图 3-2 中的 Windows PowerShell 历史记录窗格反映了创建一个名为 North America 的新组织单位( Organizational Unit ,OU),然后将一个用户对象移入 North America OU 的操作。您可以使用左侧的加号/减号按钮展开或折叠某个 cmdlet,以便于阅读。工具栏上的“复制”按钮会将命令复制到剪贴板,方便您稍后在脚本中重用。

如果您想查看 ADAC 执行的所有只读 PowerShell 调用,请勾选“显示全部”(如图 3-2 右上角所示)。例如,这将显示为搜索而执行的命令。该选项默认处于禁用状态,因为呈现的数据量会非常大。

##### 全局搜索

ADAC 中的搜索功能为您提供了一种便捷的方式，让您在搜索活动目录( Active Directory )的同时，还能学习 LDAP 搜索语法。从导航窗格中的“全局搜索”节点进入，您可以选择图形化构建查询，或直接输入 LDAP 过滤器。

若要以图形化方式添加条件，您需要点击搜索文本框最右侧的下箭头以展开搜索区域，如图 3-3 所示。“添加条件”按钮提供了多种常见查询供您选择，继续向下滚动列表还能看到常用的 AD 属性。




![Global Search filter builder](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663334.webp)


图 3-3. 全局搜索过滤器生成器

构建完搜索后，您可以点击“转换为 LDAP”单选按钮（见图 3-3 左上角），查看构成查询的传统 LDAP 语法。在图 3-4 中，ADAC 正在搜索已启用但同时被锁定的用户账户列表。您可以将过滤器复制到剪贴板，然后对其进行修改，或在其他 LDAP 搜索程序中使用。




![Global Search LDAP filter view](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663335.webp)


图 3-4. 全局搜索 LDAP 过滤器视图

全局搜索视图中还有几个值得关注的额外选项，特别是在图 3-3 中。第一个选项是右上角的“范围”下拉菜单。通过“范围”下拉菜单，您可以选择要搜索的域，或者以全局编录( Global Catalog ,GC)为目标搜索整个林。使用带有软盘图标的按钮，您可以保存查询。这些查询将在 ADAC 中供后续使用，无需重新构建。

> [!NOTE]
>
> 如果在“转换为 LDAP”视图中输入自定义 LDAP 筛选器，则无法保存此查询以供日后使用。只有使用条件生成器构建的查询才能保存以供日后使用。

##### 多域支持

与活动目录用户和计算机( Active Directory Users and Computers ,ADUC)相比，活动目录管理中心( Active Directory Administrative Center ,ADAC)的优势之一是支持同时处理林中的多个域。如何将域添加到 ADAC 可能并非一目了然。要添加域，请在导航窗格的空白处右键单击，然后单击“添加导航节点”。

在“添加导航节点”屏幕的右下角（如图 3-5 所示），有一个“连接到其他域”的链接。单击此链接，然后输入要管理的域的完全限定域名( Fully Qualified Domain Name ,FQDN)。




![Add Navigation Nodes dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663336.webp)


图 3-5. 添加导航节点对话框

> [!NOTE]
>
> 还可以使用“添加导航节点”屏幕将组织单位( Organizational Unit ,OU)固定到导航窗格。

##### 可扩展性

如果您以前使用过活动目录用户和计算机( Active Directory Users and Computers ,ADUC)，您可能知道 ADUC 可以扩展以包含其他列和选项卡。遗憾的是，ADAC 并未公开相应的功能。为与 ADUC 一起使用而注册的任何其他选项卡都会有些笨拙地显示在对象属性页的“扩展”部分中，如图 3-6 所示。这里特别令人感兴趣的是“安全性”和“属性编辑器”选项卡，它们在 ADAC 的其他位置没有提供。




![Extensions section of an object in ADAC](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663337.webp)


图 3-6. ADAC 中对象的扩展部分

#### Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC )

ADUC 自 Windows 2000 以来就已存在。图 3-7 展示了 Windows Server 2012 版本。如果您是资深的 Active Directory 管理员，您可能已经注意到，十多年来 ADUC 的变化并不大。尽管如此，尽管引入了 Active Directory 管理中心( Active Directory Administrative Center ,ADAC )，ADUC 仍然是大多数管理员的首选工具。您可以从控制面板或开始菜单的“管理工具”部分启动 ADUC，或者，为了快速启动，只需运行 *dsa.msc*。

![Active Directory Users and Computers (Windows Server 2012 version)](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663338.webp)

图 3-7. Active Directory 用户和计算机（Windows Server 2012 版本）

作为目录管理工具，ADUC 擅长为管理用户和组提供前端，以及搜索和浏览目录、管理层次结构（组织单位( Organizational Unit ,OU )结构）。尽管 ADUC 还有一些其他有用的功能，但一般而言，对于超出此范围的任务，它并不是最佳工具。在本节中，我们不会花太多时间解释如何创建或编辑对象，但会指出一些提示和技巧，帮助您充分利用 ADUC 中的所有功能。

通常，使用 ADUC 查找目录中任何给定部分可用功能的最佳位置是通过右键单击菜单。ADUC 会根据您在目录中的位置以及您在该位置拥有的权限，动态筛选对象创建和管理的选项。当您查看对象的属性时，如果您的权限不允许编辑给定属性，ADUC 也足够智能，会将文本框和其他控件设为只读。例如，在图 3-8中，管理员没有足够的访问权限来修改用户帐户的电子邮件属性，因此 ADUC 已将该字段标记为只读。

![Dynamically disabling fields based on permissions](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663339.webp)

图 3-8. 基于权限动态禁用字段

##### 高级功能

默认情况下，Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC )不会显示其提供的全部功能。要查看全部功能，需要确保已勾选“查看→高级功能”。启用此选项后，你会在域中看到许多额外的容器，并且在对象属性中看到大量额外的选项卡。如果比较图 3-8和图 3-9，你会看到在启用高级功能后，用户帐户上会显示多少额外的选项卡。

![User properties with Advanced Features enabled](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663340.webp)

图 3-9. 启用高级功能后的用户属性

尤其值得关注的是安全( Security )选项卡和属性编辑器( Attribute Editor )选项卡。如图 3-10所示，安全选项卡允许你通过友好的界面编辑给定对象的权限（例如，类似于管理文件系统上的权限）。我们将在第 16 章深入讨论 Active Directory 中的权限管理。属性编辑器选项卡让你可以查看对象的全部属性，无论 ADUC 是否在某个属性页中原生公开它们。我们将在本章的 ADSI Edit 一节中更详细地探讨属性编辑器。

![The ACL editor on the Security tab](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663341.webp)

图 3-10. 安全选项卡上的 ACL 编辑器

##### 保存的查询

如果你需要在目录中处理特定的对象集，或者经常搜索相同的内容，你可能会发现保存的查询功能非常方便。借助保存的查询，你可以创建目录的自定义“视图”，而 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC )会在不同会话之间记住这些视图。要创建查询，请右键单击“保存的查询”节点（如图 3-7左上角所示），然后单击“新建”→“查询”。

![New Query dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663342.webp)

图 3-11. 新建查询对话框

在新建查询窗口（图 3-11）中，你可以提供名称、查询根( Query Root )以及用于查找所需对象的实际 LDAP 筛选器。查询根仅允许你定义搜索应从目录中的何处开始。默认情况下，查询将搜索整个域，但例如，你可以使用“浏览”按钮将查询范围限定到特定组织单位( Organizational Unit ,OU )。

要构建搜索，请单击“定义查询”。如图 3-12所示，ADUC 提供了一个方便的筛选器生成器，以图形方式定义搜索，因此你无需熟悉手动构建 LDAP 筛选器。如果某个预定义模板不适用，你可以从屏幕顶部的“查找”下拉列表中切换到你要查找的对象类型，或者可以使用该下拉列表中的“自定义搜索”选项直接输入 LDAP 筛选器。我们将在第 7 章中深入讨论构建 LDAP 筛选器。

![LDAP filter builder](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663343.webp)

图 3-12. LDAP 筛选器生成器

保存的查询的定义存储在本地，因此如果你在另一台计算机上打开 ADUC，将看不到你的查询。幸运的是，你可以右键单击任何保存的查询，并使用“导出查询定义”选项将查询保存到 XML 文件。然后，你可以在另一台计算机上导入该 XML 文件，或与同事共享。

##### 控制拖放移动

Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC)中另一个便捷功能，是能够将对象或整个对象层次结构拖放到目录中的新位置。在底层，ADUC 会负责处理实际移动对象或树所需的 LDAP 命令。遗憾的是，此功能的缺点是管理员极容易意外移动对象。为解决此问题，Microsoft 在后续版本的 ADUC 中做了一些更改。

第一项更改是警告消息，它要求管理员确认移动，并告知移动对象可能带来的一些潜在风险（图 3-13）。遗憾的是，许多管理员并不会特别认真地先阅读对话框再单击“确定”。为解决这个问题，可以在 Active Directory 中设置一个选项，从而完全禁用 ADUC 中的拖放移动。




![Drag-and-drop move object confirmation](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663344.webp)


图 3-13. 拖放移动对象确认

要了解如何禁用拖放移动，请参阅 Microsoft 知识库文章 [827687](http://support.microsoft.com/kb/827687)。你需要使用 ADSI Edit 进行更改；如果你还不熟悉此工具，请参阅下一节中关于 ADSI Edit 的讨论。

##### 任务板

Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC )源自 Microsoft 管理控制台( Microsoft Management Console ,MMC )管理单元( Snap-in )，它继承的特性之一是能够创建任务板( Taskpad )。任务板允许您创建具有自定义任务子集的 ADUC 自定义视图。这是一种为帮助台技术人员或委派的组织单位( Organizational Unit ,OU )管理员创建 ADUC 控制台的好方法。

要创建任务板，您需要启动一个新的 MMC 控制台(开始→运行→**`mmc.exe`**)，然后添加 ADUC 管理单元。要添加管理单元，请转到文件→添加/删除管理单元。在左侧找到 Active Directory 用户和计算机，然后单击添加 >。一旦有了新的 MMC 设置，右键单击要启动任务板的位置，然后单击新建任务板视图，如图 图 3-14 所示。




![Context menu in ADUC](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663345.webp)


图 3-14. ADUC 中的上下文菜单

使用向导完成自定义后，请务必通过文件→保存菜单保存控制台。如果您正在寻找一个简单控制台，它从给定的 OU 启动，并且在其他方面与 ADUC 相同，请使用“从这里新建窗口”选项，如图 图 3-14 所示。保存生成的 MMC，每次打开时，ADUC 都将从您指定的位置启动。后一个选项特别有用，可以快速为初级管理员和技术人员提供筛选后的控制台。

#### ADSI Edit

ADSI Edit 是一个管理工具，其历史可追溯到早期用于 Active Directory 的资源工具包( Resource Kit )工具。与许多资源工具包工具一样，ADSI Edit 现在包含在用于 Active Directory 的远程服务器管理工具( Remote Server Administration Tools ,RSAT)中；可通过控制面板的“管理工具”部分访问，或通过启动 *adsiedit.msc* 来打开。

ADSI Edit 的主要优势在于，它允许您以友好（有时是解码后）的方式浏览对象的所有属性，并通过浏览来查找对象，就像使用活动目录用户和计算机( Active Directory Users and Computers ,ADUC)或活动目录管理中心( Active Directory Administrative Center ,ADAC)一样。 ADSI Edit 还允许您通过简单的图形用户界面( Graphical User Interface ,GUI)查看和编辑配置命名上下文( Configuration Naming Context )中的数据。

如果您是第一次启动 ADSI Edit，首先需要做的是转到“操作”→“连接到”。在 图 3-15 所示的“连接设置”对话框中，您可以从“选择已知命名上下文”下拉列表中选择一个命名上下文( Naming Context )，或者如果要连接到活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)实例，则改为输入该命名上下文的可分辨名称( Distinguished Name ,DN)。同样，您可以指定特定的域控制器( Domain Controller ,DC)或 AD LDS 服务器，或者也可以选择让 ADSI Edit 为您选择一个。“高级”按钮允许您连接到全局编录( Global Catalog ,GC)或指定用于绑定的备用凭据。




![ADSI Edit Connection Settings](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663346.webp)


图 3-15. ADSI Edit 连接设置

连接后，您可以像使用任何其他工具一样浏览结构。要查看对象的属性，请右键单击该对象，然后单击“属性”。您将看到类似于 图 3-16 的对话框。




![ADSI Edit Attribute Editor with Filter menu](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663347.webp)


图 3-16. 带筛选器菜单的 ADSI Edit 属性编辑器

> [!NOTE]
>
> 从技术上讲，你应该能够使用 ADSI Edit 连接到第三方 LDAP 服务器并对其进行管理，但根据我们的经验，这通常效果不佳。

请注意“筛选”按钮的菜单，该菜单也显示在 图 3-16 中。你可以使用此菜单限制显示的属性，使 ADSI Edit 的输出更有用。以下是“筛选”菜单中的选项：

- **仅显示有值的属性**

  筛选列表，仅显示已填充数据的属性。

- **仅显示可写属性**

  筛选列表，仅显示 Active Directory 报告当前用户可写的属性。

- **显示属性：必需**

  显示架构中标记为对象类（例如 user）必需（必须填充）的属性。

- **显示属性：可选**

  显示架构中标记为对象类（例如 user）可选（无需填充）的属性。

- **显示只读属性：构造**

  显示由 Active Directory 内部即时计算值的属性。

- **显示只读属性：反向链接**

  显示链接属性关系的反向链接组件。反向链接属性是构造的，不可更改。例如，在组成员关系中，组上的 `member` 属性是可更改的，而反向链接属性——用户上的 `memberOf` 属性——则不可更改。

你还可以通过单击“安全”选项卡来编辑对象的 ACL。ADSI Edit 中的 ACL 编辑器与 ADUC 和 ADAC 中的界面相同。如果右键单击用户，会出现一个用于重置用户密码的上下文界面，这在管理 AD LDS 实例时特别有用。你还可以右键单击并删除对象、移动对象（ADSI Edit 中没有拖放功能）或创建对象。

使用 ADSI Edit 创建对象可能比使用其他原始 LDAP 编辑工具更容易，但也并非特别直观。单击“创建”时，ADSI Edit 首先会向你显示一个列表，其中包含架构中可在所选位置创建的所有对象类。接下来，ADSI Edit 会显示一个页面，用于为架构中所选对象类定义的每个必需属性指定值。最后，你可以选择在最后一页使用“更多属性”按钮指定可选属性。

ADSI Edit 还包含一个 LDAP 查询功能,只需右键单击并依次选择"新建"→"查询"即可访问。你既可以输入原始 LDAP 查询,也可以使用 Windows LDAP 查询生成器以图形化方式构建搜索条件。

#### LDP

有时，深入排查问题最简单的方法就是以原始格式查看支撑数据，而无需借助 GUI 工具通常提供的任何抽象层。自 Windows 2000 起，Microsoft 就在 Active Directory 中内置了一个名为 LDP 的工具。LDP 最初包含在 Windows Resource Kit Tools 中，后来演变为安装 Active Directory RSAT 工具时一并安装的工具。你可以使用 LDP 连接到任何 LDAP 服务器（甚至非 Microsoft 平台），执行搜索、查看数据以及进行修改。

你无法在“开始”菜单中找到 LDP，但可以在命令提示符或“运行”对话框中直接输入 **`ldp`** 来启动它。LDP 启动后，你需要连接到一个域控制器(Domain Controller，DC)（或 AD 轻型目录服务实例，或另一台 LDAP 服务器）。为此，请依次点击 Connection→Connect 打开 Connect 对话框，如图 3-17 所示。如果你想使用 SSL 加密会话，请勾选 SSL 复选框并将端口改为 636。




![LDP Connect dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663348.webp)


图 3-17. LDP Connect 对话框

连接成功后，你会看到一些可匿名访问的目录数据，称为 *RootDSE*。如果你想查看目录中存储的任何数据，通常需要先对连接进行身份验证。为此，请依次点击 Connection→Bind 打开 Bind 对话框，如图 3-18 所示。




![LDP Bind dialog](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663349.webp)


图 3-18. LDP Bind 对话框

Bind 对话框中提供了多个选项可供选择。具体而言，绑定类型包括：

- **Bind as currently logged on user**

  该选项会传递你当前的凭据。如果你登录所使用的域账户在目标服务器/目录上具有足够的权限，通常可以选择此默认选项。

- **Bind with credentials**

  该选项允许你指定一组域凭据来绑定到服务器。如果你当前登录的账户权限不足，需要提升连接权限，该选项会非常有用。

- **Simple bind**

简单绑定( Simple Bind )是许多应用程序使用的方式，如果要连接到第三方轻型目录访问协议( Lightweight Directory Access Protocol ,LDAP )服务器，你很可能会选择这种方式。请记住，简单绑定没有保护凭据的机制——除非使用基于 SSL 的 LDAP，否则在简单绑定中指定的凭据将以明文形式在网络上传输。

就本讨论而言，我们建议你使用默认选项“以当前登录用户身份绑定( Bind as currently logged on user )”。绑定到目录后，LDP 会在右下角的信息窗格中显示绑定尝试的结果。成功的绑定尝试可能会生成类似于以下内容的输出：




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

LDP 工具还提供了许多其他实用功能，包括删除对象或树（Browse→Delete）、重命名对象（Browse→Modify DN）、创建对象（Browse→Add Child）、查看复制元数据（Replication Metadata）（Browse→Replication→Replication Metadata Descriptor，或右键单击该对象并单击 Advanced→Replication Metadata），以及查看对象的 ACL（访问控制列表( Access Control List ,ACL )，即安全描述符( security descriptor )）（Browse→Security→Security Descriptor，或右键单击该对象并单击 Advanced→Security Descriptor）。我们将在第 21 章中更深入地介绍 LDP 的安全描述符功能。

LDP 是一款功能强大的工具，借助它几乎可以完成 LDAP 目录中的任何任务。要充分发挥 LDP 的威力，有时需要深入理解 LDAP 协议；但当你需要查看原始数据，或希望不经任何抽象层直接在目录上执行操作时，LDP 便是工具箱中一件不可多得的好工具。

### 3.2. 自定义活动目录管理单元

遗憾的是,活动目录管理中心( Active Directory Administrative Center ,ADAC)无法针对控制台中可用的数据进行自定义。不过,诸如活动目录用户和计算机( Active Directory Users and Computers ,ADUC)之类的旧版管理单元则具有高度的可扩展性。扩展 ADUC 最常见的示例之一便是显示其他属性,甚至可能是您自行创建的属性。假设您决定向活动目录架构( Active Directory schema )中添加一个名为 `myCorp-LanguagesSpoken` 的属性。相应地,您希望在 ADUC 中显示 `myCorp-LanguagesSpoken`,以便其他人能够查看该用户所说的语言。幸运的是,旧版活动目录管理单元(例如 ADUC 和活动目录站点和服务)可通过修改活动目录中的一个或多个属性进行自定义。您还可以使用 Windows 脚本宿主( Windows Scripting Host ,WSH)、Visual Basic(VB)或任何其他基于 COM 的语言来扩展管理单元的功能。

本节专门回顾活动目录管理单元背后的组件,以及如何修改这些组件以满足您的需求。这些组件包括:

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

显示说明符是存储在 Active Directory 中的对象，其中包含有关如何通过 Active Directory 管理单元( snap-in )显示和管理特定对象类的对象的信息。这些显示说明符保存在配置命名上下文( Configuration Naming Context )中的 DisplaySpecifiers 容器下。在 DisplaySpecifiers 容器内，每个支持的区域设置( locale )都有一个容器，路径类似于以下内容：

```
LDAP://cn=409,cn=DisplaySpecifiers,cn=Configuration,dc=mycorp,dc=com
```

前面的容器包含 409 的美国/英语区域设置的显示说明符。如果要为其他区域设置创建或管理显示说明符，只需使用该区域设置的相关十六进制代码创建一个新容器，并向其中填充相关显示说明符对象。例如，十六进制的 409 表示十进制的 1,033，而 1,033 是美国/英语区域设置。如果创建 809（十进制 2,057），则会得到英国/英语区域设置；如果创建 40C（十进制 1,036），则会得到法语区域设置。当前安装的区域设置值可在注册表中的 `HKLM\SYSTEM\CurrentControlSet\Control\ContentIndex\Language` 找到。按区域设置提供显示说明符，可让你为地理上分散的客户端群体支持多种语言。

每个特定区域设置的容器都有一系列 `displaySpecifier` 类的对象。对象名称采用 `ObjectClass-Display` 形式。`user` 类有一个名为 `User-Display` 的对象，`computer` 类有一个名为 `Computer-Display` 的对象，依此类推。若要为特定语言扩展特定对象类的界面，只需修改该容器中表示该类的 `displaySpecifier` 对象上的相应属性。

下面是一个简单示例。所有 `displaySpecifier` 对象上都存在 `classDisplayName` 属性。假设我们使用 Support Tools 中的 ADSI Edit 工具打开 `Group-Display` 对象，并将此属性从 `Group` 更改为 `Moose`。如果在 ADUC 工具中右键单击任何容器，通常会显示一个上下文菜单，允许我们新建用户、组或组织单位( Organizational Unit ,OU )（以及其他对象）。进行编辑并重新打开 ADUC 后，它允许我们新建用户、*moose* 或组织单位。`group` 类在界面中的显示方式已更改。如果我们想为法语区域设置更改显示说明符，无论同时更改美国/英语区域设置还是只更改法语区域设置，都应转到（或创建）40C 容器，并将更改应用到 `Group-Display` 对象。

现在，我们来看看你还可以进行哪些其他自定义设置。

#### 属性页( Property Pages )

在 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC) 中打开任意对象的属性，即可看到现有属性页的数组。你可以向其中添加属性页，并在此显示自己的属性页。不过，要实现这一点，属性页必须作为支持 `IShellExitInit` 和 `IShellPropSheetExt` 接口的组件对象模型( Component Object Model ,COM) 对象存在。这意味着必须先在 Visual Basic、Visual C++ 或类似环境中创建属性页。

创建对象是最困难的部分。而实际上，让系统使用它却很容易。一旦属性页 COM 对象存在，它就会有一个全局唯一标识符( Globally Unique Identifier ,GUID)。然后，你可以使用 ADSI Edit 转到表示要修改的类的显示说明符( Display Specifier )对象，并修改 `adminPropertyPages` 或 `shellPropertyPages` 属性。这些属性是多值的，并按以下形式存储数据：

```
2, {AB4909C2-6BEA-11D2-B1B6-00C04F9914BD}
1, {AB123CDE-ABCD-1124-ABAB-00CC4DD11223}
```

第一项表示属性页应出现顺序的序号。第二项表示 UUID。第三个可选参数可用于存储扩展信息，例如在显示属性页时传递给它的数据。

要将自己的属性页添加到某个类，可以编辑 `Shell` 或 `Admin` 属性页属性，具体取决于希望修改默认（shell）UI 还是管理员 UI，然后按上述格式添加一行。确实就这么简单。你甚至可以修改现有属性页（如果有的话），并按自己的喜好重新排列它们的顺序。

#### 上下文菜单( Context Menus )

在 ADUC 中右键单击某个对象时，会弹出一个上下文菜单。您可以向此上下文菜单添加自己的项。上下文菜单项保存在每个 `displaySpecifier` 对象的 `shellContextMenu` 属性（用于默认 UI）和 `adminContextMenu` 属性（用于管理 UI）中。若某项需同时出现在两者中，则将其放入 `contextMenu` 属性。

添加到上下文菜单的项可以启动应用程序或创建 COM 对象实例。这些数据在相关属性中采用以下形式：




```
1,Extra &Data..., E:\MYPROG.EXE
2,&Extended Attributes...,C:\MYSCRIPT.VBS
3,{DB4909C2-6BEA-11D2-B1B6-00C04F9914BD}
```


请注意，最后一项是 COM 对象，由其 GUID 表示。该 COM 对象必须支持 `IShellExtInit` 和 `IContextMenu` 接口。可以通过将其作为行中的第三个参数包含进来，向 COM 对象传递额外数据。前两项对管理员来说重要得多。可以看到，我们向菜单中添加了两个额外项。这两项分别是一个可执行程序和一个 VBScript 脚本。任何类型的应用程序都可以。第二个参数是希望在上下文菜单中显示的字符串。在字母前使用 & 字符可将该字母指定为加速键( accelerator )。因此，使用前面的代码示例显示菜单时，键入“d”会选择第一个选项，键入“e”会选择第二个选项。

能够将脚本和程序添加到上下文菜单是一项非常强大的功能。将这些脚本和程序与 ADSI 结合使用，即可扩展 Microsoft 提供的管理单元( snap-in )，根据业务或组织需求提供完全自定义的功能。例如，假设您想扩展架构( schema )，并为 `user` 类包含一个新的可选 `myCorp-LanguagesSpoken` 属性。您可以转到相应区域设置( locale )的 `User-Display` 对象，修改 `contextMenu` 属性（使其对用户和管理员均可用），以包含一个在消息框( message box )中显示该属性的 ADSI 脚本。所需的全部代码如下：




```
Option Explicit
Dim wshArgs, objUser
Set wshArgs = WScript.Arguments
Set objUser = GetObject(wshArgs(0))
MsgBox objUser.Get("myCorp-LanguagesSpoken"),,"Languages Spoken"
```


该脚本只是绑定到作为参数传递给程序的对象可分辨名称( distinguished name )，并在 `MsgBox` 中输出该属性，同时显示适当的标题，如图 3-22 所示。




![Viewing the languages spoken by a user](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663353.webp)


图 3-22. 查看用户所使用的语言

在此图中，右键单击了 `guest` 用户对象，弹出一个包含 Languages Spoken 的上下文菜单。如果查看窗口左下角的文本，您可以看到实际显示的是字符串“&Languages Spoken...”。当我们单击该项或按 L 键时，脚本生成的对话框将显示在屏幕上。通常，对话框和上下文菜单不会同时显示，但在此屏幕中我们这样做了，以便向您展示该过程。

您还可以编写一个脚本或程序，允许您修改 `mycorp-LanguagesSpoken` 属性，并使其仅出现在管理员的上下文菜单中。然后，您可以使用 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC)工具来管理您的用户和此额外属性，如果您不想，就无需实际开发一个全新的界面。

#### 图标

在 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC)中查看对象容器时，它会为每个对象显示一个适合该对象特定对象类( Object Class )的图标。例如，组织单位( Organizational Unit ,OU)的图标看起来与容器( Container )、用户( User )和打印机( Printer )的图标不同。图标实际上可用于表示该对象的不同状态。例如，如果禁用用户或计算机对象( Computer Object )，图标将更改以指示该对象已禁用。总而言之，可以为任何对象类定义 16 种不同的状态图标( State Icon )。前三种表示关闭（默认状态）、打开和已禁用状态；后 13 种当前未定义，留作自用。

要修改对象类的图标，只需使用 `iconPath` 属性存储以下形式的多值数据：




```
0, c:\windows\system32\myicon.ico
1, c:\windows\system32\myicons.dll, 0
2, c:\windows\system32\myicons.dll, 2
3, c:\windows\system32\myicons.dll, 7
```


这会设置前四个图标值。请记住，0 表示关闭，1 表示打开，2 表示已禁用；3 到 15 未定义。第一行使用带 ICO 扩展名的正确图标文件，因此不需要第三个参数。最后三行分别使用 *myicons.dll* 中的第一个(0)、第三个(2)和第八个(7)图标，使用 DLL 中图标集的索引，从 0 开始。任何客户端要正确显示图标，图标路径必须存在于本地计算机上。请记住要考虑这一点，因为如果企业中的所有客户端要正确显示图标，可能需要将图标文件部署到这些客户端。

#### 显示名称

如前所述，您可以控制类和属性名称在图形用户界面( GUI )中的显示方式。若要更改类名，请修改相关 `displaySpecifier` 对象的 `classDisplayName` 属性中的文本。若要更改属性名称的显示形式，您需要修改多值属性 `attributeDisplayNames`。属性值采用逗号分隔的字符串形式，如下所示：




```
mobile,Mobile Number
physicalDeliveryOfficeName,Office Location
extensionAttribute1,My First Extended Attribute
```


第一个值是对应于架构中属性的 LDAP 名称，第二个值是希望显示的名称。请注意，除非您希望在名称前添加空格，否则不要在逗号和第二个值之间插入空格。



叶子对象或容器对象

在 ADUC 中查看对象时，有些对象显示为容器，有些则显示为叶子对象。您所关注的大多数对象实际上都充当容器的角色，即使它们在界面上显示为叶子对象。以计算机上的打印机为例，如果该打印机作为 `printQueue` 对象发布到 Active Directory，则该对象将在其发布所在的计算机对象中显示为叶子对象。计算机对象充当其发布的任何打印队列的容器，但默认情况下，用户、计算机和组对象不会显示为容器。实际上，ADUC 的“查看”菜单中有一个选项可以更改此行为，称为“将用户、组和计算机视为容器”。然而，这样做会将所有对象都按此方式处理。您也可以通过修改特定 `displaySpecifier` 对象中 `treatAsLeaf` 的布尔值，将其按要求设为 `True` 或 `False`，从而更改该对象的默认设置。

#### 对象创建向导( Object Creation Wizard )

创建用户、组或组织单位( Organizational Unit ,OU )时,Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC )会提供一个简单的向导,允许您为该对象指定相关数据。管理员可以通过以下两种方式之一修改默认行为:如果存在现有向导,可以完全替换它;也可以仅向该向导添加额外页面。向导只能存在一个,因此您要么创建新向导,要么修改现有向导。假设您希望向导请求 `user` 类的 `myCorp-LanguagesSpoken` 属性值。由于现有的用户创建向导不允许为该属性输入数据,因此您可以将整个向导替换为您自己的新向导,也可以在该向导中放置一个新页面来接收该属性的数据。对于属性页( property pages ),我们需要将新向导或创建向导扩展( creation wizard extensions ,即现有向导的额外页面)创建为支持 `IDsAdminNewObjExt` 接口的 COM 对象。替换系统正在使用的默认向导的新向导称为*主扩展( primary extensions )*,它们会替换用于创建对象的核心页面集。主扩展支持创建向导扩展;例如,您可以为所有用户定义一个主扩展,如果之后需要,还可以使用创建向导扩展添加几个额外页面。

如果要用主扩展完全替换该向导,请修改相关 `displaySpecifier` 对象的 `creationWizard` 属性,使其包含该 COM 对象的 GUID。如果仅提供创建向导扩展,则您需要在 `createWizardExt` 多值属性中指定页面应显示的顺序,随后指定 UUID。格式与属性页相同。

### 3.3. Active Directory PowerShell 模块

Active Directory PowerShell 模块首次出现在 Windows Server 2008 R2 中，并在 Windows Server 2012 中得到增强。虽然该模块目前已是第二代迭代版本，但仍有一些任务无法通过它完成。ADAC 的所有任务都使用 AD PowerShell 模块，因此，如果你能在 ADAC 中完成某项操作，那么该任务也能通过 AD PowerShell 模块完成。此外，正如我们在第 6 章中所讨论的，Windows Server 2012 引入了大量用于管理复制( Replication )的 cmdlet。

在本书中，你会发现一些使用 AD PowerShell 模块完成各种任务的小示例；我们鼓励你阅读这些示例，并在此基础上加以扩展，利用 PowerShell 这类脚本语言来更高效地完成日常 Active Directory 任务。Microsoft 已在 PowerShell 上投入了大量资源，尤其是在 Windows Server 2012 中，这显然是未来的发展方向。

即便你从未涉足脚本编写，我们也强烈建议你尝试一下。ADAC 中的 PowerShell 历史记录窗格使发现 AD PowerShell cmdlet 变得极其容易；PowerShell 在过去几年中已大幅成熟，如今在互联网上也有完善的文档。

如果你想寻找一些与学习 PowerShell 相关的资源，我们强烈推荐 Lee Holmes 所著的 [*Windows PowerShell Cookbook, Second Edition*](http://oreil.ly/Win_PowerShell_CB2)(O’Reilly)。

### 3.4. 最佳实践分析器( Best Practices Analyzer ,BPA)

保持 Active Directory 健康是任何管理员都关心的问题，而健康的域控制器( Domain Controller ,DC)或林( Forest )的定义在互联网上是一个众说纷纭的话题。一直以来，Microsoft 在 Windows 中附带了一个名为 *dcdiag* 的工具：*dcdiag* 支持的众多测试可以帮助管理员主动检查域控制器、域( Domain )或林的健康状况，并在出现问题时进行故障排除。

*dcdiag* 的不足之处在于其输出难以阅读，测试预期目标所需的开关列表很长，并且发现问题时通常没有可操作的建议。从 Windows Server 2008 R2 开始，Microsoft 着手解决这些问题，为 Active Directory 创建了最佳实践分析器( BPA )，并将其作为操作系统的一部分。Windows Server 2012 包含 41 项测试，用于分析管理员通常会遇到的许多最常见问题和错误配置。

要访问 BPA，请在左侧的 AD DS 节点下找到服务器管理器( Server Manager )，然后向下滚动到最佳实践分析器。要运行 BPA 扫描，请在右侧单击“任务”→“启动 BPA 扫描”。您可以选择一台或多台域控制器来运行 BPA 扫描，如图 3-23所示。

![Selecting BPA target servers](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663354.webp)

图 3-23. 选择 BPA 目标服务器

扫描完成后，您将看到结果（图 3-24）。每个结果都会显示出现问题的服务器、严重级别、问题名称以及总体类别。如果参考图 3-24，您会看到，当您选择一个问题时，其下方会显示该问题的描述，以及指向更多信息和修正步骤的链接。例如，图 3-24 中选择的问题在服务器管理器中有以下指导：

> **问题：**
>
> 此域( Domain )中的某些组织单位( Organizational Unit ,OU)未启用意外删除保护。
>
> **影响：**
>
> 如果 Active Directory 域中的所有 OU 均未启用意外删除保护，则 Active Directory 环境可能会因意外批量删除对象而中断。
>
> **解决方法：**
>
> 确保此域中的所有 OU 均启用意外删除保护。

![BPA results](./image/3.%20Active%20Directory%20Management%20Tools/httpatomoreillycomsourceoreillyimages1663355.webp)

图 3-24. 最佳实践分析器( Best Practices Analyzer ,BPA)结果

虽然可以在服务器管理器( Server Manager )中按需运行 BPA，但也可以通过 Windows PowerShell 调用 BPA。这对于一次性检查多台服务器，或计划对林( Forest )进行定期 BPA 扫描可能很有用。若要使用 Windows PowerShell 调用 Active Directory BPA，请使用 *Invoke-BpaModel* cmdlet：

```
Invoke-BpaModel "Microsoft/Windows/DirectoryServices"
```

扫描完成后，请使用 *Get-BpaResult* 查看扫描结果：

```
Get-BpaResult "Microsoft/Windows/DirectoryServices"
```

使用 BPA PowerShell cmdlet，可以计划一个任务，用于检查结果中是否存在任何警告或错误，并在发现问题时发送电子邮件警报。除 Active Directory 之外，Windows Server 的许多其他组件也包含 BPA。可以使用 *Get-BpaModel* cmdlet 获取可用 BPA 的完整列表：

```
Get-BpaModel | ft Id,Name
```

### 3.5. 基于活动目录的计算机激活

当微软发布 Windows Vista 和 Windows Server 2008 时，它改变了在企业环境中安装授权 Windows 副本的范式。在此变革之前，企业会收到特殊的“批量许可”安装介质和密钥，无需在线激活。随着密钥管理服务器( Key Management Server ,KMS)的引入，这种情况发生了改变，KMS 通过一个特殊许可证密钥进行激活。随后，网络上的计算机会被引导至 KMS 进行激活。

KMS 模式面临的一些挑战包括缺乏身份验证或安全性——任何具有网络访问权限的计算机都可以针对 KMS 自行激活。此外，企业现在被迫仅为 Windows 和 Microsoft Office 的许可维护额外的服务器和基础设施。

Windows 8 和 Windows Server 2012 客户端支持从存储在活动目录中的数据激活。由于激活数据存储在活动目录中，因此不再依赖专用基础设施，并且客户端还必须加入域(因此隐式通过身份验证)才能激活其 Windows 安装。

您可以使用批量激活管理工具 3.0( Volume Activation Management Tool 3.0 ,VAMT)将激活信息发布到林。VAMT 作为 Windows 自动部署工具包( Windows Automated Deployment Kit ,ADK)的一部分提供，可从[此链接](http://bit.ly/WX8xW2)下载。

### 3.6. 总结

本章的目标是介绍作为活动目录( Active Directory ,AD)管理员可用的各种管理工具，以及这些工具的一些优点和局限性。如果您已经使用活动目录一段时间了，那么您很可能用过活动目录用户和计算机( Active Directory Users and Computers ,ADUC)，但您可能还没有看过新的活动目录管理中心( Active Directory Administrative Center ,ADAC)。如果您觉得 Windows Server 2008 R2 中的 ADAC 令人失望，请查看 Windows Server 2012 版本——它已经得到了大幅改进。

除了基本的用户、组和计算机管理工具( ADUC 和 ADAC)之外，我们还介绍了 LDP 和 ADSI Edit，这两个更深入的工具让您可以在更少抽象的层面上操作目录。没有任何 GUI 工具能比 LDP 提供更原始的目录视图。我们还讨论了利用脚本语言(如 Windows PowerShell)的重要性，以及 Microsoft 在活动目录的 PowerShell 功能方面所做的投资。

最后，我们了解了几个重要的外围可管理性投资，即最佳实践分析器( Best Practices Analyzer ,BPA)，它可以分析您的活动目录环境的健康状况，以及基于 AD 的计算机激活，它可以让您在不使用 KMS 服务器的情况下保持加入域的计算机处于激活状态。

---

## 第 4 章 命名上下文与应用程序分区

Active Directory 是一种分布式目录服务，因此需要将目录数据划分为不同的分区。如果不进行划分，林中的每台域控制器都必须复制全部目录数据。按照地理位置或管理需求对数据进行组织，可以避免不必要的复制。域可以视为一个大型目录分区，也称为*命名上下文（Naming Context，NC）*。对于某个域，只有负责该域的域控制器才需要保存其完整的目录数据，而另一些属于整个林的数据，则需要复制到林中的所有域控制器。Active Directory 提供以下三类预定义的命名上下文：

- 每个域的*域命名上下文*( Domain naming context )
- 林的*配置命名上下文*( Configuration naming context )
- 林的*架构命名上下文*( Schema naming context )

每类命名上下文存储不同职责的目录数据。配置命名上下文（Configuration NC）保存林级配置，例如分区引用、LDAP 策略、站点（Site）、子网（Subnet）以及部分应用配置。架构命名上下文（Schema NC）保存对象类和属性的定义。林中各域分别具有自己的域命名上下文（Domain NC），用于保存本域的账户、组、计算机、OU 等对象。命名上下文是逻辑目录分区及复制范围，不意味着每个分区使用独立的数据库文件。

从 Windows Server 2003 开始，Microsoft 扩展了命名上下文机制，支持创建自定义的*应用程序分区（Application Partition）*。应用程序分区可以保存除安全主体（Security Principal）以外的目录对象。它的主要优势在于，管理员能够选择哪些域控制器保存并复制该分区的数据。与域命名上下文不同，应用程序分区的复制范围不受域边界限制。林中运行 Windows Server 2003 或更高版本的域控制器都可以承载应用程序分区的副本，无论它们属于哪个域。

你可以通过查询特定域控制器( Domain Controller ,DC)的 *RootDSE* 条目，检索该域控制器维护的命名上下文( Naming Context )和应用程序分区( Application Partition )列表。你可以打开 LDP 实用工具查看 *RootDSE* 属性。要了解如何查看 *RootDSE* 信息，请参阅侧边栏 使用 LDP 查询 RootDSE。

使用 LDP 查询 RootDSE

*ldp.exe* 随 Windows Server 2008 及更高版本提供，并且是 Windows 2000、XP 和 2003 的支持工具( Support Tools )的一部分。你可以使用 LDP 查看来自任何 LDAP 服务器的原始数据。在本书中，适用情况下我们将利用 LDP。除非另有说明，你应假定我们使用的 LDP 版本是 Windows Server 2012 附带的版本。

RootDSE 是 LDAP 服务器提供的特殊根条目，不属于任何命名上下文。AD DS 通常允许客户端在尚未进行身份验证时读取公开的 RootDSE 信息，但实际可见内容及连接条件仍受服务实现与配置约束。使用 LDP 查看相关信息的步骤如下：

1. 通过运行 *ldp.exe* 启动 LDP。
2. 单击“连接”→“连接”，输入域控制器的名称，然后单击“确定”。图 4-1 显示了连接到端口 389（LDAP 端口）上的域控制器 *k8devdc01*。
3. LDP 将连接到域控制器，并立即显示所有可匿名查看的 *RootDSE* 输出，如图 4-2 所示。

此界面中显示了大量数据，我们此时不会全部介绍。很多信息将在本书中相关时予以介绍。目前我们特别感兴趣的信息是表 4-1 中属性对应的数据。

我们可以看到此林中根域的可分辨名称( Distinguished Name ,DN)（`DC=k8dev01,DC=brianlab,DC=local`）、此域控制器上承载的应用程序分区的 DN（例如 `DC=DomainDnsZones,DC=k8dev01,DC=brianlab,DC=local`），等等。

此输出在编写用于查询 Active Directory 的脚本和程序时尤其有用。通过利用 *RootDSE* 属性，你可以避免在代码中硬编码路径。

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
| `rootNamingContext` | 林根域的域命名上下文( Domain NC )的 DN |

在本章中，我们将逐一介绍这三个预定义的命名上下文，说明每个命名上下文中包含的数据，然后讨论应用程序分区及其示例用法。

#### 补充原理：命名上下文、RootDSE 与全局编录

假设一个林包含根域 example.test 和子域 eu.example.test，并分别部署可写域控制器。配置与架构属于同一个林，两个域却有各自的 Domain NC。每台 DC 保存其本域的完整域目录副本及林级分区；如果 DC 承担全局编录（Global Catalog，GC）角色，还可以保存其他域用于林范围查询的部分副本。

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

例如，连接 eu.example.test 的 DC 时，defaultNamingContext 指向子域，而 rootDomainNamingContext 仍指向林根域。虽然 Schema NC 的 DN 在字符串上包含 Configuration NC 的 DN，但它们是独立的复制分区。

GC 用于定位林中的目录对象，不保证返回其他域对象的所有属性；属性是否进入部分属性集（Partial Attribute Set，PAS），可通过架构中的 isMemberOfPartialAttributeSet 等定义理解。完整属性查询或写入应定位适当的目录服务副本，并遵守相关权限及可写性要求。GC 是 DC 承担的一项服务角色，而不是独立的中央数据库。

参考：[RootDSE](https://learn.microsoft.com/en-us/windows/win32/adschema/rootdse)、[Global Catalog](https://learn.microsoft.com/en-us/windows/win32/ad/global-catalog)、[Including Attributes in the Global Catalog](https://learn.microsoft.com/en-us/windows/win32/ad/attributes-included-in-the-global-catalog)。

### 4.1. 域命名上下文

每个 AD DS 域具有独立的域命名上下文（Domain Naming Context），保存该域的目录数据。分区的根对象称为 NC Head，可用域的 DN 标识，例如 mycorp.com 的域 NC 根为 DC=mycorp,DC=com。本域可写 DC 保存相应可写副本，RODC 保存受其复制规则约束的只读副本；其他域的 GC 可以保存该域的部分副本。分区的根 DN、复制副本所在服务器以及副本是否可写是三个不同概念。

表 4-2列出了域 NC 中的默认顶级容器。请注意，若要使用 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC )管理单元查看所有这些容器，必须选择“视图”->“高级功能”。或者，可以使用 LDP 或 ADSI Edit 浏览所有这些容器。

要启动 ADSI Edit，请依次点击“开始”→“运行”→**`adsiedit.msc`**。

表 4-2. 域命名上下文（Domain NC）的默认顶级容器

| 相对可分辨名称 | 描述 |
| ------------------------------ | ------------------------------------------------------------ |
| `cn=Builtin` | 预定义内置本地安全组的容器。例如，Administrators、Domain Users 和 Account Operators。 |
| `cn=Computers` | 代表成员服务器和工作站的计算机对象的默认容器。您可以使用 *redircmp.exe* 实用工具更改默认容器。 |
| `ou=Domain Controllers` | 代表域控制器的计算机对象的默认组织单位。 |
| `cn=ForeignSecurityPrincipals` | 用于存放占位符对象的容器，这些对象代表域中来自林外部域的组成员。 |
| `cn=LostAndFound` | 孤立对象的容器。孤立对象是在同一复制周期内，在另一个域控制器上已删除的容器中创建的对象。 |
| `cn=Managed ServiceAccounts` | 托管服务账户的容器。托管服务账户是一种特殊类型的安全主体，可以自行轮换密码。有关托管服务账户的详细信息，请参阅第 10 章。 |
| `cn=NTDS Quotas` | 用于存储配额对象的容器，配额对象用于限制安全主体可以在分区或容器中创建的对象数量。 |
| `cn=Program Data` | 供应用程序存储数据的容器，而非使用自定义顶级容器。 |
| `cn=System` | 用于存放各类域配置对象的容器。例如，信任对象、DNS 对象和组策略对象。 |
| `cn=TPM Devices` | 用于存放受信任平台模块（TPM）密钥恢复信息的容器。 |
| `cn=Users` | 用户和组对象的默认容器。您可以使用 *redirusr.exe* 实用工具更改默认容器。 |

### 4.2. 配置命名上下文( Configuration Naming Context ,NC)

配置命名上下文保存林的主要配置信息，其数据会复制到林中的每台域控制器。每台可写域控制器均保存一份可写的配置命名上下文副本。配置命名上下文的根对象是 Configuration 容器，从 DN 的层次结构上看，它位于林根域之下。例如，`mycorp.com` 林的配置命名上下文是 `cn=configuration,dc=mycorp,dc=com`。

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

### 4.3. 架构命名上下文

架构命名上下文（Schema Naming Context，Schema NC）包含代表 Active Directory 所支持的类和属性的对象。架构是在林范围内定义的，因此架构命名上下文会复制到林中的每个域控制器（Domain Controller，DC）。但请回想一下，架构命名上下文**仅**在拥有架构主控 FSMO 角色的域控制器上可写。架构命名上下文的根可以在schema容器中找到，该容器是配置命名上下文（Configuration NC）的子项。例如，在 *mycorp.com* 林中，schema命名上下文位于 `cn=schema,cn=configuration,dc=mycorp,dc=com`。尽管schema容器看起来是配置容器的子项，但它实际上本身就是一个独立的命名上下文。图 4-3 展示了在 ADSI Edit 工具中架构命名上下文与配置命名上下文是如何分离的。




![ADSI Edit view of the Configuration and Schema naming contexts](./image/4.%20Naming%20Contexts%20and%20Application%20Partitions/httpatomoreillycomsourceoreillyimages1663358.webp)


图 4-3. ADSI Edit 中配置与架构命名上下文的视图

为什么不直接将架构数据存储在配置命名上下文中？如第 2 章所述，架构主机（Schema Master）这一 FSMO 角色负责协调架构对象的更新。由于架构定义会影响整个目录的数据结构，因此需要集中控制其修改。依赖新架构定义的目录更新，必须在相应架构变更之后才能得到正确处理。为了在 Active Directory 的复制模型中满足这一要求，系统将架构放在独立的命名上下文中，使其能够独立于其他目录更改进行复制。

与域命名上下文和配置命名上下文不同，架构命名上下文不维护容器或组织单位的层次结构。相反，它是一个包含 `classSchema`、`attributeSchema` 和 `subSchema` 对象的单一容器。`classSchema` 对象定义了不同类型的类及其关联属性。`attributeSchema` 对象定义了作为 `classSchema` 定义一部分使用的所有属性。此外还有一个 `subSchema` 实例，表示 [LDAPv3 RFC](http://www.ietf.org/rfc/rfc2254.txt) 中定义的抽象架构。

> **注意**：第 5 章和第 17 章将更深入地讨论架构。

### 4.4. 应用程序分区( Application Partitions )

应用程序分区使管理员能够在 Active Directory 中创建区域，将数据存储在自行选择的特定域控制器( Domain Controller ,DC)上，而不是域或林中的每个 DC 上。您可以定义哪些域控制器保留每个应用程序分区的副本，这称为副本( Replica )。不受域或站点成员身份的限制，这意味着您可以将林内任何运行 Windows Server 2003 或更高版本的域控制器配置为保留任意应用程序分区副本。现有站点拓扑( Site Topology )将用于自动创建必要的连接对象( Connection Object )，以便在保留应用程序分区副本的服务器之间进行复制。域控制器还将注册必要的服务位置( Service Location ,SRV)记录（第8章中有更详细说明），以便客户端可以使用 DC 定位器进程为应用程序分区找到最佳域控制器，就像为域执行该操作一样。

关于应用程序分区，有几个限制需要注意：

- 应用程序分区不能包含安全主体( Security Principal )，最值得一提的是包括用户、`inetOrgPerson`、组和计算机对象。可以在应用程序分区中创建任何其他类型的对象。
- 应用程序分区中包含的任何对象都不会复制到全局编录( Global Catalog ,GC)。即使保留应用程序分区副本的域控制器同时也是全局编录服务器，该域控制器在全局编录搜索期间也不会返回应用程序分区中的任何对象。
- 应用程序分区中的对象不能移动到该分区之外。这与域中包含的对象不同，域中的对象可以在域之间移动。

应用程序分区的命名方式与域类似。例如，如果直接在 *mycorp.com* 域下创建名为“apps”的应用程序分区，则 DNS 名称为 *apps.mycorp.com*，可分辨名称( Distinguished Name ,DN)为 `dc=apps,dc=mycorp,dc=com`。应用程序分区可以根植于域下（如前一示例所示），也可以嵌套在其他应用程序分区下（例如 `dc=sales,dc=apps,dc=mycorp,dc=com`），或者成为新域树( Domain Tree )的一部分（例如 `dc=apps,dc=local`）。有关创建和管理应用程序分区的详细信息，请参阅侧栏。

创建应用程序分区

应用程序分区( Application Partition )通常使用 *ntdsutil* 实用工具进行管理。借助 *ntdsutil*，可以管理活动目录( Active Directory ,AD)和活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)中的应用程序分区。可执行的操作类型包括创建和删除新的应用程序分区，以及在应用程序分区的副本( Replica )列表中增加和移除域控制器( Domain Controller ,DC)与 AD LDS 实例。

在本示例中，我们将在 *cohovines.com* 域下创建一个名为 `MyPart` 的应用程序分区。该域处于 Windows Server 2008 功能级别( Functional Level )。我们将使该应用程序分区复制到域控制器 *dc01* 和 *dc02*。

以下是创建该应用程序分区所需的步骤：

1. 在命令提示符下，启动 *ntdsutil*。

2. 输入 **`partition management`** 进入分区管理模式。

3. 输入应用程序分区的可分辨名称( Distinguished Name ,DN)以及要在其上创建该分区的服务器：

   

   
```
   create nc "dc=MyAppPart,dc=cohovines,dc=com" dc01.cohovines.com
```


4. 输入 **`quit`** 退出 `partition management` 菜单，然后再次输入 **`quit`** 退出 *ntdsutil*。

以下是添加 *dc02* 副本的方法：

1. 在命令提示符下，启动 *ntdsutil*。

2. 输入 **`partition management`** 进入分区管理模式。

3. 输入 **`connections`** 转到 `connections` 子菜单。

4. 输入 **`connect to server dc02`**。必须始终连接到要添加副本的服务器。

5. 输入 **`quit`** 返回 `partition management` 菜单。

6. 输入以下命名上下文( Naming Context ,NC )副本命令，以将副本添加到 *dc02*：

   

   
```
   add nc replica "dc=MyAppPart,dc=cohovines,dc=com" dc02.cohovines.com
```


7. 输入 **`quit`** 退出 `partition management` 菜单，然后再次输入 **`quit`** 退出 *ntdsutil*。

在 Windows Server 2003 上，应将 *partition management* 命令替换为 *domain management* 命令。其余语法完全相同。

应用程序分区( Application Partition )通常用于存储动态数据,即生命周期有限的数据(有关此方面的更多内容,请参阅存储动态数据一节)。来自 DNS 和动态主机配置协议( Dynamic Host Configuration Protocol ,DHCP)等网络服务的动态数据可以驻留在活动目录( Active Directory ,AD)中的应用程序分区内。这样一来,应用程序便可通过单一方法实现统一的访问方式,进而使开发人员能够将数据写入仅在特定服务器上可用的专用区域,而不必写入会复制到每个域控制器( Domain Controller ,DC)的域分区。事实上,应用程序分区还能让多个版本的 COM+ 应用程序安装并配置在同一台计算机上,从而更经济高效地管理服务器应用程序。

活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)的出现,为管理员提供了另一种选择:在仍使用 Windows 安全机制和身份验证的前提下,将目录数据存储在常规域命名上下文之外。您可以将此类数据放入专用的 AD LDS 实例,而不必放入应用程序分区。这样,您既可将该信息的管理控制权下放给应用程序所有者或其他管理员,又能降低应用程序对域控制器主要网络操作系统( Network Operating System ,NOS)功能造成负面影响的可能性。我们将在第 20 章中详细讨论 AD LDS 的具体内容。

#### 存储动态数据

尽管应用程序分区( Application Partition )使管理员能够更好地控制应用程序数据的复制方式，但数据清理问题依然存在。也就是说，向 Active Directory 添加数据的应用程序，在数据不再需要时，并不总能妥善地将其清除。正因如此，创建动态数据的能力也作为 Windows Server 2003 Active Directory 的一项特性被引入。动态对象( Dynamic Object )是指具有生存时间( Time-to-Live ,TTL)值的对象，该值决定了它们在 Active Directory 自动删除之前能够存续多久。动态对象的生命周期通常相当短暂（即数天或更短）。动态对象的一个示例用法是电子商务网站需要临时存储用户会话信息。由于用户配置文件信息很可能就存放在目录中，因此将通常生命周期较短的基于会话的信息存储在同一存储中可能颇具优势。为动态对象设置的默认 TTL 为 1 天，但可以配置为短至 15 分钟。

> **注意**：默认 TTL 和最小 TTL 可通过修改 `CN=``Directory``Service,``CN=WindowsNT,``CN=Services,``CN=Configuration,``DC=...` 对象的 `ms-DS-``Other-``Settings` 属性中的 `Dynamic``Object``Default``TTL``Seconds` 和 `Dynamic``Object``MinTTL``Seconds` 值来更改。

要创建动态对象，只需在创建对象时将 `dynamicObject` 添加到 `objectClass` 属性中即可。出于安全考虑，Microsoft 特意禁用了将其添加到现有对象的功能。这就是为什么你无法将现有静态对象转换为动态对象。还可以在创建时设置 `entryTTL` 属性，将 TTL 设置为除一天默认值之外的其他值。要防止动态对象被自动删除，可以通过将对象的 `entryTTL` 属性重置为新的 TTL 值（以秒为单位指定的时间）来“刷新”该对象。

> **警告**：动态对象在被删除时不会像普通对象那样被标记为墓碑，它们只是从目录中被移除。由于 TTL 机制允许它们同时从所有域控制器( Domain Controller ,DC )中立即移除，因此无需墓碑。有关墓碑的更多信息，请参阅第 5 章中的在墓碑中保留属性一节。

### 4.5. 小结

本章介绍了如何在较高层面上将对象分组为命名上下文( Naming Context ,NC)和应用程序分区( Application Partition )，并将它们用作复制边界( Replication Boundary )。域 NC 包含特定于域的数据，例如用户、组和计算机。配置 NC 包含林范围的配置数据，例如站点拓扑( Site Topology )对象以及表示命名上下文和应用程序分区的对象。架构 NC 包含所有架构对象( Schema Object )，这些对象定义了数据在 Active Directory 中的结构化和表示方式。

应用程序分区为管理员提供了一种定义自己的对象分组以及后续复制边界的方式。由于应用程序分区能让您更好地控制哪些域控制器( Domain Controller ,DC )复制数据，AD 集成 DNS 区域( AD-integrated DNS Zone )的 DNS 数据存储是使用应用程序分区的经典示例。动态对象( Dynamic Object )允许您创建具有生存时间( Time To Live ,TTL)值的对象。TTL 过期后，Active Directory 会自动删除该对象。

---

## 第 5 章 Active Directory 架构（Schema）

架构（Schema）定义 Active Directory 的数据模型：有哪些对象类、有哪些属性、类能够包含哪些属性，以及对象位置和属性值受到哪些约束。例如，普通用户对象属于 user 类；属性定义规定某项数据的语法、单值或多值等特征，类定义规定属性在对象上的适用性。对于可选的布尔属性，TRUE、FALSE 和属性未设置是不同状态；应用可能对未设置状态定义自己的默认行为，但不能把缺少属性等同于存储了布尔值或 LDAP 的 NULL 值。

Active Directory 的默认架构包含大量类和属性，其中一部分基于标准，另一部分则由 Microsoft 根据自身需求定义。每个新的 Active Directory 版本都可能更新默认架构。此外，Active Directory 架构本身可以扩展，管理员可以根据需要添加自定义类或属性。实际操作中，扩展架构并不困难；真正需要仔细考虑的是如何设计要加入的更改。第 17 章将讨论架构设计问题，本章则侧重介绍理解架构所需的基础知识。

### 架构版本

Microsoft 发布 AD DS 默认架构更新时，架构 NC 根对象的 objectVersion 属性用于表示相应的架构版本。表 5-1 保留原书出版时的版本记录。这里的版本号不同于域功能级别、林功能级别或任意自定义架构对象的版本。

普通自定义架构扩展不会自动改变这一默认架构版本号。因此 objectVersion 可用于识别相应的 Microsoft 默认架构版本，但不能完整反映林中所有扩展，也不能单独判断各 DC 的操作系统版本或域、林功能级别。

可以使用命令行工具 *adfind* 查询架构版本：

~~~
adfind -schema -s base objectVersion
~~~

表 5-1. Active Directory 默认架构版本

| 架构版本 | 发布版本 |
| --- | --- |
| 13 | Windows 2000 |
| 30 | Windows Server 2003 |
| 31 | Windows Server 2003 R2 |
| 39 | Windows Server 2008 Beta 架构[a] |
| 44 | Windows Server 2008 |
| 47 | Windows Server 2008 R2 |
| 56 | Windows Server 2012 |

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

为此，X.500 标准定义了对象标识符（Object Identifier，OID），用于唯一标识每个架构对象。OID 由两部分组成：

- 第一部分表示该对象在 X.500 树形结构中的分支路径。
- 第二部分用于唯一标识该分支下的具体对象。

OID 使用整数表示各级分支和对象。例如：

~~~
1.3.6.1.4.1.3385.12.497
~~~

这个 OID 唯一标识分支 `1.3.6.1.4.1.3385.12` 下的对象 `497`。该分支本身又位于 OID 为 `1.3.6.1.4.1.3385` 的分支之下，依此类推。

> **注意**：OID 编号中的每个分支也都有对应的名称。例如，点分表示法 `1.3.6.1.4.1` 等价于 *iso.org.dod.internet.private.enterprise*。这些名称对本书讨论 Active Directory 的内容没有实际帮助，因此不再展开介绍。

这种编号方式沿用至今，也用于 Active Directory 架构。若要创建自定义架构对象，组织需要先获得一个唯一的 OID 分支，再以此作为根节点，根据自身需要在其下创建更多分支和叶节点。

互联网号码分配机构（Internet Assigned Numbers Authority，IANA）维护着主要的根分支集合。IANA 将自身描述为“为互联网协议分配唯一参数值的中心协调机构”，并对其职责作出如下说明：

> IANA 由互联网协会（Internet Society，ISOC）和联邦网络委员会（Federal Network Council，FNC）特许成立，作为信息交换中心，负责分配和协调众多互联网协议参数的使用。由互联网工程任务组（Internet Engineering Task Force，IETF）及其指导组（Internet Engineering Steering Group，IESG）定义的互联网协议套件包含众多参数，例如互联网地址、域名、自治系统编号（用于某些路由协议）、协议号、端口号、管理信息库对象标识符（包括私有企业编号）以及许多其他参数。互联网社区对互联网协议的普遍使用，要求这些参数字段中使用的特定值必须唯一分配。IANA 的任务是按请求进行这些唯一分配，并维护当前已分配值的注册表。IANA 位于南加州大学（University of Southern California，USC）的信息科学研究所（Information Sciences Institute，ISI），并由该研究所运营。

IANA 网站位于 [iana.org](http://www.iana.org/)。

组织可以直接向 IANA 申请 OID 命名空间，也就是一个根 OID 编号，并在其下创建自己的分支。这类编号称为企业编号（Enterprise Numbers）。完整的企业编号列表可在 [iana.org](http://bit.ly/Z9H9pk) 查看；每当有新的编号分配时，该列表都会更新。

在该列表中可以看到，IANA 使用的根节点为 `1.3.6.1.4.1)。继续查看列表，会发现 Microsoft 获得了该树下的 `311` 分支，因此 Microsoft 的企业 OID 命名空间为 `1.3.6.1.4.1.311`。列表中还会列出各编号对应的联系人电子邮件地址，因此可以查询某个组织是否已经获得企业编号。拥有 X.500 目录或开发过简单网络管理协议（Simple Network Management Protocol，SNMP）管理信息库（Management Information Base，MIB）的大型组织，很可能已经获得了 OID。

> **注意**：除了企业编号（Enterprise Number），组织还可以获得特定国家或地区分配的 OID。是否注册了企业编号，与是否拥有国家或地区级别的 OID 命名空间是两回事。如果在企业编号列表中找不到某家公司，并不意味着该公司没有可用的 OID 命名空间。

例如，Microsoft 已获得企业编号 `1.3.6.1.4.1.311`，但其所有新的架构类都使用美国分配的 OID 命名空间 `1.2.840.113556` 作为根。`1.2.840` 这一部分专门分配给美国。也就是说，Microsoft 拥有两个可用的 OID 命名空间，但选择只使用美国分配的命名空间。

如需申请企业编号，可以填写 [IANA 在线申请表](http://pen.iana.org/pen/PenApplication.page)。如果该 URL 发生变化，也可以从 IANA 主页导航到相应表格。

Microsoft 过去曾根据客户请求分配唯一的 OID 命名空间，但现在已不再提供这项服务。取而代之的是，Microsoft 提供了一个脚本，每次运行时都会生成一个在统计意义上唯一的 OID 分支。该脚本可从 http://go.microsoft.com/fwlink/?LinkId=100725 获取。虽然使用脚本生成编号是一种可行方案，但最佳实践仍然是申请一个全球唯一的 OID 命名空间，并从该命名空间分配 OID。

组织获得 OID 命名空间后，可以根据自身需求，在根节点下创建分支和叶节点。例如，可以不创建任何中间分支，直接从根节点开始为每个新对象分配递增整数；也可以先创建一组从 1 开始编号的分支，再让每个分支分别对应一类对象或属性。按照后一种方式，第三个分支下的第五个对象，其 OID 就会以 `3.5` 结尾。图 5-1 展示了一个组织规划 OID 命名空间结构的示例。

> **警告**：在 Active Directory 架构中，OID 命名空间任意部分的取值范围都是 1 至 268,435,455，即从 (2^0) 到 (2^{28}-1)。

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


### 5.2. 属性（attributeSchema 对象）

类信息作为名为 `classSchema` 的类的实例存储在 Active Directory 中,同样,属性由名为 `attributeSchema` 的类的实例来表示。与所有对象一样,`attributeSchema` 类包含若干属性,在指定新实例时可以设置这些属性。`attributeSchema` 类从名为 `top` 的类继承属性。不过,`top` 的大多数属性在此并不相关。`attributeSchema` 类的所有属性均已在此[站点](http://bit.ly/Y1LQie)中记录。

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

### 5.3. 属性特性

属性的若干特性对属性的使用和功能具有重大且多样的影响。在此，我们将对修改schema( Schema )时需要理解的几个属性提供更为详尽的信息。

#### 属性语法

属性的语法（Attribute Syntax）规定了属性能够保存哪一类数据。具有编程经验的读者可以将其理解为数据类型（Data Type）。与类和属性的架构定义不同，AD 支持的语法本身并不是目录中的对象，而是由 Microsoft 在目录服务的实现中预先定义的。因此，向架构添加属性时，只能从这些已定义的语法中选择。

创建属性时必须指定其语法。表 5-3 列出了 22 种语法及其名称（括号中为别名）。在 Active Directory 中，语法由对象标识符（OID）和 OM 语法（OM Syntax）等信息描述，对应架构属性 `attributeSyntax` 和 `oMSyntax`。由于 Microsoft 扩展了 X.500 原有的语法体系，不同语法可能共享同一个 OID，因而不能只凭 OID 判断数据类型；某些对象类型还需要结合 `oMObjectClass` 进行区分。设置这些值时，应以受支持的语法定义为准。

表 5-3. 语法定义

| 语法                                 | OID      | OM 语法 | 描述                                                         |
| ------------------------------------ | -------- | --------- | ------------------------------------------------------------ |
| 地址( Address )                      | 2.5.5.13 | 127       | 由系统内部使用。                                             |
| 布尔值( Boolean )                    | 2.5.5.8  | 1         | 真或假。                                                     |
| 不区分大小写的字符串( Case-Insensitive String ) | 2.5.5.4  | 20        | 不区分大写与小写的字符串。                                   |
| 区分大小写的字符串( Case-Sensitive String ) | 2.5.5.3  | 27        | 区分大写与小写的字符串。                                     |
| 可分辨名称( Distinguished Name ,DN)  | 2.5.5.1  | 127       | Active Directory 中对象的完全限定域名( Fully Qualified Domain Name ,FQDN)。 |
| DN-Binary                            | 2.5.5.7  | 127       | 包含二进制值和 DN 的八位字节字符串。格式:*B:<字符数>:<二进制值>:<对象 DN>*。 |
| DN-String                            | 2.5.5.14 | 127       | 包含字符串值和 DN 的八位字节字符串。格式:*S:<字符数>:<字符串值>:<对象 DN>*。 |
| 通用时间( Generalized-Time )         | 2.5.5.11 | 24        | ASN1.1 时间格式,例如 20040625234417.0Z。                     |
| 整数(枚举)( Integer (enumeration) )  | 2.5.5.9  | 10        | 32 位数字。                                                  |
| 整数( Integer )                      | 2.5.5.9  | 2         | 32 位数字。                                                  |
| 大整数( Large Integer )              | 2.5.5.16 | 65        | 64 位数字。                                                  |
| NT 安全描述符( NT Security Descriptor ) | 2.5.5.15 | 66        | 安全描述符( Security Descriptor ,SD)。                      |
| 数字字符串( Numeric String )         | 2.5.5.6  | 18        | 由数字构成的字符串。                                         |
| 对象标识符( Object ID )              | 2.5.5.2  | 6         | 一个 OID。                                                   |
| 八位字节字符串( Octet String )       | 2.5.5.10 | 4         | 字节字符串。                                                 |
| 可打印字符串( Print Case String ,IA5-String ) | 2.5.5.5  | 22        | 常规的可打印字符串。                                         |
| 可打印字符串( Print Case String ,Printable-String ) | 2.5.5.5  | 19        | 常规的可打印字符串。                                         |
| 副本链接( Replica-Link )             | 2.5.5.10 | 127       | 复制信息。                                                   |
| SID                                  | 2.5.5.17 | 4         | 安全标识符( Security Identifier ,SID)。                     |
| 未定义( Undefined )                  | 2.5.5.0  | 不适用    | 不是有效的语法。                                             |
| Unicode                              | 2.5.5.12 | 64        | 宽字符串。                                                   |
| UTC 时间( UTC-Time )                 | 2.5.5.11 | 23        | 自 1970 年 1 月 1 日以来经过的秒数。                         |

其中多数语法与常见的编程数据类型相对应。如果不确定新属性应该使用哪种语法，可以查看用途相近的现有属性。例如，`userPrincipalName` 的 `attributeSyntax` 为 2.5.5.12，`oMSyntax` 为 64，由此可知它保存的是 Unicode 字符串。

#### systemFlags

`systemFlags` 属性是一个常被忽视但很重要的属性。它是一个位掩码( Bit Mask )，表示应如何处理该属性。有关位掩码的更多信息，请参见即将出现的边栏如何使用位掩码。每当微软更新目录服务二进制文件时，都可以定义新的位值。`systemFlags` 属性既配置在属性和类的schema( Schema )定义上，也配置在整个林( Forest )中的任何实例化对象上。这可能令人困惑，但该属性中的各个位可能表示不同的含义，具体取决于该属性所应用到的对象。表5-4仅列出了 `attributeSchema` 和 `classSchema` 对象上 `systemFlags` 的值。有效 `systemFlags` 设置的完整列表可在[此链接](http://bit.ly/Yu8rjU)获取。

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

掩码( Mask )是计算机科学中的一个基本概念，而最常见的掩码类型也许就是位掩码( bit mask )。Active Directory 中有相当多的属性实际上都是位掩码。位掩码是一系列二进制值，通常表示一组设置。位掩码可能会让管理员感到困惑，因为它们有时以十进制数字的形式显示，而实际数据却是一系列位(二进制数据)。

让我们来看下面的位掩码，它描述了一组非常有限的动物：

| 描述         | 存活 | 哺乳动物 | 鸟类 | 猫  | 狗  | 鹦鹉 | 老虎 | 猴子 |
| ---------------------- | ----- | ------ | ---- | ---- | ---- | ------ | ----- | ------ |
| 位编号             | 0     | 1      | 2    | 3    | 4    | 5      | 6     | 7      |
| 位                    | 0     | 1      | 0    | 0    | 0    | 0      | 0     | 1      |
| 十进制表示 | 1     | 2      | 4    | 8    | 16   | 32     | 64    | 128    |

在此例中，我们设置了必要的位，以描述一只当前未存活的猴子。该掩码的二进制表示为 `01000001`，十进制为 `130`(2 + 128)。每一位都表示动物的一种不同特征。为了完整描述这只猴子，需要设置两个位。

现在，如果这只猴子尚未进入生产流程，我们甚至可能不会有一个表示这种状态的猴子掩码；因此，一旦猴子出生，我们就需要更新掩码以反映其“存活”状态(亦即值为 1 的位)。为此，需要执行二进制 OR 运算，这相当于加法：




```
01000001 OR 10000000 = 11000001 (01000001 + 10000000)
```


可以使用 Windows 计算器中的科学型视图来执行二进制算术运算。新的十进制表示为 `131`。

这看起来可能很简单；然而，管理员在修改位掩码属性时，常常会犯一个错误：用另一个十进制值替换管理工具中显示的十进制值。这样做时，可能会无意中丢失或添加数据。例如，假设你正在更新猴子的掩码以表示其存活状态，却复制了一只存活鹦鹉的十进制值——你会将存活猴子的掩码替换为 `37`，这样就会把猴子描述成鹦鹉。

这里的寓意是：应始终将位掩码视为二进制数据，并据此进行修改。

##### 构造属性( Constructed Attributes )

大多数属性直接存储在 Active Directory 数据库中。构造属性则例外，它们由目录服务( Directory Service )处理，以提供特殊功能。这种功能涵盖的范围很广，从大致告知某容器类型对象下直接包含多少对象（`msDS-Approx-Immed-Subordinates`），到告知在给定对象下可实例化的对象类型（`possibleInferiors`），再到告知对给定对象拥有写入访问权限的属性（`allowedAttributesEffective`），以及许多其他内容。这些属性因其特殊性，有一些规则需要了解：

- 构造属性不会被复制。它们由每个目录实例分别构造。
- 构造属性不能用于服务器端排序( Server-Side Sorting )。
- 构造属性通常不能用于查询。`aNR` 属性在此是例外，因为它用于构造特殊的模糊名称解析( Ambiguous Name Resolution ,ANR )查询。ANR 在模糊名称解析一节中有所介绍。
- 在某些情况下，由于构造属性的计算开销，可能需要使用基本范围查询( Base Scope Query )来检索某些构造属性；例如，`tokenGroups` 只能通过基本范围查询返回。

##### 类别 1 对象( Category 1 Objects )

类别 1 对象是活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS )或 Active Directory 附带的属性和类的子集。它们使用特殊的位标志进行标记，以便 Microsoft 可以跟踪它们，并防止它们受到某些类型的修改。

#### schemaFlagsEx

`schemaFlagsEx` 属性自 Windows 2000 起便已存在，但直至 Windows Server 2008 才得以启用。该属性旨在容纳用于进一步定义属性特性的标志位。目前该位掩码中仅实现了一个标志，详情见表 5-5。

表 5-5. schemaFlagsEx 的值

| 位编号 | 值     | 描述                                                         |
| ------ | ------ | ------------------------------------------------------------ |
| 1      | 1 (0x1) | 将属性标记为关键属性。无论 `searchFlags` 属性第十位的值为何，关键属性均不可添加至过滤属性集中。 |

#### searchFlags

`searchFlags` 属性是另一个位掩码，它最广为人知的用途是控制索引，但其作用远不止于此。顾名思义，`searchFlags` 与 `systemFlags` 类似，都是一系列位，表示应如何处理属性。与 `systemFlags` 不同，`searchFlags` 仅在schema属性定义上设置。有关所有值，请参见 表 5-6。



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
| 9          | 256 (0x0100) | 从不审核对此属性的更改。此标志是 Windows Server 2008 中的新增标志。审核相关内容参见第 16 章。 |
| 10         | 512 (0x0200) | 将此属性包含在只读域控制器( Read-Only Domain Controller ,RODC)筛选属性集中。RODC 和筛选属性集参见第 9 章。 |

##### 索引属性( Indexed Attributes )

属性索引( Attribute Indexing )可用于提升查询性能。当对属性编制索引时，其值会按排序顺序放入一个特殊表中，这样使用该属性的查询只需查看目录中所有信息的一个子集即可完成。所创建索引的类型可以通过在 `searchFlags` 属性中配置的其他位标志进行修改。关于索引，有几点需要了解：

- 对索引属性执行按位操作的查询会降低索引的效用。按位操作无法直接在索引表中查找，必须枚举并测试索引中的整个值集。按位查询是指查询位掩码的查询（例如 `systemFlags` 或 `userAccountControl` 属性）。

- 包含对索引属性进行逻辑非（NOT）的查询会使索引无法用于该部分查询。对属性进行逻辑非操作需要枚举搜索范围内的所有对象，以确定哪些对象不具有该属性，或者哪些对象应用了不允许受信者查看属性值的权限。

- 链接属性( Linked Attribute )是隐式索引的。如果修改该标志，由于隐式索引行为，将不会产生任何效果。

- 人们常认为，对于具有多值或非唯一值的属性，无法构建索引或索引无法很好地工作。这种观点是错误的。在最初的 Active Directory 测试版中，曾对多值和非唯一值存在顾虑，但围绕这些问题已经得到解决。这个话题最常针对 `objectClass` 属性提出，并被说成是 Microsoft 在 Windows Server 2008 之前默认不对该属性编制索引的原因。

  如果在林( Forest )中安装了 Exchange Server 2007 schema扩展( Schema Extension )，则 `objectClass` 会作为此schema扩展的一部分编制索引。

Windows Server 2008 及更高版本的域控制器( Domain Controller ,DC)会实现一种特殊行为：无论 Active Directory 中的 `searchFlags` 设置如何，默认都会为 `objectClass` 建立索引。请注意，这被视为一种特殊行为，因为一旦导入 Windows Server 2008 或更高版本的schema扩展( Schema Extension )，该属性在 Windows 2000 或 Windows Server 2003 域控制器上不会建立索引；但是，在任何更高版本的 DC 上，该属性都会建立索引。这可能会导致随机选择域控制器使用的应用程序出现性能差异。你可以考虑在应用 Windows Server 2008 或更高版本的schema更新时为 `objectClass` 建立索引，这样在引入更高版本的域控制器后，整个企业中就会获得一致的 LDAP 查询体验。

虽然为属性建立索引通常可以显著提高 LDAP 查询性能，但务必认识到索引也会占用磁盘空间。为目录对象中很大比例都填充了值的属性添加索引，可能会占用大量磁盘空间。

生成索引期间，域控制器性能也会受到影响。索引数据不会复制，因此林( Forest )中的每个域控制器在检测到必须创建新的属性索引时，都必须构建自己的索引副本。创建索引的速度取决于必须建立索引的数据量，以及域控制器运行所在的硬件。

Windows Server 2012 DC 支持*延迟索引( Deferred Indexing )*这一概念。启用延迟索引后，DC 不会立即开始索引生成过程，而是直到其重新启动或发出 `UpdateSchemaNow` LDAP 请求时才会生成索引。若要启用延迟索引，必须修改林的 `dsHeuristics` 值，使第 19 个字节等于 `1`。有关编辑 `dsHeuristics` 属性的更多信息，请参阅第 16 章。

##### 模糊名称解析( Ambiguous name resolution ,ANR )

*模糊名称解析*(ANR) 用于通讯簿查找。它允许将单个小型查询扩展为搜索管理员希望搜索的任意多个字段，这样用户只需输入一条信息，就有望找到与其感兴趣的值相关的所有可能“命中项”。当提交诸如 `(anr=Joe Richards)` 这样的 ANR 查询时，活动目录查询处理器( Active Directory Query Processor ) 会将这个简单筛选器扩展为更复杂的 OR 通配符筛选器，其中包含所有标记为 ANR 集的一部分的属性。在安装了 Exchange Server 2010 的 Windows Server 2012 Active Directory 上，指定的筛选器会将这个简单查询扩展为：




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


如你所见，一个非常简单的查询可以迅速扩展成一个非常大的查询。因此，应避免添加额外的 ANR 属性。



##### 在墓碑( tombstone )中保留属性

对象被删除（亦称*墓碑化*( tombstoned )）时保留的属性，是通过 `searchFlags` 设置与一些硬编码的内部功能共同配置的。*保留在墓碑中*( preserve on tombstone ) 的 `searchFlags` 设置可由管理员配置，因此他们可以选择向墓碑对象上保留的内容中添加更多属性。允许目录在墓碑对象上保留的属性越多，在对象重新激活后必须通过其他方式恢复的属性就越少。但是，如果你的林启用了活动目录回收站( Active Directory Recycle Bin )，则在墓碑上保留额外值就没有意义，因为一旦启用回收站，就无法重新激活墓碑。

遗憾的是，即使设置了正确的 `searchFlags` 位，也并非所有属性都能成功添加到墓碑中。最明显的例子是链接属性( linked attributes )，例如组成员身份。目录对链接属性的处理方式不同，因此无法强制保留它们。如果将链接属性配置为要保留，Active Directory 将直接忽略该设置。

有关墓碑和活动目录回收站的详细信息，请参阅第 18 章。

##### 子树索引( Subtree Index )

创建此索引可以显著提高使用特定属性作为排序键的任何虚拟列表视图( Virtual List View ,VLV )操作的效率。它还能防止一个常见故障，该故障会导致 VLV 查询在较大的目录中因“关键扩展不可用”错误而终止。默认情况下，处理 VLV 查询时，目录会执行查询并将结果集存储在一个称为“临时表”的特殊内部表中，以便进行排序。该表的大小可变，但不得超过默认查询策略中`MaxTempTableSize`设置所指定的值。默认情况下，该设置的值为10,000条记录。如果查询结果集超出当前临时表的大小，您将收到“关键扩展不可用”错误，而不是结果。启用子树容器索引可使 AD 避免使用临时表，从而显著提高性能并避免超出临时表大小的问题。

##### 元组索引( Tuple Index )

创建索引时，它会针对直接查找以及(如果属性语法支持)尾部通配符(例如`(name=joe*)`)进行优化。如果使用中间查询——即在字符串末尾以外的任何位置使用通配符的查询，例如`(name=*oe)`——性能往往不太理想。通常情况下，这没有问题，但在某些重要应用程序因中间查询性能不佳而受到严重影响的情况下，您可以考虑为该属性启用元组索引。这与启用普通索引类似；您只需在属性的`searchFlags`掩码上启用另一位，以指定应创建元组索引。

元组索引被视为一种开销较大的索引，它会使 Active Directory 数据库( *ntds.dit* )的大小比“普通”索引增加更多。此外，新属性插入性能也会受到轻微影响。对于单个属性插入，这种性能影响不会很明显，但如果一次性更新大量属性，性能影响可能会更加明显。

##### 机密性

Windows Server 2003 Service Pack 1 为 `searchFlags` 属性定义了一个新位：机密属性( Confidential Attribute )标志。任何启用了此标志的属性，若要由受信者( Trustee )查看，都需要两项权限（*受信者*是被授予权限的安全主体( Security Principal )）：受信者需要对该属性具有读取属性( Read Property )和控制访问( Control Access )权限。此功能主要用于保护敏感的用户属性，例如社会安全号码( Social Security Number ,SSN)和其他个人信息。默认情况下，只有管理员( Administrators )和帐户操作员( Account Operators )对所有用户对象拥有完全控制权限，这意味着他们能够查看任何机密属性。任何其他对用户对象拥有完全控制权限的人也将能够查看机密数据，因此，这是不应在目录中授予不必要权限的又一个原因。如果域中的域控制器( Domain Controller ,DC )（或者林中的全局编录( Global Catalog ,GC )，如果你处理的是部分属性集( Partial Attribute Set ,PAS )中的属性）未运行 Windows Server 2003 Service Pack 1 或更高版本，那么任何标记为机密的属性在这些域控制器或全局编录上仍可在没有特殊访问权限的情况下查看。

机密属性功能是作为针对 Active Directory 当前安全模型中存在的问题的一种变通方法而添加的。遗憾的是，Active Directory 中的对象上存在大量显式的读取属性授予权限，这些权限极难覆盖。借助这个新标志，即使存在所有默认授予权限，你也可以介入并快速拒绝对某个属性的访问。

这项新功能在 Active Directory 社区中受到热烈欢迎，直到管理员开始意识到，Microsoft 有意限制了该功能的适用范围，不允许将类别 1 属性( Category 1 Attribute )设置为机密。类别 1 属性是默认 AD schema( Schema )中定义的许多属性，而该属性列表中包含许多你可能希望设为机密的属性，例如电话号码、地址、员工 ID 等。其意图似乎只是为 AD 管理员提供一种方法，以便更好地保护他们通过schema扩展( Schema Extension )添加到目录中的自定义属性。对于坚持使用默认schema的公司来说，这一限制极大地降低了此功能的实用性。

> **警告**：严禁修改 `searchFlags` 以在 Category 1 属性上启用机密性。如果尝试更改这些属性之一的 `searchFlags` 以设置机密标志，将收到错误消息。

所有活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS) 基本schema对象上的默认安全描述符配置为没有显式访问控制项( Access Control Entries ,ACEs)。结果是，在对象实例化时，对象上几乎没有显式的读取属性( Read Property ) 授予权限，这意味着您可以更轻松地使用继承的拒绝权限来保护属性，而无需依赖机密属性功能。

接下来，我们需要讨论 Microsoft 从 Windows Server 2003 Service Pack 1 开始提供的用于管理对机密属性访问的工具。答案很简单：*无*。为了授予受信者查看对象上特定机密属性的能力，需要将具有针对该特定属性的控制访问( Control Access ) 权限的授予 ACE 添加到对象的访问控制列表( Access Control List ,ACL) 中。

可用于分配权限的图形用户界面( Graphical User Interface ,GUI) 工具不仅无法分配此类型的权限，而且即使其他工具授予了该权限，它们也无法显示该权限。命令行工具 *dsacls.exe* 只是稍好一些；它可以显示权限，但无法授予权限。GUI 和 *dsacls.exe* 工具能做到的最好的事情是为对象分配完全控制，或者为对象分配 *所有* 控制访问权限，但如果您希望仅授予完成工作所需的最小权限，那么这两种方法都不是最佳选择。

Windows Server 2008（及更高版本）的远程服务器管理工具( Remote Server Administration Tools ,RSAT) 附带的 LDP 版本能够正确修改 ACL，是管理对机密属性访问的最佳方式。即使您的林未运行 Windows Server 2008 或更高版本，您也可以使用此版本的 LDP。有关修改对象 ACL 的详细信息，请参阅 第 16 章。

##### 属性更改审核

从 Windows Server 2008 开始,相较于其早期版本,审核基础结构已进行了大幅更新。在 Windows 2000 和 Windows Server 2003 中,只有一项域范围的目录服务审核设置,称为“审核目录服务访问”。启用此设置后,所有目录服务审核事件都将被启用。在繁忙环境中,这样做的后果是事件日志中产生大量安全审核流量,以至于很容易变得难以管理,因此启用该设置并不切实际。

Windows Server 2008 及更高版本的域控制器( Domain Controller ,DC)将目录服务审核划分为四个子类别:

- 目录服务访问( Directory Service Access )
- 目录服务更改( Directory Service Changes )
- 目录服务复制( Directory Service Replication )
- 详细目录服务复制( Detailed Directory Service Replication )

我们目前特别关注的是目录服务更改子类别。我们将在第 16 章中更详细地讨论新的审核基础结构。

默认情况下,所有属性更改都会继续按*系统访问控制列表*( System Access Control List ,SACL)的要求接受审核。不过,为控制噪音,您可以在属性的 `searchFlags` 掩码上设置位 9,以禁用该属性的所有更改审核。Windows Server 2008 GUI 工具并未提供一种便于设置此位的交互式方法。有关设置此位的说明,请参阅紧接着的侧栏。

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

筛选属性集是 Windows Server 2008 Active Directory 中新增的只读域控制器( Read-Only Domain Controller ,RODC )功能的一部分。RODC 可以配置为不复制 Active Directory schema( Schema )中的某些属性。第 9 章对 RODC 进行了深入讨论;不过,我们将在此处结合筛选属性集简要讨论 RODC。

RODC 的设计理念是:默认情况下,运行 RODC 的服务器被视为已遭入侵。因此,有些属性我们可能不希望存储在 RODC 上,因为它们可能包含敏感信息。例如,包含应用程序特定机密的schema扩展、社会安全号码等机密数据,等等。

你可以应用侧栏控制属性更改审核中所示的过程,以控制属性是否包含在筛选属性集中。应切换位 `0x200`,而不是位 `0x100`。

> **警告**：不能将 `schemaFlagsEx` 属性中定义为关键属性的特性包含在筛选属性集中。

#### 属性集与 attributeSecurityGUID

属性集( Property Set )将在第 16 章讨论 Active Directory 安全性时介绍。这里之所以提及,是因为属性集的创建、修改和标识都涉及schema分区( Schema Partition )。属性集的部分信息保存在配置容器( Configuration Container )的 `cn=extended-rights` 子容器中,其余信息则保存在schema中。

属性集在 `cn=extended-rights` 子容器中定义为 `controlAccessRight` 对象。`controlAccessRight` 对象有两个属性将其与schema关联起来。第一个是 `appliesTo` 属性,第二个是 `rightsGuid`。`appliesTo` 属性是属性集所适用的 `classSchema` 对象的 `schemaIDGUID` 属性的字符串表示形式。`rightsGuid` 则是标记在 `attributeSchema` 对象的 `attributeSecurityGUID` 属性上的二进制 GUID 的字符串表示形式,用于将这些对象标识为该属性集的成员。

#### 链接属性

链接属性（Linked Attribute）用于表示目录对象之间的关联，由正向链接（Forward Link）和反向链接（Back Link）组成。AD 支持以 `attributeSyntax` 为 `2.5.5.1`、`2.5.5.7` 或 `2.5.5.14` 的属性作为正向链接，与语法为 `2.5.5.1` 的反向链接配对。典型例子是组的 `member` 属性和成员对象的 `memberOf` 属性：前者记录成员关系，后者由目录服务根据相应的正向链接维护。

两个 `attributeSchema` 对象通过各自的 `linkID` 建立配对关系。链接 ID 在架构中必须唯一。正向链接使用正偶数，反向链接使用该正向链接 ID 加一所得的正奇数。链接关系必须在首次定义属性时建立。

虽然理论上可以自行分配一对不冲突的 `linkID`，但强烈建议让目录服务自动分配。自动分配方式不适用于需要兼容 Windows 2000 的架构扩展；原书给出的历史做法是通过 [schemreg@microsoft.com](mailto:schemreg@microsoft.com) 申请唯一的链接 ID。

为了自动生成链接 ID 对，您必须遵循以下四个步骤：

1. 创建正向链接属性，并将 `linkID` 属性填充为值 `1.2.840.113556.1.2.50`。
2. 重新加载schema缓存。
3. 创建反向链接属性，并将 `linkID` 属性填充为在步骤 1 中创建的正向链接属性的 `lDAPDisplayName`。
4. 重新加载schema缓存。

#### MAPI 标识符( MAPI ID )

在 Exchange 全局地址列表( Global Address List ,GAL)中显示的任何属性( Attribute )都必须具有在 Active Directory 中定义的 MAPI ID。为属性定义 MAPI ID 后（方法是将其存储在 `attributeSchema` 对象的 `mAPIId` 属性中），Exchange 管理员便可以使用详细信息模板编辑器( Details Template Editor )（如图 5-5 所示）将该属性添加到通讯簿。MAPI ID 的缺点在于没有负责颁发 MAPI ID 的中央机构，因此可能会出现冲突。幸运的是，如果schema主机( Schema Master )运行的是 Windows Server 2008 或更高版本，则 AD 在创建新属性时可以自动生成 MAPI ID。若要利用自动生成 MAPI ID 的功能，请按以下步骤操作：

1. 创建新属性，并将 `mAPIId` 属性的值设置为 `1.2.840.113556.1.2.49`。
2. 重新加载schema缓存。

AD 将在 `61,440` 和 `65,520` 之间分配下一个可用的 MAPI ID。

![The details Template Editor](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663363.png.webp)

图 5-5. 详细信息模板编辑器

> **注意**：如果尝试创建新属性并显式指定保留范围 `61,440` 到 `65,520` 内的 MAPI ID，则 AD 将返回“Will not perform”错误。

### 5.4. 类( classSchema 对象)

schema类( Schema Class )定义为 `classSchema` 类的实例。`classSchema` 类属性的完整列表可通过[此链接](http://bit.ly/11l2Y1u)获取。

#### 对象类类别( Object Class Category )与继承

类( Class )的特殊之处在于可以相互继承。例如，假设我们希望在schema( Schema )中存储两种新类型的对象，分别表示营销用户和财务用户。这两个用户都需要现有 `user` 类的所有属性( Attribute )作为基础。不过，财务用户需要三个特殊属性，而营销用户需要七个。两个用户所需的额外属性没有任何共同之处。在此示例中，我们可以创建一个 `marketing-user` 类、一个 `finance-user` 类以及 10 个各不相同的新属性。但是，不必逐个指定 `marketing-user` 和 `finance-user` 类拥有原始 `user` 类的每个属性，我们只需将每个新类的 `subClassOf` 属性设置为 `user`，以指定这些新类继承自 `user` 类。这样，两个新类都会继承 `user` 类拥有的每一个属性。然后，我们可以向每个类添加额外的属性，从而得到两个新类。此示例概述见图 5-6。

![Marketing and finance subclasses](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663364.webp)

图 5-6. 营销和财务子类

你可以将 Active Directory schema视为树状结构：多个类从顶部的一个基类向下分支或继承，而该基类具有所有对象一开始就需要的属性。不出所料，这个类称为 `top`，最初定义在 X.500 规范中。有些类直接继承自 `top`，而另一些类则位于树中更靠下的位置。在这种布局中，每个类可能只有一个父类，但每个类也可以从其他类继承属性。之所以可行，是因为可以创建三类 `classSchema` 对象，也称为 `objectClassCategory`：

- **结构型( Structural )**

  如果某个类为结构型，则可直接在 Active Directory 中创建其类型的对象。`user` 类和 `group` 类是结构型类的示例。

- **抽象型( Abstract )**

您可能需要创建一个继承自其他类并具有特定属性的类，但您永远不需要直接创建该类的实例。这种类称为*抽象*类( abstract class )。抽象类可以继承自其他类，并且可以直接在其上定义属性。抽象类与结构类( structural class )的唯一区别在于，无法在 Active Directory 中创建抽象类的实例对象。如果您熟悉面向对象编程语言，那么 Active Directory 中的抽象schema类( abstract schema class )类似于编程语言中的抽象类。

- **辅助类( auxiliary class )**

  辅助类用于存储其他类可以继承的属性集。辅助类是一种让结构类和抽象类继承属性集合的方式，这些属性不必直接在类自身内部定义。辅助类主要是一种分组机制。

X.500 规范指出，辅助类不能从结构类继承，而抽象类只能从另一个抽象类继承。

> **注意**：为符合 X.500 标准，`objectClassCategory` 实际上有四种类型。虽然 1993 年的 X.500 规范要求将对象归类为结构类( structural )、抽象类( abstract )或辅助类( auxiliary )之一，但 1993 年之前使用 1988 版规范定义的对象不必遵循这些类别。此类对象没有对应的 1993 类别，因此在schema( Schema )中定义为具有一种称为 *88-Class* 的特殊类别。

我们来看一下用于在 Active Directory 中创建用户和计算机账户的 `user` 类和 `computer` 类。`computer` 类和 `user` 类都是结构类，这意味着你可以直接在 Active Directory 中实例化这些类的对象。`computer` 类继承自 `user` 类，因此在某种意义上，`computer` 类是一种特殊类型的用户。`user` 类继承自 `organizationalPerson` 这一 Type-88 类。这意味着 `computer` 类对象可用的全部属性不仅包括在 `computer` 和 `user` 类自身上专门定义的属性，还包括从 `organizationalPerson` 类继承的所有属性。`organizationalPerson` 类是 `person` 抽象类的子类，而 `person` 抽象类又是抽象 `top` 类的子类。回想一下，`top` 之上没有类；它是根类。此关系概述见图 5-7。

Microsoft 需要在 Active Directory 中定义的 `user` 类，不能仅仅是 X.500 标准各部分的总和。毕竟，Microsoft 使用安全标识符( Security Identifier ,SID )来标识用户，而最初的 X.500 标准并不包含这些内容。因此，为了扩展构成用户的属性，Microsoft 定义了一些辅助类，并将其纳入 `user` 类的组成中。这些辅助类包括 `mailRecipient`、`securityPrincipal`、`posixAccount` 和 `shadowAccount`。`mailRecipient` 是一组属性，允许用户对象保存与该用户关联的电子邮件地址和邮件账户相关信息。类似地，`securityPrincipal` 类保存 Microsoft 所需的 SID 以及其他与用户相关的安全属性。`shadowAccount` 和 `posixAccount` 辅助类是在 Windows Server 2003 R2 中添加的，用于支持 Microsoft Services for UNIX (SFU)。

如果使用 ADSI Edit 之类的工具，就能相当清晰地看到继承关系和类关系。例如，查看任一用户对象的 `objectClass` 属性，会发现该属性中至少包含 `top`、`person`、`organizationalPerson` 和 `user` 这几个值。换句话说，该属性表明每个用户对象都从上述所有类继承属性。同样，对于任一计算机对象，其 `objectClass` 属性包含 `top`、`person`、`organizationalPerson`、`user` 和 `computer`。如果在schema( Schema )中查看 `computer` 类对象自身的 `subclassOf` 属性，会看到 `user` 类。而 `user` 类的 `subClassOf` 属性又指向 `organizationalPerson`，依此类推。这种关系如图 5-7 所示。




![Inheritance relationships](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663365.webp)


图 5-7. 继承关系

#### 剖析一个 Active Directory 类示例

下面我们进一步深入剖析一下 `user` 类。借助 ADSI Edit 之类的工具,我们可以查看 `user` 类 `classSchema` 对象各个属性的值。表 5-7列出了其中部分属性及其值。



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

- 类名称为 `User`（`adminDescription`、`adminDisplayName`、`cn`、`name`）。
- 它是 `classSchema` 类的实例（`objectCategory` 和 `objectClass`）。
- 它从 `top` 和 `classSchema` 两者继承属性（`objectClass`）。
- 此对象类( object class )具有一个安全描述符( security descriptor )，用于控制谁可以访问和操作它（`nTSecurityDescriptor`）。
- 如果创建时未指定默认安全描述符，则应对 `user` 类的新实例应用默认安全描述符（`defaultSecurityDescriptor`）。
- `user` 类的实例在正常浏览中可见（`defaultHiding``Value`）。
- `user` 类本身不会从常规浏览中隐藏（`showInAdvancedView``Only`）。
- `user` 类具有对象标识符( Object Identifier ,OID ) 1.2.840.113556.1.5.9（`governsID`）。
- 它不仅从 `top` 和 `classSchema` 继承属性，还从 `security-Principal` 和 `mailRecipient` 继承属性（`objectClass` 和 `systemAuxiliaryClass`）。
- `shadowAccount` 和 `posixAccount` 辅助类( auxiliary class )可以与用户对象关联。
- `user` 类是 `organizationalPerson` 类的直接子类( subclass )（`subClassOf`）。
- 通过轻量目录访问协议( Lightweight Directory Access Protocol ,LDAP )连接到该类的实例时，应使用的两字母前缀为 `cn`（`rDNAttID`）。
- 在 Active Directory 中，此类只能直接创建在三种不同的父对象( parent )下（`systemPossSuperiors`）。
- 该类是结构类( structural )（`objectClassCategory`）。
- `user` 类的实例可以为其大量属性设置值（`systemMayContain`）。

##### 继承如何影响 mustContain、mayContain、possSuperiors 和 auxiliaryClass

让我们来看看 `mustContain`、`mayContain`、`auxiliaryClass`、`possSuperiors` 及其系统属性对。可以看到，仅设置了 `systemPossSuperiors`、`systemMayContain` 和 `systemAuxiliaryClass` 这三个值。这些值是在最初创建 `user` 类时设置的，并且无法更改。由于 `systemMustContain` 属性未列出，可以判断在创建原始类时没有设置任何强制属性。如果之后希望向 `user` 类添加一组额外属性或一个新的可选属性，可以使用 `auxiliaryClass` 或 `mayContain` 来修改基础定义。例如，在林中安装 Exchange schema更新时就可能出现这种情况。如果这样做，`user` 类将被直接修改，在 `auxiliaryClass` 属性中包含以下三个与 Exchange 相关的辅助类：

- `msExchMailStorage`
- `msExchCustomAttributes`
- `msExchCertificateInformation`

创建新用户时所需的属性并未列在 `mustContain` 属性中。这是因为 `objectSID`、`sAMAccountName` 及其他属性是从构成该类的其他类继承而来的。`mustContain` 属性可以直接在 `auxiliaryClass` 或 `systemAuxiliaryClass` 中定义，也可以在其继承树中更高层的类上定义。例如，`sAMAccountName` 和 `objectSID` 都定义在 `securityPrincipal` 类上。

> **警告**：不要将类必须包含的属性与在对象实例化时必须显式设置的属性混为一谈。遗憾的是,无法通过编程方式有效确定在创建类的实例时需要在对象上设置哪些属性。对象必须包含的某些属性由系统拥有,只能由系统设置;其他属性是可选的,并将自动填充;最后,某些属性实际上需要由对象创建者指定。更令人困惑的是,操作系统( Operating System ,OS)或活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)的不同版本会改变这些要求。

同样的原则也适用于 `mayContain` 属性。类可能包含的完整属性集,只有在沿树向上递归并标识出所有继承类上的全部继承 `mayContain` 属性时,才能获得。

另一方面,`possSuperiors` 属性只能由直接在该类上定义的项、在该类的 `subClassOf` 属性中标识的类上定义的项,或在该类的 `subClassOf` 属性中沿 `subClassOf` 树继续向上标识的其他类上定义的项组成。如果这太令人困惑,可以这样理解:`user` 类的实例可以具有来自其自身的 `possSuperiors`,来自 `subClassOf` 属性中定义的 `organizationalPerson` 类,来自 `person` 类(`organizationalPerson` 类的 `subClassOf` 属性中标识),以及来自 `top`(`person` 类的 `subClassOf` 属性中标识)。

##### 使用 Active Directory 架构管理单元( Active Directory Schema snap-in )查看 user 类

请查看图 5-8。该图显示了使用 Active Directory 架构管理单元查看的 `user` 类。你可以看到相关的常规用户数据。

![User class schema entry general settings](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663366.webp)

图 5-8. user 类架构条目常规设置

请注意，`user` 类的许多内容在初始配置后无法配置，包括：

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

若要查看所谓的关系设置( relationship settings )（`subClassOf`、`auxiliaryClass`、`possSuperiors`、`systemAuxiliaryClass`、`systemPossSuperiors`），请参阅图 5-9。在此屏幕中，可以看到此架构中的 `user` 类从五个辅助类( auxiliary classes )继承属性。

![User class schema entry relationship settings](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663367.webp)

图 5-9. user 类架构条目的关系设置

这里我们关注的第三个也是最后一个屏幕是 `user` 类的“属性”选项卡( Attributes tab )，如图 5-10 所示。其中显示了 `user` 类的 `mustContain`、`systemMustContain`、`mayContain` 和 `systemMayContain` 属性。

> **注意**：您还可以通过浏览 Active Directory 架构 MMC 管理单元左侧树中的类( class )，来查看附加到该类的属性( attribute )。该类的所有属性都将列在右侧的主窗格中。

#### 动态链接辅助类( Dynamically Linked Auxiliary Classes )

动态地将辅助类分配给单个对象( object )，而不是分配给架构( schema )中某一整类对象，这是许多 LDAP 目录中常见的一项功能。动态辅助类机制为应用程序开发人员提供了更大的灵活性，他们可能希望利用现有的结构类( structural class )和辅助类，但又不想扩展架构来定义此类关系。

![User class schema entry attribute settings](./image/5.%20Active%20Directory%20Schema/httpatomoreillycomsourceoreillyimages1663368.webp)

图 5-10. 用户类架构条目属性设置

> **注意**：动态链接辅助类( auxiliary class )要求林( forest )运行在 Windows Server 2003 林功能级别( forest functional level )或更高版本。

要将辅助类动态链接到对象，只需修改对象的 `objectClass` 属性，使其包含辅助类的名称。任何辅助类都可以使用，前提是同时设置辅助类中包含的所有 `mustContain` 和 `systemMustContain` 属性。您还可以移除动态链接的辅助类：清除为该辅助类定义的属性设置的任何值，然后从对象的 `objectClass` 属性中移除辅助类名称。

现在让我们说明为什么动态链接辅助类是一个好主意。假设我们有一个林，其中包含多个域( domain )，每个域代表公司内的一个部门。每个部门管理自己的用户对象。其中一个名为 Toasters 的部门想要向其用户对象分配附加属性。这些新属性仅适用于 Toasters 部门内的员工。在 Windows 2000 中，实现此目的的唯一方法是在架构( schema )中创建新属性，创建新的辅助类，并将新属性包含在辅助类中。此时，可以将新的辅助类添加到用户 `classSchema` 对象的 `auxiliaryClass` 属性中。然后，林中包含的每个用户对象都将可以使用新属性。如果每个部门都想做类似的事情，您可以看到林内所有用户对象上的属性数量可能会迅速且不必要地增长。在 Windows Server 2003 中，您仍将在架构中创建新属性和辅助类，但不会修改用户对象的 `auxiliaryClass` 属性。相反，每个部门会将其辅助类动态链接到*其*用户对象。这提供了比 Windows 2000 下更简洁、更高效的实现。

> **警告**：当您将辅助类动态链接到对象时，该辅助类会列在对象的 `objectClass` 属性中。当辅助类以静态方式链接时，该辅助类不会列在 `objectClass` 属性中。这可能会导致一些问题，对于需要确定对象上可用属性的应用程序，如果它们仅查看对象类( object class )的架构定义或对象本身的 `objectClass` 属性，就会出现问题。

### 5.5. 小结

在本章中,我们展示了 Active Directory 中所有对象的内部蓝图——即架构( Schema )——是如何从 X.500 目录服务衍生而来的。我们解释了 OID 编号系统的用途及其使用方式,以及在 Active Directory 架构扩展( Schema Extension )中必须保持唯一的各种元素(如前缀名称和链接 ID)。

接着,我们以 `userPrincipalName` 属性为例,详细说明了属性及其语法如何在架构中构建为 `attributeSchema` 对象。我们通过详细说明类如何以 `classSchema` 对象的实例形式存储于架构中,展示了如何将属性添加到类。为使其更加清晰,我们深入探讨了 `user` 类的细节,以了解它是如何构建的。最后,我们介绍了从 Windows Server 2003 开始辅助类( Auxiliary Class )如何动态链接,以及这为何具有重要意义。

第 17 章以您在此处学到的内容为基础,演示如何设计和实现架构扩展。

------

[1] X.500 标准定义的名称通常不遵循此方法。例如,Common-Name 属性的 LDAP-Display-Name 为 `cn`,而 Surname 属性的 LDAP-Display-Name 为 `sn`。

---

## 第6章 站点拓扑与 Active Directory 复制

本章介绍 Active Directory 的核心机制之一：多主复制（Multimaster Replication）。AD 是较早支持多主复制的 LDAP 目录服务之一。传统目录通常采用单主复制（Single-master Replication），由唯一的主服务器接收更新，再将数据复制到其他服务器，Windows NT 4.0 就采用了这种方式。单主模式存在更新操作的单点故障、远端客户端访问主服务器的延迟，以及所有更新均从同一位置发起所带来的复制效率问题。AD 通过多主复制缓解这些限制，但也需要额外的拓扑规划：管理员必须建立站点拓扑（Site Topology），描述底层网络的连接情况，为域控制器之间的复制提供依据。在大型环境中，这项工作可能相当复杂。

本章首先介绍站点与复制的基本原理。第 14 章将进一步讨论网络的物理布局、知识一致性检查器（KCC）如何建立和维护复制连接，以及如何设计和调整站点、站点链接与复制拓扑。

### 6.1. 站点拓扑

AD 站点拓扑是对网络连接状况的逻辑描述，用于规划目录复制和定位林中的分布式资源。主要组件包括站点（Site）、子网（Subnet）、站点链接（Site Link）、站点链接桥（Site Link Bridge）和连接对象（Connection Object）。这些组件都是存储在配置命名上下文中的目录对象，其定义会复制到林中的各个域控制器，使每台 DC 都能够获得建立复制连接和定位资源所需的拓扑信息。

#### 站点和复制管理工具

Microsoft 提供 Active Directory 站点和服务 MMC 管理单元( *dssite.msc* )，帮助管理复制拓扑。此管理单元允许你深入查看站点容器( Sites Container )，其中包含所有站点拓扑对象和连接对象。站点容器在物理上直接位于配置命名上下文( Configuration Naming Context )中的配置容器下。使用站点和服务管理单元，可以创建新站点、子网、链接、桥和连接，还可以设置复制计划、每个链接的度量值等。

除了站点和服务管理单元，*repadmin* 命令行工具也是一个极其有用的工具，应当熟悉。Windows Server 2012 还新增了许多用于管理复制的 PowerShell cmdlet。若要查看所有复制 cmdlet，请在 Windows PowerShell 中运行 *Get-Command \*-adrep**。

> **注意**：如果要在 Windows 2000 或 Windows Server 2003 上查找 *repadmin*，可以在 Microsoft 提供的 Windows 支持工具( Windows Support Tools )下载中找到它。

#### 子网

子网( Subnet )是网络 IP 空间的一部分。子网由其 IP 网络地址和以位数测量的子网掩码( Subnet Mask )来描述。例如，子网掩码 255.255.255.0 是 24 位子网掩码。如果 10.5.20.0 网络使用 24 位掩码，则子网对象表示为 10.5.20.0/24。Active Directory 中的子网对象是环境中子网的逻辑表示；它们可以反映（但不必一定反映）实际的物理子网定义。例如，某建筑物可能有两个 24 位子网：10.5.20.0 和 10.5.21.0；就 Active Directory 而言，可将它们包含在单个 AD 子网 10.5.20.0/23 中，该子网指定 23 位子网掩码。

> **注意**：这些示例都表示 IP 版本 4( IPv4 )子网( Subnet )。Windows Server 2008 引入了对 IP 版本 6( IPv6 )子网以及 Active Directory 中域控制器( Domain Controller ,DC)的支持。子网划分的相同概念仍然适用；不过，其地址和子网要大得多。IPv4 使用 32 位寻址，而 IPv6 使用 128 位寻址。

必须在目录中定义子网信息，因为唯一可用于确定网络中相对位置的依据就是计算机的 IP 地址。而子网又与站点( Site )关联。如果没有这些定义，计算机就无法有效确定应尝试使用哪些分布式资源。默认情况下，Active Directory 中未定义任何子网。有关在 Active Directory 中定义子网的详细信息，请参阅后面的侧栏。



向站点添加子网

通过 Active Directory 站点和服务( Active Directory Sites and Services )管理单元向站点添加子网时，必须按 *网络地址/掩码位数( bits masked )* 格式输入子网名称；例如，10.186.149.0/24 是网络地址 10.186.149.0，子网掩码为 255.255.255.0。从 Windows Server 2008 开始，该对话框支持输入 IPv4 和 IPv6 子网。

子网名称中的“掩码位数”部分是指该子网的子网掩码中置位的位数。其值可以介于 0 到 32 之间。子网掩码由四个 *八位组( Octet )* 或字节(四组八位)组成。要将子网掩码转换为位数，请将子网掩码中的每个八位组转换为二进制。子网掩码 255.255.255.0 的二进制表示为 11111111.11111111.11111111.00000000，即使用 8+8+8 位(即 24)来定义子网掩码。子网掩码 255.255.248.0 的二进制表示为 11111111.11111111.11111000.00000000，即 8+8+5，也就是 21。

如果对子网和 IP 地址知之甚少，请查看 Chuck Semeria 的白皮书《Understanding IP Addressing: Everything You Ever Wanted to Know》，网址为 http://holdenweb.com/static/docs/3comip.pdf。该白皮书涵盖 IPv4 和 IPv6。

在任何多站点环境中工作时，确保 Active Directory 中存储的子网信息是最新的非常重要。如果子网信息不准确，当域成员( Domain Member )向其他站点中的域控制器进行身份验证时，可能会产生不必要的广域网( WAN )流量。域控制器还会记录事件，警告缺少子网定义。

解决缺少子网( Subnet )定义的一种策略是使用*超网( Supernet )*。超网是一个术语，用于描述包含一个或多个较小子网的单个子网。例如，你可以定义 10.0.0.0/8 的子网对象( Subnet Object )，以及同一空间内许多子网掩码( Subnet Mask )更大的子网，如 10.1.0.0/16、10.1.2.0/24，甚至 10.1.2.209/32。当 Active Directory 确定某台计算机与哪个子网关联时，它会选择所定义的最具体的子网。因此，如果 IP 地址为 10.1.2.209，则会使用子网 10.1.2.209/32；但如果 IP 地址为 10.2.56.3，则会使用 10.0.0.0/8 子网。

你可能会想，为什么会有人这样做。超网对象可以像任何其他子网对象一样分配到任何站点( Site )。这意味着你可以将这些“兜底”子网分配给中心站点( Hub Site )，供那些来自未另行定义的子网的计算机使用。这样会使这些计算机使用中心资源，而不是随机查找并选择要使用的资源。

图 6-1 展示了一个组织的绝佳示例，其子网设计非常适合在 Active Directory 中部署超网。此拓扑( Topology )中有三个中心站点——芝加哥、圣保罗和伦敦。如果仔细观察，芝加哥下的所有子网可汇总为 10.1.0.0/16，伦敦下的所有子网可汇总为 10.2.0.0/16，圣保罗下的所有子网可汇总为 10.3.0.0/16。通过在 Active Directory 中创建这些子网中的每一个，并将它们关联到各自中心站点，你将为每个位置可能出现的新的子网创建一个安全网。




![Sample site and subnet topology](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663369.webp)


图 6-1. 示例站点和子网拓扑

##### 管理子网( Subnet )

你可以使用 Active Directory 站点和服务( Active Directory Sites and Services )或 Windows PowerShell 创建子网。若要使用 Active Directory 站点和服务创建子网，请浏览到“站点( Site )”下的“子网”容器。右键单击并单击“新建子网”。可以在“Prefix”文本框中输入 IPv4 或 IPv6 子网地址，如图 6-2 所示。还必须将子网与站点关联。在图 6-2 中，我们将子网 172.16.1.0/24 与 Chicago 站点关联。




![Creating a subnet with Active Directory Sites and Services](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663370.webp)


图 6-2. 使用 Active Directory 站点和服务创建子网

若要使用 Windows PowerShell 创建同一子网，需要使用 Windows Server 2012（或 Windows 8）远程服务器管理工具( Remote Server Administration Tools ,RSAT)，或者直接在 Windows Server 2012 服务器上运行命令。要使用的命令为：




```
New-ADReplicationSubnet -Name "172.16.1.0/24" -Site "Chicago"
```


如果需要更改子网关联的站点，可以从子网的属性中更改，也可以使用 *Set-ADReplicationSubnet* cmdlet 更改。



##### 排查子网数据问题

当林( Forest )没有最新的子网信息时，域控制器( Domain Controller ,DC)上会发生一些情况。首先，客户端开始连接到网络上与其逻辑位置不相邻的 DC。这会导致 WAN 流量增加以及客户端性能不佳。接下来，DC 会开始定期在事件日志中记录类似于以下内容的事件：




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
tially, in the log file '%SystemRoot%\debug etlogon.bak' created if the former log 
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


最后，每个从某个 IP 地址连接到 DC 且该 IP 地址在 AD 中没有对应子网的客户端，都会记录到 DC 的 *netlogon.log* 文件中，该文件位于 *%windir%\debug\netlogon.log*。缺失子网的日志条目将如下所示：




```
11/12 05:45:29 BRIANLAB: NO_CLIENT_SITE: PC06 192.168.4.111
11/12 06:06:12 BRIANLAB: NO_CLIENT_SITE: PC03 192.168.4.113
```


在前面的示例中，两台计算机 PC06 和 PC03 从 IP 地址（192.168.4.111 和 113）连接，而这些 IP 地址在 Active Directory 中没有对应子网。日志条目的格式为 `Date Time Domain: NO_CLIENT_SITE: Machine-Name IP-Address`。

> **注意**：前面的日志片段中的 IP 地址可能是 IPv4 或 IPv6 地址。

如果已部署 IPv6，并且客户端同时拥有 IPv4 和 IPv6 地址(即双栈)，则必须确保 AD 中包含 IPv4 和 IPv6 子网的子网映射。如果客户端只配置了其中一种，则会定期看到以下事件：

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

此外，*netlogon.log* 文件中还会出现包含 `PARTIAL_CLIENT_SITE_MAPPING`(而非 `NO_CLIENT_SITE`)字样的条目。该条目会告知您与活动目录( Active Directory )中子网匹配的 IPv4 或 IPv6 地址，以及未匹配的另一类地址。也就是说，如果客户端通过 IPv6 地址建立连接，但该客户端的 IPv4 地址与活动目录中的某个子网匹配，则日志会提示未映射的 IPv6 地址。

> **注意**：请访问[此网站](http://bit.ly/XsQzpt)，获取可用于排查子网映射问题的示例脚本。

#### 站点

AD 站点（Site）通常由网络连接良好的一组子网组成。将子网归入站点，可以为目录复制和资源定位划定逻辑范围。AD 利用站点信息生成复制拓扑，并协助客户端寻找合适的分布式资源，例如 DFS 共享和域控制器。客户端的 IP 地址与 AD 中定义的子网相匹配，再由子网确定所属站点。域控制器定位器（DC Locator）利用站点信息发起 DNS 查询，优先寻找相应站点中的 DC 或全局编录（GC）。这里的“最近”是由站点拓扑决定的逻辑位置，并不一定等同于地理距离最近。有关定位过程，请参阅第 8.3 节。

多数域成员在启动时动态确定所属站点，并在后台定期确认站点信息，因此管理员调整站点拓扑后，客户端通常无需手动配置即可逐步采用新的信息。域控制器则在提升时确定站点归属，此后不会仅因网络位置变化而自动迁移。管理员可以通过 Active Directory 站点和服务管理单元，将 DC 移动到其他站点。

默认情况下，AD 创建一个名为 *Default-First-Site-Name* 的站点。在只有一个站点且未定义子网对象的环境中，域成员通常会被视为属于该站点；即使重命名或替换默认站点，这一行为也适用于唯一的站点。一旦拓扑涉及多个站点，或开始定义和关联子网，就应明确配置域成员所在的 IP 子网与站点之间的对应关系。默认站点除了是第一个创建的站点之外，并无特殊地位，可以重命名；如果已创建其他站点，并迁移其中的所有 DC，也可以删除它。

可以为单个物理位置定义多个站点。这样可以更好地隔离哪些资源用于哪些请求者。例如,在大公司中,一种常见做法是专门构建一个独立的站点,用于容纳 Microsoft Exchange 2000 和 2003 服务器,以及用于响应 Exchange 和 Outlook 查询的全局编录( Global Catalog ,GC )。这样,管理员无需将首选的 GC 设置硬编码到 Exchange 中,就能轻松控制使用哪些 GC。你可以根据需要将子网( Subnet )划分得尽可能小,甚至可以小到单个 IP 地址(32 位子网),以便将服务器放入正确的站点。

> **警告**：自 Exchange 2007 起，由于 Exchange 邮件路由行为发生了变化，将 Exchange 服务器置于单独站点已不再是推荐的最佳实践。如果你要在环境中部署 Exchange，则需要与 Exchange 管理员密切协作，确保支持 Exchange 的站点中有足够的全局编录( Global Catalog )容量。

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

站点链接（Site Link）描述哪些站点之间可以进行目录复制，以及这些连接的相对开销（Cost）。建立站点链接时，需要指定参与的站点及链接开销。例如，站点 A、B 和 C 在网络上能够通信，但底层网络适合由 A 充当 B 与 C 之间的中转位置，此时可以定义 A—B 和 A—C 两条站点链接，如图 6-4 所示。站点链接用于指导 AD 的复制拓扑，并不直接修改 IP 路由。




![Sample site topology](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663372.png.webp)


图 6-4. 示例站点拓扑

如果后来在 B 和 C 之间建立了新的物理网络连接，可以再创建一条 B—C 站点链接。假设三条链接的开销均为 100，那么 B 与 C 之间直接复制的开销为 100，经 A 中转的累计开销则为 200。拓扑计算因而会优先考虑开销较低的直接连接，如图 6-5 所示。




![Sample site topology with equal costs](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663373.webp)


图 6-5. 开销相等的示例站点拓扑

如果仍希望 AD 优先采用经站点 A 的复制路径，应将 B—C 链接的开销设置为高于经 A 中转的累计开销 200，例如 300（见图 6-6）。这样，在正常情况下经 A 的路径更受优先考虑，而直接链接可以作为替代路径。实际复制连接还取决于拓扑计算与连接可用性。




![Sample site topology with unequal costs](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663374.webp)


图 6-6. 开销不等的示例站点拓扑

站点链接有两种复制类型:IP 和 SMTP。IP 站点链接实际上代表远程过程调用( Remote Procedure Call ,RPC )风格的复制连接。这是迄今为止最常用的站点链接类型;事实上,Active Directory 创建的默认站点链接就是一个名为 *DEFAULTIPSITELINK* 的 IP 站点链接。另一种站点链接类型是 SMTP 站点链接。

SMTP 站点链接( SMTP Site Link )是一种特殊的基于 SMTP(简单邮件传输协议( Simple Mail Transfer Protocol ),不妨理解为电子邮件)的复制协议。当某些站点的网络连接质量极差或不可靠(例如延迟极高或可用性无法预测),以至于无法支撑 RPC(远程过程调用)复制连接时,就要用 SMTP 复制与这些站点通信。不过出于安全方面的考虑,只有特定的命名上下文( Naming Context ,NC )才能通过 SMTP 站点链接复制。只有配置命名上下文( Configuration NC )、架构命名上下文( Schema NC )以及只读全局编录命名上下文( read-only Global Catalog NC )可以通过 SMTP 复制。这意味着,域命名上下文( Domain NC )仍必须通过更常见的 IP 复制协议(配合 RPC)来复制。

除了定义应使用哪些复制协议、哪些站点应与哪些其他站点进行复制之外,站点链接还负责控制域控制器( Domain Controller ,DC )和全局编录( Global Catalog ,GC )对本地没有 DC 或 GC 的站点的覆盖范围。此行为称为*自动站点覆盖*( auto site coverage )。

请看图 6-7中的示意图,其中展示了站点 A、B 和 C。站点 A 拥有 Dom1 和 Dom2 的域控制器,但站点 B 只有 Dom1 的 DC,站点 C 只有 Dom2 的 DC。那么,当某个域在本地站点没有域控制器时,客户端如何决定该使用哪个 DC 呢?从逻辑上看,你可以直接判断:"如果有人身处站点 C 却需要登录 Dom1,客户端应该去与站点 A 通信。"但 Active Directory 无法做出这种直觉性的跳跃,它需要依据确凿的数字来计算,而站点链接开销( site link metric )正是为此而生:为目录提供必要信息,以便通过计算确定某个域控制器除自身站点外还应覆盖哪些站点。

Active Directory 会根据站点链接拓扑结构,自动为没有域控制器的站点注册必要的覆盖用 DNS 记录。Active Directory 与 DNS 之间的关系将在第 8 章中详细介绍。关于如何禁用自动站点覆盖,请参见[此网站](http://bit.ly/14arpCV)。




![Sample site topology requiring automatic site coverage](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663375.webp)


图 6-7. 需要自动站点覆盖的示例站点拓扑

##### 管理站点链路

在活动目录站点和服务( Active Directory Sites and Services )MMC 管理单元中,创建站点链路的位置不太容易找到:该选项隐藏在*Sites\Inter-Site Transports\IP*下,如图 6-8所示。

> **注意**：如果使用 SMTP 复制并且需要创建 SMTP 站点链接( Site Link )，则需要在图 6-8所示的 *SMTP* 文件夹内创建站点链接。

![Managing IP site links with AD Sites and Services](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663376.webp)

图 6-8. 使用 AD 站点和服务( AD Sites and Services )管理 IP 站点链接

找到正确位置后，可以右键单击，然后单击“新建站点链接...”。需要为站点链接指定名称，并选择要包含在该站点链接中的两个或多个站点。虽然 AD 支持在一个链接中包含超过两个站点，但通常建议每个链接只包含两个站点，以便更轻松地进行故障排除并理解预期拓扑( topology )。

在图 6-9中，我们在 Chicago 和 Paris 之间创建了一个站点链接。创建站点链接后，可考虑添加一个与名称顺序相反的描述。例如，在图 6-9中，我们创建了一个名为 *Chicago-Paris* 的站点链接。如果将描述设置为 *Paris-Chicago*，则通过按“名称”或“描述”列排序，就能按站点链接的任一端进行排序（如图 6-8所示）。

要使用 Windows PowerShell 创建相同的站点链接，请运行以下命令：

```
New-ADReplicationSiteLink -Name "Chicago-Paris" -Description "Paris-Chicago" `
-SitesIncluded @("Chicago","Paris") -Cost 100 -ReplicationFrequencyInMinutes 15
```

这里有一处语法您可能还不熟悉。在 *SitesIncluded* 参数中，必须向 PowerShell 提供一个*数组*( array )。数组使您能够将列表传递给特定实参。PowerShell 提供了一种创建数组的快捷方式，即如本例所示，将列表包裹在 *@()* 语法中。

创建站点链接( Site Link )之后,你很可能需要设置该站点链接的一些属性,例如开销、复制频率,或者计划。图 6-10 显示了 Chicago-Paris 站点链接的属性。在本场景中,我们将开销设置为 100,将复制间隔设置为 15 分钟。你可以使用图 6-10 中所示的"更改计划( Change Schedule )"按钮来管理计划。请记住,站点链接的计划定义的是复制可以*开始*的时间。一旦复制开始,就会一直持续到完成为止。




![Creating a site link between Chicago and Paris](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663377.webp)


图 6-9. 在 Chicago 和 Paris 之间创建站点链接




![Site link properties](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663378.webp)


图 6-10. 站点链接属性

#### 站点链接桥

默认情况下，AD 假定站点链接具有传递性，即通过若干站点链接相连的站点，其域控制器可以直接进行网络通信。在某些网络中，路由或防火墙规则不允许这种直接通信，因此默认假设不再成立。这类网络有时被称为未完全路由（Not Fully Routed）的网络。此时可以考虑禁用“桥接所有站点链接”（Bridge all site links）选项：在 Active Directory 站点和服务中，右键单击 *Sites\Inter-Site Transports\IP* 并打开属性。SMTP 传输也有独立的同类设置。

禁用“桥接所有站点链接”后，可以根据实际网络的可达性定义站点链接桥（Site Link Bridge）。链接桥由一组可以进行传递性连接的站点链接组成，用于告知 KCC 哪些站点之间能够直接建立复制连接。以图 6-4 为例，如果将 A—C 和 A—B 两条站点链接桥接，就表示站点 B 与 C 的域控制器之间允许直接通信。站点链接桥本身不会建立网络路由。

第 14 章将进一步讨论站点链接桥的设计。可以在创建站点链接的同一位置创建链接桥，也可以通过 Windows PowerShell 的 *New-ADReplicationSiteLinkBridge* cmdlet 创建。

#### 连接对象

连接对象（Connection Object）是复制拓扑中的最后一个组成部分，用于描述从源域控制器到目标域控制器的单向入站复制连接及其相关配置。命名上下文的实际复制还取决于两端持有的目录分区及复制配置。与通常由管理员定义的站点、子网和站点链接不同，连接对象一般由 AD 自动生成和维护。管理员描述网络的逻辑结构，目录服务据此计算站点内部和站点之间的复制连接。

在某些环境中，可能无法完全依赖 AD 自动维护复制连接，但通常应尽量避免手动修改或添加连接对象。早期 AD 版本对复制连接的负载分配能力有限，中心站点中的 DC 可能承担过多来自分支站点的复制请求，因此管理员有时需要手动管理连接，或者使用 Active Directory Load Balancing（ADLB）工具。从 Windows Server 2008 开始，AD 增加了针对只读域控制器（RODC）复制连接的自动负载分配能力。Windows Server 2008 R2 将复制连接的自动负载分配能力扩展到了所有类型的域控制器。

可以通过 Active Directory 站点和服务管理单元或 PowerShell 的 `Get-ADReplicationConnection` cmdlet 查看连接对象。这两种管理方式均支持修改连接对象，前者还可以创建连接对象。需要注意的是，手动创建或修改的连接对象不再由 AD 自动维护。通常应当将管理工作集中在准确描述站点拓扑上，让 KCC 自行构建和维护复制连接。在 MMC 中，名称不是 `<automatically generated>` 的连接对象表示它不再由 AD 自动管理。

#### 知识一致性检查器

除小型单站点部署等简单环境外，管理员应建立与实际网络状况相符的 AD 站点拓扑。AD 无法自行从底层网络推断完整的企业拓扑，因此需要管理员提供站点、子网以及站点之间的连接信息，以便优化目录复制和资源定位。第 14 章将详细介绍站点拓扑的设计。

配置好站点、子网和站点链接后，知识一致性检查器（Knowledge Consistency Checker，KCC）会利用这些信息自动生成并维护复制连接。KCC 为不同命名上下文构建相应的复制拓扑，并通过站点内（Intrasite）和站点间（Intersite）两类算法确定所需连接。

站点内算法以较低的复制延迟为目标，为各命名上下文构建以环形连接为基础的拓扑，并在必要时添加快捷连接，使复制路径通常不超过三跳。站点内的 DC、全局编录服务器及域发生变化时，KCC 会相应调整连接。单域、少量 DC 的复制拓扑较容易观察，但随着域和 DC 数量增加，连接关系也会变得更加复杂。

站点间算法的目标并不是让复制跳数最少，而是依据站点链接的开销等信息，构建能够连通各站点的复制拓扑。即使两个站点相距较远、目录更新需要经过多个中间站点，这仍可能是拓扑计算的正常结果。如果 KCC 生成的连接与实际网络不符，应优先检查站点链接、开销和网络可达性等配置，而不是立即手动重建连接对象。



### 6.2. 复制的工作原理

Microsoft 使用一组专门的术语描述 AD 复制。初学者不仅需要理解目录更新如何在 DC 之间传播，还需要掌握这些术语所对应的数据结构和处理过程，因为官方文档及管理工具都会使用它们。阅读本章后续内容时，可以随时回顾这里的定义。复制机制涉及多个相互关联的概念，往往需要结合具体示例反复理解。

本节讨论将使用图 6-11中的示例复制拓扑。




![Sample replication topology for “How Replication Works” discussion](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663379.webp)


图 6-11. “复制的工作原理”讨论所用的示例复制拓扑



#### 复制元数据

复制元数据（Replication Metadata）用于跟踪目录更新的来源、版本及各副本掌握的更新范围。Active Directory 的可写 DC 可以独立接受适用的目录更新，再通过复制使各副本逐步趋于一致。复制机制能够过滤重复更新并处理冲突，但不能理解为在任意网络中断、故障或恢复条件下都保证不丢失任何已提交数据。

复制以命名上下文（Naming Context，NC）为单位组织。每个 NC 副本需要维护相应的复制伙伴及进度信息，其中某些状态保存在 NC 根对象的非复制属性中。此外，对象及其属性本身具有相应的复制元数据，用于识别发起更新与版本。两类信息分别解决复制进度与更新比较问题。

> **警告**：时间并不是 Active Directory 复制的基础，但仍然非常重要。域控制器之间的复制身份验证使用 Kerberos，而 Kerberos 对主机之间允许的时间偏差（time skew）有严格要求。在采用默认设置的域中，如果某台域控制器与其他域控制器的时间偏差超过五分钟，就无法继续与它们进行复制。

##### 更新序列号（USN）与 highestCommittedUSN

每台 DC 的目录数据库实例维护本地更新序列号（Update Sequence Number，USN）。创建、修改、删除对象及应用复制更新时，目录服务利用本地递增的 USN 跟踪变化。USN 是 64 位序列值，其含义与分配它的数据库实例相关，不是林范围内共享的全局序号。

一次目录更新可以涉及一个或多个属性。假设在同一数据库实例上，两次读取 RootDSE 的 highestCommittedUSN 分别得到 1000 和 1056，这说明最高已提交序列值向前推进了 56，而不能据此断言恰好完成 56 个用户操作、对象修改或事务。序列值可能存在间隔，本地应用复制更新也会推动该序列。

有些目录系统使用时间戳来判断复制顺序，以及哪些更改需要传播到其他服务器。Microsoft 选择使用 USN。由于 USN 按顺序递增，复制过程不必依赖域控制器的系统时钟，也就避免了时钟被调慢或与复制伙伴不同步所带来的问题。

不过，USN 只能向前递增，这一点至关重要。如果域控制器上的 USN 被回退（通常是还原虚拟机快照造成的），就可能出现所谓的 *USN 回滚（USN rollback）*。每台域控制器都会通过 RootDSE 的 `highestCommittedUSN` 值维护其最高已提交 USN。有关如何查看该值，请参阅第 4 章中“使用 LDP 查询 RootDSE”侧栏。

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

DSA GUID（Directory Service Agent GUID）标识目录服务代理对象，对应配置 NC 中该 DC 的 NTDS Settings（nTDSDSA）对象的 objectGUID。只要仍是同一个目录对象，其 GUID 保持稳定；降级后重新提升等导致对象重建的过程则可能产生新标识。它与计算机账户的 objectGUID、objectSid 不是同一字段。

调用 ID（Invocation ID）用于标识目录数据库的当前复制实例或世代，保存在 NTDS Settings 对象的 invocationId 属性中。它使接收方能够将发起更新的 USN 与正确的数据库实例关联，而不是将它误认为永久不变的物理服务器标识。

当域控制器从备份还原 Active Directory，或其 DSA GUID 发生变化时，调用 ID 也会改变。Windows Server 2012 及更高版本的域控制器检测到虚拟机生成 ID（VM Generation ID）发生变化时，也会重置调用 ID。有关 VM Generation ID 变化的详细说明，请参阅第 9 章。

> **注意**：重置调用 ID 后，网络中的其他域控制器会将其识别为一个新的数据库实例，并在各自维护的表中为其创建新的高水位向量（High-Watermark Vector）和最新性向量（Up-to-Dateness Vector）条目。

这样，备份之后发生的更改就能够重新复制到还原后的数据库，使其恢复到最新状态。如果没有这一步骤，那么在备份完成后由该域控制器发起、并已复制到目录其他部分的更改，就可能永远不会再复制回这台域控制器。复制伙伴会认为该域控制器已经拥有这些更改，因为这些更改最初就是由它发起的。

表 6-2 汇总了 DSA GUID 和调用 ID 的作用。

表 6-2. DSA GUID 与调用 ID 汇总

| 对象 | 属性 | 描述 |
| --- | --- | --- |
| NTDS Settings | `objectGUID` | 在域控制器的整个生命周期内唯一标识该域控制器。此属性值称为 DSA GUID。 |
| NTDS Settings | `invocationId` | 唯一标识域控制器上的 Active Directory 数据库实例。此属性值称为调用 ID。当域控制器从备份还原，或检测到 VM Generation ID 发生变化时，调用 ID 会被重置。 |

##### 高水位向量（High-Watermark Vector）

高水位向量（High-Watermark Vector，HWMV）表示目标 DC 从某个直接源复制伙伴取得 NC 更新时的续传位置。MS-DRSR 的 repsFrom 状态同时关联源 DSA GUID、源 Invocation ID 和 USN_VECTOR。这里的 USN 属于直接源的本地序列范围。

DC 按 NC 副本及直接入站复制伙伴维护相应的进度记录。对于通常承载架构、配置及本域 NC 的 DC，这些分区分别具有自己的复制状态；应用分区及 GC 部分副本也有适用的状态。下一个复制周期利用对应源的进度确定候选更新范围，不会拿其他源的 USN 直接作为该源的游标。

当一台域控制器准备从某个复制伙伴拉取命名上下文的更改时，会将 HWMV 中该伙伴对应的最高 USN 作为请求信息的一部分发送给对方。复制伙伴会将这个值与自己当前的最高 USN 进行比较，以确定需要发送哪些更改。下一节将介绍最新性向量如何进一步筛选这些更改。

继续前面的示例，DC A 和 DC B 的 HWMV 表如表 6-3 和表 6-4 所示。

表 6-3. DC A 的高水位向量表

| 命名上下文 | 复制伙伴 | 上次接收更新的最高 USN |
| --- | --- | --- |
| 域命名上下文 | DC B 调用 ID | 2506 |
| 域命名上下文 | DC C 调用 ID | 3606 |

表 6-4. DC B 的高水位向量表

| 命名上下文 | 复制伙伴 | 上次接收更新的最高 USN |
| --- | --- | --- |
| 域命名上下文（Domain NC） | DC A 调用 ID（Invocation ID） | 1006 |
| 域命名上下文 | DC C 调用 ID | 3606 |

##### 最新性向量（Up-to-Dateness Vector）

最新性向量（Up-to-Dateness Vector，UTDV）也是每台域控制器独立维护的一张表，用于提高命名上下文复制的效率。它的主要作用是执行复制抑制（Replication Dampening），减少不必要的复制流量，并避免更改在域控制器之间反复传播。

每个 NC 副本具有适用的最新性向量状态。在 MS-DRSR 中，向量条目由发起数据库实例的 Invocation ID、已覆盖的发起更新 USN 上界以及用于延迟报告的最近同步时间组成。若某条目为 (I, N)，它表示该副本掌握 I 所发起、USN 不大于 N 的适用更新；N 是覆盖进度，不一定恰好等于最近一条实际发起写入的 USN。条目不只涉及直接伙伴，也不意味着必须包含林中曾存在过的每一台 DC。

最新性向量与高水位向量配合使用，以减少复制流量。当域控制器发起命名上下文复制请求时，会将该 NC 对应的最新性向量一并发送给复制伙伴。源伙伴据此筛选更新：它不仅会排除已经发送过的更改，还会排除目标域控制器可能已经从其他复制伙伴接收过的更改。这样可以避免同一项更改被重复发送给同一台域控制器，这种机制称为*传播抑制（Propagation Dampening）*。

现在重新查看示例复制场景，并加入第三台域控制器 DC C。表 6-5 列出了各个步骤之后的 USN 值。

表 6-5. 包含 DC C 的 USN 值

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

DC C 接收到由 DC A 发起的更新后，也可能尝试将这些更新复制给 DC B；但 DC B 已经直接从 DC A 接收了这些更改。为避免复制循环，DC C 会检查 DC B 的最新性向量，从而得知这些更新不需要再次发送。

加入 DC C 后，再来看三台域控制器的向量表。表 6-6、表 6-7 和表 6-8 分别展示了 DC A、DC B 和 DC C 的 HWMV 与 UTDV。

表 6-6. DC A 的高水位向量和最新性向量表

| 命名上下文 | 复制伙伴 | 高水位向量（上次更新的 USN） | 最新性向量 |
| --- | --- | --- | --- |
| 域 NC | DC B 调用 ID | 2506 | 2506 |
| 域 NC | DC C 调用 ID | 3756 | 3756 |

表 6-7. DC B 的高水位向量和最新性向量表

| 命名上下文 | 复制伙伴 | 高水位向量（上次更新的 USN） | 最新性向量 |
| --- | --- | --- | --- |
| 域 NC | DC A 调用 ID | 1006 | 1006 |
| 域 NC | DC C 调用 ID | 3756 | 3756 |

表 6-8. DC C 的高水位向量和最新性向量表

| 命名上下文 | 复制伙伴 | 高水位向量（上次更新的 USN） | 最新性向量 |
| --- | --- | --- | --- |
| 域 NC | DC A 调用 ID | 1006 | 1006 |
| 域 NC | DC B 调用 ID | 2506 | 2506 |

请注意，现在每台域控制器都会为其复制的其他域控制器维护最新性向量。当 DC B 从 DC C 拉取更改时，会在请求中附带自己的最新性向量表。DC C 检查该表后，就能发现 DC B 已经从 DC A 接收过相应更改。这样既能避免可能发生的无限复制循环，也能减少网络中的无效复制流量。

##### 补充原理：为什么同时需要 HWM 与 UTDV？

HWM 与 UTDV 分别回答两个问题。假设同一个 Domain NC 由 A、B、C 三台可写 DC 承载，且三个数据库实例均未发生恢复或重置。

![发起更新、本地 USN 与两个复制向量](./image/diagrams/ad-replication-usn-vectors.svg)

*补充示意图：一项在 A 上发起的更新经过不同路径传播；B 向 C 请求增量时，HWM 允许该更新成为候选，但 UTDV 表明 B 已拥有它。图中箭头表示更新传播或增量请求的方向，不代表固定站点拓扑。*

| 状态 | 示例 | 解释 |
| --- | --- | --- |
| 发起更新标识 | (Invocation ID A, USN 101) | 更新最初产生于 A 的当前数据库实例 |
| B 上的本地 USN | 501 | B 接收并应用该更新时的本地序列值 |
| C 上的本地 USN | 901 | C 接收并应用同一更新时的本地序列值 |
| B 对 C 的 HWM | 900 | B 尚未扫描 C 的本地更新序列 901 |
| B 的 UTDV 对 A 的条目 | 101 或更高 | B 已覆盖 A 发起的该更新 |

A 修改某个对象的 description 属性，赋予本次更新发起身份 A/101。B 与 C 分别复制这项变化，并以自己的本地 USN 记录应用过程。虽然两个副本的本地 USN 不相同，属性的发起更新元数据仍然指向 A/101。

随后 B 向 C 请求增量复制。C 根据 B 提供的高水位进度筛选本地候选更新：901 大于 900，因此这项变化进入候选范围。但 C 还需要考虑 B 提供的 UTDV；既然 B 已覆盖 A/101，就没有必要再次发送这一属性变化。HWM 减少对直接源旧状态的扫描，UTDV 避免由不同路径传播同一发起更新造成的冗余。

这也解释了为什么不能将 HWM 与 UTDV 的数值机械地设为相同：前者处于直接复制源的本地序列空间，后者以发起数据库实例为维度描述已知更新的范围。原表 6-6 至 6-8 保留其示意数值；实际记录值取决于完成的复制周期、源向量及各 NC 的更新历史，不可仅根据表 6-5 的本地 USN 推算。

**复制协议与属性元数据的衔接**

目标 DC 通常通过目录复制协议（Directory Replication Service Remote Protocol，MS-DRSR）的 IDL_DRSGetNCChanges 请求取得某个 NC 的更新。请求关联 NC、源 Invocation ID、续传 USN 状态和目标的最新性向量。源 DC 按请求的范围与已知更新状态生成回复；当数据不能一次返回时，复制周期可以包含多次请求和回复。

属性的发起更新元数据（Attribute Stamp）则记录版本、发起变更时间、发起数据库 Invocation ID 与发起 USN。接收副本保留适用的来源元数据，并维护自己的本地更新进度。属性版本与发起时间用于相应的冲突比较，USN 与向量用于更新跟踪；两种机制不能相互替代。对于组成员等链接属性，还要考虑链接值复制的独立元数据。

目录数据库恢复时，如果受支持的恢复过程改变 Invocation ID，复制伙伴便可以区分新的数据库世代与旧世代，避免错误地复用旧更新范围。虚拟化 DC 的保护依赖实际支持的 VM-Generation ID 机制和恢复流程；不能将任意快照回滚视为安全的 AD 恢复方式。

参考：[MS-DRSR：repsFrom](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/3ef27d3c-b9c9-4404-8e53-ebf3a64a9a10)、[ReplUpToDateVector](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/8cb40d62-a51d-47e3-9b4e-0837edffd61c)、[AttributeStamp](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-drsr/2973bb80-c8ed-450d-a981-59639e09820b)、[Microsoft：虚拟化域控制器与 USN 回滚](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/virtualized-domain-controllers-hyper-v)。

##### 回顾

本节的关键内容如下：

- Active Directory 被划分为多个相互独立的命名上下文（NC），每个 NC 分别进行复制。
- 每个 NC 都保存多种复制元数据。
- 对于每台域控制器上的每个 NC，系统都会维护一张高水位向量表，其中为每个直接复制伙伴保留一个条目。该表中的值会在复制周期中更新。
- 对于每台域控制器上的每个 NC，系统还会维护一张最新性向量表，其中为曾在该 NC 中发起过写入的每台域控制器保留一个条目。每个条目包含：
  - 发起数据库实例的 Invocation ID（不是 DSA 对象的 objectGUID）；
  - 已覆盖的发起更新 USN 上界；
  - 用于复制延迟报告的最近同步时间。

这些值也会在复制周期中更新。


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
- 该属性的 USN 设置为 1000（此事务的 USN）。
- 该属性的版本号设置为 1。
- 该属性的时间戳设置为对象的创建时间。
- 该属性的源服务器全局唯一标识符( Globally Unique Identifier ,GUID )设置为 DC A 的 GUID。
- 该属性的源服务器 USN 设置为 1000（此事务的 USN）。

这些信息可以说明有关该用户的几件事：

- 该用户是在此域控制器上的事务 1000 期间创建的（`uSNCreated` `= 1000`）。
- 该用户最后一次更改是在事务 1000 期间（`uSNChanged` `= 1000`）。
- 该用户的属性从未修改过其原始值（属性版本号 = 1），并且这些值是在事务 1000 期间设置的（各属性的 USN = 1000）。
- 每个属性最后一次由源服务器 DC A 在事务 1000 期间设置（源服务器 GUID 和源服务器 USN）。

前面的讨论展示了两个对象级值( per-object values )和五个属性级值( per-attribute values )发生了更改。虽然 `uSNChanged` 和 `uSNCreated` 是 Active Directory 中每个对象上的实际属性，但对象的属性只能拥有值，不能包含其他属性，例如版本号。

实际上，对于任意给定对象的每个属性，所有按属性的复制元数据( replication metadata )（属性版本号( Property Version Number )、更改时间( Time-Changed )、源 DC GUID( Originating-DC-GUID )、源 USN( Originating-USN )、属性 USN( Property-USN )）会一起编码为单个字节字符串，并作为对象的非复制属性( nonreplicated attribute ) `replPropertyMetaData` 存储。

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
- 每个属性上次由原始服务器 DC A 在事务 1000 期间设置（原始服务器 GUID 和原始服务器 USN）。




![How metadata is modified during replication](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663380.webp)


图 6-12. 复制期间元数据如何修改

##### 步骤 3:在域控制器 B( Domain Controller B ,DC B )上更改用户密码

现在，DC B 上已复制且可写的用户对象发生了一次原始写入( Originating Write )，即密码更改。由于距最初创建该用户已过去一段时间，因此分配给此密码更改事务的更新序列号( Update Sequence Number ,USN )为 3777。更改密码时，用户的 `uSNChanged` 属性被修改为 `3777`。此外，密码属性(且仅密码属性)按以下方式修改:

- 设置密码值。
- 该属性的 USN 设置为 3777(此事务的 USN)。
- 该属性的版本号设置为 2。
- 该属性的时间戳设置为事务 3777 发生的日期/时间。
- 该属性发起服务器的全局唯一标识符( Globally Unique Identifier ,GUID )设置为服务器 B 的 GUID。
- 该属性的发起服务器 USN 设置为 3777(此事务的 USN)。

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
- 除一个属性外，所有属性最后一次均由始发服务器 DC A 在事务 1000 期间设置(始发服务器 GUID 和始发服务器 USN)。
- 密码自创建以来首次被修改(密码版本号 = 2)是在事务 1333 期间(密码的 USN = 1333)，并且它是在 DC B 上的事务 3777 期间被修改的(始发服务器 GUID 和始发服务器 USN)。

以上就是复制期间对象和属性元数据的修改方式。现在让我们来看看复制究竟是如何发生的。

#### 两个服务器之间命名上下文( Naming Context ,NC)的复制

在以下示例中,一个域中有五台服务器:服务器 A、服务器 B、服务器 C、服务器 D 和服务器 E。它们复制的是哪个 NC、哪些服务器与哪些其他服务器进行复制都无关紧要(因为它们不必都彼此直接复制),因为任意两个服务器的复制过程仍然相同。复制过程分为五个步骤:

1. 启动与伙伴的复制。
2. 伙伴确定要发送哪些更新。
3. 伙伴将更新发送到发起服务器。
4. 发起服务器处理这些更新。
5. 发起服务器检查自身是否已是最新。

##### 步骤 1:启动与复制伙伴( Replication Partner )的复制

复制在任何时候都只在两台服务器之间进行。因此,我们以服务器 A 和服务器 B 为例,它们是复制伙伴。

在服务器 A 上的复制计划( Replication Schedule )所指示的某个时间点,服务器 A 针对特定命名上下文( Naming Context ,NC )启动与服务器 B 的复制,并请求其尚未拥有的任何更新。这是一次从服务器 B 到服务器 A 的单向更新传输。在此复制周期( Replication Cycle )中,不会向服务器 B 传递任何新更新,因为若要进行此类传递,需要由服务器 B 发起复制。

服务器 A 通过向服务器 B 发送复制请求以及五条重要的复制元数据( Replication Metadata )(即与复制过程本身相关的数据),来启动复制。这五条元数据如下:

- 服务器 A 希望接收其更新的 NC 的名称
- 在此复制周期中,服务器 A 希望接收的最大对象更新数
- 在此复制周期中,服务器 A 希望接收的最大值数量
- 服务器 B 的更新序列号( Update Sequence Number ,USN ),该值来自服务器 A 针对此 NC 的高水位矢量( High-Watermark Vector )
- 服务器 A 针对此 NC 的最新性矢量( Up-to-Dateness Vector )

指定最大对象更新数和属性值数对于限制网络带宽消耗非常重要。如果某台服务器自上一个复制周期以来产生了大量更新,则限制单个复制数据包( Replication Packet )中复制出的对象数量,意味着不会因在一个巨型数据包中复制这些对象而过度占用网络带宽。相反,复制会在整个复制周期内分解为更小的数据包。一旦某个命名上下文的复制周期已启动,它就会复制所有更改,无论需要多少个数据包或花费多长时间,除非域控制器( Domain Controller ,DC )之间的连接彻底失败。

> **警告**：上一段中关于复制计划行为的表述看似微妙，实则至关重要。计划仅定义复制可以*开始*的时间。一旦复制周期开始，它就不会停止，直至完成（或连接中断）。即使计划时间已过，情况依然如此。

此步骤如图 6-13所示，图中表明：虽然复制的发起发生在服务器 A 上名为 xxxx 的命名上下文（ NC ）（其中 xxxx 可表示架构 NC、配置 NC、应用程序分区或任何域 NC），但实际复制稍后将从服务器 B 到服务器 A 进行。




![Initiating replication with Server B for NC xxxx](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663381.webp)


图 6-13. 为 NC xxxx 发起与服务器 B 的复制

##### 步骤 2:复制伙伴( Replication Partner )确定要发送哪些更新

服务器 B 接收所有这些元数据，并确定需要针对此命名上下文( Naming Context ,NC)发回哪些更新。首先，服务器 B 确定其 NC 副本自身的最高已提交更新序列号( Update Sequence Number ,USN)，并将其与服务器 A 从其高水位标记向量表( High-Watermark Vector Table ,HWMV)提交的 USN 进行比较。假设已有一些更新发生，服务器 B 就能立即知道自服务器 A 上次与服务器 B 复制以来发生了多少更新。这必然成立，因为在上一复制周期中，服务器 A 的 HWMV 已使用服务器 B 针对该 NC 的最高已提交 USN 进行了更新。因此，两个 USN

假设服务器 B 有四项要发送给服务器 A 的更新：一项原始写入( originating write )（服务器 B 的更新序列号( Update Sequence Number ,USN) 为 1111），以及三项复制写入( replicated writes )（服务器 B 的 USN 分别为 1109、1110 和 1112）。之所以是四项，是因为在此示例中，1112 是服务器 B 上最后一次更新，而 图 6-13 中服务器 A 针对服务器 B 上 xxxx 的高水位标记向量( High-Watermark Vector ,HWMV) 中的 USN 为 1108。因此，我们从 1109 开始查找更新，一直到服务器 B 上的最后一次更新，即 1112。前两项复制写入（服务器 B 的 USN 1109 和 1110）源自服务器 E（服务器 E 的 USN 567 和 788），还有一项（服务器 B 的 USN 1112）源自服务器 D（服务器 D 的 USN 2345）。如 表 6-9 所示。

表 6-9. 可能要发送的更新

| 服务器 B USN | 发起域控制器( Domain Controller ,DC)的全局唯一标识符( Globally Unique Identifier ,GUID) | 发起域控制器 USN |
| ------------ | ---------------------------------------------------------------------------------------------- | ------------------ |
| 1109         | 服务器 E 的 GUID                                                                               | 567                |
| 1110         | 服务器 E 的 GUID                                                                               | 788                |
| 1111         | 服务器 B 的 GUID                                                                               | 1111               |
| 1112         | 服务器 D 的 GUID                                                                               | 2345               |

根据 图 6-13，服务器 A 已经有服务器 D 的 2345 更新，因为服务器 A 针对服务器 D 的最新性向量( Up-to-Dateness Vector ,UTDV) 中的 USN 为 2350。因此，服务器 A 和服务器 B 都已经有服务器 D 的 2345 更新，无需再次通过网络发送该更新来浪费带宽。（如前所述，过滤之前已见过的更新以防止它们在服务器之间持续发送的做法称为“传播抑制( propagation dampening )”。）

既然你已经了解高水位标记向量和最新性向量如何帮助服务器 B 确定需要发送哪些更新，下面来看看服务器 B 用于确定所需数据的确切过程。

当服务器 B 收到来自服务器 A 的更新请求时，将发生以下步骤：

1. 服务器 B 复制其针对服务器 A 的最新性向量( up-to-dateness vector )。
2. 可以这么说,服务器 B 将该表暂时搁置一旁,并在整个命名上下文( naming context )中搜索 `uSNChanged` 值大于服务器 A 的高水位向量( high-watermark vector )条目中针对服务器 B 的 USN 值的所有对象。随后,将该列表按 `uSNChanged` 升序排序。
3. 服务器 B 初始化一个空的输出缓冲区,用于添加要发送给服务器 A 的更新条目。它还初始化一个名为 Last-Object-USN-Changed 的值,用于表示此特定复制会话中发送的最后一个对象的 USN。该值并非任何特定对象的属性,只是一段简单的复制元数据。
4. 服务器 B 按 `uSNChanged` 升序枚举对象列表,并对每个对象使用以下算法:
   - 如果该对象已被添加到输出缓冲区,服务器 B 将 Last-Object-USN-Changed 设置为当前对象的 `uSNChanged` 属性值,并继续枚举下一个对象。
   - 如果该对象尚未被添加到输出缓冲区,服务器 B 将测试该对象是否包含需要发送到目标端的更改。对于当前对象的每个属性,服务器 B 获取该属性的 Originating-DC-GUID ,并从服务器 A 的 UTDV 中查找与该 GUID 对应的 USN。根据该条目,服务器 B 查看 Originating-USN。如果服务器 B 上该属性的 Originating-USN 大于服务器 A 的 UTDV 条目值,则该属性需要发送。
   - 如果需要发送更改,则将更新条目添加到输出缓冲区。服务器 B 将 Last-Object-USN-Changed 设置为当前对象的 `uSNChanged` 属性值,并继续枚举下一个对象。
   - 如果不需要发送更改,服务器 B 将 Last-Object-USN-Changed 设置为当前对象的 `uSNChanged` 值,并继续枚举下一个对象。

> **注意**：枚举过程中，如果达到所请求的对象更新条目或值的限制，枚举将提前终止，并将名为 `More-Data` 的标志设置为 `True`。如果枚举完成时未触及任一限制，则 `More-Data` 设置为 `False`。

##### 步骤 3：伙伴服务器向发起服务器发送更新

服务器 B 根据服务器 A 尚未从其他来源看到的更新，确定应发回的更新列表。然后，服务器 B 将此数据发送到服务器 A。此外，如果 `More-Data` 设置为 `False`，还会返回一项额外的元数据。服务器 B 返回的信息包括：

- 来自服务器 B 的输出缓冲区更新
- 服务器 B 的 Last-Object-USN-Changed 值（即服务器 A 要为服务器 B 的命名上下文( Naming Context ,NC )插入到高水位标记向量( High-Watermark Vector ,HWMV )中的值）
- `More-Data` 标志
- 服务器 B 针对此 NC 的最新性向量( Up-to-Dateness Vector )（仅在 `More-Data` 设置为 `False` 时发送）

如图 6-14所示。

![Server B sends the updates to Server A for NC xxxx](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663382.webp)

图 6-14. 服务器 B 向服务器 A 发送 NC xxxx 的更新

如果服务器 B 计算出服务器 A 已是最新状态且不需要更新，则仅向服务器 A 返回最后两项元数据。这种情况可能在以下情形下发生：服务器 B 上该 NC 的最高已提交更新序列号( Update Sequence Number ,USN )与服务器 A 传递的 HWMV 条目相同（即自上次复制周期以来未发生更新），

##### 步骤 4：发起服务器处理更新

服务器 A 接收数据。对于接收到的每个更新条目，服务器 A 分配一个更新序列号( Update Sequence Number ,USN )，并启动一个数据库事务，以更新其自身副本的活动目录( Active Directory ,AD )数据库中的相关对象。该对象的 `uSNChanged` 属性设置为该事务的 USN。然后提交数据库事务。对接收到的每个更新条目重复此过程。

处理完所有更新条目后，服务器 A 针对服务器 B 的高水位矢量( high-watermark vector )中的 USN 设置为从服务器 B 收到的最后更改对象的 USN（Last-Object-USN-Changed）。换句话说，服务器 A 现在知道，它与服务器 B 保持同步，直到刚刚发送过来的最后一个更改。

服务器 A 收到的 Last-Object-USN-Changed 使其能够知道服务器 B 所做的最后更新。这将在下一个复制周期( replication cycle )中使用。在前面的示例中，发送到服务器 A 的最高更新是 USN 1111。服务器 B 的 USN 1112 更新实际上并未发送，因为服务器 A 已经看到它。但是，服务器 B 随数据返回的 Last-Object-USN-Changed 仍然是 1112，而不是 1111。

##### 步骤 5:发起方服务器检查自身是否已是最新

服务器 A 现在检查 `More-Data` 标志。如果 `More-Data` 设置为 `True`,服务器 A 返回步骤 1,再次与服务器 B 开始复制并请求更多更新。如果 `More-Data` 设置为 `False`,则说明所有更新都已从服务器 B 接收完毕,最后服务器 A 的最新性矢量( Up-to-Dateness Vector ,UTDV )本身也会被更新。

最新性矢量使服务器 A 能够识别服务器 B 已见到哪些原始更新( Originating Update ),从而通过复制得知它自己现在已见到哪些原始更新。服务器 A 不会用收到的矢量直接替换自身的最新性矢量,而是逐项检查接收到的表中的条目,并执行以下两种操作之一。如果某台服务器的条目未出现在自己的 UTDV 中,就将其添加到表中,这样服务器 A 便知道,对于一台新服务器而言,它现在已经更新到了某个特定层级;如果某台服务器的条目已列在服务器 A 的 UTDV 中,而收到的值更高,就用该更高的值修改自己保存的表副本——毕竟它现在已经由那台服务器更新到了这个新层级,所以最好把这一事实记录下来。

表 6-10 展示了步骤 1 之前和步骤 5 之后,服务器 A 在 xxxx 命名上下文( Naming Context )中的最新性矢量和高水印矢量( High-Watermark Vector ,HWMV )。

表 6-10. 更新前后服务器 A 的 UTDV 与 HWMV 状态

|               | 服务器 B 的 HWMV | 服务器 B UTDV | 服务器 C UTDV | 服务器 D UTDV | 服务器 E UTDV |
| ------------- | ----------------- | ------------- | ------------- | ------------- | ------------- |
| 步骤 1 之前 | 1108              | 1108          | 100           | 2350          | 540           |
| 步骤 5 之后  | 1112              | 1111          | 100           | 2350          | 790           |

##### 小结

以下要点总结了命名上下文之间的复制:

- 高水印矢量用于检测需要在复制伙伴之间发送的更新。
- 最新性矢量用于传播抑制( Propagation Dampening ),对更新进行筛选,使伙伴只传输发起方服务器尚未见到的更新。
- 每个对象上的 `uSNChanged` 属性用于确定哪些对象可能需要作为更新发送给发起方服务器。

> **注意**：如果需要，您可以使用 Active Directory 站点和服务管理单元强制手动复制域控制器( Domain Controller ,DC) 上的特定命名上下文( Naming Context ,NC)。浏览到要通过其进行复制的连接对象，右键单击该对象，然后选择“立即复制”。也可以使用 *repadmin* 实用工具从命令行执行此操作。

使用 Windows PowerShell，您可以使用 *Sync-ADObject* cmdlet 强制复制特定对象。不过，没有可一次性同步整个分区的 cmdlet。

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

普通单值属性的并发修改可能需要选出一个最终值，但多值属性的复制粒度并不总是整个属性。对于适用的链接属性，AD DS 支持以单个链接值为单位维护复制元数据。这种机制称为链接值复制（LVR），从 Windows Server 2003 林功能级别开始支持。旧版环境及未转换的历史链接值需要结合具体版本理解。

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




Active Directory 如何处理重复的帐户值

虽然复制引擎通过使用对象的 GUID 篡改 RDN 来处理重复的 RDN，但 Active Directory 处理重复 `sAMAccountName` 和 `objectSID` 安全标识符( Security Identifier ,SID)值的过程是完全独立的。这些类型重复项的检测发生在各种操作（如登录或对象名称解析）期间，当域控制器搜索对象并发现多个匹配项时。

首先，让我们看看重复的 `sAMAccountName` 值。当发现重复的用户或计算机 `sAMAccountName` 时，最新的对象保持原样。其他对象的 `sAMAccountName` 值将更改为模式 `$DUPLICATE-`*`<RID>`*，其中 *`<RID>`* 是对象 SID 的相对标识符( Relative Identifier ,RID)组件。

第二种情况是重复的 `objectSID` 值。这不应该发生，因为系统会生成 SID，但域控制器回滚场景可能会导致重复的 SID，因为 RID 会被重用。当域控制器遇到重复的 SID 时，具有该 SID 的所有用户或计算机将立即从域中删除。

在这两种情况下，都会在发现并解决重复项的域控制器的系统事件日志中记录一个事件。有关这些事件的信息，请参阅以下链接：

- http://technet.microsoft.com/en-us/library/ee410964(v=ws.10).aspx
- http://technet.microsoft.com/en-us/library/ee410964(v=ws.10).aspx

##### 复制冲突解决方案

假设服务器 A 首先从服务器 B 拉取更新，再从服务器 C 拉取更新。当 A 处理 C 发来的更新时，发现它与此前从 B 接收的更新发生冲突。根据相应的复制元数据，A 判定 C 发起的更新优先。此时 A 与 C 的对应属性值已经一致，但 B 的副本还需要更新。

在后续复制过程中，B 从 A 获得 C 发起的更新。由于复制元数据保留了更新的原始发起信息，B 可以采用与 A 相同的规则解决冲突，并最终采用一致的属性值。这样，各个目录副本能够逐渐收敛，而不需要由一个中央服务器重新裁决每次冲突。

如果某台 DC 在本地写入完成后、尚未将更新复制给其他 DC 之前永久损坏，这些仅存在于该副本中的更新可能丢失。

> **注意**：另一种情况是，如果该服务器很久之后才重新上线，并尝试将这些更改复制回 Active Directory，那么发生冲突解决的可能性就会大得多（如果该服务器上所做的许多更改，后来在其他服务器上以更近的时间点已对 Active Directory 做了相同更改，则该服务器会在冲突中失败）。这不是什么问题，但属于您需要了解的情况。

### 6.3. 常见复制问题

在实际环境中或有关活动目录( Active Directory )复制的讨论中，常常会遇到几个问题。虽然这些问题你都不希望碰上，但了解它们仍然很重要，这样你就能识别其症状并准备好应对措施。

#### 残留对象

残留对象（Lingering Object）是指某个目录副本中仍然存在，但其他副本已删除并完成相应删除记录回收的对象。典型情况是 DC 长期无法进行入站复制，时间超过墓碑生存期（Tombstone Lifetime），随后又恢复连接。第 18 章将详细介绍删除记录的生命周期。根据林建立时采用的 Windows Server 版本及其配置，墓碑生存期可能为 60 天或 180 天。

如果 DC 错过删除操作，而其他副本又已经清除了相应的删除记录，它便可能保留不再应存在的对象。这会造成目录数据不一致，例如不同 DC 返回不同的用户、联系人或打印机对象；Exchange 地址列表可能显示过期条目，用户也可能发现已经取消发布的打印队列。残留的安全主体还可能带来身份管理方面的问题，因此不能将其仅视为显示异常。

其他 DC 的目录服务事件日志也可能记录残留对象相关的复制问题。管理员需要先阻止不一致对象进一步传播，再检查并修复存在问题的目录副本。

首先,在所有域控制器( Domain Controller ,DC)上启用*严格复制一致性*( Strict Replication Consistency )。此设置的作用是:当域控制器检测到有尝试复制残留对象( Lingering Object )的行为时,它会隔离相应的复制伙伴( Replication Partner )。当残留对象被复制回林( Forest )中时,删除操作实际上会被撤销,该对象将还原为残留对象所在域控制器上的状态。这种行为并非我们所期望的。若要启用严格复制一致性,请设置以下注册表设置:




```
Path: HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\NTDS\Parameters
Value Name: Strict Replication Consistency
Value Type: REG_DWORD
Value: 1
```

> **注意**：可以使用 *repadmin* 在林的每台域控制器( Domain Controller ,DC )上启用严格复制一致性。为此，请运行以下命令：*repadmin /regkey \* +strict*。

若要清理域控制器上的残留对象( Lingering Object )，最简便的方法是先降级该域控制器，然后再将其重新提升。如果无法这样做，可以利用 *repadmin* 中的残留对象清理功能。此时需要选择一台域控制器作为权威源，Active Directory 将检查你正在清理的域控制器上的每个对象是否也存在于你的“权威源”DC 上。

若要对照 *DC05* 检查 *DC17* 的域分区( Domain Partition )（*contoso.com*）中是否存在残留对象，请执行以下步骤：

1. 通过运行以下命令解析 *DC05* 的 DSA GUID（以粗体显示）：*repadmin /showrepl DC05*。这会生成如下输出：

   

   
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


   上述命令包含三个参数：要检查的域控制器（*DC17*）、源域控制器的 DSA GUID（*67c1*...）以及要验证的分区的 DN（*dc=contoso,dc=com*）。

3. 查看 *DC17* 事件日志( Event Log )中记录的事件（事件 1938、1946 和 1942），以获取将要删除的对象列表。

4. 再次运行删除残留对象命令，但不要使用 */advisory_mode* 开关，以从 *DC17* 的域分区中删除残留对象：

   

   
```
   repadmin /removelingeringobjects DC17 67c1ee19-4706-4c56-b1cb-3a299541376e 
   dc=contoso,dc=com
```


需要对 *DC17* 承载的每个命名上下文( Naming Context ,NC )重复上述步骤。这包括配置命名上下文、DNS 命名上下文以及任何全局编录( Global Catalog ,GC )分区。

#### USN 回滚

随着虚拟化技术普及，USN 回滚（USN Rollback）成为域控制器维护中必须理解的问题。它可能导致目录更新无法被其他 DC 正常复制，并造成账户、密码和其他目录数据不一致。传统风险主要来自不受支持的虚拟机快照回退或磁盘映像恢复。Windows Server 2012 引入了虚拟化域控制器保护机制，第 9 章将进一步介绍。本节先解释没有这些保护机制时 USN 回滚如何影响复制。

此前介绍过，USN 是域控制器本地用于标记数据库更新的递增序列。它可以理解为数据库实例的逻辑时钟，而不是实际的日期和时间。如果将数据库恢复到过去的状态，却继续使用原来的数据库实例身份，曾经使用过的 USN 就可能再次分配给新的更新。图 6-15 展示了这一过程：

1. 在 USN 为 5 时，管理员创建虚拟机( Virtual Machine ,VM )的快照。
2. 在本地进行多次更改，USN 递增到 9。
3. 接下来，管理员回滚快照。USN 现在为 5。
4. 再次进行多次更改，它们被分配 USN 6 到 9。

关键在于第 4 步：回退后产生的新更新重新使用了旧的 USN。如果其他 DC 已经记录过这些序列号，而数据库实例标识没有改变，它们可能将新更新误认为已经复制过的数据。




![Active Directory’s logical clock—the USN](./image/6.%20Site%20Topology%20and%20Active%20Directory%20Replication/httpatomoreillycomsourceoreillyimages1663383.webp)


图 6-15. Active Directory 的逻辑时钟——USN

为了更好地理解，回想一下我们之前讨论过，DC 会在其高水位标记向量表( high-watermark vector tables )中跟踪它们从其他 DC 复制的更改。让我们再次审视前面的场景，考虑图 6-16中所示的复制过程：

1. 在 T1，DC-A 的 `highestCommittedUSN` 为 `100`。DC-B 的高水位标记向量( High-Watermark Vector ,HWMV )反映了这一点，且这两个 DC 处于同步状态。
2. 在 T2，管理员在虚拟机监控程序( Hypervisor )中对 DC-A 创建快照。
3. 在 T3，管理员在 DC-A 上创建 75 个用户，使 DC-A 的 `highestCommittedUSN` 增加到 `175`。DC-B 复制这些更改并更新其 HWMV，以反映它已从 DC-A 复制到更改 175。
4. 在 T4，管理员将 DC-A 回滚到创建快照之前的状态。DC-A 的 `highestCommittedUSN` 现在再次为 `100`。
5. 在 T5，管理员在 DC-A 上创建 15 个用户，使 DC-A 的 `highestCommittedUSN` 增加到 115。DC-B 通过检查其 HWMV 并向 DC-A 请求更新序列号( Update Sequence Number ,USN ) 175 之后的任何更改，开始与 DC-A 进行复制周期。DC-A 回复称没有更改可发送。

在这个示例中，DC-A 回退后产生的更新无法被已经记录了更高复制水位的 DC-B 正常获取。这种状态会使目录副本失去一致性。Windows Server 包含检测 USN 回滚的机制，检测到异常时会记录目录服务事件并限制相关复制操作。Windows Server 2012 及后续版本在支持 VM-Generation ID 的虚拟化平台上，可识别特定的虚拟机状态回退并触发保护措施，例如更新数据库实例标识，使复制伙伴能够正确识别新的更新。此保护依赖受支持的虚拟化与恢复机制，不应将直接还原底层数据库文件或磁盘映像视为受支持的恢复方式。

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

### 6.4. 小结

在本章中,我们探讨了站点拓扑( Site Topology )在 Active Directory 中的重要性,以及它与物理网络之间的关系。我们还讨论了管理复制过程的元数据、系统如何自动跟踪对象和属性的变更、数据在服务器之间的复制方式(包括传播抑制),以及冲突的解决机制。

在第 14 章中,我们将进一步拓展这些知识,介绍 Active Directory 如何管理并自动生成站点内部及站点之间的复制连接。掌握这些内容后,我们便可以继续探讨 Active Directory 中站点和链路( Site Link )的设计原则。

---

## 第7章 搜索 Active Directory

AD 中存储的目录数据对于生成准确的报告和支持关键业务应用至关重要。无论是一次性报表、周期性业务流程，还是与 AD 集成的应用，都可以通过目录查询取得所需数据。要做到这一点，首先需要掌握 LDAP 筛选器（LDAP Filter）的构造方法。

LDAP 筛选器的语法相对简洁，常用运算符也不多。但掌握语法只是第一步：还应了解如何设计高效的查询，避免给域控制器带来不必要的负载，以及如何分析应用程序发起的查询、通过合理的架构和索引设计解决性能问题。

#### 补充原理：LDAP 查询的组成与边界

LDAP Search 不是简单的数据库全表查询。客户端需要指定基准 DN（Base DN）、搜索范围（Scope）、筛选器（Filter）和希望返回的属性，还可以请求相关控制（Controls），例如分页。目录服务根据连接的认证上下文、命名上下文、副本状态和访问控制处理请求。

以 HR OU 为例，Base 只检查 OU 自身；One Level 检查它的直接子对象；Subtree 则检查该 OU 及其后代，但跨命名上下文的实际查询还要结合服务器的引用处理方式。筛选器决定符合条件的对象，属性选择决定请求哪些字段，两者都不是授权机制。

LDAP Bind 用于建立认证状态，Search 用于读取目录条目。使用 Kerberos、NTLM 或其他适用机制认证成功，不代表任意 LDAP 查询或修改都会成功。LDAP 签名、TLS、身份验证及对象 ACL 也分别处理消息完整性、传输保护、身份和授权等不同问题。

参考：[RFC 4511](https://www.rfc-editor.org/rfc/rfc4511.html)、[RFC 4515](https://www.rfc-editor.org/rfc/rfc4515.html)。

### 7.1. 目录信息树

AD DS 将目录数据库保存在每台域控制器的 *ntds.dit* 文件中。DIT 是目录信息树（Directory Information Tree）的缩写，用于描述目录数据的层次结构；在本章的数据库讨论中，它也指承载目录数据的数据库文件。其内部数据组织方式相对简单，与将数据拆分成许多经过范式化设计的关系数据库表的方式有所不同。

#### 数据库结构

从根本上说，DIT 组织为三个关键表：

- 数据表( Data Table )
- 链接表( Link Table )
- 隐藏表( Hidden Table )

此外，Windows Server 2003 及更高版本的域控制器还有几个表，用于 ACL 的单实例存储（安全描述符表( Security Descriptor Table )）以及跟踪对象配额。

##### 隐藏表

隐藏表是一个单行表，Active Directory 在启动时使用它来查找数据表中与配置相关的信息。也就是说，隐藏表包含一个指向数据表中该域控制器的 NTDS Settings 对象的指针。此外，这里还存储了一些其他与配置相关的项。

##### 数据表

数据表保存 Active Directory 数据库中的大部分数据。无论其类别如何（例如，用户还是组织单位( Organizational Unit ,OU)），目录中的每个对象（包括架构( Schema )）都存储在此表中的单独行内。架构中定义的每个属性都构成数据表中的一列，如图 7-1 所示。




![The data table](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663385.webp)


图 7-1. 数据表

> **注意**：你可能会认为，如果对象在架构( schema )中未定义某个属性，却仍为该属性列存储空值，就会带来存储开销。幸运的是，活动目录( Active Directory ,AD) 使用的数据库引擎——可扩展存储引擎( Extensible Storage Engine ,ESE)——非常擅长存储空值，因此以这种方式存储数据并不会产生额外开销。

除了在 AD 中常见的标识符（例如安全主体( security principal )的 SID 或目录中每个对象的 `objectGUID`）之外，数据表还会为表中的每一行使用一个特殊的唯一标识符。该标识符称为*可分辨名称标记( distinguished name tag ,DNT)*，如图 7-1的第一列所示。创建新对象时，会分配下一个可用的 DNT。对象的 DNT 不会被复制，因此同一对象很可能在每个域控制器( Domain Controller ,DC)上具有不同的 DNT。此外，对象被删除后，DNT 不会被重用。

> **注意**：给定数据库中，活动目录( Active Directory ,AD)最多可包含 2,147,483,393（2^31 – 255）个可分辨名称标记( Distinguished Name Tag ,DNT)。因此，如果某个域控制器( Domain Controller ,DC)在其生命周期内已累计存储了这么多对象，那么该 DC 上可能无法再创建新对象。

除 DNT 列之外，图 7-1 中还显示了若干引用。父 DNT( Parent DNT ,PDNT) 列存储的是父 DNT。它是指向数据库中该对象直接父行的指针。在目录中移动对象时，其 PDNT 列项会更新，以匹配对象的新父级。命名上下文 DNT( Naming Context DNT ,NCDNT) 列包含与对象所在的命名上下文( Naming Context ,NC)匹配的命名上下文头( naming context head )的 DNT。NCDNT 列有助于说明应用程序分区( application partition )只是逻辑分区。你会看到，在图 7-1 中，配置( Configuration )和架构( Schema )命名上下文与域( Domain )命名上下文存储在一起。这些 NC 中对象的 NCDNT 项仅指向相关对象的 DNT。

图 7-1 还包括一个祖先( Ancestors )列。祖先列在搜索期间使用，它只是列出了数据库根与该对象之间的所有 DNT。换言之，祖先列表示域中的层次结构。与 PDNT 列一样，移动对象时，祖先列也会相应更新。

如前所述，每个属性的数据都作为数据库中的单独列存储，如 A1 到 A3 等列所示。需要注意的一个细节是，RDNType 列实际上存储对象架构中相对可分辨名称( Relative Distinguished Name ,RDN )属性的 DNT。为了更便于理解图示，我们移除了这一层抽象。

##### 链接表

接下来的这张表——链接表( Link Table ),如图 7-2 所示——负责存储链接属性( Linked Attribute )中的数据。组成员身份就是链接属性数据的一个常见例子。链接的存储方式为:引用正向链接( Forward Link )所指向对象的 DNT、被链接对象的 DNT,以及架构( Schema )中正向链接属性的链接 ID。此外,表中还有若干此处未展示的其他列,分别用于跟踪链接值复制( Linked Value Replication ,LVR )的复制元数据、跟踪在使用回收站( Recycle Bin )时链接是否已被停用,以及为采用 DN-Binary 或 DN-String 语法的属性存储可选的链接数据。




![The link table](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663386.webp)


图 7-2. 链接表

> **注意**：严格来说,LinkBase 列中的值并不是直接指向该属性的正向链接 ID 值。我们在图中简化了这一细节,因为它与本文的讨论无关。

图 7-3 中链接表的图示使内容解释起来更为容易。在本例中,我们可以看到所显示的行正在跟踪 Domain Admins 组中的一个成员身份。具体来说,用户 Brian Desmond(DNT 9601)是 Domain Admins(DNT 5615)的成员。LinkBase 列告诉我们,对应属性的链接 ID 为 2。




![Link table references to the data table](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663387.webp)


图 7-3. 链接表对数据表的引用

##### 安全描述符表

最后,安全描述符表用于在 AD 中实现访问控制列表( Access Control List ,ACL)的单实例存储。该表是在 Windows Server 2003 中引入的,旨在减小 AD 数据库的大小,因为许多组织发现其 AD 数据库的很大一部分被重复的 ACL 所占用。该表的工作原理是存储 `ntSecurityDescriptor` 属性的值以及这些值的校验和。数据表为每个对象存储指向 ACL 的指针(指向安全描述符表中的相应行),因此对于共享同一 ACL 的对象,该 ACL 只需存储一次。

### 7.2. 搜索数据库

客户端通常通过 LDAP 搜索操作查询 AD。LDAP 筛选器用于描述所需对象应满足的条件，域控制器上的查询处理器将这些条件转换为从目录数据库中定位和读取记录的内部操作。本节介绍如何构造筛选器，从目录中获取所需数据。

你可以使用任意数量的工具来实际执行搜索。我们推荐 [AdFind](http://bit.ly/10zCBE7) 以及 Windows 附带的 LDP。我们在第 3 章中介绍了 LDP，因此这里假定你在使用 LDP 之前已花几分钟复习了第 3 章。

#### 筛选器运算符

最基本的筛选器指定一个属性及其匹配条件。例如，要查找 `department` 属性值为 `Accounting` 的对象，可以使用 `(department=Accounting)`。这里的 `department` 是属性名称，`Accounting` 是待匹配的值。除了相等运算符（`=`），表 7-1 还列出了其他常用运算符。

表 7-1. LDAP 筛选器运算符

| 运算符 | 描述              |
| -------- | ------------------------ |
| `=`      | 等于                 |
| `<=`     | 小于或等于    |
| `>=`     | 大于或等于 |
| `!`      | 非（取反）           |

大于或等于运算符可用于查询具有某个数值下限的属性。例如，`(pwdLastSet>=1)` 匹配 `pwdLastSet` 为正值的对象，而不是判断账户是否锁定。否定运算符用于匹配不满足给定条件的对象，例如 `(!(department=Accounting))` 表示排除部门属性值为 Accounting 的对象。

> **注意**：否定条件通常难以直接利用属性索引。如果缺少其他能够缩小候选集的条件，域控制器可能需要扫描大量记录。因此，构造筛选器时应关注完整查询的执行代价，而不能仅依据某个属性是否建立了索引来判断效率。

`*` 还可用于存在性匹配（Presence Filter）。例如，`(description=*)` 查找设置了 `description` 属性的对象，而 `(!(description=*))` 则查找没有该属性值的对象。

在属性值中使用 `*` 可以构造子字符串筛选器（Substring Filter）。例如，`(givenName=a*)` 匹配名字以 A 开头的对象，`(title=*vice*)` 匹配职务名称中含有 vice 的对象（例如副总裁）。后者属于中间匹配（Medial Search）。

#### 连接筛选器组件

此前的示例都只针对单个属性设置一个条件。实际查询往往需要组合多个条件，此时可以使用逻辑与（AND）和逻辑或（OR），也可以将两者嵌套使用。表 7-2 列出了相应的布尔运算符。



表 7-2. 布尔运算符

| 运算符 | 说明 |
| -------- | ----------- |
| `&`      | 布尔 AND |
| `|`      | 布尔 OR  |

上一节的 `(department=Accounting)` 不限制对象所属的类，因此也可能返回联系人、组等具有该属性值的对象。若要进一步限定对象类，可以使用 `(&(objectClass=user)(department=Accounting))`。需要注意，`objectClass` 还包含继承关系，例如计算机类继承自 `user`；因此该条件并不严格等同于只查找人员用户。

逻辑或运算符用于匹配多个条件中的任意一个。例如，`(|(department=Accounting)(department=Marketing))` 匹配属于会计部门或市场部门的对象。

最后，如果你想把搜索范围限定为在会计部门或市场部门工作的用户，可以同时使用 AND 和 OR 运算符。为此，你可以使用这样的筛选器：`(&(objectClass=user)(|(department=Accounting)(department=Marketing))`。按线性顺序阅读时，这可能有点难以理解。处理复杂 LDAP 筛选器的一个技巧是将其展开为多行并缩进，类似下面这个示例：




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
adfind -filterbreakdown
 (&(objectClass=user)(|(department=Accounting)(department=Marketing))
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

LDAP 搜索不仅需要筛选器，还需要指定搜索基点（Search Base）和搜索范围（Search Scope）。搜索基点确定目录树中的起始对象，搜索范围决定从该对象出发应检查哪些对象。LDAP 定义三种范围：基级（Base）、单层级（One Level）和子树级（Subtree），如图 7-4 所示。许多目录查询工具默认使用子树搜索，具体取决于工具的实现。




![Search bases](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663388.webp)


图 7-4. 搜索基点

基级搜索只检查搜索基点自身；单层级搜索只检查该基点的直接子对象，不包括基点自身，也不进入更深层的容器；子树搜索则检查基点自身及其所有后代对象。上述范围决定哪些对象进入筛选过程，而不是保证这些对象都会出现在结果中。

回顾图 7-1 可以看到，PDNT（父对象的 DNT）和 Ancestors（祖先对象）列为这类层次结构查询提供了依据，使 AD 能够根据对象的父子关系和祖先关系缩小搜索范围。

要用 AdFind 指定搜索基点,请使用 *-b* 参数。如果你想对 People OU 中的用户执行子树搜索(默认方式),可以使用以下语法:




```
adfind -f "(objectClass=user)" -b "OU=People,DC=cohovines,DC=com"
```


如果你只想对 USA OU 根部的用户执行单层级搜索,可以使用类似下面这样的语法(全部写在一行):




```
adfind -f "(objectClass=user)" -b "OU=USA,OU=People,DC=cohovines,DC=com" 
  -s onelevel
```

#### 使用 LDAP 控件修改行为

除了筛选器、搜索基点和范围，LDAP 请求还可以携带 LDAP 控件（LDAP Control），用于请求服务器采用特定的操作或返回结果方式。每种控件由唯一的 OID 标识，可附带相应的参数。常见用途包括分页返回、服务器端排序等。

有些查询工具会自动附加控件，因此使用者未必能直接察觉。例如，AdFind 通常会为搜索添加分页控件。下面列出 AD 支持的部分搜索相关控件，并说明其中一些控件在 AdFind 中的用法。

- **`LDAP_PAGED_RESULT_OID_STRING` (1.2.840.113556.1.4.319)**

  分页控件允许客户端分多次获取大型结果集，而不是要求域控制器一次返回所有匹配对象。分页请求与服务器返回的 Cookie 配合使用，直至结果全部取回。

- **`LDAP_SERVER_DIRSYNC_OID` (1.2.840.113556.1.4.841)**

  DirSync 是一项 LDAP 功能，允许您向 Active Directory 请求给定命名上下文( Naming Context )中自上次执行搜索以来发生更改的所有对象。更改通过服务器返回的 Cookie 进行跟踪。DirSync 控件仅返回修改过的属性。如果希望当对象的任何属性已修改时返回完整对象，并且运行的是 Windows Server 2012 或更高版本，请改用此控件的 `LDAP_SERVER_DIRSYNC_EX_OID` (1.2.840.113556.1.4.2090) 版本。Microsoft Forefront Identity Manager (FIM) 等应用程序使用 DirSync LDAP 功能来跟踪更改。有关此功能的详细信息，请参阅[此链接](http://bit.ly/11pKMDX)。

- **`LDAP_SERVER_DOMAIN_SCOPE_OID` (1.2.840.113556.1.4.1339)**

  为确保域控制器不返回对其他服务器上存储的结果集的引用( Referral )，请在请求中包含此 LDAP 控件。

- **`LDAP_SERVER_EXTENDED_DN_OID` (1.2.840.113556.1.4.529)**

  启用此 LDAP 控件后，Active Directory 会将每个结果的 SID 和 `objectGUID` 作为结果集中对象 DN 的前缀返回。有关详细信息，请参阅[此链接](http://bit.ly/ZZKTUa)。

- **`LDAP_SERVER_GET_STATS_OID` (1.2.840.113556.1.4.970)**

  这个极为实用的 LDAP 控件可指示 Active Directory 返回查询处理器将如何执行所请求搜索的统计信息,以及结果的性能统计信息。本章稍后会详细讨论此功能。

- **`LDAP_SERVER_NOTIFICATION_OID` (1.2.840.113556.1.4.528)**

  指定此控件后,在请求的对象被修改之前,Active Directory 不会返回结果。这对于跟踪目录中特定对象的更改并对其做出响应很有用。有关详细信息,请参阅[此链接](http://bit.ly/YKqVeY)。

- **`LDAP_SERVER_RANGE_OPTION_OID` (1.2.840.113556.1.4.802)**

  与前面提到的分页结果控件类似,通常您始终需要指定此控件。当您需要检索多值属性中超过域控制器( Domain Controller ,DC)默认返回的最大值数量的值时,可使用范围结果控件。您可以使用此 LDAP 控件的替代实现 `LDAP_SERVER_RANGE_RETRIEVAL_NOERR_OID` (1.2.840.113556.1.4.1948),以确保在请求的值超出可用数量时不返回错误。

- **`LDAP_SERVER_SD_FLAGS_OID` (1.2.840.113556.1.4.801)**

  此控件指定从 `ntSecurityDescriptor`（安全描述符）中读取哪些组成部分。安全描述符不仅包含 ACL，还包含所有者、主要组等信息。调用者是否有权读取所请求的部分，仍取决于相应的权限。

- **`LDAP_SERVER_SEARCH_OPTIONS_OID` (1.2.840.113556.1.4.1340)**

  此通用控件最实用的功能称为*虚拟根*( phantom root )。虚拟根功能使您能够搜索全局编录( Global Catalog ,GC)上托管的所有命名上下文( Naming Context ,NC)(应用程序 NC 除外)。如果您的多域林具有互不相连的命名空间,可使用此控件一次性搜索所有域。在 AdFind 中,使用 *-pr* 开关启用此功能。

- **`LDAP_SERVER_SHOW_DELETED_OID` (1.2.840.113556.1.4.417)**

此控件指示域控制器将已删除对象和墓碑包含在结果集中。如果已启用活动目录回收站，则仅包含当前可恢复的对象。若要包含已从回收站移出的对象，还必须包含 `LDAP_SERVER_SHOW_RECYCLED_OID` (1.2.840.113556.1.4.2064) 控件。活动目录对已停用的链接值（指向回收站中对象的链接）的处理方式有所不同。如果希望在结果中包含已停用的链接，请添加 `LDAP_SERVER_SHOW_DEACTIVATED_LINK_OID` (1.2.840.113556.1.4.2065) 控件。若要在 AdFind 中包含已删除对象，请追加 *-showdel* 开关。如果还希望包含已从回收站移出的对象，请同时追加 -showrecycled 开关。若要包含已停用的链接，请追加 *-showdelobjlinks*。

- **`LDAP_SERVER_SORT_OID` (1.2.840.113556.1.4.473)**

  此控件指示服务器在返回结果集之前，基于某一属性对结果进行排序。您可以使用 *-sort* 和 *-rsort*（反向排序）参数，通过 AdFind 请求对搜索结果进行排序。[本文档](http://bit.ly/Y49LNX)提供了关于排序的更多详细信息，特别是关于结果集的语言特定排序以及日语域控制器上的语音排序功能。警告当排序所依据的属性未编制索引时，服务器端排序需要在活动目录数据库中使用临时表。临时表的大小有限。因此，对包含未索引属性的大型结果集进行服务器端排序，很可能因临时表的大小限制而失败。

- **`LDAP_CONTROL_VLVREQUEST` (2.16.840.1.113730.3.4.9)**

  虚拟列表视图（ Virtual List View ，VLV）搜索适用于以类似于滚动浏览通讯簿或电话簿的格式分页浏览的大型搜索。事实上，某些版本的 Microsoft Exchange 使用 VLV 来构建电子邮件客户端中显示的通讯簿。有关详细信息，请参阅[此链接](http://bit.ly/Z7Y1sw)。

- **`LDAP_SERVER_ASQ_OID` (1.2.840.113556.1.4.1504)**

  当您希望基于链接属性的值执行查询时，属性范围查询（ Attribute Scoped Query ，ASQ）非常有用。例如，您可能希望返回名为 *All Users* 的组中的所有成员用户。您可以使用 AdFind 通过以下语法实现此目的：` adfind -asq member -b "cn=All Users,ou=Groups,dc=cohovines,dc=com"   -f "objectClass=user"`

对于前文列表中未借助 AdFind 演示的 LDAP 控件( LDAP Control ),可以改用 LDP 来测试其中的许多控件。大多数情况下,请依次单击"浏览"( Browse )→"搜索"( Search ),然后单击"选项"( Options )。在"选项"界面中单击"控件"( Controls ),如图 7-5 所示。在屏幕左侧完成控件的配置后,单击"登记"( Check In )按钮即可将该控件添加到请求中。虚拟列表视图( Virtual List View ,VLV)搜索可通过"浏览"( Browse )→"虚拟列表视图"( Virtual List View )下的专用 VLV 选项来执行。




![LDP Controls dialog](./image/7.%20Searching%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663389.webp)


图 7-5. LDP"控件"对话框

### 7.3. 属性数据类型

有些属性的数据类型比前面的字符串更复杂，例如使用整数或时间语法表示的 `pwdLastSet`，以及用位掩码表示多个标志的 `userAccountControl`。要准确查询这类属性，需要理解其实际存储格式。



#### 日期和时间

查找在指定时间之前创建的对象，或根据账户的密码时间属性进行查询时，必须先了解 AD 使用哪种时间格式。常见的两类表示方式是 64 位 Windows `FILETIME` 和通用时间（Generalized Time）。

`FILETIME` 是一个 64 位整数，表示自 1601 年 1 月 1 日 UTC 起经过的 100 纳秒间隔数。Generalized Time 使用类似 `YYYYMMDDHHMMSS.0Z` 的字符串，依次表示四位年份、月份、日期、小时、分钟和秒，可包含秒的小数部分。`Z` 表示 UTC（也称祖鲁时间）；也可用规定格式表示时区偏移。AD 的 Generalized Time 值以 UTC 为基准，不能简单地将缺少 `Z` 的值解释为本地时间。

为筛选条件编码时间值时，可以采用几种方式。对于 `pwdLastSet` 这类以 `FILETIME` 格式存储的属性，您可以请 AdFind 替您完成转换。例如，若要检索所有密码最后更改时间早于 2012 年 10 月 1 日的计算机，可以使用以下 AdFind 命令：




```
adfind -f "(&(objectClass=computer)(pwdLastSet<={{LOCAL:2012/10/01-12:00:00}}))"
 -binenc
```


如果您使用 AdFind 以外的工具执行搜索，则需要提前转换时间戳。您可以使用 Windows PowerShell 执行转换：*[DateTime]::Parse("10/01/2012").ToFileTime()*。得到结果后（在此例中为 `129935412000000000`），按如下方式构造筛选条件：




```
(&(objectClass=computer)(pwdLastSet<=129935412000000000))
```


对于 `whenCreated` 和 `whenChanged` 等采用 Generalized Time 语法的属性，应按照前面介绍的四位年份时间格式构造筛选条件。

返回结果时，所用的格式将与活动目录要求提供值的格式相同。使用 AdFind 时，可以用 *-tdcs* 参数解码 `FILETIME` 字段（例如 `pwdLastSet`），用 *-tdcgts* 参数解码通用时间字段（例如 `whenChanged` 和 `whenCreated`）。

与使用 PowerShell 将值转换为 `FILETIME` 格式类似，您也可以运行以下命令将 `FILETIME` 转换回可读格式：*[DateTime]::FromFileTime(129935412000000000)*。

#### 位掩码( Bit Mask )

在搜索筛选器( Search Filter )中使用位掩码的最常见示例，无疑是查找已启用或已禁用的用户。该标志位记录在 `userAccountControl` 属性的第二位。活动目录( Active Directory ,AD)在 LDAP 筛选器中支持两种特殊匹配规则( Special Matching Rule )，用于在筛选器中执行 AND 和 OR 运算。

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




> **注意**：通过在该筛选器中指定 OID `1.2.840.113556.1.4.804`，即可使用 OR 运算符。

如果使用 AdFind，可以通过 *-bit* 参数大幅简化这些搜索。更具体地说，可以执行以下命令查找所有已禁用的用户：




```
 adfind -f
  "(&(objectCategory=person)(objectClass=user)(userAccountControl:AND:=2))" -bit
```




#### 链内匹配规则( In-Chain Matching Rule )

最后值得一提的一个 LDAP 筛选器技巧是*链内匹配规则*。此修饰符可要求 Active Directory 沿组的成员身份链向前或向后遍历，以确定用户所属的所有组，或判断用户是否间接属于某个组（例如，通过组嵌套( Group Nesting )）。

链内匹配规则的使用方式与前面讨论的 AND 和 OR 运算符匹配规则非常相似。例如，要查明用户是否是 *Important People* 组的成员，可对用户的 `memberOf` 属性执行基础搜索( Base Search )。可以使用 AdFind，通过类似以下语法执行此操作（全部写在一行）：




```
adfind -s base -b "cn=Brian,OU=People,DC=cohovines,DC=com" `
  -f (memberof:INCHAIN:=(cn=Important People,OU=Groups,DC=cohovines,DC=com)) `
  -bit
```


也可以执行实际上相反的操作，使用类似搜索返回用户 *Brian* 直接或间接所属的所有组：




```
adfind -f (member:INCHAIN:=(cn=Brian,OU=People,DC=cohovines,DC=com)) -bit
```


AdFind 中的 `INCHAIN` 快捷方式只是代替了实际的匹配规则 OID：`1.2.840.113556.1.4.1941`。

### 7.4. 优化搜索

前面介绍了 LDAP 查询的多种构造方法，接下来需要考虑查询性能。即使查询返回了正确结果，如果它让域控制器承受过重负载，也不是理想的实现。实际环境中，低效的应用程序查询可能消耗大量 CPU 资源，严重时甚至会影响其他目录服务请求。

#### 高效搜索

高效查询的关键在于域控制器能否利用合适的索引快速找到候选记录。索引是数据库层面的辅助结构，用于减少逐条扫描记录的开销。如果缺乏合适索引或其他能够有效缩小范围的条件，服务器可能需要检查大量记录才能得到结果。

在第 5 章中，我们详细讨论了如何为属性( Attribute )编制索引，以及可用的不同索引类型。为简便起见，我们在表 7-3中复现了第 5 章中某个表的一部分，其中详细说明了可添加到属性的不同索引类型。

表 7-3. searchFlags 位

| 位编号 | 值       | 描述                                                  |
| ---------- | ----------- | ------------------------------------------------------------ |
| 1          | 1 (0x0001)  | 为该属性创建索引。所有其他基于索引的标志也需要启用此标志。将链接属性( Linked Attribute )标记为要编制索引不会产生任何效果。 |
| 2          | 2 (0x0002)  | 在每个容器( Container )中为该属性创建索引。这仅对单级 LDAP 查询有用。 |
| 6          | 32 (0x0020) | 创建元组索引( Tuple Index )。元组索引对中间搜索( Medial Search )有用。中间搜索的通配符位于搜索字符串的开头或中间。例如，中间搜索 (`drink=*coke`) 将匹配 Cherry Coke、Diet Coke 等。 |
| 7          | 64 (0x0040) | 创建子树索引( Subtree Index )。此索引旨在提高虚拟列表视图( Virtual List View ,VLV )查询的性能。 |

一般来说，最常添加的索引类型是表 7-3 中列出的第一种标准索引。如果要执行中间搜索，应考虑添加元组索引(第 6 位)。诸如 `(title=``*vice*)` 的中间搜索会查找职务名称中包含 *vice* 一词的任何对象(例如副总裁)。

如果你是域管理员( Domain Administrator )，或者在目标域控制器( Domain Controller ,DC)上拥有调试特权，则可使用 `stats` LDAP 控件。访问 `stats` 控件的最佳方式是使用 AdFind 并结合 *-stats+* 开关。

> **注意**：请确保在提升权限的命令提示符下运行 AdFind，以便使用 `stats` 控制。

`stats` 控制将在输出中提供多个数据点，包括用于处理搜索的索引、必须单独扫描的记录数（与返回的记录数相比），以及计时信息。请考虑以下针对运行 Windows XP 的计算机进行搜索的输出：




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

  这告诉我们域控制器必须扫描多少条记录，与实际返回的结果数相比。这里的百分比低表明我们的查询没有良好的索引覆盖。

- **Used Indices**

  使用了哪些属性索引来筛选结果集？在本例中，域控制器根据 `objectClass` 索引对域中的所有计算机对象筛选结果。一旦使用了该索引，域控制器就必须扫描每台计算机，以检查其 `operatingSystem` 属性是否与搜索筛选器匹配。

- **Pages Referenced, etc.**

  这些统计信息告诉我们检查了多少个数据库页（4 KB 存储单元）。Pages Read From Disk 指标告诉我们有多少数据缓存在 RAM 中。在本例中，几乎所有数据都缓存在 RAM 中，这大大提高了搜索速度。

希望您能从本例中看到，在调整查询时，`stats` 控制有多么有价值。返回的数据告诉您，仅通过索引就能定位多少百分比的数据，以及必须逐条评估多少记录。引用的页数和从磁盘读取的页数统计信息可以很好地反映与硬件相关的性能。在本例中，几乎所有结果集都已经缓存在内存中，从而带来了更好的性能。

在这个示例中，域相对较小，只有几千台计算机。在大型域中，此查询的处理时间会长得多，而在 `operatingSystem` 属性上添加元组索引可能会提高性能。

建议您花几分钟时间,在启用 `stats` 控件的情况下运行本章中的示例查询。观察查询结果,并思考查询的各个组成部分可能如何影响了活动目录( Active Directory )的处理选择。在思考这一问题时,请回顾本章前面关于活动目录数据库结构的讨论。

#### objectClass 与 objectCategory 的对比

坊间流传着一个可追溯至 Active Directory 早期时代的误解，其核心问题是：为何 `objectClass` 属性直到 Windows Server 2008 才默认建立索引。最初人们认为，为多值属性（如 `objectClass`）建立索引会导致性能低下。因此，Windows 2000 发布时，`objectClass` 属性未建立索引，同时新增了一个名为 `objectCategory` 的单值属性并为其建立了索引。

这一决定也引发了许多与仅使用 `objectClass` 属性的查询相关的性能问题，于是大量的建议涌现出来，主张查询应始终同时使用 `objectClass` *和* `objectCategory` 属性，以确保获得最佳性能。如果你希望确保查询在所有版本的 Active Directory 上都能良好执行，我们建议你同时使用 `objectClass` 和 `objectCategory`。如果你已在目录中为 `objectClass` 建立了索引，或者你所有的域控制器( Domain Controller ，DC )都运行 Windows Server 2008 或更高版本，那么你可以放心地单独使用 `objectClass`，无需担心性能方面的负面影响。

### 7.5. 小结

在本章中，我们介绍了用于从 Active Directory 检索数据的查询语言：LDAP。首先，我们探讨了数据库的组织结构，为理解 Active Directory 如何检索数据奠定基础；随后，我们深入介绍了 LDAP 筛选器语法以及特殊数据类型的处理方式。最后，我们讨论了性能问题，以及如何向域控制器请求与所提交查询相关的性能信息。所有 Active Directory 管理员在职业生涯中迟早都需要创建目录数据报告或集成应用程序，希望本章内容能帮助您顺利完成这些任务。
