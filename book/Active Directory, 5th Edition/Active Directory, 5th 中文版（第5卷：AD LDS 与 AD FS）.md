---
summary: 《Active Directory》第5卷介绍 Active Directory 轻型目录服务（AD LDS）和 Active Directory 联合身份验证服务（AD FS），涵盖实例与分区、架构和管理工具、身份联合、SAML、WS-Federation、信赖方信任与声明规则。
---

## 第 20 章 Active Directory 轻型目录服务

Active Directory Lightweight Directory Services（AD LDS）是一种独立运行的 LDAP 目录服务。它提供目录对象、架构、LDAP 查询和复制能力，但不承载 AD DS 的域命名上下文，也不会让所在服务器成为域控制器。

应用程序可以把自己的用户资料、设备信息、配置和授权对象保存在 AD LDS 中，与企业 AD DS 的用户和计算机目录分开管理。一台服务器可以运行多个独立实例；多个实例加入同一配置集后，共享配置和架构命名上下文，并按配置复制指定的应用程序分区。

从目录安全和渗透测试角度看，AD LDS 值得关注的地方主要有三个：实例暴露的 LDAP/LDAPS 端口、应用程序分区中的对象与权限，以及 AD LDS 用户或用户代理对象如何完成身份验证。测试时需要先确认目标 LDAP 服务究竟是 AD DS 还是 AD LDS，再判断它使用独立目录凭据，还是映射到 Windows 域安全主体。本章保留理解这些行为所需的架构、部署和管理知识；与实际安全评估关系较弱的日常维护细节不再扩展。

### 20.1 AD LDS 的常见用途

AD LDS 主要解决一个问题：**应用程序需要 LDAP 目录，但不需要完整的 AD DS 域服务。**

常见用途包括：

- **应用程序专用目录**：为某个应用保存用户资料、设备对象、配置数据、角色和授权信息，避免将应用专有对象直接加入企业 AD DS。
- **遗留 LDAP 应用的兼容层**：为仍然依赖 LDAP 查询和目录对象模型的应用提供独立目录端点。应用可以使用专门的架构和目录树，不必依赖某个 AD DS 域的组织结构。
- **统一查询视图**：通过用户代理对象（User Proxy）将现有 Windows 身份映射到 AD LDS 中的应用对象，让应用在统一的 LDAP 目录中查询授权信息，而密码仍由原有 Windows 身份系统验证。
- **开发与架构测试**：在独立实例中测试自定义对象类、属性和访问控制，不必直接修改生产 AD DS 架构。
- **应用级复制**：在多个服务器之间复制配置集和指定应用程序分区，为 LDAP 应用提供数据冗余。

AD LDS 不应被当成 AD DS 的替代品。它不提供域登录、域控制器定位、组策略或全局编录；如果应用需要企业用户身份，可以通过 Windows 安全主体或用户代理对象与 AD DS 集成。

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

  可绑定代理对象的对象类包含 `msDS-BindProxy` 静态辅助类，例如 `userProxy`。此类对象关联一个 Windows 安全主体，并由 Windows 验证相应凭据。AD LDS 仍通过目录中的代理对象和权限配置管理应用目录内的访问。

![AD LDS 实例、配置集和应用程序分区的关系](./image/diagrams/ad-lds-configuration-set-topology.svg)

*补充示意图：同一配置集中的实例共享配置和架构命名上下文；应用程序分区可以只复制到选定副本。独立实例不会自动共享目录数据。*

### 20.3. AD 与 AD LDS 的区别

AD LDS 与 Active Directory 在许多方面采用了相似的目录服务机制，但二者的用途和实现方式也存在差异。本节不试图穷尽所有差异，而是重点介绍重要的架构区别，以及使用 AD LDS 时容易遇到的问题。

#### 独立应用程序服务

AD LDS 的目录服务在独立的 `dsamain.exe` 进程中运行，而不是作为域控制器上的 AD DS 服务在 `lsass.exe` 中运行。因此，可以分别启动和停止各 AD LDS 实例，通常不需要为了重启某个实例而重新启动整台计算机。具体更新是否要求重启仍取决于更新内容。

一台计算机可以运行多个 AD LDS 实例，各实例具有自己的服务、数据文件及 LDAP/LDAPS 端口。独立配置集之间可以使用不同的架构；同一配置集的实例则共享架构。相比之下，一台 AD DS 域控制器只承载一个域的完整域命名上下文，并在标准 LDAP 服务端口上提供相应服务。

#### 可配置的 LDAP 端口

AD LDS 还允许管理员实际配置 LDAP 服务的监听端口。传统 Active Directory 中虽然存在看似可用于指定端口的注册表项，但相应的端口在程序中是固定的，修改这些注册表项并不能改变实际监听的端口。

#### 没有 SRV 记录

AD LDS 不属于 AD DS 的域控制器集合，因此不能像域控制器一样通过 DC Locator 完成发现。即使为 AD LDS 手动注册类似的 DNS SRV 记录，也不能使它成为可供 DC Locator 选择的域控制器。原书的网络跟踪指出，域控制器定位涉及针对标准 LDAP 端口的探测及用于判断 DC 属性的 LDAP Ping，而 AD LDS 并不提供完整的域控制器定位功能。应用程序需要配置 AD LDS 实例的服务器地址和端口，或使用适合该服务的发现机制。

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

> **注意**：我们刚刚描述了 `LDAP_SERVER_SEARCH_OPTIONS_OID` LDAP 服务器控件。此控件与 `SERVER_SEARCH_FLAG_PHANTOM_ROOT` 标志结合，可启用特殊的全实例搜索功能。该控件也适用于 Active Directory，但由于全局编录功能，通常并不需要。有关详细信息，请参阅[此链接](http://bit.ly/16YMTm3)。

有一种选项可能适用于 ADSI 以及任何未实现适当 LDAP 控件的第三方应用程序。它涉及自行实现 GC 功能：设置另一个顶级应用程序分区( application partition )，并从其他应用程序分区同步特定对象和属性。然后，向需要查询整个实例的应用程序和用户授予只读访问权限，并向同步应用程序授予完全控制权限。如果你只是想基于几个公共属性（如 `sAMAccountName`）快速查找对象的 DN，此选项可能适合你。

全局编录的缺失还会影响 Outlook 和 Exchange 使用的一种特殊协议，主要用于通讯簿( Address Book )功能。名称服务提供程序接口( Name Service Provider Interface ,NSPI )及后端通讯簿支持功能仅在全局编录代码中提供。移除 GC 功能也会移除 NSPI 和通讯簿功能。

#### 顶级应用程序分区对象类

在 Active Directory 中,所有应用程序分区( Application Partition )都必须是 `domainDNS` 类的对象。而活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)则允许应用程序分区为任意类,只要该对象属于容器类型即可。这意味着应用程序分区可以有多种不同类型,包括 `organizationalUnit`、`container`、`o`、`c`、`l`,甚至 `user`。



