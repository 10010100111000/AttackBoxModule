---
summary: 《Active Directory》第5卷介绍 Active Directory 轻型目录服务（AD LDS）和 Active Directory 联合身份验证服务（AD FS），涵盖实例与分区、架构和管理工具、身份联合、SAML、WS-Federation、信赖方信任与声明规则。
---

## 第 20 章 Active Directory 轻型目录服务

Active Directory Lightweight Directory Services（AD LDS）是一种以独立实例运行的 LDAP 目录服务。它提供目录对象、架构、LDAP 查询和复制能力，但不承载 AD DS 的域命名上下文，也不会让所在服务器成为域控制器。

应用程序可以把自己的用户资料、设备信息、配置和授权对象保存在 AD LDS 中，与企业 AD DS 的用户和计算机目录分开管理。一台服务器可以运行多个独立实例；多个实例加入同一配置集后，共享配置和架构命名上下文，并按配置复制指定的应用程序分区。

AD LDS 的使用场景、目录结构和管理方式与 AD DS 有相似之处，但它以独立实例的形式运行，应用程序可以根据自身需求定义目录架构和数据分区。本章将介绍 AD LDS 的主要用途、基本术语、实例部署、架构管理工具，以及如何创建和管理目录对象。

### 20.1 AD LDS 的常见用途

AD LDS 面向需要 LDAP 目录功能、但不需要部署完整 AD DS 域服务的应用程序。

常见用途包括：

- **应用程序专用目录**：为某个应用保存用户资料、设备对象、配置数据、角色和授权信息，避免将应用专有对象直接加入企业 AD DS。
- **遗留 LDAP 应用的兼容层**：为仍然依赖 LDAP 查询和目录对象模型的应用提供独立目录端点。应用可以使用专门的架构和目录树，不必依赖某个 AD DS 域的组织结构。
- **应用身份与 Windows 身份集成**：通过用户代理对象（User Proxy）关联现有 Windows 安全主体。应用可以在 AD LDS 中维护应用专用属性和授权信息；使用代理对象绑定时，Windows 负责验证对应账户的凭据。
- **开发与架构测试**：在独立实例中测试自定义对象类、属性和访问控制，不必直接修改生产 AD DS 架构。
- **应用目录复制**：在同一配置集的实例之间复制配置和架构命名上下文，并在指定副本之间复制应用程序分区，为 LDAP 应用提供数据冗余。

AD LDS 与 AD DS 承担不同职责。AD LDS 提供应用目录服务，不承担域登录、域控制器定位、组策略或全局编录服务。如果应用需要使用企业 Windows 身份，可以通过 Windows 安全主体绑定或用户代理对象与 AD DS 集成。身份验证成功后，目录访问仍由 AD LDS 的访问控制机制决定。

### 20.2 AD LDS 术语

本章会反复使用以下术语。先了解它们的含义，有助于理解 AD LDS 的架构及其与 AD DS 的区别。

- **实例（Instance）**

  实例是 AD LDS 的独立运行单元，具有自己的服务配置和目录数据库。一台服务器可以运行多个 AD LDS 实例，每个实例独立管理，并使用各自的 LDAP 和 LDAPS 监听端口。

- **配置集（Configuration Set）**

  配置集（Configuration Set）由共享配置命名上下文和架构命名上下文的一组 AD LDS 实例构成。这些实例通过目录复制保持共享配置及架构的一致性；应用程序分区则可以根据需要配置副本集合，并非每个实例都必须保存所有应用程序分区。

- **副本（Replica）**

  副本（Replica）可以指承载目录数据的 AD LDS 实例，也可以指某个命名上下文在该实例上的一份复制数据。配置集成员均承载配置和架构命名上下文的副本；应用程序命名上下文的副本则按分区分别配置。

- **分区或命名上下文（Partition / Naming Context）**

  命名上下文是从一个根对象 DN 开始的目录树，也是目录复制的基本单位。每个 AD LDS 实例都承载配置命名上下文和架构命名上下文，还可以承载一个或多个应用程序命名上下文。

- **应用程序分区（Application Partition）**

  用于存储应用程序数据的目录分区。一个 AD LDS 实例可以包含多个应用程序分区。

- **配置分区（Configuration Partition）**

  用于保存配置集共享的目录服务配置，例如实例对应的服务器对象、目录服务代理对象及复制拓扑。实例的本地服务配置与共享配置分区中的数据应分别理解。

- **架构分区（Schema Partition）**

  用于保存目录对象的类定义和属性定义。同一配置集中的实例共享架构，因此应用程序分区使用该配置集的架构定义。

- **可绑定对象（Bindable Object）**

  可绑定对象是其对象类包含 `msDS-BindableObject` 静态辅助类的目录对象，例如导入相应架构后创建的 `user` 对象。AD LDS 可以使用该对象自身的凭据对其进行身份验证，具体还需满足账户状态及密码等要求。

- **可绑定代理对象（Bindable Proxy Object）**

  可绑定代理对象的对象类包含 `msDS-BindProxy` 静态辅助类，例如 `userProxy`。此类对象通过 `objectSid` 关联 Windows 安全主体。客户端使用代理对象的 DN 和对应 Windows 账户的密码进行 LDAP 简单绑定时，由 Windows 验证凭据；AD LDS 根据绑定后的身份及目录访问控制配置决定访问权限。代理对象不需要维护一份独立的 Windows 账户密码。

![AD LDS 实例、配置集和应用程序分区的关系](./image/diagrams/ad-lds-configuration-set-topology.svg)

*补充示意图：同一配置集中的实例共享配置和架构命名上下文；应用程序分区可以只复制到选定副本。独立实例不会自动共享目录数据。*

### 20.3 AD DS 与 AD LDS 的区别

AD LDS 沿用了 AD DS 的许多目录服务机制，例如 LDAP、目录对象、架构和复制，但它不承担域控制器的职责。两者在实例运行方式、目录发现、分区查询、对象作用域和身份管理等方面存在差异。

#### 独立运行的实例

AD LDS 由独立的 `dsamain.exe` 进程承载，而 AD DS 域控制器中的目录服务由 LSASS 承载。因此，AD LDS 的每个实例都可以作为独立服务启动和停止；维护某个实例通常不需要重启整台服务器。

同一台服务器可以运行多个 AD LDS 实例。每个实例具有独立的 Windows 服务、目录数据库和 LDAP/LDAPS 监听端口。不同配置集可以使用不同架构；加入同一配置集的实例则共享配置和架构命名上下文。AD DS 域控制器则承载其所在域的域命名上下文，并按 AD DS 的标准服务端口提供目录服务。

#### 可配置的 LDAP 端口

AD LDS 实例的 LDAP 和 LDAPS 监听端口可以在创建实例时指定。同一台服务器运行多个实例时，需要为各实例分配不同的可用端口。AD DS 域控制器使用标准 LDAP 服务端口；不能通过修改看似与端口有关的注册表项来改变其固定监听端口。

#### 服务发现方式不同

AD LDS 实例不是域控制器，DC Locator 不会把它当作域控制器进行定位。应用程序通常需要配置实例所在服务器的名称和 LDAP/LDAPS 端口，或使用 AD LDS 发布的服务连接点（Service Connection Point，SCP）查找实例。

在具备 AD DS 服务发布条件和相应权限时，SCP 通常发布在承载实例的计算机对象下。其 `keywords` 属性可记录实例名称、站点、命名上下文及其他标识信息；`serviceBindingInformation` 则可保存实例的连接地址和端口。示例 20-1 展示了一个 AD LDS SCP 中的相关属性。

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


`serviceBindingInformation` 保存客户端连接实例时使用的协议、主机名和端口，例如：

```
>serviceBindingInformation: ldaps://adamserver.mycorp.com:636
>serviceBindingInformation: ldap://adamserver.mycorp.com:389
```


`keywords` 还记录了该实例承载的命名上下文，例如：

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


下面两项表示该实例持有的 FSMO 角色：

```
>keywords: fsmo:naming
>keywords: fsmo:schema
```


实例所属的站点：

```
>keywords: site:Default-First-Site-Name
```


实例名称：

```
>keywords: instance:ADAM1
```


此外，SCP 还可以包含用于描述实例功能的对象标识符（Object Identifier，OID）：

```
>keywords: 1.2.840.113556.1.4.1791
>keywords: 1.2.840.113556.1.4.1851
```


应用程序也可以根据需要添加其他关键字，以便筛选实例或命名上下文。有关 AD LDS 中 `serviceConnectionPoint` 对象的更多信息，请参阅：

