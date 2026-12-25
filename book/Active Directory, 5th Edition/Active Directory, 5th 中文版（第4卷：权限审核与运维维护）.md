---
summary: 《Active Directory》第4卷围绕目录安全与运维展开，涵盖权限和审核、动态访问控制、Schema 扩展、备份与恢复、目录维护，以及 Active Directory 版本和功能级别升级。
---

## 第 16 章 Active Directory 安全：权限与审核

在 Active Directory 中配置权限，与为文件系统对象设置权限有相似之处。普通用户通常可以读取其他用户的电话号码，但目录中的敏感信息需要受到访问权限的限制。除了读取权限，还需要考虑创建、修改和删除等操作。管理员应避免因委派范围过大或权限配置不当，使员工能够批量删除组织单位中的用户对象。

Active Directory 权限管理并不一定复杂。只要遵循有关继承和复杂度的基本原则，就可以设计出易于维护的权限方案。Microsoft 提供的图形用户界面（GUI）适合执行简单任务，但处理复杂权限时可能显得繁琐。Active Directory 服务接口（Active Directory Service Interfaces，ADSI）也支持权限管理，因此可以编写脚本来检查问题并调整访问权限。此外，Windows PowerShell 和 `DSACLS` 实用工具也允许管理员通过命令行管理权限。

不过，权限只是安全管理的一部分。如果允许某个用户修改特定 OU 分支中所有用户的详细信息，还可以配置审核条目，监视该分支内对象和属性的创建、删除及修改。目录服务审核可以记录符合审核策略及审核条件的目录变更。系统会将审核事件写入日志，管理员可以定期检查这些记录，也可以使用脚本或第三方工具，在发生异常更改时及时收到警报。

Windows Server 2012 引入了动态访问控制（Dynamic Access Control，DAC），Active Directory 为其提供声明及中央访问策略等支持。要让林支持基于声明的资源授权、复合身份和中央访问策略等功能，Active Directory 管理员需要与 IT 组织中的其他团队以及业务部门密切协作。

### 16.1 权限基础

图 16-1 展示了 AD 对象的基本安全结构。每个目录对象通过 `nTSecurityDescriptor` 属性关联一个安全描述符（Security Descriptor，SD）。安全描述符包含所有者 SID、主要组 SID、控制标志，以及自主访问控制列表（DACL）和系统访问控制列表（SACL）等信息。控制标志可以表示 ACL 是否存在、是否受到继承保护等状态。

![Active Directory security architecture](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663503.webp)

图 16-1. Active Directory 安全架构

DACL（Discretionary Access Control List）描述对目录对象及其相关操作的允许和拒绝规则。SACL（System Access Control List）可包含用于记录成功或失败访问的审核 ACE；实际是否产生审核事件还取决于审核策略。两类 ACL 都由 ACE（Access Control Entry，访问控制项）组成，但各自支持的 ACE 类型及用途并不相同。

访问权限（Access Right）与特权（Privilege）属于不同的授权机制。访问权限通过访问掩码表达，并依据对象安全描述符和调用者的安全上下文进行检查；特权则由 Windows 安全策略分配，并在访问令牌中体现其存在及启用状态。例如，读取对象 DACL 所需的 READ_CONTROL 是访问权限，而访问 SACL 所涉及的 SeSecurityPrivilege 是特权。特权是否参与某项操作取决于该操作的授权规则。参见 [Microsoft Learn：Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges) 和 [Access Rights and Access Masks](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-rights-and-access-masks)。

Windows 自主访问检查对 NULL DACL 和空 DACL（Empty DACL）采用不同的处理方式。缺失或为 NULL 的 DACL 不限制自主访问；空 DACL 存在但没有 ACE，因此通过 DACL 授予的访问权为空。所有者隐含权利、特权及其他独立授权规则仍按各自的机制处理。AD DS 对安全描述符的修改和目录操作另有相应的授权约束。

在域 Kerberos 登录中，经验证的 PAC 提供用户和组等授权数据，但 PAC 本身不是访问令牌。Windows 会根据 PAC、账户信息和本机安全策略建立可用于访问检查的安全上下文；目录对象的访问检查再结合该安全上下文、请求的访问掩码，以及对象 DACL 中适用的 ACE 进行判断。PAC 的结构、签名与跨域处理参见《Active Directory》第 2 卷第 10 章。跨林访问还涉及信任边界上的 SID Filtering 和 Claims Transformation；这些机制决定哪些外部授权数据可以进入资源域的安全上下文，而目录对象 DACL 仍负责判断请求的访问权。AD FS 信赖方令牌的声明处理属于独立机制，参见第 5 卷第 21 章。

本章以 AD DS 的目录对象访问控制为重点，介绍属性读取与写入、子对象创建、对象特定 GUID、验证写入和扩展权限。访问令牌的类型、组 SID 与安全属性、安全描述符及 SRM 访问检查，参见《Windows Security Internals》第 2 卷第 4—7 章；交互式登录创建令牌的路径与 Kerberos PAC 进入 Windows 安全上下文的过程，分别参见该书第 3 卷第 12 章和第 14 章“从 Kerberos 凭据到 Windows 安全上下文”。

AD 支持对象特定 ACE（Object-specific ACE），因此可以将权限或审核条件限定到特定属性、属性集、子对象类型或者特定目录操作。本节先介绍 DACL 中常见的权限 ACE，后文再讨论审核机制。


#### 访问控制项（ACE）

下面以 DACL 中的对象特定 ACE 为例，介绍其主要字段：

- **受托主体（Trustee）**

ACE 中的受托主体（Trustee）使用 SID 表示，可以是用户、组或其他适用的安全主体，例如 *COHOVINES\Domain Admins* 对应的 SID。访问检查依据安全上下文中的 SID 进行匹配，而不是直接比较账户显示名称。

- **ACE 类型（ACE Type）**

  指定该 ACE 是授予访问权限，还是拒绝访问权限。

- **对象类型（Object Type）**

`ObjectType` 是对象特定 ACE 中的可选 GUID 字段。其含义由 Access Mask 中的权限位决定：对于 Read Property 或 Write Property，可以指向属性或属性集；对于 Create Child 或 Delete Child，可以指向子对象类；对于 SELF 或 Control Access，可以分别指向验证写入或扩展权限。属性与对象类通常通过 `schemaIDGUID` 标识，属性集、验证写入和扩展权限则使用相应的 `rightsGuid`。Delete Child 与直接删除对象自身的 Delete 权限不能混为一谈。对象特定 ACE 未设置 ObjectType 时，相应权限位不受该 GUID 限制。验证写入（SELF）允许调用者执行符合目录服务特定值约束的写入操作，与普通 Write Property 权限不同；SELF 权限位也不同于安全描述符中代表对象自身的 PRINCIPAL SELF SID。扩展权限（Control Access）则由具体目录操作定义其检查对象及语义。属性集、验证写入和扩展权限虽然均可通过 controlAccessRight 对象描述，但不能仅凭 rightsGuid 判断应使用哪个访问掩码；还应结合 validAccesses 和实际操作的访问检查规则。

- **继承对象类型（Inherited Object Type）**

`InheritedObjectType` 是另一个可选 GUID 字段，用于限制哪些对象类能够继承相应的 ACE。它通常引用目标类的 `schemaIDGUID`，例如 `user` 类。是否实际发生继承还取决于 ACE 的继承标志和目标对象是否禁止继承。该字段不是用于限定当前 ACE 所授予的属性权限的 `ObjectType`。

- **访问掩码（Access Mask）**

访问掩码（Access Mask）由一组权限位组成，指定允许或拒绝的操作，例如读取属性、写入属性、列出子对象、创建或删除子对象，以及控制访问。`GENERIC_READ`、`GENERIC_WRITE`、`GENERIC_EXECUTE` 和 `GENERIC_ALL` 是通用访问权，必须按照 AD DS 的对象类型映射解释为标准访问权与目录服务特定访问权的组合，不能直接沿用文件系统的映射。

| 通用访问权 | AD DS 映射 |
| --- | --- |
| Generic Read | READ_CONTROL、List Children、Read Property、List Object |
| Generic Write | READ_CONTROL、Write Property、Validated Write |
| Generic Execute | READ_CONTROL、List Children |
| Generic All | DELETE、READ_CONTROL、WRITE_DAC、WRITE_OWNER，以及全部九项目录服务特定访问权 |

AD DS 在保存安全描述符时将通用权限位转换为对应的具体权限位，数据库中的安全描述符不保留原始 GENERIC 位。Generic All 不包含 ACCESS_SYSTEM_SECURITY；访问 SACL 仍受独立的权限和特权规则约束。参见 [MS-ADTS：Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584)。对象特定 ACE 所控制的操作由 GUID 与相应权限位共同确定。

- **标志（Flags）**

ACE 头部中的 `AceFlags` 用于描述继承、仅继承、已继承等行为；对象特定 ACE 自身还包含 `Flags` 字段，用于表示 `ObjectType` 和 `InheritedObjectType` GUID 是否存在。这两组标志承担不同职责。

![对象特定 ACE：两个 GUID 的区别](./image/diagrams/ad-object-ace-fields.svg)

*补充示意图：以向指定用户类对象委派属性权限为例，ObjectType 说明权限针对什么，InheritedObjectType 限定继承目标类型；还必须满足继承标志。*

表 16-1. ACE 属性的内容

| 字段 | 含义 |
| --- | --- |
| `Trustee` | 受托主体，以 SID 标识获得或被拒绝访问权限的用户、组或其他安全主体。 |
| `AccessMask` | 指定本条 ACE 控制的访问权位，例如读取属性（RP）、写入属性（WP）或验证写入（VW）。 |
| `AceType` | 指定 ACE 的类型，例如允许或拒绝；对象 ACE 还会携带对象特定字段。 |
| `AceFlags` | ACE 头部标志，描述继承行为，例如是否可继承、是否仅用于继承、是否已从父对象继承。 |
| `Flags` | 对象 ACE 内部的字段标志，说明 `ObjectType` 和 `InheritedObjectType` GUID 字段是否存在。它不是继承标志。 |
| `ObjectType` | 可选 GUID。它的解释取决于 `AccessMask`：例如 RP/WP 对应属性或属性集，VW 对应验证写入，CR 对应扩展权限，Create Child/Delete Child 对应子对象类。 |
| `InheritedObjectType` | 可选 GUID，用于限定该 ACE 可以传播给哪一类子对象，例如 `user` 类。当前 ACE 控制的属性范围由 `ObjectType` 与访问掩码确定。 |

例如，要让某个管理组只修改用户对象的 `telephoneNumber`，ACE 可以使用 WP（Write Property）访问权，并在 `ObjectType` 中指定该属性的 `schemaIDGUID`；如果该 ACE 放在 OU 上并要向下继承，还需要配置合适的继承标志，并可用 `InheritedObjectType` 将继承范围限制为 `user` 类。四项条件分别回答“谁可以做”“可以做什么”“针对哪项属性”以及“哪些子对象会继承”。缺少其中任一项，都可能使权限范围与管理员预期不同。

目录权限通常由 DACL 中的 ACE 与调用主体的安全上下文共同决定。访问检查按适用的 ACE、访问掩码和对象类型处理请求；请求中的权限位若未被授予，相关操作就不能通过该项访问检查。显式拒绝 ACE 可以排除本来可能由允许规则授予的权限，但最终结果仍取决于 DACL 实际顺序、请求掩码、对象类型和其他适用的安全规则。

这种权限模型可以针对同一对象，为不同安全主体分别配置属性级权限。例如，可以允许所有用户读取电话号码和电子邮件地址，但只允许特定管理组修改用户对象的电话号码。

#### 属性集、验证写入与扩展权限

AD 通过属性集（Property Set）、验证写入（Validated Write）与扩展权限（Extended Right）支持更加细粒度的目录访问控制。三者虽然都可通过对象特定 ACE 引用，却代表不同类型的操作。

这三类定义均可通过配置命名上下文中 `CN=Extended-Rights` 容器内的 `controlAccessRight` 对象表示。管理工具读取 `validAccesses`、`rightsGuid`、`displayName` 和 `appliesTo` 等属性，显示权限名称并辅助配置 ACE。AD DS 执行访问检查时，根据 ACE 的访问掩码、GUID 及相应操作的语义进行判断。

常见的 `validAccesses` 值如下：

| 类型 | 十进制 | 十六进制 | 对应访问权 |
| --- | ---: | ---: | --- |
| 属性集（Property Set） | `48` | `0x30` | `Read Property`（`0x10`）与 `Write Property`（`0x20`）的组合 |
| 验证写入（Validated Write） | `8` | `0x08` | `SELF / RIGHT_DS_WRITE_PROPERTY_EXTENDED` |
| 扩展权限（Extended Right） | `256` | `0x100` | `Control Access` |

`validAccesses` 是位掩码。例如，`0x30` 由读取属性位 `0x10` 和写入属性位 `0x20` 组成。一条引用属性集的对象 ACE 可以同时控制该组属性的读取和写入，也可以分别授予其中一种访问权。

属性集将多个目录属性组织在一个权限集合中。属性架构对象的 `attributeSecurityGUID` 指向属性集的 `rightsGuid`；对象 ACE 的 `ObjectType` 也可以引用该属性集 GUID。访问检查由此知道这条 RP/WP ACE 针对的是哪一组属性，而不是整个对象的全部属性。要判断一个属性属于哪个属性集，应查看其 `attributeSchema` 对象上的 `attributeSecurityGUID`，再与配置分区中相应 `controlAccessRight` 对象的 `rightsGuid` 对照。

默认林中包含多个预定义属性集，例如个人信息（Personal Information）、公共信息（Public Information）、Web 信息（Web Information）和账户限制（Account Restrictions）。管理员也可以为自定义目录属性设计属性集。创建属性集时，需要创建相应的 `controlAccessRight` 定义，并将相关自定义属性的 `attributeSecurityGUID` 设置为该属性集的 GUID。属性集的成员关系由架构属性关联，而不是通过把属性对象加入某个普通 AD 组来建立。将新属性纳入已有属性集时，应审查既有引用该属性集 GUID 的 ACE：即使对象 DACL 未发生变化，属性集成员变化也可能扩大既有授权的实际覆盖范围。

一个属性的 `attributeSecurityGUID` 是单值属性，因此一个属性在同一时刻只能关联一个属性集。修改现有内置属性的归属可能影响依赖原权限模型的系统组件和应用程序。对于自定义架构，通常更稳妥的做法是提前规划属性集；除非充分评估兼容性，不要随意移动已有系统属性。

**验证写入（Validated Write）**

验证写入允许主体在满足 AD DS 定义的额外语义检查后执行特定更新。它与普通的 Write Property 不同：普通写入主要检查调用者是否具有写属性权限以及值是否符合架构约束；验证写入还会执行与该操作相关的额外规则。例如，允许计算机账户更新自己的 DNS 主机名或 SPN，并不意味着它可以任意把这些属性改成指向其他计算机或不符合该计算机身份的值。

验证写入在 ACE 中使用 `SELF`（`RIGHT_DS_WRITE_PROPERTY_EXTENDED`，`0x08`）访问权，并可在 `ObjectType` 中放置具体验证写入的 GUID。此处的 `SELF` 是访问掩码中的权限位，与 ACE 受托主体中的 Principal Self SID（`S-1-5-10`）不同。后者是安全主体占位标识，在适用的目录对象访问检查中代表该对象所对应的安全主体；它本身不指定验证写入权限。AD DS 根据预定义的验证规则检查请求值。常见的验证写入包括：

- **Validated-DNS-Host-Name**：允许计算机对象在满足计算机名称与域名一致性规则时更新 DNS 主机名。
- **Validated-SPN**：允许计算机对象在满足其 DNS 主机名等一致性规则时更新 SPN。
- **Self-Membership**：允许主体将自身添加到某个组，或从该组中移除自身；它不允许主体替其他账户修改组成员关系。

AD DS 实现内置验证写入的规则，`controlAccessRight` 对象负责描述相应权限。应用开发者不能通过新增该对象扩展 AD DS 内置验证写入列表。自定义目录应用所需的额外值验证由应用服务实现，并由该服务执行相应的授权检查与数据验证。

**扩展权限（Extended Right）**

扩展权限用于控制标准目录访问权无法完整表达的特殊操作。它通常使用 `Control Access`（`CR`，`0x100`）访问权，并在对象 ACE 的 `ObjectType` 中指定扩展权限的 `rightsGuid`。例如，Change Password 和 Reset Password 是不同的扩展权限，分别对应用户自行更改密码与其他主体重置用户密码的操作语义。拥有其中一种权限，不应被解释为自动拥有另一种权限。

扩展权限的定义与操作实现分属两个层次。对于 AD DS 内置操作，权限定义提供操作标识和管理工具所需的信息，AD DS 负责执行操作及权限检查。对于应用程序自定义的扩展权限，应用程序负责实现相应操作，并在执行时检查该权限。