#### 组和用户的作用域

AD LDS 组或用户的作用域仅限于其所在的分区;例如,在分区 1 中创建的组或用户,既不能用于为分区 2 中的对象分配权限,也不能添加到分区 2 中的组。不过,你可以将配置分区( Configuration Partition )中的 Windows 安全主体( Security Principal )和 AD LDS 安全主体添加到其他分区的组中。

#### FSMO 角色

在 Active Directory 林中,整个林有两个灵活单主机操作( Flexible Single Master Operations ,FSMO )角色,即架构主机( Schema Master )和域命名主机( Domain Naming Master );而每个域各有三个 FSMO 角色,即 PDC 仿真器( PDC Emulator )、RID 主机( RID Master )和基础结构主机( Infrastructure Master )。单域林的 FSMO 角色总数为五个,双域林为八个,依此类推。而活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS )则不同,无论分区( Partition )数量多少、副本( Replica )数量多少,它都只有两个 FSMO 角色。这两个角色是命名主机( Naming Master )和架构主机,其作用分别对应 Active Directory 的域命名主机和架构主机。与 Active Directory 一样,若要添加新分区,必须联系命名主机;若要更新架构,必须联系架构主机。

考虑到 AD 与 AD LDS 之间的功能差异,少了这几个 FSMO 角色通常并不令人意外。不过,RID 主机角色的缺失可能会让部分管理员感到困惑,因为 AD LDS 仍然使用安全标识符( Security Identifier ,SID ),而 SID 必须唯一才有价值。Active Directory 域中的 RID 主机可确保所创建的每个安全主体( Security Principal )都具有唯一的 SID 值,以便在域内唯一标识该主体。Active Directory 中对此采用众所周知的方式处理:沿用 NT4 所用的基本机制,即 RID 在分发时按顺序递增。AD LDS 改变了这一流程,因此不再需要 RID 主机。

AD LDS 不再使用 RID,而是采用一种基于全局唯一标识符( Globally Unique Identifier ,GUID )生成算法的算法来生成唯一的 SID。SID 中不再只是 RID 唯一,而是为每个用户生成 SID 中的最后四个子授权机构( Subauthority )。尽管其中某个或某几个子授权机构可能与其他组或用户相同,但四个值全部发生冲突的可能性应当不存在,因为 AD LDS 会尽力确保其唯一性。这意味着不再需要 RID 主机。“Windows SID 与 AD LDS SID 之比较”边栏介绍了 AD LDS 安全标识符的差异。有关 Windows SID 的详细信息,请参阅第 2 章中的边栏“安全标识符( SID )中包含什么?”(第 17 页)。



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

第二个和第三个固定字段( `id1–id2` )是标识符颁发机构,特定于目录分区( Directory Partition )。AD LDS 实例中的每个分区都将具有这两个值的唯一组合。

接下来的四个字段( `r1–r4` )并非每个 SID 都需要。内置组仅填充 `r1` ,并且填充的是众所周知的 RID 值。内置组包括 Readers( `514` )、Users( `513` )和 Administrators( `512` )。任何其他需要 SID 的已创建对象将使用随机生成值的唯一组合填充 `r1–r4` 。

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

![AD LDS：三种身份来源](./image/diagrams/ad-lds-bind-identities.svg)

*补充示意图：区分自身目录账户、Windows 安全主体和 Bind Proxy。凭据验证与目录对象授权属于不同阶段；实际绑定机制依配置而定。*

#### 配置分区中的用户

活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS)允许您在配置分区( Configuration Partition )中创建`user`和`userProxy`对象。随后，可以将这些用户添加到任何分区中的任何组。因此，您可以将用户添加到配置分区的 Administrators 组，该组嵌套在所有应用程序分区( Application Partition )的 Administrators 组中。这一更改使得 AD LDS 用户能够管理 AD LDS 实例，而无需再要求使用 Windows 用户。要启用此新功能，请在前面描述的 CN=`Directory Service`对象的`msDS-Other-Settings`属性中设置`ADAMAllowADAMSecurityPrincipalsInConfigPartition=1`。

#### 新增和更新的工具

早期版本的 AD LDS 面临的最大初始抱怨（也是部署障碍）之一是缺少工具。Microsoft 通过创建*ADSchemaAnalyzer*和*ADAMSync*等新工具，以及更新 AD Sites and Services 和 LDP 等现有 AD 工具以便与 AD LDS 协同工作，帮助解决了这一问题。我们稍后将介绍一些可用的工具。

### 20.4. AD LDS 安装

AD LDS 部署分为两个步骤：先在 Windows Server 上安装 AD LDS 服务器角色，再创建一个或多个目录实例。安装角色不会自动创建应用程序目录；实例创建时才会确定数据库、端口、服务账户、初始管理员和应用程序分区。

#### 安装 AD LDS 服务器角色

在现代 Windows Server 中，可以使用服务器管理器安装 AD LDS 角色，也可以通过 PowerShell 完成：

~~~powershell
PS C:\> Install-WindowsFeature -Name ADLDS -IncludeManagementTools
~~~

安装完成后，可以检查角色状态：

~~~powershell
PS C:\> Get-WindowsFeature -Name ADLDS
~~~

#### 创建独立实例

从服务器管理器的工具菜单启动 AD LDS Setup Wizard，创建一个新实例。创建实例前，先确定以下配置：

| 配置项 | 需要理解的内容 |
| --- | --- |
| 实例名称 | 用于区分同一服务器上的多个 AD LDS 实例，也会用于对应的 Windows 服务名称 |
| LDAP / LDAPS 端口 | 每个实例都需要可用的监听端口。默认端口通常为 389 和 636；如果服务器上已有其他 LDAP 服务，应为新实例选择未被占用的端口 |
| 数据库和日志路径 | 数据库文件与事务日志可以放在不同卷上。生产环境应根据磁盘性能、容量和恢复要求规划位置 |
| 服务账户 | 默认使用 Network Service。只有在跨服务器访问或其他明确的服务身份需求下，才考虑使用专用 Windows 服务账户 |
| 初始管理员 | 指定哪些 Windows 用户或组可以管理该 AD LDS 实例。服务器本地 Administrators 组并不会自动获得实例内部的目录管理权限 |
| 架构 LDIF | 仅导入应用实际需要的对象类和属性定义，例如 user、userProxy 或 inetOrgPerson；不要为了方便而无条件导入所有扩展 |
| 应用程序分区 | 可以在实例创建时建立初始应用程序分区，也可以在之后根据应用的数据模型添加 |