- [管理 AD LDS 服务发布](http://bit.ly/YJtzTa)
- [服务连接点（SCP）与 ADAM/AD LDS](http://bit.ly/10ePLF5)
- [复制、基于主机和数据库服务的服务连接点](http://bit.ly/10afIXR)

#### 没有全局编录（Global Catalog，GC）

AD DS 的全局编录允许客户端通过专用端口查询林中的多个命名上下文，对于其他域的域命名上下文，GC 保存部分属性副本；对于本地域的域命名上下文，则保存完整副本。AD LDS 没有与之对应的 GC 服务，但 LDAP 服务器支持一种特殊控件，可以让客户端在一次搜索中跨越同一实例的多个命名上下文。

该功能使用 `LDAP_SERVER_SEARCH_OPTIONS_OID` 控件，并设置 `SERVER_SEARCH_FLAG_PHANTOM_ROOT` 标志。客户端可以据此搜索 AD LDS 实例中的所有分区，或搜索符合指定范围的分区。不过，这种搜索方式要求应用程序使用 LDAP API 构造并发送相应控件；仅使用 ADSI 的脚本或程序不能直接使用这一机制。

> **注意**：`LDAP_SERVER_SEARCH_OPTIONS_OID` 与 `SERVER_SEARCH_FLAG_PHANTOM_ROOT` 组合使用，可启用跨命名上下文搜索。AD DS 也支持该控件，但通常使用全局编录完成林范围查询。有关详细信息，请参阅[相关说明](http://bit.ly/16YMTm3)。

如果应用程序无法发送上述 LDAP 控件，也可以通过应用程序分区建立一个集中查询目录：创建一个额外的应用程序分区，将其他分区中需要跨分区查询的对象和属性同步到该分区，再让查询方读取其中的数据。若查询需求只是根据 `sAMAccountName` 等少量公共属性查找对象 DN，这种方式可以提供统一的查询入口；但需要额外维护同步任务和数据一致性。

缺少全局编录也意味着 AD LDS 不提供 Outlook 和 Exchange 通讯簿所依赖的 NSPI（Name Service Provider Interface）服务。NSPI 及其后端通讯簿支持功能由 AD DS 的全局编录组件提供，AD LDS 不包含这部分功能。

#### 应用程序分区的顶级对象类

AD DS 的应用程序分区以 `domainDNS` 类对象作为分区根对象。AD LDS 对分区根对象的要求更灵活：只要所选对象类满足容器对象的要求，就可以用作应用程序分区的顶级对象。因此，分区根对象可以采用 `organizationalUnit`、`container`、`o`、`c` 或 `l` 等类。原书还列出了 `user`，但具体能否作为分区根对象，应以该类是否满足目录服务对分区根对象的容器要求为准。

#### 组和用户的作用范围

AD LDS 安全主体的作用范围与其所在的命名上下文有关。例如，在应用程序分区 1 中创建的用户或组，不能直接用于为分区 2 中的对象分配权限，也不能直接加入分区 2 中的组。配置分区中的 Windows 安全主体和 AD LDS 安全主体则可以按 AD LDS 的规则加入其他分区中的组。

#### FSMO 角色

AD DS 林有两个林级 FSMO 角色：架构主机（Schema Master）和域命名主机（Domain Naming Master）；每个域另有三个域级角色：PDC 仿真器、RID 主机和基础结构主机。AD LDS 的 FSMO 角色较少：每个配置集只有命名主机（Naming Master）和架构主机两个角色，与应用程序分区和副本数量无关。

命名主机负责处理配置集中的命名上下文创建等操作；架构主机负责处理架构更新。添加新的应用程序分区时，需要联系命名主机；修改架构时，需要联系架构主机。

AD LDS 不需要 RID 主机，但仍然需要为目录安全主体分配唯一 SID。AD DS 使用域 SID 加 RID 的方式标识域主体，RID 由 RID 主机分配；AD LDS 则采用不同的 SID 生成方式，不依赖 RID 池。AD LDS SID 的结构与 Windows SID 的结构相似，但其标识符颁发机构和子颁发机构字段的用途有所不同。

**Windows SID 与 AD LDS SID 的区别**

Windows SID 由标识符颁发机构（Identifier Authority）和子颁发机构（Subauthority）等字段组成，文本形式通常如下：

```
S-v-id-s1-s2-s3-s4-s5-s6-s7-s8-s9-s10-s11-s12-s13-s14-s15
```

其中，`v` 是 SID 结构版本，当前为 1；`id` 是标识符颁发机构，用于标识 SID 的颁发机构，例如 NULL（0）、World（1）、Local（2）和 NT Authority（5）。后面的 `s1–s15` 是子颁发机构字段，最多可有 15 个。域或本地账户的 SID 通常以最后一个子颁发机构作为相对标识符（RID），由域或计算机按照分配机制保证唯一性。

AD LDS 自身目录安全主体使用的 SID 以其所在命名上下文（NC）根对象的 SID 为基础。NC 根对象本身会获得一个 SID，其中包含一个 `SubAuthority` 值；该值与 `IdentifierAuthority` 一起构成该 NC 的 SID 前缀。同一配置集中的不同 NC 根对象具有不同的前缀。

对于普通 AD LDS 安全主体对象，目录服务沿用其 NC 根对象 SID 的 `IdentifierAuthority` 和第一个 `SubAuthority`，再追加四个 `SubAuthority` 值。这四个值来自一个独立生成的随机 GUID，分别作为四个 DWORD 写入 SID；它们与该对象的 `objectGUID` 无关。因此，普通 AD LDS 安全主体的 SID 共包含五个 `SubAuthority` 值：

```text
S-1-<NC IdentifierAuthority>-<NC SubAuthority>-<GUID DWORD 1>-<GUID DWORD 2>-<GUID DWORD 3>-<GUID DWORD 4>
```

AD LDS 内置角色组使用另一种专门规则。每个命名上下文的 `Roles` 容器中，内置组的 SID 由 NC 根对象 SID 再追加一个固定 RID 构成，因此只包含两个 `SubAuthority` 值。例如，Administrators 使用 RID 512，Users 使用 RID 513，Readers 使用 RID 514。这些固定 RID 不能与普通 AD LDS 安全主体使用的随机 GUID 子颁发机构值混为一谈。

可绑定代理对象（`userProxy`）代表底层 Windows 安全主体，其 `objectSid` 是对应 Windows 用户的 SID，不使用 AD LDS 为自身安全主体生成 SID 的算法。AD LDS 的 SID 生成规则见 [MS-ADTS：Processing Specifics](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/4abb8593-61c9-4da2-83c4-72d19760508d)；内置角色组的 SID 规则见 [MS-ADTS：Roles Container](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/48e67134-40e2-42e9-b3cf-8966f421f692)，代理对象的身份规则见 [MS-ADTS：Bind Proxies](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/2ed97617-00a9-4f8c-8005-23a5f926111f)。

#### 架构（Schema）

与 Active Directory 的默认架构相比，AD LDS 的初始架构非常精简，在本书所述历史版本中仅包含 44 个类和 268 个属性；实际数量取决于版本及已导入的架构扩展。Microsoft 随 AD LDS 提供了若干 LDIF 文件，用于扩展架构，使其能够创建 `inetOrgPerson`、`user` 等标准对象。AD LDS 也支持进一步自定义架构，扩展过程与 Active Directory 类似。

不同配置集的 AD LDS 实例可以使用各自的架构，即使它们运行在同一台物理计算机上。属于同一配置集的实例则共享并复制架构分区，因此不能将其架构视为完全独立。

#### 服务账户（Service Account）

AD DS 的目录服务由域控制器上的 LSASS 承载，并使用 Local System 安全上下文。AD LDS 则以独立的 Windows 服务运行，默认可以使用 Network Service，也可以在安装实例时指定其他 Windows 服务账户。所选账户需要具备运行实例及访问相关文件和资源所需的权限。

#### 配置分区和架构分区的名称

AD LDS 与 AD DS 一样，都有配置命名上下文和架构命名上下文。不同之处在于，AD LDS 没有根域，因此这两个命名上下文的 DN 不以域 DN 为基础，而是使用创建配置集时生成的 GUID；同一配置集的副本共享这些命名上下文的 DN。例如：

```
CN=Configuration,CN={E28AE3C2-1228-4F6B-917C-56B9757DB796}
```

#### 默认目录权限

AD DS 的默认目录权限需要兼顾域服务及常见应用程序的使用需求。AD LDS 的默认权限则围绕应用程序分区中的目录管理划分：Readers 组具有读取权限，Administrators 组负责管理目录对象，Instances 组用于支持实例间的复制。对象最终具有的权限仍由其安全描述符及相应架构定义决定。

#### 用户主体名称（User Principal Name，UPN）

AD DS 中常见的 UPN 格式为 `user@suffix`。AD LDS 的 UPN 格式更灵活，也可以使用 `joe` 这样的简单名称。AD LDS 会检查 UPN 是否重复，避免多个对象使用相同的 UPN。Windows Server 2012 R2 及后续版本的 AD DS 也加入了林范围的 UPN/SPN 唯一性检查。具体行为可参阅 [Microsoft 关于 UPN 和 SPN 唯一性的说明](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/component-updates/spn-and-upn-uniqueness)。

#### 身份验证

AD LDS 可以验证两类安全主体：AD LDS 目录自身的安全主体，以及 Windows 安全主体。前者通过 AD LDS 中的可绑定对象进行身份验证；后者使用 Windows 账户进行身份验证，账户所属的安全组可参与后续授权，但组本身不是提供登录凭据的账户。

AD LDS 自身的可绑定对象，其对象类必须包含相应的可绑定辅助类；对象还需要设置有效密码，并处于允许登录的状态。客户端可以使用 LDAP 简单绑定，以及相应版本支持的摘要身份验证机制。LDAP 简单绑定机制本身不提供密码加密，因此应使用 TLS 保护传输。Windows 本地账户或域账户则可以使用 AD LDS 支持的 SASL 机制进行身份验证。

`RequireSecureSimpleBind` 用于控制 AD LDS 自身安全主体是否必须通过受保护的连接执行简单绑定。根据 MS-ADTS，该设置未显式配置时的默认值为 0。管理员应结合客户端支持情况配置连接保护要求。此设置只控制 AD LDS 自身安全主体的简单绑定，不控制代理绑定。

**绑定重定向（Bind Redirection）**

可绑定代理对象（Bindable Proxy Object）将 AD LDS 中的目录对象与 Windows 安全主体关联起来。客户端使用代理对象的 DN 和对应 Windows 账户的密码进行简单绑定时，AD LDS 会将凭据验证交由 Windows 完成。身份验证成功后，AD LDS 再根据代理对象及目录中的权限设置处理后续访问。原书还介绍了通过代理对象处理密码更改的功能。

代理绑定使用独立的连接保护设置。`RequireSecureProxyBind` 未显式配置时默认为 1，即代理对象的简单绑定必须通过受保护的连接完成。有关这两个设置的定义和默认值，参见 [MS-ADTS：LDAP 可配置设置](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/41cbdb2c-eab1-45b0-8236-ae777b1c5406)。

![AD LDS：三种身份来源](./image/diagrams/ad-lds-bind-identities.svg)

*补充示意图：区分自身目录账户、Windows 安全主体和 Bind Proxy。凭据验证与目录对象授权属于不同阶段；实际绑定机制依配置而定。*

#### 在配置分区中创建用户

AD LDS 允许在配置分区中创建 `user` 和 `userProxy` 对象。创建后，这些安全主体可以按配置加入其他命名上下文中的组。例如，可以将配置分区中的用户加入配置分区的 Administrators 组，再利用该组与各应用程序分区 Administrators 组之间的嵌套关系，使该用户能够管理相应的 AD LDS 实例，而不必使用 Windows 用户账户。

要启用此功能，需要在配置分区的 `CN=Directory Service` 对象的 `msDS-Other-Settings` 属性中设置：

`ADAMAllowADAMSecurityPrincipalsInConfigPartition=1`。

#### 新增和更新的工具

AD LDS 早期版本的管理工具相对有限。后来，Microsoft 增加了 ADSchemaAnalyzer、ADAMSync 等工具，并更新了 Active Directory 站点和服务、LDP 等管理工具，使其能够与 AD LDS 配合使用。后文将介绍这些工具的用途。

### 20.4 AD LDS 安装

部署 AD LDS 分为两个阶段：先安装 AD LDS 服务器角色，再创建目录实例。安装服务器角色会添加所需的系统组件；管理工具可随角色一并安装。安装角色与创建目录实例是两个独立操作。创建实例时，才需要指定数据库位置、监听端口、服务账户、初始管理员和应用程序分区。

#### 安装 AD LDS 服务器角色

在现代 Windows Server 中，可以使用服务器管理器安装 AD LDS 角色，也可以在提升权限的 PowerShell 会话中执行：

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
| LDAP / LDAPS 端口 | 每个实例都需要可用的监听端口。LDAP 和 LDAPS 的标准端口分别为 389 和 636；实例实际使用的端口由安装配置决定，应避免与现有服务冲突 |
| 数据库和日志路径 | 数据库文件与事务日志可以放在不同卷上。生产环境应根据磁盘性能、容量和恢复要求规划位置 |
| 服务账户 | 默认使用 Network Service。根据复制身份验证、远程资源访问和服务身份隔离要求选择适当的 Windows 服务账户 |
| 初始管理员 | 指定哪些 Windows 用户或组可以管理该 AD LDS 实例。服务器本地 Administrators 组并不会自动获得实例内部的目录管理权限 |
| 架构 LDIF | 仅导入应用实际需要的对象类和属性定义，例如 user、userProxy 或 inetOrgPerson；不要为了方便而无条件导入所有扩展 |
| 应用程序分区 | 可以在实例创建时建立初始应用程序分区，也可以在之后根据应用的数据模型添加 |

实例的 LDAP 端口和 LDAPS 端口是客户端连接的入口。配置 LDAPS 端口后，还需为实例配置符合要求的服务器证书，并验证客户端对证书链及服务器名称的校验。应用程序必须使用正确的服务器名称和端口；不能假设 AD LDS 会像 AD DS 一样通过域控制器定位自动选择服务器。

#### 创建副本并加入配置集

如果要在多台服务器上部署同一目录的副本，创建新实例时可以选择加入现有配置集。向导会要求提供：

- 配置集中一个可连接实例的服务器名称和 LDAP 端口；
- 有权管理该配置集的凭据；
- 当前副本需要承载的应用程序分区列表。

新副本加入配置集后，会复制配置命名上下文和架构命名上下文。应用程序分区则按照创建副本时的选择和后续复制配置进行复制。因此，同一配置集中的实例可以承载不同的应用程序分区。

部署副本后，应检查复制伙伴、分区副本范围、初始同步结果和后续复制状态，并通过 LDAP 查询验证应用所需的数据。

#### 规划数据库和服务身份

每个 AD LDS 实例都有自己的数据库和事务日志。规划存储时，应考虑应用程序分区的数据规模、查询负载和写入频率，并将数据库与日志文件纳入备份计划。

Network Service 在访问网络资源时通常使用宿主计算机的身份（域环境中为计算机账户）。若使用专用服务账户，应分别规划“作为服务登录”（Log on as a service，SeServiceLogonRight）登录权利、数据库及日志文件访问权限、远程资源访问权限和配置集复制所需的身份验证条件，遵循最小权限原则。

#### AD LDS 回收站与功能级别

AD LDS 回收站以配置集为单位启用，要求配置集功能级别至少为 Windows Server 2008 R2。启用前，应确认配置集功能级别和各副本的 Windows Server 版本满足要求，并检查应用程序对已删除对象及目录同步的处理方式。该功能启用后无法关闭，因此应先在测试配置集中验证，再决定是否在生产环境启用。

Windows Server 2025 对新建 AD LDS 配置集提出了新的最低功能级别要求：新配置集至少使用 Windows Server 2016 功能级别；向现有配置集添加 Windows Server 2025 副本时，现有配置集也必须至少达到 Windows Server 2016 功能级别。AD LDS 使用配置集功能级别，而不是 AD DS 的域功能级别与林功能级别组合；上述最低要求针对 Windows Server 2025 部署，不应推广到历史版本。旧配置集在升级前，应先检查现有副本版本和配置集功能级别。

参考：[Microsoft Learn：AD LDS overview and deployment](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-lds-overview)、[Windows Server 2025 中的新增功能](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/whats-new-active-directory-domain-services-insider-preview)。

### 20.5 工具

管理 AD LDS 时，需要根据任务选择工具。服务器管理工具用于安装角色和创建实例；LDAP 工具用于查询、修改目录对象；架构工具用于比较或导入架构定义；复制和数据库工具则用于检查实例间的数据同步及数据库状态。

| 工具 | 主要用途 | 适合处理的问题 |
| --- | --- | --- |
| AD LDS Setup Wizard | 创建独立实例或加入现有配置集 | 实例名称、端口、数据库路径、服务账户和初始管理员 |
| ADSI Edit | 浏览和修改目录对象及属性 | 检查 DN、属性值、对象安全描述符和分区内容 |
| LDP | 执行 LDAP Bind、Search、Modify 及控制操作 | 验证 LDAP 行为、检查 RootDSE、调试筛选器和安全描述符 |
| LDIFDE | 以 LDIF 格式导入和导出目录对象 | 批量创建、修改、删除对象，导入架构扩展 |
| Active Directory PowerShell 模块 | 通过 AD Web Services 查询和管理目录对象 | 自动化查询、对象属性检查和日常管理 |
| AD Schema Analyzer | 比较两个 LDAP 目录的架构 | 识别架构差异并生成可审查的 LDIF 变更 |
| dsdbutil / dsmgmt | 执行 AD LDS 数据库和实例维护任务 | 数据库维护、实例配置及命名上下文管理 |
| repadmin | 检查目录复制拓扑、复制伙伴和复制状态 | 判断副本是否同步、定位复制错误 |

#### 使用 Active Directory PowerShell 模块连接 AD LDS

Active Directory PowerShell 模块支持 AD DS 和 AD LDS。对于 AD LDS，应通过 `-Server` 指定服务器名称及实例的 LDAP 端口。相关 cmdlet 依赖 Active Directory Web Services（ADWS），而不是直接向指定端口发送 LDAP 请求；服务器上的 ADWS 必须能够为目标实例提供服务。下面的示例读取实例的 RootDSE：

~~~powershell
PS C:\> Get-ADRootDSE -Server "adlds01.corp.example:50000"
~~~

RootDSE 可以显示该实例承载的命名上下文、支持的 LDAP 控制和其他目录服务能力。查询对象时，可以从 RootDSE 获取实际配置命名上下文的 DN，作为搜索基点：

~~~powershell
PS C:\> $server = 'adlds01.corp.example:50000'
PS C:\> $root = Get-ADRootDSE -Server $server
PS C:\> Get-ADObject -Server $server -SearchBase $root.configurationNamingContext -SearchScope OneLevel -Filter *
~~~

连接 AD LDS 时，不能把 AD DS 域名、默认 LDAP 端口或默认命名上下文当成通用值。应先查询 RootDSE，再根据实际实例配置选择搜索基点。

#### LDIFDE 与架构变更

LDIFDE 可以导入或导出目录对象，也可以导入架构扩展。架构变更应以经过审查的 LDIF 文件为部署输入，先在开发或测试配置集中验证导入结果，再将同一版本的变更文件用于生产部署。不要直接在生产环境中导入未经检查的架构文件；尤其需要确认属性语法、对象类继承关系、必需属性和默认安全描述符。

#### 复制与数据库工具

排查 AD LDS 副本复制问题时，先确认复制拓扑、命名上下文的副本范围和复制伙伴状态。使用 `repadmin` 检查复制时，应以服务器名称和实例 LDAP 端口标识目标实例，而不是仅指定宿主服务器名称。

`dsdbutil` 和 `dsmgmt` 分别提供数据库维护和目录服务管理功能，执行实例相关操作前应选定目标实例。它们不应作为日常 LDAP 对象管理工具使用；执行数据库维护前，必须确认实例状态、备份和维护窗口。AD LDS 的数据库维护与 AD DS 的数据库维护原理相近，但操作目标应明确指向对应 AD LDS 实例。

#### 关于 ADAMSync 等旧工具

ADAMSync 是早期提供的目录同步工具，用于将 AD DS 中的对象单向同步到 AD LDS。现有环境中仍可能使用它。ADAMSync 同步目录对象及选定属性，不复制 AD DS 用户的密码或密码哈希。应用若需要利用 AD DS 凭据进行身份验证，应单独设计身份验证机制。规划同步时，还应确定属性映射、删除传播和对象冲突处理方式。

`ADAMInstall` 和 `ADAMUninstall` 是早期 ADAM 使用的安装工具名称。当前 Windows Server 环境应通过 AD LDS 服务器角色和实例配置向导完成安装。

### 20.6 AD LDS 架构

AD LDS 的基础架构包含与 AD DS 共用的一部分类和属性，以及 AD LDS 特有的架构定义。管理员可以像扩展 AD DS 架构一样，为 AD LDS 添加所需的类和属性定义。

AD LDS 也适合用于测试架构扩展。可以在测试实例中反复创建、修改和验证架构定义；如果需要比较不同版本的架构，还可以在同一台服务器上运行多个属于不同配置集、使用不同架构的实例。同一配置集中的实例共享架构命名上下文，架构变更通过目录复制传播。有关架构对象和扩展方法的基础知识，请参阅第 5 章和第 17 章。

#### 默认安全描述符

AD DS 的许多对象类会在 `defaultSecurityDescriptor` 属性中定义默认 ACE。AD LDS 基础架构通常不为对象类预设这类默认 ACE；导入的架构扩展或自定义类则可能定义 `defaultSecurityDescriptor`。因此，创建对象时，如果没有另外提供安全描述符，对象通常不会从类定义中获得显式 ACE，其初始 DACL 主要由父容器中适用于该对象的可继承 ACE 构成。对象的所有者、DACL 和 SACL 仍应按照安全描述符的构造规则分别确定。

为自定义类设计架构时，也可以采用这种方式，让对象权限通过继承统一管理。只有在应用确实需要对象级默认权限时，才应在类的默认安全描述符中定义相应 ACE。

#### 可绑定对象与可绑定代理对象

AD LDS 支持两种可用于 LDAP Bind 的目录对象：

- **可绑定对象（Bindable Object）**：由 AD LDS 直接验证身份，凭据保存在 AD LDS 数据库中。导入相应架构后创建的 `user` 对象就是一种示例。
- **可绑定代理对象（Bindable Proxy Object）**：AD LDS 通过代理对象的 `objectSid` 关联 Windows 安全主体，并在代理绑定时由 Windows 验证该主体的凭据。AD LDS 中的 `userProxy` 对象用于表示该主体，而不是保存其 Windows 密码。

要让某个对象类支持其中一种绑定方式，必须在定义该类时，将 `msDS-BindableObject` 或 `msDS-BindProxy` 静态辅助类加入该类的定义。如果两种辅助类同时关联到同一个对象类，`msDS-BindableObject` 优先。

> **注意**：这两种辅助类必须在创建 `classSchema` 对象时指定，不能在类定义创建后再追加。原因是这些辅助类要求类定义包含创建时就必须确定的属性。

### 20.7 使用 AD LDS

完成实例安装和架构准备后，就可以创建应用程序分区，并在其中建立应用程序需要的目录对象。本节通过一组 LDIF 示例演示这些基本操作，包括创建分区、容器、用户、用户代理和组。

以下示例假设 AD LDS 实例已经导入 `MS-User.LDF` 和 `MS-UserProxy.LDF`，并使用 `ldifde.exe` 执行目录修改。LDIF 文件便于记录和审查目录变更；重复导入前应检查对象是否已经存在；熟悉脚本或其他 LDAP 客户端的读者，也可以使用相应工具完成相同操作。

> **注意**：如果您更喜欢使用命令行工具而不是基于 GUI 的工具，请将您的 Web 浏览器指向 [http://www.joeware.net](http://www.joeware.net/) 并下载 *admod* 和 *adfind* 免费实用程序。这些命令行工具专门针对 Active Directory 和 AD LDS 进行了优化，并具有若干内置功能，可利用通过活动目录服务接口( Active Directory Service Interfaces ,ADSI) 无法获得的特殊功能。

#### 创建应用程序分区

应用程序分区用于存放应用程序的数据。若实例安装时已经创建了所需分区，就可以直接使用；否则，需要先创建分区，再向其中添加对象。

创建 AD LDS 应用程序分区时，需要指定分区根对象的可分辨名称（Distinguished Name，DN）、`objectClass` 和 `instanceType`。其中 `instanceType` 的值为 `5`（命名上下文根标志 `0x1` 与可写标志 `0x4` 的组合）；DN 决定分区根对象在目录树中的位置，`objectClass` 则指定根对象所属的类。例如，使用 `organizationalUnit` 类时，DN 通常以 `OU=` 开头；使用 `container` 类时，则以 `CN=` 开头。

AD LDS 允许使用符合要求的容器类作为应用程序分区根对象。下面的 LDIF 示例展示了几种不同类型的分区根对象。每个条目都会创建一个分区；如果只需要其中一种类型，只需保留对应的条目。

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

`ldifde` 的 `-s` 参数只指定服务器名，端口必须通过 `-t` 指定。普通 LDAP 通常使用 389，LDAPS 通常使用 636；命令中应分别写为 `-s <server> -t <ldap_port>` 和 `-s <server> -t <ldaps_port>`，不能把端口拼接到 `-s` 的服务器名中。

创建 LDIF 文件后，运行以下命令：

```
> ldifde -i -f create_app_parts.ldf -s <server> -t <ldap_port>
```

> **注意**：您也可以使用 *ntdsutil.exe* 创建应用程序分区。

#### 创建容器

在 AD LDS 中，可以通过 LDAP Add 操作创建容器，操作方式与 AD DS 类似。以下示例将在 *AddressBook* 应用程序分区根下创建多个容器。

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
> ldifde -i -f create_containers.ldf -s <server> -t <ldap_port>
```

#### 创建用户

在 AD LDS 中创建用户与在 AD DS 中创建用户类似。一个较为明显的差异是 AD LDS 用户没有 `sAMAccountName` 属性。尽管可以定义该属性并将其链接到 `user` 类，但它不会具有与 Active Directory 中相同的特殊属性，例如强制唯一性。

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

示例密码仅用于演示。实际部署应为各账户设置独立密码，并保护包含明文密码的 LDIF 文件。设置密码后，还应检查账户启用状态及密码策略是否满足应用要求。

创建 LDIF 文件后，运行以下命令：

```
> ldifde -i -f create_users.ldf -s <server> -t <ldaps_port>
```

> **警告**：默认情况下，使用 *ldifde.exe* 在 Active Directory 中创建已启用的用户需要 128 位 SSL 连接，并且需要对引号内 Unicode 版本的密码进行 Base64 编码。有关详细信息，请参阅 http://support.microsoft.com/kb/263991。

对于 AD LDS，Microsoft 启用了 `userPassword` 属性，使其可作为 `unicodePwd` 的写入别名，并移除了 `unicodePwd` 所需的特殊格式要求。这样一来，您的 LDIF 文件便可以指定明文密码；不过，除非您已通过 *dsmgmt* 放宽了密码操作对安全连接的要求，否则仍然存在 SSL 要求。

> **注意**：Windows Server 2003 及更高版本的域控制器( Domain Controller ,DC)也能够使用 `userPassword` 属性代替 `unicodePwd`；但您必须通过 `dsheuristics` [属性](http://bit.ly/13ydHe0)启用该功能。

AD LDS 与 AD DS 对 `userPassword` 的处理规则不同。在 AD LDS 中，`userPassword` 可以用于初次设置密码、管理员重置密码和用户更改密码；目录服务会将其写入底层密码数据。更改密码时，LDAP Modify 请求先删除旧值，再添加新值；管理员重置密码时，使用单个 `replace` 操作。`userPassword` 的值使用 UTF-8 字符串，不需要 `unicodePwd` 所要求的引号和 BER 编码，但仍须通过符合要求的 SSL/TLS 或 SASL 加密连接。

用户更改密码的 LDIF 示例：

~~~ldif

dn: cn=g.washington,cn=users,cn=AddressBook
changetype: modify
delete: userPassword
userPassword: OldPassword1!
-
add: userPassword
userPassword: NewPassword1!
-
~~~

管理员重置密码的 LDIF 示例：

~~~ldif

dn: cn=g.washington,cn=users,cn=AddressBook
changetype: modify
replace: userPassword
userPassword: NewPassword1!
-
~~~

在 AD DS 中，`userPassword` 只有在域功能级别和 `dSHeuristics` 的 `fUserPwdSupport` 条件满足时才具有密码修改语义；否则它只是普通属性。AD DS 的常规 LDAP 密码修改仍使用 `unicodePwd`。参见 [MS-ADTS：userPassword](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f3adda9f-89e1-4340-a3f2-1f0a6249f1f8) 和 [Microsoft：Change Windows Active Directory and LDS user password through LDAP](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/change-windows-active-directory-user-password)。

使用 ADSI 脚本、*ldp.exe* 或命令行工具（例如前面提到的 *admod.exe*）也可以执行这些密码操作。

#### 创建用户代理

`userProxy` 是 AD LDS 提供的一种对象类，用于在目录中表示现有的 Windows 用户。它本身不保存该 Windows 用户的密码，而是通过 `objectSID` 属性关联对应的 Windows 安全主体。`objectSID` 必须在创建对象时指定，创建后不能再修改。

默认情况下，客户端使用 `userProxy` 对象的可分辨名称（Distinguished Name，DN）或用户主体名称（User Principal Name，UPN），通过 SSL 保护的 LDAP 简单绑定连接 AD LDS。AD LDS 根据 `userProxy` 对象中的 SID 找到对应的 Windows 用户，然后使用该用户的 SAM 账户名称（必要时还包括 NetBIOS 域名）和客户端提供的密码调用 `LogonUser` 完成身份验证。

身份验证成功后，Windows 会为该用户建立安全令牌。该用户在 AD LDS 中能够获得的访问权限，来自以下安全主体所拥有的权限：

- `userProxy` 对象本身；
- 对应的 Windows 用户所属的组；
- 该 `userProxy` 对象所属的组。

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
> ldifde -i -f create_userproxies.ldf -s <server> -t <ldap_port>
```

本例将域用户的 SID 写入 `joeproxy` 对象的 `objectSID` 属性。客户端使用 `joeproxy` 绑定 AD LDS 时，AD LDS 会根据该 SID 找到对应的 Windows 用户，并通过 `LogonUser` 验证客户端提供的凭据。

##### 特殊注意事项

`userProxy` 可以关联能够通过 AD LDS 实例所在服务器的信任通道完成身份验证的 Windows 用户，包括本地账户、域账户和受信任域中的账户。使用本地账户时，身份验证只能由该账户所属的计算机完成。因此，在包含多个副本的配置集中，只有能够验证该本地账户的服务器可以完成相应绑定；其他副本无法使用该账户完成身份验证。

创建 `userProxy` 时还需要注意 SID 是否已经被占用。如果某个 Windows 用户的 SID 已经作为 `foreignSecurityPrincipal` 对象添加到 AD LDS 实例，就不能再创建具有相同 `objectSID` 的 `userProxy` 对象。目录服务会拒绝该修改，并返回 `unwilling to perform` 错误。

#### 重命名用户

用户姓名发生变化时，目录中的显示名称、邮件地址和登录名称通常也需要同步更新。下面的示例通过 LDIF 修改前面创建的用户，并同时更改对象的相对可分辨名称（RDN）。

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
newrdn: cn=george.washington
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
newrdn: cn=john.adams
deleteoldrdn: 1
```

创建 LDIF 文件后，运行以下命令：

```
> ldifde -i -f rename_users.ldf -s <server> -t <ldap_port>
```

每个用户的重命名分为两个 LDAP 操作。第一个操作更新 `userPrincipalName`、`mail` 和 `displayName` 等属性；第二个操作使用 `modrdn` 修改对象的 RDN。RDN 改变后，`cn`、`name` 和 `distinguishedName` 等与对象名称相关的属性也会随之更新。

#### 创建组

在 AD LDS 中创建组的方式与创建其他目录对象类似。AD LDS 组不要求使用 AD DS 中常见的 `sAMAccountName` 属性，因此创建时只需指定对象的 DN 和 `objectClass`。如果创建请求没有指定 `groupType`，AD LDS 会自动将其设置为 `GROUP_TYPE_ACCOUNT_GROUP | GROUP_TYPE_SECURITY_ENABLED`（`0x80000002`，即 `-2147483646`），因此下面的示例省略该属性时，创建的仍是安全组。需要其他组类型时，应显式指定 `groupType`。参见 [MS-ADTS：Processing Specifics](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/4abb8593-61c9-4da2-83c4-72d19760508d)。

下面的示例在前面创建的 Groups 容器中建立四个组。将内容保存为 `create_groups.ldf`：

```ldif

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
> ldifde -i -f create_groups.ldf -s <server> -t <ldap_port>
```

#### 将成员添加到组

向 AD LDS 组添加成员时，可以在组的 `member` 属性中指定成员对象的 DN。成员可以是同一 AD LDS 实例中的用户、组或其他适用对象。

如果要添加的是 Windows 安全主体，则需要使用其 SID。若该 Windows 用户已经在 AD LDS 中表示为 `userProxy` 或 `foreignSecurityPrincipal` 对象，也可以直接使用对应对象的 DN。这样，组成员属性引用的是 AD LDS 中的目录对象，而不是直接引用 Windows 账户名称。

下面的示例向前面创建的组添加 AD LDS 用户、其他组，以及内置 Administrators 组。将内容保存为 `add_users.ldf`：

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
member: cn=j.madison,cn=users,cn=AddressBook
-

dn: cn=group4,cn=groups,cn=AddressBook
changetype: modify
add: member
member: CN=Administrators,CN=Roles,CN=AddressBook
-
```

创建 LDIF 文件后，运行以下命令：

```
> ldifde -i -f add_users.ldf -s <server> -t <ldap_port>
```

#### 从组中删除成员

从 AD LDS 组中删除成员时，在目标组的 `member` 属性上执行 `delete` 修改，并提供要移除的成员 DN。下面的示例从前面创建的组中删除相应用户和组。将内容保存为 `remove_users.ldf`：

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
member: cn=j.madison,cn=users,cn=AddressBook
-

dn: cn=group4,cn=groups,cn=AddressBook
changetype: modify
delete: member
member: CN=Administrators,CN=Roles,CN=AddressBook
-
```

创建 LDIF 文件后,运行以下命令:

```
> ldifde -i -f remove_users.ldf -s <server> -t <ldap_port>
```

#### 删除对象

使用 `ldifde.exe` 删除目录对象时，在对应条目中指定对象 DN，并将 `changetype` 设置为 `delete`。删除对象需要具备相应权限；如果目标对象仍包含子对象，应先处理这些子对象，再删除父容器。

下面的示例删除前面创建的四个组，最后删除 Groups 容器。将内容保存为 `remove_objs.ldf`：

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
> ldifde -i -f remove_objs.ldf -s <server> -t <ldap_port>
```

#### 删除应用程序分区

删除 AD LDS 应用程序分区时，需要先找到配置分区中用于登记该分区的 cross-reference 对象。该对象位于 `CN=Partitions,CN=Configuration,CN={<instance GUID>}` 下，其 `nCName` 属性保存应用程序分区的 DN。

先查询 `nCName`，找到与待删除分区对应的 cross-reference 对象，再将该对象自身的 DN 写入 LDIF 删除条目。下面的示例删除前面创建的 `CN=AddressBook` 应用程序分区。将内容保存为 `remove_app_part.ldf`：

```
# nCName: CN=AddressBook

dn: CN=45d599d5-9bd4-41be-9604-b8209db3f866,CN=Partitions,CN=Configuration,CN={92B82A0E-CEC4-4720-9035-D0CA9632C20E}
changetype: delete
```

创建 LDIF 文件后,运行以下命令:

```
> ldifde -i -f remove_app_part.ldf -s <server> -t <ldap_port>
```

> **注意**：您也可以使用 *ntdsutil.exe* 删除应用程序分区。

#### 控制对对象和属性的访问

第 16 章介绍的 DACL、ACE、访问掩码和权限继承等概念同样适用于 AD LDS。不过，AD LDS 与 AD DS 的默认权限设置不同：AD LDS 不会像 AD DS 那样为目录提供广泛的默认读取权限。需要读取目录的用户和组，可以通过相应命名上下文的 Readers 角色组获得其授权范围内的读取权限，或由管理员在具体对象和属性上单独委派权限。

管理界面也有所不同。ADUC 中的安全选项卡和“委派控制”向导不能直接用于管理 AD LDS 对象的 ACL。管理员需要使用 LDP 连接到对应实例，并通过其安全描述符编辑功能查看和修改 DACL、SACL。

可以使用 LDP 的安全描述符编辑器查看和修改对象 ACL：

1. 启动 `ldp.exe`。
2. 选择“连接”→“连接”，输入 AD LDS 服务器的完全限定域名（FQDN）和实例 LDAP 端口。
3. 选择“连接”→“绑定”（Ctrl+B），使用当前登录凭据或指定的其他凭据绑定到实例。
4. 选择“视图”→“树”（Ctrl+T），输入或选择要浏览的应用程序分区 DN，加载目录树。
5. 右键单击要管理的对象，选择“高级”→“安全描述符”，打开安全描述符编辑器。
6. 若要查看或修改 DACL，使用 DACL 列表框；若要管理审核规则，还需要在打开安全描述符时选择 SACL。选中相应列表后，可以使用“添加 ACE”“删除 ACE”和“编辑 ACE”按钮修改条目。

图 20-1 展示了一个属性集委派示例：将“MyCorp Personal Information”属性集的 Read Property 权限授予“Property Set Read – MyCorp Personal Information”组，并将继承对象类型限定为用户类。该 ACE 配置在 People OU 上，供该 OU 下符合对象类型和继承范围的用户对象继承。

![Granting Read Property access to a group](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663580.png.webp)

图 20-1. 向组授予读取属性权限

图 20-2 展示了另一个委派示例：将 People OU 中用户对象的多项管理权限授予“People Full Control”组。权限的具体范围由 ACE 的访问掩码、对象类型和继承设置共同决定。

![Granting access to users in an OU](./image/20.%20Active%20Directory%20Lightweight%20Directory%20Services/httpatomoreillycomsourceoreillyimages1663581.webp)

图 20-2. 向 OU 中的用户授予访问权限

### 20.8 本章小结

AD LDS 为应用程序提供独立的 LDAP 目录环境。每个实例维护本地目录数据库。属于同一配置集的实例复制配置和架构命名上下文；应用程序分区则在承载该分区副本的实例之间复制。

本章介绍了 AD LDS 的用途、实例与配置集、命名上下文、架构和管理工具，并通过示例说明如何创建应用程序分区、用户、用户代理和组，以及如何通过 LDAP 操作查询、修改、重命名和删除目录对象。

AD LDS 与 AD DS 使用相似的目录对象和 LDAP 操作方式，但 AD LDS 实例不承担 AD DS 域控制器的职责，不提供域登录、域组策略或全局编录服务。需要独立 LDAP 数据存储和应用程序专用架构时，可以选择 AD LDS；需要域成员身份、集中身份验证和域组策略时，应使用 AD DS。

---

## 第 21 章 Active Directory 联合身份验证服务

Active Directory Federation Services（AD FS）是 Microsoft 的联合身份验证服务。它可以作为身份提供方（Identity Provider，IdP）向受信任的内部或外部应用程序签发安全令牌，使用户能够使用已有身份访问受信任的应用，而不必向每个应用单独提交密码。

AD FS 不会把用户密码转交给信赖方应用（Relying Party，RP）。IdP 先验证用户身份，再根据声明规则生成并签发安全令牌；RP 验证令牌的签发方、签名、受众和有效期，并依据收到的声明决定是否允许访问。

AD FS 仍用于部分本地部署、遗留应用和混合身份环境。对于新的云应用身份验证需求，Microsoft 建议优先评估 Microsoft Entra ID。现有 AD FS 环境是否迁移，需要结合应用使用的协议、信任关系、声明规则和属性存储进行规划；不同应用的配置并不能简单地直接转换。

### 21.1 联合身份验证的基本原理

在普通身份验证中，应用程序通常直接验证用户凭据，或将验证请求交给本组织的身份系统。联合身份验证（Federation）则把身份验证责任与应用程序访问控制分开：

- **身份提供方（Identity Provider，IdP）**：负责验证用户身份，并签发身份令牌。
- **信赖方（Relying Party，RP）**：信任指定 IdP 签发的令牌，并根据令牌中的声明决定是否授权用户访问应用。
- **声明（Claim）**：关于用户或请求上下文的一条信息，例如 UPN、电子邮件地址、组身份、认证方法或部门。
- **安全令牌（Security Token）**：承载一组声明的数据结构，通常由签发方进行数字签名。
- **信任关系（Trust Relationship）**：用于确定可信签发方、目标应用标识、令牌格式、协议端点、签名验证密钥和验证规则的配置。联合信任与 AD DS 域或林信任是不同的机制。

以 SAML 或 WS-Federation 的浏览器联合登录为例，典型流程如下：

1. 用户访问 RP 应用程序。
2. RP 发现用户尚未建立有效会话，将浏览器重定向到配置好的 IdP。
3. IdP 根据认证策略验证用户身份，或复用满足当前策略要求的已有认证会话。认证方式包括 Windows 集成身份验证、证书和表单登录等。
4. IdP 根据用户身份和策略生成声明，并签发经过数字签名的令牌。
5. 浏览器将令牌返回给 RP，常见方式包括 HTTP POST 或重定向。
6. RP 根据预先配置的信任关系验证令牌签名、签发方、受众和有效期，并按协议检查接收端点、请求关联及重放防护等条件。验证通过后，RP 依据声明和本地授权策略决定是否建立应用会话及授予访问权限。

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

需要特别区分 OAuth 2.0 与 OpenID Connect：OAuth 2.0 主要解决授权问题，Access Token 用于访问受保护资源；OIDC 增加了身份认证语义，使用 ID Token 表示用户认证结果。Access Token 的接收方是资源服务器，ID Token 的接收方是发起认证的客户端。采用授权码流程时，浏览器返回客户端的是授权码，客户端再向令牌端点交换令牌，因此不能直接套用前面的 SAML 浏览器令牌传递流程。

AD FS 的协议能力需要按版本和协议配置文件（Profile）分别判断。Windows Server 2012 R2 中的 AD FS 已引入初始 OAuth 2.0 支持；Windows Server 2016 的 AD FS 引入 OpenID Connect 登录支持。Windows Server 2019 又为 OAuth 2.0 Authorization Code Grant 增加 PKCE 支持。AD FS 对 SAML 2.0 的支持也限定于其实现的 IDP Lite、SP Lite 和 eGov1.5 等配置文件，并不等于实现了 SAML 2.0 标准的所有可选配置。OAuth 2.0 同样不能被理解为支持标准中所有授权类型和扩展。部署前应按目标 Windows Server 版本核对应用场景和支持的授权流程。参见 [Microsoft：AD FS Requirements](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/design/ad-fs-requirements)、[AD FS OpenID Connect/OAuth Flows and Application Scenarios](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/overview/ad-fs-openid-connect-oauth-flows-scenarios) 和 [AD FS FAQ](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/overview/ad-fs-faq)。

**补充：联合服务器场行为级别（Farm Behavior Level，FBL）**。从 Windows Server 2016 开始，AD FS 使用 FBL 统一控制整个服务器场可用的功能。受支持的较新版本节点加入旧服务器场后，混合模式仍按原有 FBL 运行，新版本功能须在提升 FBL 后才能使用。FBL 与 AD DS 的域、林功能级别是不同的设置。

| Windows Server 版本 | FBL | AD FS 配置数据库名称 |
| --- | --- | --- |
| 2012 R2 | 1 | `AdfsConfiguration` |
| 2016 | 3 | `AdfsConfigurationV3` |
| 2019 / 2022 | 4 | `AdfsConfigurationV4` |

升级到 2016 或更高版本的服务器场要求 AD 架构版本至少为 85；升级到 2019 或更高版本要求至少为 88。以 WID 部署为例，升级前应备份配置，迁移节点并移除不兼容的旧节点，再使用 `Test-AdfsFarmBehaviorLevelRaise` 检查提升条件，通过后使用 `Invoke-AdfsFarmBehaviorLevelRaise` 提升级别。提升会创建新的配置数据库。使用 `Get-AdfsFarmInformation` 检查 `CurrentFarmBehavior` 和 `FarmNodes`，并核对 WAP 的兼容性。SQL Server 部署应遵循对应的数据库升级流程。

参考：[Microsoft Learn：WID 服务器场升级](https://learn.microsoft.com/windows-server/identity/ad-fs/deployment/upgrading-to-ad-fs-in-windows-server)、[SQL Server 服务器场升级](https://learn.microsoft.com/windows-server/identity/ad-fs/deployment/upgrading-to-ad-fs-in-windows-server-sql)。

#### IdP、RP 与联合身份代理

AD FS 不仅可以作为 IdP 向应用程序签发令牌，也可以作为 RP 接收上游 IdP 的令牌。在多组织联合场景中，AD FS 可以充当身份代理（Identity Broker）：

- 上游 IdP 验证用户身份，并向 AD FS 提供令牌。
- AD FS 根据上游信任关系验证并处理收到的声明。
- AD FS 按声明转换和签发策略处理上游声明，并在满足访问策略时，以自身作为签发方向下游 RP 签发新的令牌。下游 RP 验证的是 AD FS 签发的令牌，而不是直接继承对上游 IdP 的信任。

因此，同一 AD FS 场可以同时配置多个 Claims Provider Trust 和多个 Relying Party Trust。它们分别描述上游身份来源和下游应用目标。

参考：[Microsoft Learn：AD FS Overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/ad-fs-overview)、[AD FS Requirements](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/design/ad-fs-requirements)。

### 21.2 AD FS 组件与部署架构

AD FS 环境由联合服务、配置数据库、证书和信任关系等部分组成。如果需要从外部网络访问联合服务，还会部署 Web Application Proxy（WAP）。

| 组件 | 主要职责 | 说明 |
| --- | --- | --- |
| Federation Service | 接收身份验证请求、处理声明规则并签发令牌 | AD FS 的核心服务 |
| Federation Server Farm | 由多个联合服务器组成的场 | 各节点使用同一联合服务名称及场级令牌证书，配置通过 WID 复制或共享 SQL Server 数据库获得 |
| Configuration Database | 保存 AD FS 场配置、信任关系和声明规则 | 可以使用 Windows Internal Database（WID）或 SQL Server |
| Web Application Proxy（WAP） | 在外围网络发布 AD FS 和受保护的 Web 应用 | 接收外部请求并转发到内部服务 |
| Claims Provider Trust | 描述 AD FS 信任的上游 IdP | 定义上游身份来源及其声明处理方式 |
| Relying Party Trust | 描述 AD FS 要向其签发令牌的应用 | 保存应用标识、端点和声明发布配置 |

#### 配置数据库：WID 与 SQL Server

Windows Internal Database（WID）适用于许多常见的 AD FS 部署，也支持多节点场之间的配置复制。按当前 Microsoft 部署要求，WID 场最多支持 30 台 Federation Server，且 Relying Party Trust 数量不超过 100；超过该规模时应使用 SQL Server。WID 不支持 SAML 2.0 Artifact Resolution，也不支持 Token Replay Detection；需要这些功能时必须使用 SQL Server。

选择数据库时，应结合场规模、可用性要求和所需协议功能进行判断。WID 场由主联合服务器维护可写配置数据库，辅助联合服务器定期从主服务器拉取配置并保存本地副本。主服务器不可用时，辅助服务器仍可依据已有配置处理认证请求，但配置变更需要恢复主服务器或将辅助服务器提升为主服务器。SQL Server 场的节点访问共享配置数据库，数据库可用性由独立的数据库高可用方案保障。无论选择哪种配置数据库，AD FS 服务层都可以通过多节点场和负载均衡实现服务冗余。参见 [Microsoft：Plan Your AD FS Deployment Topology](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/design/plan-your-ad-fs-deployment-topology)。

#### Web Application Proxy

需要从外部网络访问 AD FS 或发布内部 Web 应用时，通常会部署 Web Application Proxy（WAP）。WAP 是位于外围网络的反向代理，也是 AD FS 的外部访问代理。它有两类相关但不同的工作方式：

- **代理 AD FS 请求**：WAP 接收外部客户端发往 Federation Service 的认证请求，并通过 HTTPS 转发到内部 AD FS。注册 WAP 时建立代理信任，AD FS 通过代理信任证书识别代理；该信任不同于应用的 Relying Party Trust。这样可以隔离 Federation Service 端点和令牌签名等密钥，避免将 Federation Server 直接暴露到 Internet。
- **发布内部 Web 应用**：WAP 可以为应用配置 AD FS 预身份验证（Preauthentication），也可以配置直通（Pass-through）发布。预身份验证模式下，WAP 与 AD FS 协作完成访问入口的身份验证和策略检查；后端应用仍须按其认证集成方式及授权策略处理请求。直通模式下，WAP 不执行 AD FS 预身份验证，而是将请求代理到应用，由应用自身处理身份验证。

WAP 本身不签发 AD FS 身份令牌。用户身份验证、声明处理和令牌签发由 Federation Service 完成；应用发布时，WAP 则把通过代理策略的请求转发给目标应用。没有外部访问需求的内部部署不一定需要 WAP。

早期 AD FS 版本使用 Federation Server Proxy。Windows Server 2012 R2 起，WAP 作为 Remote Access 角色服务取代了旧式 Federation Server Proxy，因此阅读旧版资料时需要区分这两个名称。

典型部署包含三个区域：

- **内部网络**：部署 AD FS Federation Server、配置数据库、AD DS、DNS 和受保护的应用程序。
- **外围网络**：部署一个或多个 WAP 服务器。
- **外部客户端**：通过 HTTPS 访问公开的 Federation Service 名称或 WAP 发布的应用入口。

在典型的内外网分离部署中，内部客户端将联合服务名称解析到内部 AD FS 服务或其负载均衡地址，外部客户端则将同一名称解析到 WAP 或其负载均衡地址。WAP 自身需要能够将联合服务名称解析到内部 AD FS，并验证其 HTTPS 服务证书。联合服务名称应与服务证书及客户端访问的名称一致。

参见 [Microsoft：Web Application Proxy in Windows Server](https://learn.microsoft.com/en-us/windows-server/remote/remote-access/web-application-proxy/web-app-proxy-windows-server)。

### 21.3 部署 AD FS 与证书规划

部署 AD FS 前，应先明确应用的身份验证需求，以及现有身份平台是否能够满足这些需求。对于新的云应用，可以先评估 Microsoft Entra ID；如果应用依赖本地 AD FS、特定联合协议或现有本地集成，再规划 AD FS 场的部署或迁移。

#### 部署前提

开始安装前，需要准备以下项目：

- **Federation Service Name**：例如 fs.corp.example。该名称应在 DNS 中正确解析，并与 TLS 证书中的名称匹配。
- **TLS/SSL 证书**：由客户端信任的 CA 签发，证书应包含 Federation Service Name，具备服务器身份验证 EKU，并在各节点安装对应私钥。
- **AD DS 环境**：所有 Federation Server 都必须加入同一个 AD DS 域。AD FS 需要可访问可写域控制器；RODC 可以参与用户身份验证，但 LDAP 声明处理仍需要连接可写 DC。若用户分布在多个域或林中，还必须规划相应的信任关系。
- **服务账户**：现代部署可以使用组托管服务账户（gMSA），也可以根据设计使用受控的域服务账户。服务账户必须在包含待认证用户的域中具有适当信任和读取权限；若使用 Kerberos Windows 集成身份验证，还要确保 服务账户上已注册 `HOST/fs.corp.example` SPN，且不存在重复注册。
- **配置数据库**：根据场规模、可用性要求和协议功能选择 WID 或 SQL Server；WID 的节点数量、RP Trust 数量及功能限制见上一节。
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

在此命令中，`CertificateThumbprint` 指定 Federation Service 使用的 SSL 证书；默认情况下，同一证书也会用作 Service Communications 证书。AD FS 会自动生成独立的自签名 Token-Signing 和 Token-Decrypting 证书，并默认启用自动轮换。如果使用普通域服务账户，则通过 `ServiceAccountCredential` 参数提供凭据。创建场之前，应确认 gMSA 已正确配置、目标服务器有权检索其密码，并且 SSL 证书已安装在本地计算机证书存储中。

创建完成后，可以通过 Federation Metadata 验证服务是否正常发布元数据：

~~~powershell
PS C:\> Invoke-WebRequest "https://fs.corp.example/FederationMetadata/2007-06/FederationMetadata.xml"
~~~

元数据包含 Federation Service 的标识、端点和公开证书信息，可供支持元数据导入的 RP 或其他 IdP 建立信任。成功读取元数据只能验证该 HTTPS 端点及其发布功能；还应通过实际 RP 登录验证身份认证、声明规则和令牌验证。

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

WAP 通过 Federation Service Name 定位内部 AD FS，并使用配置时提供的授权凭据注册代理信任。代理信任使用独立的客户端证书，不等同于对外提供 HTTPS 服务的 TLS 证书。内部客户端和 WAP 应将服务名称解析到内部场入口，外部客户端则解析到 WAP 入口。客户端到 WAP、WAP 到 AD FS 均需允许 TCP 443；中间设备不得终止 WAP 与 AD FS 之间用于代理认证的 TLS 会话。通常建议在 AD FS 场节点和 WAP 节点上部署同一张 SSL 证书；当 WAP 代理 Windows Integrated Authentication 端点，或 AD FS 默认启用 Extended Protection 时，WAP 与 Federation Server 必须使用相同的证书密钥。部署后，应检查 WAP 到 AD FS 的连通性、证书、名称解析和代理信任状态。

#### AD FS 中的证书角色

AD FS 使用多个证书角色，分别承担 HTTPS 通信、Federation Server 之间的 WCF 消息安全、令牌签名和令牌解密；RP 还可以提供自己的公钥证书，让 AD FS 加密发给 RP 的令牌。证书角色可能复用同一张证书，但它们的职责和更新方式不能混为一谈。

- **SSL/TLS Certificate**：保护客户端、WAP 与 Federation Service 之间的 HTTPS 通信。生产环境应使用客户端可公开信任的 X.509 证书，证书的 SAN（或适用情况下的 Subject）必须匹配 Federation Service Name。在 Windows Server 2016 及后续版本中，若通过 443 端口提供用户证书认证，还需规划 `certauth.fs.corp.example` SAN；启用设备注册时，应为使用的 UPN 后缀规划 `enterpriseregistration` 名称。建议在所有 Federation Server 节点和 WAP 节点上使用同一张 SSL 证书；在 WAP 代理 Windows Integrated Authentication 端点或启用 Extended Protection 时，必须使用相同的证书密钥。
- **Service Communications Certificate**：用于 Federation Server 之间的 WCF 消息安全。默认情况下，AD FS 使用 SSL 证书承担这一角色，但管理员也可以单独配置另一张证书。若 SSL 证书同时用作 Service Communications 证书，续订 SSL 证书后还必须更新 Service Communications 证书绑定；该绑定不会自动随 SSL 证书续订而更新。现代 AD FS 的 HTTPS 绑定与管理控制台中的 Service Communications 证书配置是两个不同的配置项；更新后者不能代替更新 HTTPS 绑定。
- **Token-Signing Certificate**：AD FS 使用私钥对签发的令牌进行签名，RP 使用对应公钥验证签名和令牌完整性。默认使用 AD FS 自动生成的自签名证书，并自动轮换；如果改用外部 CA 颁发的证书，则不会自动续订或轮换，需要管理员安排证书替换并确保合作方取得新公钥。
- **Token-Decrypting Certificate**：AD FS 使用私钥解密发给 AD FS 的入站加密令牌，例如上游 Claims Provider 签发并加密给 AD FS 的令牌。默认使用 AD FS 自动生成的自签名证书并自动轮换；使用外部 CA 证书时，需要管理员手动维护和轮换。
- **Relying Party Token-Encryption Certificate**：这不是 AD FS 自己持有的入站解密证书，而是 RP 提供给 AD FS 的公钥证书。若 RP 要求加密发给它的令牌，AD FS 使用该公钥加密，只有 RP 持有对应私钥才能解密。

![AD FS 证书的主要用途](./image/diagrams/adfs-certificate-roles.svg)

*补充示意图：SSL/TLS 证书保护 HTTPS 通道；Token-Signing 证书签名令牌；Token-Decrypting 证书用于解密发给 AD FS 的入站令牌。Service Communications 是独立证书角色，但默认复用 SSL 证书；RP 的令牌加密证书由 RP 提供。*

默认情况下，AD FS 自动生成并轮换 Token-Signing 和 Token-Decrypting 自签名证书。所有合作方都必须在旧证书停用前获得新签名证书的公钥；Federation Metadata 可以同时发布主、次签名证书；AD FS 使用主签名证书签发令牌，合作方仍需按照各自的元数据刷新机制及时更新信任。若管理员改用外部 CA 证书，则续订和轮换由管理员负责。生产环境的 SSL 证书则应由客户端可公开信任的 CA 签发，并与 Federation Service Name 匹配。

签名不等于加密。签名用于完整性和来源验证；如果 RP 要求令牌内容保密，应配置 RP 的 Token-Encryption Certificate。TLS 保护网络传输，令牌加密则保护令牌内容，两者解决的问题不同。证书私钥是 Federation Service 的关键材料，应纳入受控备份和恢复计划。

补充参考：[现代 AD FS 部署要求](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/overview/ad-fs-requirements)、[TLS 证书管理](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/manage-ssl-certificates-ad-fs-wap)、[外部网络登录故障排查](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/troubleshooting/ad-fs-tshoot-extranet)。

参考：[Microsoft Learn：Install-AdfsFarm](https://learn.microsoft.com/en-us/powershell/module/adfs/install-adfsfarm)、[Install-WebApplicationProxy](https://learn.microsoft.com/en-us/powershell/module/webapplicationproxy/install-webapplicationproxy)、[AD FS Requirements](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/design/ad-fs-requirements)、[Obtain and Configure Token-Signing and Token-Decrypting Certificates](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/configure-ts-td-certs-ad-fs)。

### 21.4 信任关系

AD FS 通过信任关系连接身份提供方和应用程序。配置时，需要明确两端的身份标识、通信端点、令牌格式以及证书信息。AD FS 中主要有两种信任关系：Claims Provider Trust 和 Relying Party Trust。前者定义本地联合服务接受谁签发的声明，后者定义本地联合服务向谁签发令牌。信任对象保存在 AD FS 配置数据库中，与 AD DS 的域或林信任属于不同机制；建立联合身份信任不会建立 Kerberos 跨域信任。

#### Claims Provider Trust

Claims Provider Trust（CPT，声明提供方信任）用于定义 AD FS 信任的上游身份提供方。用户通过该 IdP 完成身份验证后，IdP 会向 AD FS 提供令牌及其中的声明。AD FS 接收令牌后，验证签名、签发者、目标受众及有效期等协议条件，根据 Acceptance Transform Rules（接受转换规则）处理这些声明，再将处理结果交给后续声明管道。

配置 CPT 时，需要提供上游 IdP 的 Entity ID（或 Issuer）、上游身份提供方的登录或令牌服务端点、协议绑定方式，以及用于验证令牌的签名证书。若通过 Federation Metadata 导入信任，还需要了解元数据的更新方式和证书轮换安排。

默认的 Active Directory 声明提供方信任代表本地 AD DS 身份来源，不要求另建一个外部 SAML 身份提供方。外部联合场景中，上游服务签发的令牌以本地 AD FS 为目标，本地 AD FS 处理声明后再为下游信赖方签发新的令牌。

#### Relying Party Trust

Relying Party Trust（RPT，信赖方信任）用于定义 AD FS 要向其签发令牌的应用程序。AD FS 根据 RPT 中配置的应用标识、端点和协议生成令牌；应用程序收到令牌后，再验证令牌并处理用户访问。

配置 RPT 时，需要设置以下信息：

- **Identifier / Audience**：Identifier 是信赖方的配置标识，Audience 表示令牌的预期接收者。应用必须按协议验证受众；AD FS 查找信赖方时还支持 URI 前缀匹配。标识符不等同于实际接收令牌的 URL。
- **Reply URL / Assertion Consumer Service（ACS）**：应用接收令牌的地址。
- **协议**：本节讨论 SAML 2.0 和 WS-Federation 的声明感知信赖方；较新版本的 OAuth 2.0 / OpenID Connect 应用还涉及独立的应用注册及应用组配置。
- **签名证书**：AD FS 使用自身令牌签名私钥签发令牌，应用使用对应公钥验证签名。RPT 中配置的信赖方请求签名证书则用于验证该信赖方发出的已签名请求，两者方向不同。
- **令牌加密证书**：应用要求加密令牌时，AD FS 使用 RP 提供的 Token-Encryption Certificate 加密令牌。
- **声明规则与访问控制**：签发授权规则（或适用版本的访问控制策略）决定是否允许签发令牌，签发转换规则决定输出哪些声明。应用仍负责自身资源的访问授权。

**补充：** TLS 证书保护传输连接，令牌签名保护令牌完整性和来源，令牌加密保护令牌内容。签名有效并不意味着所有声明都应被接受；接受转换规则应限制外部身份来源可以提供的声明类型和值。

#### 使用 Federation Metadata

如果对端提供 Federation Metadata XML，可以通过导入元数据建立信任。元数据通常包含 Entity ID、协议端点、绑定方式和签名证书等信息，能够减少手动配置时的输入错误。

元数据中的端点和证书也会随服务配置发生变化，因此信任建立后仍需按对端的更新机制维护。导入前应通过可信渠道确认元数据来源、实体标识和证书。在线元数据监视与自动更新取决于信任配置；从静态 XML 文件导入并不意味着后续自动同步。特别是 Token-Signing Certificate 轮换时，RP 必须获得新的签名公钥，才能继续验证 AD FS 签发的令牌。

**补充：官方参考**

- [Understanding Key AD FS Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/understanding-key-ad-fs-concepts)
- [How URIs Are Used in AD FS](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/how-uris-are-used-in-ad-fs)
- [The Role of Claim Rules](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/the-role-of-claim-rules)


### 21.5 Claims Rules 与声明处理管道

声明（Claim）是描述用户或请求的一项信息。例如，用户的 UPN、电子邮件地址、组身份、身份验证方法或业务角色，都可以表示为声明。

AD FS 不会自动将 AD DS 中的所有用户属性都放入令牌，而是根据信任关系中配置的声明规则，选择输入声明，并将其转换为应用程序需要的输出声明。

这里的声明与第 2 卷 Kerberos PAC 中的 `PAC_CLIENT_CLAIMS_INFO`、`PAC_DEVICE_CLAIMS_INFO` 所表达的授权属性在概念上相关，但传输格式和处理边界不同。AD DS 的动态访问控制使用 KDC 和 Kerberos PAC 向资源服务传递用户、设备授权信息；AD FS 则通过自己的声明管道为信赖方（RP）生成 SAML 或 WS-Federation 等协议令牌。林信任边界上的 Claims Transformation 是 KDC 处理跨林授权数据时的声明转换，不等同于本章 AD FS 的 Acceptance Transform Rules 和 Issuance Transform Rules。两种机制不应作为同一套规则或同一个令牌处理阶段描述。

跨林信任中的 SID Filtering 与 Claims Transformation 也应分别理解：前者依据 SID 类别及信任边界验证传入 PAC 中的 SID，后者依据声明转换策略处理传入声明。声明类型定义具有林范围，外部声明与本林声明名称相同并不意味着两者具有相同的可信语义。两种处理均属于授权数据的信任边界控制，不能代替资源服务器最终的访问检查。参见 [MS-PAC §4.1.2.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280) 和 [MS-AZOD §2.1.4.3.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/4b999a6f-1bbd-4ba2-9d13-588d21ca2f3c)。

#### Claims Pipeline

声明处理管道（Claims Pipeline）描述声明从身份来源进入 AD FS，经过规则处理，最终被写入发往应用程序的令牌的过程。主要分为三个阶段：

1. **Acceptance Transform Rules（接受转换规则）**：配置在 Claims Provider Trust 上，用于处理上游 IdP 传入的声明，包括接受、筛选和转换声明。
2. **Issuance Authorization Rules（签发授权规则）**：配置在 Relying Party Trust 上，用于判断当前用户是否可以获得该应用的令牌。规则处理结果包括 Permit 和 Deny。至少存在一个 Permit 且不存在 Deny 时才通过该规则集的授权判断；没有 Permit 或存在 Deny 时拒绝。Windows Server 2016 及后续版本还支持通过访问控制策略配置签发授权。
3. **Issuance Transform Rules（签发转换规则）**：同样配置在 Relying Party Trust 上，用于确定发给应用的令牌包含哪些声明，以及这些声明的类型和值。

![AD FS 声明处理管道](./image/diagrams/adfs-claims-pipeline.svg)

*补充示意图：接受上游声明、判断是否允许签发令牌、转换最终输出声明，是三个不同阶段。接受转换阶段的输出会分别作为签发授权规则和签发转换规则的输入；授权阶段负责决定是否允许签发，并不是把声明集重新转换后再传给下一阶段。*

本地 AD DS 身份验证产生的初始声明由默认 Active Directory 声明提供方信任处理；外部身份验证产生的初始声明则来自上游 IdP 的令牌，由对应的外部声明提供方信任处理。两种身份来源均有接受转换规则。参见 [AD FS 复合身份验证与 AD DS 声明](https://learn.microsoft.com/windows-server/identity/ad-fs/operations/ad-fs-compound-authentication-and-ad-ds-claims)。两种情况下，签发授权规则和签发转换规则仍按 RP Trust 的配置执行。

#### Claim Rule 的组成

Claim Rule Language 是 AD FS 中定义声明处理逻辑的语言。一条规则通常包含条件（Condition）和签发语句（Issuance Statement），二者由箭头运算符连接。

例如，下面的规则将传入的 UPN 声明原样传递到输出声明集中：

~~~text
c:[Type == "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/upn"]
 => issue(claim = c);
~~~

其中：

- 条件部分检查输入声明的 Type 是否与指定的 UPN Claim URI 匹配。
- 条件满足时，`issue` 语句会把该声明加入当前规则集的输入声明集和输出声明集。
- 该输出声明既可以参与后续规则处理，也会保留在当前规则集的输出结果中，供声明管道后续阶段使用。

Claim Rule Language 还提供 `add` 语句。`add` 只把新声明加入当前规则集的输入声明集，供同一规则集中的后续规则使用；它不会把该声明放入输出声明集，因此不会仅凭 `add` 将辅助声明发布到最终令牌。相反，`issue` 同时写入输入和输出声明集。需要构造中间角色、标记或临时条件时，通常使用 `add`；需要向后续阶段或 RP 发布声明时，使用 `issue`。同一规则集内的规则按顺序执行，后续规则可以读取此前通过 `add` 或 `issue` 加入输入集的声明。参见 [Microsoft：The Role of the Claims Engine](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/the-role-of-the-claims-engine) 和 [The Role of the Claim Rule Language](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/the-role-of-the-claim-rule-language)。

AD FS 提供多种规则模板，例如传递或筛选输入声明、发送 LDAP 属性、发送组成员身份、转换输入声明，以及基于输入声明允许或拒绝用户访问。规则集中的规则按管理界面显示的顺序从上到下执行，每条规则在该轮处理过程中执行一次，但其签发语句可以针对多组匹配声明分别执行；后续规则可以使用前面规则添加到输入声明集中的结果。因此，规则顺序会影响最终结果。每个规则集开始时，输出声明集为空；输入声明不会自动成为输出声明。转换产生新声明也不会删除原输入声明，已经加入输出集的声明不会因后续规则不匹配而撤回。应优先使用规则模板表达常见业务逻辑；只有模板无法满足要求时，才编写自定义 Claim Rule Language。

#### 授权规则与声明转换的区别

授权规则决定用户是否可以获得某个 RP 的令牌；签发转换规则决定令牌中包含哪些声明。这两个问题不能混为一谈。

例如，允许某个用户获得应用令牌，并不意味着可以将该用户的所有 AD DS 属性都放入令牌。反过来，即使规则能够生成某个 Role Claim，也不代表该用户一定通过了 RP 的访问授权判断。

生产环境不应默认使用“Permit All Users”作为所有应用的授权策略。应根据业务要求限制可获得令牌的用户或组，并仅发布应用需要的最少声明。

#### 外部属性存储

AD FS 可以从配置的属性存储中读取额外数据，并将其映射为声明。常见来源包括 AD DS、LDAP、SQL Server 和自定义属性存储。

外部属性存储扩大了声明处理的能力，也增加了安全和可用性依赖。配置前应明确：

- AD FS 服务账户具有什么读取权限；
- 哪些属性可以进入最终令牌；
- 外部存储不可用或查询无结果时的处理方式：区分查询失败与属性缺失，检查规则执行错误及必要声明是否存在，不能将查询异常视为授权成功；
- 查询是否可能泄露密码、密钥或其他敏感数据；
- 外部存储的响应时间是否会影响登录流程。

参考：[Microsoft Learn：Configure Claim Rules](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/configure_claim_rules)、[The Role of the Claims Pipeline](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/the-role-of-the-claims-pipeline)、[The Role of Claim Rules](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/the-role-of-claim-rules)。

### 21.6 自定义登录页面与属性存储

#### 登录页面定制

AD FS 允许管理员自定义登录页面的主题，包括组织标识、说明文字和页面布局，使登录界面与组织的视觉风格保持一致。

**历史背景：** AD FS 2.0 的被动联合登录页面由 IIS 承载，可以通过 ASP.NET 页面进行定制。Windows Server 2012 R2 中的 AD FS 不再依赖 IIS 承载联合服务，页面定制改用 AD FS 提供的 Web Theme 机制。不同版本支持的定制选项有所区别。

在支持 Web Theme 的版本中，应使用 AD FS 提供的 PowerShell 命令管理主题，例如 `New-AdfsWebTheme`、`Set-AdfsWebTheme` 和 `Set-AdfsWebConfig`，分别用于创建主题、修改主题及设置全局 Web 配置。主题属于联合服务配置，而不是单台服务器上的独立网页。不应直接修改产品安装目录中的文件；这类修改可能在更新或修复时被覆盖。

登录页面主题用于呈现身份验证界面，不负责决定身份验证方法、信任关系或令牌签发策略。自定义脚本仍会在用户浏览器中执行，因此应将主题资源纳入代码审查，避免向未经授权的外部站点传输登录信息。

#### 属性存储

属性存储为声明规则提供查询数据的接口。AD DS 是内置属性来源之一，AD FS 还支持 LDAP、SQL Server 和自定义属性存储。例如，AD FS 可以根据已验证的用户标识查询业务数据库中的部门或业务角色，再将查询结果转换为声明。

**补充：** 属性存储查询发生在声明规则处理过程中。规则指定属性存储、查询及参数，并将返回值映射为指定类型的声明。属性存储不独立签发令牌，也不负责验证用户身份。查询得到的属性是否进入最终令牌，取决于相应规则集的输出及后续签发策略。

自定义属性存储需要实现 AD FS 支持的 .NET 属性存储接口，并将组件部署到需要执行规则的联合服务器上。代码在联合服务进程的安全上下文中运行；访问外部数据源时使用的身份则取决于连接配置和实现，例如 Windows 集成身份验证或独立的数据库凭据。实现时需要处理连接配置、参数化查询、超时和异常等事项。

属性存储是联合服务的信任边界之一。用于授权的角色或组属性应来自受控的数据源，并通过稳定且唯一的用户标识建立映射。服务账户或连接账户只应获得所需的读取权限。查询失败与查询无结果应分别处理，不能将外部数据源故障视为授权成功。

**补充：官方参考**

- [AD FS 用户登录页面定制](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/ad-fs-user-sign-in-customization)
- [The Role of Attribute Stores](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/technical-reference/the-role-of-attribute-stores)


### 21.7 AD FS 故障排除

排查 AD FS 故障时，先根据用户遇到的现象确定问题发生在哪个环节：浏览器能否访问 Federation Service，用户能否完成身份验证，上游信任是否正常处理令牌，AD FS 是否向 RP 签发令牌，以及 RP 能否验证收到的令牌。沿着这条流程逐步检查，比同时修改多个组件更容易定位问题。

#### 检查 Federation Service 和证书

首先确认故障发生在内部访问、外部代理访问还是两者共有的联合服务路径。检查 DNS 解析、负载均衡、TCP 443 连通性及服务状态，再查看 AD FS 服务配置及当前使用的证书。以下命令在具有相应权限的联合服务器上执行；SSL 绑定查询适用于 Windows Server 2012 R2 及后续版本。以下 PowerShell 命令可以分别显示服务属性、SSL 证书、令牌签名证书和令牌解密证书：

~~~powershell
PS C:\> Get-AdfsProperties

PS C:\> Get-AdfsSslCertificate

PS C:\> Get-AdfsCertificate -CertificateType Token-Signing

PS C:\> Get-AdfsCertificate -CertificateType Token-Decrypting
~~~

检查证书时应分别核对 HTTPS 绑定、令牌签名及解密证书的用途、有效期和私钥可用性。签名证书轮换后，还应核对 RP 是否已取得新公钥；上游令牌加密失败则需核对上游使用的 AD FS 加密公钥。证书轮换与 TLS 绑定更新是不同操作。

检查 Relying Party Trust 时，可以列出应用标识和协议配置：

~~~powershell
PS C:\> Get-AdfsRelyingPartyTrust |
    Select-Object Name,Identifier,ProtocolProfile
~~~

检查 Web Application Proxy 时，在 WAP 服务器上查看代理配置：

~~~powershell
PS C:\> Get-WebApplicationProxyConfiguration
~~~

#### 检查事件日志与 Correlation ID

AD FS 的运行事件记录在事件查看器的“应用程序和服务日志 → AD FS → Admin”中。可以使用以下 PowerShell 命令查看最近的事件：

~~~powershell
PS C:\> Get-WinEvent -LogName "AD FS/Admin" -MaxEvents 30
~~~

浏览器显示 AD FS 登录错误时，错误页面可能提供 Activity ID（活动 ID）、时间和其他诊断信息。应记录这些信息，在对应联合服务器的 Admin 日志中查找相同活动 ID 的事件；负载均衡环境中需要检查实际处理请求的节点。应用程序自身的 Correlation ID 不一定与 AD FS Activity ID 相同。事件 364 常见于被动联合请求处理失败，应结合事件中的异常信息定位原因，而不是仅凭事件编号判断。

需要更详细信息时，可以在受控排查窗口中临时启用相关诊断日志。诊断日志可能包含用户标识、请求上下文和声明信息，收集后应限制访问并及时清理。

#### 检查浏览器与网络请求

浏览器开发者工具中的 Network 面板可以查看登录过程中的 HTTP 请求和响应。排查时可以重点观察：

- 登录过程中发生了哪些 HTTP 302 重定向；
- 请求是否到达正确的 Federation Service；
- SAML Response 或其他令牌是否成功返回；
- 令牌返回后 RP 是否显示错误；具体拒绝原因需要结合 RP 日志及令牌验证配置判断，浏览器网络记录本身通常不能证明签名或受众验证失败；
- 是否出现 TLS 证书验证、DNS 或网络连接错误。

SAML Response 和其他安全令牌可能包含个人信息，也可能是可重放的 Bearer Token。不要把完整令牌直接贴到公开论坛、工单或普通日志中。若必须在授权测试环境中检查令牌，应先脱敏，并在完成分析后安全处理原始数据。

#### 常见故障分类

| 故障类别 | 重点检查 |
| --- | --- |
| TLS 连接失败 | 证书有效期、SAN、证书链、客户端信任和 HTTPS 绑定 |
| Federation Service 无法访问 | DNS、服务名称、网络端口、负载均衡和服务状态 |
| WAP 无法连接 AD FS | 代理信任证书、联合服务 TLS 证书信任、内部 DNS 和 HTTPS 连通性；SPN 仅在涉及相应 Kerberos 身份验证时检查 |
| 上游令牌不被接受 | Claims Provider Trust、Issuer、签名证书、协议端点和 Acceptance Transform Rules |
| 用户无法获得 RP 令牌 | Relying Party Identifier、授权规则、用户组声明和请求上下文 |
| RP 拒绝令牌 | Issuer、Audience、Recipient（适用时）、签名公钥、令牌有效期、时钟同步、协议绑定和声明格式 |
| 用户属性或角色缺失 | LDAP 属性映射、外部属性存储、Claim Rule 顺序和 Issuance Transform Rules |

完成上述检查后，根据失败阶段回到相应组件核对配置。例如，TLS 错误应检查证书和 HTTPS 绑定；上游令牌验证失败应检查 Claims Provider Trust；RP 拒绝令牌则应核对应用标识、端点和令牌验证配置。

**补充：** 排查声明缺失时，应分别检查接受转换规则的输出、签发授权结果和签发转换规则的输出。成功签发令牌不代表应用已经完成授权。修改配置前记录当前状态，每次只改变一个相关条件，并使用相同测试账户和应用复测。

参考：[AD FS troubleshooting](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/troubleshooting/ad-fs-tshoot)、[AD FS logging and auditing](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/troubleshooting/ad-fs-tshoot-logging)。


### 21.8 本章小结

AD FS 通过联合身份验证，让用户使用已有身份访问其他组织或应用程序。IdP 负责身份验证并签发令牌；在联合代理场景中，AD FS 也可以接受上游 IdP 的令牌，验证并转换声明，再向下游 RP 签发自己的令牌。RP 验证令牌的签发者、签名、受众及有效期等条件，并依据应用自身的授权策略处理资源访问。Claims Provider Trust 和 Relying Party Trust 分别描述上游身份来源和下游应用目标。

本章介绍了联合身份验证的基本流程、SAML 和 WS-Federation 等协议、AD FS 的部署组件、WID 与 SQL Server 配置数据库、Web Application Proxy、信任关系，以及声明处理管道和规则语言。

AD FS 的信任关系定义令牌交换边界，接受转换规则控制输入声明，签发授权决定是否允许签发，签发转换规则确定输出声明。TLS、令牌签名和令牌加密分别承担传输保护、来源与完整性验证以及内容保密的职责。

AD LDS 提供独立于 AD DS 域的 LDAP 目录服务；AD FS 提供联合身份服务。AD DS 的域信任、Kerberos PAC 和资源访问检查与 AD FS 的联合信任、协议令牌和应用授权属于不同机制。理解这些边界，有助于在部署和故障排查时准确识别负责处理请求的组件。对于新的云应用，Microsoft 建议评估 Microsoft Entra ID；现有 AD FS 环境则应根据应用协议、信任关系和声明规则规划后续维护或迁移。

参考：[Microsoft Learn：AD FS Overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/ad-fs-overview)、[AD FS application migration to Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/migrate-ad-fs-application-howto)。

---