参考：[Microsoft Learn：Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights)、[MS-ADTS：Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584)、[MS-ADTS：Validated Writes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/20504d60-43ec-458f-bc7a-754eb64446df)、[Microsoft Learn：Creating a Control Access Right](https://learn.microsoft.com/en-us/windows/win32/ad/creating-a-control-access-right)。

#### 继承权限与显式权限

OU 上配置的 ACE 根据继承标志和目标对象类传播到子 OU、用户或计算机对象。目录对象 DACL 中的 ACE 按其形成方式分为**显式 ACE**与**继承 ACE**。

- **显式 ACE（Explicit ACE）**：直接配置在当前对象安全描述符中的 ACE。它可能来自管理员手动设置，也可能来自对象创建时应用的类默认安全描述符。
- **继承 ACE（Inherited ACE）**：从父容器传播到当前对象的 ACE。它会出现在子对象自己的 DACL 中，并带有 INHERITED_ACE 标志（该标志不记录来源容器的 DN）；它不是访问检查时临时回到父 OU 查询的一条规则。

因此，查看某个用户对象的权限时，不能只看它所在 OU 的权限列表。真正参与该对象访问检查的是该对象当前的安全描述符，以及其中适用的显式和继承 ACE。

**继承标志决定 ACE 如何向下传播**

Windows ACE 头部的 `AceFlags` 包含多个继承控制位。AD 权限委派常用的继承标志如下：

| AD DS 继承标志 | 数值 | 含义 |
| --- | ---: | --- |
| `ADS_ACEFLAG_INHERIT_ACE` | `0x02` | 允许 ACE 沿目录树向子对象传播。 |
| `ADS_ACEFLAG_NO_PROPAGATE_INHERIT_ACE` | `0x04` | 只传播到下一层；继承后的 ACE 不再继续向更深层传播。 |
| `ADS_ACEFLAG_INHERIT_ONLY_ACE` | `0x08` | ACE 不作用于当前对象，只在符合条件的后代对象上生效。 |
| `ADS_ACEFLAG_INHERITED_ACE` | `0x10` | 标记 ACE 是继承而来；该标志由系统在传播时设置。 |

注意：这里列出的是 Active Directory 使用的 `ADS_ACEFLAG_ENUM`。不要把文件系统 ACL 中常见的 `OBJECT_INHERIT_ACE`（OI）和 `CONTAINER_INHERIT_ACE`（CI）直接套用为 AD DS 管理界面中的两种独立继承范围。AD DS 的目录对象继承使用其目录服务 ACE 规则，并结合 `InheritedObjectType` 判断哪些对象类可以继承该 ACE。

![AD OU 权限继承范围示意图](./image/diagrams/ad-ace-inheritance-scope.svg)

*补充示意图：父 OU 上的 ACE 根据继承标志和目标对象类型传播。子对象若启用了继承保护，则不会继续接收父级继承 ACE；最终权限应以对象自身实际 DACL 为准。*

**InheritedObjectType 与继承标志的分工**

对象特定 ACE 通过以下三个字段共同描述授权范围与继承行为：

- `ObjectType`：权限针对什么属性、属性集、子对象类或扩展权限。
- `InheritedObjectType`：哪些对象类可以继承这条 ACE。
- `AceFlags`：这条 ACE 如何应用于当前对象，以及如何向后代传播。

三个字段分别限定授权对象、继承目标和传播方式。

例如，在父 OU 上配置仅针对后代 `user` 类的属性写入 ACE 时，中间 OU 可以承担继承传播的作用，而该 ACE 不必在中间 OU 上产生有效的属性写入授权。判断时应区分 ACE 是否存在于对象的 ACL 中、是否仅用于继承，以及是否实际参与当前对象的访问检查。不能仅凭中间容器的对象类与 `InheritedObjectType` 不匹配，就推断整个下级分支都无法获得该继承权限。

**补充原理：目录服务计算继承 ACE**

DC 在创建对象或修改安全描述符时，根据目录继承规则计算继承 ACE，而不是直接采用客户端提交的继承 ACE。移动对象时，DC 在移动操作提交时使该对象的安全描述符与新父容器的继承规则一致；移动子树时，后代对象的安全描述符更新在移动事务之外执行。运维检查应以目标 DC 上对象的实际 DACL 为准。参见 [MS-ADTS §6.1.3.3](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e42f988c-72a0-4f8d-a705-7235eac175d9)。

**DACL 继承保护**

对象可以设置继承保护（在 Windows 安全描述符控制标志中体现为 DACL 继承受保护状态）。启用后，该对象不再接收来自父容器的新继承 ACE。管理工具通常会询问如何处理已经继承到对象上的 ACE：可以将现有继承 ACE 转换为显式 ACE 并保留，也可以移除这些继承 ACE。两种选择会产生不同结果，不能把“阻止继承”简单理解为“清空所有权限”。

继承保护控制父级 ACE 向当前对象的传播。对象原有的显式 ACE 仍然有效，主体也仍可通过适用的组成员身份获得访问权。

**DACL 的规范顺序**

ACE 的排列顺序会影响访问检查结果。Windows 管理工具通常维护规范排序（Canonical Order）的 DACL。一般而言，显式 ACE 排在继承 ACE 之前；在相应类别中，拒绝 ACE 通常排在允许 ACE 之前；继承 ACE 还会按继承来源等规则组织。不要把它简化成不考虑顺序和请求掩码的“拒绝永远覆盖允许”。

访问检查按 DACL 中适用 ACE 的顺序处理请求的访问权位。某个允许 ACE 可能先满足请求中的部分权限位；后续 ACE 处理的是尚未满足的权限位。排查时应查看对象实际 DACL、ACE 类型、继承标志、继承来源、SID、GUID 和访问掩码，而不能只根据父 OU 上的图形界面选项推断最终结果。

**一个常见的委派例子**

假设 Helpdesk 只需要修改 Sales OU 中用户的电话号码，而不应修改计算机账户，也不应拥有用户对象的完全控制权。合理的委派思路不是简单地给 Helpdesk 授予 Sales OU 的“写入”或“完全控制”，而是：

1. 将 Helpdesk 用户加入专门的管理安全组。
2. 在 Sales OU 上创建对象特定 ACE，Trustee 指向该组。
3. Access Mask 只授予 `Write Property`。
4. `ObjectType` 指向 `telephoneNumber` 属性的 GUID。
5. 使用继承标志将 ACE 传播到所需的后代对象，并通过 `InheritedObjectType` 限定为 `user` 类。
6. 检查实际用户对象的 DACL，确认该 ACE 已按预期继承，且没有额外的拒绝或其他权限规则影响结果。

实施委派前，应核对属性 GUID、对象类、ACE 标志及现有 ACL，确保授权仅覆盖目标属性和对象类型。




关于 ACE 继承规则、目录服务继承标志、对象类限定和继承保护，参见 [Microsoft Learn：Inheritance and Delegation of Administration](https://learn.microsoft.com/en-us/windows/win32/ad/inheritance-and-delegation-of-administration)、[Access Control Inheritance](https://learn.microsoft.com/en-us/windows/win32/ad/access-control-inheritance)、[ADS_ACEFLAG_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_aceflag_enum)、[Setting Rights to Specific Types of Objects](https://learn.microsoft.com/en-us/windows/win32/ad/setting-rights-to-specific-types-of-objects) 和 [Protecting Objects from the Effects of Inherited Rights](https://learn.microsoft.com/en-us/windows/win32/ad/protecting-objects-from-the-effects-of-inherited-rights)。

#### 默认安全描述符

AD DS 创建目录对象时，需要为对象建立安全描述符。对象类的默认安全描述符保存在架构分区中对应 `classSchema` 对象的 `defaultSecurityDescriptor` 属性内，内容采用 SDDL（Security Descriptor Definition Language，安全描述符定义语言）表示。该属性定义对象类在创建实例时使用的默认安全描述符；实例自身的安全描述符保存在 `nTSecurityDescriptor` 中。

创建对象时，如果请求未提供安全描述符，AD DS 使用对象类默认安全描述符，并结合父容器上适用的继承 ACE 建立对象的安全描述符。创建请求提供安全描述符时，则按目录服务的安全描述符构造规则处理。默认 DACL 中的 ACE 按创建时的显式 ACE 处理。修改类的 `defaultSecurityDescriptor` 不会自动重写既有对象的 DACL；既有对象的权限变更需要独立实施，并评估继承和显式 ACE。参见 [Microsoft Learn：Default Security Descriptor](https://learn.microsoft.com/en-us/windows/win32/ad/default-security-descriptor)。因此，不能仅凭 `defaultSecurityDescriptor` 的内容，就断言新建对象最终 DACL 中的所有 ACE。

目录对象的权限主要来自以下三个方面：

1. **对象类默认安全描述符**：定义该类对象创建时的默认安全权限，例如用户类、计算机类和组类可以有不同的默认值。
2. **父容器继承的 ACE**：例如域根或 OU 上配置并适用于新对象的权限，会根据继承标志和对象类限定传播到新对象。
3. **组织或应用程序自定义的权限**：管理员、安装程序或目录应用可能在对象或其父容器上增加、修改或保护 ACL。

同一域中的用户对象可能具有不同的 DACL，具体取决于所在 OU 的继承规则、对象自身的显式 ACE 及继承保护状态。

**用户对象的默认权限**

原书表格列举了默认域环境中常见的用户对象权限主体，例如 Domain Admins、Account Operators、SYSTEM、Authenticated Users、Self，以及证书发布者等。阅读这类表格时，应把它视为特定默认环境下的示例，而不是适用于所有林、所有 Windows Server 版本和所有用户对象的固定 ACL 清单。尤其要注意：

- **Self** 是一种特殊安全主体标识，表示对象自身对应的安全主体；它不是一个普通用户组。Self ACE 的实际用途取决于 ACE 类型、访问掩码和对象特定 GUID。
- **Authenticated Users** 的读取权限通常来自多个属性或属性集相关 ACE，不能把它理解为“读取用户对象的所有属性”。
- **Account Operators、Domain Admins 和 SYSTEM** 的权限来源可能同时涉及类默认权限、容器继承和受保护对象机制，不能只看显示名称就推断某条 ACE 的来源。
- **RAS and IAS Servers、Cert Publishers、Windows Authorization Access Group、Terminal Server License Servers** 等主体只在相应功能或默认权限设计中有特定用途；组织可能调整这些 ACE，也可能因系统版本和应用安装而出现差异。

下表恢复自仓库旧版中文版，属于历史环境示例，尚未与英文原书逐项核对。

表 16-2. 用户对象类默认安全描述符的 DACL

| 受托人                                      | 权限                                                         |
| ------------------------------------------ | ------------------------------------------------------------ |
| Domain\Domain Admins                       | 完全控制                                                     |
| Builtin\Account Operators                  | 完全控制                                                     |
| System                                     | 完全控制                                                     |
| Self                                       | 读取权限列出内容读取属性列表对象读取/写入个人信息读取/写入电话和邮件选项读取/写入Web信息更改密码发送为接收为 |
| Authenticated Users                        | 读取权限读取一般信息读取公共信息读取个人信息读取Web信息       |
| Domain\RAS and IAS Servers                 | 读取账户限制读取登录信息读取组成员身份读取远程访问信息       |
| Domain\Cert Publishers                     | 读取/写入userCertificate                                     |
| Builtin\Windows Authorization Access Group | 读取tokenGroupsGlobalAndUniversal                            |
| Builtin\Terminal Server License Servers    | 读取/写入terminalServer                                      |
| Everyone                                   | 更改密码                                                     |

在真实环境中，应检查目标对象的实际安全描述符，并结合 ACE 的继承来源、访问掩码、ObjectType 和 InheritedObjectType 判断权限。

> **排查提示**：如果需要确认某个新建用户对象为什么具有某项权限，先查看该对象 DACL 中对应 ACE 的 `Inherited` 标志和继承来源；若 ACE 是显式条目，再检查用户类的 `defaultSecurityDescriptor`、创建流程是否提供了安全描述符，以及后续是否有管理工具或应用程序修改过 ACL。不要仅根据 ADUC 的“读取”“写入”这类汇总权限名称作结论。



#### 权限锁定（Permission Lockdown）

默认 AD DS 权限通常允许经过身份验证的用户读取许多常规目录信息，例如部分用户联系信息、组织信息和公开属性。这有利于地址簿、人员查找、身份验证和业务应用程序运行，但并不意味着所有属性都应向所有已认证用户开放。对于员工编号、个人身份信息、应用程序密钥或组织自定义的敏感字段，管理员需要确认默认 DACL 是否提供了合适的保护。

历史上，`Pre-Windows 2000 Compatible Access` 组用于兼容旧式应用和匿名/早期目录查询需求。其成员身份与目录读取范围有关，但具体可读内容仍由对象 DACL、属性集权限、目录服务策略和系统版本共同决定。不要把“加入该组”简单概括为可以读取所有用户和组的所有属性；应检查该组在目标对象和属性上的实际 ACE。

**Authenticated Users 读取权限的应用依赖**

目录读取权限不仅供管理员使用，也可能被域内工作站、服务和业务应用依赖。例如，客户端可能需要查询用户、组、计算机、组成员关系、服务连接信息或其他目录属性。应用程序也可能通过 LDAP 搜索定位对象，再读取所需属性。如果直接从域根或多个 OU 移除宽泛的读取 ACE，影响范围可能远超原本想保护的一个字段，表现为地址簿缺少信息、应用查询失败、身份验证流程异常，或管理工具无法读取预期属性。

Exchange 等目录集成应用可能依赖特定属性集和目录对象权限。修改默认 ACL、属性集成员关系或架构默认安全描述符之前，必须先识别依赖这些属性的服务和应用，并评估它们的查询身份及所需权限。不要仅凭某个用户在 ADUC 中能否看到属性，就推断所有 LDAP 客户端都具有相同的访问结果。

**权限来源与调整范围**

限制某个属性的读取权限前，应先确认读取权来自哪里：

- **继承 ACE**：权限来自域根或上级 OU。可以在适当的范围内调整继承规则，但要注意拒绝 ACE 可能影响该分支内所有适用主体。
- **显式 ACE**：权限直接配置在对象或对象类默认安全描述符中。需要确定它是单个对象上的例外，还是创建对象时持续应用的默认权限。
- **属性集 ACE**：读取权限可能通过 Property Set 一次授予多个属性。若只想保护其中一个属性，修改整个属性集可能同时影响其他属性。
- **组成员身份**：用户可能通过多个嵌套组获得权限。移除一条 ACE 并不意味着用户不再通过其他组获得相同访问权。

如果权限来自继承，调整父容器上的 ACE 可能影响整个子树；如果权限来自对象类默认安全描述符，则只修改现有对象并不能保证以后创建的新对象继续保持相同设置。对现有对象逐个修复 ACL 又会产生持续维护负担：新建对象、对象移动、ACL 重置或应用安装都可能使权限再次变化。

> **重要原则**：不要把“隐藏属性”当成完整的数据保护方案。目录权限控制的是谁能通过 AD DS 读取属性；它不能替代应用层授权、数据加密、审计、备份保护或对目录复制与特权账户的安全管理。

> **关于特权管理员**：Domain Admins 等高权限组拥有管理域控制器和目录对象的能力。具备相应权限的管理员可能通过取得对象所有权、修改安全描述符或使用其他管理路径恢复访问。普通 DACL 不能作为对抗林级或域级特权管理员的最终安全边界。因此，保护敏感目录属性时，还应限制高权限账户数量、采用分层管理、保护域控制器，并审计对敏感属性和 ACL 的变更。不要把“域管理员人数不超过某个固定数字”当成适用于所有组织的技术标准；应根据组织规模和职责分离设计最小权限管理模型。

制定权限调整方案时，应同时考虑现有对象、后续创建的对象及对象移动后的继承变化，并在测试环境验证应用依赖。

对于符合架构条件的敏感字段，还可以将其标记为机密属性（Confidential Attribute），由 AD DS 在读取检查中额外要求 Control Access 权限。它通常比在每个对象上逐条添加拒绝 ACE 更适合保护特定属性，但也有架构限制、客户端兼容性和目录应用依赖等问题。下一节将介绍其工作机制及适用边界。

#### 机密属性（Confidential Attribute）

当某个目录属性包含员工编号、个人身份信息或应用程序敏感数据时，仅依赖普通的 `Read Property` 权限可能不够。AD DS 提供了机密属性机制（Confidential Attribute），允许管理员在属性架构定义中设置 `searchFlags` 的机密性标志，使读取该属性时增加一项额外的访问检查。

**历史背景**：机密属性机制由 Windows Server 2003 SP1 引入，其支持条件取决于 DC 的系统版本，而非域或林功能级别。现代受支持的 Windows Server 已具备该机制。参见 [Microsoft KB 922836](https://learn.microsoft.com/troubleshoot/windows-server/windows-security/mark-attribute-as-confidential)。

**机密性标志位于属性的架构定义中**

机密性标志适用于属性的架构定义。管理员通过 Schema 分区中相应 `attributeSchema` 对象的 `searchFlags` 属性进行配置：

- 标志名称：`fCONFIDENTIAL`
- 位值：`0x00000080`（十进制 128）
- 作用：将该属性标记为机密属性，使读取时执行额外的 Control Access 检查。

`searchFlags` 是位字段，可能同时包含索引、删除保留、复制提示等其他标志。设置机密位时，必须先读取当前值，再按位 OR 加上 `0x80`；不要直接把整个 `searchFlags` 覆盖为 128，否则可能意外清除该属性已有的其他标志。该标志对基础架构属性（`systemFlags` 包含 `FLAG_SCHEMA_BASE_OBJECT`，即 `0x10`）不生效，因此并非所有内置属性都能标记为机密。参见 [Microsoft Learn：Search-Flags attribute](https://learn.microsoft.com/en-us/windows/win32/adschema/a-searchflags) 和 [MS-ADTS：Search Flags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7c1cdf82-1ecc-4834-827e-d26ff95fb207)。

**读取机密属性需要同时满足两项权限**

读取机密属性时，AD DS 在普通属性读取检查之外执行 Control Access 检查。主体需要同时具备以下两项权限：

1. 对该属性或包含该属性的属性集拥有 `Read Property` 权限。
2. 对该机密属性或其属性集拥有 `Control Access` 权限。

目录服务在判断对象是否匹配 LDAP 搜索筛选器以及返回属性值时均执行相应的读取检查。两项权限检查均通过后，主体才具备读取该机密属性的权限。Full Control 包含这两类访问权，因此具有相应完全控制权限的主体仍可通过这两项检查。

**Control Access 应尽量限定到具体属性**

如果把通用的 `All Extended Rights` 授予某个用户或组，可能会赋予其远超单个机密属性所需的控制访问权限。更精确的方式是使用对象特定 ACE，将 Control Access 限定到目标属性或属性集的 GUID。对于机密属性，Control Access 检查与 Read Property 检查均须满足；仅授予 Control Access 不等于授予读取权限。属性集授权还可能覆盖同一集合中的其他属性，因此应同时检查属性集成员及实际 DACL。

配置这类对象特定 Control Access ACE 时，需要确保 ACE 的 `ObjectType` 指向正确的属性 GUID 或属性集 GUID，并确认继承标志和 `InheritedObjectType` 使权限到达真正存放该属性值的对象。对于大量对象，通常可以在上级 OU 上配置适当的可继承 ACE，而不是逐个对象设置；但必须检查受保护对象是否阻止继承。

**Windows Server 2025 的 LDAP 加密要求**

从 Windows Server 2025 开始，域控制器和 AD LDS 对涉及机密属性的 LDAP 添加、搜索和修改操作要求使用加密连接。客户端需要通过 LDAPS、StartTLS，或使用具备 SASL 加密保护的 LDAP 会话执行这些操作。未加密的普通 LDAP 连接可能导致搜索结果不包含机密属性，或添加、修改请求失败。

这项要求是 LDAP 传输/消息保护要求，与前面介绍的 Read Property 和 Control Access 授权检查是两个不同层次：连接加密不能替代目录权限，权限允许也不能绕过加密连接要求。升级到 Windows Server 2025 DC 前，应确认旧 LDAP 客户端和目录集成应用支持加密会话。参见 [Microsoft Learn：Windows Server 2025 DC 上对机密属性的操作意外结果](https://learn.microsoft.com/zh-cn/troubleshoot/windows-server/windows-security/confidential-attributes-unexpected-behavior-using-windows-server-2025-dc)。

**适用限制与部署建议**

机密属性适合保护自定义敏感字段，或满足条件的非基础架构属性。启用前应确认：

- 目标属性是否允许设置 `fCONFIDENTIAL`，尤其要检查 `systemFlags`。
- 哪些主体需要读取该属性，并为它们配置最小范围的 Read Property 与 Control Access。
- 属性是否属于某个 Property Set；若 ACE 指向整个属性集，可能同时影响其他属性。
- 依赖该属性的 LDAP 客户端、目录同步、报表、身份验证或业务应用是否会受到影响。
- 相关对象是否启用继承；若对象阻止继承，上级 OU 的 Control Access ACE 可能无法到达该对象。

机密属性是 AD DS 目录读取控制的一项能力，不是数据加密功能，也不能防止具有足够目录管理权限的主体修改架构或安全描述符。对于高度敏感的数据，还应结合应用层授权、加密存储、审计和特权账户保护进行设计。

#### 防止对象被意外删除

删除 AD 对象时，目录服务不仅检查目标对象自身的安全描述符，也会检查其父容器上的相关删除权限。因此，即使管理员没有直接授予某人删除某个用户或 OU 的权限，如果该主体拥有父容器上的 `Delete Child`，仍可能通过父容器删除该子对象；如果拥有容器上的 `Delete Tree`，还可能删除整个子树。这也是误删风险不只取决于目标对象自身 DACL 的原因。

ADUC 和 ADAC 提供了“防止对象被意外删除”（Protect object from accidental deletion）选项，帮助管理员为重要对象设置删除保护。该选项不是一个独立的目录属性，也不是单纯在对象自身增加一条拒绝 ACE。常见实现会在受保护对象上添加拒绝 `Delete` 和 `Delete Tree` 的 ACE，并在父容器上添加拒绝 `Delete Child` 的 ACE。这样分别覆盖对对象本身的删除、对对象子树的删除，以及通过父容器删除该子对象的路径。

这项保护主要用于防止日常管理中的误操作，不应视为抵御高权限管理员或恶意目录操作者的安全边界。具有足够权限的主体可能修改相关安全描述符、取得对象所有权，或通过其他具备更高权限的管理路径改变保护状态。尤其要检查祖先容器上的 `Delete Tree` 权限，因为它可能影响整棵子树。保护对象时，应同时审查对象自身、父容器以及更高层容器上的删除权限。

取消该选项时，管理工具会移除它创建的相应保护 ACE。若管理员手动修改 ACL，则需要同时检查对象 DACL 和父容器 DACL，避免只移除其中一部分而留下不一致的保护状态。

**在 ADUC 中启用删除保护**

要显示“防止对象被意外删除”选项，先在 ADUC 中选择“查看” → “高级功能”。随后右键单击目标对象，选择“属性”，打开“对象”选项卡并勾选相应选项。图 16-2 展示了使用 ADUC 保护 People OU 的界面；图 16-3 展示了在 ADAC 中执行相同操作的界面。




![Protecting the People OU with ADUC](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663504.webp)


图 16-2. 使用 ADUC 保护 People OU




![Protecting the People OU with ADAC](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663505.webp)


图 16-3. 使用 ADAC 保护 People OU

通过 ADUC 或 ADAC 删除受保护对象时，删除请求被拒绝，界面显示类似图 16-4 的错误。具有相应权限的管理员可在对象属性中取消“防止对象被意外删除”（ADAC 中为“防止意外删除”），再执行删除操作。




![Error message when trying to delete a protected object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663506.webp)


图 16-4. 尝试删除受保护对象时的错误消息

图 16-5 显示了为保护 People OU 而添加到其 ACL 的 ACE。请注意，Everyone 这一众所周知的安全主体已被拒绝删除该对象或子树的权限。




![ACE created by protecting the People OU](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663507.webp)


图 16-5. 保护 People OU 时创建的 ACE

### 16.2 使用 GUI 检查权限

在 Active Directory 用户和计算机（ADUC）中，可以通过对象属性查看和管理目录对象的权限。右键单击目标用户、组、计算机或 OU，选择“属性”，再打开“安全”选项卡，即可查看与该对象关联的访问控制信息。

> **注意**：如果没有看到“安全”选项卡，请先在 ADUC 中选择“查看”→“高级功能”，然后重新打开目标对象的属性窗口。

图 16-6 展示了对象的基本安全属性页。上方列表列出当前对象 DACL 中涉及的用户和组；选中某个主体后，下方区域显示该主体对应的常规权限，以及每项权限是允许还是拒绝。这里展示的是便于管理员快速配置的权限摘要，而不是完整的 ACE 列表。

例如，界面中的“读取”并不一定对应一条单独的 ACE。它可能由多项底层权限组合而成，例如读取属性（Read Property）和列出内容（List Contents，对应 List Children 访问权）。同样，“写入”或“完全控制”也可能对应多种访问权位。要判断某个主体究竟能对对象执行什么操作，不能只看常规权限名称，还需要查看高级安全设置中的具体 ACE。

![Security properties of an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663508.webp)


图 16-6. 对象的安全属性

图 16-7 展示了“高级安全设置”窗口。与基本安全选项卡相比，这里能够看到更完整的 ACE 信息，也更适合排查复杂权限。列表中的“主体”标识受托用户或组；“类型”表示允许或拒绝；“访问”说明授予或拒绝的权限；“继承自”显示 ACE 的来源；“应用于”则说明该 ACE 的作用范围，例如仅当前对象、当前对象及其后代，或指定类型的后代对象。具体属性（如 `telephoneNumber`）属于访问权的对象类型限定，而不是“应用于”所表示的继承范围。

需要特别关注“继承自”和“应用于”两列。某条 ACE 即使显示在用户对象上，也不一定是直接配置在该用户对象上的；它可能来自父 OU 或更高层容器。反过来，父 OU 上存在某条 ACE，也不代表它一定会传播到所有后代对象。应结合继承标志、对象类范围和继承保护状态判断其实际效果。

![Advanced security Settings for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663509.webp)


图 16-7. 对象的高级安全设置

> **注意**：权限对话框的显示空间有限。检查复杂 ACL 时，可调整列宽并滚动列表，逐项核对 ACE 的主体、权限及继承范围。

若要查看或修改某个主体的具体权限，可以在高级安全设置窗口中选择现有主体并单击“编辑”，也可以单击“添加”后指定新的用户或组。随后会打开“权限项”（Permission Entry）窗口，如图 16-8 所示。在这里可以设置允许或拒绝的具体访问权，并选择这些权限应用于当前对象还是适用的后代对象。

![Permission Entry for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663510.webp)

图 16-8. 对象的权限项

> **注意**：在测试林中验证权限配置，可以避免因误改内置组或用户的权限而失去目录管理能力。创建两个测试用户和三个测试组，使两个用户分别加入不同的组，再共同加入第三个组，即可建立用于比较直接授权与组授权的基本测试环境。

权限项窗口标题会显示正在配置的对象，窗口顶部则显示当前受托主体。下方的权限列表会根据“应用于”选项而变化：如果选择“仅此对象”，界面显示适用于当前对象的权限；如果选择某类后代对象，则会显示与该对象类相关的访问权；具体属性权限在权限列表中选择。图 16-9 展示了“应用于”列表中可选范围较多的情况。

配置时，应先确认受托主体、允许或拒绝类型、具体访问权以及“应用于”的范围，再保存更改。尤其要避免只选择了正确的权限，却把作用范围设得过宽。例如，原本只想允许修改用户对象的某个属性，却误将权限应用到 OU 本身及所有子对象，可能造成不必要的管理权限扩张。

![Permission Entry window showing the large number of targets to which permissions can be applied](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663511.webp)


图 16-9. 权限项窗口中的应用范围选项

#### 还原为默认权限

图 16-7 底部的“还原默认值”（Restore defaults）按钮用于恢复对象类在 Schema 中定义的默认权限。即使对象的权限从未被手动修改，执行还原后，列表也可能发生变化，因为类默认安全描述符与父容器继承的 ACE 来自不同的权限来源。保存设置后，只要对象仍启用继承，适用的父级 ACE 就会继续生效。还原默认值属于权限修改操作。分析差异时，应先读取当前 DACL 和类默认安全描述符进行比较；在生产环境保存还原结果前，应评估已有显式委派被替换的影响。

#### 查看用户或组的有效权限

在 ADUC 中打开对象的“高级安全设置”，选择“有效访问”（Effective Access，部分 Windows 版本称为 Effective Permissions）选项卡，即可查看指定用户或组对该对象的有效访问权。工具结合组成员身份及对象权限进行计算。图 16-10 中，Authenticated Users 对 People OU 具有列出内容、读取所有属性和读取权限的访问权。该结果适用于 People OU 本身；后代对象的有效权限由其实际 DACL、继承标志、对象类限定及继承保护状态共同决定。

![Viewing the effective permissions for Authenticated Users on the People OU object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663512.webp)

图 16-10. 查看 Authenticated Users 对 People OU 的有效权限

有效访问工具根据可取得的授权信息估算访问权。某些依赖实际登录上下文的 SID（例如 Anonymous Logon 和 Network）可能不在其计算范围内，因此结果仍需结合实际访问场景验证。运行工具的账户还需要读取目标主体的组成员身份；默认情况下，Authenticated Users 具有相应读取权限。

#### 使用控制委派向导（Delegation of Control Wizard）

ADUC 提供控制委派向导（Delegation of Control Wizard），用于将指定类型目录对象的管理任务委派给用户或组。在目录树中右键单击支持委派的容器，即可从快捷菜单启动向导。默认情况下，Builtin 和 LostAndFound 容器不支持此操作。

向导适用于在容器范围内为一个或多个对象类型配置允许权限，并可一次向多个用户或组委派任务。委派的结果体现为目录对象 DACL 中的 ACE；对后代对象的授权依靠适用的继承规则。受 AdminSDHolder 保护的对象需另行评估，参见 16.7。拒绝权限、撤销既有委派、单个对象的权限调整及复杂的分支授权，应通过高级安全设置或 ADSI 脚本完成。

向导首先显示欢迎页面，随后通过对象选取器（Object Picker）选择受托用户或组，再选择需要委派的管理任务。图 16-11 展示了任务选择页面。

![Delegation of Control wizard—task selection](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663513.webp)


图 16-11. 控制委派向导——任务选择

向导默认提供常见管理任务模板。以下任务仍列于 Microsoft 针对 Windows Server 2016 至 2025 的[控制委派指南](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegation-control-wizard)中：

- 创建、删除和管理用户账户
- 重置用户密码，并强制用户在下次登录时更改密码
- 读取所有用户信息
- 修改组的成员身份
- 将计算机加入域
- 管理组策略链接
- 生成策略结果集（Resultant Set of Policy，RSoP）（规划）
- 生成策略结果集（日志记录）
- 创建、删除和管理 inetOrgPerson 账户
- 重置 inetOrgPerson 密码，并强制用户在下次登录时更改密码
- 读取所有 inetOrgPerson 信息

选择“创建自定义任务委派”并单击“下一步”，即可指定委派范围内的对象类型。图 16-12 展示了这一页面。

![Delegation of Control wizard—choosing objects to delegate](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663514.webp)


图 16-12. 控制委派向导——选择要委派的对象

在此页面可以将委派范围限定为容器内的计算机或用户等对象类。下一页用于选择授予受托用户或组的访问权。图 16-13 展示了访问权限选择页面。

![Delegation of Control wizard—access rights selection](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663515.webp)


图 16-13. 控制委派向导——访问权限选择

图示版本默认选中第一类权限。选择其他权限类别后，列表会显示更多适用于所选对象类型的访问权。向导最后一页汇总受托主体、对象范围及权限选择，确认后完成委派。

访问权限列表随所选对象类型而变化。以用户对象为例，可先查看单个用户的安全属性，再在容器上启动向导，选择“创建自定义任务委派”（图 16-11），并将对象类型限定为用户（图 16-12）。图 16-13 中的权限列表与图 16-6 中用户对象的权限列表相对应，因为两者均依据用户对象类提供相应的访问权选项。

### 16.3 使用 GUI 检查审核

目录对象的访问权限由 DACL 控制，访问审核规则则配置在 SACL 的审核 ACE 中。两者均可通过对象的高级安全设置查看。若要查看某个目录对象的审核规则，在 ADUC 中打开对象属性，进入“安全”→“高级”→“审核”选项卡。若未显示“安全”选项卡，先在“查看”菜单中启用“高级功能”。

![Advanced Security Settings window showing auditing entries](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663516.webp)

图 16-14. 显示审核项的高级安全设置窗口

列表显示对象 SACL 中配置的审核 ACE。选择某条审核 ACE 并单击“编辑”，可以查看它针对哪个用户或组、审核哪些操作，以及记录成功、失败还是两者。图 16-15 展示了针对对象属性配置成功和失败审核的示例。

![Auditing entry for an object’s properties](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663517.webp)

图 16-15. 对象属性的审核项

**SACL 与高级审核策略的配合**

目录服务审核由两项配置共同控制：

1. **高级审核策略启用审核子类别**：域控制器上的“目录服务访问”或“目录服务更改”子类别决定系统是否记录对应类型的目录活动。
2. **对象 SACL 指定审核范围**：SACL 中的审核 ACE 指定要监控的用户或组、目标对象或属性，以及记录成功访问、失败访问或两者。

域控制器依据已启用的审核子类别及相关对象 SACL 中匹配主体、操作和结果的审核 ACE 生成安全事件。目录服务更改审核还受架构相关设置约束，部分对象或属性的更改不会生成相应事件。例如，要记录某个管理组成功修改用户对象的 `telephoneNumber`，需要在处理请求的域控制器上启用“目录服务更改”的成功审核，并在目标用户对象的 SACL 中配置针对该组及该属性的成功写入审核 ACE。若通过父 OU 统一配置，则应设置适用于用户对象的继承范围，并确认审核 ACE 已继承到目标对象。在满足事件生成条件时，处理写入的域控制器会在 Security 日志中记录 5136 事件。替换已有属性值时，通常分别记录旧值删除（Value Deleted）和新值添加（Value Added），可通过 Correlation ID 关联同一次操作的事件。参见 [Microsoft Learn：事件 5136](https://learn.microsoft.com/windows/security/threat-protection/auditing/event-5136)。

审核策略决定记录的活动类别，SACL 决定具体记录范围。目录服务访问子类别支持成功与失败审核；目录服务更改子类别仅生成成功事件。调查因权限不足而失败的修改尝试时，应配置目录服务访问的失败审核。

根据调查目标选择审核子类别及事件：

- **读取或访问尝试**：启用“目录服务访问”，并在 SACL 中配置对应的读取或访问审核 ACE。主要事件为 4662，可结合访问掩码、对象名称及 Properties 字段中的 GUID 判断被访问的对象或属性。该事件记录目录访问操作，不等同于属性值已发生更改。参见 [Microsoft Learn：事件 4662](https://learn.microsoft.com/windows/security/threat-protection/auditing/event-4662)。
- **对象或属性更改**：启用“目录服务更改”，并配置匹配的更改审核 ACE。对应事件分别为 5136（修改）、5137（创建）、5138（恢复已删除对象）、5139（移动）和 5141（删除）。

审核范围应围绕具体调查目标设置。例如，调查谁修改员工电话号码，就把 SACL 限定在用户对象的 `telephoneNumber` 属性及相关管理主体，而不是对整个域的所有读取和写入操作进行无差别审核。限定审核范围有助于减少无关事件及安全日志开销。部署后，应核对各 DC 上实际生效的审核策略及目标对象的 SACL，并集中收集各 DC 的安全日志。

参考：[Microsoft Learn：Audit Directory Service Access](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-directory-service-access)、[Microsoft Learn：Audit Directory Service Changes](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-directory-service-changes)、[Microsoft Learn：Configure the Audit Directory Service Access setting](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/configure-the-audit-directory-service-access-setting)。

### 16.4 设计权限方案（Permission Schemes）

目录权限设计应以组织的管理职责和业务需求为基础，使授权范围明确、实施过程可控，并便于后续维护。

#### 权限设计的五条黄金法则

1. 优先通过安全组（Security Groups）授予对象权限。
2. 设计组权限时，应尽量减少重复。
3. 尽量使用常规权限界面，仅在需要细粒度授权时使用高级权限设置。
4. 保留合理的权限继承。
5. 记录权限变更，尤其是继承保护和针对特定用户的特殊授权。

##### 规则 1：将权限授予组，而不是直接授予个人账户

目录权限应尽量授予安全组，再通过组成员关系决定哪些用户获得这些权限。这样，人员调岗或离职时，管理员只需调整组成员关系，不必逐个查找并修改分散在不同 OU、用户对象和属性上的 ACE。

例如，Helpdesk 团队需要重置普通用户密码。可以创建一个专门的安全组，在相应 OU 上配置以该组为受托主体的委派 ACE；Helpdesk 员工加入或离开团队时，只调整组成员关系。不要直接把 Reset Password 权限逐一授予每名员工账户。

即使某项职责目前只有一名员工，也可以先建立职责组。这样后续交接只涉及组成员变化，不会把某个员工账户变成权限配置的一部分。组应按职责和权限范围命名，避免使用人员姓名或临时项目名称作为权限组名称。

##### 规则 2：设计组权限时尽量减少重复

设计组时，需要避免两种相反的问题：

- **权限组合组过多**：为每一种权限组合都建立一个组，会产生大量重叠组。人员职责稍有变化，就需要创建新组、迁移成员或反复检查多个组。
- **权限过度集中于单个组**：虽然组数量少，但成员一旦加入，就同时获得该组包含的全部权限，难以按最小权限原则管理。

较容易维护的方式，是先识别稳定、可复用的基础权限，再根据组织角色组合这些权限。

例如，某个 OU 的管理工作包含三项独立职责：

| 权限组 | 授予的目录权限 |
| --- | --- |
| `GG-Sales-User-Create` | 在 Sales OU 中创建用户对象 |
| `GG-Sales-User-Modify` | 修改指定用户属性 |
| `GG-Sales-User-Delete` | 删除用户对象 |

如果某位员工只负责创建和修改，就加入前两个权限组；如果另一位员工负责完整用户生命周期，则加入三个组。权限 ACE 只需配置在这三个权限组上，人员职责变化时通过成员关系组合权限。

在规模较大的环境中，可以进一步把“人员角色”与“实际获得权限的组”分开：

- **角色组**：表达人员的业务职责，例如 `GG-Sales-Helpdesk`。
- **权限组**：直接关联 AD 对象上的 ACE，例如 `GG-Sales-User-ResetPassword`。

将角色组嵌套到相应权限组中，便能把人员管理与权限配置分离。员工调岗时调整角色组成员；职责发生变化时调整角色组与权限组之间的嵌套关系；具体 ACE 保持稳定。

**补充原理：组作用域与授权模型**

上述 GG 示例采用同域全局安全组。跨域委派时，可采用 AGDLP（账户→全局组→域本地组→权限）：在账户所在域维护角色全局组，在目标目录对象所在域维护权限域本地组，并将后者作为 ACE 的受托主体。需要汇总林内多个域的角色组时，可引入通用组形成 AGUDLP。组嵌套必须满足各作用域的成员限制。参见 [Microsoft Learn：Active Directory security groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups)。

组成员关系变更与安全上下文更新是两个独立过程。认证及授权所依赖的 DC 取得最新成员关系后，重新建立的安全上下文才可能反映该变更；已有访问令牌、Kerberos 票据和服务会话仍可能保留旧的授权信息。撤销权限时应结合实际认证路径重新建立会话并验证结果。参见 [Microsoft Learn：Group membership changes](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections)。

是否采用单层组或角色组加权限组，取决于环境规模和变更频率。小型环境中，直接把用户加入权限组通常足够；当多个角色需要重复组合相同权限、人员变动频繁，或需要清楚区分业务职责与技术授权时，再采用分层组模型。无论采用哪种方式，都要检查组嵌套后的有效成员关系，避免用户通过其他组意外获得额外权限。

##### 规则 3：优先使用常规权限设置

常规对象权限可通过对象属性中的“安全”选项卡管理；涉及细粒度授权时使用高级权限编辑器。

ADUC 的“安全”选项卡提供常用权限摘要，适合管理较宽泛的对象级权限，例如读取对象或写入属性。这些显示名称是便于管理员操作的权限集合，并不总是一条独立 ACE，也不代表对象的所有底层权限。

当授权要求涉及具体属性、特定子对象类或特殊目录操作时，应使用“高级安全设置”配置对象特定 ACE。例如：

- 允许 Helpdesk 重置用户密码：使用针对用户对象的 Reset Password 扩展权限。
- 允许服务台修改用户的 `telephoneNumber`：使用 Write Property，并将 `ObjectType` 限定为该属性 GUID。
- 授予某个组在 OU 中创建用户的权限：使用 Create Child，并将 ObjectType 限定为 `user` 类。该 ACE 本身不授予创建计算机的权限；主体通过其他 ACE 获得的权限仍需单独检查。
- 允许计算机账户更新自己的 SPN：使用对应的 Validated Write，而不是授予对所有对象的普通 SPN 写入权限。

权限粒度越细，越需要核对访问掩码、对象 GUID、继承范围和受托主体。不能为了避免高级权限界面而用“完全控制”或“写入所有属性”替代精确授权。

需要批量审查或脚本化管理目录 ACL 时，可以使用 `dsacls` 等工具。命令行输出能够帮助管理员检查 ACE 和权限范围，也适合把变更纳入脚本和配置记录；但脚本并不会自动保证权限设计正确，实施前仍应明确目标对象、受托主体、访问权和继承范围。

##### 规则 4：保留合理的权限继承

在 AD 目录树中，父容器上的 ACE 可以按继承标志传播到子 OU、用户和计算机对象。合理使用继承，可以让管理员在一个位置维护一组适用于整个分支的权限，而不必逐个对象配置相同 ACE。

例如，Sales OU 下所有用户都由 Helpdesk 管理电话号码时，可以在 Sales OU 上配置一条针对 `telephoneNumber` 的对象特定 ACE，并将继承范围限定为用户对象。之后在 Sales OU 中创建的新用户对象，其 DACL 也会按继承规则接收该 ACE，使 Helpdesk 获得相应属性写入权限。若把每个用户对象的 ACE 都单独配置，后续新建用户时就必须重复操作，也更容易出现权限不一致。

阻止继承会改变这套管理方式。对象启用继承保护后，不再接收父容器传播下来的继承 ACE；管理员在启用保护时还必须决定保留现有继承 ACE（将其转换为显式 ACE）还是删除它们。这样做会使该对象的权限不再随父容器统一变化，后续需要单独维护。

因此，除非有明确的安全或管理理由，不应随意阻止继承。若确实需要保护某个对象或分支，应记录对象 DN、保护原因、被保留或删除的继承 ACE，以及负责维护该对象权限的团队。还应检查该对象是否依赖父容器提供的管理权限，避免在隔离继承时意外移除必要的运维访问。

##### 规则 5：保留权限变更记录

目录权限问题往往不是某一条 ACE 单独造成的，而是对象默认安全描述符、父容器继承、组成员关系和后续手动修改共同作用的结果。没有变更记录时，管理员很难判断某项权限为何存在、由谁批准，以及它是否仍有业务必要。

**补充说明：权限变更记录**

现代变更管理可将原书对特殊权限变更的记录要求扩展到所有 ACL 和相关架构权限变更。记录内容包括：

- **目标对象**：对象 DN、对象类，以及所在域和 OU。
- **受托主体**：被授权或拒绝的用户/组 SID 和可读名称。
- **权限内容**：允许/拒绝、访问掩码、ObjectType、InheritedObjectType。
- **应用范围**：仅当前对象、子对象类型、继承标志，以及是否启用继承保护。
- **变更依据**：申请人、审批人、变更原因和关联工单。
- **变更记录**：操作时间、执行账户、执行 DC，以及修改前后的安全描述符。

还应记录架构默认安全描述符、属性集成员关系、属性 `searchFlags` 和敏感属性设置的变更，并按照第 17 章的架构变更流程验证复制和缓存状态。这些修改可能影响大量目录对象，不能只记录为某个用户权限的普通调整。

权限设计不是一次性工作。组织结构、应用程序和职责会变化，定期审查权限组成员、组嵌套和 ACL 变更记录，才能发现长期未清理的授权和逐渐扩大的管理范围。

#### 如何规划权限

设计 AD 权限时，不要从“应该创建多少个组”开始，而应先明确组织中的管理任务，再把每项任务转换成可审查的授权要求。建议按以下顺序进行。

**第一步：列出需要管理的对象和操作**

先确定管理范围，例如 Sales OU 中的用户、Workstations OU 中的计算机，或某个专用应用的服务账户。随后写清楚管理人员需要执行的操作：

| 管理任务 | 目标对象 | 所需权限 |
| --- | --- | --- |
| Helpdesk 重置普通用户密码 | Sales OU 中的用户对象 | Reset Password |
| 用户信息维护 | Sales OU 中的用户对象 | 只写入指定属性，例如 `telephoneNumber` |
| 工作站管理员 | Workstations OU 中的计算机对象 | 修改指定计算机属性，或执行明确列出的计算机管理操作 |
| 组管理员 | 指定业务组 | 修改该组的成员关系 |

不要把“管理用户”“管理计算机”作为权限设计的最终描述。这类说法范围太宽，必须进一步拆分为创建对象、删除对象、重置密码、修改属性、修改组成员等具体操作。

**第二步：区分对象权限和属性权限**

确认每项任务究竟需要对整个对象执行操作，还是只需要修改某些属性。例如，Helpdesk 只负责修改电话号码，就不应因此获得用户对象所有属性的写入权限；负责重置密码，也不代表需要修改账户所属组或用户的其他身份信息。

对于属性级授权，应记录属性的 `lDAPDisplayName`、`schemaIDGUID`、Read/Write Property 权限和目标对象类。对于创建或删除子对象的授权，应明确目标子对象类，避免把创建用户的权限扩大为创建任意类型对象。

**第三步：确定授权主体和组结构**

把每项权限分配给专门的安全组，再根据人员职责组合这些权限。小型环境可以让用户直接加入权限组；当多种业务角色需要复用相同权限，或人员职责与技术授权需要分别维护时，可以使用角色组嵌套权限组。

例如：

| 角色组（作为成员） | 接收角色组的权限组 | 最终获得的权限 |
| --- | --- | --- |
| `GG-Sales-Helpdesk` | `GG-Sales-User-ResetPassword` | 重置 Sales OU 普通用户密码 |
| `GG-Sales-User-Maintainers` | `GG-Sales-User-WritePhone` | 修改用户电话号码 |
| `GG-Sales-User-Managers` | 上述两个权限组 | 重置密码并修改电话号码 |

这里的权限组负责与 AD 对象上的 ACE 关联，角色组负责表达人员职责。不要仅为了套用某种组命名模型而增加不必要的嵌套层级；组结构应当让成员关系和实际授权都容易追踪。

**第四步：检查继承范围和已有权限**

确定 ACE 应配置在域、OU 还是具体对象上，并明确它是否需要继承到子 OU、用户或计算机对象。随后检查目标对象的实际 DACL，确认权限没有被继承保护、其他拒绝 ACE 或额外组成员关系改变。

还要检查用户通过其他嵌套组获得的权限，以及哪些主体能够修改委派组的成员关系或 DACL。管理授权组本身也是权限管理的一部分。只检查新建的权限组是不够的，必须查看主体最终的有效组成员关系和目标对象上的全部适用 ACE。

**第五步：记录设计并安排复核**

每项授权至少记录目标 DN、对象类、受托组、具体权限、属性 GUID 或扩展权限 GUID、继承范围、业务负责人和审批依据。实施后，将实际 ACL 与设计清单对照；人员职责或业务系统变化时，再重新评估权限是否仍然必要。

**权限组与分层组模型的比较**

| 直接使用权限组 | 使用角色组与权限组 |
| --- | --- |
| 环境规模较小，职责简单 | 多种角色需要重复组合相同权限 |
| 人员变动少，授权关系容易追踪 | 人员经常调岗，角色与权限需要独立维护 |
| 每个组对应明确、稳定的职责 | 多个业务团队共享相同技术权限 |
| 不需要复杂的组嵌套 | 需要集中管理权限并单独维护人员角色 |

两种组结构均应明确授权依据、具体操作范围及职责变更时的权限撤销路径。

#### 从混乱中建立秩序

接手一个权限结构混乱的 AD 环境时，不要一开始就批量删除 ACE 或重置所有对象权限。首先要弄清楚现有权限为何存在，以及哪些业务或系统仍依赖这些权限。未经分析就清理 ACL，可能导致用户管理、目录同步、身份验证或业务应用出现故障。

建议按以下顺序开展梳理：

**1. 盘点高权限主体和管理入口**

先识别 Domain Admins、Enterprise Admins、Schema Admins、内置运维组，以及组织自定义的委派组。检查直接成员、嵌套成员及通过 `primaryGroupID` 建立的主组关系，确认高权限主体的实际范围。随后检查是否存在直接授予个人账户的 ACE、异常的组嵌套，以及通过 OU 委派获得的管理权限。

**2. 从域根开始，沿目录树逐层检查**

先查看域根对象上的 DACL，再逐个检查其下的 OU 和容器。对于每个分支，记录：

- 对象 DN 和对象类；
- 显式 ACE 与继承 ACE；
- 受托用户或组；
- 允许/拒绝类型、访问掩码和对象特定 GUID；
- 继承来源、应用范围及继承保护状态。

不要只记录 ADUC 中显示的“读取”“写入”或“完全控制”等汇总名称。对于高级委派，必须保留具体属性、扩展权限和子对象类型信息。

**3. 检查关键对象和特殊权限**

在 OU 权限之外，还要检查用户、计算机、组、服务账户和关键目录对象上的显式 ACE。重点识别：

- 直接授予个人账户的管理权限；
- 对用户或计算机对象的属性级写入权限；
- 对组成员关系的修改权限；
- 验证写入（Validated Write）及 Reset Password 等扩展权限；
- 被阻止继承或拥有大量显式 ACE 的对象；
- 与应用程序安装、Exchange 或其他目录集成服务有关的权限。

对受保护账户和对象，还要区分 AdminSDHolder/SDProp 维护的权限与普通 OU 继承权限；这部分将在本章后面的 AdminSDHolder 一节详细说明。

**4. 将现有权限映射回实际管理任务**

与业务负责人和应用程序负责人确认每项权限的用途。例如，某个组拥有整个用户对象的 Write Property，实际工作却只是维护电话号码；这时应评估能否缩小为针对 `telephoneNumber` 的对象特定 ACE。不要仅凭权限名称判断它是否多余，也不要在没有确认依赖关系时直接删除。

**5. 分阶段整理，而不是一次性重建**

先处理明确的个人账户授权，将其迁移到职责清晰的安全组；再拆分过宽的权限组；随后整理重复组和不必要的组嵌套；最后处理继承保护、特殊 ACE 和历史遗留权限。每次变更都应保留原始 ACL、变更原因、审批记录和回退方式，并在变更后检查受影响对象及应用程序。

权限整理的目标不是让目录中 ACE 或组的数量尽可能少，而是让每项授权都有明确的业务用途、清楚的责任主体和可追踪的撤销方式。简化只有在不破坏必要业务功能和安全边界的前提下才有意义。

### 16.5 设计审核方案

权限设计决定哪些主体能够执行目录操作，审核设计则决定哪些操作需要留下可调查的记录。审核方案应从调查目标出发，明确需要监控的对象、主体、操作类型和日志保留范围。

> **警告**：目录审核会增加域控制器的 CPU、存储 I/O 和安全日志写入负载。若在域根或高层容器上对所有主体、所有操作启用广泛 SACL，常见 LDAP 读取和管理操作都可能产生大量事件，导致日志快速增长并增加 DC 资源消耗。审核策略应围绕明确的调查目标设置，优先限制对象范围、主体和操作类型。

审核事件记录在处理相应访问或原始写入请求的域控制器上，而不是在目录分区的每个副本上重复生成。域命名上下文中的对象可以由承载该域可写副本的不同 DC 接收修改请求；事件因此可能分布在这些 DC 的 Security 日志中。配置命名上下文中的许多更改也可能由不同可写 DC 处理；架构命名上下文的架构修改则必须由 Schema Master 接受。目录更新随后会复制到其他 DC，但副本接收更新不会为同一项原始修改再次生成相同的目录服务更改事件。

因此，审核范围越大，事件量和日志收集要求越高。若要获得完整的域或林级视图，应集中收集所有可能处理相关操作的 DC 的 Security 日志，而不能假设每台承载该 NC 副本的 DC 都会记录同一项更改。Microsoft 的 Audit Directory Service Changes 子类别需要在处理操作的域控制器上启用相应审核策略，并在相关目录对象或父容器上配置匹配的 SACL，才能生成相应事件；复制过程本身则由独立的 Directory Service Replication 审核子类别记录。参见 [Microsoft：Audit Directory Service Changes](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-directory-service-changes) 和 [Advanced Audit Policy Configuration](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)。

审核方案适用于以下调查场景：

- 调查未经授权或来源不明的用户属性修改。
- 调查容器中意外创建或删除的对象。
- 追踪目录层次结构的变更。
- 调查异常目录访问及其他安全事件。

除配置目录审核外，组织还可以通过受控的身份预配系统（Provisioning System）集中处理目录变更，减少直接修改目录的入口。例如，可以评估 Microsoft Forefront Identity Manager（FIM，其产品线后来发展为 Microsoft Identity Manager，MIM）、Quest Active Roles Directory Management，或组织自行开发的 Web 管理工具。FIM 是历史产品名称，不应直接作为新部署的产品建议；选择具体平台前，应核对其当前支持生命周期、版本和与目标 AD DS 环境的兼容性。借助受控预配系统，可以集中实现以下功能：

- **集中式日志记录**

  将所有变更请求的相关信息集中记录，便于统一查询。

- **业务规则**

  强制执行命名规范，并限制属性的允许值。

- **触发器**

  在请求某些操作时向不同人员发送通知，例如在向 Active Directory 添加新计算机时通知资产管理组。

- **自定义授权级别**

  按业务职责设置操作限制，例如限定数据管理员每天最多创建五个用户。

- **主动预防**

  目录审核用于发现和调查已经发生的异常操作；预配系统通过业务规则与授权约束预防异常操作，从而减少长期的调查和修复工作。

目录审核通过容器或叶对象上的 SACL 配置。关键安全事件应纳入持续审核基线；针对特定故障的临时审核项可预先定义并通过脚本部署。审核策略在处理请求的 DC 上生效，且相关对象具备匹配的审核 ACE 后，系统才会记录后续符合条件的操作。预配系统的业务日志用于关联申请、审批和执行身份，DC 安全日志则记录目录服务实际处理的操作。

针对预期的调查场景，预先制定审核项规范（Auditing Entry Specification），记录审核主体、目标对象、操作及结果类型。发生异常时，管理员可以依据这些规范迅速部署相应审核规则。

#### 实施审核

Windows Server 2008 引入了更细粒度的 Active Directory 目录服务更改审核能力。与早期系统主要通过通用目录服务访问事件记录访问行为不同，现代 AD DS 可以针对目录对象的创建、删除、移动和属性修改生成不同事件，并在适用情况下记录对象 DN、属性名称以及属性值变更方向。

**目录服务审核子类别**

| 高级审核子类别 | 主要用途 | 常见事件 |
| --- | --- | --- |
| Audit Directory Service Access（审核目录服务访问） | 记录对目录对象执行的访问尝试，是否生成事件取决于匹配的 SACL 和访问结果。适合关注对象/属性读取及访问失败等场景。 | 4662 |
| Audit Directory Service Changes（审核目录服务更改） | 记录目录对象的创建、修改、移动、取消删除和删除等更改操作。主要在域控制器上记录成功更改事件。 | 5136、5137、5138、5139、5141 |

两个子类别分别对应目录访问与目录更改。若要知道“谁尝试读取某个对象或属性”，应考虑 Directory Service Access 和对应的 SACL；若要知道“谁修改了对象、改了哪个属性”，通常应使用 Directory Service Changes，并为目标对象配置相应的更改审核 ACE。Directory Service Changes 子类别本身不提供失败审核事件；若要调查访问被拒绝的尝试，应检查 Directory Service Access 的配置和事件。

**常见目录服务更改事件**

| 事件 ID | 操作 | 说明 |
| --- | --- | --- |
| 5136 | 修改 | 目录对象的属性被修改。对单值属性的替换可能产生 Value Deleted 与 Value Added 两条记录，可通过 Operation Correlation ID 关联。 |
| 5137 | 创建 | 在父对象下创建目录对象。审核规则通常配置在父对象上，并匹配相应的创建子对象操作。 |
| 5138 | 取消删除 | 已删除的目录对象被恢复。 |
| 5139 | 移动 | 目录对象被移动到新的父容器。 |
| 5141 | 删除 | 目录对象被删除。 |

图 16-16 展示了属性更改审核事件的示例。

![Attribute change audit](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663518.webp)

图 16-16. 属性更改审核

这些事件不是只要打开组策略就会自动覆盖整个目录。它们仍要求对象或父容器上存在与操作相匹配的 SACL；部分对象或属性还可能受架构审核设置影响。事件通常只记录在执行原始写入的域控制器上。目录更改随后会复制到其他 DC，但不能因此假定每台 DC 都会为同一项复制更改生成一份相同的 5136 事件。

Windows Server 2003 及更早版本常见的目录服务访问事件 ID 566，在后续系统中由 4662 等事件模型承接。分析旧系统资料时，要留意事件编号和审核机制的版本差异。

**启用审核的基本步骤**

1. **启用相应的高级审核策略。** 在应用于域控制器的 GPO 中，进入“计算机配置\策略\Windows 设置\安全设置\高级审核策略配置\系统审核策略\DS 访问”，根据目标分别启用“审核目录服务访问”或“审核目录服务更改”。目录服务更改审核通常启用“成功”；不要为了它配置不存在的失败事件。
2. **配置目标对象的 SACL。** 在需要监控的对象或父容器上添加审核 ACE，选择要审核的主体、操作类型、成功/失败，以及适当的继承范围。监控属性修改时，应把审核范围限制到目标属性或属性集；监控对象创建、删除时，则应在正确的父对象/对象类范围配置相应审核项。
3. **确认事件是否符合预期。** 在执行测试变更的域控制器上检查 Security 日志，核对事件 ID、对象 DN、对象类、属性的 LDAP 显示名称、操作类型和相关性 ID。多属性修改可能产生多条事件，应通过对象 GUID 和相关性 ID 还原同一操作。
4. **规划日志收集与保留。** 目录更改发生在哪台 DC，原始事件通常就记录在哪台 DC。若要形成全域视图，需要集中收集各 DC 的安全日志，并考虑日志容量、保留期和事件转发延迟。

**限制特定属性的更改审核**

可以通过属性架构对象的 `searchFlags` 控制某些属性是否参与值更改审核。用于禁止该属性值更改审核的标志是 `fNEVERVALUEAUDIT`，数值为 `0x100`（十进制 256）。这是 `searchFlags` 的位标志，不是 `systemFlags`。

下面示例使用 AdFind 查询 `info` 属性当前的 `searchFlags`，再用 AdMod 清除或设置 `0x100` 位。清除该位表示允许该属性参与适用的值更改审核；设置该位则禁止对该属性值生成相应的更改审核记录。

清除 `fNEVERVALUEAUDIT`，允许审核 `info` 属性值的更改：

```text
adfind -sc s:info searchFlags -adcsv | admod searchFlags::{{.:CLR:256}} -upto 1
```

设置 `fNEVERVALUEAUDIT`，不审核 `info` 属性值的更改：

```text
adfind -sc s:info searchFlags -adcsv | admod searchFlags::{{.:SET:256}} -upto 1
```

修改 Schema 分区中的属性定义需要具备相应的架构修改权限，通常由 Schema Admins 成员执行。由于 Schema 变更会复制到整个林，并影响所有使用该属性的对象和域控制器，实施前应确认变更目的、当前 `searchFlags` 位值及回退方案。不要覆盖整个 `searchFlags` 值；示例中的 SET/CLR 操作只修改指定的 256 位，保留其他标志。

参考：[Microsoft Learn：Advanced Audit Policy Configuration](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)、[Audit Directory Service Access](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-directory-service-access)、[Audit Directory Service Changes](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-directory-service-changes)、[Event 5136](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-5136)、[Search-Flags attribute](https://learn.microsoft.com/en-us/windows/win32/adschema/a-searchflags)。

#### 跟踪上次交互式登录信息

Active Directory 的交互式登录统计信息功能通过用户对象上的四项目录属性，记录上次成功交互式登录时间、上次失败交互式登录时间及相关失败次数。这四项属性不记录客户端计算机名称。它们与用于近似判断账户近期登录活动的 `lastLogonTimestamp` 不同：后者通过更新间隔减少复制负载，不用于展示逐次的交互式登录统计信息；前者在适用的登录操作发生时更新，并通过目录复制传播。

此功能针对受支持 Windows 客户端的交互式登录，不是对网络登录、服务登录或所有 Kerberos 票据请求的通用计数。对于域账户，域功能级别必须达到 Windows Server 2008 或更高；用于存储和显示登录统计信息的配置还需分别在域控制器和客户端生效。这里的功能级别是域功能级别（DFL），不是林功能级别（FFL）或客户端操作系统版本。

该功能对应的注册表值为 `DisplayLastLogonInfo`，类型为 `REG_DWORD`，位于 `HKLM\Software\Microsoft\Windows\CurrentVersion\Policies\System`。在域控制器上将该值设置为 `1`，用于启用登录统计信息的存储；在客户端上将该值设置为 `1`，用于在交互式登录期间显示统计信息，如图 16-17 所示。

![Displaying last interactive logon statistics](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663519.png.webp)


图 16-17. 显示上次交互式登录统计信息

在域环境中，宜通过组策略统一配置该功能。策略路径为“计算机配置\策略\管理模板\Windows 组件\Windows 登录选项”（Computer Configuration\Policies\Administrative Templates\Windows Components\Windows Logon Options）。启用“在用户登录期间显示有关以前登录的信息”（Display information about previous logons during user logon），并分别确保该策略在域控制器和客户端上生效。

如果客户端已启用此策略，但用户所在域的功能级别低于 Windows Server 2008，或处理认证的域控制器未启用相应功能，客户端可能因无法取得所需统计信息而拒绝登录，如图 16-18 所示。因此应先验证域控制器端配置，再向客户端部署策略。

![Last interactive logon statistics failure](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663520.png.webp)

图 16-18. 上次交互式登录统计信息失败

目录中使用以下四个属性来提供此附加登录信息功能：

- **`msDS-LastSuccessfulInteractiveLogonTime`**

  记录用户上次成功交互式登录的时间。

- **`msDS-LastFailedInteractiveLogonTime`**

  记录用户上次失败交互式登录的时间。

- **`msDS-FailedInteractiveLogonCount`**

  记录该功能启用后累计的交互式登录失败次数。

- **`msDS-FailedInteractiveLogonCountAtLastSuccessfulLogon`**

  这是截至上次成功交互式登录时记录的失败登录累计次数。它与当前累计失败次数的差值可反映该统计状态下自上次成功登录以来的失败次数。两个计数均为系统维护的单值属性（systemOnly），跨 DC 比较时应考虑复制状态。参见 [MS-ADA2 §2.323](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/08610403-9716-4b81-b4fc-7d9841843db2) 和 [§2.324](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/afc5fd06-9212-43ac-861e-a73179a20730)。

与 `lastLogonTimestamp` 属性不同，这四项交互式登录统计属性没有 `msDS-LogonTimeSyncInterval` 规定的延迟更新机制。这些属性的更新按照目录复制机制传播，传播延迟取决于复制拓扑、调度及复制健康状况。在繁忙的域中，相关属性每天可能产生数千次更新。由于各 DC 的副本状态可能暂时不同，客户端显示的统计信息不一定反映全域最新状态。

> **RODC 环境的限制**：RODC 不作为普通目录更改的出站复制源，但这不意味着由 RODC 处理的身份验证只能产生本地统计更新。早期 Windows Server 的实测资料显示，成功登录相关统计可仅在 RODC 本地更新，而失败登录相关统计也可能在可写 DC 上更新。应结合目标系统版本、实际认证路径及各 DC 的属性值和复制元数据验证，不能将四项属性一概视为仅在 RODC 本地更新。交互式登录统计也不能替代集中收集各 DC 的安全审核日志。另需区分 `lastLogonTimestamp`：其 RODC 转发更新机制由 [MS-SAMS §3.2.4.6](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sams/61916f3d-7843-40cb-a2a5-bb5cdd5367b2) 定义，并非上述四项属性的更新规则。早期实现观察参见 [Interactive logon information (2010)](https://jimmytheswede.blogspot.com/2010/12/interactive-logon-information.html)。

**历史背景与部署评估**：上次交互式登录统计功能与通用标准（Common Criteria）的安全要求有关。部署时应根据合规要求、登录提示需求、目录复制负载和客户端兼容性进行评估。多站点环境应先验证复制延迟及登录行为，再扩大策略应用范围。

### 16.6 Active Directory 实际委派示例

本节通过三个目录委派案例，说明如何根据业务访问需求确定属性权限、授权对象范围和 ACE 继承方式。每个案例先核对权限来源，再选择影响范围最小的更改；最终授权由目标对象的实际 DACL 和适用的目录权限规则决定。

#### 限制指定组读取 OU 内用户的个人信息

Hardware Support Staff OU 包含负责计算机维修的内部支持人员。服务台向报修用户提供工程师姓名和预计到达时间，但部分用户通过目录查询工程师的手机或寻呼机号码，绕过服务台直接联系工程师。管理层要求保留姓名查询功能，同时限制联系方式的读取范围。

本例首先检查工程师用户对象的 DACL，确定 `pager` 和 `mobile` 的读取权限来源。案例环境中，Pre-Windows 2000 Compatible Access 组通过继承 ACE 获得广泛的 Read Property（RP）权限，Authenticated Users 则通过显式属性集 ACE 获得读取权限。

两个属性在案例中的 `attributeSecurityGUID` 均为 `{77B5B886-944A-11D1-AEBD-0000F80367C1}`。通过配置命名上下文的 `CN=Extended-Rights` 容器查询对应的 `rightsGuid`，可确定其属于个人信息属性集（Personal Information Property Set）。实施时应以目标林的架构和实际 DACL 为准。

在 Hardware Support Staff 下创建 Engineers 子 OU，并将工程师用户对象移入其中，可集中管理这一范围内的对象。针对两个属性的读取限制，有以下四种方案：

1. 从个人信息属性集中删除 `pager` 和 `mobile` 属性。
2. 更改用户对象类（`user`）的 `defaultSecurityDescriptor`，影响以后创建的用户对象的默认权限。
3. 从每个工程师对象中删除个人信息属性集的允许 ACE，并为 `mobile` 和 `pager` 属性添加继承的拒绝 ACE。
4. 在每个工程师对象上为 `mobile` 和 `pager` 属性添加显式拒绝 ACE。

选项 1 修改属性的林级架构定义，会影响其他组织单位和应用程序对个人信息属性集的权限解释；选项 2 修改 `user` 类的创建默认安全描述符，影响新建用户对象，但不会自动修改已有用户的 DACL。这两种操作都超出了只限制 Engineers OU 内两个属性的目标范围，不作为本例的实施方案。

选项 3 删除的是个人信息属性集的广泛读取 ACE，不只影响 `mobile` 与 `pager`，还会影响该属性集中的其他属性。属性集成员由架构定义决定，不能把某个历史默认林中的属性数量当成所有环境的固定值。

还需要检查其他允许读取的 ACE，包括对 `Pre-Windows 2000 Compatible Access` 等组授予的广泛权限，以及通过嵌套组成员关系取得的读取权。删除一条个人信息属性集 ACE，并不保证调用者不能通过其他 ACE 读取目标属性。添加拒绝 ACE 时必须核对受托主体（Trustee）、属性 GUID 以及显式 ACE 与继承 ACE 的排列顺序，确保拒绝范围不会覆盖有正当业务访问需求的人员。改变历史兼容组成员会影响其他目录读取行为，因此不能依赖该组未来的成员状态维持本例的授权边界。

本例优先采用选项 4：在 Engineers OU 内的用户对象上配置针对 `pager` 和 `mobile` 的对象特定拒绝 ACE，将受托主体限定为不应读取这些字段的用户组。这样不必修改全林属性集或 `user` 类默认安全描述符。应检查实际对象 DACL 中显式拒绝与现有允许 ACE 的顺序和效果。新用户创建、对象移入或移出 OU 时，由受控预配流程应用或清理相应对象级规则，避免授权配置随对象生命周期发生偏差。

机密属性标志位于属性的架构定义中，影响林内使用该属性的所有对象，不适合只限制 Engineers OU 内两个字段的读取。带有 `FLAG_SCHEMA_BASE_OBJECT` 标志的基础架构属性也不能通过此标志实现机密读取检查。本例的授权边界应由目标用户对象的 DACL 实现，而不是修改内置属性的林级语义。

#### 仅允许特定用户组访问新发布的资源

财务部门创建了名为 *Budget_Details* 的共享，并在目录中发布了表示该共享的卷对象（Volume Object）。共享文件的 SMB 共享权限与 NTFS DACL 已限制实际文件访问，但目录中的卷对象仍可被不属于 Finance 组的主体读取。财务部门希望同时限制该目录对象的可见性。

先检查卷对象自身的 DACL、继承来源和可能通过其他组取得的读取权限。如果在该具体对象上，`Authenticated Users` 的通用读取 ACE 是造成非 Finance 成员可见的授权来源，可移除或收紧这条 ACE，再向 Finance 安全组授予所需的目录对象读取权限。权限应限定在该卷对象，不应为了隐藏一个发布项而修改整棵目录树的通用读取规则。

**补充原理：对象可见性与属性读取**

Read Property 权限控制属性值的读取。目录对象能否被枚举则由另一组权限决定：在默认模式下，父容器的 List Contents（List Children）权限控制其子对象的可见性。若需隐藏整个发布项，可将其放入专用容器，并限制该容器的 List Contents 权限。启用 List Object 模式（dSHeuristics 第三个字符为 1）后，主体在缺少父容器 List Contents 权限时，仍可凭父容器和目标对象上的 List Object 权限发现该对象。该模式属于林级设置，会增加访问检查开销，不宜仅为单个发布项而启用。参见 [MS-ADTS §5.1.3.3.6](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/4a7705f7-c61e-4020-86a7-41a44fb233e5)。

目录对象的 ACL 不会替代共享权限或 NTFS DACL；即使目录对象不可见，知道共享 UNC 路径的客户端仍需由文件服务器独立执行共享和文件访问检查。

![SMB 共享权限与 NTFS 文件访问权限的两层检查](./image/diagrams/smb-share-ntfs-access-check.svg)

*补充示意图：通过 SMB 访问文件时，共享权限与 NTFS 对象权限分别限制最终可执行的操作。这里的目录对象可见性是另一项独立检查；Kerberos 认证成功本身并不授予共享或文件访问权。*

#### 使用机密属性限制身份编号的读取范围

本例使用自定义身份编号属性说明机密属性授权。实际部署应先评估数据最小化要求，优先考虑由专用人事系统保存敏感编号；确有目录存储需求时，再限定 HR 指定人员的读取权限。本例的自定义字段需要先完成架构定义与访问控制设计，再写入实际业务数据。

创建自定义 `attributeSchema` 属性后，应保留其 `searchFlags` 原有位，并通过按位或运算设置 `fCONFIDENTIAL`（`0x80`），而不是把整个 `searchFlags` 数值直接覆盖为 128。AD DS 对机密属性执行普通 `Read Property` 和额外 `Control Access` 两项检查。应创建 *HR-Confidential* 安全组，在包含相关用户对象的适当 OU 或域根上配置可继承的对象特定 ACE，为该组授予目标属性的 `Read Property` 和 `Control Access`，并用 `InheritedObjectType` 将继承目标限定为需要的用户类。还应检查该属性是否通过属性集或对象上其他 ACE 向非 HR 主体提供了相同权限，避免授权范围超出预期。参见 [Microsoft KB 922836：机密属性访问检查](https://learn.microsoft.com/troubleshoot/windows-server/windows-security/mark-attribute-as-confidential)。该文档中的 Windows Server 2003 工具限制属于历史背景。

这种配置控制的是普通目录读取权限，其保密边界取决于目录管理权限与数据读取权限之间的隔离程度。域管理员或其他能修改目标对象安全描述符、架构权限及相关授权配置的特权主体，可以改变自身可执行的读取操作。如果安全要求是不允许域级特权管理员接触明文编号，应将明文保存在不受该域管理员控制的专用系统，或采用密钥和解密权限与域管理职责隔离的加密方案，而不能仅在 AD DS DACL 中对域管理员添加拒绝 ACE。

### 16.7 AdminSDHolder 与受保护对象

Active Directory 需要防止普通 OU 管理委派意外影响域内高权限账户和组。假设 Helpdesk 被授权重置某个 OU 中普通用户的密码，如果域管理员账户也像普通用户一样继承该 OU 的权限，Helpdesk 的委派范围就可能意外扩展到域级管理账户。AdminSDHolder 机制通过维护受保护对象的权限模板，将这些对象与普通 OU 的继承式管理委派隔离。

**AdminSDHolder 是权限模板对象**

每个 AD 域的 System 容器中都有一个特殊对象：

`CN=AdminSDHolder,CN=System,<domain DN>`

该对象的 `nTSecurityDescriptor` 保存受保护账户和组使用的安全描述符模板。AdminSDHolder 对象自身的权限继承默认关闭，使模板不受父容器继承权限变化的影响。

**受保护账户的周期性模板维护**

SDProp（Security Descriptor Propagator）默认每隔 60 分钟在该域 PDC Emulator 所在的域控制器上运行。它枚举当前域中属于受保护范围的安全主体，将其安全描述符与 AdminSDHolder 模板进行比较；如果需要修正，就把模板中的安全描述符应用到受保护对象，并禁用该对象的 DACL 继承。

Microsoft 管理文档中的 SDProp 在此指 AdminSDHolder 的周期性保护任务，负责维护受保护主体的模板权限。普通安全描述符传播机制则在父对象安全描述符发生变化时重新计算子对象的继承权限。两者的触发条件和作用范围不同：前者依据受保护主体范围维护模板权限，后者依据目录树及 ACE 继承规则传播安全描述符。普通继承传播不会因为对象的 `adminCount` 为 1 而自动停止；DACL 的继承保护由安全描述符控制位决定。

因此，AdminSDHolder 和 SDProp 的分工是：

- AdminSDHolder：保存受保护对象应采用的权限模板。
- SDProp：识别受保护对象，并定期将模板权限应用到这些对象。
- 受保护对象：保存应用后的安全描述符，并关闭来自父 OU 的 DACL 继承。

![AdminSDHolder 与 SDProp 的关系](./image/diagrams/adminsdholder-sdprop.svg)

*补充示意图：AdminSDHolder 保存权限模板，SDProp 周期性维护受保护对象；adminCount=1 仅为辅助线索。*

这也解释了为什么管理员直接在某个受保护账户上添加的 ACE，之后可能被 SDProp 按模板移除。若需要调整受保护对象的通用权限，应评估并修改该域的 AdminSDHolder 模板，而不是只修改某个成员对象。

**受保护账户和组的范围**

Microsoft 当前列出的受保护账户和组包括：

- Account Operators
- Administrator
- Administrators
- Backup Operators
- Domain Admins
- Domain Controllers
- Enterprise Admins
- Enterprise Key Admins
- Key Admins
- krbtgt
- Print Operators
- Read-only Domain Controllers
- Replicator
- Schema Admins
- Server Operators

保护范围包括指定的内置账户、受保护组对象本身，以及符合保护规则的直接和传递成员。上述清单包含不同系统版本引入的组，并非每个域都存在全部列出的对象。检查时必须考虑嵌套组成员关系，不能只查看用户的直接组成员列表。Microsoft 的受保护组清单和协议定义会随 Windows Server 版本演进，应以目标环境对应的官方文档为准。

**adminCount 的作用与局限**

周期性保护任务根据受保护主体及其成员关系确定保护范围，而不是根据 `adminCount` 选择对象。受保护对象通常会将 `adminCount` 设置为 `1`，但这个属性只是保护状态的辅助线索。成员关系检查应考虑直接成员、嵌套组以及主组关系；不能仅凭用户对象的 `memberOf` 属性判断，因为该属性不包含主组，也不直接列出全部传递组成员关系。

用户退出受保护范围后，AD DS 不会自动清除 `adminCount` 的遗留值，也不会自动恢复 DACL 继承。此时对象可能已经不再被 SDProp 维护，但仍保留继承保护标志和旧的安全描述符。因此：

- `adminCount=1` 不足以证明对象当前仍属于受保护组。
- `adminCount` 缺失或为 0，也不能代替对实际组成员关系和 ACL 的检查。
- 清理遗留对象时，先确认其不再直接或传递属于任何受保护组，也不属于独立受保护的内置账户。随后比较当前 DACL 与目标 OU 的授权基线，处理遗留的显式 ACE，恢复继承，并按组织基线处理 `adminCount`。恢复继承本身不会删除旧模板留下的显式 ACE。

因此，保护范围决定对象是否继续接受模板维护，DACL 继承状态决定对象是否接收父容器的可继承 ACE。修改 `adminCount` 本身不会改变这两项机制。

**受保护账户的权限变更排查**

假设管理员在某个域管理员账户上手动添加了一条允许 Helpdesk 重置密码的 ACE。如果该 ACE 使账户的 DACL 与 AdminSDHolder 模板不一致，下一次周期性保护任务将按模板修正 DACL。

正确的处理顺序是：

1. 确认该账户是否属于受保护组，包含通过嵌套组形成的传递成员关系。
2. 检查该域的 AdminSDHolder 对象当前 DACL。
3. 判断是否真的有业务需求让某个主体管理受保护账户。
4. 如果确有需求，评估修改 AdminSDHolder 模板的全域影响，并按变更流程审批。
5. 如果只是普通 Helpdesk 任务，应优先使用独立的日常管理账户和普通用户 OU 委派，不要把普通管理权限扩展到高权限账户。

**SDProp 的执行频率**

SDProp 默认每 60 分钟运行一次。可以在持有该域 PDC Emulator 角色的域控制器上，通过以下注册表值调整间隔：

- 路径：`HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters`
- 名称：`AdminSDProtectFrequency`
- 类型：`REG_DWORD`
- 范围：60 至 7200 秒
- 默认：未设置该值时为 3600 秒（60 分钟）

生产环境通常保留默认间隔；调整频率属于 PDC Emulator 的本地配置，角色转移后应检查新角色持有者的设置。缩短间隔会增加域控制器 LSASS 的处理负载，适合在受控测试环境中验证模板维护行为。

**手动触发 SDProp**

修改 AdminSDHolder 模板后，如果需要立即验证受保护对象是否应用了新权限，可以在持有该域 PDC Emulator 角色的域控制器上手动触发保护操作。

使用 LDP 时，先连接并绑定到该 PDC Emulator，然后打开“浏览”→“修改”对话框。将 DN 留空（表示修改 RootDSE），添加操作属性 `RunProtectAdminGroupsTask`，值为 `1`，然后执行 LDAP Modify。该请求必须由拥有域根 `Run-Protect-Admin-Groups-Task` 控制访问权的账户执行；只有发往 PDC FSMO 角色所有者的修改才会触发操作。LDP 的具体界面步骤见图 16-19。

![LDP attribute Modify dialog](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663521.webp)

图 16-19. LDP 属性修改对话框

**排除部分内置操作员组**

AD DS 允许通过配置命名上下文中的 `CN=Directory Service,CN=Windows NT,CN=Services` 对象的 `dsHeuristics` 属性，将以下四个操作员组及其成员排除在 AdminSDHolder 保护操作之外：

- Account Operators
- Server Operators
- Print Operators
- Backup Operators

该设置使用 `dsHeuristics` 第 16 个字符（从 1 开始计数）表示的十六进制掩码 `dwAdminSDExMask`。各位含义如下：

| 掩码位 | 十六进制值 | 被排除的组 |
| --- | ---: | --- |
| bit 0 | `1` | Account Operators |
| bit 1 | `2` | Server Operators |
| bit 2 | `4` | Print Operators |
| bit 3 | `8` | Backup Operators |

例如，`3` 表示同时排除 Account Operators 和 Server Operators；`c` 表示同时排除 Print Operators 和 Backup Operators；`f` 表示排除上述四个组。该排除只影响这四个组对应的保护范围；如果某个主体同时属于其他未排除的受保护组，它仍然受到保护。

`dsHeuristics` 是林范围的配置属性，且同一字符串中的其他字符控制其他目录服务行为。修改前必须读取并保存完整现有值，只修改第 16 个字符，保留其他字符。不要把示例字符串直接覆盖到已有属性上。若属性原先不存在，必须按照 Microsoft 文档规定的字符串长度和字符位置建立值；不熟悉该属性其他位置含义时，不应为了排除某个组而直接修改它。

排除设置会改变相应操作员组及其成员的保护范围。生产环境通常保留默认保护范围；确需调整时，应评估权限继承与委派的影响，并履行变更审批流程。

参考：[Microsoft Learn：Appendix C - Protected Accounts and Groups in Active Directory](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory)、[MS-ADTS：AdminSDHolder](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/dd3d29f3-8e1e-4e8c-a210-9eaef3abd628)、[MS-ADTS：Configurable State / dwAdminSDExMask](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/50097362-ede5-40fa-973e-8d65e782e384)、[MS-ADTS：runProtectAdminGroupsTask](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f9dbd527-5594-4d27-be4b-ec16d23136e6)。

### 16.8 动态访问控制（Dynamic Access Control，DAC）

传统 Windows 文件访问控制主要依赖用户和组的 SID。假设财务部门的一份文件只能由“财务部员工”中的“经理”读取，传统做法通常需要创建一个“财务经理”组，再把符合条件的用户加入该组。若组织还要区分地区、雇佣类型、数据级别和设备归属，权限组合会越来越多，组成员关系也需要持续维护。

动态访问控制（DAC）为文件服务器增加了基于声明和资源属性的授权方式。它在 NTFS DACL 的访问检查基础上增加可集中管理的条件规则。授权条件可以同时引用：

- **用户声明（User Claims）**：描述用户的属性，例如部门、员工类型、工作地点或安全级别。
- **设备声明（Device Claims）**：描述发起访问的计算机，例如设备是否属于受管理的公司设备。
- **资源属性（Resource Properties）**：描述文件或文件夹，例如数据类别、机密级别或是否包含个人身份信息。
- **组成员关系**：继续使用用户或设备所属安全组作为授权条件。

这些信息可以组合成条件表达式。例如，允许访问某份财务文件的条件可以是：

`用户属于 Finance 组 AND 用户类型为 FullTime AND 设备属于受管理设备`

若文件本身还标记为高敏感级别，规则也可以把资源属性纳入条件。这样，管理员不必为每一种属性组合都创建一个新组。

**声明的来源与传递**

声明（Claim）是由 Windows 身份验证和授权机制携带的属性-值信息。AD 中的用户属性可以作为声明来源，但并不是所有 AD 属性都会自动进入用户令牌。管理员需要创建声明类型，指定从哪个目录属性取值，并通过域控制器的 KDC、Kerberos PAC 和 Windows 安全组件将适用的声明传递到资源服务器。

对于用户声明，文件服务器在处理 Kerberos 身份时，会使用票据及其 PAC 中的授权数据建立本机安全上下文。设备声明则依赖复合身份验证（Compound Authentication）：用户身份与客户端设备身份共同参与服务票据和资源访问检查。服务票据、PAC、声明和 Windows Access Token 属于不同层次，不能将它们视为同一个对象。

当客户端不支持传递用户声明，或文件服务器建立的网络访问令牌缺少所需声明时，文件服务器可在账户域存在支持声明的 DC 且安全策略允许的条件下，使用 Kerberos S4U2Self 从该 DC 获取包含用户声明的授权材料，并在本机建立相应的声明感知访问令牌。这不表示 DC 会把 Windows Access Token 作为网络协议对象直接发送给文件服务器。

Windows 文件服务器通过“Microsoft network server: Attempt S4U2Self to obtain claim information”安全选项控制这一回退路径：默认/自动模式根据是否需要声明决定是否请求；禁用时不发起该请求。如果仅在文件夹的本地条件 DACL 中使用用户声明，而没有依赖包含声明的中央访问策略，应将该选项明确设置为 Enabled，避免自动判断未识别出这些本地规则。参见 [Microsoft：Attempt S4U2Self to obtain claim information](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/microsoft-network-server-attempt-s4u2self-to-obtain-claim-information)、[MS-SFU：S4U2Self](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/02636893-7a1f-4357-af9a-b672e3e3de13)。

声明具有身份验证上下文的生命周期。目录属性发生修改后，已经签发的 Kerberos 票据及已经建立的访问令牌不会因此自动更新。验证新的授权结果时，需要确认服务使用了包含最新授权数据的身份验证上下文，而不能仅检查 AD 中的属性值。

设备声明还可以通过复合身份验证参与资源访问判断。例如，组织可以要求访问敏感文件的用户必须从受管理的公司计算机发起连接。此时，授权条件不只检查用户是谁，还会检查请求来自哪台设备。

文件和文件夹本身也可以具有资源属性。这些属性可由管理员手动分类，也可以由文件分类基础结构（File Classification Infrastructure，FCI）等机制根据文件内容或位置进行分类。DAC 由此在同一授权模型中结合用户身份、设备身份和资源属性。

**DAC 的组成部分**

| 组件 | 解决的问题 | 主要配置位置 |
| --- | --- | --- |
| 声明类型（Claim Type） | 哪个用户或设备属性可以作为授权条件？ | ADAC 的 Dynamic Access Control |
| 资源属性（Resource Property） | 文件或文件夹具有哪些分类信息？ | ADAC 的 Resource Properties |
| 中央访问规则（Central Access Rule） | 什么用户、设备和资源条件满足时，允许或拒绝访问？ | ADAC 的 Central Access Rules |
| 中央访问策略（Central Access Policy） | 哪些中央访问规则作为一组策略发布？ | ADAC 的 Central Access Policies |
| 组策略部署 | 哪些文件服务器可以使用这些中央访问策略？ | GPMC / GPO |
| 文件夹应用 | 哪个文件夹树实际应用哪项中央访问策略？ | 文件服务器的高级安全设置 |

中央访问策略的生效范围由文件服务器上的策略应用设置确定。策略需要先发布到文件服务器，再明确应用到目标文件夹；对于依赖特定资源属性值的规则，还应在文件或文件夹上设置相应属性；属性缺失时的结果取决于条件表达式。

DAC 的部署横跨 AD、Kerberos、组策略和文件服务器。本节重点解释 AD 侧的声明与策略对象，以及它们如何与文件服务器授权衔接；文件服务器的完整分类和存储治理方案不在本节展开。

#### 为动态访问控制配置 Active Directory

DAC 可以从较简单的组条件开始使用，不必一开始就配置用户声明或资源分类。例如，自 Windows Server 2012 起，支持 DAC 的 Windows 文件服务器可以在访问控制表达式中组合组成员关系，用 AND、OR 等逻辑判断用户是否属于指定的多个组。

当授权条件需要引用用户或设备属性时，就需要在 AD 中配置声明类型，并通过组策略启用 KDC 对声明和复合身份验证的支持。若还要依据文件自身属性授权，可配置资源属性并在本地条件 DACL 中引用；需要集中施加企业级授权约束时，再配置中央访问规则和中央访问策略，并将策略发布到文件服务器。条件 ACE 并不以 CAP 为前提。条件表达式与本地访问检查机制参见《Windows Security Internals》第 2 卷第 7 章。

ADAC 的 Dynamic Access Control 节点集中管理声明类型、资源属性、中央访问规则和中央访问策略。跨林信任场景中的声明转换则需要额外配置信任属性和声明转换策略，不能只靠创建声明类型完成。声明类型的定义属于林范围；外部林中的同名声明并不天然具有相同的授权语义。跨林信任上的出站和入站声明转换规则及其默认行为，参见第 2 卷第 10 章；AD FS 的声明转换规则则属于另一套令牌处理机制，参见第 5 卷第 21 章。

##### 配置声明类型（Claim Type）

声明类型（Claim Type）定义一类可用于访问控制判断的声明，并指定声明值从哪里取得。对于用户声明，来源通常是 AD 用户对象上的某个属性；对于设备声明，来源则是计算机对象或设备身份相关属性。声明类型定义属性来源、值类型及其表示方式，不会自动把该属性值写入每个用户的访问令牌。声明来源属性的写入权限也是授权设计的一部分：如果受访问限制的主体可以自行修改决定其授权结果的目录属性，则后续签发的声明可能反映该主体自行选择的值。因此应结合第 16 章属性级委派和第 17 章架构设计，检查声明来源属性的有效写入权限。

例如，组织希望根据员工类型限制文件访问，可以创建名为 `Employee Type` 的声明类型，并将其来源映射到用户对象的 `employeeType` 属性。用户对象中存储的值，例如 `FullTime`、`Contractor` 或 `Vendor`，会成为声明值，供后续访问规则使用。

在 ADAC 中，打开 *Dynamic Access Control → Claim Types*，创建新的声明类型，并选择适用的用户或设备属性。图 16-20 展示了以 `employeeType` 创建 Employee Type 声明类型的示例。

![Creating the Employee Type claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663522.webp)

图 16-20. 创建 Employee Type 声明

**声明类型的建议值**

如果属性通常只使用一组固定值，可以为声明类型配置建议值（Suggested Values）。例如，为 Employee Type 声明添加 `FullTime`、`Contractor` 和 `Vendor`。其中 Value 是实际写入 AD 属性、并参与条件比较的值；Display Name 是管理界面向管理员显示的名称。二者可以不同，但访问规则比较的是实际值，不是显示名称。

图 16-21 展示了为声明添加建议值的过程。

![Adding a suggested value for a claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663523.webp)

图 16-21. 为声明添加建议值

建议值主要帮助管理员在 ACL 或中央访问规则编辑器中选择一致的值。它不会自动验证用户对象属性，也不会阻止管理员或预配系统写入列表之外的值。如果组织要求属性只能使用固定值，还需要通过身份预配流程、管理应用或目录写入控制来保证数据质量。

**声明值格式与授权规则**

声明类型建立后，文件访问规则可能会直接比较声明值。例如，规则要求 `Employee Type = FullTime`。如果人力资源系统原先写入 `FullTime`，后来改为 `Full-Time`，用户对象中的属性虽然只是格式变化，但要求声明值等于旧值的访问条件将在使用新声明值时停止匹配。

因此，在把属性发布为声明之前，应与属性数据的来源系统所有者约定：

- 属性由哪个系统维护，谁负责修改；
- 属性值的允许集合、大小写和格式；
- 值发生变化时，哪些中央访问规则和文件服务器 ACL 需要同步更新；
- 测试与回退方式。

如果属性值由 HR 系统同步到 AD，AD 团队不能单独修改值格式而不通知 HR 和文件服务器团队。声明类型把目录属性转化为授权条件，属性值的含义和格式就成为安全策略的一部分。

##### 配置中央访问策略（Central Access Policy）

中央访问策略（CAP）用于把一组中央访问规则集中发布到文件服务器，并在指定文件或文件夹上应用。它适合组织需要统一执行数据访问要求的场景，例如：包含个人身份信息（Personally Identifiable Information，PII）且被标记为“中等”或更高影响级别的文件，只允许符合条件的全职员工访问。

理解 CAP 时，需要区分四个对象：

- **资源属性（Resource Property）**：描述文件或文件夹，例如是否包含 PII、数据影响级别。
- **中央访问规则（Central Access Rule）**：定义哪些资源符合规则，以及符合条件时应采用什么访问条件。
- **中央访问策略（Central Access Policy）**：将一个或多个中央访问规则组织成可发布的策略集合。
- **文件/文件夹上的策略应用**：指定具体哪些文件系统对象受该 CAP 约束。

**第一步：启用并配置资源属性**

在 ADAC 的 Dynamic Access Control → Resource Properties 中，启用组织需要的资源属性。Windows Server 提供了一些内置资源属性，例如 PII 分类；管理员也可以创建自定义资源属性。资源属性用于描述文件和文件夹，后续由文件服务器上的访问规则读取。

启用资源属性并不会自动扫描文件内容或给文件打标签。要让规则能够依据资源属性作出判断，必须通过文件分类基础结构（FCI）、自动分类任务或管理员手动分类，将相应属性和值写入目标文件或文件夹。

**第二步：创建中央访问规则**

在 ADAC 的 Central Access Rules 中创建规则。规则包含两个核心部分：

1. **目标资源条件（Target Resource）**：判断哪些文件或文件夹属于规则范围，例如资源属性 `Resource.PII = True`，且影响级别为 Medium 或 High。
2. **权限（Permissions）**：定义符合目标条件的资源应满足的访问要求，例如用户必须属于 Domain Users，且用户声明 `Employee Type` 的值为 `FullTime`。

图 16-22 展示了中央访问规则的目标资源条件。

![Central access rule targeting criteria](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663524.webp)

图 16-22. 中央访问规则目标条件

图 16-23 展示了权限编辑器中的条件。注意，规则中引用的声明类型必须已经在 AD 中定义，并且用户声明必须能够通过 KDC/PAC 流程到达文件服务器；资源属性也必须已经赋值到目标文件或文件夹。缺少其中任一数据，条件就无法按预期匹配。

![Central access rule permissions editor](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663525.webp)

图 16-23. 中央访问规则权限编辑器

创建完成后，规则会显示其目标条件和访问权限设置，如图 16-24。

![Central access rule configuration](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663526.webp)

图 16-24. 中央访问规则配置

**第三步：将规则加入中央访问策略**

中央访问规则创建后，还不会自动作用于文件服务器。需要先在 ADAC 中创建中央访问策略，再将一个或多个中央访问规则加入该策略。图 16-25 展示了包含前述规则的中央访问策略。

![New central access policy](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663527.webp)

图 16-25. 新建中央访问策略

**第四步：通过组策略发布给文件服务器**

在应用该策略的 GPO 中，进入：

`计算机配置 → 策略 → Windows 设置 → 安全设置 → 文件系统 → 中央访问策略`

打开“管理中央访问策略”，将需要发布的 CAP 添加到该 GPO。随后将 GPO 应用到承载目标文件共享的文件服务器计算机账户所在 OU 或其他适用范围。

这一步将 CAP 定义发布到文件服务器，使策略进入服务器可用的中央访问策略集合。资源与策略之间的关联由下一步建立。

**第五步：在目标文件夹上应用中央访问策略**

在文件服务器上，打开目标文件夹的“属性”→“安全”→“高级”→“中央策略”，选择已经发布到该服务器的 CAP。图 16-26 展示了在文件夹上应用中央访问策略的过程。

![Central access policy application](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663528.webp)

图 16-26. 中央访问策略应用

**补充原理：策略标识符。** 文件系统对象的安全描述符通过 SACL 中的 `SYSTEM_SCOPED_POLICY_ID_ACE` 引用中央访问策略。该 ACE 的 SID 标识 CAP，访问检查所在计算机根据该 SID 查找已部署的 CAP。按照 MS-DTYP §2.5.3.1.4，若本地存在中央访问策略配置但找不到匹配的策略，则返回实现相关的本地恢复策略；若本地没有中央访问策略配置，或资源 SACL 中没有作用域策略 SID，则不返回适用的 CAP。恢复策略路径以存在作用域策略 SID 但查找失败为前提。参见 [GetCentralizedAccessPolicy](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/42b7ff23-b8be-44d2-80ed-ff1a1ef5f316)。策略定义的部署与资源上的策略引用因此是两个独立步骤。参见 [MS-DTYP §2.4.4.16](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/aa0c0f62-4b4c-44f0-9718-c266a6accd9f)。

此时，文件服务器在检查访问请求时，会同时考虑文件/文件夹原有的 NTFS DACL 和已应用的中央访问策略。CAP 不会简单替换 NTFS DACL：两者共同参与访问判断。用户必须通过 NTFS DACL 的访问检查，也必须满足适用的中央访问策略要求，才能获得相应访问权限。CAP 不能用来绕过原有 DACL 授予访问。对于 SMB 文件访问，还需满足共享权限等独立的访问限制；这里的联合检查描述的是文件系统对象授权，而不是整个网络访问路径的全部检查。

当一个 CAP 包含多条中央访问规则时，应先根据各规则的目标资源条件确定适用规则，再检查这些规则的现行权限。请求的访问权必须同时满足所有适用规则的约束，而不是从多条规则中任选一条允许规则即可获得访问权。目标资源条件不匹配的规则不参与该资源的权限限制。中央访问规则的适用性条件与规则 DACL 内的条件 ACE 应分别理解：前者决定是否评估该规则，后者决定具体访问权是否获准。微软的中央授权规则概念模型包含例外表达式（Exception Expression）。在 Windows Server 的实际部署中，可以通过规则现行权限 DACL 中的额外允许 ACE 表达业务例外，例如授予例外组读取权限。该 ACE 仅授予指定的访问权，仍须遵循该 DACL 的访问检查规则；资源本地 DACL 和其他适用的中央访问规则仍然有效。参见 [Central Authorization Policy Rule](https://learn.microsoft.com/en-us/windows/win32/secauthz/central-authorization-policy-rule) 和 [Deploy a Central Access Policy](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/deploy-a-central-access-policy--demonstration-steps-)。

**补充原理：中央访问规则的安全描述符。** 规则的现行权限和拟议权限分别由包含 DACL 的安全描述符表示。目标资源条件负责选择规则，规则 DACL 负责计算访问权。微软 Win32 文档还区分了规则的管理工具约束与访问检查行为：Windows 8 的规则编辑器不支持创建拒绝 ACE，LSA 在获取策略时也会检查此限制；访问检查算法本身则会处理规则中存在的拒绝 ACE。这是该版本的策略制作和部署约束，不应概括为所有条件 ACE 均不支持拒绝权限。参见 [Central Authorization Policy Rule](https://learn.microsoft.com/en-us/windows/win32/secauthz/central-authorization-policy-rule)。相关访问检查算法及三值逻辑参见《Windows Security Internals》第 2 卷第 7 章。

**拟议权限与现行权限**

创建中央访问规则时，可以选择以暂存模式（Staging）评估规则，或将规则作为实际访问控制要求执行。

- **暂存模式（Staging）**：在中央访问规则中配置 Proposed Permissions（拟议权限），并与当前生效的 Current Permissions（现行权限）比较。系统仍按现行权限执行访问检查，拟议权限仅用于评估如果未来启用新规则，哪些访问结果会改变；相应差异可通过暂存审核事件分析。
- **强制模式（Enforced）**：把确认后的规则配置为 Current Permissions，使其正式参与访问检查。请求必须同时满足适用的 NTFS DACL 和 CAP 条件；若 CAP 限制某项访问，即使 NTFS DACL 允许，该项访问仍不会获得。

部署新 CAP 时，应先使用暂存模式收集实际访问数据，确认资源分类、声明值和规则条件正确，再切换到强制模式。暂存审核结果必须结合事件中的主体、资源和策略信息分析，不能仅凭出现事件就认定用户已经被拒绝访问。

**暂存审核与普通文件访问审核应分别配置。** 要记录 Proposed Permissions 与 Current Permissions 的访问结果差异，在执行访问检查的文件服务器上启用高级审核子类别 **Audit Central Access Policy Staging**；发生差异时可生成安全事件 **4818**。这一类暂存差异审核不以额外配置文件 SACL 审核 ACE 为前提。若还需要记录普通文件访问事件（如 4663），则另外启用 **Audit File System**，并在相关文件或文件夹的 SACL 中设置匹配的审核 ACE。两类事件回答的问题不同：4818 用于比较拟议与现行中央策略，文件访问事件用于记录实际发生的受审核访问。

参考：[Microsoft Learn：Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)、[Deploy a Central Access Policy](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/deploy-a-central-access-policy--demonstration-steps-)、[Central Access Policy Scenario](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/scenario--central-access-policy)、[Dynamic Access Control Objects in Active Directory](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/dacx/dynamic-access-control-containers-in-active-directory)。

##### Kerberos 声明与复合身份验证配置

DAC 的用户声明和设备声明通过 Kerberos 身份验证链路到达文件服务器。因此，部署前必须分别确认客户端、域控制器和资源服务器是否支持相应功能。这里最容易混淆的是：**用户声明（Claims）与复合身份验证（Compound Authentication）相关，但不是同一项数据。**

- 用户声明描述用户，例如员工类型、部门或工作地点。
- 设备身份描述发起访问的计算机。复合身份验证把用户身份与设备身份结合起来，使资源服务器能够同时依据两者进行访问判断。
- Kerberos PAC 携带相应的授权信息；目标服务器再建立本机安全上下文。PAC 不是已经构造好的 Windows Access Token。

**域控制器：启用 KDC 支持**

在应用于相关域控制器的 GPO 中，进入：

`计算机配置 → 策略 → 管理模板 → 系统 → KDC`

启用 **KDC support for claims, compound authentication, and Kerberos armoring**。该策略的选项含义如下：

| 选项 | KDC 行为 | 使用条件 |
| --- | --- | --- |
| Not supported | 不提供声明、复合身份验证和 Kerberos armoring 支持 | 旧环境或明确不使用这些功能 |
| Supported | DC 声明支持 Claims、复合身份验证和 Kerberos Armoring；适用的客户端通过协议扩展协商这些能力 | 逐步部署；必须保证支持该协议的 DC 足以承担所需请求 |
| Always provide claims | DC 对适用账户始终提供用户声明，包括支持旧客户端访问声明感知资源的场景 | 域功能级别至少为 Windows Server 2012，且所有 DC 均使用支持这些功能的版本 |
| Fail unarmored authentication requests | 拒绝未进行 Kerberos Armoring 的适用身份验证请求 | 域功能级别至少为 Windows Server 2012；要求客户端支持并启用 Armoring，不适合仍有不兼容客户端的域 |

同一域中的 DC 应使用一致的策略设置。`Always provide claims` 与 `Fail unarmored authentication requests` 在域功能级别低于 Windows Server 2012 时，按 `Supported` 行为处理，不能仅凭策略界面中的选项推断实际能力。前者提供声明，后者还会影响是否接受未使用 Armoring 的客户端身份验证，两者不应混淆。

部署声明和复合身份验证时，必须保证有足够的受支持 DC 处理客户端请求；当访问控制依赖这些数据而可用 DC 不支持时，身份验证或资源访问可能失败。KDC 策略不能代替客户端的 Kerberos 支持设置，也不能代替资源服务器的复合身份配置。

**客户端：请求用户声明和复合身份材料**

在发起访问的 Windows 客户端上，进入：

`计算机配置 → 策略 → 管理模板 → 系统 → Kerberos`

启用 **Kerberos client support for claims, compound authentication and Kerberos armoring**。启用后，支持这些扩展的客户端会与 KDC 协商声明、设备身份材料和 Armoring。未启用时，客户端不会主动使用这些 Kerberos 扩展；但 KDC 在 `Always provide claims` 模式下仍可为适用账户提供用户声明，不能因此推断资源服务器一定拿不到用户声明。设备声明则需要复合身份验证及相应的服务端支持。

**Kerberos Armoring 与复合身份验证的区别**

Kerberos FAST（Flexible Authentication Secure Tunneling）使用装甲密钥保护 Kerberos 请求中的内部协议数据，为 AS 和 TGS 交换提供受保护的协议通道。复合身份验证则使服务端能够在用户身份之外获得设备身份相关的授权信息。二者可以在同一认证流程中协作，但 Armoring 本身不会授予文件访问权限，也不能单凭请求使用 FAST 就认定服务票据包含设备声明。设备身份的 SID、设备组成员关系和设备声明也属于不同的授权数据。

在协议层面，MS-KILE §3.2.5.7 和 §3.3.5.7.4 将复合身份请求描述为使用计算机 TGT 显式 Armoring 的 TGS-REQ。收到复合身份 TGS-REQ 且目标服务账户设置 Compound-Identity-supported 位时，KDC 按协议 SHOULD 将设备组信息与设备声明分别放入 PAC_DEVICE_INFO 和 PAC_DEVICE_CLAIMS_INFO；在该复合身份处理过程中，KDC 在用户验证信息的 ExtraSids 中加入 COMPOUNDED_AUTHENTICATION SID。客户端通过目标服务所在领域的 TGT 获知协议能力。当 EnableCBACandArmor 为 TRUE 时，客户端在 TGS-REQ 的 PA-PAC-OPTIONS 中设置 Claims 位；若该领域支持 FAST，客户端按规范 SHOULD 使用 FAST；若领域 TGT 所携带的 PA-SUPPORTED-ENCTYPES 还设置了 Compound Identity 位，客户端按规范 SHOULD 使用计算机 TGT 显式装甲 TGS-REQ。

**补充原理：设备授权数据的来源。** KDC 从计算机 TGT 的 KERB_VALIDATION_INFO 提取账户标识和账户域组信息，并计算资源域的域本地组成员关系，形成 PAC_DEVICE_INFO。计算机 TGT 中的 PAC_CLIENT_CLAIMS_INFO 则提供 PAC_DEVICE_CLAIMS_INFO 的声明数据。用户和计算机的授权信息在服务票据 PAC 中分别保存。COMPOUNDED_AUTHENTICATION SID 标识复合身份验证状态。设备账户自身的 SID 由设备授权信息表示，资源访问权限则由资源服务器的访问检查确定。

服务端处理授权数据时，还需要区分 PAC 缓冲区与访问令牌中的字段。按照 MS-KILE 的 Processing Authorization Data 规定，用户声明的接收涉及 PAC_CLIENT_CLAIMS_INFO 和 CLAIMS_VALID SID；设备 SID 集合的构造涉及 PAC_DEVICE_INFO 和 COMPOUNDED_AUTHENTICATION SID。通常，设备账户 SID 由 AccountDomainId 与 UserId（设备账户 RID）组合得到；若 UserId 为 0，则 ExtraSids 中的第一个 SID 表示该账户。设备组 SID 与用户组 SID 分别进入相应的安全上下文。条件表达式中的用户属性和设备属性因此具有不同的来源。参见 [MS-KILE：Processing Authorization Data](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/4ad7ed1f-0bfa-4b5f-bda3-fedbc549a6c0) 和 [MS-PAC §2.12](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/31405771-207a-4855-aba8-b785beaa9d6c)。

服务端处理有效 PAC 时，还需要区分用户声明、设备组和设备声明的接收条件：用户声明对应用户验证信息中的 CLAIMS_VALID SID；设备组对应 COMPOUNDED_AUTHENTICATION SID；设备声明还要求设备信息中的 CLAIMS_VALID SID。MS-KILE §3.4.5.3 对满足条件的用户声明和设备 SID 填充使用 SHOULD；设备声明则要求同时满足用户验证信息中的 COMPOUNDED_AUTHENTICATION SID 和设备信息中的 CLAIMS_VALID SID。用户声明、设备 SID 与设备声明分别对应安全上下文中的不同字段，而不是合并为普通用户组 SID。参见 [MS-KILE §3.4.5.3](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/4ad7ed1f-0bfa-4b5f-bda3-fedbc549a6c0)。参见 [MS-KILE：Compound Identity](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/ee7826f5-d985-4a6b-a167-0df0525daea0) 及 [TGS Exchange](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/2c42487d-2572-4090-999d-0a2d73d8c946)。

参考：[RFC 6113：A Generalized Framework for Kerberos Pre-Authentication](https://www.rfc-editor.org/rfc/rfc6113)。

**资源服务器：声明是否接受复合身份**

在文件服务器或其他承载目标服务的计算机上，配置 **Support compound authentication**。此策略控制该计算机的 AD 账户是否支持复合身份验证：

- **Never**：该计算机账户不提供复合身份验证。
- **Automatic**：当一个或多个应用程序配置为使用 DAC 时提供复合身份验证。
- **Always**：始终提供复合身份验证。

该设置属于资源服务器，不是客户端策略。它配置的是该计算机的 AD 账户，不会自动为使用独立托管服务账户身份运行的每个服务启用复合身份验证。若服务使用托管服务账户或组托管服务账户（gMSA），需要核对该服务账户的复合身份支持状态，并通过受支持的 `Set-ADServiceAccount -CompoundIdentitySupported` 等管理方式配置；不能把计算机账户上的 GPO 选项当成 gMSA 的配置属性。

**KDC 是否主动请求复合身份**

资源域的 KDC 还可以通过 **Request compound authentication** 策略主动请求复合身份验证。它与客户端的“Kerberos client support...”以及资源服务器的“Support compound authentication”是不同位置、不同职责的策略：

- 客户端策略：决定客户端是否请求声明并提供复合身份材料。
- 资源服务器策略：决定服务端计算机账户是否支持复合身份验证。
- KDC 策略：决定域控制器是否支持相关协议，以及是否主动请求复合身份验证。

复合身份验证的协议处理以客户端实际发送复合身份 TGS-REQ、目标服务账户声明支持复合身份为条件。KDC 主动请求复合身份是独立的策略行为，并非每次复合身份验证的必要前提。

**部署顺序与检查重点**

建议先在测试域中按以下顺序配置：

1. 确认域功能级别和所有 DC 的操作系统版本。
2. 在相关 DC 上统一启用 KDC 声明与复合身份验证支持。
3. 在客户端启用 Kerberos 声明与复合身份验证支持。
4. 在资源服务器上启用复合身份验证支持。
5. 按设计决定是否启用 KDC 的 Request compound authentication。
6. 使用实际文件访问请求检查 Kerberos 服务票据、PAC 和资源访问结果，确认用户声明与设备身份确实参与了访问判断。

部署验收以目标服务实际获得的 Kerberos 授权信息和文件服务器的访问检查结果为依据。GPO 的启用状态用于核对配置，实际访问测试用于验证用户声明、设备身份和资源属性是否参与授权。

参考：[Microsoft Learn：Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)、[Kerberos Policy CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-kerberos)、[ADMX_Kerberos Policy CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-kerberos)、[Microsoft：Compound authentication and AD DS claims](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/ad-fs-compound-authentication-and-ad-ds-claims)。

![DAC 用户声明与设备复合身份验证流程](./image/diagrams/dac-compound-authentication-flow.svg)

*流程图说明：用户声明由 KDC 按域策略提供；设备身份通过复合身份验证与用户身份共同进入资源服务器的安全上下文。文件服务器随后结合资源属性、NTFS DACL 和中央访问策略作出访问决定。*

#### 在文件服务器上使用动态访问控制

文件服务器可以直接在本地 DACL 和 SACL 中使用条件 ACE，引用组成员关系、声明及资源属性。 在二进制安全描述符中，条件 ACE 属于回调 ACE，其 ApplicationData 以字节序列 61 72 74 78（十六进制）标识条件表达式格式；后续数据编码表达式。SDDL 是该结构的文本表示方式。参见 [MS-DTYP §2.4.4.17](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/10dc22eb-788d-4343-b556-0b6969fe58ca)。此类配置独立于中央访问策略的部署和应用流程。

##### 使用组成员关系构建复合条件

DAC 的条件表达式可以组合多个用户或设备组，而不必为每一种组合单独创建一个新组。例如，某个财务文件夹只允许同时属于 Finance Users 和 Managers 两个组的用户读取。

在文件夹的高级安全设置中添加允许 ACE，并为其配置条件：

`User is member of Finance Users AND User is member of Managers`

这里的 AND 表示两个条件都必须成立。若使用 OR，则任意一个条件成立即可。条件表达式是附加在 ACE 上的访问条件，不是把用户自动加入一个新的 AD 组，也不会改变用户的实际组成员关系。

图 16-27 展示了在权限编辑器中配置复合组条件的示例。

![Compound group expression](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663529.webp)

图 16-27. 复合组表达式

设计条件时，应把逻辑写清楚：

| 表达式 | 含义 | 访问范围 |
| --- | --- | --- |
| Finance Users AND Managers | 同时属于两个组 | 仅同时满足两组条件的用户 |
| Finance Users OR Managers | 至少属于其中一个组 | 两组成员的并集 |
| Finance Users AND NOT Vendors | 属于财务组且不是供应商 | 排除供应商身份的财务用户 |

复合条件可以减少为每种组合建立的专用组，但不会消除组管理本身。管理员仍需维护 Finance Users、Managers 等基础组的成员关系，并检查用户是否通过嵌套组满足条件。

**条件允许 ACE 不构成独占授权。** 上述示例只约束这条允许 ACE 是否授予访问权；如果对象 DACL 中另有适用于该用户的无条件允许 ACE，用户仍可能从其他 ACE 获得相同访问权限。因此，要实现“只有同时属于 Finance Users 和 Managers 才能读取”的目标，必须检查完整的有效 DACL、继承 ACE 和其他授权路径，确保不存在绕过条件的允许权限。不能把某一条条件 ACE 的逻辑表达式直接等同于对象的最终访问决策。

##### 在 ACL 条件中使用声明和资源属性

在 ACL 条件中，除了检查用户或设备是否属于某个组，还可以比较用户声明、设备声明和目标资源属性。例如，在前面的财务访问条件中加入一项限制：供应商不得访问内部财务文件。

假设用户声明类型为 `Employee Type`，来源属性为 `employeeType`，其值为 `FullTime`、`Contractor` 或 `Vendor`。可以把访问条件写为：

`User is member of Finance Users AND User is member of Managers AND User.Employee Type != Vendor`

该表达式要求用户同时属于两个指定组，并且 Employee Type 声明值不能是 Vendor。若用户对象没有该属性值，或声明未能通过 Kerberos 身份验证链路提供给文件服务器，条件就无法按预期成立。因此，部署前必须确认属性值已填充、声明类型映射正确、KDC 已提供用户声明，并检查文件服务器实际收到的声明。

图 16-28 展示了在权限编辑器中增加员工类型限制的示例。

![Excluding vendors from access to data](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663530.webp)

图 16-28. 将供应商排除在数据访问之外

资源属性也可以加入条件。例如，只有被标记为 PII 且影响级别为 High 的文件才执行更严格的访问规则：

`Resource.PII = True AND Resource.Impact = High`

这里的 `Resource.PII` 和 `Resource.Impact` 是文件或文件夹上的资源属性，不是用户声明。它们由文件分类或管理流程写入资源元数据，再由文件服务器在访问检查时读取。

**条件表达式的三值逻辑。** Windows 条件 ACE 的求值结果包括 TRUE、FALSE 和 UNKNOWN。关系运算引用不存在的声明时，求值结果为 UNKNOWN；对 UNKNOWN 取逻辑非仍得到 UNKNOWN。AND 运算中 FALSE 与 UNKNOWN 的组合为 FALSE，OR 运算中 TRUE 与 UNKNOWN 的组合为 TRUE。因此，单个属性缺失并不必然使整个表达式得到 UNKNOWN。对于条件允许 ACE，只有条件为 TRUE 才能据此授予权限；对于普通条件拒绝回调 ACE，UNKNOWN 也按匹配处理。MS-DTYP §2.4.4.17.3 对对象型条件回调 ACE 的 UNKNOWN 行为使用 SHOULD 级别的规范要求：允许型不应授予权限，拒绝型应拒绝对应权限。因而，不能将缺少声明解释为已经证明用户不是供应商。若业务要求仅允许已确认的员工类型，应明确检查所需声明及其允许值，并验证完整 DACL 的访问结果。

参考：[MS-DTYP §2.4.4.17.3：Conditional ACE Applicability](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/a7a7c600-5a5f-4391-b6fe-d073ce8e8a77)、[条件 ACE 的 SDDL 表达式与三值逻辑](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language-for-conditional-aces)。

设计表达式时，应分别确认三类数据：

- **用户/设备声明**：由 AD 属性和 Kerberos 声明、复合身份验证机制提供。
- **资源属性**：由文件分类或管理员写入文件/文件夹。
- **组成员关系**：由 AD 安全组及其嵌套成员关系提供。

条件表达式引用这三类既有数据进行判断。员工类型由身份数据维护流程提供，文件分类由资源管理流程完成。

##### 使用 DAC 条件配置审核

DAC 不仅能为文件访问配置条件授权，也可以为审核设置条件。传统文件系统审核通常针对某个用户或组、某类文件操作配置 SACL；DAC 则允许审核 ACE 使用用户声明、设备声明和资源属性作为条件，从而把审核范围限定到特定数据或特定访问者。

例如，组织希望记录对包含 PII 的文件的访问，可以在文件或文件夹的 SACL 中配置审核 ACE，并将审核条件限定为：

`Resource.PII = True`

也可以进一步加入用户或设备条件，例如只记录供应商账户访问 PII 文件的行为。图 16-29 展示了按 PII 资源属性配置审核条件的示例。

![Configuring auditing of access to personally identifiable information](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663531.webp)

图 16-29. 配置对个人身份信息访问的审核

要使条件审核生成事件，需要完成三项配置：

1. 在文件或文件夹 SACL 中添加审核 ACE，指定需要审核的操作、成功/失败以及 DAC 条件。
2. 在文件服务器上启用与目标相符的高级审核子类别：文件访问的条件 SACL 对应 **Audit File System**；要额外评估中央访问策略拟议权限与现行权限的差异，则独立启用 **Audit Central Access Policy Staging**。
3. 确保文件服务器安全日志有足够容量，并将事件转发到集中日志系统，便于关联主体、资源路径、访问类型和策略条件。

对于**普通文件访问审核**，SACL 决定审核的主体、操作和条件，高级审核策略决定相应事件类别是否启用；只配置一端不能获得预期的文件访问审核事件。对于**中央访问策略暂存审核**，则由系统比较拟议权限与现行权限的授权结果，在启用对应审核子类别并发生差异时记录 4818；不能误把普通文件 SACL 当作所有暂存差异事件的必要条件。暂存规则只用于部署前验证，并不实际拒绝请求。

参考：[Microsoft Learn：Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)、[Microsoft Learn：Audit File System](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-file-system)、[Audit Central Access Policy Staging](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-central-access-policy-staging)、[Event 4818](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4818)。

### 16.9 本章小结

Active Directory 的权限管理不仅是为对象添加允许或拒绝 ACE，还需要同时考虑对象类默认安全描述符、父容器继承、组成员关系、属性级权限和特殊目录操作。设计权限时，应先将管理任务分解为具体的对象操作、属性访问权和控制访问权，再确定目标对象、受托组及继承范围。

本章介绍的权限管理重点包括：

- **对象与属性权限**：通过 DACL、ACE、访问掩码和对象类型 GUID，控制主体对目录对象的创建、删除以及对属性的读取和修改等操作。
- **继承与默认安全描述符**：区分对象类默认安全描述符、父容器继承和显式 ACE，依据目标对象的实际 DACL 检查权限。
- **权限组与委派设计**：将权限授予职责清晰的安全组，按需要使用角色组嵌套权限组，并记录每项授权的业务目的和撤销方式。
- **审核**：通过 SACL 指定审核主体、访问类型及成功或失败条件，并在域控制器上启用相应的高级审核策略。读取访问与目录更改使用不同的审核类别，事件也会记录在执行操作的域控制器上。
- **AdminSDHolder 与受保护对象**：AdminSDHolder 保存权限模板，SDProp 定期维护受保护对象的安全描述符。移出受保护组不会自动恢复对象的 DACL 继承。
- **动态访问控制（DAC）**：将用户声明、设备身份及声明和资源属性纳入文件访问条件。声明类型、资源属性、中央访问规则和中央访问策略各自承担不同职责；中央访问策略需要部署到文件服务器并关联到目标资源。文件访问同时受到本地 DACL 和所有适用中央访问规则的约束；通过 SMB 访问时，还需满足共享权限。

合理的权限方案应当让每项授权都有明确的责任主体、具体的操作范围和可追踪的变更记录。审核则应围绕需要回答的安全问题设计，明确要记录的对象、属性、主体和操作，不应无差别地记录整个目录树的所有活动。

---

## 第 17 章 设计和实现架构扩展

Active Directory 的架构（Schema）定义目录中可以创建哪些对象，以及每类对象可以包含哪些属性。用户、组、计算机等对象类，以及它们的名称、邮箱、电话号码和组成员关系等属性，都由架构定义。应用程序需要在 AD 中保存数据时，应先检查现有类和属性能否满足需求，再决定是否扩展架构。

架构扩展修改的是林范围内共享的目录定义。类和属性的定义保存在架构分区中，并复制到林中的所有域控制器，供各域及其应用程序共同使用。因此，设计阶段必须考虑数据语义、属性语法、对象类关系、唯一标识符、复制范围和长期兼容性。

进行架构扩展时，需要牢记以下原则：

- **先检查现有架构**：确认是否已有语义相符的类或属性。不要仅为了获得更合适的显示名称，就创建重复字段或改变系统属性的用途。
- **谨慎设计新对象**：属性的语法、取值范围、是否多值、是否建立索引，以及是否加入全局编录部分属性集，都会影响后续应用和目录运行。
- **将架构变更视为长期承诺**：架构对象不能像普通目录对象一样删除。Windows Server 2003 及更高版本允许将部分架构对象标记为失效（Defunct），但这不等于从架构数据库中彻底删除；已经部署的应用和数据仍需迁移与清理。
- **评估复制与应用依赖**：除架构定义本身的林范围复制外，还应评估新增属性值的复制开销，以及加入全局编录部分属性集对 GC 存储和复制的影响。

本章先讨论架构扩展前的数据建模和治理，再介绍如何创建类与属性、如何使用 LDIF 导入扩展，以及如何处理架构冲突和失效对象。示例以新增通用类和扩展用户对象为主。

> **前置知识**：本章会直接使用 Schema、Class、Attribute、OID、Schema Master 和部分属性集等概念。若对架构分区、类继承和属性定义还不熟悉，请先复习第 5 章。

### 17.1 在组织中指定负责人

架构扩展涉及两类需要明确的责任：OID 命名空间管理，以及 AD 架构变更管理。组织可以由同一团队承担这两项工作，但必须明确谁负责分配标识符、谁审批架构设计，以及谁负责在生产林中实施变更。

**OID 管理职责**

对象标识符（Object Identifier，OID）是用于唯一标识架构类、属性及其他目录定义的由点分隔的非负整数序列。组织应为自己的架构扩展规划一段专用 OID 命名空间，并维护分配记录。类的 OID 保存在 `governsID` 属性中，属性的 OID 保存在 `attributeID` 属性中。OID 管理员负责：

- 获取并确认组织可使用的 OID 根；
- 规划组织内部的 OID 层级，避免不同团队自行分配造成冲突；
- 为每个新类和属性分配唯一 OID；
- 记录 OID 对应的架构对象名称、用途、申请团队和变更记录；
- 确保 AD、其他 LDAP 目录及组织使用 OID 的其他系统遵循同一分配规则。

OID 不只用于 Active Directory。其他 LDAP 目录、证书扩展和网络管理协议等技术也会使用 OID。因此，不能让 AD 管理员和应用团队各自维护互不知情的编号清单。

**AD 架构管理职责**

AD 架构管理员负责评估并实施林级架构变更，包括：

- 判断现有类和属性是否已经满足需求；
- 设计新类、属性及其继承关系；
- 评估属性语法、取值范围、多值性和索引需求；
- 决定属性是否加入全局编录部分属性集；
- 检查是否与现有系统属性或第三方应用架构冲突；
- 准备变更说明、LDIF 文件、测试结果和回退/迁移计划。

架构修改要求执行账户具有相应的架构对象访问权限。默认情况下，林根域的 Schema Admins 组具有管理架构所需的权限；获得相应委派权限的账户也可以执行授权范围内的操作。架构更新由 Schema Master 处理，账户授权与 FSMO 角色定位是两个独立条件。生产环境不应长期保留不必要的 Schema Admins 成员；完成变更后，应按组织的特权账户管理流程撤销临时授权。

**向应用供应商交付架构扩展**

如果软件产品需要修改客户的 AD 架构，供应商应随安装包提供完整的架构变更清单，说明将创建或修改哪些类和属性、每项变更的用途、OID、语法、默认值和兼容性要求。同时提供可供审查的 LDIF 文件或等效变更定义，使客户能够在实施前核对具体修改，并将其纳入架构变更审批流程。

安装程序应在执行架构修改前提供变更清单，并由客户按林级变更流程审批。架构是林级共享定义，客户需要知道变更内容、执行账户要求、复制影响，以及卸载软件后哪些架构对象和数据仍会保留。

OID 管理与 AD 架构管理可以由同一人或团队承担，分别维护唯一的 OID 分配记录，以及架构变更的设计、审批和实施记录。

### 17.2 更改架构前的考量

修改架构之前，先确定要保存的数据、使用这些数据的系统，以及数据需要在哪些目录范围内可见。架构扩展会影响整个林的目录定义，而可复制的属性值则按照所在命名上下文的复制范围及属性自身的复制规则传播。因此，不能只因为某个应用需要一个新字段，就立即创建属性。

#### 设计数据

首先列出应用真正需要保存的数据，并为每项数据明确：

- 数据代表什么，采用什么业务定义；
- 由哪个系统创建和维护；
- 哪些用户、计算机或应用程序需要读取或修改；
- 数据是否敏感，是否适合存入 AD；
- 数据更新频率和预期规模；
- 需要在哪些域、DC 或全局编录中查询。

例如，办公地点、电话号码和部门信息通常适合放在用户对象中，因为地址簿、人员检索和身份管理应用通常需要这些信息。鞋码、衬衫尺码或其他与目录身份管理无关的数据，即使技术上可以创建属性，也不代表应当放入 AD。

**数据放在哪里，会决定它的复制范围。**

- 域命名上下文中的对象和属性值通常复制到该域的可写域控制器。RODC 的复制还受到只读域控制器筛选属性集（Filtered Attribute Set，FAS）及密码复制策略等限制，不能假定其保存所有属性值。
- 对于可复制的属性，加入全局编录的部分属性集（Partial Attribute Set，PAS）后，其值通常还会复制到林中的全局编录服务器，供跨域搜索使用。PAS 成员资格由 isMemberOfPartialAttributeSet 或 systemFlags 中的 FLAG_ATTR_REQ_PARTIAL_SET_MEMBER 决定；若属性设置了 FLAG_ATTR_NOT_REPLICATED，即使属于 PAS，其值也不会复制到其他 GC。 如果该属性的值在同时承担 GC 角色的 DC 上修改，且 `isMemberOfPartialAttributeSet` 为 TRUE，则该值仍可通过该 GC 查询；本地可查询性与跨 DC 复制是不同的机制。参见 [MS-ADTS §3.1.1.2.3](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9)。
- 应用程序分区只复制到加入该分区复制范围的 DC。
- AD LDS 实例和 SQL Server 等独立数据存储可以避免把与目录身份无关的数据放入 AD DS 林。

PAS 与 FAS 解决不同的复制问题：PAS 决定其他域的 GC 部分副本包含哪些可复制属性，FAS 限制向 RODC 复制的属性。密码复制策略则控制 RODC 对账户凭据的缓存。三者应分别评估，属性是否可由普通调用者读取仍取决于目录访问检查。

数据量和更新频率同样重要。把大量频繁变化的业务数据放进域命名上下文，会增加 DC 之间的复制负载；把不需要跨域查询的属性加入 PAS，则会增加 GC 的存储和复制成本。架构设计时，应根据查询需求决定是否将属性加入 PAS，而不是默认所有新属性都应进入全局编录。

对于敏感数据，还要考虑目录复制和高权限读取边界。AD DS 的复制会把数据传播到相关 DC，不能把“用户界面隐藏属性”当作数据隔离。若数据只供某个应用使用，或需要更严格的数据访问与保留控制，AD LDS、应用数据库或其他专用存储可能更合适。

#### 现有架构的复用与扩展条件

发现某个业务字段没有对应的 AD 属性时，先检查现有架构中是否已有语义相符的属性。判断标准不是属性名称看起来是否合适，而是它的定义、语法、取值范围和预期用途是否与业务数据一致。

例如，组织需要保存员工编号，应先检查用户类现有属性中是否有专门用于员工标识的字段。若现有属性的语义、格式和应用兼容性均符合要求，就可以直接使用；若只是名称相似，但属性有其他系统用途或格式限制，则不能为了省去架构扩展而强行复用。

原书以大学保存 UCAS 编号为例：当时学校评估后选择了语义接近的现有属性，而不是创建一个新的 `UCAS-Number` 属性。这个例子说明，复用现有属性可以避免不必要的架构对象，但前提是数据定义确实匹配。不要把基础架构属性当成任意可用的空字段；操作系统、Exchange 或其他目录应用可能依赖其原始语义。

如果林中已安装 Exchange，架构中还可能包含 `extensionAttribute1`、`extensionAttribute2` 等扩展属性。它们常被 Exchange 和组织内部应用用于存放自定义业务信息，但并不是可以不经评估随意占用的通用空白字段。使用前应检查现有 Exchange 配置、同步规则、地址簿策略和其他应用是否已经依赖这些属性。没有部署 Exchange 架构扩展的林，也不能假定这些属性一定存在。

当需要保存大量结构化数据、需要定义新的对象类型，或现有属性无法准确表达业务语义时，才应认真考虑创建新的类和属性。仅需调整界面显示名称时，应在应用层处理，无须扩展架构。

#### 从全局角度进行设计

如果确认需要扩展架构，应把所有相关类和属性作为一个整体的数据模型设计，而不是每出现一个需求就单独添加一个字段。每个新类和属性的设计至少包含以下内容：

- **现有定义**：检查默认架构和已有第三方扩展，避免重复创建。
- **数据语义**：明确属性的业务含义、语法、长度、范围、是否多值，以及属性是否必须存在（由对象类的必需属性定义决定）。
- **属性与对象类的关系**：如果这些属性只适用于某一类对象，应考虑新建结构化类或辅助类，而不是把它们全部加入过于宽泛的基础类。
- **类继承与辅助类**：多个对象类共享一组属性时，可以考虑辅助类（Auxiliary Class）；但应评估它对目标对象类和现有应用的影响。
- **索引与 PAS**：根据实际查询模式决定是否设置 `searchFlags` 中的索引标志，以及是否将属性加入 PAS。索引主要影响本地数据库的查询与维护成本；PAS 主要影响 GC 部分副本的数据范围和复制成本。两者可以独立配置。
- **管理工具支持**：新属性不会自动出现在 ADUC 或其他管理界面中。应用程序、脚本、同步工具和自定义管理界面都需要知道该属性的 LDAP 显示名称（`lDAPDisplayName`）、语法和用途。
- **变更影响范围**：评估其他域、应用团队、身份同步系统、第三方产品和未来升级的兼容性。

属性语法是架构设计中的重要决定。创建后，不能像修改普通业务配置那样随意把属性从一种语法改成另一种语法。例如，字符串属性和整数属性的存储、比较和应用程序处理方式不同。若最初定义为不区分大小写的字符串，后来业务要求区分大小写，通常需要创建新属性、迁移数据并更新依赖应用，而不是直接改变既有属性的语法。

如果某项数据只适用于少数特定对象，可以考虑使用辅助类把相关属性作为一组加入对象，而不是将所有自定义属性直接添加到 `user` 或 `computer` 等现有类的定义中。辅助类用于向结构化对象提供附加属性定义。静态辅助类通过类定义关联，动态辅助类则在支持该机制的环境中通过对象的 `objectClass` 成员资格关联。设计时应明确扩展适用于整个类还是特定对象，并评估现有对象及应用的兼容性。

架构扩展还必须考虑管理工具。即使新属性已经成功写入用户对象，ADUC 也不会自动为它生成专用属性页或编辑控件；启用高级功能后，通用属性编辑器可以显示符合条件的属性，并在属性语法、工具支持和访问权限允许时进行编辑。需要使用该属性的应用程序必须显式支持它，或由组织提供相应的管理工具和预配流程。

#### 选择合理的命名前缀

自定义架构对象的名称必须避免与 Microsoft 或其他供应商的对象发生冲突。为属性和类使用组织专属前缀，是区分不同来源的基本方法。

例如，组织可以使用 `Contoso` 作为前缀，创建 `contosoEmployeeCategory`、`contosoAssetOwner` 等属性。不要只使用 `custom1`、`attribute2` 这样的通用名称，因为其他软件供应商可能采用相同名称。

架构名称冲突需要区分 `lDAPDisplayName`、架构对象的 RDN 和 OID。组织专属名称前缀用于降低名称冲突，独立分配的 OID 用于保证架构定义的标识唯一性。冲突可能导致应用安装失败，或迫使组织重新设计并迁移其中一方的数据。因此，前缀应在组织或产品范围内唯一，并与 OID 分配记录一起维护。

此外，不要修改 Microsoft 定义的默认系统属性的名称、语法或原始用途。向现有类添加自定义属性与改变现有属性定义是两种不同操作；前者通常是架构扩展的常见方式，后者会破坏系统或应用程序对原有属性语义的依赖。

### 17.3 创建架构扩展

确定需要扩展架构后，下一步是把设计转换成可审查、可重复执行的变更。AD DS 提供多种修改架构的方式，常见方法包括：

- **Active Directory Schema MMC 管理单元**：以图形界面创建和修改类、属性，适合在开发林中探索和设计。
- **LDIF 文件**：以文本形式描述要添加或修改的目录对象，便于审查、版本管理、归档和在不同环境中重复实施。
- **ADSI / LDAP 程序接口**：由脚本或应用程序通过 LDAP 操作直接创建和修改架构对象，适合自动化部署，但必须清楚记录实际执行的变更。

生产环境的架构修改应当能够被审查和追踪。LDIF 的优势在于它是可读的文本文件，管理员可以在导入前检查每个类和属性的定义、OID、语法和必需字段，也可以把变更文件纳入代码仓库和审批流程。供应商安装程序涉及林架构修改时，应先取得变更清单并完成审批。

一种常见的工作方式是：先在开发林或 AD LDS 测试实例中设计类和属性，再使用 LDIFDE 或 AD Schema Analyzer 导出架构变更，最后由生产环境的架构管理员审查并导入。这样可以把“设计和试验”与“修改生产林”分开，降低直接在生产架构中试错的风险。

无论采用哪种方式，架构定义的写入由 Schema Master 处理，并受到调用者的目录访问权限和架构一致性规则约束。导入 LDIF 并不意味着所有定义一定会被接受；每个架构对象仍必须满足必需属性、OID 唯一性、语法组合和类关系等要求。

#### 首次运行 AD Schema MMC 管理单元

Active Directory Schema MMC 管理单元不像其他 Active Directory 管理工具那样，默认出现在“管理工具”菜单中。使用前需要先注册它所依赖的 DLL。在命令提示符中运行：

~~~
C:\> regsvr32.exe schmmgmt.dll
~~~

注册完成后，可以创建一个自定义 MMC 控制台，并将 Active Directory Schema 管理单元添加进去。具体步骤如下：

1. 打开“开始”→“运行”，输入 `mmc.exe` 并确认。
2. 在空白 MMC 控制台中，选择“文件”→“添加/删除管理单元”。
3. 单击“添加”，选择“Active Directory Schema”。
4. 依次单击“添加”“关闭”和“确定”。

完成后，MMC 控制台中就会包含 Active Directory Schema 管理单元。可以将该控制台保存下来，以便以后继续使用。

##### Windows 2000 的架构更新开关（历史说明）

早期 Windows 2000 域控制器默认关闭架构修改能力，需要在 Schema Master 上设置注册表值 `Schema Update Allowed` 才能启用架构更新。这是 Windows 2000 时代的安全互锁机制，不能把它当成现代 Windows Server 环境中每次架构扩展都需要手动执行的通用步骤。

历史注册表位置为：

```text
HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters
```

值名称为 `Schema Update Allowed`，类型为 `REG_DWORD`，非零值表示允许架构更新。现代 Windows Server 的架构管理工具会管理相应的架构修改互锁；执行架构扩展时，应使用当前版本的 Active Directory Schema 管理工具和 Microsoft 支持的流程，不要仅凭旧版教材中的注册表片段在生产 DC 上修改注册表。

架构修改仍要求请求发往当前 Schema Master，并由具备 Schema Admins 成员资格或被明确委派架构修改权限的账户执行。注册表开关不能替代 FSMO 角色定位，也不能授予调用者架构修改权限。

#### 架构缓存（Schema Cache）

每台域控制器都会在内存中维护架构缓存。目录服务在创建或修改对象时，需要根据架构检查对象类、属性、语法、必需属性和允许属性等规则。DC 将架构定义加载到内存中，以减少目录操作过程中反复读取和解析架构命名上下文（Schema NC）的开销。

架构缓存来源于该 DC 本地数据库中的 Schema Naming Context。缓存包含目录服务解释类和属性定义所需的信息，并提供按 OID、LDAP 显示名称等标识查找架构对象的能力。Schema NC 中的架构对象参与林范围复制，各 DC 根据本地副本构建内存缓存。

**架构复制与缓存刷新**

架构定义的写入由 Schema Master 处理，随后 Schema NC 的更改通过正常目录复制传播到其他 DC。Schema Master 的角色所有权与实际可用性是两个独立条件，参见 18.6 节。每台 DC 收到更新后，还要更新自己的内存架构缓存。因此，需要区分两个时间点：

1. **架构对象已写入并复制到某台 DC**：该 DC 的 Schema NC 已包含新定义。
2. **该 DC 的内存缓存已刷新**：目录服务开始使用新定义执行对象创建和属性验证。

Microsoft 文档说明，架构缓存会在最后一次架构更改后的五分钟自动刷新；如果五分钟窗口内又发生新的架构修改，计时会重新开始。因此，刚刚创建的属性或类可能已经存在于 Schema NC，但目录服务在缓存刷新前还不能按新定义使用它。

如果应用程序必须立即使用刚创建的架构定义，可以对目标 DC 的 RootDSE（空 DN）执行 `schemaUpdateNow` 操作。调用者必须在该 DC 的 nTDSDSA 对象或 Schema NC 根对象上具有 Update-Schema-Cache 控制访问权。操作成功完成后，该 DC 的架构缓存反映本地 Schema NC 的当前状态；它不会代替 Schema NC 复制，也不会让其他 DC 的缓存同时刷新。需要在其他 DC 上立即使用新定义时，应先确认 Schema NC 已复制到该 DC，再对该 DC 执行缓存刷新。

LDIF 操作示例：

```ldif
dn:
changetype: modify
add: schemaUpdateNow
schemaUpdateNow: 1
-
```

操作成功返回后，该 DC 的内存架构缓存已重新加载。验证时应将架构对象查询和实际使用新定义的目录操作指向同一台 DC，避免客户端自动选择其他尚未完成复制或缓存刷新的 DC。操作失败时，应根据返回的错误检查权限及目录服务状态。

在 LDIF 中创建类或修改类的 `mayContain`、`mustContain` 等属性时，如果引用的是新属性的 LDAP 显示名称，目标 DC 必须能够在架构缓存中解析该名称。如果使用属性的 OID 作为引用，系统可以直接识别其标识，但这不意味着新架构定义已经在该 DC 的缓存中生效。对实际创建对象或写入属性的操作，仍应确认目标 DC 已完成 Schema NC 复制和缓存刷新。

参考：[Microsoft Learn：Updating the Schema Cache](https://learn.microsoft.com/en-us/windows/win32/ad/updating-the-schema-cache)、[MS-ADTS：schemaUpdateNow](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1c672104-f8c2-45f5-889f-f7738dcb8356)。

#### Schema Master FSMO

Schema Master 是林范围的 FSMO 角色。一个林中只有一个 Schema Master，负责处理 Schema Naming Context 的架构更新。其他 DC 不能各自独立提交架构更改；当架构更新请求到达非角色持有者时，客户端应定位当前 Schema Master 并向其提交请求；若收到 LDAP Referral（引荐），则按引荐处理。不能将所有非角色持有者上的写入失败都视为引荐。引荐不是原 DC 代替客户端完成写入，也不是通过目录复制转发写入请求。

部署新林时，第一台域控制器最初持有 Schema Master 角色。之后可以将角色正常转移到林中的另一台适用 DC。角色转移改变架构更新请求的处理者；架构对象仍通过 Schema NC 的正常目录复制传播。

**定位当前 Schema Master**

可以使用以下 PowerShell 命令查看当前林的 Schema Master：

```powershell
Get-ADForest | Select-Object SchemaMaster
```

也可以通过 RootDSE 和 Schema 容器上的 `fSMORoleOwner` 属性定位角色持有者。该属性引用持有角色的 DC 的 NTDS Settings 对象。

**正常转移 Schema Master**

历史界面：Schema MMC 中的操作主机对话框，用于正常转移角色。

![Transferring the schema master FSMO](./image/17.%20Designing%20and%20Implementing%20Schema%20Extensions/httpatomoreillycomsourceoreillyimages1663532.webp)

图 17-1. 转移架构主机 FSMO 角色

计划维护或替换角色持有者时，应使用正常转移（Transfer），而不是 Seize。可以使用 Active Directory Schema MMC 管理单元，也可以使用 PowerShell：

```powershell
Move-ADDirectoryServerOperationMasterRole -Identity "DC02" -OperationMasterRole SchemaMaster
```

其中 `DC02` 是准备接管角色的目标域控制器。执行前应确认目标 DC 是可写 DC、复制健康，并且能够正常访问 Schema NC。转移成功后，使用 `Get-ADForest` 再次确认角色持有者，并检查新角色持有者的入站复制状态。角色所有权记录与角色实际可用性需要分别确认；域控制器启动后，FSMO 角色的初始同步要求也可能影响架构更新的处理。

**Schema Master 故障时的角色夺取**

如果原 Schema Master 永久损坏或无法恢复，才需要在另一台 DC 上夺取（Seize）角色。夺取意味着管理操作将角色所有权强制转移到新 DC；如果旧 DC 随后重新上线，不能让它继续以旧角色持有者身份参与运行，必须按 FSMO 夺取后的恢复要求处理，通常需要清理或重新安装旧服务器的目录服务角色。

普通 LDAP 读写由处理请求的域控制器执行，无须依赖 Schema Master 持续在线；架构更新则要求 Schema Master 可用。若没有架构变更计划，角色持有者短暂离线通常不会阻止日常域身份验证和普通目录操作。

参考：[Microsoft Learn：Active Directory FSMO Roles](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-roles)、[Microsoft Learn：View and Transfer FSMO Roles](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/view-transfer-fsmo-roles)、[Microsoft Learn：Schema Master FSMO Role](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f15ace51-4dc7-478c-8a7a-86ecc3c00914)。

#### 使用 LDIF 扩展架构

扩展 Active Directory 架构最常用的方法之一是使用 LDAP 数据交换格式（LDAP Data Interchange Format，LDIF）。LDIF 在 RFC 2849 中定义，以可读的文本格式表示目录数据及变更操作。管理员既可以使用 LDIF 导出 Active Directory 中的数据，也可以通过 LDIF 添加、修改或删除目录数据。

Windows Server 自带的 `ldifde` 程序可以导入和导出 LDIF 文件。要导入 LDIF 文件，可以运行：

~~~
C:\> ldifde -v -i -f import.ldf
~~~

其中，`import.ldf` 是要导入的 LDIF 文件名。

LDIF 文件由一个或多个条目组成，每个条目描述要添加、修改、重命名或删除的目录对象。LDIFDE 的多条目导入不是一个覆盖整个文件的原子事务：后续条目失败时，先前成功提交的目录修改仍然存在。架构扩展失败后，应根据导入日志和实际 Schema NC 内容确定已完成的操作，再制定补充导入或迁移方案。每个条目以对象的 DN 开始，随后通过 `changetype` 指定操作类型。下面的示例在 Users 容器中创建一个启用安全功能的全局组：

```ldif
dn: CN=MyGroup,CN=Users,DC=mycorp,DC=com
changetype: add
objectClass: group
cn: MyGroup
sAMAccountName: MyGroup
groupType: -2147483646
description: My Group
member: CN=Administrator,CN=Users,DC=mycorp,DC=com
member: CN=Guest,CN=Users,DC=mycorp,DC=com
```

这里的 `groupType: -2147483646` 表示全局安全组：低位表示 Global Group，最高位的符号位表示启用安全功能。若创建的是分发组或其他作用域，`groupType` 的值会不同。

第一行指定新对象的 DN；`changetype: add` 表示创建对象。DN 中已经包含相对可分辨名称（RDN）`CN=MyGroup`，但在 LDIF 条目中仍应提供 `cn` 属性值。创建组时还必须提供 `sAMAccountName` 和 `groupType` 等必需属性；仅写入 `objectClass: group` 并不足以创建完整的 AD 组对象。

LDIF 的常见 `changetype` 包括 `add`、`modify`、`modrdn` 和 `delete`。其中 `modify` 条目还需要明确使用 `add`、`replace` 或 `delete` 哪一种属性修改操作，并以单独一行的连字符（`-`）结束每个修改段。

使用 LDIF 可以把架构扩展写成可审查的文本。通过添加或修改 `attributeSchema` 与 `classSchema` 对象，管理员能够使用 Windows 自带的 `ldifde` 或其他 LDAP/LDIF 客户端提交定义；提交过程仍由 Schema Master 的目录服务执行权限和架构一致性校验。

下面的 LDIF 示例先创建用于保存楼宇名称的单值 Unicode 字符串属性，再创建允许使用该属性的辅助类。字符串语法采用 `attributeSyntax: 2.5.5.12` 与 `oMSyntax: 64`；原本用于目录对象 DN 的 `2.5.5.1` / `127` 组合不适合保存普通楼宇名称。示例 OID `1.2.3.4.111.*` 仅用于教学，实际部署必须替换为组织合法分配且尚未占用的 OID：

~~~
dn: cn=myCorp-ITUserBuilding,cn=schema,cn=configuration,dc=X
changetype: add
cn: myCorp-ITUserBuilding
adminDisplayName: myCorp-ITUserBuilding
attributeID: 1.2.3.4.111.1
attributeSyntax: 2.5.5.12
oMSyntax: 64
isSingleValued: TRUE
isMemberOfPartialAttributeSet: FALSE
searchFlags: 0
lDAPDisplayName: myCorp-ITUserBuilding
objectClass: attributeSchema

dn:
changetype: modify
add: schemaUpdateNow
schemaUpdateNow: 1
-

dn: cn=myCorp-ITUser,cn=schema,cn=configuration,dc=X
changetype: add
objectClass: classSchema
cn: myCorp-ITUser
adminDisplayName: myCorp-ITUser
description: Class for MyCorp Employees
lDAPDisplayName: myCorp-ITUser
governsID: 1.2.3.4.111.2
objectClassCategory: 3
subClassOf: top
mayContain: myCorp-ITUserBuilding

dn:
changetype: modify
add: schemaUpdateNow
schemaUpdateNow: 1
-
~~~

导入这个示例前，应将命令中的 `<SchemaMasterFQDN>` 替换为当前架构主机的完整域名，并将占位符 DN 替换为实际的架构命名上下文（Schema Naming Context，Schema NC）的 DN。可以使用 `ldifde` 的 `-c` 开关和宏扩展功能完成替换：

~~~
C:\> ldifde -i -s <SchemaMasterFQDN> -f schema-extension.ldf -c "cn=schema,cn=configuration,dc=x" "#schemaNamingContext"
~~~

创建 `attributeSchema` 和 `classSchema` 对象时，必须满足各自的必需字段及唯一性约束。示例显式给出了与 DN 中 RDN 一致的 `cn`、管理显示名、索引标志和 GC 部分属性集标志。`schemaIDGUID` 可以由 DC 在创建架构对象时自动生成，但这会使同一扩展分别安装在不同林时生成不同 GUID；如果应用或对象特定 ACE 需要跨环境使用同一架构 GUID，应在正式发行的 LDIF 中为类和属性预先分配唯一 GUID，并按 LDIF 的二进制值规则编码。由于辅助类的 `mayContain` 引用了新属性，必须先创建属性，再创建辅助类。

此外，在通过 `lDAPDisplayName` 引用新属性之前，还需要刷新架构缓存。否则，系统可能无法根据名称查找到新属性。为此，需要对 RootDSE（空 DN）执行修改操作，并写入 `schemaUpdateNow` 属性。

在 `mayContain` 中引用属性 OID `1.2.3.4.111.1`，可以避免依赖新属性的 LDAP 显示名称进行名称解析，但不能把这一点解释为新架构已立即在所有 DC 上生效。后续使用该属性创建或修改目录对象之前，仍须确认处理请求的 DC 已收到 Schema NC 更新并完成架构缓存刷新。

**辅助类的定义与应用是两步。** 示例仅创建 `myCorp-ITUser` 辅助类，并把新属性列为该类的可选属性；它尚未把辅助类赋给 `user` 对象。若要让用户对象实际保存该字段，有两种不同的关联方式：

- **静态关联**：将辅助类加入 `user` 类的 `classSchema!auxiliaryClass`，使该类的现有和新建实例均获得辅助类的可选属性。这是对整个结构类的架构修改，不会把辅助类名称自动写入已有对象的 `objectClass`；对已存在的类新增静态辅助类时，也不能借此引入新的必需属性。
- **动态关联**：当林功能级别至少为 Windows Server 2003 时，可通过 LDAP Modify 将辅助类加入指定用户对象的 `objectClass`，只影响这个对象。如果辅助类引入了对象尚未具备的必需属性，应在同一 LDAP Modify 请求中补齐所需属性值，使修改后的对象满足有效类集合的必需属性约束；已经存在且符合约束的属性值无需重复添加。解除动态关联时，应根据对象剩余的结构类、静态辅助类和动态辅助类重新判断属性是否合法。MS-ADTS §3.1.1.3.1.1.5 规定，客户端先清理该辅助类的属性值，再从 objectClass 中移除该类。若属性同时属于其他有效类，尤其是其必需属性，不应直接套用批量清理操作；共享属性的具体修改行为需要在测试环境验证。如果动态辅助类继承另一辅助类，添加子类时父类也会加入对象的有效类集合；移除子类不会自动移除父类，只有依赖该父类的子辅助类均已解除关联后，才可移除父类。应在测试环境验证解除关联及属性清理的修改顺序。

辅助类不能单独实例化为普通目录对象。对象允许使用的属性由其结构类、继承关系及关联的辅助类共同决定，包括系统定义和非系统定义的必需属性与可选属性。属性出现在 Schema NC 中，只表示目录中存在该属性定义；实际写入还必须满足对象的有效类约束、属性语法及访问权限。静态关联和动态关联在作用范围、`objectClass` 返回值及必需属性约束上不同，不能视为同一种操作。参见 [MS-ADTS：Auxiliary Classes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b24cec6c-170a-4c58-832a-a031cd9a58ea)、[Microsoft Learn：Adding an Auxiliary Class to an Object Instance](https://learn.microsoft.com/en-us/windows/win32/ad/adding-an-auxiliary-class-to-an-object-instance)。

完成导入后，应将 LDIF 文件、导入日志及验证结果一并归档，作为架构变更记录。LDIF 记录计划执行的操作，导入日志和目录查询结果则用于确认实际完成的变更。

#### 修改架构时系统执行的检查

创建新的类或属性时，Active Directory 会执行一系列检查，以确认架构数据有效。表 17-1 列出了创建属性时系统执行的检查，表 17-2 列出了创建类时执行的检查。

以下两表描述活动架构定义的一般校验规则；失效定义参与唯一性检查的具体例外，以及 linkID 和 msDS-IntId 的独立约束，见后文 Defunct 小节。

表 17-1. 创建新属性时需要关注的主要检查

| 属性 | 检查内容 |
| --- | --- |
| `lDAPDisplayName` | 必须在架构中唯一，并符合 LDAP 显示名称 的命名规则。 |
| `attributeID` | 对应的属性 OID 必须唯一，不能与已有属性或类的 OID 冲突。 |
| `mAPIID` | 如果设置，必须符合 MAPI 属性标识的分配要求，不能与已有定义冲突。 |
| `schemaIDGUID` | 必须唯一，用于标识该架构属性。 |
| `attributeSyntax` 与 `oMSyntax` | 两者必须是协议定义中允许的有效组合；不能任意搭配。某些语法还要求设置 `oMObjectClass`。 |
| `rangeLower`、`rangeUpper` | 若同时设置，范围下限不得大于上限；上下限相等时表示仅允许该单一边界值（或长度），并非无效定义。范围值及其解释还必须符合属性语法。 |
| `linkID` | 用于定义链接属性。链接 ID 必须遵循偶数/奇数配对规则，反向链接必须对应有效的正向链接，且链接 ID 不能与已有链接冲突。 |
| `searchFlags` | 是多个位标志的组合，控制索引、ANR、机密属性等行为。设置某一标志前必须确认该属性语法和架构类别满足相应要求。索引标志不授予读取权限；机密属性标志涉及额外的访问检查，与 PAS 成员资格是不同的配置。 |

表 17-2. 创建新类时需要关注的主要检查

| 属性 | 检查内容 |
| --- | --- |
| `lDAPDisplayName` | 必须在架构中唯一，并符合命名规则。 |
| `governsID` | 类的 OID 必须唯一，不能与其他类或属性的 OID 冲突。 |
| `schemaIDGUID` | 必须唯一，用于标识该架构类。 |
| `subClassOf` | 必须引用已经存在的类，并遵守结构类、抽象类和辅助类之间的继承规则。 |
| `rDNAttID` | 必须引用已存在且语法适用于 RDN 的属性；RDN 属性必须是目录服务支持的 Unicode 字符串语法。 |
| `mayContain` | 引用一个或多个已存在的 `attributeSchema` 属性，定义该类实例允许包含的可选属性。它不是类引用。 |
| `systemMayContain` | 由系统维护的可选属性列表，引用的是属性定义，不是对象类。 |
| `mustContain` | 引用已存在的属性定义，规定实例必须具有的属性。创建类之后不能像调整 `mayContain` 那样随意修改该列表；类设计时应事先确定必需属性。 |
| `systemMustContain` | 由系统维护的必需属性列表，引用的是属性定义。 |
| `auxiliaryClass` | 引用已存在的辅助类（Auxiliary Class）定义；被引用类的 `objectClassCategory` 必须为 `3`。 |
| `systemAuxiliaryClass` | 由系统维护的辅助类列表；被引用类必须是辅助类。 |
| `possSuperiors` | 引用允许作为该类对象父容器的结构类或 88 类；被引用类的 `objectClassCategory` 必须为 `1`（Structural）或 `0`（88-class）。 |
| `systemPossSuperiors` | 由系统维护的允许父类列表；被引用类必须符合结构类或 88 类的要求。 |

`mayContain` 和 `mustContain` 引用属性定义，分别描述类直接声明的可选属性和必需属性。判断具体对象的有效属性集合时，还须考虑继承的类、关联的辅助类及 `systemMayContain`、`systemMustContain` 等系统定义列表。`auxiliaryClass` 和 `possSuperiors` 引用类定义，分别描述辅助类关联和允许的父容器类型。

参考：[Microsoft Learn：Attribute-Schema Class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-attributeschema)、[Microsoft Learn：Class-Schema Class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-classschema)、[MS-ADTS：Schema Objects](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/)。

#### 使类和属性失效（Defunct）

Active Directory 不提供普通意义上的架构对象删除操作。类和属性创建并复制到林中后，就成为该林架构的一部分。对于已经停止使用的定义，管理员可以将其标记为失效（Defunct）。失效后，目录服务不再把该定义作为有效的类或属性用于创建新对象和写入属性值。

失效状态由架构对象的 `isDefunct` 属性表示。将其设置为 `TRUE` 后，该定义仍保留在 Schema NC 中；已有目录对象及其属性值也会继续保留。失效操作改变的是架构定义的可用状态，不会替管理员清理依赖它的数据。

**使属性失效前**

属性仍被活动类引用时，必须先解除这些引用。需要检查：

- 活动类的 `mustContain`、`systemMustContain`、`mayContain` 和 `systemMayContain` 是否仍引用该属性；
- 是否有类将该属性用作相对可分辨名称属性（`rDNAttID`）；
- 应用程序、同步规则或管理脚本是否仍读取或写入该属性；
- 现有目录对象中是否仍保存该属性值。

解除活动类对该属性的引用是失效操作的架构前提。若现有对象仍保存该属性值，应先通过正常 LDAP 读取、迁移或清理数据，再将其标记为失效。在 Windows Server 2003 及更高林功能级别下，属性失效后不能再通过常规 LDAP 读取该属性的实例值，因此不能将数据迁移推迟到失效之后。

**使类失效前**

类仍被其他活动类引用时，也不能直接失效。需要检查：

- 是否仍被其他类的 `subClassOf` 引用；
- 是否仍被其他类的 `auxiliaryClass` 或 `systemAuxiliaryClass` 引用；
- 是否仍被其他类的 `possSuperiors` 或 `systemPossSuperiors` 引用；
- 目录中是否仍存在该类的对象实例；
- 应用程序是否仍依赖该类创建、查询或识别对象。

解除活动类之间的引用后，还应评估现有对象实例及应用依赖，并按迁移计划处理。将类标记为失效不会自动删除该类已有的实例；实例是否需要先行迁移或删除取决于业务目标，不是失效操作一律要求的目录数据清空步骤。

**失效后的状态**

失效的 `attributeSchema` 和 `classSchema` 对象仍保留在 Schema NC 中，目录服务拒绝使用失效类创建新实例，也拒绝写入失效属性。在 Windows Server 2003 及更高林功能级别下，失效属性的既有实例值不能通过常规 LDAP 读取；失效类的既有对象仍可通过 `(objectClass=*)` 等通用筛选条件查询。管理员仍能检查架构定义，但应在停用属性前完成旧值导出或迁移。

**失效类或属性的 OID 返回行为。** 当 `objectClass`、`mustContain`、`mayContain`、`subClassOf` 或 `auxiliaryClass` 等采用架构标识符的属性引用失效定义时，AD DS 在读取结果中返回相应的 `governsID` 或 `attributeID`（OID），而不再将其转换成原来的 `lDAPDisplayName`。因此，排查历史对象时，不能仅以 LDAP 类名或属性名字符串匹配结果；迁移和审计工具还应能够识别这些 OID。此规则适用于达到 Windows Server 2003 及更高林功能级别的环境，旧林功能级别的 Defunct 查询行为不同。

例如，将自定义属性 `contosoEmployeeCode` 标记为失效后，已有用户对象中的属性值不会自动消失，但在现代林功能级别下已不能像活动属性那样正常读取。因此，应先导出并迁移属性值，再执行失效操作。对于失效类，原有对象实例仍留在目录中，应结合应用迁移计划处理。

因此，停用某个应用时，应先迁移数据并更新依赖该类或属性的应用程序，再检查目录中是否还存在相关引用和对象实例，最后执行失效操作。

**重新启用失效对象**

满足架构验证规则时，可以将 `isDefunct` 改回 `FALSE`，重新启用该定义。重新启用时，目录服务会重新检查架构对象定义及其依赖关系。重新启用恢复架构定义的可用状态；已迁移或删除的数据及应用程序配置需要另行恢复。

架构对象失效或重新启用后，变更需要通过 Schema NC 复制传播，各 DC 还要更新自己的架构缓存。若要在某台 DC 上立即使用变更，应先确认该 DC 已收到 Schema NC 更新，再按前文介绍的方法刷新该 DC 的架构缓存。

**架构标识的后续处理**

失效对象仍保留在 Schema NC 中，且不会自动被删除或重命名。对于 Windows Server 2003 及更高林功能级别，协议的架构唯一性检查允许在满足相关约束时，将失效定义原有的 OID、`lDAPDisplayName` 或 `schemaIDGUID` 用于替代定义；这不表示标识会被自动释放，也不表示可以复用仍在使用中的标识。MS-ADTS §3.1.1.2.3 对此类唯一性检查规定了例外：在 Windows Server 2003 及更高林功能级别下，除活动架构对象外，设置 FLAG_ATTR_IS_RDN 的属性以及被任一架构类 rDNAttID 引用的属性仍属于检查集合。msDS-IntId 和非零 linkID 则具有独立的全 Schema NC 唯一性约束，不随林功能级别改变。OID、LDAP 显示名称和 schemaIDGUID 分别承担不同的标识职责。`attributeID` 和 `governsID` 分别保存属性与类的 OID；`schemaIDGUID` 用于架构定义的 GUID 标识，也可参与对象特定 ACE 的授权匹配；`msDS-IntId` 是目录服务使用的内部属性标识符；`linkID` 则标识链接属性及其正向、反向关系。这些标识符的用途与唯一性检查范围不同。某一标识满足复用条件，不代表其他标识也必然满足唯一性检查。尤其是 schemaIDGUID 还可能被对象特定 ACE 引用，替换定义时应评估既有安全描述符的授权语义。新建独立类和属性仍应优先分配新的组织 OID 和名称；若为修复错误定义而重用失效标识，必须检查旧对象依赖、唯一性规则和重新启用旧定义时可能产生的冲突。

在 AD Schema MMC 中，可以通过“视图”→“失效对象”显示已失效的类和属性，查看历史架构扩展及其迁移情况。

参考：[Microsoft Learn：Disabling Existing Classes and Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/disabling-existing-classes-and-attributes)、[MS-ADTS：Effects of Defunct Attributes and Classes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/fe577946-f34c-4a34-a38d-5a67f8943229)、[MS-ADTS：Schema Attributes and Uniqueness](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9)。

#### 缓解架构冲突

架构冲突通常发生在不同供应商或内部团队为类、属性分配了重复的标识符，或创建了重复的 LDAP 显示名称。最严重的情况之一，是第三方扩展错误地使用了不属于自己的 OID 命名空间。导入时，目录服务会检查当前架构中的唯一性；但某些冲突只有在以后安装 Microsoft 架构更新或运行 `adprep` 时才会暴露。

**OID 冲突对架构升级的影响**

架构对象使用 OID 作为稳定标识。Microsoft 发布新版本 Windows Server 时，`adprep` 会向现有林导入该版本需要的架构定义。如果林中已有第三方对象占用了 Microsoft 后续版本要使用的 OID，升级过程就无法把新的定义作为独立架构对象加入林中。结果可能是架构准备失败，域控制器升级或新版本域控制器部署也就无法按计划继续。

因此，自定义架构扩展必须使用组织自己获得并管理的 OID 命名空间，并维护完整的 OID 分配记录。不能从网上随意复制一段 OID，也不能因为某个编号当前没有出现在自己的林中，就推断它属于组织。

**adprep 的 LDIF 签名**

从 Windows Server 2008 开始，Microsoft 对随 Windows Server 提供的架构更新文件增加了数字签名验证机制。架构更新使用配套的编录文件（Catalog File）验证文件来源和完整性。管理员不应直接编辑 Microsoft 提供的架构 LDIF 来删除冲突条目或绕过验证；这样会破坏签名验证，也会使林中的架构偏离 Microsoft 发布的标准定义。

`ldifde` 的 `-$` 参数用于指定验证 Microsoft 签名架构 LDIF 时使用的配套编录文件。该参数属于 Microsoft 架构更新包的签名验证流程，不是导入普通自定义 LDIF 扩展时必须使用的通用参数，也不是解决 OID 冲突的开关。

**发现冲突后的处理顺序**

如果架构升级因自定义对象与 Microsoft 定义冲突而失败，应先根据 `adprep` 输出和架构对象信息确认冲突的 OID、LDAP 显示名称 及对象类型，再制定迁移方案。处理顺序如下：

1. **备份并记录现状**：备份系统状态，导出冲突架构对象及其引用关系，记录相关对象实例和属性值。系统状态备份是目录恢复计划的一部分，并不提供单个架构扩展的事务回滚能力。已复制的架构变更需要通过受支持的迁移、失效或林恢复流程处理。
2. **确认依赖关系**：检查冲突属性是否被活动类引用、是否被加入 PAS、是否被应用程序或同步系统使用；检查冲突类是否仍有实例或被其他类继承、引用。
3. **迁移数据和应用依赖**：为替代定义分配组织自己的新 OID 和唯一 LDAP 显示名称，创建新属性或类，并更新应用程序、脚本、同步规则和管理工具。
4. **迁移现有对象数据**：把旧属性值迁移到新属性；若冲突涉及类，则按新类定义创建或迁移对象实例，并验证查询和应用功能。
5. **解除旧定义引用并标记失效**：移除活动类对旧定义的引用，清理旧属性值或旧类实例，确认满足失效条件后再将旧架构对象标记为 Defunct。
6. **重新执行架构准备**：确认新旧定义及依赖关系符合架构约束后，再按 Microsoft 支持的流程运行对应版本的 `adprep`。重新运行前应检查架构主机的复制健康状态，并结合 adprep 日志确认先前已成功执行的操作；不能假定失败的准备过程未留下任何架构变更。

标记失效仅改变架构定义的可用状态，失效对象仍保留在架构中。替代定义能否使用旧 OID 或名称，取决于林功能级别及对应标识符的唯一性检查；旧架构对象的 DN 仍然存在，不能直接在相同 DN 创建新对象。具体如何处理冲突，必须依据冲突类型和 Microsoft 的架构升级错误信息制定方案。涉及 Microsoft 保留 OID 或系统架构对象时，应使用 Microsoft 支持的修复指导，不要自行重命名或重新分配系统定义。

参考：[Microsoft Learn：Prepare a Forest for a Windows Server Domain Controller](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/upgrade-domain-controllers)、[Microsoft Learn：Adprep](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/adprep)、[RFC 2849：LDAP Data Interchange Format](https://www.rfc-editor.org/rfc/rfc2849)。


### 17.4 本章小结

Active Directory 架构定义了林中可以创建的对象类、属性及其相互关系。扩展架构能够让目录保存组织和应用程序需要的数据，但这类变更会成为林级架构的一部分，并通过 Schema NC 复制到林中的域控制器。因此，架构扩展必须经过需求评估、数据建模、OID 分配、兼容性审查和变更审批。

本章介绍了架构扩展的主要工作：

- **确定数据是否适合存入 AD**：先检查现有类和属性，再决定是否创建新的架构定义；同时评估数据敏感性、更新频率、复制范围和 GC 查询需求。
- **设计类和属性**：明确 OID、LDAP 显示名称、属性语法、取值范围、多值性、索引、PAS 和敏感属性的复制与访问控制要求；需要让多个对象类共享属性时，评估辅助类的适用性。
- **实施架构变更**：使用 Schema MMC、LDIF 或 LDAP 接口创建架构对象，并向当前 Schema Master 提交架构定义的写入请求。LDIF 多条目导入失败时，应检查已成功提交的变更。
- **理解架构缓存**：区分架构命名上下文（Schema NC）的复制与各 DC 的架构缓存刷新；`schemaUpdateNow` 只刷新执行该操作的 DC。
- **管理失效对象**：将类或属性标记为 Defunct 后，目录服务不再允许用该定义创建新对象或写入属性值；Schema NC 中仍保留原定义，现有对象和属性值需要另行迁移或清理；应在停用属性之前完成必要的数据导出。
- **处理架构冲突**：使用组织分配的 OID，维护架构清单；发生冲突时先确认依赖并迁移数据，再按支持的流程处理旧定义和架构升级。

架构扩展的目标是建立语义明确、可长期维护的数据模型。每项变更都应记录其所有者、用途和依赖关系，并制定失败处理与恢复方案。系统状态备份不能作为单次架构扩展的事务回滚机制。域控制器恢复、对象恢复与林恢复的适用条件将在第 18 章进一步介绍。

---

## 第 18 章 备份、恢复和维护

Active Directory 的日常运行依赖多个域控制器、目录复制、DNS 和 SYSVOL 等组件。单台域控制器故障并不一定意味着整个域不可用，但目录数据损坏、误删对象、复制异常或 FSMO 角色持有者永久丢失，都可能影响身份验证和目录管理。组织应根据故障范围预先制定恢复方案，并通过演练验证恢复所需的备份、权限和基础设施是否可用。

在第 17 章讨论架构变更的恢复边界之后，本章介绍如何备份域控制器的系统状态，如何根据故障范围选择重建、非权威还原或权威还原，如何使用 Active Directory 回收站恢复已删除对象，以及如何处理 FSMO 角色故障。最后还会介绍可重启的目录服务、数据库维护和其他预防性维护操作。单台 DC 恢复、目录对象恢复和整个林恢复具有不同的目标、前提条件及操作范围。

### 18.1 备份 Active Directory

Active Directory Domain Services（AD DS）是由多个域控制器（Domain Controller，DC）共同维护的分布式目录服务。域控制器通过复制实现目录数据的最终一致性。备份应采用受支持的系统状态备份（System State Backup）或经过验证、支持 AD DS 的备份方案，以保存恢复所需的一致状态。单独复制 `ntds.dit`、事务日志或普通虚拟机磁盘镜像无法替代受支持的目录备份流程。

#### 系统状态备份的组成

系统状态备份包含恢复 Windows Server 关键系统组件所需的数据。对于域控制器，重点包括：

- **AD DS 数据库与事务日志**：包括目录对象、属性及其复制元数据。
- **SYSVOL**：保存组策略模板（GPT）、登录脚本等需要在域控制器之间复制的文件。
- **注册表与启动相关组件**：恢复系统配置和启动所需的信息。
- **其他受保护的系统组件**：具体内容取决于 Windows Server 版本及服务器安装的角色，例如是否同时运行证书服务。

系统状态备份可以在 AD DS 正常运行时执行。Windows Server Backup 使用卷影复制服务（Volume Shadow Copy Service，VSS）协调备份过程，以便在服务运行期间获得一致的备份数据。VSS 请求程序发起备份请求，提供程序创建卷影副本，写入程序协调应用程序数据的一致性。AD DS 通过 NTDS Writer 协调目录数据库及事务日志的备份。仅创建磁盘卷影副本并不等同于完成受支持的 AD DS 系统状态备份。

> **核心区别**：系统状态备份保存的是一组可用于恢复域控制器的系统组件，不等于只备份 `ntds.dit`。恢复域控制器时，也不能只把数据库文件复制回原目录。

#### 使用 Windows Server Backup 或 wbadmin

历史界面：前三图为早期 NT Backup 向导、进阶模式和计划任务；后两图为早期 Windows Server Backup 界面及错误示例。现代备份操作以本节命令和当前版本支持条件为准。

![NT Backup or Restore Wizard](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663533.webp)

图 18-1. NT 备份或还原向导

![Advanced mode NT backup](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663534.webp)

图 18-2. 高级模式 NT 备份

![Scheduling NT Backup](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663535.webp)

图 18-3. 计划 NT 备份

![Windows Server Backup](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663536.webp)

图 18-4. Windows Server 备份

![Windows Server Backup error](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663537.webp)

图 18-5. Windows Server 备份错误

Windows Server Backup 可以通过图形界面执行系统状态备份；在自动化环境中，也可以使用 `wbadmin`。下面的示例将系统状态备份保存到独立的 E: 卷：

~~~powershell
PS C:\> wbadmin start systemstatebackup -backupTarget:E:
~~~

执行该命令时，需要在以管理员身份运行的命令行环境中执行。执行账户必须属于 Administrators 或 Backup Operators 组，或拥有等效的委派权限。备份完成后，可以列出可用备份版本：

~~~powershell
PS C:\> wbadmin get versions -backupTarget:E:
~~~

输出中包含备份时间和版本标识。恢复时需要使用对应的版本标识，因此应将备份时间、目标位置和执行结果纳入备份记录。

备份副本应独立于被保护的域控制器保存。生产环境应将备份存放在独立存储或受控的远程备份位置，并限制能够读取、删除或覆盖备份的账户。域控制器备份本身包含高度敏感的目录数据，应按特权凭据材料保护。备份存储应采用独立的访问控制、加密及删除保护，并将恢复所需的密钥和授权纳入恢复演练，避免生产域失效时无法访问备份。

#### 备份计划与恢复边界

备份计划应覆盖林中的每个域，保留可用于恢复的可写域控制器备份，并明确备份来源与恢复目标。虚拟化环境中的 VM-Generation ID 支持目录服务识别某些虚拟机状态回退，并采取复制保护措施；该机制不替代独立备份，也不保证任意快照都适用于目录或林恢复。备份任务成功后，还应定期验证备份的可读性及版本标识，并在隔离实验环境中演练恢复流程。

还需要关注已删除对象的保留期限。AD DS 会保留删除状态一段时间，以便删除操作复制到其他域控制器。如果恢复的备份过旧，可能重新引入已经在其他域控制器上清理的对象，形成残留对象（Lingering Objects）或复制一致性问题。不同林的有效墓碑生存期可能不同，例如 60 天或 180 天。恢复前应检查当前林的实际配置，并遵循适用于当前 Windows Server 版本的林恢复指南。

可以通过 Active Directory PowerShell 模块检查目录服务对象上的相关属性：

~~~powershell
PS C:\> $directoryServiceDN = "CN=Directory Service,CN=Windows NT,CN=Services,CN=Configuration,DC=corp,DC=example"
PS C:\> Get-ADObject -Identity $directoryServiceDN -Properties tombstoneLifetime,msDS-DeletedObjectLifetime |
    Select-Object DistinguishedName,tombstoneLifetime,msDS-DeletedObjectLifetime
~~~

其中，`tombstoneLifetime` 与 `msDS-DeletedObjectLifetime` 共同决定删除对象在目录中的保留阶段。启用 AD 回收站后，`msDS-DeletedObjectLifetime` 控制对象处于已删除状态的保留时间，未配置时采用有效的 `tombstoneLifetime` 值。`tombstoneLifetime` 还涉及墓碑或回收对象的保留及目录复制安全边界。备份恢复的年龄限制应依据有效的墓碑生存期及适用的恢复指南判断，不能简单将两个保留期限相加作为备份有效期。恢复前必须确认备份时间、林内复制状态和删除对象保留配置。

**备份、恢复与验证流程**

1. 定期创建系统状态备份，并将备份存放在独立、受控的存储位置。
2. 记录备份版本、所属域控制器、所在域和备份时间。
3. 监控 AD DS 复制与 SYSVOL 复制健康状况，避免把已经损坏或不一致的状态当作可信备份源。
4. 定期在隔离环境中演练恢复，并根据恢复场景验证域控制器启动、目录服务、DNS、SYSVOL 和复制功能；林恢复演练应在隔离环境中验证恢复后的复制拓扑。

参考：[Microsoft Learn：Back up the System State data](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-backing-up-system-state)、[wbadmin start systemstatebackup](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wbadmin-start-systemstatebackup)。

### 18.2 还原域控制器

域控制器发生故障时，应根据可用域控制器的数量、目录数据的完整性及业务依赖关系选择恢复方式。评估范围包括故障 DC 持有的 FSMO 角色、全局编录（Global Catalog，GC）功能、DNS 服务及依赖该 DC 的业务系统。

如果域中还有健康的 DC，通常可以通过重新部署一台服务器并将其提升为域控制器来恢复冗余。只有当需要保留故障 DC 的本地状态、无法通过重新部署满足恢复目标，或正在执行专门的灾难恢复计划时，才考虑从系统状态备份恢复。

#### 故障范围评估

排查时重点确认以下信息：

- **健康 DC 的数量**：如果只剩一台健康 DC，域已经失去域控制器冗余；该 DC 再发生故障时，域身份验证和目录查询可能无法正常进行。
- **FSMO 角色持有者**：角色持有者仍可正常通信时，可以转移角色；确认其永久不可用且业务需要该角色时，可以夺取角色。
- **GC 与 DNS 的可用性**：GC 提供林范围的目录查询，并参与特定登录场景中的通用组成员身份解析；DNS 支持域控制器及相关服务的定位。
- **目录复制状态**：确认其他 DC 的目录数据是否可信，并检查各命名上下文的复制状态。复制成功只表示复制操作正常完成，并不能证明目录中不存在已复制的误删除或错误配置。
- **SYSVOL 复制状态**：SYSVOL 保存组策略文件和登录脚本，其复制状态与 AD DS 数据库复制不是同一个检查项。

可以先使用以下命令了解域控制器和 FSMO 角色：

~~~powershell
PS C:\> Get-ADDomainController -Filter * |
    Select-Object HostName,Site,IsGlobalCatalog,IsReadOnly

C:\> netdom query fsmo

C:\> repadmin /replsummary
~~~

这些命令分别帮助确认 DC 清单、FSMO 角色持有者和复制概况。若复制伙伴存在严重错误，应先查明数据是否可信，再决定恢复方式。

#### 其他 DC 健康时：重建并重新提升

历史界面：Windows Server 2008 的故障 DC 删除确认对话框。

![Windows Server 2008 removing a failed domain controller](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663538.webp)

图 18-6. Windows Server 2008 移除故障域控制器

如果故障 DC 已经无法修复，而其他 DC 仍保存正确的目录数据，常见做法是清理故障 DC 的目录元数据，然后重建服务器并重新提升为 DC。

需要区分两种情况：

- **可以正常降级的 DC**：优先执行正常降级流程，让 AD DS 正常移除该 DC 的角色和相关目录信息。
- **永久离线、无法正常降级的 DC**：需要执行元数据清理（Metadata Cleanup），从目录复制拓扑中移除已经不存在的 DC。

在当前 Windows Server 管理工具中，可以使用 Active Directory 用户和计算机（ADUC）或 Active Directory 管理中心（ADAC）执行元数据清理。删除域控制器对象时，应明确确认该 DC 已永久脱机、不能再正常降级。使用支持自动元数据清理的 RSAT 管理工具删除永久脱机的域控制器时，工具会同时清理相关目录元数据。Active Directory 站点和服务中对应的 NTDS Settings 对象及服务器对象也需要检查。

`ntdsutil metadata cleanup` 提供命令行元数据清理方式，适用于图形管理工具不可用或需要脚本化操作的环境。

元数据清理完成后，确认旧 DC 不再出现在域控制器列表和站点拓扑中，并检查相关 DNS 记录。若故障 DC 原先持有 FSMO 角色，应核实元数据清理后的角色归属，并处理尚未恢复的角色。随后重新安装服务器、配置 DNS 客户端指向健康的域 DNS，并将其提升为域控制器。

现代 Windows Server 可以使用 AD DS Deployment PowerShell 模块执行提升：

~~~powershell
PS C:\> Install-WindowsFeature AD-Domain-Services -IncludeManagementTools

PS C:\> Install-ADDSDomainController -DomainName "corp.example" -InstallDns -SiteName "Branch-Site"
~~~

执行提升前，必须确认服务器名称、静态 IP、DNS 客户端配置、站点与子网映射、时间同步和复制源都正确。提升过程中会要求设置 DSRM 密码；该密码用于目录服务还原模式下的本地维护登录，不是域用户密码。提升完成后，通过检查 AD DS、DNS、SYSVOL 和目录复制状态确认新 DC 已正常提供服务。

#### 使用 IFM 减少新 DC 的初始复制流量

历史资料：Windows Server 2003/2008 的 IFM 媒体准备与 dcpromo 向导。现代部署以本节 PowerShell 流程为准。

![Restoring to an alternate location](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663539.webp)

图 18-7. 还原到备用位置

![Contents of IFM media](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663540.webp)

图 18-8. IFM 媒体的内容

![Starting dcpromo in advanced mode](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663541.webp)

图 18-9. 以高级模式启动 dcpromo

![Using Install from Media](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663542.webp)

图 18-10. 使用从媒体安装

从媒体安装（Install from Media，IFM）使用预先生成的目录数据媒体部署新 DC，以减少初始目录复制流量。它适用于目录数据库较大、站点之间带宽有限，或需要通过受控介质向远程站点传送初始目录数据的场景。

IFM 媒体应从可信且健康的可写 DC 创建。它包含敏感的目录数据，必须加密传输并限制访问。RODC 安装媒体与可写 DC 安装媒体的内容不同，应根据目标域控制器的类型选择对应媒体。

在源 DC 上可以使用 `ntdsutil` 创建完整 IFM 媒体：

~~~text
C:\> ntdsutil
ntdsutil: activate instance ntds
ntdsutil: ifm
ifm: create full C:\IFM
ifm: quit
ntdsutil: quit
~~~

随后将媒体安全地传送到新服务器，并在提升过程中指定媒体路径：

~~~powershell
PS C:\> Install-ADDSDomainController -DomainName "corp.example" -InstallationMediaPath "C:\IFM" -InstallDns -SiteName "Branch-Site"
~~~

IFM 为新 DC 提供初始目录数据，而不是恢复原 DC 的复制身份。它不能替代域控制器备份，也不能用于在没有可用域控制器的情况下独立重建整个域。使用包含 SYSVOL 的 IFM 媒体时，还应验证 SYSVOL 的初始化和后续复制状态。新 DC 仍需连接可用的复制伙伴，通过目录复制获取安装媒体生成后发生的更新，并完成初始同步。

参考：[Microsoft Learn：Clean up AD DS server metadata](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-ds-metadata-cleanup)、[Install-ADDSDomainController](https://learn.microsoft.com/en-us/powershell/module/addsdeployment/install-addsdomaincontroller)、[Active Directory Forest Recovery：Redeploy remaining DCs](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-restore-additional-dcs)。

### 18.3 还原 Active Directory

Active Directory 的还原操作涉及两个层次：

- **系统状态还原（System State Restore）**：将某台 DC 的本地系统状态及 AD DS 数据恢复至备份时的状态。
- **权威还原（Authoritative Restore）**：在系统状态还原的基础上，将指定对象或子树标记为权威版本，使这些对象的更新能够复制到其他 DC。

系统状态还原与权威标记是不同层次的操作。常规系统状态还原采用非权威方式恢复 AD DS；需要恢复特定目录对象时，再根据恢复目标执行权威标记。系统状态还原本身不会自动撤销已经复制到其他 DC 的更改。

![按故障场景区分 AD 对象恢复、DC 恢复与新 DC 部署](./image/diagrams/ad-restore-decision.svg)

*补充示意图：三种不同场景的处理方式。IFM 是新 DC 部署的加速方法，不是 AD 数据恢复模式。*

#### 非权威还原与入站复制

当一台 DC 的本地数据库损坏或状态落后，而其他 DC 仍保存正确数据时，可以使用非权威还原。恢复后的 DC 会从健康复制伙伴接收更新，使本地目录重新与域内当前状态一致。

如果对象的删除操作已传播至其他复制伙伴，恢复后的 DC 将通过入站复制再次接收该删除更新。非权威还原的目的是让恢复的 DC 重新加入一致的复制拓扑。受支持的 AD DS 数据库还原会建立新的数据库调用标识（Invocation ID），使复制伙伴能够区分还原前后的更新序列。USN 是本地数据库的更新序列号，其比较范围受数据库调用标识约束；如果数据库状态回退而复制身份未相应改变，就可能发生 USN Rollback。

在支持 VM-Generation ID 的虚拟化平台上，Windows Server 2012 及后续版本的虚拟 DC 可以检测虚拟机世代标识的变化。检测到变化后，AD DS 会重置 Invocation ID 并废弃当前 RID 池，以降低复制更新被错误忽略及重复分配 SID 的风险。VM-Generation ID 是虚拟化平台提供的标识，与 AD DS 的 Invocation ID 不同。该保护机制不能恢复已经丢失的目录更新，也不能替代受支持的备份和林恢复流程。

#### 在 DSRM 中执行系统状态还原

历史界面：早期 DSRM 启动选项、NT Backup 与 Windows Server Backup 恢复向导。现代系统状态恢复以本节流程为准。

![Directory Services Restore Mode](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663543.webp)

图 18-11. 目录服务还原模式

![Backup or restore options](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663544.webp)

图 18-12. 备份或还原选项

![Restore selection](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663545.webp)

图 18-13. 还原选择

![Restore junction points](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663546.webp)

图 18-14. 还原交接点

![Selecting a backup to restore from with Windows Server Backup](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663547.webp)

图 18-15. 选择用于 Windows Server Backup 还原的备份

![System State Recovery location](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663548.webp)

图 18-16. 系统状态恢复位置

在恢复 AD DS 数据库之前，需要将域控制器启动到目录服务还原模式（Directory Services Restore Mode，DSRM）。DSRM 启动 Windows 时不启动 AD DS，使目录数据库处于离线状态，以便还原系统状态。登录时使用 DSRM 管理员账户及其密码，而不是依赖正在恢复的域身份验证服务。

可以在提升权限的命令提示符中设置 DSRM 启动模式并重启：

~~~powershell
C:\> bcdedit /set safeboot dsrepair
C:\> shutdown /r /t 0
~~~

进入 DSRM 后，先确认目标备份版本：

~~~powershell
C:\> wbadmin get versions -backupTarget:E:
~~~

然后选择正确的备份版本执行系统状态恢复。下面的时间仅为格式示例，实际执行时必须替换为备份列表中存在的版本标识：

~~~powershell
C:\> wbadmin start systemstaterecovery -version:03/31/2026-09:00 -backupTarget:E:
~~~

如果备份存放在网络共享中，还需要按实际情况指定备份位置和被备份计算机名称：

~~~powershell
C:\> wbadmin start systemstaterecovery -version:03/31/2026-09:00 -backupTarget:\\backup01\ADBackup -machine:DC01
~~~

如果本次仅执行非权威还原，系统状态恢复完成后可退出 DSRM 并重启；如果还需要执行对象权威还原，应先在 DSRM 中完成下文的权威标记，再执行以下命令：

~~~powershell
C:\> bcdedit /deletevalue safeboot
C:\> shutdown /r /t 0
~~~

重新启动后，等待 DC 与复制伙伴同步，并检查复制、DNS、SYSVOL 和系统事件日志。确认目录复制及相关服务正常后，再将该 DC 纳入正常服务范围。

> **注意：AD DS 与 SYSVOL 是两条不同的恢复边界。** `wbadmin` 的 `-authsysvol` 参数用于对 SYSVOL 执行权威同步，不等于将 AD DS 中的用户、组或 OU 对象标记为权威。SYSVOL 当前使用 DFS Replication（DFSR）时，应遵循对应的 DFSR 权威或非权威同步流程。非权威 SYSVOL 恢复从可信复制伙伴取得文件；权威 SYSVOL 恢复则指定可信的初始文件副本作为其他成员初始化同步的来源。AD DS 中的组策略容器（GPC）与 SYSVOL 中的组策略模板（GPT）分别通过目录复制和文件复制传播，因此恢复后还需检查两者的版本及内容是否匹配。

#### 权威还原与对象复制

假设某个用户或 OU 被误删，而且删除操作已经复制到其他 DC。此时仅执行系统状态还原是不够的：恢复后的 DC 会从伙伴接收删除操作，刚刚恢复的对象又会被删除。

如果林已启用 Active Directory Recycle Bin，并且对象仍处于可恢复的 Deleted Object 阶段，应优先使用 `Restore-ADObject`。只有回收站不可用，或对象已无法通过回收站恢复时，才考虑使用系统状态备份和权威还原。

权威还原的基本步骤是：

1. 选择一份包含目标对象删除前状态的有效系统状态备份。
2. 在隔离且受控的恢复流程中，将目标 DC 启动到 DSRM。
3. 恢复系统状态。
4. 在重新启动进入正常 AD DS 模式之前，使用 `ntdsutil` 将目标对象或最小必要子树标记为权威。
5. 重新启动并监控复制，确认恢复对象按预期传播到其他 DC。

恢复单个用户对象时，可以使用：

~~~text
C:\> ntdsutil "authoritative restore" "restore object CN=jsmith,OU=Sales,DC=corp,DC=example" q q
~~~

如果多个被删除对象位于同一个 OU，且确实需要恢复该 OU 下的整棵子树，可以使用：

~~~text
C:\> ntdsutil "authoritative restore" "restore subtree OU=Sales,DC=corp,DC=example" q q
~~~

应尽可能选择最小的恢复范围。权威还原一个 OU 子树时，该子树中的其他对象和属性也会回到备份时的状态；备份创建后对这些对象所做的合法修改可能因此丢失。单个用户的恢复应限定在目标对象及必要的关联数据范围内。

执行权威还原时，`ntdsutil` 会提高目标对象相关属性的复制版本号，使还原的属性值在后续复制冲突处理中取得优先地位。对于普通属性的并发更新，复制冲突判定依次考虑属性版本号、原始更新时间和原始 DSA 的 Invocation ID，而不是比较各 DC 的本地 USN。权威标记改变的是相关复制元数据，并不赋予该 DC 永久的优先写入地位。对于涉及链接属性（Linked Attributes）的对象，工具还可能生成用于恢复链接关系的 LDIF 文件。恢复用户、组或计算机对象时，应特别检查组成员关系等关联数据，恢复验收应同时检查对象属性及关联数据的完整性。以组成员关系为例，`member` 是正向链接，`memberOf` 是由目录服务维护的反向链接。支持链接值复制（LVR）的环境会分别跟踪正向链接的各个值；恢复用户对象并不等于恢复其他组对象上的所有成员链接。应根据权威还原工具生成的链接恢复文件及实际组成员关系，验证相关域中的链接是否完整，而不是直接写入 `memberOf`。

#### 完整权威还原与林恢复

完整权威还原会影响非常大范围的目录对象，可能覆盖大量在备份之后产生的有效更改。单对象恢复应采用回收站或限定范围的权威还原；林级灾难则应采用专门的林恢复流程。

如果整个林受到破坏，应采用 Active Directory 林恢复（Forest Recovery）流程。先确定可信备份并隔离不可信的可写 DC，再从备份恢复各域至少一台可写 DC。初始恢复阶段对 AD DS 执行非权威还原，并为各域首台恢复的可写 DC 建立权威 SYSVOL 副本；恢复过程应按域之间的依赖关系分阶段实施（以下为依据现代 Windows Server 林恢复指南补充的运维说明）：

1. 选择故障发生前经过验证的可信备份，隔离旧的可写 DC。每个域选择一台可写 DC 作为初始恢复节点；RODC 备份不能用于恢复可写 DC。
2. 首先恢复林根域，再恢复其他域；父域先于子域恢复。初始节点在隔离环境中验证目录数据及 SYSVOL。
3. 确立恢复后的 FSMO 角色持有者：林根域处理林级及本域角色，其他域处理各自的域级角色。清理不再恢复的旧可写 DC 元数据，并检查 DNS 定位记录。
4. 按林恢复指南调整域的 RID 分配状态，避免重新分配备份时间之后已经使用的 RID；同时根据故障性质处理凭据与信任关系。
5. 将已恢复的节点接入共同的隔离网络，验证跨域复制、DNS 和 GC 初始化状态。GC 完成所需目录分区同步后才能正常通告其服务。
6. 验证恢复环境后，重新建立备份并逐步部署其余 DC，恢复站点冗余及业务服务。备份之后丢失的对象、密码变更和配置需要另行核对；外部信任也可能需要重新建立。

上述阶段是恢复规划的概览，具体执行顺序及版本相关操作应以 [Microsoft Learn：Perform the initial recovery](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-perform-initial-recovery) 和 [恢复后清理](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/ad-forest-recovery-cleanup) 为准。参见 [Microsoft Learn：Determine how to recover the forest](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-determine-how-to-recover)。

参考：[Microsoft Learn：Perform a nonauthoritative restore of AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-perform-nonauthoritative-restore)、[Microsoft：Restore user accounts and groups in AD](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/retore-deleted-accounts-and-groups-in-ad)、[wbadmin start systemstaterecovery](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wbadmin-start-systemstaterecovery)。

### 18.4 使用快照

历史界面：使用 LDP 和 ADUC 连接已挂载的目录快照。

![Connecting to a mounted snapshot](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663549.webp)

图 18-17. 连接到已挂载的快照

![Connecting to a mounted snapshot with ADUC](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663550.webp)

图 18-18. 使用 ADUC 连接到已挂载的快照

Active Directory 数据库快照（Snapshot）利用卷影复制服务（VSS）保存某个时间点的目录数据库视图。该功能自 Windows Server 2008 引入，快照的数据仍依赖底层卷影复制存储，而非独立的完整数据库副本。管理员可以挂载快照，并通过 LDAP 客户端读取其中的历史数据，与当前目录进行比较。

快照的主要用途是**查看和比较历史目录状态**，例如确认某个用户在修改前的属性值、检查 OU 的历史结构，或查找需要恢复的属性值。生产 AD DS 的还原仍须采用受支持的恢复流程及相应备份。

在具有相应管理权限的域控制器上，使用 `ntdsutil` 创建、列出并挂载 AD DS 快照：

~~~text
C:\> ntdsutil
ntdsutil: activate instance ntds
ntdsutil: snapshot
snapshot: create
snapshot: list all
snapshot: mount <Snapshot-GUID>
~~~

挂载后，使用 `dsamain` 打开快照中的目录数据库，并通过独立的只读 LDAP 端点提供查询服务。`dsamain` 使用指定的数据库文件和 LDAP 端口，不会将快照实例加入生产目录复制拓扑：

~~~text
C:\> dsamain -dbpath "<MountedSnapshotPath>\Windows\NTDS\ntds.dit" -ldapport 51389
~~~

随后，可以使用 LDP 或其他 LDAP 客户端连接到本机的 51389 端口，读取快照中的目录对象。示例路径需要替换为实际挂载点及数据库在快照卷中的相对路径；端口必须未被其他服务占用。快照包含敏感目录数据，应限制访问，并避免将该 LDAP 端点暴露给不受信任的网络。需要将历史属性恢复到生产目录时，应先比较当前对象和快照对象，再通过受控的 LDAP 或 PowerShell 操作修改目标属性；历史属性值应通过目录服务接口写入，而非直接覆盖生产数据库文件。

使用完成后，停止 `dsamain`，再通过 `ntdsutil snapshot` 卸载快照；确认不再需要该历史状态后，可以使用 `ntdsutil` 的快照删除操作释放相关存储。卸载仅移除挂载点，快照仍然保留；删除快照才会释放其占用的相关存储资源。

参考：[Microsoft Learn：VSS Backup and Restore of the Active Directory](https://learn.microsoft.com/en-us/windows/win32/vss/vss-backup-and-restore-of-the-active-directory)。

### 18.5 Active Directory 回收站

Active Directory Recycle Bin（Active Directory 回收站）用于恢复意外删除的目录对象。该功能通过 AD DS 的目录对象生命周期管理机制实现：删除对象后，目录会在一段时间内保留对象的属性和状态，使管理员能够在不从系统状态备份恢复整台 DC 的情况下恢复原目录对象。

回收站不是默认启用的功能。启用前应确认林功能级别满足要求，并评估目录同步工具、审计系统和依赖删除事件的应用程序是否能够正确处理回收站状态。该功能启用后不能再禁用，因此应在变更前完成测试和审批。

#### 已删除对象的生命周期

删除 Active Directory 对象，并不意味着目录服务会立即从数据库中物理移除它。删除状态需要先复制到其他域控制器；保留删除记录使暂时离线的 DC 能在重新连接后通过复制获知删除操作。如果 DC 离线超过删除记录的有效保留期限，则可能出现滞留对象（Lingering Object）；此时不能依赖普通复制自动消除所有不一致。因此，AD 会在一段时间内保留已删除对象，再由垃圾回收（Garbage Collection）最终清理。

目录服务区分三种删除状态：**墓碑（Tombstone）、已删除对象（Deleted Object）和已回收对象（Recycled Object）。** 对象删除后的状态转换路径，取决于林是否启用了 Active Directory Recycle Bin。对于普通可删除对象，删除操作通常会将其移动到所属命名上下文的 Deleted Objects 容器，并修改其 RDN，使其包含删除标记和对象 GUID。`lastKnownParent` 记录原父容器，供恢复时使用。

| 状态 | 进入条件 | 保留的信息 | 能否通过回收站恢复 |
| --- | --- | --- | --- |
| Tombstone（墓碑） | 未启用 Recycle Bin 时，对象被删除后 | 大部分原始属性已被移除，只保留传播删除状态所需的信息 | 不能使用普通的 Recycle Bin 恢复流程 |
| Deleted Object（已删除对象） | 启用 Recycle Bin 时，对象刚被删除 | 几乎保留删除前的全部状态；少数属性例外 | 可以，在 Deleted Object Lifetime 到期前使用 `Restore-ADObject` |
| Recycled Object（已回收对象） | 启用 Recycle Bin，且 Deleted Object Lifetime 已到期 | 大部分原始属性已被清理，保留删除状态所需的信息 | 不能再通过普通的 Recycle Bin 恢复流程 |

![未启用和启用 Active Directory Recycle Bin 时，对象删除后的状态变化](./image/diagrams/ad-recycle-bin-lifecycle.svg)

*补充示意图：Tombstone 只对应未启用回收站的路径；启用回收站后，对象依次经过 Deleted Object 和 Recycled Object。*

**未启用回收站时：**

对象删除后会成为 Tombstone。它不再保留大部分原始属性，但仍会留在目录中一段时间，让删除状态能够复制到其他 DC。经过 Tombstone Lifetime 后，垃圾回收才会将其从数据库中清除。

**启用回收站时：**

对象删除后首先成为 Deleted Object。此时对象仍保留几乎全部原始属性，因此管理员可以在保留期限内使用 `Restore-ADObject` 将其恢复。等到 Deleted Object Lifetime 到期后，对象会转换为 Recycled Object；此时大部分原始属性已被清理，不能再通过普通的回收站恢复流程还原为原对象。Recycled Object 在墓碑生存期内继续保留，达到期限后由垃圾回收机制清理。

这两个保留期限由不同的目录属性控制：

- `msDS-DeletedObjectLifetime`：控制 Deleted Object 阶段持续多久。如果该属性没有显式设置，其有效值采用计算后的 `tombstoneLifetime`。
- `tombstoneLifetime`：未启用回收站时，控制 Tombstone 的保留时间；启用回收站时，控制 Recycled Object 的保留时间。

因此，启用回收站后，删除对象的完整保留过程通常包含两个阶段：先经过 Deleted Object Lifetime，再经过 Tombstone Lifetime。在 LDAP 属性层面，Tombstone 和 Deleted Object 均具有 `isDeleted=TRUE`，而 Recycled Object 同时具有 `isDeleted=TRUE` 和 `isRecycled=TRUE`。因此，仅检查 `isDeleted` 不能确定对象是否仍可通过回收站恢复。

Microsoft 协议规范对这些状态和期限有明确区分，可参阅 [MS-ADTS：Tombstone Lifetime and Deleted-Object Lifetime](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1887de08-2a9e-4694-95e2-898cde411180)、[MS-ADTS：Delete Operation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6c21dd2f-40cd-4963-90a2-a7f657f319a4) 和 [MS-ADTS：Deleted Objects Container](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf613581-7be9-4195-b8fd-f78f65bad6bc)。

![Deleted object lifecycle (without Active Directory Recycle Bin)](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663551.webp)

图 18-19. 未启用 Active Directory 回收站时已删除对象的生命周期

![Deleted object lifecycle with Active Directory Recycle Bin enabled](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663552.webp)

图 18-20. 启用 Active Directory 回收站后的已删除对象生命周期

> **注意**：垃圾回收会定期检查达到保留期限的对象并将其清理。它不是对象删除时立即执行的操作。

#### 启用回收站

启用 Active Directory Recycle Bin 前，需要确认林功能级别至少达到 Windows Server 2008 R2（各域功能级别也必须满足林功能级别的约束），并确保 Domain Naming Master FSMO 角色持有者可用。启用操作需要相应的林级管理权限。Windows Server 2008 R2 是该功能要求的最低林功能级别，并非现代部署推荐的操作系统版本。现代环境可以通过 Active Directory PowerShell 模块管理该功能。

下面的示例为 `corp.example` 林启用回收站：

~~~powershell
PS C:\> Enable-ADOptionalFeature -Identity 'Recycle Bin Feature' -Scope ForestOrConfigurationSet -Target 'corp.example'
~~~

启用操作是林范围的变更，且不可逆。执行前应确认功能级别、复制健康状况和应用程序兼容性；执行后应等待相关配置复制到林中的域控制器。启用回收站之前已经存在的 Tombstone 会转换为 Recycled Object，不能再通过回收站恢复；如果确实需要找回这些旧对象，只能评估使用启用回收站之前创建的 AD DS 备份执行权威还原。

#### 查找并恢复已删除对象

原有对象恢复层次示意图。

![Hierarchy for object recovery](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663553.webp)

图 18-21. 对象恢复的层次结构

使用 `Get-ADObject` 时，需要指定 `-IncludeDeletedObjects`，才能查询已删除对象。LDAP 客户端通常使用 Show Deleted 控制（OID `1.2.840.113556.1.4.417`）访问删除状态对象；查询 Recycled Object 则涉及 Show Recycled 控制（OID `1.2.840.113556.1.4.2064`）。这些控制改变搜索可见范围，不会绕过目录访问控制。下面先查找被删除的用户，再检查其对象标识和原父容器：

~~~powershell
PS C:\> $deleted = Get-ADObject -LDAPFilter '(&(isDeleted=TRUE)(objectClass=user)(sAMAccountName=jsmith)(!(isRecycled=TRUE)))' -IncludeDeletedObjects -Properties lastKnownParent,isDeleted,isRecycled

PS C:\> $deleted | Select-Object Name,ObjectGUID,LastKnownParent,isDeleted,isRecycled
~~~

同一个账户名称可能对应多次创建和删除的不同对象。确认查询只返回一个预期对象，并核对其 GUID、原父容器及删除状态后，使用对象 GUID 执行恢复：

~~~powershell
PS C:\> Restore-ADObject -Identity $deleted.ObjectGUID
~~~

默认情况下，对象会恢复到原来的父容器。如果原父容器已经不存在，或者希望将对象恢复到其他位置，可以使用 `-TargetPath` 指定新的父容器，并在必要时使用 `-NewName` 指定恢复后的名称。

恢复 OU 及其子对象时，需要先恢复父 OU，再恢复其中的用户、组、计算机和其他子对象。原因是子对象的 DN 依赖父容器；父对象尚未恢复时，子对象无法回到原来的目录路径。

回收站的主要价值，是在 Deleted Object 阶段保留对象属性及链接关系。恢复的是原目录对象，而不是创建同名的新对象；其 `objectGUID` 以及安全主体的 `objectSid` 得以保留。恢复后仍应检查对象的组成员关系、关键属性、委派权限和应用程序引用，确认恢复结果符合预期。组成员关系的检查应以组对象的正向链接 `member` 为依据，并结合系统维护的反向链接 `memberOf` 及账户的 `primaryGroupID`；`memberOf` 本身不包含主组关系。跨域成员关系还应在相关域的 DC 上确认复制结果。恢复目录对象不会自动恢复外部应用程序中已删除的数据，也不会撤销删除之后发生的其他目录变更。

参考：[Microsoft Learn：Enable and use Active Directory Recycle Bin](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/active-directory-recycle-bin?tabs=powershell)。

### 18.6 FSMO 角色恢复

Active Directory 采用多主机复制机制，大多数目录更新可由不同的可写 DC 接受并通过复制传播。但有些操作必须由一个明确的角色持有者协调，以避免多个 DC 同时执行相互冲突的管理操作。这些单主机职责由灵活单主机操作（Flexible Single Master Operations，FSMO）角色承担。

FSMO 共有五种角色，按作用范围分为两类：

- **林范围角色**：架构主机（Schema Master）和域命名主机（Domain Naming Master），每种角色在一个林中只有一个持有者。
- **域范围角色**：RID 主控（RID Master）、PDC 仿真器（PDC Emulator）和基础结构主控（Infrastructure Master），每种角色在一个域中只有一个持有者。

FSMO 角色持有者故障，并不意味着整个域会立即停止工作。许多目录操作仍可由其他 DC 处理；但依赖特定角色的管理操作可能无法完成。维护或故障恢复时，应根据角色职责、持有者的可用性及复制状态，选择正常转移或夺取。

| 角色 | 持有者不可用时的主要影响 |
| --- | --- |
| Schema Master | 无法正常提交架构扩展；现有架构仍可用于目录操作 |
| Domain Naming Master | 添加或删除域及相关目录分区的操作受到影响 |
| RID Master | DC 无法补充 RID 池；已有可用 RID 的 DC 仍可创建安全主体 |
| PDC Emulator | 密码更新的优先复制、密码验证转介、域时间层次及其他 PDC 专属职责受到影响；其他 DC 仍可处理常规身份验证 |
| Infrastructure Master | 跨域对象引用的维护受到影响；实际影响取决于 GC 部署及回收站启用状态 |

角色所有权通过相应目录对象上的 `fSMORoleOwner` 属性表示，其值为角色持有者的 NTDS Settings 对象的可分辨名称（DN）。角色所有权信息通过目录复制传播；能够查询到角色持有者并不意味着该服务器当前在线或能够履行角色职责。

#### 转移与夺取的区别

**转移（Transfer）**适用于原角色持有者仍然可用的情况。管理员可以在计划维护、服务器替换或角色重新布局时，将角色正常交给另一台健康 DC。

**夺取（Seizure）**只适用于原角色持有者已经永久丢失、无法再联系的情况。夺取会在新的 DC 上强制接管角色。暂时性网络故障应优先恢复通信及复制；确认原持有者永久不可用后，再执行夺取。

先查询当前角色持有者：

~~~powershell
PS C:\> netdom query fsmo

PS C:\> Get-ADForest | Select-Object SchemaMaster,DomainNamingMaster

PS C:\> Get-ADDomain | Select-Object PDCEmulator,RIDMaster,InfrastructureMaster
~~~

如果需要将域范围角色转移到健康的 DC，例如将 PDC Emulator、RID Master 和 Infrastructure Master 转移到 DC02：

~~~powershell
PS C:\> Move-ADDirectoryServerOperationMasterRole -Identity "DC02" -OperationMasterRole PDCEmulator,RIDMaster,InfrastructureMaster
~~~

如果原角色持有者已经永久不可用，确认不会再以原状态重新加入网络后，才在目标 DC 上执行夺取。例如：

~~~powershell
PS C:\> Move-ADDirectoryServerOperationMasterRole -Identity "DC02" -OperationMasterRole SchemaMaster,DomainNamingMaster -Force
~~~

`-Force` 允许在正常转移失败时夺取角色；该 cmdlet 仍会先尝试正常转移。RID Master 夺取还涉及 RID 分配状态的调整，以降低重复分配 RID 的风险。执行前应再次确认目标 DC 健康、目录复制正常，并确认原角色持有者确实无法恢复。角色被夺取后，不应让原 DC 以旧状态重新上线；应按故障 DC 的重建流程处理，完成元数据清理并重新部署。

角色操作完成后，应从相关 DC 核对角色所有权及复制状态，确认变更已传播。还应确认新持有者满足相应角色的初始化条件，并验证实际角色职责，而不仅是检查所有权属性：

~~~powershell
PS C:\> netdom query fsmo

PS C:\> repadmin /replsummary
~~~

角色转移或夺取只解决 FSMO 所有权问题，并不会自动修复 DNS、GC、SYSVOL、目录复制或依赖旧 DC 的应用配置。这些项目仍需分别验证。

参考：[Microsoft Learn：Understand FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles)、[Transfer FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/manage-fsmo-roles)、[Move-ADDirectoryServerOperationMasterRole](https://learn.microsoft.com/en-us/powershell/module/activedirectory/move-addirectoryserveroperationmasterrole)。

### 18.7 可重启的目录服务

历史界面：停止 AD DS 时的依赖服务确认。

![Stopping dependent services](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663554.webp)

图 18-22. 停止依赖服务

Windows Server 支持在操作系统正常运行期间单独停止和启动 Active Directory 域服务（Active Directory Domain Services，AD DS），从而在无需重启服务器的情况下执行部分目录维护任务。这种能力称为可重启的目录服务（Restartable AD DS），自 Windows Server 2008 起提供。AD DS 由服务控制管理器（SCM）管理，服务名称为 `NTDS`，其目录服务组件运行在 LSASS 进程中。停止 NTDS 服务后，LSASS 进程及 Windows 本地安全子系统仍然运行。

当 AD DS 服务停止时，这台服务器暂时不能作为正常的域控制器处理目录请求。Kerberos 密钥分发中心（KDC）、Netlogon 等依赖目录服务的组件也会受到影响；AD 集成 DNS 区域的可用性同样依赖目录服务状态。因此，在生产环境停止 AD DS 前，应确认其他 DC 能够提供所需的身份验证、目录查询及 DNS 服务，并评估本机承担的 FSMO 角色等职责。

可以使用服务管理工具，也可以通过命令行停止和启动 AD DS：

~~~text
C:\> net stop ntds

C:\> net start ntds
~~~

停止服务时，系统可能提示同时停止依赖服务。执行前应检查这些依赖项，并在维护结束后确认它们已按预期恢复。可通过 `sc.exe enumdepend NTDS` 查看依赖 NTDS 的服务；启动 NTDS 后，应分别检查相关服务的运行状态以及 DC 的服务通告、目录复制和 DNS 注册情况。

**停止 AD DS 与进入 DSRM 不是同一件事：**

| 比较项 | 停止 AD DS 服务 | DSRM |
| --- | --- | --- |
| Windows 启动模式 | 正常启动 | 目录服务还原模式 |
| AD DS 是否运行 | 否 | 否 |
| 主要用途 | 需要短时间停止目录服务的维护任务 | 系统状态还原、离线数据库维护和目录修复 |
| 身份验证上下文 | 域账户可由其他可用 DC 验证；DSRM 管理员账户能否在正常启动模式下登录取决于相应配置 | 使用本地 SAM 中的 DSRM 管理员账户 |

可重启的目录服务允许在数据库离线时执行受支持的维护操作，例如脱机碎片整理。对于要求进入 DSRM 的系统状态还原流程，仍应按照对应恢复指南启动到 DSRM。停止服务仅改变目录服务的运行状态；备份、还原和数据库维护是独立的操作。

### 18.8 DIT 维护

目录信息树（Directory Information Tree，DIT）描述目录对象的逻辑层次结构；`ntds.dit` 则是 AD DS 的主要数据库文件，由可扩展存储引擎（Extensible Storage Engine，ESE）管理。ESE 使用事务日志记录数据库更新，并通过检查点记录数据库恢复所需的日志起始位置。异常停止后，数据库引擎可以利用所需事务日志执行恢复，重放所需的日志记录，使数据库恢复到事务一致状态。事务日志恢复属于本地数据库一致性机制，与 DC 之间的目录复制不同。数据库维护涉及三个不同方面：数据库内部空间的利用、数据库文件的磁盘占用，以及数据库结构与目录语义的完整性。

#### 在线碎片整理与脱机碎片整理

历史界面：数据库可用空间的事件记录。

![Available space in the database](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663555.webp)

图 18-23. 数据库中的可用空间

AD DS 的垃圾回收负责清理达到保留期限的删除状态对象；在线碎片整理负责整理数据库内部空间，使已释放的页面能够被后续目录操作重新使用。前者处理目录对象的生命周期，后者管理数据库内部存储空间。在线碎片整理不会缩小磁盘上的 `ntds.dit` 文件；即使数据库内部出现大量可用空间，文件系统看到的文件大小也可能保持不变。

脱机碎片整理（Offline Defragmentation）则会创建一份新的、空间布局更紧凑的数据库文件，并重建索引。它可能缩小 `ntds.dit` 在磁盘上占用的空间，但需要停止 AD DS 或进入 DSRM，并准备足够的临时磁盘空间。

| 维护方式 | 主要目的 | 是否缩小数据库文件 | 使用场景 |
| --- | --- | --- | --- |
| 在线碎片整理 | 整理数据库内部空间，让空闲页面可供后续写入使用 | 否 | AD DS 正常运行期间由系统定期执行 |
| 脱机碎片整理 | 创建紧凑的新数据库文件并重建索引 | 可能 | 已确认数据库内部存在大量可回收空间，且确实需要减少文件占用时 |

脱机碎片整理不是日常例行操作。执行前应创建并验证系统状态备份，确认临时卷有足够空间，并严格按照当前 Windows Server 版本的 Microsoft 操作步骤执行。操作完成后，应检查数据库和复制健康状况，并尽快创建新的系统状态备份。

#### 数据库完整性与语义分析

数据库检查也分为不同层次：

- **ESE 数据库完整性检查**：检查数据库文件及其存储结构是否符合 ESE 的一致性要求。
- **Active Directory 语义数据库分析（Semantic Database Analysis）**：从目录服务的角度检查对象记录、目录关系和其他 AD DS 语义信息。

ESE 完整性检查与 AD DS 语义数据库分析分别验证存储结构和目录语义。完整的数据库诊断应根据故障类型选择相应的检查。

这些检查通常用于诊断数据库错误或配合 Microsoft 支持流程，不应为了“例行优化”而随意执行。如果数据库出现严重损坏，应先收集事件日志和错误信息，再依据错误类型决定是执行受支持的检查、从备份恢复，还是重建 DC。对于存在健康复制伙伴的故障 DC，重新部署通常比尝试修复严重损坏的数据库更合适。可能丢弃数据的强制修复会改变本地数据库状态，不能保证目录语义或复制一致性，应仅在适用的 Microsoft 支持流程中评估。

参考：[Microsoft：Offline defragmentation of Active Directory database](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/ad-database-offline-defragmentation)、[Microsoft：Semantic database analysis](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/complete-semantic-database-analysis-ad-db)。

#### 更改目录服务还原模式管理员密码

历史界面：通过计划任务同步 DSRM 密码的示例。现代管理方式参见本节正文。

![Creating the scheduled task](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663556.webp)

图 18-24. 创建计划任务

![DSRM Password Sync scheduled task](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663557.webp)

图 18-25. DSRM 密码同步计划任务

DSRM 管理员账户是域控制器进入目录服务还原模式时使用的本地维护账户。该账户独立于域管理员账户，凭据保存在本机 SAM 中。各 DC 分别维护自己的 DSRM 密码，AD DS 不复制这些密码；域用户密码的常规更改也不会自动更新 DSRM 密码。支持相应功能的现代环境还可以评估使用 Windows LAPS 管理 DSRM 密码，并确保灾难恢复时能够取得所需凭据。应将 DSRM 密码纳入特权凭据管理，限制知悉人员，并按组织的凭据轮换策略定期更改。

可以在域控制器正常运行时使用 `ntdsutil` 更改指定 DC 的 DSRM 密码：

~~~text
C:\> ntdsutil
ntdsutil: set dsrm password
Reset DSRM Administrator Password: reset password on server DC01
Please type password for DS Restore Mode Administrator Account: ********
Please confirm new password: ********
Password has been set successfully.
Reset DSRM Administrator Password: quit
ntdsutil: quit
~~~

执行后应将新密码安全存储，并在受控维护窗口中验证 DSRM 登录能力。不要把 DSRM 密码写入普通脚本、组策略首选项或明文配置文件。

### 18.9 本章小结

本章介绍了 Active Directory 的备份、恢复和日常维护。系统状态备份用于保护域控制器的 AD DS 数据库、SYSVOL 及相关系统组件；备份计划还必须考虑目录复制状态、删除对象保留期限、备份存储安全和定期恢复演练。

选择恢复方式时，首先要明确恢复目标：单台 DC 故障且其他 DC 健康时，通常可以清理故障 DC 元数据并重新部署；需要从备份恢复单台 DC 并通过健康复制伙伴获取后续目录更新时，采用非权威还原；需要恢复删除操作已复制到其他 DC 的对象时，优先使用 Active Directory 回收站，回收站无法满足需求时再评估权威还原。IFM 用于新 DC 部署时减少初始复制流量，不是数据恢复方式。

整个林失去可信目录状态时，应采用林恢复流程，从可信备份恢复各域的初始可写 DC，再逐步恢复目录基础服务和其余 DC。目录快照用于只读查看历史数据，不替代系统状态备份。回收站只能恢复仍处于 Deleted Object 阶段的对象，恢复原对象能够保留其 objectGUID，以及安全主体原有的 objectSid。

本章还介绍了 FSMO 角色的正常转移与故障夺取、可重启的 AD DS、ESE 数据库在线和脱机维护，以及 DSRM 密码管理。角色所有权与角色实际可用性需要分别验证；停止 NTDS 服务与进入 DSRM 是不同的维护方式；垃圾回收处理删除对象的生命周期，碎片整理管理数据库存储空间，完整性检查和语义数据库分析分别验证存储结构与目录语义。所有恢复和维护操作都应先确认数据来源及影响范围，选择符合故障场景的受支持流程，并在完成后检查目录复制、DNS、SYSVOL 和相关服务是否恢复正常。

---

## 第 19 章 升级 Active Directory

升级 Active Directory 涉及域控制器操作系统及目录服务的兼容性变更。AD DS 还涉及目录架构、复制、域和林功能级别、DNS、SYSVOL，以及应用程序对目录服务的依赖。升级规划应结合第 17 章的架构变更管理和第 18 章的备份与恢复方案，明确各项变更的依赖关系及实施顺序。

现代环境通常采用**部署新服务器、提升为额外域控制器、验证复制、再逐步移除旧域控制器**的方式。与直接对现有 DC 执行就地升级相比，这种方式更容易控制风险，也便于在迁移过程中保留可用的目录服务。

本章重点介绍四个概念：域控制器操作系统版本、Active Directory 架构版本、域功能级别和林功能级别；随后说明现代 DC 升级的准备步骤、功能级别调整及常见风险。早期 Windows Server 版本的历史功能只保留必要背景，不再逐项展开。

### 19.1 Active Directory 版本与升级概念

讨论升级时，首先要区分四个容易混淆的概念。

| 概念 | 作用范围 | 决定什么 | 是否等同于 Windows Server 版本 |
| --- | --- | --- | --- |
| 域控制器操作系统版本 | 单台 DC | 该服务器实际运行的 Windows Server 版本 | 是，指 DC 的 OS 版本 |
| 架构版本（Schema Version） | 整个林 | 目录中可使用的对象类、属性及其定义 | 否 |
| 域功能级别（Domain Functional Level，DFL） | 单个域 | 该域可以启用的 AD DS 功能，以及该域支持的 DC 操作系统范围 | 否 |
| 林功能级别（Forest Functional Level，FFL） | 整个林 | 林范围的 AD DS 功能，以及林中 DC 必须满足的操作系统兼容要求 | 否 |

![域控制器操作系统、架构版本、域功能级别和林功能级别之间的关系](./image/diagrams/ad-upgrade-version-model.svg)

*补充示意图：四个概念具有不同的作用范围。升级 DC 操作系统、更新架构和提升功能级别是相关但不同的操作。*

#### 域控制器操作系统版本

域控制器运行的 Windows Server 版本，决定了它具备哪些操作系统层面的能力，也决定它能否加入当前域和林。一个域可以同时包含多个受支持版本的 DC，但所有 DC 必须满足当前域和林功能级别的兼容要求。

Windows Server 2019 和 Windows Server 2022 支持的最高功能级别均为 Windows Server 2016；最高功能级别不等于加入现有域所要求的最低功能级别。Windows Server 2025 引入了新的 Windows Server 2025 域和林功能级别。

#### 架构版本

Active Directory 架构（Schema）定义目录中可以存储哪些对象类和属性，以及这些定义之间的关系。例如，用户对象可以具有哪些属性、计算机对象属于哪些对象类，均由架构定义。

引入较新版本的域控制器时，可能需要更新林架构。架构更新是林范围的变更，会通过架构命名上下文复制到林中的其他 DC。它通常由 AD DS 部署流程中的准备步骤完成，也可以在变更管理要求下使用目标 Windows Server 安装介质中的 ADPREP 工具单独执行。Windows Server 2025 的架构更新包含 `sch89.ldf`、`sch90.ldf` 和 `sch91.ldf`；这些架构更新与数据库页格式转换属于不同操作。

**架构更新不会自动提升域或林功能级别。** 架构版本与功能级别是两个独立的状态，不能通过其中一个值推断另一个值。

#### 域功能级别与林功能级别

域功能级别控制单个域可使用的域级 AD DS 功能，并限制该域中可以运行的 DC 操作系统版本。林功能级别控制整个林的林级功能，并对林中的所有域控制器施加兼容要求。

两者之间有一个重要约束：**域功能级别不能低于林功能级别，但可以高于林功能级别。** 因此，在多域林中，不同域的 DFL 可以不同，而 FFL 不得高于林中任何域的 DFL。

功能级别规定域或林可使用的 AD DS 功能及域控制器版本兼容范围，并不直接规定成员服务器或工作站的操作系统版本。成员计算机能否正常加入域和访问资源，还取决于身份验证协议、安全策略及客户端自身的兼容性。提升功能级别也不会自动启用所有可选功能；某些功能仍需管理员单独启用，例如 Active Directory Recycle Bin 或 Windows Server 2025 的 32 KB 数据库页功能。

32 KB 数据库页功能还涉及 ESE 数据库格式。Windows Server 2025 新安装的 DC 具备 32 KB 页能力，但默认使用 8 KB 页模拟模式；就地升级的 DC 则保留原有 8 KB 数据库格式。启用该功能前，林及所有域必须达到 Windows Server 2025 或更高功能级别，所有 DC 必须运行 Windows Server 2025 或更新版本，且其 DSA 对象均通过 `msDS-JetDBPageSize` 声明 32 KB 页能力（32768）。`msDS-JetDBPageSize` 表示数据库页能力，而非当前是否已退出模拟模式；8192 表示 8 KB 格式，32768 表示具备 32 KB 能力；Windows Server 2022 及更早版本的 DC 不提供该属性值。启用前应确认目录复制正常，备份并验证承载 GC 和 FSMO 角色的 DC，并在测试环境中验证备份软件对新格式的备份与恢复能力。该功能在林范围内启用，启用后不能禁用，也不能通过降低功能级别恢复原模拟模式。启用后，旧 8 KB 数据库备份不能用于常规 DC 还原；若必须使用此类备份，需要执行完整的权威林恢复。参见 [MS-ADTS §3.1.1.9.3](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f153eaeb-add8-457c-8a67-21402867fa09) 和 [Database 32k pages for Active Directory](https://learn.microsoft.com/windows-server/identity/ad-ds/32k-pages-optional-feature) 及 [启用 32 KB 页功能](https://learn.microsoft.com/windows-server/identity/ad-ds/enable-32k-pages-optional-feature)。

#### 当前 Windows Server 功能级别

现代部署主要需要关注 Windows Server 2016 和 Windows Server 2025 两个功能级别：

| 域控制器操作系统 | 可使用的最高功能级别 | 说明 |
| --- | --- | --- |
| Windows Server 2016 | Windows Server 2016 | 可作为 Windows Server 2016 功能级别环境中的 DC |
| Windows Server 2019 | Windows Server 2016 | 没有单独的 Windows Server 2019 功能级别 |
| Windows Server 2022 | Windows Server 2016 | 没有单独的 Windows Server 2022 功能级别 |
| Windows Server 2025 | Windows Server 2025 | 可加入 Windows Server 2016 或 Windows Server 2025 功能级别环境；要使用 2025 功能级别，林和域中的 DC 都必须满足相应版本要求 |

使用 Windows Server 2025 新建林时，最低域和林功能级别为 Windows Server 2016。向现有林添加 Windows Server 2025 DC 时，现有域和林的功能级别都必须至少达到 Windows Server 2016。若要将域和林功能级别提升到 Windows Server 2025，则相关域和林中的所有 DC 都必须运行 Windows Server 2025。

Windows Server 2003、2008、2008 R2、2012 和 2012 R2 的功能级别仍可能出现在旧环境中。制定升级计划时，应确认现有功能级别与目标 DC 操作系统的兼容性，并评估所需的中间升级步骤。某些历史功能仍可能构成兼容性边界，例如 Active Directory Recycle Bin 的最低功能级别要求。

参考：[Microsoft Learn：Active Directory Domain Services functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels)、[Windows Server 2025 中的新增功能](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-windows-server-2025)。

### 19.2 查看和提升功能级别

提升域功能级别前，应检查该域所有 DC 的版本兼容性；提升林功能级别前，应检查整个林的 DC 和各域功能级别。两种操作均要求目录复制正常。

#### 查看当前功能级别

可以使用 Active Directory PowerShell 模块查看域和林功能级别：

~~~powershell
PS C:\> Get-ADDomain | Select-Object DNSRoot,DomainMode

PS C:\> Get-ADForest | Select-Object Name,ForestMode
~~~

如果林中包含多个域，可以逐一查看各域的功能级别：

~~~powershell
PS C:\> (Get-ADForest).Domains | ForEach-Object {
    Get-ADDomain -Identity $_ | Select-Object DNSRoot,DomainMode
}
~~~

还可以检查林中 DC 的操作系统版本：

~~~powershell
PS C:\> (Get-ADForest).Domains | ForEach-Object {
    Get-ADDomainController -Filter * -Server $_ |
        Select-Object HostName,OperatingSystem,OperatingSystemVersion,Site
}
~~~

#### 功能级别在目录中的表示

`msDS-Behavior-Version` 的含义取决于其所在的目录对象：域命名上下文根对象记录 DFL，配置命名上下文的 `CN=Partitions` 对象记录 FFL，各 DC 的 `nTDSDSA`（NTDS Settings）对象记录该 DC 支持的功能级别。常见数值为 6（2012 R2）、7（2016）、10（2025）；Windows Server 2019 和 2022 DC 的该属性值仍为 7。参见 [MS-ADTS：DC Functional Level](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8f0d9838-d9f2-44b8-b018-b41b62c0580c) 和 [Forest Functional Level](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/564dc969-6db3-49b3-891a-f2f8d0a68a7f)。

#### 提升前的条件

提升域或林功能级别之前，至少需要确认：

1. 域或林中的所有 DC 都运行在目标功能级别所支持的 Windows Server 版本上。
2. AD DS 复制健康，没有未解决的复制错误或长期离线的 DC。
3. DNS、全局编录（GC）和 SYSVOL 均正常。
4. 已确认所有 FSMO 角色持有者，并完成可验证的系统状态备份。
5. 依赖旧功能级别或旧 DC 行为的应用程序已经完成兼容性测试。

对于计划部署 Windows Server 2019 或更新版本 DC 的环境，必须先完成 SYSVOL 从 FRS 到 DFSR 的迁移。应将新 DC 的部署兼容性要求与功能级别本身的提升条件分别检查。默认情况下，提升域功能级别使用目标域的 Domain Admins 成员账户，提升林功能级别使用 Enterprise Admins 成员账户；也可以使用具备相应授权的账户。

#### 提升域和林功能级别

提升域功能级别时，需要为每个域选择合适的目标级别。只有在林中所有域都满足目标要求后，才能提升林功能级别。

例如，只有在所有相关 DC 都运行 Windows Server 2025、复制健康且准备工作完成后，才可以将域功能级别提升到 Windows Server 2025：

~~~powershell
PS C:\> Set-ADDomainMode -Identity "corp.example" -DomainMode Windows2025Domain
~~~

完成所有域的准备后，再提升林功能级别。微软现行指南还明确说明：如果整个林的所有 DC 均运行 Windows Server 2025，直接提升 FFL 至 2025 可以自动提升各域 DFL，无须逐域手动提升：

~~~powershell
PS C:\> Set-ADForestMode -Identity "corp.example" -ForestMode Windows2025Forest
~~~

如果环境由 Windows Server 2016、2019 和 2022 的 DC 组成，则最高只能使用 Windows Server 2016 功能级别：

~~~powershell
PS C:\> Set-ADDomainMode -Identity "corp.example" -DomainMode Windows2016Domain

PS C:\> Set-ADForestMode -Identity "corp.example" -ForestMode Windows2016Forest
~~~

命令执行时会要求确认操作。提升后，应重新查询 `DomainMode` 和 `ForestMode`，在多域林中逐域确认结果，并检查目录复制状态。功能级别降低属于有条件的操作；根据微软当前的功能级别降低指南，仅包含 Windows Server 2022 或更早版本 DC 的环境，最低可降至 Windows Server 2008 功能级别；存在 Windows Server 2025 DC 时，最低可降至 Windows Server 2016 功能级别。降低操作还必须满足目标级别的兼容性要求，且不得存在依赖较高功能级别的已启用功能。目标 DFL 不得低于当前 FFL。因此，如果需要将域和林同时降低至较早级别，应先降低 FFL，再逐域降低 DFL。降低 FFL 需要能够访问架构主机，并具备 Enterprise Admins 或等效权限；降低 DFL 需要能够连接目标域的 PDC Emulator，并具备 Domain Admins 或等效权限。完成后应分别验证林和各域的功能级别及复制状态。参见 [Microsoft Learn：Lower domain and forest functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/lower-domain-forest-functional-levels)。

也可以使用 Active Directory 管理中心（ADAC）或 Active Directory 域和信任关系管理单元提升功能级别。图 19-1 至图 19-4 为原书时代的操作界面，实际可选级别取决于当前环境。

![在 ADAC 中提升域功能级别](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663558.webp)

图 19-1. 在 ADAC 中提升域功能级别

![域功能级别提升确认](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663559.webp)

图 19-2. 域功能级别提升确认

![使用 Active Directory 域和信任关系提升域功能级别](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663560.webp)

图 19-3. 使用 Active Directory 域和信任关系提升域功能级别

![域功能级别提升结果](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663561.webp)

图 19-4. 域功能级别提升结果

> **重要**：DC 操作系统升级与功能级别提升是独立操作。在目标操作系统支持现有功能级别的前提下，可以逐步替换 DC，再根据兼容性和功能需求提升 DFL 与 FFL。

参考：[Microsoft Learn：Raise domain and forest functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/raise-domain-forest-functional-levels)、[Set-ADDomainMode](https://learn.microsoft.com/en-us/powershell/module/activedirectory/set-addomainmode)、[Set-ADForestMode](https://learn.microsoft.com/en-us/powershell/module/activedirectory/set-adforestmode)。

### 19.3 升级域控制器的推荐流程

现代 AD DS 环境通常采用逐台替换域控制器的方式完成升级：先部署新服务器，将其提升为额外 DC；确认目录数据、DNS 和 SYSVOL 均正常后，再按需迁移 FSMO 角色，并降级旧 DC。迁移期间新旧 DC 可以共同提供目录服务，管理员也能在每一步检查结果。

#### 第一步：盘点现有环境

记录林和域的结构、各 DC 的操作系统版本、站点和子网、DNS、GC、FSMO 角色、SYSVOL 复制方式，以及依赖 AD DS 的业务应用。

```powershell
Get-ADForest | Select-Object Name,ForestMode,Domains,SchemaMaster,DomainNamingMaster

(Get-ADForest).Domains | ForEach-Object {
    Get-ADDomain -Identity $_ |
        Select-Object DNSRoot,DomainMode,PDCEmulator,RIDMaster,InfrastructureMaster
}

(Get-ADForest).Domains | ForEach-Object {
    Get-ADDomainController -Filter * -Server $_ |
        Select-Object HostName,OperatingSystem,Site,IsGlobalCatalog,IsReadOnly
}
```

盘点应明确各域及林的功能级别、DNS 和 GC 的部署位置、FSMO 角色持有者，以及旧版 DC 和应用程序的兼容性依赖。盘点结果将决定目标 Windows Server 版本、架构准备要求和替换顺序。

#### 第二步：检查健康状况并创建备份

升级前先检查目录复制、DC 运行状态和 SYSVOL：

```text
repadmin /replsummary

dcdiag /e /c

dfsrmig /getglobalstate
```

- `repadmin /replsummary` 汇总 DC 之间的复制结果。
- `dcdiag /e /c` 对企业环境中的域控制器执行较全面的诊断。
- `dfsrmig /getglobalstate` 查看 SYSVOL 从 FRS 迁移到 DFSR 的全局状态。

若计划引入 Windows Server 2019 或更新版本的 DC，SYSVOL 必须已经使用 DFSR，迁移状态应达到 `Eliminated`（状态值 3）。在每个相关域中使用 `dfsrmig /getmigrationstate` 确认所有 DC 已完成迁移，而不仅检查全局目标状态。如果仍处于迁移过程，或复制、DNS、SYSVOL 存在未解决的问题，应先完成修复，再开始替换 DC。

同时创建系统状态备份，并确认备份文件可读取、备份版本可识别。备份应存放在受控的独立存储中，不能只保存在准备升级的 DC 本机。

#### 第三步：准备架构并部署新 DC

添加新版本 DC 前，先确认目标 Windows Server 版本要求的架构更新已经完成。AD DS 部署向导可以在执行账户具备所需权限、Schema Master 可用且环境满足要求时自动完成准备；组织也可以根据变更管理流程，使用目标 Windows Server 安装介质中的 `adprep` 单独执行架构准备。

以下两项 ADPREP 操作分别准备林和目标域：

| 操作 | 范围 | 所需管理组 | 依赖角色 |
| --- | --- | --- | --- |
| `adprep /forestprep` | 每个目标版本在林中准备一次 | Schema Admins、Enterprise Admins、Schema Master 所在域的 Domain Admins | Schema Master |
| `adprep /domainprep` | 每个需要升级的域 | 目标域 Domain Admins | Infrastructure Master |

林级准备完成后，应确认架构和配置命名上下文的相关变更已复制到执行域级准备所需的 DC，再执行域级准备。现代 DC 提升流程按需调用 ADPREP 库；就地升级则需要事先手动完成必要的准备操作。现代 ADPREP 支持远程执行，角色持有者必须可达，但不要求操作人员在该角色持有者本机启动工具。检查复制健康状况，并保留备份和变更记录。参见 [ADPREP](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/adprep) 和 [AD DS 简化管理](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/ad-ds-simplified-administration)。不要编辑 Microsoft 提供的架构 LDIF 文件来绕过冲突。

ADPREP 的更新记录可通过 ADSI Edit 查看。林级更新记录位于配置命名上下文的 ForestUpdates 容器下，域级更新记录位于目标域 System 容器下的 DomainUpdates 容器中。图 19-5 和图 19-6 展示原书时代的目录结构；这些记录不能替代复制健康检查。

![林更新操作容器](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663562.webp)

图 19-5. 林更新操作容器

![域更新操作容器](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663563.webp)

图 19-6. 域更新操作容器

准备完成后，在新服务器上安装 AD DS 角色，将其提升为额外域控制器。根据设计配置 DNS、GC、站点和复制源。提升完成后，等待初始复制结束，再检查新 DC 是否能够正常提供 LDAP、Kerberos、DNS 和 SYSVOL 服务。确认 NETLOGON 与 SYSVOL 共享、DC Locator 通告及复制伙伴状态；如果新 DC 承担 GC 职责，还应确认 GC 已完成初始化。

#### 第四步：迁移角色并移除旧 DC

新 DC 正常运行并完成复制后，再迁移由旧 DC 持有的 FSMO 角色。若旧 DC 还承载 DNS、GC 或其他业务服务，应先将这些职责迁移到新 DC 或其他合适的服务器。

旧 DC 仍可正常运行时，应使用正常降级流程将其移出域控制器角色。只有在服务器永久离线、无法正常降级时，才执行元数据清理。不要直接删除仍在运行的 DC 对象，也不要在旧 DC 仍可能以原状态重新上线时夺取其 FSMO 角色。

旧 DC 降级或完成必要的元数据清理后，检查域控制器列表、DNS 记录、站点拓扑、GC 和 FSMO 角色，清理已经失效的服务器引用，并确认其他 DC 的复制状态正常。

#### 第五步：最后提升功能级别

当所有域控制器都已替换为符合目标功能级别要求的 Windows Server 版本，且复制、DNS 和 SYSVOL 均正常后，再考虑提升 DFL 和 FFL。

多域林通常先逐域提升 DFL，再提升 FFL。Windows Server 2025 支持直接提升 FFL 并同步提升 DFL 的条件见 19.2。提升前还应检查依赖旧功能级别的应用和服务。功能级别提升是启用相应 AD DS 功能的步骤，不是替换 DC 操作系统的步骤。

### 19.4 升级中的常见风险

AD DS 升级涉及目录复制、基础服务、身份验证和应用程序兼容性。以下项目应纳入升级前检查：

- **目录复制**：新 DC 通过复制获得目录数据。部署前应修复现有复制错误；部署后应确认新 DC 与伙伴之间的入站、出站复制均正常。
- **DNS**：客户端通过 DNS 中的 SRV 记录定位域控制器。新 DC 的 DNS 客户端应指向能够解析 AD DS 域及林相关记录的 DNS 服务器，并验证主机记录和服务定位记录的注册与解析。
- **SYSVOL**：引入 Windows Server 2019 或更新版本 DC 前，必须完成 SYSVOL 的 DFSR 迁移。仍使用 FRS 的旧环境应先完成迁移，并确认域内所有 DC 均已达到 Eliminated 状态。
- **架构准备**：林级架构准备依赖 Schema Master，域级准备依赖目标域的 Infrastructure Master；各项操作均须由具备相应权限的账户执行。执行前应检查角色持有者、复制状态和架构变更审批。
- **功能级别**：DFL 和 FFL 应在所有 DC 完成替换、环境满足目标版本要求后再提升。提升前还要确认没有仍需旧功能级别的 DC 或应用。
- **应用程序兼容性**：目录集成应用可能依赖特定 LDAP 属性、身份验证方式、加密类型或 DC 行为。升级前应根据应用供应商文档和实际使用方式进行兼容性测试。

#### 身份验证兼容性（现代 Windows Server 补充）

升级前应盘点应用实际使用的 LDAP Bind 类型、TLS、SASL 保护方式和 Kerberos 加密类型，TCP 389 或 636 的连通性检查只能验证传输连接，不能证明绑定和身份验证能够成功。

| 检查项目 | 兼容性边界 |
| --- | --- |
| LDAP 签名（LDAP Signing） | Windows Server 2025 新部署默认要求签名；升级时保留已有策略，若不存在原有 LDAP 服务端签名策略，则默认要求签名。强制签名时，DC 拒绝未使用 TLS 的简单绑定及未提供完整性保护的非 TLS SASL 绑定 |
| LDAP 通道绑定（LDAP Channel Binding） | Windows Server 2025 新部署默认采用支持时启用（When supported）；该机制将 SASL 身份验证与 TLS 通道关联；支持 CBT 的客户端必须提供有效令牌，不支持 CBT 的客户端仍可连接。Always 模式则要求所有适用客户端提供有效令牌。该机制仅适用于 TLS 上的 SASL 绑定，不适用于简单绑定、客户端证书绑定或非 TLS 的 SASL 绑定 |
| Kerberos | Windows Server 2025 KDC 不再使用 RC4 加密 TGT；服务票据的加密类型及 RC4 依赖需要单独检查 |
| NTLM | 应审计仍依赖 NTLM 的应用，区分 NTLM 的弃用状态与具体版本、策略下的实际可用性 |

Windows Server 2025 新增的 `Domain controller: LDAP server signing requirements enforcement` 策略优先于原有的 `Domain controller: LDAP server signing requirements` 策略。新部署中，未配置该强制策略与启用的效果相同；显式禁用该强制策略时，由原有签名策略决定要求。升级验收应检查两项策略的有效配置，而非仅检查旧策略。LDAP 签名提供完整性保护，SASL sealing 或 TLS 还提供机密性保护。

检查 LDAP 签名相关事件 2887、2888、2889（2888 汇总被拒绝的绑定，2889 需要将 NTDS Diagnostics 下的 16 LDAP Interface Events 诊断级别设为 2，调查结束后恢复原有诊断配置），以及通道绑定相关事件 3039–3041、3074–3075。3039、3074 和 3075 用于定位客户端的 CBT 验证失败或兼容性问题，要求通道绑定策略为 When supported 或 Always，并配置诊断级别 2；3040 和 3041 则用于 Never 策略下的汇总和配置提醒。具体事件可用性取决于系统版本、更新及诊断配置。Kerberos 兼容性检查应结合安全日志中的 4768、4769 事件、账户实际密钥及加密类型策略，不能仅依据 `msDS-SupportedEncryptionTypes` 的值判断 AES 密钥是否存在。审计时应分别检查账户可用密钥（Available Keys）、客户端声明的加密类型、票据加密类型及会话密钥加密类型；日志中的支持类型字段经过系统处理，可能与目录属性原始值不同。对旧服务账户应在受控变更中验证密钥更新及应用兼容性。

参考：[LDAP 签名组策略配置](https://learn.microsoft.com/en-us/windows-server/identity/manage-ldap-signing-group-policy)、[LDAP Signing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/ldap-signing)、[LDAP Channel Binding](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/ldap-channel-binding)、[Windows Server 2025 新功能](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-windows-server-2025/)、[Kerberos RC4 审计与修复](https://learn.microsoft.com/en-us/windows-server/security/kerberos/detect-remediate-rc4-kerberos)。

#### 功能级别降低与升级回退

功能级别提升后能否降低，以及可以降低到哪个级别，取决于当前功能级别、域控制器操作系统版本和已经启用的 AD DS 功能。如第 17 章所述，架构变更具有独立的生命周期。降低功能级别与撤销架构扩展是不同操作：前者不会将 Schema 命名上下文恢复到升级前的状态，也不会自动撤销应用程序安装时新增的类和属性。规划升级时，应先查阅目标 Windows Server 版本对应的 Microsoft 功能级别说明，确认可用的回退范围。对于已经启用且无法撤销的功能，回退功能级别并不能恢复原来的目录状态。因此，升级计划应包含系统状态备份、应用回退安排和目录恢复方案，而不能只把降低功能级别作为回滚步骤。

### 19.5 本章小结

升级 Active Directory 时，需要分别考虑域控制器操作系统版本、架构版本、域功能级别和林功能级别。操作系统版本决定单台 DC 的软件能力，架构版本反映目录架构的演进，域和林功能级别则分别限定相应范围内可用的 AD DS 功能。

现代环境通常先盘点林和域的结构，检查 DC、复制、DNS 和 SYSVOL 的状态并创建备份；随后完成架构准备，部署新版本 DC，验证目录服务，再按需迁移 FSMO 角色并逐步降级、移除旧 DC。各域的 DC 均满足目标功能级别的要求后，通常先提升各域的功能级别，再提升林功能级别；Windows Server 2025 支持的直接提升林功能级别情形见 19.2。功能级别提升与 32 KB 数据库页等可选功能的启用是独立操作。

升级计划还应覆盖应用程序兼容性、架构变更审批和恢复方案。引入 Windows Server 2019 或更新版本 DC 前，应确认 SYSVOL 已完成 DFSR 迁移；身份验证兼容性需要结合 LDAP 签名、通道绑定、Kerberos 密钥及加密类型和 NTLM 依赖分别验证。降低功能级别不能撤销架构扩展，也不能撤销不可逆的可选功能。每个升级阶段均应设置验收条件，确认目录复制、DNS、SYSVOL 和身份验证正常后，再进入下一阶段。

---