实例的 LDAP 端口和 LDAPS 端口是客户端连接的入口。应用程序必须使用正确的服务器名称和端口；不能假设 AD LDS 会像 AD DS 一样通过域控制器定位自动选择服务器。

#### 创建副本并加入配置集

如果需要多台服务器共同承载同一目录，可以在创建新实例时选择加入现有配置集。此时需要提供：

- 配置集中一个可连接实例的服务器名称和 LDAP 端口；
- 有权管理该配置集的凭据；
- 当前副本需要承载的应用程序分区列表。

新副本加入配置集后，会复制配置命名上下文和架构命名上下文。应用程序分区则根据副本安装时的选择以及后续复制拓扑进行复制。**配置集中的所有实例不一定都承载所有应用程序分区。**

部署副本后，应检查复制伙伴、分区副本范围和复制健康状况。不能仅凭实例已经启动，就认定它已获得完整且最新的目录数据。

#### 规划数据库和服务身份

AD LDS 实例有自己的数据库和事务日志。应根据应用程序分区的规模、查询负载和写入频率规划存储容量，并将数据库和日志文件纳入备份策略。

默认 Network Service 适合许多常见部署。若使用专用服务账户，应明确该账户访问本地文件、远程资源和配置集的权限边界。不要为了让副本能够互相通信，就直接授予服务账户不必要的本地管理员权限。

#### AD LDS 回收站与功能级别

AD LDS 支持回收站功能，但它的启用范围是配置集，而不是 AD DS 林。启用前应检查配置集功能级别、所有副本的 Windows Server 版本以及应用程序对删除状态和目录同步的处理方式。回收站启用后不能关闭，因此应先在测试配置集中验证，再决定是否在生产配置集中启用。

Windows Server 2025 对新建 AD LDS 配置集提出了新的最低功能级别要求：新配置集至少使用 Windows Server 2016 功能级别；向现有配置集添加副本时，该配置集也必须满足相应要求。旧配置集在升级前，应先检查现有副本版本和配置集功能级别。

参考：[Microsoft Learn：AD LDS overview and deployment](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-lds-overview)、[Windows Server 2025 中的新增功能](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-windows-server-insiders-preview/)。

### 20.5. 工具

管理 AD LDS 时，最重要的是理解每种工具操作的对象：有些工具管理 Windows Server 角色或实例，有些工具读取 LDAP 数据，有些工具负责导入架构，还有些工具用于检查复制和数据库状态。

| 工具 | 主要用途 | 适合处理的问题 |
| --- | --- | --- |
| AD LDS Setup Wizard | 创建独立实例或加入现有配置集 | 实例名称、端口、数据库路径、服务账户和初始管理员 |
| ADSI Edit | 浏览和修改目录对象及属性 | 检查 DN、属性值、对象安全描述符和分区内容 |
| LDP | 执行 LDAP Bind、Search、Modify 及控制操作 | 验证 LDAP 行为、检查 RootDSE、调试筛选器和安全描述符 |
| LDIFDE | 以 LDIF 格式导入和导出目录对象 | 批量创建、修改、删除对象，导入架构扩展 |
| Active Directory PowerShell 模块 | 通过 LDAP 端点查询和管理目录对象 | 自动化查询、对象属性检查和日常管理 |
| AD Schema Analyzer | 比较两个 LDAP 目录的架构 | 识别架构差异并生成可审查的 LDIF 变更 |
| dsdbutil / dsmgmt | 执行 AD LDS 数据库和实例维护任务 | 数据库维护、实例配置及命名上下文管理 |
| repadmin | 检查目录复制拓扑、复制伙伴和复制状态 | 判断副本是否同步、定位复制错误 |

#### 使用 Active Directory PowerShell 模块连接 AD LDS

Active Directory PowerShell 模块不仅可以连接 AD DS，也可以通过指定服务器名称和端口连接 AD LDS 实例。下面的示例读取实例的 RootDSE：

~~~powershell
PS C:\> Get-ADRootDSE -Server "adlds01.corp.example:50000"
~~~

RootDSE 可以显示该实例承载的命名上下文、支持的 LDAP 控制和其他目录服务能力。查询对象时，仍需指定正确的 LDAP 端口和搜索基点：

~~~powershell
PS C:\> Get-ADObject -Server "adlds01.corp.example:50000" -SearchBase "CN=Configuration,CN={CONFIGURATION-SET-GUID}" -SearchScope OneLevel -Filter *
~~~

连接 AD LDS 时，不能把 AD DS 域名、默认 LDAP 端口或默认命名上下文当成通用值。应先查询 RootDSE，再根据实际实例配置选择搜索基点。

#### LDIFDE 与架构变更

LDIFDE 可以导入或导出目录对象，也可以导入架构扩展。架构变更应先在开发或测试配置集中验证，再导出 LDIF 文件供审查和部署。不要直接在生产环境中导入未经检查的架构文件；尤其需要确认属性语法、对象类继承关系、必需属性和默认安全描述符。

#### 复制与数据库工具

AD LDS 副本的复制问题应先从复制拓扑、命名上下文范围和复制伙伴状态入手。使用 repadmin 查看复制状态时，要确认命令针对的是正确的 AD LDS 实例和端口。

dsdbutil 和 dsmgmt 提供底层维护能力。它们不应作为日常 LDAP 对象管理工具使用；执行数据库维护前，必须确认实例状态、备份和维护窗口。AD LDS 的数据库维护与 AD DS 的数据库维护原理相近，但操作目标应明确指向对应 AD LDS 实例。

#### 关于 ADAMSync 等旧工具

ADAMSync 是早期用于从 AD DS 向 AD LDS 单向同步目录对象的工具。它仍可能出现在已有部署和迁移项目中，但不应将其当作所有新应用的默认同步方案。新项目应先明确同步方向、属性映射、密码处理、删除传播和冲突解决规则，再选择受支持的身份治理或同步工具。

ADAMInstall 和 ADAMUninstall 等名称属于早期 ADAM 工具链。现代部署应优先使用 Windows Server 中的 AD LDS 角色安装和实例配置流程，而不是围绕旧版安装程序组织学习内容。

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

对于 AD LDS，Microsoft 启用了 `userPassword` 属性，使其可作为 `unicodePwd` 的写入别名，并移除了 `unicodePwd` 所需的特殊格式要求。这样一来，您的 LDIF 文件便可以指定明文密码；不过，除非您已通过 *dsmgmt* 放宽了密码操作对安全连接的要求，否则仍然存在 SSL 要求。



> **注意**：Windows Server 2003 及更高版本的域控制器( Domain Controller ,DC)也能够使用 `userPassword` 属性代替 `unicodePwd`；但您必须通过 `dsheuristics` [属性](http://bit.ly/13ydHe0)启用该功能。

在 AD LDS 和 AD 中，`userPassword` 属性只能用于设置操作；如果您需要更改密码，则必须使用 `unicodePwd`，如 http://support.microsoft.com/kb/263991 所述。

使用 ADSI 脚本、*ldp.exe* 或命令行工具(例如前面提到的免费工具 *admod.exe*)处理密码要方便得多。

#### 创建用户代理

`userProxy objectClass` 是 AD LDS 新增的对象类。这类对象与用户类似,都表示可进行身份验证的受托方( trustee );不同之处在于,它们只是对 Windows 用户的引用,而不是这些用户的直接表示。`userProxy` 对象通过自身的 `objectSID` 属性指向某个 Windows 用户;该属性只能在创建对象时设置。

默认情况下,当某人使用 `userProxy` 进行身份验证时,必须使用该 `userproxy` 对象的可分辨名称( Distinguished Name ,DN)或用户主体名称( User Principal Name ,UPN),通过 SSL 对 AD LDS 执行简单绑定( simple bind )。首先,AD LDS 接受 `userProxy` 的 DN/UPN 和密码,然后从该对象中检索 SID 并将其解析为 Windows 用户(必要时还包括域);最后,使用该用户的安全账户管理器( Security Accounts Manager ,SAM )名称(必要时还包括 NetBIOS 域名)和密码执行安全的 `LogonUser` API 调用,以对该用户进行身份验证。如果用户身份验证成功,系统将生成其安全令牌( security token ),并且他将获得授予下列任一安全主体( security principal )的目录访问权限:

- `userProxy` 对象
- 该 Windows 用户所属的任何组
- 该 `userProxy` 所属的任何组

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
> ldifde -i -f rename_users.ldf -s <server>:<ldap_port>
```




#### 将成员添加到组

在 AD LDS 中使用 *ldifde.exe* 将成员添加到组，与 Active Directory 中的过程类似。您有两种选择：

- 在组的 `member` 属性的更新中指定用户、组或其他对象的 DN。
- 以 Base64 编码字符串的形式指定用户、组或其他对象的 SID，格式为 `SID=S-1-`*`xxx-yyyy....`*

遗憾的是，目前 Windows 用户必须以 SID 格式指定，除非该用户已作为 `userProxy` 或 `foreignSecurityPrincipal` 添加到 AD LDS 应用程序分区。一旦作为其中一种对象添加，Windows 用户便可通过该对象的 DN 进行引用。

以下示例将把用户和组作为成员添加到之前创建的组中。

创建一个名为 *add_ users.ldf* 的 LDIF 文件，内容如下：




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

创建一个名为 *remove_ users.ldf* 的 LDIF 文件,内容如下:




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

创建一个名为 *remove_ objs.ldf* 的 LDIF 文件,内容如下:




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

图 20-1 展示了一个示例：我们向名为“Property Set Read – MyCorp Personal Information”的组（受托人/Trustee）授予针对所有用户（继承的对象类型/Inherited Object Type）的“MyCorp Personal Information”属性集（对象类型/Object Type）的读取属性权限（访问掩码/Access Mask）。此设置将应用于 People 组织单位（OU），并由该 OU 结构中的所有用户继承。

![Granting Read Property access to a group](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663580.png.webp)

图 20-1. 向组授予读取属性权限

在图 20-2中，我们向名为 People Full Control 的组（受托人( Trustee )）授予对名为 People 的组织单位( Organizational Unit ,OU)中所有用户（对象类型( Object Type )）的大部分权限（访问掩码( Access Mask )）。




![Granting access to users in an OU](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663581.webp)


图 20-2. 向 OU 中的用户授予访问权限

### 20.8 本章小结

AD LDS 为应用程序提供独立的 LDAP 目录。理解它与 AD DS 的区别，首先要看实例、配置集和命名上下文：独立实例拥有自己的目录数据；加入同一配置集的实例共享配置和架构命名上下文，并按设置复制应用程序分区。

本章介绍了 AD LDS 的部署、架构、管理工具和对象操作，包括创建应用程序分区、用户、用户代理和组，以及配置对象与属性的访问权限。进行安全评估时，应确认 LDAP/LDAPS 监听端口和实例归属，枚举应用程序分区中的对象与组成员关系，检查匿名或低权限绑定是否被允许，并分析目录 ACL 如何限制对象读取、修改和身份验证。

还要区分 AD LDS 用户与用户代理：前者使用 AD LDS 目录中的凭据完成绑定，后者关联 Windows 安全主体，由 Windows 身份系统验证凭据。弄清楚这一区别，才能判断凭据存放位置、身份验证边界和后续授权发生在哪个目录中。

---

## 第 21 章 Active Directory 联合身份验证服务

Active Directory Federation Services（AD FS）是 Microsoft 的联合身份验证服务。它允许组织中的身份提供方（Identity Provider，IdP）向外部组织或应用程序签发身份令牌，使用户能够使用已有身份访问受信任的应用，而不必向每个应用单独提交密码。

AD FS 不会把用户密码转交给信赖方应用（Relying Party，RP）。IdP 先验证用户身份，再根据声明规则生成并签发安全令牌；RP 验证令牌的签发方、签名、受众和有效期，并依据收到的声明决定是否允许访问。

从渗透测试角度看，AD FS 的重点不在于熟悉每个部署向导，而在于理解信任关系和令牌处理边界：哪些 IdP 可以向 AD FS 提供身份，AD FS 会向哪些 RP 签发令牌，声明规则如何生成或转换身份属性，签名证书和元数据如何建立信任，以及外部访问入口是否正确限制。错误的信任配置、过宽的声明发布规则、证书管理问题或端点暴露，都可能影响联合身份安全。

AD FS 仍存在于本地部署、遗留应用和部分混合身份环境中。新的云身份验证需求应同时评估 Microsoft Entra ID 等现代身份平台；但在评估现有 AD FS 环境时，仍需理解其协议、信任、声明规则和部署边界。

### 21.1. 联合身份验证的基本原理

在普通身份验证中，应用程序通常直接验证用户凭据，或将验证请求交给本组织的身份系统。联合身份验证（Federation）则把身份验证责任与应用程序访问控制分开：

- **身份提供方（Identity Provider，IdP）**：负责验证用户身份，并签发身份令牌。
- **信赖方（Relying Party，RP）**：信任指定 IdP 签发的令牌，并根据令牌中的声明决定是否授权用户访问应用。
- **声明（Claim）**：关于用户或请求上下文的一条信息，例如 UPN、电子邮件地址、组身份、认证方法或部门。
- **安全令牌（Security Token）**：承载一组声明的数据结构，通常由签发方进行数字签名。
- **信任关系（Trust Relationship）**：双方预先约定的签发方标识、令牌格式、端点、签名证书和验证规则。

典型的 Web 联合身份验证流程如下：

1. 用户访问 RP 应用程序。
2. RP 发现用户尚未建立有效会话，将浏览器重定向到配置好的 IdP。
3. IdP 验证用户身份。验证方式可能是 AD DS 集成身份验证、证书、表单登录或其他已配置的认证方式。
4. IdP 根据用户身份和策略生成声明，并签发经过数字签名的令牌。
5. 浏览器将令牌返回给 RP，常见方式包括 HTTP POST 或重定向。
6. RP 验证令牌的签发方、受众、签名、有效期和其他协议要求，然后结合自己的访问控制策略决定是否允许访问。

![用户通过 IdP 获取令牌并访问 RP 的联合身份验证流程](./image/diagrams/adfs-federation-token-flow.svg)

*补充示意图：用户凭据由 IdP 验证；RP 接收并验证令牌，不需要直接取得用户密码。*

**签名、加密和传输保护不是同一件事：**

- **数字签名**用于验证令牌来自可信签发方，并且内容在签发后没有被篡改。签名本身不隐藏令牌内容。
- **TLS/HTTPS**保护客户端与服务端之间的网络传输，但不等于令牌在所有后续处理环节都被加密。
- **令牌加密**用于在协议和应用支持的情况下保护令牌内容，使只有指定接收方能够解密。是否需要加密，应根据令牌内容、传输路径和 RP 的能力决定。

#### 联合身份验证协议

不同应用可能使用不同协议。理解协议解决的问题，比记住某个产品向导中的设置名称更重要。

| 协议 | 主要用途 | 需要理解的重点 |
| --- | --- | --- |
| SAML 2.0 | 企业 Web 应用的身份联合和单点登录 | Assertion、Issuer、Audience、Recipient、签名、ACS Endpoint |
| WS-Federation | 基于 Web 的联合身份验证和令牌交换 | Realm、Reply URL、Issuer、Passive Requestor |
| WS-Trust | 安全令牌服务之间的令牌请求和交换 | Request Security Token（RST）、Request Security Token Response（RSTR） |
| OAuth 2.0 | 授权框架，允许客户端在限定范围内访问资源 | Authorization Grant、Access Token、Scope、Resource Server |
| OpenID Connect（OIDC） | 在 OAuth 2.0 之上提供身份认证层 | ID Token、Issuer、Audience、Nonce、UserInfo |

需要特别区分 OAuth 2.0 与 OpenID Connect：OAuth 2.0 主要解决授权问题，Access Token 用于访问受保护资源；OIDC 增加了身份认证语义，使用 ID Token 表示用户认证结果。不能把 Access Token 和 ID Token 当成同一种令牌。

Windows Server 2016 及后续 AD FS 版本支持相应的 OAuth 2.0 和 OpenID Connect 场景，同时也支持 SAML 2.0、WS-Federation 和 WS-Trust。实际能否使用某个协议，仍取决于 AD FS 版本、应用程序类型和所使用的协议配置。

#### IdP、RP 与联合身份代理

AD FS 不仅可以作为 IdP 向应用程序签发令牌，也可以作为 RP 接收上游 IdP 的令牌。在多组织联合场景中，AD FS 可以充当身份代理（Identity Broker）：

- 上游 IdP 验证用户身份，并向 AD FS 提供令牌。
- AD FS 根据上游信任关系验证并处理收到的声明。
- AD FS 将声明映射到本组织定义的格式，再向下游 RP 签发新的令牌。

因此，同一 AD FS 场可以同时配置多个 Claims Provider Trust 和多个 Relying Party Trust。它们分别描述上游身份来源和下游应用目标。

参考：[Microsoft Learn：AD FS Overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/ad-fs-overview)、[AD FS Requirements](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/design/ad-fs-requirements)。

### 21.2. AD FS 组件与部署架构

AD FS 环境通常包含联合服务、配置数据库、证书、信任关系，以及在需要外部访问时使用的 Web Application Proxy（WAP）。

| 组件 | 职责 | 需要理解的边界 |
| --- | --- | --- |
| Federation Service | 接收身份验证请求、处理声明规则并签发令牌 | 它是令牌签发与信任处理组件，不是 AD DS 域控制器 |
| Federation Server Farm | 由多个联合服务器组成的服务集群 | 所有节点应使用一致的服务名称、证书和配置 |
| Configuration Database | 保存 AD FS 场配置、信任关系和声明规则 | 可使用 Windows Internal Database（WID）或 SQL Server |
| Web Application Proxy（WAP） | 在外围网络发布 AD FS 和受保护的 Web 应用 | 它提供外部访问入口，不负责替代 AD FS 执行身份验证和令牌签发 |
| Claims Provider Trust | 描述 AD FS 信任的上游 IdP | 定义如何接受和转换上游声明 |
| Relying Party Trust | 描述 AD FS 要向其签发令牌的应用 | 定义应用标识、端点、签名信任和声明发布策略 |

#### 配置数据库：WID 与 SQL Server

WID 适合多数常见部署，能够支持多节点 AD FS 场的配置复制。SQL Server 则适用于需要特定数据库能力或更复杂部署要求的场景。

在决定数据库类型时，应根据实际协议功能、规模、可用性和运维要求评估，而不是简单地认为 SQL Server 一定比 WID 更安全或更适合所有场景。SAML Artifact Resolution 和 Token Replay Detection 等特定功能存在数据库要求，应在设计阶段核对当前 Microsoft 支持矩阵。

#### Web Application Proxy

现代 AD FS 外部访问通常使用 Web Application Proxy（WAP）。WAP 部署在外围网络，接收外部客户端请求，并将受支持的请求转发到内部 Federation Service。

早期 AD FS 文档中常见的 Federation Server Proxy 是旧版代理架构术语。现代部署应以 WAP 为主要参考，不需要继续深入旧版代理安装程序和旧服务器版本的向导步骤。

典型架构可以分为：

- **内部网络**：AD FS Federation Server、配置数据库、AD DS、DNS 和受保护的应用。
- **外围网络**：一个或多个 WAP 服务器。
- **外部客户端**：通过 HTTPS 访问公开的 Federation Service 名称或 WAP 发布的应用入口。

WAP 不应被当作可信身份签发方。真正的令牌签发和声明处理仍由 AD FS Federation Service 完成。

### 21.3. 部署 AD FS 与证书规划

新建 AD FS 环境之前，首先要确认是否真的需要本地 Federation Service。如果只是为新开发的云应用提供身份验证，应优先评估 Microsoft Entra ID。只有在应用、协议、网络或本地集成要求无法由云身份平台满足时，才考虑新建或保留 AD FS。

#### 部署前提

部署 AD FS 时，需要提前准备：

- **Federation Service Name**：例如 fs.corp.example。该名称应在 DNS 中正确解析，并与 TLS 证书中的名称匹配。
- **TLS/SSL 证书**：由客户端信任的 CA 签发，证书应包含 Federation Service Name。
- **服务账户**：现代部署可以使用组托管服务账户（gMSA），也可以根据设计使用受控的域服务账户。
- **配置数据库**：根据规模和功能要求选择 WID 或 SQL Server。
- **网络与 DNS**：确保内部 Federation Server、WAP、域控制器和客户端之间的必要端口可达。
- **时间同步**：联合身份验证依赖令牌的签发时间和有效期，严重时间偏差会导致令牌验证失败。

#### 使用 PowerShell 创建 AD FS 场

在 Windows Server 上安装 AD FS 角色：

~~~powershell
PS C:\> Install-WindowsFeature ADFS-Federation -IncludeManagementTools
~~~

下面的示例使用 gMSA 创建一个基于 WID 的 AD FS 场。证书指纹和账户名称均为占位值，实际部署时应替换为环境中的真实配置：

~~~powershell
PS C:\> $farmParams = @{
    CertificateThumbprint = "<TLS_CERT_THUMBPRINT>"
    FederationServiceName = "fs.corp.example"
    FederationServiceDisplayName = "Corp Federation"
    GroupServiceAccountIdentifier = "CORP\gmsa-adfs$"
}
PS C:\> Install-AdfsFarm @farmParams
~~~

如果使用普通域服务账户，则通过 ServiceAccountCredential 参数提供凭据。创建场之前，应确认 gMSA 已正确配置、目标服务器有权检索其密码，并且 TLS 证书已安装在本地计算机证书存储中。

创建完成后，可以通过 Federation Metadata 验证服务是否正常发布元数据：

~~~powershell
PS C:\> Invoke-WebRequest "https://fs.corp.example/FederationMetadata/2007-06/FederationMetadata.xml"
~~~

元数据包含 Federation Service 的标识、端点和公开证书信息，可供支持元数据导入的 RP 或其他 IdP 建立信任。

#### 配置 Web Application Proxy

如果需要从外部网络访问 AD FS，可以在外围网络服务器上安装 WAP：

~~~powershell
PS C:\> Install-WindowsFeature Web-Application-Proxy -IncludeManagementTools

PS C:\> $fsCredential = Get-Credential
PS C:\> $wapParams = @{
    FederationServiceName = "fs.corp.example"
    FederationServiceTrustCredential = $fsCredential
    CertificateThumbprint = "<TLS_CERT_THUMBPRINT>"
}
PS C:\> Install-WebApplicationProxy @wapParams
~~~

WAP 使用 Federation Service Name 和证书与内部 AD FS 建立信任。部署后，应检查 WAP 到 AD FS 的连通性、证书、名称解析和代理信任状态。

#### AD FS 中的证书角色

AD FS 使用多种证书完成不同的安全任务。不能把它们简单理解为“HTTPS 证书”和“签名证书”两种。

- **Service Communications / TLS Certificate**：保护浏览器、WAP 和 Federation Service 之间的 HTTPS 通信。客户端使用证书链和主机名验证服务端身份。
- **Token-Signing Certificate**：AD FS 使用私钥对签发的令牌进行签名。RP 使用对应公钥验证令牌来源和完整性。
- **Token-Decrypting Certificate**：AD FS 使用私钥解密来自上游 Claims Provider、且发给 AD FS 的加密令牌。
- **Relying Party Token-Encryption Certificate**：如果 RP 要求 AD FS 加密发给它的令牌，AD FS 使用 RP 提供的公钥证书加密，只有 RP 持有对应私钥才能解密。

![AD FS 的三类证书](./image/diagrams/adfs-certificate-roles.svg)

*补充示意图：TLS 证书保护通信通道；Token-Signing 证书签名令牌；Token-Decrypting 证书用于解密发给 AD FS 的入站令牌。RP 的令牌加密证书属于另一侧的信任配置。*

AD FS 默认可以使用自动生成并自动轮换的 Token-Signing 和 Token-Decrypting 自签名证书。RP 应通过 Federation Metadata 或受控的证书更新流程获取新公钥。不要把“令牌签名证书必须由公网 CA 签发”当成通用要求；真正需要由客户端信任的 CA 签发并正确匹配服务名称的是 TLS 证书。

签名不等于加密。签名用于完整性和来源验证；如果 RP 要求令牌内容保密，应配置 RP 的 Token-Encryption Certificate。TLS 保护网络传输，令牌加密则保护令牌内容，两者解决的问题不同。

参考：[Microsoft Learn：Install-AdfsFarm](https://learn.microsoft.com/en-us/powershell/module/adfs/install-adfsfarm)、[Install-WebApplicationProxy](https://learn.microsoft.com/en-us/powershell/module/webapplicationproxy/install-webapplicationproxy)、[AD FS Requirements](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/design/ad-fs-requirements)。

### 21.4. 信任关系

AD FS 通过信任关系确定哪些身份来源可以提供声明，以及哪些应用可以接收 AD FS 签发的令牌。最重要的两种关系是 Claims Provider Trust 和 Relying Party Trust。

#### Claims Provider Trust

Claims Provider Trust（CPT）描述 AD FS 信任的上游身份提供方。AD FS 从该提供方接收令牌和声明，再根据接受转换规则（Acceptance Transform Rules）决定哪些声明可以进入本地声明处理流程。

配置 CPT 时，应确认：

- 上游 IdP 的 Entity ID 或 Issuer；
- 接收令牌的协议端点和绑定方式；
- 上游签名证书或 Federation Metadata；
- 接受哪些声明，以及如何转换声明类型和值；
- 上游信任关系的证书更新和元数据刷新方式。

#### Relying Party Trust

Relying Party Trust（RPT）描述 AD FS 信任的下游应用。AD FS 根据 RPT 中的应用标识和端点签发令牌，应用再验证令牌并决定是否授权。

配置 RPT 时，需要确认：

- **Identifier / Audience**：令牌面向哪个应用，必须与 RP 实际配置匹配。
- **Reply URL / Assertion Consumer Service（ACS）**：应用接收令牌的端点。
- **协议配置**：SAML、WS-Federation 或应用实际支持的其他协议。
- **签名验证**：应用信任 AD FS 的 Token-Signing Certificate。
- **令牌加密**：如果应用要求加密令牌，应配置 RP 的 Token-Encryption Certificate。
- **声明规则**：定义允许哪些用户获得令牌，以及令牌中包含哪些声明。

#### 使用 Federation Metadata

如果对端提供 Federation Metadata XML，通常优先使用元数据导入或建立信任。元数据能够描述 Entity ID、端点、协议绑定和签名证书，减少手工输入错误。

但导入元数据并不意味着信任配置可以永久不维护。管理员仍需监控元数据有效性、证书轮换、端点变化和应用标识。尤其在 Token-Signing Certificate 轮换时，应确认 RP 能够及时获取新的公钥。

### 21.5. Claims Rules 与声明处理管道

声明（Claim）是关于用户或请求的一条结构化信息。例如，用户的 UPN、电子邮件地址、组身份、认证方法或业务角色都可以作为声明传递。

AD FS 的职责不是无条件地把 AD DS 中的所有属性发送给应用，而是根据每个信任关系配置的规则，筛选、转换和签发应用真正需要的声明。

#### Claims Pipeline

声明处理管道（Claims Pipeline）描述声明从上游身份来源进入 AD FS，到最终被打包进下游令牌的过程。主要包括三个阶段：

1. **Acceptance Transform Rules**：在 Claims Provider Trust 上执行，决定上游提供的声明是否被接受，以及是否需要转换。
2. **Issuance Authorization Rules**：在 Relying Party Trust 上执行，决定请求者是否允许从 AD FS 获取该 RP 的令牌。规则可以产生 Permit 或 Deny 结果。
3. **Issuance Transform Rules**：在 Relying Party Trust 上执行，决定最终签发给应用的声明类型和值。

![AD FS 声明处理管道](./image/diagrams/adfs-claims-pipeline.svg)

*补充示意图：接受上游声明、判断是否允许签发令牌、转换最终输出声明，是三个不同阶段。*

如果用户直接通过 AD FS 进行本地身份验证，初始声明由本地认证过程产生；如果用户通过上游 Claims Provider Trust 登录，则初始声明来自上游令牌。之后，声明处理仍需遵循对应信任关系的规则。

#### Claim Rule 的组成

Claim Rule Language 是 AD FS 中定义声明处理逻辑的语言。一条规则通常包含条件（Condition）和签发语句（Issuance Statement），二者由箭头运算符连接。

例如，下面的规则将传入的 UPN 声明原样传递到输出声明集中：

~~~text
c:[Type == "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/upn"]
 => issue(claim = c);
~~~

其中：

- 条件部分检查输入声明的 Type 是否为指定的 UPN Claim URI。
- 如果条件匹配，issue 语句会创建对应的输出声明。
- 输出声明随后可以成为后续规则或最终令牌的输入。

AD FS 提供多种规则模板，例如传递或筛选输入声明、发送 LDAP 属性、发送组成员身份、转换输入声明，以及基于输入声明允许或拒绝用户访问。应优先使用规则模板表达常见业务逻辑；只有模板无法满足要求时，才编写自定义 Claim Rule Language。

#### 授权规则与声明转换的区别

授权规则决定用户是否可以获得某个 RP 的令牌；发行转换规则决定令牌中包含哪些声明。这两个问题不能混为一谈。

例如，允许某个用户获得应用令牌，并不意味着可以将该用户的所有 AD DS 属性都放入令牌。反过来，即使规则能够生成某个 Role Claim，也不代表该用户一定通过了 RP 的访问授权判断。

生产环境不应默认使用“Permit All Users”作为所有应用的授权策略。应根据业务要求限制可获得令牌的用户或组，并仅发布应用需要的最少声明。

**从安全评估角度检查声明规则**

审查 AD FS 时，可以沿着令牌签发过程逐项确认信任边界：

1. **上游身份来源**：检查 Claims Provider Trust 是否只信任预期的 IdP，接受规则是否会把不可信或未经验证的声明直接带入本地声明集。
2. **下游应用范围**：检查 Relying Party Trust 的 Identifier、Audience 和 Reply URL/ACS 是否与实际应用一致，避免令牌被发往错误或不受控的端点。
3. **签发授权**：检查 Issuance Authorization Rules 是否限制了能够获取该应用令牌的用户或组。仅限制输出声明，不等于限制谁可以获得令牌。
4. **声明内容**：检查 Issuance Transform Rules 是否只发布应用需要的属性，尤其留意组身份、角色、UPN 和其他可影响应用授权的声明是否能够被用户输入或上游声明不当控制。
5. **令牌信任**：检查签名证书、元数据和证书轮换状态，并确认 RP 验证正确的 Issuer、Audience、签名和有效期。

例如，某个 RP 只需要用户的 UPN 和部门信息，就不应无必要地发布完整组成员关系或其他敏感目录属性。若应用根据 `Role` 声明授予管理员权限，评估时还要追溯该声明由哪条规则生成、其输入声明来自哪个信任方，以及普通用户能否影响其值。这样才能从最终令牌反向追踪到 AD FS 的身份来源和授权配置。

#### 外部属性存储

AD FS 可以从配置的属性存储中读取额外数据，并将其映射为声明。常见来源包括 AD DS、LDAP、SQL Server 和自定义属性存储。

外部属性存储扩大了声明处理的能力，也增加了安全和可用性依赖。配置前应明确：

- AD FS 服务账户具有什么读取权限；
- 哪些属性可以进入最终令牌；
- 外部存储不可用时是否允许签发令牌；
- 查询是否可能泄露密码、密钥或其他敏感数据；
- 外部存储的响应时间是否会影响登录流程。

参考：[Microsoft Learn：Configure Claim Rules](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/configure-claim-rules)、[The Role of the Claims Pipeline](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/the-role-of-the-claims-pipeline)、[The Role of Claim Rules](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/the-role-of-claim-rules)。

### 21.6. 自定义登录页面与属性存储

AD FS 支持自定义登录页面主题，使登录界面的品牌、说明文字和部分页面元素符合组织要求。现代部署应使用受支持的 AD FS Web Theme PowerShell 管理方式，而不是直接修改安装目录中的 ASP.NET 文件或 Web.config。直接修改产品安装文件容易在升级、修补或主题重置时丢失，也会增加维护和安全风险。

自定义属性存储适用于需要从 AD DS 之外的数据源读取声明的场景，例如业务数据库或组织内部的 LDAP 服务。自定义属性存储通常涉及 .NET 代码和 AD FS 服务运行上下文，因此需要重点检查：

- 连接字符串和凭据的保护；
- 查询权限是否遵循最小权限原则；
- 输入值是否经过参数化处理；
- 超时、异常和不可用时的处理方式；
- 是否可能把敏感数据写入令牌或事件日志。

自定义登录页面只影响用户交互界面，不会改变令牌签发规则。登录页显示了某个组织名称或 Logo，也不代表信任关系、声明映射或授权策略已经正确配置。

### 21.7. AD FS 故障排除

排查 AD FS 时，应先确定失败发生在哪个阶段：浏览器是否能到达 Federation Service、用户是否完成身份验证、上游信任是否接受令牌、授权规则是否允许签发，以及 RP 是否成功验证最终令牌。

#### 检查 Federation Service 和证书

可以使用以下命令查看服务配置和证书：

~~~powershell
PS C:\> Get-AdfsProperties

PS C:\> Get-AdfsSslCertificate

PS C:\> Get-AdfsCertificate -CertificateType Token-Signing

PS C:\> Get-AdfsCertificate -CertificateType Token-Decrypting
~~~

检查 Relying Party Trust 时，可以列出应用标识和协议配置：

~~~powershell
PS C:\> Get-AdfsRelyingPartyTrust |
    Select-Object Name,Identifier,ProtocolProfile
~~~

检查 Web Application Proxy 时，可以查看代理配置：

~~~powershell
PS C:\> Get-WebApplicationProxyConfiguration
~~~

#### 检查事件日志与 Correlation ID

AD FS 会将运行事件写入事件查看器的 Applications and Services Logs → AD FS → Admin 日志。可以使用 PowerShell 查看最近的事件：

~~~powershell
PS C:\> Get-WinEvent -LogName "AD FS/Admin" -MaxEvents 30
~~~

浏览器登录错误页面可能包含 Correlation ID。应使用该 ID 在 AD FS 事件日志中定位对应请求，而不是仅根据浏览器显示的错误文字推断原因。

需要更详细信息时，可以在受控排查窗口中临时启用相关诊断日志。诊断日志可能包含用户标识、请求上下文和声明信息，收集后应限制访问并及时清理。

#### 检查浏览器与网络请求

现代浏览器的开发者工具可以帮助检查：

- 登录过程中发生了哪些 HTTP 302 重定向；
- 请求是否到达正确的 Federation Service；
- SAML Response 或其他令牌是否成功返回；
- RP 是否因 Identifier、Audience、Reply URL 或签名不匹配而拒绝令牌；
- 是否出现 TLS 证书验证、DNS 或网络连接错误。

SAML Response 和其他安全令牌可能包含个人信息，也可能是可重放的 Bearer Token。不要把完整令牌直接贴到公开论坛、工单或普通日志中。若必须在授权测试环境中检查令牌，应先脱敏，并在完成分析后安全处理原始数据。

#### 常见故障分类

| 故障类别 | 重点检查 |
| --- | --- |
| TLS 连接失败 | 证书有效期、SAN、证书链、客户端信任和 HTTPS 绑定 |
| Federation Service 无法访问 | DNS、服务名称、网络端口、负载均衡和服务状态 |
| WAP 无法连接 AD FS | WAP 信任、证书指纹、服务名称、SPN 和内部网络连通性 |
| 上游令牌不被接受 | Claims Provider Trust、Issuer、签名证书、协议端点和 Acceptance Transform Rules |
| 用户无法获得 RP 令牌 | Relying Party Identifier、授权规则、用户组声明和请求上下文 |
| RP 拒绝令牌 | Audience、Recipient、签名公钥、令牌有效期、协议绑定和声明格式 |
| 用户属性或角色缺失 | LDAP 属性映射、外部属性存储、Claim Rule 顺序和 Issuance Transform Rules |

排查时应沿请求路径逐层验证，不要一开始就修改所有信任关系或证书。先确认失败发生在哪个阶段，再只调整对应组件。

### 21.8 本章小结

AD FS 通过联合身份验证，让一个身份提供方为另一个应用签发可验证的身份令牌。IdP 验证用户并生成声明，RP 验证令牌并根据声明执行应用授权；Claims Provider Trust 定义上游身份来源，Relying Party Trust 定义下游应用及其令牌要求。

安全评估 AD FS 时，应重点检查信任关系、Issuer 与 Audience、Reply URL/ACS、签名证书、声明接受规则、签发授权规则和输出转换规则。尤其要追踪应用使用的角色或组声明从哪里产生、经过哪些转换，以及普通用户是否能够影响最终令牌中的授权属性。外部属性存储也应纳入检查，因为它可能成为敏感声明的数据来源。

TLS 保护网络传输，令牌签名用于验证签发方和内容完整性，令牌加密用于保护令牌内容；三者解决的问题不同。理解 SAML、WS-Federation、OAuth 2.0 和 OIDC 的令牌用途，也有助于分析其他身份联合系统。

AD FS 的部署向导和日常维护细节不是本章重点。对于渗透测试和安全审计，更重要的是能够从 RP 的访问行为追溯到 AD FS 的信任配置、声明规则和签名验证过程。新建云应用应评估 Microsoft Entra ID 等现代身份平台；现有 AD FS 环境则应根据应用协议、声明规则、属性存储和证书依赖制定迁移方案。

参考：[Microsoft Learn：AD FS Overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/ad-fs-overview)、[AD FS application migration to Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/migrate-ad-fs-application-howto)。

---
