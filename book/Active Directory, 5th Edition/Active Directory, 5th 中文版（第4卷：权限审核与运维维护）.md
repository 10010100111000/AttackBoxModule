---
summary: 《Active Directory》第4卷围绕目录安全与运维展开，涵盖权限和审核、动态访问控制、Schema 扩展、备份与恢复、目录维护，以及 Active Directory 版本和功能级别升级。
---

## 第 16 章 Active Directory 安全：权限与审核

在 Active Directory 中配置权限，与为文件系统对象设置权限有相似之处。普通用户能够读取其他用户的电话号码，通常不是什么问题；但目录中也可能保存敏感信息，因此必须限制对这些信息的访问。除了读取权限，还需要考虑创建、修改和删除等操作。管理员尤其需要防止权限配置不当，导致心怀不满或权限过高的员工删除某个组织单位中的大量用户对象。

Active Directory 权限管理并不一定复杂。只要遵循有关继承和复杂度的基本原则，就可以设计出易于维护的权限方案。Microsoft 提供的图形用户界面（GUI）适合执行简单任务，但处理复杂权限时可能显得繁琐。Active Directory 服务接口（Active Directory Service Interfaces，ADSI）也支持权限管理，因此可以编写脚本来检查问题并调整访问权限。此外，Windows PowerShell 和 `DSACLS` 实用工具也允许管理员通过命令行管理权限。

不过，权限只是安全管理的一部分。如果允许某个用户修改特定 OU 分支中所有用户的详细信息，还可以配置审核条目，监视该分支内对象和属性的创建、删除及修改。实际上，审核机制可以监视 Active Directory 中的各种更改。系统会将审核事件写入日志，管理员可以定期检查这些记录，也可以使用脚本或第三方工具，在发生异常更改时及时收到警报。

动态访问控制（Dynamic Access Control，DAC）是 Windows Server 引入的重要功能，Active Directory 为其提供了必要支持。要让林支持基于声明的资源授权、复合身份和中央访问策略等功能，Active Directory 管理员需要与 IT 组织中的其他团队以及业务部门密切协作。

### 16.1 权限基础

图 16-1 展示了 AD 对象的基本安全结构。每个目录对象通过 `nTSecurityDescriptor` 属性关联一个安全描述符（Security Descriptor，SD）。安全描述符包含所有者 SID、主要组 SID、控制标志，以及自主访问控制列表（DACL）和系统访问控制列表（SACL）等信息。控制标志可以表示 ACL 是否存在、是否受到继承保护等状态。

![Active Directory security architecture](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663503.webp)

图 16-1. Active Directory 安全架构

DACL（Discretionary Access Control List）描述对目录对象及其相关操作的允许和拒绝规则。SACL（System Access Control List）可包含用于记录成功或失败访问的审核 ACE；实际是否产生审核事件还取决于审核策略。两类 ACL 都由 ACE（Access Control Entry，访问控制项）组成，但各自支持的 ACE 类型及用途并不相同。

在域 Kerberos 登录中，经验证的 PAC 提供用户和组等授权数据，但 PAC 本身不是访问令牌。Windows 会根据 PAC、账户信息和本机安全策略建立可用于访问检查的安全上下文；目录对象的访问检查再结合该安全上下文、请求的访问掩码，以及对象 DACL 中适用的 ACE 进行判断。PAC 的结构、签名与跨域处理参见《Active Directory》第 2 卷第 10 章。

这里需要区分两层知识：本章关注的是 **AD DS 如何解释目录对象上的权限**，例如 `Read Property`、`Write Property`、`Create Child`、对象特定 GUID、验证写入和扩展权限；Windows 如何构造主令牌或模拟令牌、如何处理令牌中的 SID 属性，以及 SRM 如何执行通用访问检查，则属于 Windows 内部安全机制。后者参见《Windows Security Internals》第 2 卷第 4—7 章和第 3 卷第 12、14 章。本章只在解释 AD 权限生效所必需的地方引用这些概念，不重复展开底层实现。

AD 支持对象特定 ACE（Object-specific ACE），因此可以将权限或审核条件限定到特定属性、属性集、子对象类型或者特定目录操作。本节先介绍 DACL 中常见的权限 ACE，后文再讨论审核机制。


#### 权限访问控制项（ACE）

每个权限访问控制项（Access Control Entry，ACE）由以下几个部分组成：

- **受托主体（Trustee）**

ACE 中的受托主体（Trustee）使用 SID 表示，可以是用户、组或其他适用的安全主体，例如 *COHOVINES\Domain Admins* 对应的 SID。访问检查依据安全上下文中的 SID 进行匹配，而不是直接比较账户显示名称。

- **ACE 类型（ACE Type）**

  指定该 ACE 是授予访问权限，还是拒绝访问权限。

- **对象类型（Object Type）**

`ObjectType` 是对象特定 ACE 中的可选 GUID 字段。其含义由 Access Mask 中的权限位决定：对于 Read Property 或 Write Property，可以指向属性或属性集；对于 Create Child 或 Delete Child，可以指向子对象类；对于 SELF 或 Control Access，可以分别指向验证写入或扩展权限。属性与对象类通常通过 `schemaIDGUID` 标识，属性集、验证写入和扩展权限则使用相应的 `rightsGuid`。Delete Child 与直接删除对象自身的 Delete 权限不能混为一谈。

- **继承对象类型（Inherited Object Type）**

`InheritedObjectType` 是另一个可选 GUID 字段，用于限制哪些对象类能够继承相应的 ACE。它通常引用目标类的 `schemaIDGUID`，例如 `user` 类。是否实际发生继承还取决于 ACE 的继承标志和目标对象是否禁止继承。该字段不是用于限定当前 ACE 所授予的属性权限的 `ObjectType`。

- **访问掩码（Access Mask）**

访问掩码（Access Mask）由一组权限位组成，指定允许或拒绝的操作，例如读取属性、写入属性、列出子对象、创建或删除子对象，以及控制访问。对象特定 ACE 的 GUID 必须结合相应的权限位解释，不能仅根据 GUID 名称判断它授予的权限。

- **标志（Flags）**

ACE 头部中的 `AceFlags` 用于描述继承、仅继承、已继承等行为；对象特定 ACE 自身还包含 `Flags` 字段，用于表示 `ObjectType` 和 `InheritedObjectType` GUID 是否存在。这两组标志承担不同职责。

![对象特定 ACE：两个 GUID 的区别](./image/diagrams/ad-object-ace-fields.svg)

*补充示意图：以向指定用户类对象委派属性权限为例，ObjectType 说明权限针对什么，InheritedObjectType 限定继承目标类型；还必须满足继承标志。*

表 16-1. ACE 属性的内容

| 字段 | 含义 |
| --- | --- |
| `Trustee` | 受托主体，以 SID 标识获得或被拒绝访问权限的用户、组或其他安全主体。 |
| `AccessMask` | 指定本条 ACE 控制的访问权位，例如读取属性（RP）、写入属性（WP）或验证写入（VW）。 |
| `AceType` | 指定 ACE 的类型，例如允许或拒绝；对象 ACE 还会携带对象特定字段。不能把所有 ACE 都概括为允许 ACE。 |
| `AceFlags` | ACE 头部标志，描述继承行为，例如是否可继承、是否仅用于继承、是否已从父对象继承。 |
| `Flags` | 对象 ACE 内部的字段标志，说明 `ObjectType` 和 `InheritedObjectType` GUID 字段是否存在。它不是继承标志。 |
| `ObjectType` | 可选 GUID。它的解释取决于 `AccessMask`：例如 RP/WP 对应属性或属性集，VW 对应验证写入，CR 对应扩展权限，Create Child/Delete Child 对应子对象类。 |
| `InheritedObjectType` | 可选 GUID，用于限定该 ACE 可以传播给哪一类子对象，例如 `user` 类。它不决定当前 ACE 正在授予哪个属性的权限。 |

例如，要让某个管理组只修改用户对象的 `telephoneNumber`，ACE 可以使用 WP（Write Property）访问权，并在 `ObjectType` 中指定该属性的 `schemaIDGUID`；如果该 ACE 放在 OU 上并要向下继承，还需要配置合适的继承标志，并可用 `InheritedObjectType` 将继承范围限制为 `user` 类。四项条件分别回答“谁可以做”“可以做什么”“针对哪项属性”以及“哪些子对象会继承”。缺少其中任一项，都可能使权限范围与管理员预期不同。

目录权限通常由 DACL 中的 ACE 与调用主体的安全上下文共同决定。访问检查按适用的 ACE、访问掩码和对象类型处理请求；请求中的权限位若未被授予，相关操作就不能通过该项访问检查。显式拒绝 ACE 可以排除本来可能由允许规则授予的权限，但最终结果仍取决于 DACL 实际顺序、请求掩码、对象类型和其他适用的安全规则。

这种权限模型允许不同用户或组对同一个对象拥有不同且非常细粒度的权限。例如，可以允许所有用户读取电话号码和电子邮件地址，但只允许特定管理组修改用户对象的电话号码。

#### 属性集、验证写入与扩展权限

AD 通过属性集（Property Set）、验证写入（Validated Write）与扩展权限（Extended Right）支持更加细粒度的目录访问控制。三者虽然都可通过对象特定 ACE 引用，却代表不同类型的操作。

这些权限定义以 `controlAccessRight` 对象保存在配置命名上下文的 `CN=Extended-Rights` 容器中。ACE 可以通过相应的 `rightsGuid` 引用这些定义，同时通过访问掩码表达实际请求的操作类型。

> **如何区分这三类定义？** 属性集、验证写入和扩展权限都可以通过 `controlAccessRight` 对象在配置命名上下文的 `CN=Extended-Rights` 容器中表示。管理员工具会读取该对象的 `validAccesses`、`rightsGuid`、`displayName` 和 `appliesTo` 等属性，以显示权限名称并帮助配置 ACE。这里的目录对象主要承担权限定义和管理工具识别的作用；真正执行访问检查时，AD DS 依据 ACE 中的访问掩码、GUID 和自身支持的操作语义作出判断。

常见的 `validAccesses` 值如下：

| 类型 | 十进制 | 十六进制 | 对应访问权 |
| --- | ---: | ---: | --- |
| 属性集（Property Set） | `48` | `0x30` | `Read Property`（`0x10`）与 `Write Property`（`0x20`）的组合 |
| 验证写入（Validated Write） | `8` | `0x08` | `SELF / RIGHT_DS_WRITE_PROPERTY_EXTENDED` |
| 扩展权限（Extended Right） | `256` | `0x100` | `Control Access` |

例如，`0x30` 并不是一个新的独立访问权，而是两个位的组合：`0x10 + 0x20`。属性集因此可以让一条对象 ACE 同时控制某一组属性的读取和写入；管理员仍可根据需要分别授予读取或写入。检查 `validAccesses` 时，应把数值当作位掩码理解，而不是把 48、8、256 当作权限名称。

属性集将多个目录属性组织在一个权限集合中。属性架构对象的 `attributeSecurityGUID` 指向属性集的 `rightsGuid`；对象 ACE 的 `ObjectType` 也可以引用该属性集 GUID。访问检查由此知道这条 RP/WP ACE 针对的是哪一组属性，而不是整个对象的全部属性。要判断一个属性属于哪个属性集，应查看其 `attributeSchema` 对象上的 `attributeSecurityGUID`，再与配置分区中相应 `controlAccessRight` 对象的 `rightsGuid` 对照。

默认林中包含多个预定义属性集，例如个人信息（Personal Information）、公共信息（Public Information）、Web 信息（Web Information）和账户限制（Account Restrictions）。管理员也可以为自定义目录属性设计属性集。创建属性集时，需要创建相应的 `controlAccessRight` 定义，并将相关自定义属性的 `attributeSecurityGUID` 设置为该属性集的 GUID。属性集的成员关系由架构属性关联，而不是通过把属性对象加入某个普通 AD 组来建立。

一个属性的 `attributeSecurityGUID` 是单值属性，因此一个属性在同一时刻只能关联一个属性集。修改现有内置属性的归属可能影响依赖原权限模型的系统组件和应用程序。对于自定义架构，通常更稳妥的做法是提前规划属性集；除非充分评估兼容性，不要随意移动已有系统属性。

**验证写入（Validated Write）**

验证写入允许主体在满足 AD DS 定义的额外语义检查后执行特定更新。它与普通的 Write Property 不同：普通写入主要检查调用者是否具有写属性权限以及值是否符合架构约束；验证写入还会执行与该操作相关的额外规则。例如，允许计算机账户更新自己的 DNS 主机名或 SPN，并不意味着它可以任意把这些属性改成指向其他计算机或不符合该计算机身份的值。

验证写入在 ACE 中使用 `SELF`（`RIGHT_DS_WRITE_PROPERTY_EXTENDED`，`0x08`）访问权，并可在 `ObjectType` 中放置具体验证写入的 GUID。AD DS 根据预定义的验证规则检查请求值。常见的验证写入包括：

- **Validated-DNS-Host-Name**：允许计算机对象在满足计算机名称与域名一致性规则时更新 DNS 主机名。
- **Validated-SPN**：允许计算机对象在满足其 DNS 主机名等一致性规则时更新 SPN。
- **Self-Membership**：允许主体将自身添加到某个组，或从该组中移除自身；它不允许主体替其他账户修改组成员关系。

验证写入的规则由 AD DS 实现，并非管理员创建一个新的 `controlAccessRight` 对象就能扩展。Microsoft 明确指出，应用程序开发者不能通过自行添加定义对象来创建新的内置验证写入语义。自定义目录应用若需要额外的值验证，应由应用服务实现并执行相应的授权和验证逻辑，不能误以为增加一个 GUID 就会让 AD DS 自动验证数据。

**扩展权限（Extended Right）**

扩展权限用于控制标准目录访问权无法完整表达的特殊操作。它通常使用 `Control Access`（`CR`，`0x100`）访问权，并在对象 ACE 的 `ObjectType` 中指定扩展权限的 `rightsGuid`。例如，Change Password 和 Reset Password 是不同的扩展权限，分别对应用户自行更改密码与其他主体重置用户密码的操作语义。拥有其中一种权限，不应被解释为自动拥有另一种权限。

扩展权限定义对象本身并不会凭空创建新的目录服务功能。对于 AD DS 已经实现并检查的操作，权限定义用于标识相应操作并供管理工具配置；如果应用程序定义自有扩展权限，则应用程序必须在执行操作时主动检查该权限。仅在 `CN=Extended-Rights` 中添加一个对象，不会让 AD DS 自动产生新的服务端操作或验证逻辑。

参考：[Microsoft Learn：Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights)、[MS-ADTS：Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584)、[MS-ADTS：Validated Writes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/20504d60-43ec-458f-bc7a-754eb64446df)、[Microsoft Learn：Creating a Control Access Right](https://learn.microsoft.com/en-us/windows/win32/ad/creating-a-control-access-right)。

#### 继承权限与显式权限

在 AD 中为 OU 配置权限时，管理员经常会遇到一个问题：为什么在父 OU 上授予的权限，有些会出现在子 OU、用户或计算机对象上，有些却没有？关键在于区分**显式 ACE**与**继承 ACE**，并理解 ACE 的继承标志。

- **显式 ACE（Explicit ACE）**：直接配置在当前对象安全描述符中的 ACE。它可能来自管理员手动设置，也可能来自对象创建时应用的类默认安全描述符。
- **继承 ACE（Inherited ACE）**：从父容器传播到当前对象的 ACE。它会出现在子对象自己的 DACL 中，并带有继承来源信息；它不是访问检查时临时回到父 OU 查询的一条规则。

因此，查看某个用户对象的权限时，不能只看它所在 OU 的权限列表。真正参与该对象访问检查的是该对象当前的安全描述符，以及其中适用的显式和继承 ACE。

**继承标志决定 ACE 如何向下传播**

Windows ACE 头部的 `AceFlags` 包含多个继承控制位。理解 AD 委派最常见的是以下几种：

| AD DS 继承标志 | 数值 | 含义 |
| --- | ---: | --- |
| `ADS_ACEFLAG_INHERIT_ACE` | `0x02` | 允许 ACE 沿目录树向子对象传播。 |
| `ADS_ACEFLAG_NO_PROPAGATE_INHERIT_ACE` | `0x04` | 只传播到下一层；继承后的 ACE 不再继续向更深层传播。 |
| `ADS_ACEFLAG_INHERIT_ONLY_ACE` | `0x08` | ACE 不作用于当前对象，只在符合条件的后代对象上生效。 |
| `ADS_ACEFLAG_INHERITED_ACE` | `0x10` | 标记 ACE 是继承而来；该标志由系统在传播时设置。 |

注意：这里列出的是 Active Directory 使用的 `ADS_ACEFLAG_ENUM`。不要把文件系统 ACL 中常见的 `OBJECT_INHERIT_ACE`（OI）和 `CONTAINER_INHERIT_ACE`（CI）直接套用为 AD DS 管理界面中的两种独立继承范围。AD DS 的目录对象继承使用其目录服务 ACE 规则，并结合 `InheritedObjectType` 判断哪些对象类可以继承该 ACE。

![AD OU 权限继承范围示意图](./image/diagrams/ad-ace-inheritance-scope.svg)

*补充示意图：父 OU 上的 ACE 根据继承标志和目标对象类型传播。子对象若启用了继承保护，则不会继续接收父级继承 ACE；最终权限应以对象自身实际 DACL 为准。*

**InheritedObjectType 与继承标志不是一回事**

前面介绍的 `InheritedObjectType` 只回答“哪些对象类可以继承这条 ACE”，并不负责启动继承，也不决定 ACE 是否作用于当前对象。是否传播以及是否只作用于后代对象，由 AD DS 使用的 `ADS_ACEFLAG_ENUM` 中的继承标志控制。不要把文件系统 ACL 常用的 `CI`、`OI` 缩写直接当作 AD DS 的目录服务继承标志。换句话说：

- `ObjectType`：权限针对什么属性、属性集、子对象类或扩展权限。
- `InheritedObjectType`：哪些对象类可以继承这条 ACE。
- `AceFlags`：这条 ACE 如何应用于当前对象，以及如何向后代传播。

这三个字段回答不同问题，不能互相替代。

**阻止继承会发生什么？**

对象可以设置继承保护（在 Windows 安全描述符控制标志中体现为 DACL 继承受保护状态）。启用后，该对象不再接收来自父容器的新继承 ACE。管理工具通常会询问如何处理已经继承到对象上的 ACE：可以将现有继承 ACE 转换为显式 ACE 并保留，也可以移除这些继承 ACE。两种选择会产生不同结果，不能把“阻止继承”简单理解为“清空所有权限”。

此外，子对象上的继承保护会影响从父级向该对象继续传播的规则，但不会自动删除对象上原有的显式 ACE，也不会自动撤销通过组成员身份获得的其他权限。因此，阻止继承不等于隔离对象，也不等于拒绝所有上级管理员访问。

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

这只是说明 AD 委派设计的逻辑。实际环境中还应确认属性 GUID、对象类、ACE 标志和现有 ACL，避免把权限授予整个 OU 或不相关的对象类型。




关于 ACE 继承规则、目录服务继承标志、对象类限定和继承保护，参见 [Microsoft Learn：Inheritance and Delegation of Administration](https://learn.microsoft.com/en-us/windows/win32/ad/inheritance-and-delegation-of-administration)、[Access Control Inheritance](https://learn.microsoft.com/en-us/windows/win32/ad/access-control-inheritance)、[ADS_ACEFLAG_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_aceflag_enum)、[Setting Rights to Specific Types of Objects](https://learn.microsoft.com/en-us/windows/win32/ad/setting-rights-to-specific-types-of-objects) 和 [Protecting Objects from the Effects of Inherited Rights](https://learn.microsoft.com/en-us/windows/win32/ad/protecting-objects-from-the-effects-of-inherited-rights)。

#### 默认安全描述符

AD DS 创建目录对象时，需要为对象建立安全描述符。对象类的默认安全描述符保存在架构分区中对应 `classSchema` 对象的 `defaultSecurityDescriptor` 属性内，内容采用 SDDL（Security Descriptor Definition Language，安全描述符定义语言）表示。它是**对象类的创建默认值**，不是每个用户对象实例都单独保存的一份架构属性。

创建对象时，AD DS 会依据对象类默认安全描述符建立对象的初始安全描述符，并结合父容器上适用的继承 ACE 形成对象最终的安全描述符。实际结果还可能受到创建请求提供的安全描述符、父对象的继承状态以及目录服务处理规则影响。因此，不能仅凭 `defaultSecurityDescriptor` 的内容，就断言新建对象最终 DACL 中的所有 ACE。

理解默认权限时，至少要区分三个来源：

1. **对象类默认安全描述符**：定义该类对象创建时的默认安全权限，例如用户类、计算机类和组类可以有不同的默认值。
2. **父容器继承的 ACE**：例如域根或 OU 上配置并适用于新对象的权限，会根据继承标志和对象类限定传播到新对象。
3. **组织或应用程序自定义的权限**：管理员、安装程序或目录应用可能在对象或其父容器上增加、修改或保护 ACL。

这也解释了为什么同一域中两个用户对象的 DACL 可能并不完全相同：它们可能位于不同 OU，父容器的继承权限不同；其中一个对象也可能曾被管理员单独修改，或启用了继承保护。

**如何理解用户对象的默认权限**

原书表格列举了默认域环境中常见的用户对象权限主体，例如 Domain Admins、Account Operators、SYSTEM、Authenticated Users、Self，以及证书发布者等。阅读这类表格时，应把它视为特定默认环境下的示例，而不是适用于所有林、所有 Windows Server 版本和所有用户对象的固定 ACL 清单。尤其要注意：

- **Self** 是一种特殊安全主体标识，表示对象自身对应的安全主体；它不是一个普通用户组。Self ACE 的实际用途取决于 ACE 类型、访问掩码和对象特定 GUID。
- **Authenticated Users** 的读取权限通常来自多个属性或属性集相关 ACE，不能把它理解为“读取用户对象的所有属性”。
- **Account Operators、Domain Admins 和 SYSTEM** 的权限来源可能同时涉及类默认权限、容器继承和受保护对象机制，不能只看显示名称就推断某条 ACE 的来源。
- **RAS and IAS Servers、Cert Publishers、Windows Authorization Access Group、Terminal Server License Servers** 等主体只在相应功能或默认权限设计中有特定用途；组织可能调整这些 ACE，也可能因系统版本和应用安装而出现差异。

因此，表 16-2 的价值在于帮助读者认识常见受托主体和权限类别，而不是让管理员照抄一份“标准 DACL”。在真实环境中，应检查目标对象的实际安全描述符，并结合 ACE 的继承来源、访问掩码、ObjectType 和 InheritedObjectType 判断权限。

> **排查提示**：如果需要确认某个新建用户对象为什么具有某项权限，先查看该对象 DACL 中对应 ACE 的 `Inherited` 标志和继承来源；若 ACE 是显式条目，再检查用户类的 `defaultSecurityDescriptor`、创建流程是否提供了安全描述符，以及后续是否有管理工具或应用程序修改过 ACL。不要仅根据 ADUC 的“读取”“写入”这类汇总权限名称作结论。



#### 权限锁定( Permission Lockdown )

默认 AD DS 权限通常允许经过身份验证的用户读取许多常规目录信息，例如部分用户联系信息、组织信息和公开属性。这有利于地址簿、人员查找、身份验证和业务应用程序运行，但并不意味着所有属性都应向所有已认证用户开放。对于员工编号、个人身份信息、应用程序密钥或组织自定义的敏感字段，管理员需要确认默认 DACL 是否提供了合适的保护。

历史上，`Pre-Windows 2000 Compatible Access` 组用于兼容旧式应用和匿名/早期目录查询需求。其成员身份与目录读取范围有关，但具体可读内容仍由对象 DACL、属性集权限、目录服务策略和系统版本共同决定。不要把“加入该组”简单概括为可以读取所有用户和组的所有属性；应检查该组在目标对象和属性上的实际 ACE。

**为什么不能直接删除 Authenticated Users 的读取权限？**

目录读取权限不仅供管理员使用，也可能被域内工作站、服务和业务应用依赖。例如，客户端可能需要查询用户、组、计算机、组成员关系、服务连接信息或其他目录属性。应用程序也可能通过 LDAP 搜索定位对象，再读取所需属性。如果直接从域根或多个 OU 移除宽泛的读取 ACE，影响范围可能远超原本想保护的一个字段，表现为地址簿缺少信息、应用查询失败、身份验证流程异常，或管理工具无法读取预期属性。

Exchange 等目录集成应用可能依赖特定属性集和目录对象权限。修改默认 ACL、属性集成员关系或架构默认安全描述符之前，必须先识别依赖这些属性的服务和应用，并评估它们的查询身份及所需权限。不要仅凭某个用户在 ADUC 中能否看到属性，就推断所有 LDAP 客户端都具有相同的访问结果。

**先识别权限来源，再决定如何收紧**

限制某个属性的读取权限前，应先确认读取权来自哪里：

- **继承 ACE**：权限来自域根或上级 OU。可以在适当的范围内调整继承规则，但要注意拒绝 ACE 可能影响该分支内所有适用主体。
- **显式 ACE**：权限直接配置在对象或对象类默认安全描述符中。需要确定它是单个对象上的例外，还是创建对象时持续应用的默认权限。
- **属性集 ACE**：读取权限可能通过 Property Set 一次授予多个属性。若只想保护其中一个属性，修改整个属性集可能同时影响其他属性。
- **组成员身份**：用户可能通过多个嵌套组获得权限。移除一条 ACE 并不意味着用户不再通过其他组获得相同访问权。

如果权限来自继承，调整父容器上的 ACE 可能影响整个子树；如果权限来自对象类默认安全描述符，则只修改现有对象并不能保证以后创建的新对象继续保持相同设置。对现有对象逐个修复 ACL 又会产生持续维护负担：新建对象、对象移动、ACL 重置或应用安装都可能使权限再次变化。

> **重要原则**：不要把“隐藏属性”当成完整的数据保护方案。目录权限控制的是谁能通过 AD DS 读取属性；它不能替代应用层授权、数据加密、审计、备份保护或对目录复制与特权账户的安全管理。

> **关于特权管理员**：Domain Admins 等高权限组拥有管理域控制器和目录对象的能力。具备相应权限的管理员可能通过取得对象所有权、修改安全描述符或使用其他管理路径恢复访问。普通 DACL 不能作为对抗林级或域级特权管理员的最终安全边界。因此，保护敏感目录属性时，还应限制高权限账户数量、采用分层管理、保护域控制器，并审计对敏感属性和 ACL 的变更。不要把“域管理员人数不超过某个固定数字”当成适用于所有组织的技术标准；应根据组织规模和职责分离设计最小权限管理模型。

如果访问权限通过属性集授予，直接修改属性集成员关系可能连带影响其他属性。若通过对象类默认安全描述符授予，则修改架构默认值会影响后续创建的对象，但已有对象通常还需要单独评估和修复。若权限来自对象实例上的显式 ACE，则必须检查并处理已有对象，同时建立流程防止权限在新建、移动或 ACL 重置时重新出现。

可选的专用机制是将属性标记为机密属性（Confidential Attribute），由 AD DS 在读取检查中额外要求 Control Access 权限。它通常比在每个对象上逐条添加拒绝 ACE 更适合保护特定属性，但也有架构限制、客户端兼容性和目录应用依赖等问题。下一节将介绍其工作机制及适用边界。

#### 机密性位（Confidential Attribute）

当某个目录属性包含员工编号、个人身份信息或应用程序敏感数据时，仅依赖普通的 `Read Property` 权限可能不够。AD DS 提供了机密属性机制（Confidential Attribute），允许管理员在属性架构定义中设置 `searchFlags` 的机密性标志，使读取该属性时增加一项额外的访问检查。

**机密性标志位于属性的架构定义中**

机密性不是在每个用户对象上单独勾选的选项，而是属性架构对象上的设置。管理员修改的是 Schema 分区中相应 `attributeSchema` 对象的 `searchFlags` 属性：

- 标志名称：`fCONFIDENTIAL`
- 位值：`0x00000080`（十进制 128）
- 作用：将该属性标记为机密属性，使读取时执行额外的 Control Access 检查。

`searchFlags` 是位字段，可能同时包含索引、删除保留、复制提示等其他标志。设置机密位时，必须先读取当前值，再按位 OR 加上 `0x80`；不要直接把整个 `searchFlags` 覆盖为 128，否则可能意外清除该属性已有的其他标志。该标志对基础架构架构属性（`systemFlags` 包含 `FLAG_SCHEMA_BASE_OBJECT`，即 `0x10`）不生效，因此并非所有内置属性都能标记为机密。参见 [Microsoft Learn：Search-Flags attribute](https://learn.microsoft.com/en-us/windows/win32/adschema/a-searchflags) 和 [MS-ADTS：Search Flags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7c1cdf82-1ecc-4834-827e-d26ff95fb207)。

**读取机密属性需要同时满足两项权限**

机密属性机制不是简单地把 `Read Property` 改成 `Control Access`，而是在普通读取检查之外增加一项检查。主体需要：

1. 对该属性或包含该属性的属性集拥有 `Read Property` 权限。
2. 对该机密属性或其属性集拥有 `Control Access` 权限。

两项检查都通过，目录服务才会返回属性值。拥有对象的普通读取权限，不代表自动拥有机密属性读取权；反过来，只有 Control Access 而没有 Read Property，也不能读取该属性。Full Control 通常同时包含这两类权限，因此默认高权限主体往往仍能读取机密属性。

**Control Access 应尽量限定到具体属性**

如果把通用的 `All Extended Rights` 授予某个用户或组，可能会赋予其远超单个机密属性所需的控制访问权限。更精确的方式是使用对象特定 ACE，将 Control Access 限定到目标属性或属性集的 GUID。这样授予的权限只适用于指定属性范围，而不是目录对象上的所有扩展权限。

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

如果尝试删除受意外删除保护的对象，将收到与 图 16-4 中类似的错误。要删除该对象，必须返回属性，并取消选中“防止对象被意外删除”(在 ADAC 中为“防止意外删除”)复选框。




![Error message when trying to delete a protected object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663506.webp)


图 16-4. 尝试删除受保护对象时的错误消息

图 16-5 显示了为保护 People OU 而添加到其 ACL 的 ACE。请注意，Everyone 这一众所周知的安全主体已被拒绝删除该对象或子树的权限。




![ACE created by protecting the People OU](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663507.webp)


图 16-5. 保护 People OU 时创建的 ACE

### 16.2 使用 GUI 检查权限

在 Active Directory 用户和计算机（ADUC）中，可以通过对象属性查看和管理目录对象的权限。右键单击目标用户、组、计算机或 OU，选择“属性”，再打开“安全”选项卡，即可查看与该对象关联的访问控制信息。

> **注意**：如果没有看到“安全”选项卡，请先在 ADUC 中选择“查看”→“高级功能”，然后重新打开目标对象的属性窗口。

图 16-6 展示了对象的基本安全属性页。上方列表列出当前对象 DACL 中涉及的用户和组；选中某个主体后，下方区域显示该主体对应的常规权限，以及每项权限是允许还是拒绝。这里展示的是便于管理员快速配置的权限摘要，而不是完整的 ACE 列表。

例如，界面中的“读取”并不一定对应一条单独的 ACE。它可能由多项底层权限组合而成，例如读取属性（Read Property）和列出对象（List Contents）。同样，“写入”或“完全控制”也可能对应多种访问权位。要判断某个主体究竟能对对象执行什么操作，不能只看常规权限名称，还需要查看高级安全设置中的具体 ACE。






![Security properties of an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663508.webp)


图 16-6. 对象的安全属性

图 16-7 展示了“高级安全设置”窗口。与基本安全选项卡相比，这里能够看到更完整的 ACE 信息，也更适合排查复杂权限。列表中的“主体”标识受托用户或组；“类型”表示允许或拒绝；“访问”说明授予或拒绝的权限；“继承自”显示 ACE 的来源；“应用于”则说明该 ACE 的作用范围，例如仅当前对象、当前对象及其后代，或特定属性（如用户对象的 `telephoneNumber`）。

需要特别关注“继承自”和“应用于”两列。某条 ACE 即使显示在用户对象上，也不一定是直接配置在该用户对象上的；它可能来自父 OU 或更高层容器。反过来，父 OU 上存在某条 ACE，也不代表它一定会传播到所有后代对象。应结合继承标志、对象类范围和继承保护状态判断其实际效果。




![Advanced security Settings for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663509.webp)


图 16-7. 对象的高级安全设置

> **注意**：权限对话框包含大量信息，且通常尺寸过小，难以舒适地查看其中的内容。这使得查看权限变得颇为费力，因为你不得不频繁调整各列宽度或在对话框中来回滚动。遗憾的是，我们无法修改这些对话框以更好地展示其包含的信息。

若要查看或修改某个主体的具体权限，可以在高级安全设置窗口中选择现有主体并单击“编辑”，也可以单击“添加”后指定新的用户或组。随后会打开“权限项”（Permission Entry）窗口，如图 16-8 所示。在这里可以设置允许或拒绝的具体访问权，并选择这些权限应用于当前对象还是适用的后代对象。

![Permission Entry for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663510.webp)

图16-8. 对象的权限项

> **注意**：在你完全清楚自己在权限方面要做什么之前，我们建议你先用一个测试林来试验权限设置。最不希望发生的事情，就是因为对某个内置组或用户犯了一个简单的错误，结果把自己挡在目录树之外。如果你创建两个测试用户和三个测试组，让每个用户分别属于一个独立的组，再把这两个用户都加入第三个组，就搭建起了一个测试系统的基础。

权限项窗口标题会显示正在配置的对象，窗口顶部则显示当前受托主体。下方的权限列表会根据“应用于”选项而变化：如果选择“仅此对象”，界面显示适用于当前对象的权限；如果选择某类子对象或特定属性，则会显示与该范围相关的访问权。图 16-9 展示了“应用于”列表中可选范围较多的情况。

配置时，应先确认受托主体、允许或拒绝类型、具体访问权以及“应用于”的范围，再保存更改。尤其要避免只选择了正确的权限，却把作用范围设得过宽。例如，原本只想允许修改用户对象的某个属性，却误将权限应用到 OU 本身及所有子对象，可能造成不必要的管理权限扩张。




![Permission Entry window showing the large number of targets to which permissions can be applied](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663511.webp)


图 16-9. “权限条目”窗口显示了可以应用权限的大量目标对象

#### 还原为默认权限

在图 16-7中，您可能已经注意到屏幕底部的“还原默认值( Restore defaults )”按钮。此按钮允许您将当前权限集还原为默认值，这些默认值由对象的 `objectClass` 的架构( Schema )定义。如果对未修改过权限的对象点击“还原默认值”，您可能会注意到列表仍然会发生变化。如果您仔细观察，会发现被移除的是继承权限( Inherited permissions )。这是因为继承权限并未定义为对象默认安全( Default security )的一部分。即使您随后点击“确定”以应用权限，只要未按下“禁用继承( Disable inheritance )”按钮，继承权限仍将适用。能够应用默认权限( Default permissions )是一项有用的功能，尤其对于试图确定默认安装( Default installation )后发生了哪些更改的管理员而言。

#### 查看用户或组的有效权限

有效访问( Effective Access )选项卡(在某些 Windows 版本中也称为有效权限( Effective Permissions ))可从对象的高级安全设置( Advanced Security Settings )界面访问(在 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC)中查看对象属性、选择“安全”选项卡并单击“高级”按钮即可打开)。通过此界面，你可以选择一个用户或组，并在考虑组成员身份和权限继承的情况下，确定其对对象的有效(或实际)访问权限。图 16-10显示了经过身份验证的用户( Authenticated Users )对 People 组织单位( Organizational Unit ,OU)对象的有效权限。如你所见，经过身份验证的用户拥有“列出内容”、“读取所有属性”和“读取权限”权限。除非已阻止继承，否则林中的所有对象都将继承这些权限。正如你可能想到的，这是一项重要功能，可大大简化权限问题的故障排除。不过，需要注意一些限制。

![Viewing the effective permissions for Authenticated Users on the People OU object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663512.webp)

图 16-10. 查看经过身份验证的用户( Authenticated Users )对 People OU 对象的有效权限

有效权限工具仅提供用户或组实际权限的近似值，并未考虑许多众所周知的安全主体( Well-Known Security Principal )，例如匿名登录( Anonymous Logon )和网络( Network )。另一个需要注意的潜在问题是，运行有效权限工具的用户必须有权读取目标用户或组的组成员身份。默认情况下，经过身份验证的用户组具有此权限。

#### 使用控制委派向导( Delegation of Control Wizard )

为了帮助委派 Active Directory 中对象的权限，Active Directory 用户和计算机( Active Directory Users and Computers )自带一个称为*控制委派向导*的*向导*。它旨在允许管理员将某些类型对象的管理委派给组织中的关键人员或组。通过右键单击树中的几乎任何容器( Container )，然后从弹出菜单中选择该向导即可启动它。默认情况下，该向导对 Builtin 和 LostAndFound 这两个容器不起作用。

该向导仅适用于需要明确向容器下的一个或多个对象类型应用常规允许权限( Allow Permissions )的情况。如果要指定拒绝权限( Deny Permissions )(它不支持此操作)、删除以前委派的控制、委派对单个对象的控制，或者对树的分支应用特殊权限，则它并不适用。该向导的最大优势在于，能够设置权限并同时将其应用于多个用户和组。我们使用该向导来设置这类权限，但频率远低于使用标准图形用户界面( Graphical User Interface ,GUI )，因为它的功能要有限得多。使用 Active Directory 服务接口( Active Directory Service Interfaces ,ADSI )编写脚本也提供了一种更适应管理员自身需求的解决方案。

该向导提供多个屏幕供你导航浏览。第一个是欢迎屏幕，说明该向导的作用。第二个是对象选取器( Object Picker )，用于选择要委派给哪些用户或组。第三个屏幕询问你希望为该容器中的哪项任务委派控制。图 16-11 显示了此窗口。




![Delegation of Control wizard—task selection](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663513.webp)


图 16-11. 控制委派向导——任务选择

默认选项是为特定任务委派控制，并且有多项可供选择。由于列表在图 16-11中滚出了屏幕，我们在此列出它们：

- 创建、删除和管理用户账户
- 重置用户密码,并强制用户在下次登录时更改密码
- 读取所有用户信息
- 修改组的成员身份
- 将计算机加入域
- 管理组策略链接
- 生成策略结果集( Resultant Set of Policy ,RSoP )(规划)
- 生成策略结果集(日志记录)
- 创建、删除和管理 inetOrgPerson 账户
- 重置 inetOrgPerson 密码,并强制用户在下次登录时更改密码
- 读取所有 inetOrgPerson 信息

如果选中"自定义"单选按钮并单击"下一步",将打开一个额外的页面,让你可以指定单个对象。图 16-12 展示了这一页面。




![Delegation of Control wizard—choosing objects to delegate](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663514.webp)


图 16-12. 控制委派向导( Delegation of Control Wizard )——选择要委派的对象

如果希望将某些权限委派给特定容器或分支中的计算机对象或用户对象,可以在这里完成。向导的下一个屏幕允许你指定要为所选用户/组分配哪些权限。图 16-13 展示了该屏幕。




![Delegation of Control wizard—access rights selection](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663515.webp)


图 16-13. 控制委派向导——访问权限选择

该窗口最初打开时,只有第一个复选框处于选中状态。随着你逐个选中其他复选框,可委派的具体权限列表会变得非常庞大,因为它囊括了所有可能委派的权限。最后,向导的最后一个屏幕会汇总前面的各项选择,用户可以返回、取消,或者完成并授予权限。

然而，就像对象的"安全"属性中列出的权限（参见图 16-6）会发生变化一样，访问权限框中列出的权限也会根据权限所应用到的对象而有所不同。要很好地演示这一点，可以打开任一用户的安全属性，滚动浏览显示的权限列表。接着，在任一容器上打开该向导，选择"创建自定义任务委派"（参见图 16-11 所示的界面），并仅选择用户对象（参见图 16-12）。随后，图 16-13 所示的界面应显示与图 16-6 中界面相同的权限列表。这合乎情理——单个用户可用的权限应当与所有用户可用的权限相同——不过，能亲眼看到这种对应关系，也算是件好事。

### 16.3 使用图形界面检查审计

查看对象的审核设置与查看 DACL 的方式相似，但两者管理的是不同的 ACL：权限配置位于 DACL，审核配置位于 SACL。若要查看某个目录对象的审核规则，在 ADUC 中打开对象属性，进入“安全”→“高级”→“审核”选项卡。若未显示“安全”选项卡，先在“查看”菜单中启用“高级功能”。

![Advanced Security Settings window showing auditing entries](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663516.webp)

图 16-14. 显示审计条目的高级安全设置窗口

列表显示对象 SACL 中配置的审核 ACE。选择某条审核 ACE 并单击“编辑”，可以查看它针对哪个用户或组、审核哪些操作，以及记录成功、失败还是两者。图 16-15 展示了针对对象属性配置成功和失败审核的示例。

![Auditing entry for an object’s properties](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663517.webp)

图 16-15. 对象属性的审计条目

**SACL 与高级审核策略如何共同产生事件**

目录服务审核由两项配置共同控制：

1. **高级审核策略启用审核类别**：域控制器上的“目录服务访问”或“目录服务更改”子类别决定系统是否记录对应类型的目录活动。
2. **对象 SACL 指定审核范围**：SACL 中的审核 ACE 指定要监控的用户或组、目标对象或属性，以及记录成功访问、失败访问或两者。

只有操作属于已启用的审核类别，并且目标对象 SACL 中存在匹配该主体、操作和结果的审核 ACE，域控制器才会写入对应的安全事件。例如，要记录某个管理组成功修改用户对象的 `telephoneNumber`，需要在域控制器 GPO 中启用“目录服务更改”的成功审核，并在目标用户对象或其父 OU 上配置针对该组及该属性的成功写入审核 ACE。完成修改后，执行写入的域控制器会在 Security 日志中生成相应的 5136 事件。

反过来，如果只配置 SACL 而没有启用对应审核子类别，系统不会按该 SACL 生成所需的目录审核事件；如果只启用审核策略而没有配置匹配的 SACL，也不会自动记录目录中所有对象和属性的活动。

还要区分监控目标：

- **读取或访问尝试**：启用“目录服务访问”，并在 SACL 中配置对应的读取或访问审核 ACE。相关事件通常为 4662。
- **对象或属性更改**：启用“目录服务更改”，并配置匹配的更改审核 ACE。常见事件包括 5136、5137、5138、5139 和 5141。

审核范围应围绕具体调查目标设置。例如，调查谁修改员工电话号码，就把 SACL 限定在用户对象的 `telephoneNumber` 属性及相关管理主体，而不是对整个域的所有读取和写入操作进行无差别审核。这样既能获得与调查问题直接相关的事件，也能控制安全日志的事件量。

参考：[Microsoft Learn：Audit Directory Service Access](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-directory-service-access)、[Microsoft Learn：Audit Directory Service Changes](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-directory-service-changes)、[Microsoft Learn：Configure the Audit Directory Service Access setting](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/configure-the-audit-directory-service-access-setting)。

### 16.4. 设计权限方案( Permissions Schemes )

基于对多种域结构设计的经验，我们总结出了一系列规则或指南，帮助您有效构建权限设计流程。其理念在于：遵循这些规则设计权限方案，您将更有可能以最少的工作量创建出具有全局适用性的设计。

#### 权限设计的五条黄金法则

这份规则清单并非详尽无遗；我们相信您能想到其他规则。但是，如果这些规则能激发您的创造力并帮助您更有效地进行设计，那么它们就达到了目的。

规则如下：

1. 尽可能将对象权限分配给包含用户的安全组( Security Groups )，而非单个用户。
2. 设计组权限时，应尽量减少重复。
3. 尽可能全局管理权限。
4. 允许继承：不要阻止树中某些部分继承权限。
5. 记录您对树所做的每一次异常更改，尤其是当您阻止了某些部分继承权限或为特定用户应用了特殊权限时。

让我们更详细地研究这些规则。

##### 规则 1：将权限授予组，而不是直接授予个人账户

目录权限应尽量授予安全组，再通过组成员关系决定哪些用户获得这些权限。这样，人员调岗或离职时，管理员只需调整组成员关系，不必逐个查找并修改分散在不同 OU、用户对象和属性上的 ACE。

例如，Helpdesk 团队需要重置普通用户密码。可以创建一个专门的安全组，将该组加入相应 OU 上的委派权限；Helpdesk 员工加入或离开团队时，只调整组成员关系。不要直接把 Reset Password 权限逐一授予每名员工账户。

即使某项职责目前只有一名员工，也可以先建立职责组。这样后续交接只涉及组成员变化，不会把某个员工账户变成权限配置的一部分。组应按职责和权限范围命名，避免使用人员姓名或临时项目名称作为权限组名称。

##### 规则 2：拆分基础权限，再组合角色

设计组时，需要避免两种相反的问题：

- **权限组合组过多**：为每一种权限组合都建立一个组，会产生大量重叠组。人员职责稍有变化，就需要创建新组、迁移成员或反复检查多个组。
- **所有权限塞进一个大组**：虽然组数量少，但成员一旦加入，就同时获得该组包含的全部权限，难以按最小权限原则管理。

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

是否采用单层组或角色组加权限组，取决于环境规模和变更频率。小型环境中，直接把用户加入权限组通常足够；当多个角色需要重复组合相同权限、人员变动频繁，或需要清楚区分业务职责与技术授权时，再采用分层组模型。无论采用哪种方式，都要检查组嵌套后的有效成员关系，避免用户通过其他组意外获得额外权限。

##### 规则 3：根据授权粒度选择权限编辑方式

ADUC 的“安全”选项卡提供常用权限摘要，适合管理较宽泛的对象级权限，例如读取对象、修改对象或创建特定类型的子对象。这些显示名称是便于管理员操作的权限集合，并不总是一条独立 ACE，也不代表对象的所有底层权限。

当授权要求涉及具体属性、特定子对象类或特殊目录操作时，应使用“高级安全设置”配置对象特定 ACE。例如：

- 允许 Helpdesk 重置用户密码：使用针对用户对象的 Reset Password 扩展权限。
- 允许服务台修改用户的 `telephoneNumber`：使用 Write Property，并将 `ObjectType` 限定为该属性 GUID。
- 允许某个组在 OU 中创建用户，但不能创建计算机：使用 Create Child，并将对象类型限定为 `user` 类。
- 允许计算机账户更新自己的 SPN：使用对应的 Validated Write，而不是授予对所有对象的普通 SPN 写入权限。

权限粒度越细，越需要核对访问掩码、对象 GUID、继承范围和受托主体。不能为了避免高级权限界面而用“完全控制”或“写入所有属性”替代精确授权。

需要批量审查或脚本化管理目录 ACL 时，可以使用 `dsacls` 等工具。命令行输出能够帮助管理员检查 ACE 和权限范围，也适合把变更纳入脚本和配置记录；但脚本并不会自动保证权限设计正确，实施前仍应明确目标对象、受托主体、访问权和继承范围。

##### 规则 4：保留合理的权限继承

在 AD 目录树中，父容器上的 ACE 可以按继承标志传播到子 OU、用户和计算机对象。合理使用继承，可以让管理员在一个位置维护一组适用于整个分支的权限，而不必逐个对象配置相同 ACE。

例如，Sales OU 下所有用户都由 Helpdesk 管理电话号码时，可以在 Sales OU 上配置一条针对 `telephoneNumber` 的对象特定 ACE，并将继承范围限定为用户对象。之后在 Sales OU 中创建的新用户也会按继承规则获得该权限。若把每个用户对象的 ACE 都单独配置，后续新建用户时就必须重复操作，也更容易出现权限不一致。

阻止继承会改变这套管理方式。对象启用继承保护后，不再接收父容器传播下来的继承 ACE；管理员在启用保护时还必须决定保留现有继承 ACE（将其转换为显式 ACE）还是删除它们。这样做会使该对象的权限不再随父容器统一变化，后续需要单独维护。

因此，除非有明确的安全或管理理由，不应随意阻止继承。若确实需要保护某个对象或分支，应记录对象 DN、保护原因、被保留或删除的继承 ACE，以及负责维护该对象权限的团队。还应检查该对象是否依赖父容器提供的管理权限，避免在隔离继承时意外移除必要的运维访问。

##### 规则 5：记录每一次权限变更

目录权限问题往往不是某一条 ACE 单独造成的，而是对象默认安全描述符、父容器继承、组成员关系和后续手动修改共同作用的结果。没有变更记录时，管理员很难判断某项权限为何存在、由谁批准，以及它是否仍有业务必要。

每次修改 ACL 或相关架构权限时，至少记录：

- **目标对象**：对象 DN、对象类，以及所在域和 OU。
- **受托主体**：被授权或拒绝的用户/组 SID 和可读名称。
- **权限内容**：允许/拒绝、访问掩码、ObjectType、InheritedObjectType。
- **应用范围**：仅当前对象、子对象类型、继承标志，以及是否启用继承保护。
- **变更依据**：申请人、审批人、变更原因和关联工单。
- **变更记录**：操作时间、执行账户、执行 DC，以及修改前后的安全描述符。

还应记录架构默认安全描述符、属性集成员关系、属性 `searchFlags` 和敏感属性设置的变更。这些修改可能影响大量目录对象，不能只记录为某个用户权限的普通调整。

权限设计不是一次性工作。组织结构、应用程序和职责会变化，定期审查权限组成员、组嵌套和 ACL 变更记录，才能发现长期未清理的授权和逐渐扩大的管理范围。

现在可以根据这些规则规划实际权限方案。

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

对于属性级授权，应记录属性 LDAP Display Name、对应 GUID、Read/Write Property 权限和目标对象类。对于创建或删除子对象的授权，应明确目标子对象类，避免把创建用户的权限扩大为创建任意类型对象。

**第三步：确定授权主体和组结构**

把每项权限分配给专门的安全组，再根据人员职责组合这些权限。小型环境可以让用户直接加入权限组；当多种业务角色需要复用相同权限，或人员职责与技术授权需要分别维护时，可以使用角色组嵌套权限组。

例如：

| 角色组 | 嵌套的权限组 | 最终获得的权限 |
| --- | --- | --- |
| `GG-Sales-Helpdesk` | `GG-Sales-User-ResetPassword` | 重置 Sales OU 普通用户密码 |
| `GG-Sales-User-Maintainers` | `GG-Sales-User-WritePhone` | 修改用户电话号码 |
| `GG-Sales-User-Managers` | 上述两个权限组 | 重置密码并修改电话号码 |

这里的权限组负责与 AD 对象上的 ACE 关联，角色组负责表达人员职责。不要仅为了套用某种组命名模型而增加不必要的嵌套层级；组结构应当让成员关系和实际授权都容易追踪。

**第四步：检查继承范围和已有权限**

确定 ACE 应配置在域、OU 还是具体对象上，并明确它是否需要继承到子 OU、用户或计算机对象。随后检查目标对象的实际 DACL，确认权限没有被继承保护、其他拒绝 ACE 或额外组成员关系改变。

还要确认用户不会通过其他嵌套组获得更宽泛的权限。只检查新建的权限组是不够的，必须查看主体最终的有效组成员关系和目标对象上的全部适用 ACE。

**第五步：记录设计并安排复核**

每项授权至少记录目标 DN、对象类、受托组、具体权限、属性 GUID 或扩展权限 GUID、继承范围、业务负责人和审批依据。实施后，将实际 ACL 与设计清单对照；人员职责或业务系统变化时，再重新评估权限是否仍然必要。

**单组还是分层组？**

| 直接使用权限组 | 使用角色组与权限组 |
| --- | --- |
| 环境规模较小，职责简单 | 多种角色需要重复组合相同权限 |
| 人员变动少，授权关系容易追踪 | 人员经常调岗，角色与权限需要独立维护 |
| 每个组对应明确、稳定的职责 | 多个业务团队共享相同技术权限 |
| 不需要复杂的组嵌套 | 需要集中管理权限并单独维护人员角色 |

无论采用哪种结构，最终都应能回答三个问题：某个用户为什么拥有这项权限？这项权限具体允许他做什么？如果用户离开当前岗位，应该从哪里撤销授权？

#### 从混乱中建立秩序

接手一个权限结构混乱的 AD 环境时，不要一开始就批量删除 ACE 或重置所有对象权限。首先要弄清楚现有权限为何存在，以及哪些业务或系统仍依赖这些权限。未经分析就清理 ACL，可能导致用户管理、目录同步、身份验证或业务应用出现故障。

建议按以下顺序开展梳理：

**1. 盘点高权限主体和管理入口**

先识别 Domain Admins、Enterprise Admins、Schema Admins、内置运维组，以及组织自定义的委派组。检查这些组的直接成员和嵌套成员，确认哪些账户实际拥有高权限。随后检查是否存在直接授予个人账户的 ACE、异常的组嵌套，以及通过 OU 委派获得的管理权限。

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
- Reset Password、Validated Write、Extended Right 等特殊权限；
- 被阻止继承或拥有大量显式 ACE 的对象；
- 与应用程序安装、Exchange 或其他目录集成服务有关的权限。

对受保护账户和对象，还要区分 AdminSDHolder/SDProp 维护的权限与普通 OU 继承权限；这部分将在本章后面的 AdminSDHolder 一节详细说明。

**4. 将现有权限映射回实际管理任务**

与业务负责人和应用程序负责人确认每项权限的用途。例如，某个组拥有整个用户对象的 Write Property，实际工作却只是维护电话号码；这时应评估能否缩小为针对 `telephoneNumber` 的对象特定 ACE。不要仅凭权限名称判断它是否多余，也不要在没有确认依赖关系时直接删除。

**5. 分阶段整理，而不是一次性重建**

先处理明确的个人账户授权，将其迁移到职责清晰的安全组；再拆分过宽的权限组；随后整理重复组和不必要的组嵌套；最后处理继承保护、特殊 ACE 和历史遗留权限。每次变更都应保留原始 ACL、变更原因、审批记录和回退方式，并在变更后检查受影响对象及应用程序。

权限整理的目标不是让目录中 ACE 或组的数量尽可能少，而是让每项授权都有明确的业务用途、清楚的责任主体和可追踪的撤销方式。简化只有在不破坏必要业务功能和安全边界的前提下才有意义。

### 16.5. 设计审核方案

权限设计决定哪些主体能够执行目录操作，审核设计则决定哪些操作需要留下可调查的记录。审核方案应从调查目标出发，明确需要监控的对象、主体、操作类型和日志保留范围。

> **警告**：目录审核会增加域控制器的 CPU、存储 I/O 和安全日志写入负载。若在域根或高层容器上对所有主体、所有操作启用广泛 SACL，常见 LDAP 读取和管理操作都可能产生大量事件，导致日志快速增长并增加 DC 资源消耗。审核策略应围绕明确的调查目标设置，优先限制对象范围、主体和操作类型。

审核事件记录在处理相应访问或原始写入请求的域控制器上，而不是在目录分区的每个副本上重复生成。域命名上下文中的对象可以由承载该域可写副本的不同 DC 接收修改请求；事件因此可能分布在这些 DC 的 Security 日志中。配置命名上下文中的许多更改也可能由不同可写 DC 处理；架构命名上下文的架构修改则必须由 Schema Master 接受。目录更新随后会复制到其他 DC，但副本接收更新不会为同一项原始修改再次生成相同的目录服务更改事件。

因此，审核范围越大，事件量和日志收集要求越高。若要获得完整的域或林级视图，应集中收集所有可能处理相关操作的 DC 的 Security 日志，而不能假设每台承载该 NC 副本的 DC 都会记录同一项更改。Microsoft 的 Audit Directory Service Changes 子类别仅在配置了匹配 SACL 的域控制器上生成事件；复制过程本身则由独立的 Directory Service Replication 审核子类别记录。参见 [Microsoft：Audit Directory Service Changes](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-directory-service-changes) 和 [Advanced Audit Policy Configuration](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)。

以下是一些设计审核方案可能派上用场的示例：

- 有人抱怨用户详细信息在不明原因下被修改。
- 您注意到容器中意外创建或删除了对象。
- Active Directory 层次结构已更改，但您并未收到通知。
- 您怀疑存在安全问题。

尽管上述原因都是启用审核的充分理由，但它们也说明了为什么组织可以考虑减少直接修改目录的入口，并通过受控的身份预配系统（Provisioning System）推送变更。例如，可以评估 Microsoft Forefront Identity Manager（FIM，其产品线后来发展为 Microsoft Identity Manager，MIM）、Quest Active Roles Directory Management，或组织自行开发的 Web 管理工具。FIM 是历史产品名称，不应直接作为新部署的产品建议；选择具体平台前，应核对其当前支持生命周期、版本和与目标 AD DS 环境的兼容性。借助受控预配系统，可以集中实现以下功能：

- **集中式日志记录**

  使所有有关所有请求更改的信息能够轻松地汇集到一个位置，无需额外工作。

- **业务规则**

  允许您强制命名标准或明确允许/禁止属性中的特定值。

- **触发器**

  在请求某些操作时向不同人员发送通知，例如在向 Active Directory 添加新计算机时通知资产管理组。

- **自定义授权级别**

  允许您设置限制；例如，指定数据管理员每天最多只能创建五个用户。

- **预防胜于治疗**

对目录( Directory )进行审核( Auditing )，以查找本不该发生的事情，属于被动响应( Reactive )；保护目录，使这些情况从一开始就不会发生，则是主动措施( Proactive )，从长远看工作量要少得多。

在所有这些场景中，你都需要在容器( container )或叶对象( leaf object )上设置审核选项( Auditing Options )。这些审核条目( Auditing Entry )不必一直存在，因此你可以将其记录下来，再编入脚本，在出现问题的第一时间运行。这样，系统会立即更新并准备好监视情况。只有你做好准备，才能做到这一点。

你需要分析预想会出现的场景，然后将其转化为一组组确切的审核条目规范( Auditing Entry Specification )。一旦你完成每个场景的书面说明，如果发生紧急情况，你就能按照之前制定的确切说明操作，并建立适当的快速响应机制，而这正是审核的意义所在。

#### 实施审核

Windows Server 2008 引入了更细粒度的 Active Directory 目录服务更改审核能力。与早期系统主要通过通用目录服务访问事件记录访问行为不同，现代 AD DS 可以针对目录对象的创建、删除、移动和属性修改生成不同事件，并在适用情况下记录对象 DN、属性名称以及属性值变更方向。

**先区分两类目录服务审核**

| 高级审核子类别 | 主要用途 | 常见事件 |
| --- | --- | --- |
| Audit Directory Service Access（审核目录服务访问） | 记录对目录对象执行的访问尝试，是否生成事件取决于匹配的 SACL 和访问结果。适合关注对象/属性读取及访问失败等场景。 | 4662 |
| Audit Directory Service Changes（审核目录服务更改） | 记录目录对象的创建、修改、移动、取消删除和删除等更改操作。主要在域控制器上记录成功更改事件。 | 5136、5137、5138、5139、5141 |

不要把这两个子类别混为一谈。若要知道“谁尝试读取某个对象或属性”，应考虑 Directory Service Access 和对应的 SACL；若要知道“谁修改了对象、改了哪个属性”，通常应使用 Directory Service Changes，并为目标对象配置相应的更改审核 ACE。Directory Service Changes 子类别本身不提供失败审核事件；若要调查访问被拒绝的尝试，应检查 Directory Service Access 的配置和事件。

**常见目录服务更改事件**

| 事件 ID | 操作 | 说明 |
| --- | --- | --- |
| 5136 | 修改 | 目录对象的属性被修改。对单值属性的替换可能产生 Value Deleted 与 Value Added 两条记录，可通过 Operation Correlation ID 关联。 |
| 5137 | 创建 | 在父对象下创建目录对象。审核规则通常配置在父对象上，并匹配相应的创建子对象操作。 |
| 5138 | 取消删除 | 已删除的目录对象被恢复。 |
| 5139 | 移动 | 目录对象被移动到新的父容器。 |
| 5141 | 删除 | 目录对象被删除。 |

这些事件不是只要打开组策略就会自动覆盖整个目录。它们仍要求对象或父容器上存在与操作相匹配的 SACL；部分对象或属性还可能受架构审核设置影响。事件通常只记录在执行原始写入的域控制器上。目录更改随后会复制到其他 DC，但不能因此假定每台 DC 都会为同一项复制更改生成一份相同的 5136 事件。

Windows Server 2003 及更早版本常见的目录服务访问事件 ID 566，在后续系统中由 4662 等事件模型承接。分析旧系统资料时，要留意事件编号和审核机制的版本差异。

**启用审核的基本步骤**

1. **启用相应的高级审核策略。** 在应用于域控制器的 GPO 中，进入“计算机配置\策略\Windows 设置\安全设置\高级审核策略配置\系统审核策略\DS 访问”，根据目标分别启用“审核目录服务访问”或“审核目录服务更改”。目录服务更改审核通常启用“成功”；不要为了它配置不存在的失败事件。
2. **配置目标对象的 SACL。** 在需要监控的对象或父容器上添加审核 ACE，选择要审核的主体、操作类型、成功/失败，以及适当的继承范围。监控属性修改时，应把审核范围限制到目标属性或属性集；监控对象创建、删除时，则应在正确的父对象/对象类范围配置相应审核项。
3. **确认事件是否符合预期。** 在执行测试变更的域控制器上检查 Security 日志，核对事件 ID、对象 DN、对象类、属性 LDAP Display Name、操作类型和相关性 ID。多属性修改可能产生多条事件，应通过对象 GUID 和相关性 ID 还原同一操作。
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

Active Directory 支持一系列属性,在启用这些属性后,可将用户上次成功和失败的 Ctrl-Alt-Delete 登录的日期与时间,以及发生这些登录的计算机主机名存入目录中。这些属性是目录中 `user` 类的一部分。您可能想知道,它和 `lastLogonTimeStamp` 属性有什么区别。`lastLogonTimeStamp` 属性采用特殊机制,把更新频率限制在较低的区间(大致每 10 到 14 天一次),而且它不存储与登录尝试相关联的主机名。而这些新属性则会立即更新。

在评估此功能是否适合您的环境时,需要牢记它存在若干限制。首先,该功能仅跟踪交互式登录。换言之,只有用户在 Windows Vista 或更高版本的计算机上按下 Ctrl-Alt-Delete 时发生的登录才会被跟踪。若要启用跟踪,用户所在的域必须运行在 Windows Server 2008 功能级别( Functional Level )或更高版本,并且必须在客户端和域控制器( Domain Controller ,DC)上启用某个注册表设置。

该注册表设置是名为 `DisplayLastLogonInfo` 的 `REG_DWORD`,位于 `HKLM\Sotware\Microsoft\Windows\CurrentVersion\Policies\System`。如果在域控制器上将 `DisplayLastLogonInfo` 设置为 `1`,它便会开始将登录统计信息存储到 Active Directory 中。如果在客户端上将这个值设置为 `1`,那么当用户登录时,客户端将开始报告上次登录统计信息,类似于 Figure 16-17 所示的内容。




![Displaying last interactive logon statistics](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663519.png.webp)


图 16-17。显示上次交互式登录统计信息

与其设置注册表项,我们建议您改用此功能对应的组策略( Group Policy )设置。该组策略设置位于 *Computer Configuration\Policies\Administrative Templates\Windows Components\Windows Logon Options* 下。您要启用的具体设置是"Display information about previous logons during user logon"(在用户登录期间显示有关以前登录的信息)。若要分别启用登录统计信息的存储与显示,必须在同时应用于域控制器和客户端的策略中启用此设置。

如果在客户端( Client )上启用此设置，而这些客户端上的用户所登录的域( Domain )未运行在 Windows Server 2008 或更高功能级别( Functional Level )，则客户端将收到类似于图 16-18中所示的错误，并且无法登录。如果此设置已在客户端上启用，但未在域控制器( Domain Controller ,DC )上启用，则同样会收到图 16-18中的错误。

![Last interactive logon statistics failure](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663520.png.webp)

图 16-18. 上次交互式登录统计信息失败

目录中使用以下四个属性来提供此附加登录信息功能：

- **`msDS-LastSuccessfulInteractiveLogonTime`**

  这是用户上次成功进行 Ctrl-Alt-Delete 登录的时间。

- **`msDS-LastFailedInteractiveLogonTime`**

  这是用户上次失败的 Ctrl-Alt-Delete 登录的时间。

- **`msDS-FailedInteractiveLogonCount`**

  这是自启用该功能以来，用户发生的登录失败次数。

- **`msDS-FailedInteractiveLogonCount AtLastSuccessfulLogon`**

  这是自用户上次成功进行 Ctrl-Alt-Delete 登录以来，失败的 Ctrl-Alt-Delete 登录次数。

与 `lastLogonTimeStamp` 属性不同，这些属性没有更新频率保护机制。如果启用此功能，请记住，这些属性每次更新后，都会在下一个复制周期中进行复制。在繁忙的域中，这些属性每天可能会有数千次更新。此外，在域中有多台域控制器的环境中，无法保证向用户显示的值（如图 16-17所示）实际上就是最准确的值，因为这些属性会像目录中的任何其他更改一样进行复制。

> **警告**：如果已部署只读域控制器( Read-Only Domain Controller ,RODC),它们将在本地更新这些属性,但更改不会复制到域中的其他部分。

本节讨论的上次交互式登录统计信息功能的实现,主要是为了符合通用标准( Common Criteria )([http://www.commoncriteriaportal.org](http://www.commoncriteriaportal.org/))。除非您有业务需求,或者您是在小型(例如单站点)域中启用此功能,否则我们不建议启用它。

### 16.6. 实际环境中的 Active Directory 委派( Delegation )示例

现在似乎适合将本章所阐述的内容付诸实践。我们将使用一系列在日常管理员工作中可能遇到的任务。我们提出的解决方案可能并非这些问题的唯一解决方案。Active Directory 往往就是如此；同一个问题有多种解决方式。

#### 对组隐藏组织单位( Organizational Unit ,OU )中所有用户的特定个人详细信息

在本示例中，一个名为 Hardware Support Staff 的 OU 包含内部团队人员的用户帐户，这些人员负责修复组织内损坏的计算机。每当用户遇到故障时，他会拨打中央故障热线请求支持工程师。工程师被分配该任务，该任务会添加到她现有待处理故障列表的末尾。用户会被告知将由哪位工程师来电以及她大概何时到达。与所有此类任务一样，有些任务需要更长时间，用户已经发现如何找到分配给他们的工程师的手机或寻呼机号码，并开始直接致电工程师以获取到达时间更新，而不是拨打中央服务台。管理层已决定限制哪些人可以拨打寻呼机或手机，但他们不想停止提供工程师姓名，因为他们认为这是友好服务的一部分。因此，他们要求你找到一种方法，将 Active Directory ( AD ) 中的寻呼机和手机号码对所有不应具有访问权限的用户隐藏。

我们将采用的解决方案是：移除每个用户默认查看工程师对象的 `pager` 和 `mobile` 属性的能力。首先需要弄清当前是如何向用户授予权限的。我们查看用户对象上的访问控制列表( Access Control List ,ACL )，没有看到这两个属性中的任何一个被专门列出。不过，我们看到整个对象有一项继承的读取属性( Read Property ,RP )访问权限，授予给了 Windows 2000 之前兼容访问( Pre-Windows 2000 Compatible Access )组。我们还看到，若干属性集显式授予了经过身份验证的用户( Authenticated Users ) RP 访问权限。

接下来，我们查看这两个属性的架构定义( Schema Definition )，发现两者的 `attributeSecurityGUID` 都设置为 `{77B5B886-944A-11D1-AEBD-0000F80367C1}`，这意味着这些属性位于某个属性集( Property Set )中。我们扫描 `cn=extended-rights` 容器，确定这些属性所属的属性集是个人信息属性集( Personal Information Property Set )。再次查看访问控制列表( Access Control List ,ACL )，可以看到个人信息属性集是已向经过身份验证的用户( Authenticated Users )授予 RP( Read Property )访问权限的属性集之一。我们知道该域已启用 Windows 2000 之前兼容访问( Pre-Windows 2000 Compatible Access )，因此用户通过两个不同的访问控制项( Access Control Entry ,ACE )获得对 `pager` 和 `mobile` 属性的访问权限，这两个 ACE 分别为显式 ACE 和继承 ACE。回顾前面的权限锁定( Permission Lockdown )一节可知，显式属性集 ACE 是两者中更难处理的一个。我们将首先关注它。

我们要做的第一件事是，在 Hardware Support Staff 下创建一个名为 Engineers 的子组织单位( Organizational Unit ,OU )，并将所有工程师用户对象移动到该 OU 中。我们也可以尝试在父 OU 中逐个锁定工程师用户对象，但这会引入一层不必要的复杂性，应当避免。现在所有工程师都已隔离在自己的 OU 中，我们需要决定使用前面讨论过的哪种机制来锁定对 `pager` 和 `mobile` 属性的访问。这些选项同样包括：

1. 从个人信息属性集中删除 `pager` 和 `mobile` 属性。
2. 更改用户对象类( User Object Class )的 `defaultSD`，以移除个人信息属性集。
3. 从每个工程师对象中剥离个人信息 ACE，并为 `mobile` 和 `pager` 属性添加继承的拒绝 ACE。
4. 在每个工程师对象上为 `mobile` 和 `pager` 属性添加显式拒绝 ACE。

选项 1 和 2 可以使用，但我们必须回头遍历林( Forest )中的其余部分，并为经过身份验证的用户添加继承 ACE，以授予其对 `pager` 和 `mobile` 属性的 RP 访问权限。为了达到仅对目标 OU 更改权限的最终效果，所有这些额外工作都是必要的。如果你认为还需要为更多 OU 锁定这些属性，或者可能需要为林中的所有用户锁定这些属性，那么这些选项就会变得更容易接受。

使用选项 3 时，您仅针对工程师对象。当您剥离个人信息访问控制项( Personal Information Access Control Entry ,ACE)时，不仅会影响到对 `mobile` 和 `pager` 属性的访问，还会影响到对个人信息属性集( Personal Information property set )中所有其他属性的访问，该属性集在默认的 Windows Server 2008 林( Windows Server 2008 forest )中包含 46 个属性。

对于所有这三个选项，如果域处于 Windows 2000 之前兼容模式( Pre-Windows 2000 Compatible mode )，用户仍将通过授予 Windows 2000 之前兼容访问组( Pre-Windows 2000 Compatible Access group )的继承 ACE 访问所有属性。为了锁定这两个目标属性，我们还需要在 Engineers OU 上为每个属性添加一个继承的拒绝 ACE。这样做效果很好，大家都会满意，直到后来——可能是一两年后——当您已经完全忘记这个更改时，您决定“我们不再需要处于 Windows 2000 之前兼容模式”，并将经过身份验证的用户组( Authenticated Users group )从 Windows 2000 之前兼容访问组中移除。一旦这样做，选项 1、2 和 3 中移除的权限会突然影响到您，禁止访问个人信息属性集中的所有属性。显然，这可能会非常令人意外！您可能认为这是因为您仍然需要处于 Windows 2000 之前兼容模式，但实际上这只是一个委派问题。

最后一个选项，选项 4，将仅针对工程师用户对象，并且以后不会因其他域更改而产生意外的副作用。在这种情况下，这可能是最佳解决方案，尽管它需要大量的初始工作以及随着新工程师用户的添加而进行的持续维护。最好专门构建一个脚本来执行此工作。

您可能想知道，“这不是使用机密位( confidential bit )的好地方吗？”很遗憾，不是，这不是一个好的例子，因为它会影响林中的所有用户；更重要的是，`mobile` 和 `pager` 属性都是类别 1 属性( Category 1 attributes )，因此您无法修改它们使其机密。

#### 仅允许特定用户组访问新发布的资源

财务部门创建了一个名为 *Budget_Details* 的新共享,并将其发布到树中。共享本身的权限仅允许获得正确授权的员工读取和查看其内容,但默认情况下,所有人都能看见树中描述该共享的卷对象( Volume Object )。财务部门不希望非 Finance 组成员的任何人在 Active Directory 中看到该共享。

同样,我们需要确定的第一件事是当前如何向用户授予权限。我们查看卷对象上的访问控制列表( Access Control List ,ACL ),发现授予普通用户的唯一权限是针对经过身份验证的用户( Authenticated Users )的通用读取访问控制项( Generic Read ACE )。由于这是一个单独的对象,为其创建整个组织单位( Organizational Unit ,OU )可能并不合理,因此我们打开该卷对象的权限编辑器窗口,并删除“经过身份验证的用户”组条目。然后为 Finance 组添加一个条目,并分配“读取”和“列出”权限。



#### 使用机密位限制除 HR 以外的所有人查看国家/地区 ID 号

经过多次讨论,决定将国家/地区 ID 号从专有数据库迁移并插入到 Active Directory 中。由于默认情况下只有人力资源部门和域管理员( Domain Admins )才能看到该属性,因此对其可见性存在诸多顾虑。

您使用新的国家/地区 ID 号属性扩展架构( Schema ),并将 `searchFlags` 属性设置为 `128`,以指示应使用机密属性功能保护该属性。现在,您只需创建一个名为 *HR-Confidential* 的新组,并在每个域的根处分配一个可继承的访问控制项( Access Control Entry ,ACE ),授予该组对用户对象上国家/地区 ID 号属性的控制访问权限。

以后,如果有人决定还要保护该属性免受域管理员的访问,则需要逐一为每个对象应用针对该组的显式拒绝访问控制项。然而,试图拒绝对域管理员访问目录中数据的做法实际上并不具备可执行性。无论何时,只要域管理员想要再次访问该属性,她自己就可以直接修改 ACL。如果您绝对不能允许域管理员访问这些数据,则需要寻找其他方式来保护数据,例如使用第三方加密,或将数据放置在不属于该域、因而不受域管理员控制的计算机上。

### 16.7 AdminSDHolder 与受保护对象

Active Directory 需要防止普通 OU 管理委派意外影响域内高权限账户和组。假设 Helpdesk 被授权重置某个 OU 中普通用户的密码，如果域管理员账户也像普通用户一样继承该 OU 的权限，Helpdesk 的委派范围就可能意外扩展到域级管理账户。AdminSDHolder 机制就是为了解决这类权限边界问题。

**AdminSDHolder 是权限模板对象**

每个 AD 域的 System 容器中都有一个特殊对象：

`CN=AdminSDHolder,CN=System,<domain DN>`

该对象的 `nTSecurityDescriptor` 保存受保护账户和组使用的安全描述符模板。它本身也受到继承保护，避免父容器权限变化影响模板。

**SDProp 是定期执行模板维护的过程**

SDProp（Security Descriptor Propagator）默认每隔 60 分钟在该域 PDC Emulator 所在的域控制器上运行。它枚举当前域中属于受保护范围的安全主体，将其安全描述符与 AdminSDHolder 模板进行比较；如果需要修正，就把模板中的安全描述符应用到受保护对象，并禁用该对象的 DACL 继承。

因此，AdminSDHolder 和 SDProp 的分工是：

- AdminSDHolder：保存受保护对象应采用的权限模板。
- SDProp：识别受保护对象，并定期将模板权限应用到这些对象。
- 受保护对象：保存应用后的安全描述符，并关闭来自父 OU 的 DACL 继承。

这也解释了为什么管理员直接在某个受保护账户上添加的 ACL，之后可能被 SDProp 按模板重置。若需要调整受保护对象的通用权限，应评估并修改该域的 AdminSDHolder 模板，而不是只修改某个成员对象。

**哪些账户和组受到保护？**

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

保护范围不仅包括这些组对象本身，也包括直接或传递属于受保护组的安全主体。检查时必须考虑嵌套组成员关系，不能只查看用户的直接组成员列表。Microsoft 的受保护组清单和协议定义会随 Windows Server 版本演进，应以目标环境对应的官方文档为准。

**adminCount 的作用与局限**

受保护对象通常会将 `adminCount` 设置为 `1`，但这个属性只是保护状态的辅助线索，不是 SDProp 判断对象是否属于受保护范围的唯一条件。

尤其要注意：用户从受保护组移除后，AD DS 不会自动把 `adminCount` 清零，也不会自动恢复 DACL 继承。此时对象可能已经不再被 SDProp 维护，但仍保留继承保护标志和旧的安全描述符。因此：

- `adminCount=1` 不足以证明对象当前仍属于受保护组。
- `adminCount` 缺失或为 0，也不能代替对实际组成员关系和 ACL 的检查。
- 清理遗留对象时，必须先确认其不再直接或传递属于任何受保护组，再检查安全描述符、恢复继承，并按组织基线处理 `adminCount`。

不要只把 `adminCount` 改为 0 就认为保护已经解除。真正影响对象是否继续获得模板权限的是受保护组成员关系和 AdminSDHolder/SDProp 机制；真正影响对象是否重新接收 OU 权限的是其 DACL 继承状态。

**排查一个权限被覆盖的案例**

假设管理员在某个域管理员账户上手动添加了一条允许 Helpdesk 重置密码的 ACE。稍后 SDProp 执行时，会把该账户的安全描述符重新设置为 AdminSDHolder 模板中的权限。新加的 ACE 如果不在模板中，就会被覆盖。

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

生产环境通常应保留默认间隔。缩短间隔会增加域控制器 LSASS 的处理负载，且不能替代正确的权限模板设计。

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

这项排除会降低相应操作员组成员受到 AdminSDHolder 保护的程度，应先确认业务需求和风险，并记录变更审批。通常不建议修改默认保护范围。

参考：[Microsoft Learn：Appendix C - Protected Accounts and Groups in Active Directory](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory)、[MS-ADTS：AdminSDHolder](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/dd3d29f3-8e1e-4e8c-a210-9eaef3abd628)、[MS-ADTS：Configurable State / dwAdminSDExMask](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/50097362-ede5-40fa-973e-8d65e782e384)、[MS-ADTS：runProtectAdminGroupsTask](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f9dbd527-5594-4d27-be4b-ec16d23136e6)。

### 16.8 动态访问控制（Dynamic Access Control，DAC）

传统 Windows 文件访问控制主要依赖用户和组的 SID。假设财务部门的一份文件只能由“财务部员工”中的“经理”读取，传统做法通常需要创建一个“财务经理”组，再把符合条件的用户加入该组。若组织还要区分地区、雇佣类型、数据级别和设备归属，权限组合会越来越多，组成员关系也需要持续维护。

动态访问控制（DAC）为文件服务器增加了基于声明和资源属性的授权方式。它并不是取代 NTFS DACL，而是在原有访问检查基础上增加一套可集中管理的条件规则。授权条件可以同时引用：

- **用户声明（User Claims）**：描述用户的属性，例如部门、员工类型、工作地点或安全级别。
- **设备声明（Device Claims）**：描述发起访问的计算机，例如设备是否属于受管理的公司设备。
- **资源属性（Resource Properties）**：描述文件或文件夹，例如数据类别、机密级别或是否包含个人身份信息。
- **组成员关系**：继续使用用户或设备所属安全组作为授权条件。

这些信息可以组合成布尔表达式。例如，允许访问某份财务文件的条件可以是：

`用户属于 Finance 组 AND 用户类型为 FullTime AND 设备属于受管理设备`

若文件本身还标记为高敏感级别，规则也可以把资源属性纳入条件。这样，管理员不必为每一种属性组合都创建一个新组。

**声明不是普通的 AD 属性副本**

声明（Claim）是由 Windows 身份验证和授权机制携带的属性-值信息。AD 中的用户属性可以作为声明来源，但并不是所有 AD 属性都会自动进入用户令牌。管理员需要创建声明类型，指定从哪个目录属性取值，并通过域控制器的 KDC、Kerberos PAC 和 Windows 安全组件将适用的声明传递到资源服务器。

对于用户声明，文件服务器在处理 Kerberos 身份时，会使用票据及其 PAC 中的授权数据建立本机安全上下文。设备声明则依赖复合身份验证（Compound Authentication）：用户身份与客户端设备身份共同参与服务票据和资源访问检查。服务票据、PAC、声明和 Windows Access Token 属于不同层次，不能将它们视为同一个对象。

如果用户由较旧版本 DC 验证，而文件服务器需要用户声明，文件服务器可以按照相应策略向支持声明的 KDC 请求用户信息。相关机制涉及 S4U2Self 和 PAC 声明数据；这不是 DC 把已经构造好的 Windows Access Token 直接发送给文件服务器。参见 [Microsoft：Microsoft network server - Attempt S4U2Self to obtain claim information](https://learn.microsoft.com/en-us/windows-server/security/threat-protection/security-policy-settings/microsoft-network-server-attempt-s4u2self-to-obtain-claim-information) 和 [MS-SFU：S4U2Self](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/02636893-7a1f-4357-af9a-b672e3e3de13)。

设备声明还可以通过复合身份验证参与资源访问判断。例如，组织可以要求访问敏感文件的用户必须从受管理的公司计算机发起连接。此时，授权条件不只检查用户是谁，还会检查请求来自哪台设备。

文件和文件夹本身也可以具有资源属性。这些属性可由管理员手动分类，也可以由文件分类基础结构（File Classification Infrastructure，FCI）等机制根据文件内容或位置进行分类。DAC 因而把用户、设备和资源三个维度放进同一套授权模型。

**DAC 的几个组成部分**

| 组件 | 解决的问题 | 主要配置位置 |
| --- | --- | --- |
| 声明类型（Claim Type） | 哪个用户或设备属性可以作为授权条件？ | ADAC 的 Dynamic Access Control |
| 资源属性（Resource Property） | 文件或文件夹具有哪些分类信息？ | ADAC 的 Resource Properties |
| 中央访问规则（Central Access Rule） | 什么用户、设备和资源条件满足时，允许或拒绝访问？ | ADAC 的 Central Access Rules |
| 中央访问策略（Central Access Policy） | 哪些中央访问规则作为一组策略发布？ | ADAC 的 Central Access Policies |
| 组策略部署 | 哪些文件服务器可以使用这些中央访问策略？ | GPMC / GPO |
| 文件夹应用 | 哪个文件夹树实际应用哪项中央访问策略？ | 文件服务器的高级安全设置 |

需要注意，创建中央访问策略并不意味着它会自动作用于文件服务器上的所有文件。策略需要先发布到文件服务器，再明确应用到目标文件夹；资源属性也必须写入文件或文件夹，规则的条件才能匹配。

DAC 的部署横跨 AD、Kerberos、组策略和文件服务器。本文重点解释 AD 侧的声明与策略对象，以及它们如何与文件服务器授权衔接；文件服务器的完整分类和存储治理方案不在本节展开。

#### 为动态访问控制配置 Active Directory

DAC 可以从较简单的组条件开始使用，不必一开始就配置用户声明或资源分类。例如，Windows Server 2012 文件服务器支持在访问控制表达式中组合组成员关系，用 AND、OR 等逻辑判断用户是否属于指定的多个组。

当授权条件需要引用用户或设备属性时，就需要在 AD 中配置声明类型，并通过组策略启用 KDC 对声明和复合身份验证的支持。若还要依据文件自身属性授权，则需要定义资源属性、中央访问规则和中央访问策略，并将策略发布到文件服务器。

ADAC 的 Dynamic Access Control 节点集中管理声明类型、资源属性、中央访问规则和中央访问策略。跨林信任场景中的声明转换则需要额外配置信任属性和声明转换策略，不能只靠创建声明类型完成。

##### 配置声明类型（Claim Type）

声明类型（Claim Type）定义一类可用于访问控制判断的声明，并指定声明值从哪里取得。对于用户声明，来源通常是 AD 用户对象上的某个属性；对于设备声明，来源则是计算机对象或设备身份相关属性。声明类型本身只定义“读取哪个属性、以什么类型和值表示”，不会自动把该属性值写入每个用户的访问令牌。

例如，组织希望根据员工类型限制文件访问，可以创建名为 `Employee Type` 的声明类型，并将其来源映射到用户对象的 `employeeType` 属性。用户对象中存储的值，例如 `FullTime`、`Contractor` 或 `Vendor`，会成为声明值，供后续访问规则使用。

在 ADAC 中，打开 *Dynamic Access Control → Claim Types*，创建新的声明类型，并选择适用的用户或设备属性。图 16-20 展示了以 `employeeType` 创建 Employee Type 声明类型的示例。

![Creating the Employee Type claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663522.webp)

图 16-20. 创建 Employee Type 声明

**建议值只是管理界面的可选值提示**

如果属性通常只使用一组固定值，可以为声明类型配置建议值（Suggested Values）。例如，为 Employee Type 声明添加 `FullTime`、`Contractor` 和 `Vendor`。其中 Value 是实际写入 AD 属性、并参与条件比较的值；Display Name 是管理界面向管理员显示的名称。二者可以不同，但访问规则比较的是实际值，不是显示名称。

图 16-21 展示了为声明添加建议值的过程。

![Adding a suggested value for a claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663523.webp)

图 16-21. 为声明添加建议值

建议值主要帮助管理员在 ACL 或中央访问规则编辑器中选择一致的值。它不会自动验证用户对象属性，也不会阻止管理员或预配系统写入列表之外的值。如果组织要求属性只能使用固定值，还需要通过身份预配流程、管理应用或目录写入控制来保证数据质量。

**把属性发布为声明后，属性值格式就成为授权契约**

声明类型建立后，文件访问规则可能会直接比较声明值。例如，规则要求 `Employee Type = FullTime`。如果人力资源系统原先写入 `FullTime`，后来改为 `Full-Time`，用户对象中的属性虽然只是格式变化，但所有依赖旧值的访问规则都会停止匹配。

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

这一步只是把 CAP 定义发布到文件服务器，使服务器能够识别该策略；它还不会自动把 CAP 应用到文件服务器上的所有文件夹。

**第五步：在目标文件夹上应用中央访问策略**

在文件服务器上，打开目标文件夹的“属性”→“安全”→“高级”→“中央策略”，选择已经发布到该服务器的 CAP。图 16-26 展示了在文件夹上应用中央访问策略的过程。

![Central access policy application](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663528.webp)

图 16-26. 中央访问策略应用

此时，文件服务器在检查访问请求时，会同时考虑文件/文件夹原有的 NTFS DACL 和已应用的中央访问策略。CAP 不会简单替换 NTFS DACL：两者共同参与访问判断。用户必须通过 NTFS DACL 的访问检查，也必须满足适用的中央访问策略要求，才能获得相应访问权限。CAP 不能用来绕过原有 DACL 授予访问。

**建议模式与强制模式**

创建中央访问规则时，可以选择以建议（Staging）方式评估规则，或将规则作为实际访问控制要求执行。

- **建议模式（Staging）**：用于评估规则影响。文件服务器记录哪些访问请求会受到规则影响，但不会因为该建议规则而拒绝原本由 DACL 允许的访问。管理员可通过审核事件检查策略是否会误伤业务。
- **强制模式（Enforced）**：中央访问策略正式参与访问检查。请求必须同时满足适用的 NTFS DACL 和 CAP 条件；若 CAP 拒绝访问，即使 NTFS DACL 允许，也会被拒绝。

部署新 CAP 时，应先使用建议模式收集实际访问数据，确认资源分类、声明值和规则条件正确，再切换到强制模式。建议模式的审核结果必须结合事件中的主体、资源和策略信息分析，不能仅凭出现事件就认定用户已经被拒绝访问。

若要记录建议模式和文件访问相关事件，应在文件服务器 GPO 中启用相应的高级审核子类别，包括“审核中央访问策略暂存”（Audit Central Access Policy Staging）和“审核文件系统”（Audit File System），并在文件/文件夹 SACL 中配置匹配的审核 ACE。审核策略、SACL 和 CAP 的 Staging 规则承担不同职责，必须分别配置。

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
| Supported | 声明并支持这些功能；由客户端请求相应能力 | 逐步部署或域中仍有不支持新功能的 DC |
| Always provide claims | 对适用账户始终提供声明 | 域功能级别至少为 Windows Server 2012，且域内所有 DC 均运行支持该功能的 Windows Server 版本 |

同一域中的 DC 应使用一致的策略设置。部署声明和复合身份验证时，还必须保证有足够的受支持 DC 处理客户端请求；否则，客户端联系到不支持该功能的 DC 时，相关身份验证或声明获取会失败。Microsoft 的 DAC 部署指南明确要求域内具备足够的受支持 DC，并说明默认情况下客户端会优先使用站点内 DC。

**客户端：请求用户声明和复合身份材料**

在发起访问的 Windows 客户端上，进入：

`计算机配置 → 策略 → 管理模板 → 系统 → Kerberos`

启用 **Kerberos client support for claims, compound authentication and Kerberos armoring**。启用后，客户端会在域支持这些功能时请求声明，并提供建立复合身份验证所需的信息；未启用时，客户端不会主动请求这些信息。

**资源服务器：声明是否接受复合身份**

在文件服务器或其他承载目标服务的计算机上，配置 **Support compound authentication**。此策略控制该计算机的 AD 账户是否支持复合身份验证：

- **Never**：该计算机账户不提供复合身份验证。
- **Automatic**：当一个或多个应用程序配置为使用 DAC 时提供复合身份验证。
- **Always**：始终提供复合身份验证。

该设置属于资源服务器，不是客户端策略。若服务使用组托管服务账户（gMSA），应根据该服务账户和所用 Windows Server 版本的支持方式单独核对其复合身份验证配置，不要把计算机账户的策略选项直接等同于 gMSA 的配置属性。

**KDC 是否主动请求复合身份**

资源域的 KDC 还可以通过 **Request compound authentication** 策略主动请求复合身份验证。它与客户端的“Kerberos client support...”以及资源服务器的“Support compound authentication”是不同位置、不同职责的策略：

- 客户端策略：决定客户端是否请求声明并提供复合身份材料。
- 资源服务器策略：决定服务端计算机账户是否支持复合身份验证。
- KDC 策略：决定域控制器是否支持相关协议，以及是否主动请求复合身份验证。

不要把“客户端发送复合身份请求”“资源服务器声明支持”和“KDC 请求复合身份”当成同一个开关。三端配置必须匹配，服务票据中才会包含资源服务器可用于识别用户与设备的复合身份信息。

**部署顺序与检查重点**

建议先在测试域中按以下顺序配置：

1. 确认域功能级别和所有 DC 的操作系统版本。
2. 在相关 DC 上统一启用 KDC 声明与复合身份验证支持。
3. 在客户端启用 Kerberos 声明与复合身份验证支持。
4. 在资源服务器上启用复合身份验证支持。
5. 按设计决定是否启用 KDC 的 Request compound authentication。
6. 使用实际文件访问请求检查 Kerberos 服务票据、PAC 和资源访问结果，确认用户声明与设备身份确实参与了访问判断。

不要仅凭 GPO 显示“已启用”就认定 DAC 已经正常工作。真正的判断依据是目标服务获得的 Kerberos 身份信息，以及文件服务器在访问检查中是否按预期使用用户声明、设备身份和资源属性。

参考：[Microsoft Learn：Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)、[Kerberos Policy CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-kerberos)、[ADMX_Kerberos Policy CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-kerberos)、[Microsoft：Compound authentication and AD DS claims](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/ad-fs-compound-authentication-and-ad-ds-claims)。

![DAC 用户声明与设备复合身份验证流程](./image/diagrams/dac-compound-authentication-flow.svg)

*流程图说明：用户声明由 KDC 按域策略提供；设备身份通过复合身份验证与用户身份共同进入资源服务器的安全上下文。文件服务器随后结合资源属性、NTFS DACL 和中央访问策略作出访问决定。*

#### 在文件服务器上使用动态访问控制

虽然我们已经探讨了如何通过中央访问策略应用访问控制列表，但也可以直接开始使用声明以及动态访问控制带来的新 ACL 功能，而不必经过中央访问策略流程。

##### 使用组成员关系构建复合条件

DAC 的条件表达式可以组合多个用户或设备组，而不必为每一种组合单独创建一个新组。例如，某个财务文件夹只允许同时属于 Finance Users 和 Managers 两个组的用户读取。

在文件夹的高级安全设置中添加允许 ACE，并为其配置条件：

`User is member of Finance Users AND User is member of Managers`

这里的 AND 表示两个条件都必须成立。若使用 OR，则任意一个条件成立即可。条件表达式是附加在 ACE 上的访问条件，不是把用户自动加入一个新的 AD 组，也不会改变用户的实际组成员关系。

设计条件时，应把逻辑写清楚：

| 表达式 | 含义 | 访问范围 |
| --- | --- | --- |
| Finance Users AND Managers | 同时属于两个组 | 仅同时满足两组条件的用户 |
| Finance Users OR Managers | 至少属于其中一个组 | 两组成员的并集 |
| Finance Users AND NOT Vendors | 属于财务组且不是供应商 | 排除供应商身份的财务用户 |

复合条件可以减少为每种组合建立的专用组，但不会消除组管理本身。管理员仍需维护 Finance Users、Managers 等基础组的成员关系，并检查用户是否通过嵌套组满足条件。

##### 在 ACL 条件中使用声明和资源属性

在 ACL 条件中，除了检查用户或设备是否属于某个组，还可以比较用户声明、设备声明和目标资源属性。例如，在前面的财务访问条件中加入一项限制：供应商不得访问内部财务文件。

假设用户声明类型为 `Employee Type`，来源属性为 `employeeType`，其值为 `FullTime`、`Contractor` 或 `Vendor`。可以把访问条件写为：

`User is member of Finance Users AND User is member of Managers AND User.Employee Type != Vendor`

该表达式要求用户同时属于两个指定组，并且 Employee Type 声明值不能是 Vendor。若用户对象没有该属性值，或声明未能通过 Kerberos 身份验证链路提供给文件服务器，条件就无法按预期成立。因此，部署前必须确认属性值已填充、声明类型映射正确、KDC 已提供用户声明，并检查文件服务器实际收到的声明。

资源属性也可以加入条件。例如，只有被标记为 PII 且影响级别为 High 的文件才执行更严格的访问规则：

`Resource.PII = True AND Resource.Impact = High`

这里的 `Resource.PII` 和 `Resource.Impact` 是文件或文件夹上的资源属性，不是用户声明。它们由文件分类或管理流程写入资源元数据，再由文件服务器在访问检查时读取。

设计表达式时，应分别确认三类数据：

- **用户/设备声明**：由 AD 属性和 Kerberos 声明、复合身份验证机制提供。
- **资源属性**：由文件分类或管理员写入文件/文件夹。
- **组成员关系**：由 AD 安全组及其嵌套成员关系提供。

不要把三种数据源混为一谈。条件表达式只是引用这些数据进行判断；它不会自动填充员工类型、识别供应商，也不会自动给文件分类。

##### 使用 DAC 条件配置审核

DAC 不仅能为文件访问配置条件授权，也可以为审核设置条件。传统文件系统审核通常针对某个用户或组、某类文件操作配置 SACL；DAC 则允许审核 ACE 使用用户声明、设备声明和资源属性作为条件，从而把审核范围限定到特定数据或特定访问者。

例如，组织希望记录对包含 PII 的文件的访问，可以在文件或文件夹的 SACL 中配置审核 ACE，并将审核条件限定为：

`Resource.PII = True`

也可以进一步加入用户或设备条件，例如只记录供应商账户访问 PII 文件的行为。图 16-29 展示了按 PII 资源属性配置审核条件的示例。

![Configuring auditing of access to personally identifiable information](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663531.webp)

图 16-29. 配置对个人身份信息访问的审核

要使条件审核生成事件，需要完成三项配置：

1. 在文件或文件夹 SACL 中添加审核 ACE，指定需要审核的操作、成功/失败以及 DAC 条件。
2. 在文件服务器上启用匹配的高级审核策略，例如“审核文件系统”（Audit File System）；若要评估中央访问策略的建议模式，还要启用“审核中央访问策略暂存”（Audit Central Access Policy Staging）。
3. 确保文件服务器安全日志有足够容量，并将事件转发到集中日志系统，便于关联主体、资源路径、访问类型和策略条件。

SACL 决定哪些访问需要审核，审核策略启用相应事件类别，DAC 条件则进一步筛选符合条件的用户、设备或资源。三者职责不同。若只配置条件审核 ACE 而没有启用相应审核策略，文件服务器不会按预期记录审核事件；若只启用审核策略而没有匹配的 SACL，也不会自动记录所有文件访问。

还要区分文件系统访问审核与中央访问策略建议模式审核：前者记录符合 SACL 的文件访问行为；后者用于评估中央访问策略如果强制执行，会对哪些访问产生影响。建议模式用于部署前验证策略，不等于实际拒绝访问。

参考：[Microsoft Learn：Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)、[Microsoft Learn：Audit File System](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-file-system)。

### 16.9 本章小结

Active Directory 的权限管理不仅是为对象添加允许或拒绝 ACE，还需要同时考虑对象类默认安全描述符、父容器继承、组成员关系、属性级权限和特殊目录操作。设计权限时，应先明确管理任务，再确定目标对象、访问权、受托组和继承范围；不要用“管理用户”或“完全控制”这样的宽泛描述代替具体授权要求。

本章介绍的权限管理重点包括：

- **对象与属性权限**：通过 DACL、ACE、访问掩码和对象 GUID，控制谁可以读取、修改、创建或删除目录对象及其属性。
- **继承与默认安全描述符**：理解对象类默认权限、父容器继承和对象自身显式 ACE 的来源，检查对象的实际 DACL，而不是只依据父 OU 的权限界面推断。
- **权限组与委派设计**：将权限授予职责清晰的安全组，按需要使用角色组嵌套权限组，并记录每项授权的业务目的和撤销方式。
- **审核**：通过 SACL 指定需要记录的访问，再启用匹配的高级审核策略。读取访问与目录更改使用不同的审核类别，事件也会记录在执行操作的域控制器上。
- **AdminSDHolder 与受保护对象**：AdminSDHolder 保存权限模板，SDProp 定期维护受保护对象的安全描述符。移出受保护组不会自动恢复对象的 DACL 继承。
- **动态访问控制（DAC）**：把用户声明、设备身份和资源属性纳入文件访问条件。声明类型、资源属性、中央访问规则和中央访问策略各自承担不同职责；中央访问策略需要发布到文件服务器并应用到目标文件夹。

合理的权限方案应当让每项授权都有明确的责任主体、具体的操作范围和可追踪的变更记录。审核则应围绕需要回答的安全问题设计，明确要记录的对象、属性、主体和操作，不应无差别地记录整个目录树的所有活动。



---

## 第 17 章 设计和实现架构扩展

Active Directory 的架构（Schema）定义目录中可以创建哪些对象，以及每类对象可以包含哪些属性。用户、组、计算机等对象类，以及它们的名称、邮箱、电话号码和组成员关系等属性，都由架构定义。应用程序若需要在 AD 中保存默认架构没有提供的数据，就需要评估是否扩展架构。

架构扩展不是简单地“增加一个字段”。架构对象在林范围内共享，并通过目录复制传播；新建的类和属性会成为林架构的一部分，供该林中的域和应用程序共同使用。因此，设计阶段必须考虑数据语义、属性语法、对象类关系、唯一标识符、复制范围和长期兼容性。

进行架构扩展时，需要牢记以下原则：

- **先检查现有架构**：确认是否已有语义相符的类或属性。不要仅为了获得更合适的显示名称，就创建重复字段或改变系统属性的用途。
- **谨慎设计新对象**：属性的语法、取值范围、是否多值、是否允许索引，以及是否加入全局编录部分属性集，都会影响后续应用和目录运行。
- **将架构变更视为长期承诺**：架构对象不能像普通目录对象一样删除。Windows Server 2003 及更高版本允许将部分架构对象标记为失效（Defunct），但这不等于从架构数据库中彻底删除；已经部署的应用和数据仍需迁移与清理。
- **评估复制与应用依赖**：架构修改会复制到林中的域控制器。将属性加入全局编录部分属性集，还会影响 GC 保存和复制的数据。

本章先讨论架构扩展前的数据建模和治理，再介绍如何创建类与属性、如何使用 LDIF 导入扩展，以及如何处理架构冲突和失效对象。示例以新增通用类和扩展用户对象为主。

> **前置知识**：本章会直接使用 Schema、Class、Attribute、OID、Schema Master 和部分属性集等概念。若对架构分区、类继承和属性定义还不熟悉，请先复习第 5 章。

### 17.1 在组织中指定负责人

架构扩展涉及两类需要明确的责任：OID 命名空间管理，以及 AD 架构变更管理。组织可以由同一团队承担这两项工作，但必须明确谁负责分配标识符、谁审批架构设计，以及谁负责在生产林中实施变更。

**OID 管理职责**

对象标识符（Object Identifier，OID）是用于唯一标识架构类、属性及其他目录定义的数字标识。组织应为自己的架构扩展规划一段专用 OID 命名空间，并维护分配记录。OID 管理员负责：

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

架构修改通常要求执行账户具有 Schema Admins 所需权限，并且变更必须由 Schema Master 处理。生产环境不应长期保留不必要的 Schema Admins 成员；完成变更后，应按组织的特权账户管理流程撤销临时授权。

**向应用供应商交付架构扩展**

如果软件产品需要修改客户的 AD 架构，供应商应随安装包提供完整的架构变更清单，说明将创建或修改哪些类和属性、每项变更的用途、OID、语法、默认值和兼容性要求。最好同时提供 LDIF 文件，使客户可以在导入前审查具体内容，并纳入自己的架构变更审批流程。

不要让安装程序在没有明确说明的情况下直接修改客户林架构。架构是林级共享定义，客户需要知道变更内容、执行账户要求、复制影响，以及卸载软件后哪些架构对象和数据仍会保留。

OID 管理员与 AD 架构管理员可以由同一人或团队担任。关键不在于岗位数量，而在于每个 OID 都有唯一分配记录，每次架构修改都有明确的设计责任、审批和实施记录。

### 17.2 更改架构前的考量

修改架构之前，先确定要保存的数据、使用这些数据的系统，以及数据需要在哪些目录范围内可见。架构扩展会影响整个林的目录定义，而数据值会按照所在命名上下文的复制拓扑传播。因此，不能只因为某个应用需要一个新字段，就立即创建属性。

#### 设计数据

首先列出应用真正需要保存的数据，并为每项数据明确：

- 数据代表什么，采用什么业务定义；
- 由哪个系统创建和维护；
- 哪些用户、计算机或应用程序需要读取或修改；
- 数据是否敏感，是否适合存入 AD；
- 数据更新频率和预期规模；
- 需要在哪些域、DC 或全局编录中查询。

例如，办公地点、电话号码和部门信息通常适合放在用户对象中，因为这些数据需要被身份验证、地址簿和目录查询使用。鞋码、衬衫尺码或其他与目录身份管理无关的数据，即使技术上可以创建属性，也不代表应当放入 AD。

**数据放在哪里，会决定它的复制范围。**

- 域命名上下文中的对象和属性值会复制到该域的域控制器。
- 如果某个属性被加入全局编录的部分属性集（Partial Attribute Set，PAS），该属性值还会复制到林中的全局编录服务器，供跨域搜索使用。
- 应用程序分区只复制到加入该分区复制范围的 DC。
- AD LDS 实例和 SQL Server 等独立数据存储可以避免把与目录身份无关的数据放入 AD DS 林。

因此，不能笼统地说“添加一个属性就会复制到林中的所有 DC”。应区分属性定义在 Schema NC 中的林级复制，以及属性值所在对象的域命名上下文复制；是否进入 GC，则取决于该属性是否属于 PAS。

数据量和更新频率同样重要。把大量频繁变化的业务数据放进域命名上下文，会增加 DC 之间的复制负载；把不需要跨域查询的属性加入 PAS，则会增加 GC 的存储和复制成本。架构设计时，应根据查询需求决定是否将属性加入 PAS，而不是默认所有新属性都应进入全局编录。

对于敏感数据，还要考虑目录复制和高权限读取边界。AD DS 的复制会把数据传播到相关 DC，不能把“用户界面隐藏属性”当作数据隔离。若数据只供某个应用使用，或需要更严格的数据访问与保留控制，AD LDS、应用数据库或其他专用存储可能更合适。

#### 是否真的需要修改架构

发现某个业务字段没有对应的 AD 属性时，先检查现有架构中是否已有语义相符的属性。判断标准不是属性名称看起来是否合适，而是它的定义、语法、取值范围和预期用途是否与业务数据一致。

例如，组织需要保存员工编号，应先检查用户类现有属性中是否有专门用于员工标识的字段。若现有属性的语义、格式和应用兼容性均符合要求，就可以直接使用；若只是名称相似，但属性有其他系统用途或格式限制，则不能为了省去架构扩展而强行复用。

原书以大学保存 UCAS 编号为例：当时学校评估后选择了语义接近的现有属性，而不是创建一个新的 `UCAS-Number` 属性。这个例子说明，复用现有属性可以避免不必要的架构对象，但前提是数据定义确实匹配。不要把基础架构属性当成任意可用的空字段；操作系统、Exchange 或其他目录应用可能依赖其原始语义。

如果林中已安装 Exchange，架构中还可能包含 `extensionAttribute1`、`extensionAttribute2` 等扩展属性。它们常被 Exchange 和组织内部应用用于存放自定义业务信息，但并不是可以不经评估随意占用的通用空白字段。使用前应检查现有 Exchange 配置、同步规则、地址簿策略和其他应用是否已经依赖这些属性。没有部署 Exchange 架构扩展的林，也不能假定这些属性一定存在。

当需要保存大量结构化数据、需要定义新的对象类型，或现有属性无法准确表达业务语义时，才应认真考虑创建新的类和属性。不要为了给一个现有字段换个更漂亮的名称而扩展架构。

#### 从全局角度进行设计

如果确认需要扩展架构，应把所有相关类和属性作为一个整体的数据模型设计，而不是每出现一个需求就单独添加一个字段。对每个新类和属性，至少回答以下问题：

- **是否已经存在等价定义？** 检查默认架构和已有第三方扩展，避免重复创建。
- **数据语义是否稳定？** 明确属性的业务含义、语法、长度、范围、是否多值，以及是否允许空值。
- **属性应属于哪个类？** 如果这些属性只适用于某一类对象，应考虑新建结构化类或辅助类，而不是把它们全部加入过于宽泛的基础类。
- **是否需要继承？** 多个对象类共享一组属性时，可以考虑辅助类（Auxiliary Class）；但应评估它对目标对象类和现有应用的影响。
- **是否需要索引或加入 PAS？** 只有在查询模式确实需要时才启用索引或全局编录复制。索引和 PAS 都会增加目录维护成本。
- **管理工具能否使用新属性？** 新属性不会自动出现在 ADUC 或其他管理界面中。应用程序、脚本、同步工具和自定义管理界面都需要知道该属性的 LDAP Display Name、语法和用途。
- **变更会影响谁？** 评估其他域、应用团队、身份同步系统、第三方产品和未来升级的兼容性。

属性语法是架构设计中的重要决定。创建后，不能像修改普通业务配置那样随意把属性从一种语法改成另一种语法。例如，字符串属性和整数属性的存储、比较和应用程序处理方式不同。若最初定义为不区分大小写的字符串，后来业务要求区分大小写，通常需要创建新属性、迁移数据并更新依赖应用，而不是直接改变既有属性的语法。

如果某项数据只适用于少数特定对象，可以考虑使用辅助类把相关属性作为一组加入对象，而不是将所有自定义属性都塞进 User 或 Computer 等基础类。这样可以让数据模型表达对象实际具备的扩展能力，也便于后续应用识别。

架构扩展还必须考虑管理工具。即使新属性已经成功写入用户对象，ADUC 也不会自动为它生成属性页或编辑控件。需要使用该属性的应用程序必须显式支持它，或由组织提供相应的管理工具和预配流程。

#### 选择合理的命名前缀

自定义架构对象的名称必须避免与 Microsoft 或其他供应商的对象发生冲突。为属性和类使用组织专属前缀，是区分不同来源的基本方法。

例如，组织可以使用 `Contoso` 作为前缀，创建 `contosoEmployeeCategory`、`contosoAssetOwner` 等属性。不要只使用 `custom1`、`attribute2` 这样的通用名称，因为其他软件供应商可能采用相同名称。

如果两个供应商在同一个林中创建同名属性，AD 无法同时保留两个同名架构定义。冲突可能导致应用安装失败，或迫使组织重新设计并迁移其中一方的数据。因此，前缀应在组织或产品范围内唯一，并与 OID 分配记录一起维护。

此外，不要修改 Microsoft 定义的默认系统属性的名称、语法或原始用途。向现有类添加自定义属性与改变现有属性定义是两种不同操作；前者通常是架构扩展的常见方式，后者会破坏系统或应用程序对原有属性语义的依赖。

### 17.3 创建架构扩展

确定需要扩展架构后，下一步是把设计转换成可审查、可重复执行的变更。AD DS 提供多种修改架构的方式，常见方法包括：

- **Active Directory Schema MMC 管理单元**：以图形界面创建和修改类、属性，适合在开发林中探索和设计。
- **LDIF 文件**：以文本形式描述要添加或修改的目录对象，便于审查、版本管理、归档和在不同环境中重复实施。
- **ADSI / LDAP 程序接口**：由脚本或应用程序通过 LDAP 操作直接创建和修改架构对象，适合自动化部署，但必须清楚记录实际执行的变更。

生产环境的架构修改应当能够被审查和追踪。LDIF 的优势在于它是可读的文本文件，管理员可以在导入前检查每个类和属性的定义、OID、语法和必需字段，也可以把变更文件纳入代码仓库和审批流程。不要让供应商安装程序在没有清单和审批的情况下静默修改林架构。

一种常见的工作方式是：先在开发林或 AD LDS 测试实例中设计类和属性，再使用 LDIFDE 或 AD Schema Analyzer 导出架构变更，最后由生产环境的架构管理员审查并导入。这样可以把“设计和试验”与“修改生产林”分开，降低直接在生产架构中试错的风险。

无论采用哪种方式，架构修改最终都由 Schema Master 协调，并受到 Schema Admins 权限和目录服务校验规则约束。导入 LDIF 并不意味着所有定义一定会被接受；每个架构对象仍必须满足必需属性、OID 唯一性、语法组合和类关系等要求。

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

每台域控制器都会在内存中维护架构缓存。目录服务在创建或修改对象时，需要根据架构检查对象类、属性、语法、必需属性和允许属性等规则。如果每次目录操作都重新读取并解析 Schema Naming Context 中的全部定义，成本会很高，因此 DC 会把架构定义加载到内存中供目录服务快速使用。

架构缓存来源于该 DC 本地数据库中的 Schema Naming Context。缓存包含目录服务解释类和属性定义所需的信息，并提供按 OID、LDAP Display Name 等标识查找架构对象的能力。它不是一个供管理员独立编辑的目录分区，也不是另一个需要单独复制的架构副本；真正参与林范围复制的是 Schema NC 中的架构对象。

**为什么架构修改后不会立即在每台 DC 上生效？**

架构更新首先由 Schema Master 处理，随后 Schema NC 的更改通过正常目录复制传播到其他 DC。每台 DC 收到更新后，还要更新自己的内存架构缓存。因此，需要区分两个时间点：

1. **架构对象已写入并复制到某台 DC**：该 DC 的 Schema NC 已包含新定义。
2. **该 DC 的内存缓存已刷新**：目录服务开始使用新定义执行对象创建和属性验证。

Microsoft 文档说明，架构缓存会在最后一次架构更改后的五分钟自动刷新；如果五分钟窗口内又发生新的架构修改，计时会重新开始。因此，刚刚创建的属性或类可能已经存在于 Schema NC，但目录服务在缓存刷新前还不能按新定义使用它。

如果应用程序必须立即使用刚创建的架构定义，可以对目标 DC 的 RootDSE（空 DN）执行 `schemaUpdateNow` 操作。该操作会立即重新加载该 DC 的架构缓存；它不会代替 Schema NC 复制，也不会让其他 DC 的缓存同时刷新。需要在其他 DC 上立即使用新定义时，应先确认 Schema NC 已复制到该 DC，再对该 DC 执行缓存刷新。

LDIF 操作示例：

```ldif
dn:
changetype: modify
add: schemaUpdateNow
schemaUpdateNow: 1
-
```

执行该操作需要对相应 DC 的 `nTDSDSA` 对象或 Schema NC 根对象拥有 `Update-Schema-Cache` 控制访问权。操作成功返回后，该 DC 的内存架构缓存已重新加载；若操作返回错误，应先处理权限或目录服务错误，不能继续假定新定义已可用。

在 LDIF 中创建类或修改类的 `mayContain`、`mustContain` 等属性时，如果引用的是新属性的 LDAP Display Name，目标 DC 必须能够在架构缓存中解析该名称。如果使用属性的 OID 作为引用，系统可以直接识别其标识，但这不意味着新架构定义已经在该 DC 的缓存中生效。对实际创建对象或写入属性的操作，仍应确认目标 DC 已完成 Schema NC 复制和缓存刷新。

参考：[Microsoft Learn：Updating the Schema Cache](https://learn.microsoft.com/en-us/windows/win32/ad/updating-the-schema-cache)、[MS-ADTS：schemaUpdateNow](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1c672104-f8c2-45f5-889f-f7738dcb8356)。

#### Schema Master FSMO

Schema Master 是林范围的 FSMO 角色。一个林中只有一个 Schema Master，负责处理 Schema Naming Context 的架构更新。其他 DC 不能各自独立提交架构更改；当架构更新请求到达非角色持有者时，目录服务会将请求引导到当前 Schema Master。

部署新林时，第一台域控制器最初持有 Schema Master 角色。之后可以将角色正常转移到林中的另一台适用 DC。转移角色不会移动或复制架构数据本身；架构对象仍然通过 Schema NC 的目录复制传播。FSMO 角色只决定哪台 DC 有权处理新的架构更新。

**如何查找当前 Schema Master**

可以使用以下 PowerShell 命令查看当前林的 Schema Master：

```powershell
Get-ADForest | Select-Object SchemaMaster
```

也可以通过 RootDSE 和 Schema 容器上的 `fSMORoleOwner` 属性定位角色持有者。该属性引用持有角色的 DC 的 NTDS Settings 对象。

**正常转移 Schema Master**

计划维护或替换角色持有者时，应使用正常转移（Transfer），而不是 Seize。可以使用 Active Directory Schema MMC 管理单元，也可以使用 PowerShell：

```powershell
Move-ADDirectoryServerOperationMasterRole -Identity "DC02" -OperationMasterRole SchemaMaster
```

其中 `DC02` 是准备接管角色的目标域控制器。执行前应确认目标 DC 是可写 DC、复制健康，并且能够正常访问 Schema NC。转移成功后，使用 `Get-ADForest` 再次确认角色持有者。

**Schema Master 故障时的角色夺取**

如果原 Schema Master 永久损坏或无法恢复，才需要在另一台 DC 上夺取（Seize）角色。夺取意味着管理操作将角色所有权强制转移到新 DC；如果旧 DC 随后重新上线，不能让它继续以旧角色持有者身份参与运行，必须按 FSMO 夺取后的恢复要求处理，通常需要清理或重新安装旧服务器的目录服务角色。

Schema Master 不需要持续在线才能处理普通 LDAP 读写和已经存在的目录对象。它必须在执行架构更新时可用。若没有架构变更计划，角色持有者短暂离线通常不会阻止日常域身份验证和普通目录操作。

参考：[Microsoft Learn：Active Directory FSMO Roles](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-roles)、[Microsoft Learn：View and Transfer FSMO Roles](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/view-transfer-fsmo-roles)、[Microsoft Learn：Schema Master FSMO Role](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f15ace51-4dc7-478c-8a7a-86ecc3c00914)。

#### 使用 LDIF 扩展架构

扩展 Active Directory 架构最常用的方法之一是使用 LDAP 数据交换格式（LDAP Data Interchange Format，LDIF）。LDIF 在 RFC 2849 中定义，使用人类可读的文本文件表示目录数据。管理员既可以使用 LDIF 导出 Active Directory 中的数据，也可以通过 LDIF 添加、修改或删除目录数据。

Windows Server 自带的 `ldifde` 程序可以导入和导出 LDIF 文件。要导入 LDIF 文件，可以运行：

~~~
C:\> ldifde -v -i -f import.ldf
~~~

其中，`import.ldf` 是要导入的 LDIF 文件名。

LDIF 文件由一个或多个条目组成，每个条目描述要添加、修改、重命名或删除的目录对象。每个条目以对象的 DN 开始，随后通过 `changetype` 指定操作类型。下面的示例在 Users 容器中创建一个启用安全功能的全局组：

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



使用 LDIF 创建可移植的架构扩展也很方便。只需在 LDIF 文件中添加或修改所需的 `classSchema` 和 `attributeSchema` 对象，管理员就可以使用 Windows 自带的 `ldifde` 或其他 LDIF 客户端将其导入 Active Directory。

下面的 LDIF 示例会创建一个属性，以及一个包含该属性的辅助类：

~~~
dn: cn=myCorp-ITUserBuilding,cn=schema,cn=configuration,dc=X
changetype: add
attributeID: 1.2.3.4.111.1
attributeSyntax: 2.5.5.1
oMSyntax: 127
isSingleValued: TRUE
lDAPDisplayName: myCorp-ITUserBuilding
objectClass: attributeSchema

dn:
changetype: modify
add: schemaUpdateNow
schemaUpdateNow: 1
-

dn: cn=myCorp-ITUser,cn=schema,cn=configuration,dc=X
changetype: add
objectclass: classSchema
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

导入这个示例前，需要将占位符 DN 替换为实际的架构命名上下文（Schema Naming Context，Schema NC）的 DN。可以使用 `ldifde` 的 `-c` 开关和宏扩展功能完成替换：

~~~
C:\> ldifde -i -f schema-extension.ldf -c "cn=schema,cn=configuration,dc=x" "#schemaNamingContext"
~~~

前面已经提到，创建 `attributeSchema` 和 `classSchema` 对象时，必须提供所有必需属性，而且创建顺序也很重要。由于新类需要引用新属性，因此必须先创建属性。

此外，在通过 `lDAPDisplayName` 引用新属性之前，还需要刷新架构缓存。否则，系统可能无法根据名称查找到新属性。为此，需要对 RootDSE（空 DN）执行修改操作，并写入 `schemaUpdateNow` 属性。

> **注意**：如果在 `myCorp-ITUser` 类的 `mayContain` 属性中直接使用属性 OID `1.2.3.4.111.1`，而不是使用 `lDAPDisplayName` 值 `myCorp-ITUserBuilding`，就可以跳过创建属性后的架构缓存刷新。因为使用 OID 时，系统不需要通过名称查找属性。

使用 LDIF 实施架构扩展有两个主要优势。首先，LDIF 是人类可读且语法明确的格式，管理员可以审查实际将要执行的操作。如果使用管理员无法查看源代码的程序进行修改，就很难了解其具体变更。其次，LDIF 文件本身也可以作为架构扩展的文档。由于它只是文本文件，架构管理员可以将其归档，以便以后准确查看某个应用程序曾经实施过哪些修改。

#### 修改架构时系统执行的检查

创建新的类或属性时，Active Directory 会执行一系列检查，以确认架构数据有效。表 17-1 列出了创建属性时系统执行的检查，表 17-2 列出了创建类时执行的检查。

表 17-1. 创建新属性时需要关注的主要检查

| 属性 | 检查内容 |
| --- | --- |
| `lDAPDisplayName` | 必须在架构中唯一，并符合 LDAP Display Name 的命名规则。 |
| `attributeID` | 对应的属性 OID 必须唯一，不能与已有属性或类的 OID 冲突。 |
| `mAPIID` | 如果设置，必须符合 MAPI 属性标识的分配要求，不能与已有定义冲突。 |
| `schemaIDGUID` | 必须唯一，用于标识该架构属性。 |
| `attributeSyntax` 与 `oMSyntax` | 两者必须是协议定义中允许的有效组合；不能任意搭配。某些语法还要求设置 `oMObjectClass`。 |
| `rangeLower`、`rangeUpper` | 若同时设置，范围下限必须小于上限；范围值还必须与属性语法兼容。 |
| `linkID` | 用于定义链接属性。链接 ID 必须遵循偶数/奇数配对规则，反向链接必须对应有效的正向链接，且链接 ID 不能与已有链接冲突。 |
| `searchFlags` | 是多个位标志的组合，控制索引、ANR、机密属性等行为。设置某一标志前必须确认该属性语法和架构类别满足相应要求。 |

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
| `mustContain` | 引用一个或多个已存在的 `attributeSchema` 属性，定义该类实例必须包含的属性。 |
| `systemMustContain` | 由系统维护的必需属性列表，引用的是属性定义。 |
| `auxiliaryClass` | 引用已存在的辅助类（Auxiliary Class）定义；被引用类的 `objectClassCategory` 必须为 `3`。 |
| `systemAuxiliaryClass` | 由系统维护的辅助类列表；被引用类必须是辅助类。 |
| `possSuperiors` | 引用允许作为该类对象父容器的结构类或 88 类；被引用类的 `objectClassCategory` 必须为 `1`（Structural）或 `0`（88-class）。 |
| `systemPossSuperiors` | 由系统维护的允许父类列表；被引用类必须符合结构类或 88 类的要求。 |

这里有一个特别容易混淆的地方：`mayContain`、`mustContain` 描述的是**属性**，而 `auxiliaryClass`、`possSuperiors` 描述的是**类**。前者决定对象实例可以或必须具有哪些属性；后者决定类之间如何组合，以及哪些类的对象可以作为当前对象的父容器。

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

解除类定义中的引用后，还要迁移或清理现有对象上的属性值。完成这些工作，才能将属性标记为失效。

**使类失效前**

类仍被其他活动类引用时，也不能直接失效。需要检查：

- 是否仍被其他类的 `subClassOf` 引用；
- 是否仍被其他类的 `auxiliaryClass` 或 `systemAuxiliaryClass` 引用；
- 是否仍被其他类的 `possSuperiors` 或 `systemPossSuperiors` 引用；
- 目录中是否仍存在该类的对象实例；
- 应用程序是否仍依赖该类创建、查询或识别对象。

解除活动类之间的引用后，还要迁移或删除该类的现有对象实例，再执行失效操作。

**失效后的状态**

失效对象仍保留在 Schema NC 中，其 OID、LDAP Display Name 和架构对象 DN 也继续存在。目录服务不再允许使用失效类创建新实例，也不允许向对象写入失效属性；但管理员仍可以查询相关架构对象，并查找、迁移或删除遗留实例和属性值。

例如，将自定义属性 `contosoEmployeeCode` 标记为失效后，已有用户对象中的该属性值不会自动消失。管理员需要先查询保存该属性的对象，迁移或清理这些值。对于失效类，原有对象实例也仍留在目录中，需要按应用迁移方案处理。

因此，停用某个应用时，应先迁移数据并更新依赖该类或属性的应用程序，再检查目录中是否还存在相关引用和对象实例，最后执行失效操作。

**重新启用失效对象**

满足架构验证规则时，可以将 `isDefunct` 改回 `FALSE`，重新启用该定义。重新启用时，目录服务会重新检查架构对象定义及其依赖关系。重新启用只恢复定义的可用状态，不会自动恢复已经迁移或删除的数据，也不会修复应用程序配置。

架构对象失效或重新启用后，变更需要通过 Schema NC 复制传播，各 DC 还要更新自己的架构缓存。若要在某台 DC 上立即使用变更，应先确认该 DC 已收到 Schema NC 更新，再按前文介绍的方法刷新该 DC 的架构缓存。

**架构标识的后续处理**

失效对象仍保留原来的 OID、LDAP Display Name 和对象 DN，这些标识不会因失效而自动空出来。后续新增类或属性时，应为新定义分配新的 OID 和名称，并在架构记录中保留旧定义的信息。

在 AD Schema MMC 中，可以通过“视图”→“失效对象”显示已失效的类和属性，查看历史架构扩展及其迁移情况。

参考：[Microsoft Learn：Defunct Schema Objects](https://learn.microsoft.com/en-us/windows/win32/ad/defunct-schema-objects)、[MS-ADTS：Schema Object Constraints](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/)。

#### 缓解架构冲突

架构冲突通常发生在不同供应商或内部团队为类、属性分配了重复的标识符，或创建了重复的 LDAP Display Name。最严重的情况之一，是第三方扩展错误地使用了不属于自己的 OID 命名空间。导入时，目录服务会检查当前架构中的唯一性；但某些冲突只有在以后安装 Microsoft 架构更新或运行 `adprep` 时才会暴露。

**为什么 OID 冲突会影响后续升级？**

架构对象使用 OID 作为稳定标识。Microsoft 发布新版本 Windows Server 时，`adprep` 会向现有林导入该版本需要的架构定义。如果林中已有第三方对象占用了 Microsoft 后续版本要使用的 OID，升级过程就无法把新的定义作为独立架构对象加入林中。结果可能是架构准备失败，域控制器升级或新版本域控制器部署也就无法按计划继续。

因此，自定义架构扩展必须使用组织自己获得并管理的 OID 命名空间，并维护完整的 OID 分配记录。不能从网上随意复制一段 OID，也不能因为某个编号当前没有出现在自己的林中，就推断它属于组织。

**adprep 的 LDIF 签名**

从 Windows Server 2008 开始，Microsoft 对随 Windows Server 提供的架构更新文件增加了数字签名验证机制。架构更新使用配套的编录文件（Catalog File）验证文件来源和完整性。管理员不应直接编辑 Microsoft 提供的架构 LDIF 来删除冲突条目或绕过验证；这样会破坏签名验证，也会使林中的架构偏离 Microsoft 发布的标准定义。

`ldifde` 的 `----
summary: 《Active Directory》第4卷围绕目录安全与运维展开，涵盖权限和审核、动态访问控制、Schema 扩展、备份与恢复、目录维护，以及 Active Directory 版本和功能级别升级。
---

## 第 16 章 Active Directory 安全：权限与审核

在 Active Directory 中配置权限，与为文件系统对象设置权限有相似之处。普通用户能够读取其他用户的电话号码，通常不是什么问题；但目录中也可能保存敏感信息，因此必须限制对这些信息的访问。除了读取权限，还需要考虑创建、修改和删除等操作。管理员尤其需要防止权限配置不当，导致心怀不满或权限过高的员工删除某个组织单位中的大量用户对象。

Active Directory 权限管理并不一定复杂。只要遵循有关继承和复杂度的基本原则，就可以设计出易于维护的权限方案。Microsoft 提供的图形用户界面（GUI）适合执行简单任务，但处理复杂权限时可能显得繁琐。Active Directory 服务接口（Active Directory Service Interfaces，ADSI）也支持权限管理，因此可以编写脚本来检查问题并调整访问权限。此外，Windows PowerShell 和 `DSACLS` 实用工具也允许管理员通过命令行管理权限。

不过，权限只是安全管理的一部分。如果允许某个用户修改特定 OU 分支中所有用户的详细信息，还可以配置审核条目，监视该分支内对象和属性的创建、删除及修改。实际上，审核机制可以监视 Active Directory 中的各种更改。系统会将审核事件写入日志，管理员可以定期检查这些记录，也可以使用脚本或第三方工具，在发生异常更改时及时收到警报。

动态访问控制（Dynamic Access Control，DAC）是 Windows Server 引入的重要功能，Active Directory 为其提供了必要支持。要让林支持基于声明的资源授权、复合身份和中央访问策略等功能，Active Directory 管理员需要与 IT 组织中的其他团队以及业务部门密切协作。

### 16.1 权限基础

图 16-1 展示了 AD 对象的基本安全结构。每个目录对象通过 `nTSecurityDescriptor` 属性关联一个安全描述符（Security Descriptor，SD）。安全描述符包含所有者 SID、主要组 SID、控制标志，以及自主访问控制列表（DACL）和系统访问控制列表（SACL）等信息。控制标志可以表示 ACL 是否存在、是否受到继承保护等状态。

![Active Directory security architecture](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663503.webp)

图 16-1. Active Directory 安全架构

DACL（Discretionary Access Control List）描述对目录对象及其相关操作的允许和拒绝规则。SACL（System Access Control List）可包含用于记录成功或失败访问的审核 ACE；实际是否产生审核事件还取决于审核策略。两类 ACL 都由 ACE（Access Control Entry，访问控制项）组成，但各自支持的 ACE 类型及用途并不相同。

在域 Kerberos 登录中，经验证的 PAC 提供用户和组等授权数据，但 PAC 本身不是访问令牌。Windows 会根据 PAC、账户信息和本机安全策略建立可用于访问检查的安全上下文；目录对象的访问检查再结合该安全上下文、请求的访问掩码，以及对象 DACL 中适用的 ACE 进行判断。PAC 的结构、签名与跨域处理参见《Active Directory》第 2 卷第 10 章。

这里需要区分两层知识：本章关注的是 **AD DS 如何解释目录对象上的权限**，例如 `Read Property`、`Write Property`、`Create Child`、对象特定 GUID、验证写入和扩展权限；Windows 如何构造主令牌或模拟令牌、如何处理令牌中的 SID 属性，以及 SRM 如何执行通用访问检查，则属于 Windows 内部安全机制。后者参见《Windows Security Internals》第 2 卷第 4—7 章和第 3 卷第 12、14 章。本章只在解释 AD 权限生效所必需的地方引用这些概念，不重复展开底层实现。

AD 支持对象特定 ACE（Object-specific ACE），因此可以将权限或审核条件限定到特定属性、属性集、子对象类型或者特定目录操作。本节先介绍 DACL 中常见的权限 ACE，后文再讨论审核机制。


#### 权限访问控制项（ACE）

每个权限访问控制项（Access Control Entry，ACE）由以下几个部分组成：

- **受托主体（Trustee）**

ACE 中的受托主体（Trustee）使用 SID 表示，可以是用户、组或其他适用的安全主体，例如 *COHOVINES\Domain Admins* 对应的 SID。访问检查依据安全上下文中的 SID 进行匹配，而不是直接比较账户显示名称。

- **ACE 类型（ACE Type）**

  指定该 ACE 是授予访问权限，还是拒绝访问权限。

- **对象类型（Object Type）**

`ObjectType` 是对象特定 ACE 中的可选 GUID 字段。其含义由 Access Mask 中的权限位决定：对于 Read Property 或 Write Property，可以指向属性或属性集；对于 Create Child 或 Delete Child，可以指向子对象类；对于 SELF 或 Control Access，可以分别指向验证写入或扩展权限。属性与对象类通常通过 `schemaIDGUID` 标识，属性集、验证写入和扩展权限则使用相应的 `rightsGuid`。Delete Child 与直接删除对象自身的 Delete 权限不能混为一谈。

- **继承对象类型（Inherited Object Type）**

`InheritedObjectType` 是另一个可选 GUID 字段，用于限制哪些对象类能够继承相应的 ACE。它通常引用目标类的 `schemaIDGUID`，例如 `user` 类。是否实际发生继承还取决于 ACE 的继承标志和目标对象是否禁止继承。该字段不是用于限定当前 ACE 所授予的属性权限的 `ObjectType`。

- **访问掩码（Access Mask）**

访问掩码（Access Mask）由一组权限位组成，指定允许或拒绝的操作，例如读取属性、写入属性、列出子对象、创建或删除子对象，以及控制访问。对象特定 ACE 的 GUID 必须结合相应的权限位解释，不能仅根据 GUID 名称判断它授予的权限。

- **标志（Flags）**

ACE 头部中的 `AceFlags` 用于描述继承、仅继承、已继承等行为；对象特定 ACE 自身还包含 `Flags` 字段，用于表示 `ObjectType` 和 `InheritedObjectType` GUID 是否存在。这两组标志承担不同职责。

![对象特定 ACE：两个 GUID 的区别](./image/diagrams/ad-object-ace-fields.svg)

*补充示意图：以向指定用户类对象委派属性权限为例，ObjectType 说明权限针对什么，InheritedObjectType 限定继承目标类型；还必须满足继承标志。*

表 16-1. ACE 属性的内容

| 字段 | 含义 |
| --- | --- |
| `Trustee` | 受托主体，以 SID 标识获得或被拒绝访问权限的用户、组或其他安全主体。 |
| `AccessMask` | 指定本条 ACE 控制的访问权位，例如读取属性（RP）、写入属性（WP）或验证写入（VW）。 |
| `AceType` | 指定 ACE 的类型，例如允许或拒绝；对象 ACE 还会携带对象特定字段。不能把所有 ACE 都概括为允许 ACE。 |
| `AceFlags` | ACE 头部标志，描述继承行为，例如是否可继承、是否仅用于继承、是否已从父对象继承。 |
| `Flags` | 对象 ACE 内部的字段标志，说明 `ObjectType` 和 `InheritedObjectType` GUID 字段是否存在。它不是继承标志。 |
| `ObjectType` | 可选 GUID。它的解释取决于 `AccessMask`：例如 RP/WP 对应属性或属性集，VW 对应验证写入，CR 对应扩展权限，Create Child/Delete Child 对应子对象类。 |
| `InheritedObjectType` | 可选 GUID，用于限定该 ACE 可以传播给哪一类子对象，例如 `user` 类。它不决定当前 ACE 正在授予哪个属性的权限。 |

例如，要让某个管理组只修改用户对象的 `telephoneNumber`，ACE 可以使用 WP（Write Property）访问权，并在 `ObjectType` 中指定该属性的 `schemaIDGUID`；如果该 ACE 放在 OU 上并要向下继承，还需要配置合适的继承标志，并可用 `InheritedObjectType` 将继承范围限制为 `user` 类。四项条件分别回答“谁可以做”“可以做什么”“针对哪项属性”以及“哪些子对象会继承”。缺少其中任一项，都可能使权限范围与管理员预期不同。

目录权限通常由 DACL 中的 ACE 与调用主体的安全上下文共同决定。访问检查按适用的 ACE、访问掩码和对象类型处理请求；请求中的权限位若未被授予，相关操作就不能通过该项访问检查。显式拒绝 ACE 可以排除本来可能由允许规则授予的权限，但最终结果仍取决于 DACL 实际顺序、请求掩码、对象类型和其他适用的安全规则。

这种权限模型允许不同用户或组对同一个对象拥有不同且非常细粒度的权限。例如，可以允许所有用户读取电话号码和电子邮件地址，但只允许特定管理组修改用户对象的电话号码。

#### 属性集、验证写入与扩展权限

AD 通过属性集（Property Set）、验证写入（Validated Write）与扩展权限（Extended Right）支持更加细粒度的目录访问控制。三者虽然都可通过对象特定 ACE 引用，却代表不同类型的操作。

这些权限定义以 `controlAccessRight` 对象保存在配置命名上下文的 `CN=Extended-Rights` 容器中。ACE 可以通过相应的 `rightsGuid` 引用这些定义，同时通过访问掩码表达实际请求的操作类型。

> **如何区分这三类定义？** 属性集、验证写入和扩展权限都可以通过 `controlAccessRight` 对象在配置命名上下文的 `CN=Extended-Rights` 容器中表示。管理员工具会读取该对象的 `validAccesses`、`rightsGuid`、`displayName` 和 `appliesTo` 等属性，以显示权限名称并帮助配置 ACE。这里的目录对象主要承担权限定义和管理工具识别的作用；真正执行访问检查时，AD DS 依据 ACE 中的访问掩码、GUID 和自身支持的操作语义作出判断。

常见的 `validAccesses` 值如下：

| 类型 | 十进制 | 十六进制 | 对应访问权 |
| --- | ---: | ---: | --- |
| 属性集（Property Set） | `48` | `0x30` | `Read Property`（`0x10`）与 `Write Property`（`0x20`）的组合 |
| 验证写入（Validated Write） | `8` | `0x08` | `SELF / RIGHT_DS_WRITE_PROPERTY_EXTENDED` |
| 扩展权限（Extended Right） | `256` | `0x100` | `Control Access` |

例如，`0x30` 并不是一个新的独立访问权，而是两个位的组合：`0x10 + 0x20`。属性集因此可以让一条对象 ACE 同时控制某一组属性的读取和写入；管理员仍可根据需要分别授予读取或写入。检查 `validAccesses` 时，应把数值当作位掩码理解，而不是把 48、8、256 当作权限名称。

属性集将多个目录属性组织在一个权限集合中。属性架构对象的 `attributeSecurityGUID` 指向属性集的 `rightsGuid`；对象 ACE 的 `ObjectType` 也可以引用该属性集 GUID。访问检查由此知道这条 RP/WP ACE 针对的是哪一组属性，而不是整个对象的全部属性。要判断一个属性属于哪个属性集，应查看其 `attributeSchema` 对象上的 `attributeSecurityGUID`，再与配置分区中相应 `controlAccessRight` 对象的 `rightsGuid` 对照。

默认林中包含多个预定义属性集，例如个人信息（Personal Information）、公共信息（Public Information）、Web 信息（Web Information）和账户限制（Account Restrictions）。管理员也可以为自定义目录属性设计属性集。创建属性集时，需要创建相应的 `controlAccessRight` 定义，并将相关自定义属性的 `attributeSecurityGUID` 设置为该属性集的 GUID。属性集的成员关系由架构属性关联，而不是通过把属性对象加入某个普通 AD 组来建立。

一个属性的 `attributeSecurityGUID` 是单值属性，因此一个属性在同一时刻只能关联一个属性集。修改现有内置属性的归属可能影响依赖原权限模型的系统组件和应用程序。对于自定义架构，通常更稳妥的做法是提前规划属性集；除非充分评估兼容性，不要随意移动已有系统属性。

**验证写入（Validated Write）**

验证写入允许主体在满足 AD DS 定义的额外语义检查后执行特定更新。它与普通的 Write Property 不同：普通写入主要检查调用者是否具有写属性权限以及值是否符合架构约束；验证写入还会执行与该操作相关的额外规则。例如，允许计算机账户更新自己的 DNS 主机名或 SPN，并不意味着它可以任意把这些属性改成指向其他计算机或不符合该计算机身份的值。

验证写入在 ACE 中使用 `SELF`（`RIGHT_DS_WRITE_PROPERTY_EXTENDED`，`0x08`）访问权，并可在 `ObjectType` 中放置具体验证写入的 GUID。AD DS 根据预定义的验证规则检查请求值。常见的验证写入包括：

- **Validated-DNS-Host-Name**：允许计算机对象在满足计算机名称与域名一致性规则时更新 DNS 主机名。
- **Validated-SPN**：允许计算机对象在满足其 DNS 主机名等一致性规则时更新 SPN。
- **Self-Membership**：允许主体将自身添加到某个组，或从该组中移除自身；它不允许主体替其他账户修改组成员关系。

验证写入的规则由 AD DS 实现，并非管理员创建一个新的 `controlAccessRight` 对象就能扩展。Microsoft 明确指出，应用程序开发者不能通过自行添加定义对象来创建新的内置验证写入语义。自定义目录应用若需要额外的值验证，应由应用服务实现并执行相应的授权和验证逻辑，不能误以为增加一个 GUID 就会让 AD DS 自动验证数据。

**扩展权限（Extended Right）**

扩展权限用于控制标准目录访问权无法完整表达的特殊操作。它通常使用 `Control Access`（`CR`，`0x100`）访问权，并在对象 ACE 的 `ObjectType` 中指定扩展权限的 `rightsGuid`。例如，Change Password 和 Reset Password 是不同的扩展权限，分别对应用户自行更改密码与其他主体重置用户密码的操作语义。拥有其中一种权限，不应被解释为自动拥有另一种权限。

扩展权限定义对象本身并不会凭空创建新的目录服务功能。对于 AD DS 已经实现并检查的操作，权限定义用于标识相应操作并供管理工具配置；如果应用程序定义自有扩展权限，则应用程序必须在执行操作时主动检查该权限。仅在 `CN=Extended-Rights` 中添加一个对象，不会让 AD DS 自动产生新的服务端操作或验证逻辑。

参考：[Microsoft Learn：Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights)、[MS-ADTS：Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584)、[MS-ADTS：Validated Writes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/20504d60-43ec-458f-bc7a-754eb64446df)、[Microsoft Learn：Creating a Control Access Right](https://learn.microsoft.com/en-us/windows/win32/ad/creating-a-control-access-right)。

#### 继承权限与显式权限

在 AD 中为 OU 配置权限时，管理员经常会遇到一个问题：为什么在父 OU 上授予的权限，有些会出现在子 OU、用户或计算机对象上，有些却没有？关键在于区分**显式 ACE**与**继承 ACE**，并理解 ACE 的继承标志。

- **显式 ACE（Explicit ACE）**：直接配置在当前对象安全描述符中的 ACE。它可能来自管理员手动设置，也可能来自对象创建时应用的类默认安全描述符。
- **继承 ACE（Inherited ACE）**：从父容器传播到当前对象的 ACE。它会出现在子对象自己的 DACL 中，并带有继承来源信息；它不是访问检查时临时回到父 OU 查询的一条规则。

因此，查看某个用户对象的权限时，不能只看它所在 OU 的权限列表。真正参与该对象访问检查的是该对象当前的安全描述符，以及其中适用的显式和继承 ACE。

**继承标志决定 ACE 如何向下传播**

Windows ACE 头部的 `AceFlags` 包含多个继承控制位。理解 AD 委派最常见的是以下几种：

| AD DS 继承标志 | 数值 | 含义 |
| --- | ---: | --- |
| `ADS_ACEFLAG_INHERIT_ACE` | `0x02` | 允许 ACE 沿目录树向子对象传播。 |
| `ADS_ACEFLAG_NO_PROPAGATE_INHERIT_ACE` | `0x04` | 只传播到下一层；继承后的 ACE 不再继续向更深层传播。 |
| `ADS_ACEFLAG_INHERIT_ONLY_ACE` | `0x08` | ACE 不作用于当前对象，只在符合条件的后代对象上生效。 |
| `ADS_ACEFLAG_INHERITED_ACE` | `0x10` | 标记 ACE 是继承而来；该标志由系统在传播时设置。 |

注意：这里列出的是 Active Directory 使用的 `ADS_ACEFLAG_ENUM`。不要把文件系统 ACL 中常见的 `OBJECT_INHERIT_ACE`（OI）和 `CONTAINER_INHERIT_ACE`（CI）直接套用为 AD DS 管理界面中的两种独立继承范围。AD DS 的目录对象继承使用其目录服务 ACE 规则，并结合 `InheritedObjectType` 判断哪些对象类可以继承该 ACE。

![AD OU 权限继承范围示意图](./image/diagrams/ad-ace-inheritance-scope.svg)

*补充示意图：父 OU 上的 ACE 根据继承标志和目标对象类型传播。子对象若启用了继承保护，则不会继续接收父级继承 ACE；最终权限应以对象自身实际 DACL 为准。*

**InheritedObjectType 与继承标志不是一回事**

前面介绍的 `InheritedObjectType` 只回答“哪些对象类可以继承这条 ACE”，并不负责启动继承，也不决定 ACE 是否作用于当前对象。是否传播以及是否只作用于后代对象，由 AD DS 使用的 `ADS_ACEFLAG_ENUM` 中的继承标志控制。不要把文件系统 ACL 常用的 `CI`、`OI` 缩写直接当作 AD DS 的目录服务继承标志。换句话说：

- `ObjectType`：权限针对什么属性、属性集、子对象类或扩展权限。
- `InheritedObjectType`：哪些对象类可以继承这条 ACE。
- `AceFlags`：这条 ACE 如何应用于当前对象，以及如何向后代传播。

这三个字段回答不同问题，不能互相替代。

**阻止继承会发生什么？**

对象可以设置继承保护（在 Windows 安全描述符控制标志中体现为 DACL 继承受保护状态）。启用后，该对象不再接收来自父容器的新继承 ACE。管理工具通常会询问如何处理已经继承到对象上的 ACE：可以将现有继承 ACE 转换为显式 ACE 并保留，也可以移除这些继承 ACE。两种选择会产生不同结果，不能把“阻止继承”简单理解为“清空所有权限”。

此外，子对象上的继承保护会影响从父级向该对象继续传播的规则，但不会自动删除对象上原有的显式 ACE，也不会自动撤销通过组成员身份获得的其他权限。因此，阻止继承不等于隔离对象，也不等于拒绝所有上级管理员访问。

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

这只是说明 AD 委派设计的逻辑。实际环境中还应确认属性 GUID、对象类、ACE 标志和现有 ACL，避免把权限授予整个 OU 或不相关的对象类型。




关于 ACE 继承规则、目录服务继承标志、对象类限定和继承保护，参见 [Microsoft Learn：Inheritance and Delegation of Administration](https://learn.microsoft.com/en-us/windows/win32/ad/inheritance-and-delegation-of-administration)、[Access Control Inheritance](https://learn.microsoft.com/en-us/windows/win32/ad/access-control-inheritance)、[ADS_ACEFLAG_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_aceflag_enum)、[Setting Rights to Specific Types of Objects](https://learn.microsoft.com/en-us/windows/win32/ad/setting-rights-to-specific-types-of-objects) 和 [Protecting Objects from the Effects of Inherited Rights](https://learn.microsoft.com/en-us/windows/win32/ad/protecting-objects-from-the-effects-of-inherited-rights)。

#### 默认安全描述符

AD DS 创建目录对象时，需要为对象建立安全描述符。对象类的默认安全描述符保存在架构分区中对应 `classSchema` 对象的 `defaultSecurityDescriptor` 属性内，内容采用 SDDL（Security Descriptor Definition Language，安全描述符定义语言）表示。它是**对象类的创建默认值**，不是每个用户对象实例都单独保存的一份架构属性。

创建对象时，AD DS 会依据对象类默认安全描述符建立对象的初始安全描述符，并结合父容器上适用的继承 ACE 形成对象最终的安全描述符。实际结果还可能受到创建请求提供的安全描述符、父对象的继承状态以及目录服务处理规则影响。因此，不能仅凭 `defaultSecurityDescriptor` 的内容，就断言新建对象最终 DACL 中的所有 ACE。

理解默认权限时，至少要区分三个来源：

1. **对象类默认安全描述符**：定义该类对象创建时的默认安全权限，例如用户类、计算机类和组类可以有不同的默认值。
2. **父容器继承的 ACE**：例如域根或 OU 上配置并适用于新对象的权限，会根据继承标志和对象类限定传播到新对象。
3. **组织或应用程序自定义的权限**：管理员、安装程序或目录应用可能在对象或其父容器上增加、修改或保护 ACL。

这也解释了为什么同一域中两个用户对象的 DACL 可能并不完全相同：它们可能位于不同 OU，父容器的继承权限不同；其中一个对象也可能曾被管理员单独修改，或启用了继承保护。

**如何理解用户对象的默认权限**

原书表格列举了默认域环境中常见的用户对象权限主体，例如 Domain Admins、Account Operators、SYSTEM、Authenticated Users、Self，以及证书发布者等。阅读这类表格时，应把它视为特定默认环境下的示例，而不是适用于所有林、所有 Windows Server 版本和所有用户对象的固定 ACL 清单。尤其要注意：

- **Self** 是一种特殊安全主体标识，表示对象自身对应的安全主体；它不是一个普通用户组。Self ACE 的实际用途取决于 ACE 类型、访问掩码和对象特定 GUID。
- **Authenticated Users** 的读取权限通常来自多个属性或属性集相关 ACE，不能把它理解为“读取用户对象的所有属性”。
- **Account Operators、Domain Admins 和 SYSTEM** 的权限来源可能同时涉及类默认权限、容器继承和受保护对象机制，不能只看显示名称就推断某条 ACE 的来源。
- **RAS and IAS Servers、Cert Publishers、Windows Authorization Access Group、Terminal Server License Servers** 等主体只在相应功能或默认权限设计中有特定用途；组织可能调整这些 ACE，也可能因系统版本和应用安装而出现差异。

因此，表 16-2 的价值在于帮助读者认识常见受托主体和权限类别，而不是让管理员照抄一份“标准 DACL”。在真实环境中，应检查目标对象的实际安全描述符，并结合 ACE 的继承来源、访问掩码、ObjectType 和 InheritedObjectType 判断权限。

> **排查提示**：如果需要确认某个新建用户对象为什么具有某项权限，先查看该对象 DACL 中对应 ACE 的 `Inherited` 标志和继承来源；若 ACE 是显式条目，再检查用户类的 `defaultSecurityDescriptor`、创建流程是否提供了安全描述符，以及后续是否有管理工具或应用程序修改过 ACL。不要仅根据 ADUC 的“读取”“写入”这类汇总权限名称作结论。



#### 权限锁定( Permission Lockdown )

默认 AD DS 权限通常允许经过身份验证的用户读取许多常规目录信息，例如部分用户联系信息、组织信息和公开属性。这有利于地址簿、人员查找、身份验证和业务应用程序运行，但并不意味着所有属性都应向所有已认证用户开放。对于员工编号、个人身份信息、应用程序密钥或组织自定义的敏感字段，管理员需要确认默认 DACL 是否提供了合适的保护。

历史上，`Pre-Windows 2000 Compatible Access` 组用于兼容旧式应用和匿名/早期目录查询需求。其成员身份与目录读取范围有关，但具体可读内容仍由对象 DACL、属性集权限、目录服务策略和系统版本共同决定。不要把“加入该组”简单概括为可以读取所有用户和组的所有属性；应检查该组在目标对象和属性上的实际 ACE。

**为什么不能直接删除 Authenticated Users 的读取权限？**

目录读取权限不仅供管理员使用，也可能被域内工作站、服务和业务应用依赖。例如，客户端可能需要查询用户、组、计算机、组成员关系、服务连接信息或其他目录属性。应用程序也可能通过 LDAP 搜索定位对象，再读取所需属性。如果直接从域根或多个 OU 移除宽泛的读取 ACE，影响范围可能远超原本想保护的一个字段，表现为地址簿缺少信息、应用查询失败、身份验证流程异常，或管理工具无法读取预期属性。

Exchange 等目录集成应用可能依赖特定属性集和目录对象权限。修改默认 ACL、属性集成员关系或架构默认安全描述符之前，必须先识别依赖这些属性的服务和应用，并评估它们的查询身份及所需权限。不要仅凭某个用户在 ADUC 中能否看到属性，就推断所有 LDAP 客户端都具有相同的访问结果。

**先识别权限来源，再决定如何收紧**

限制某个属性的读取权限前，应先确认读取权来自哪里：

- **继承 ACE**：权限来自域根或上级 OU。可以在适当的范围内调整继承规则，但要注意拒绝 ACE 可能影响该分支内所有适用主体。
- **显式 ACE**：权限直接配置在对象或对象类默认安全描述符中。需要确定它是单个对象上的例外，还是创建对象时持续应用的默认权限。
- **属性集 ACE**：读取权限可能通过 Property Set 一次授予多个属性。若只想保护其中一个属性，修改整个属性集可能同时影响其他属性。
- **组成员身份**：用户可能通过多个嵌套组获得权限。移除一条 ACE 并不意味着用户不再通过其他组获得相同访问权。

如果权限来自继承，调整父容器上的 ACE 可能影响整个子树；如果权限来自对象类默认安全描述符，则只修改现有对象并不能保证以后创建的新对象继续保持相同设置。对现有对象逐个修复 ACL 又会产生持续维护负担：新建对象、对象移动、ACL 重置或应用安装都可能使权限再次变化。

> **重要原则**：不要把“隐藏属性”当成完整的数据保护方案。目录权限控制的是谁能通过 AD DS 读取属性；它不能替代应用层授权、数据加密、审计、备份保护或对目录复制与特权账户的安全管理。

> **关于特权管理员**：Domain Admins 等高权限组拥有管理域控制器和目录对象的能力。具备相应权限的管理员可能通过取得对象所有权、修改安全描述符或使用其他管理路径恢复访问。普通 DACL 不能作为对抗林级或域级特权管理员的最终安全边界。因此，保护敏感目录属性时，还应限制高权限账户数量、采用分层管理、保护域控制器，并审计对敏感属性和 ACL 的变更。不要把“域管理员人数不超过某个固定数字”当成适用于所有组织的技术标准；应根据组织规模和职责分离设计最小权限管理模型。

如果访问权限通过属性集授予，直接修改属性集成员关系可能连带影响其他属性。若通过对象类默认安全描述符授予，则修改架构默认值会影响后续创建的对象，但已有对象通常还需要单独评估和修复。若权限来自对象实例上的显式 ACE，则必须检查并处理已有对象，同时建立流程防止权限在新建、移动或 ACL 重置时重新出现。

可选的专用机制是将属性标记为机密属性（Confidential Attribute），由 AD DS 在读取检查中额外要求 Control Access 权限。它通常比在每个对象上逐条添加拒绝 ACE 更适合保护特定属性，但也有架构限制、客户端兼容性和目录应用依赖等问题。下一节将介绍其工作机制及适用边界。

#### 机密性位（Confidential Attribute）

当某个目录属性包含员工编号、个人身份信息或应用程序敏感数据时，仅依赖普通的 `Read Property` 权限可能不够。AD DS 提供了机密属性机制（Confidential Attribute），允许管理员在属性架构定义中设置 `searchFlags` 的机密性标志，使读取该属性时增加一项额外的访问检查。

**机密性标志位于属性的架构定义中**

机密性不是在每个用户对象上单独勾选的选项，而是属性架构对象上的设置。管理员修改的是 Schema 分区中相应 `attributeSchema` 对象的 `searchFlags` 属性：

- 标志名称：`fCONFIDENTIAL`
- 位值：`0x00000080`（十进制 128）
- 作用：将该属性标记为机密属性，使读取时执行额外的 Control Access 检查。

`searchFlags` 是位字段，可能同时包含索引、删除保留、复制提示等其他标志。设置机密位时，必须先读取当前值，再按位 OR 加上 `0x80`；不要直接把整个 `searchFlags` 覆盖为 128，否则可能意外清除该属性已有的其他标志。该标志对基础架构架构属性（`systemFlags` 包含 `FLAG_SCHEMA_BASE_OBJECT`，即 `0x10`）不生效，因此并非所有内置属性都能标记为机密。参见 [Microsoft Learn：Search-Flags attribute](https://learn.microsoft.com/en-us/windows/win32/adschema/a-searchflags) 和 [MS-ADTS：Search Flags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7c1cdf82-1ecc-4834-827e-d26ff95fb207)。

**读取机密属性需要同时满足两项权限**

机密属性机制不是简单地把 `Read Property` 改成 `Control Access`，而是在普通读取检查之外增加一项检查。主体需要：

1. 对该属性或包含该属性的属性集拥有 `Read Property` 权限。
2. 对该机密属性或其属性集拥有 `Control Access` 权限。

两项检查都通过，目录服务才会返回属性值。拥有对象的普通读取权限，不代表自动拥有机密属性读取权；反过来，只有 Control Access 而没有 Read Property，也不能读取该属性。Full Control 通常同时包含这两类权限，因此默认高权限主体往往仍能读取机密属性。

**Control Access 应尽量限定到具体属性**

如果把通用的 `All Extended Rights` 授予某个用户或组，可能会赋予其远超单个机密属性所需的控制访问权限。更精确的方式是使用对象特定 ACE，将 Control Access 限定到目标属性或属性集的 GUID。这样授予的权限只适用于指定属性范围，而不是目录对象上的所有扩展权限。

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

如果尝试删除受意外删除保护的对象，将收到与 图 16-4 中类似的错误。要删除该对象，必须返回属性，并取消选中“防止对象被意外删除”(在 ADAC 中为“防止意外删除”)复选框。




![Error message when trying to delete a protected object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663506.webp)


图 16-4. 尝试删除受保护对象时的错误消息

图 16-5 显示了为保护 People OU 而添加到其 ACL 的 ACE。请注意，Everyone 这一众所周知的安全主体已被拒绝删除该对象或子树的权限。




![ACE created by protecting the People OU](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663507.webp)


图 16-5. 保护 People OU 时创建的 ACE

### 16.2 使用 GUI 检查权限

在 Active Directory 用户和计算机（ADUC）中，可以通过对象属性查看和管理目录对象的权限。右键单击目标用户、组、计算机或 OU，选择“属性”，再打开“安全”选项卡，即可查看与该对象关联的访问控制信息。

> **注意**：如果没有看到“安全”选项卡，请先在 ADUC 中选择“查看”→“高级功能”，然后重新打开目标对象的属性窗口。

图 16-6 展示了对象的基本安全属性页。上方列表列出当前对象 DACL 中涉及的用户和组；选中某个主体后，下方区域显示该主体对应的常规权限，以及每项权限是允许还是拒绝。这里展示的是便于管理员快速配置的权限摘要，而不是完整的 ACE 列表。

例如，界面中的“读取”并不一定对应一条单独的 ACE。它可能由多项底层权限组合而成，例如读取属性（Read Property）和列出对象（List Contents）。同样，“写入”或“完全控制”也可能对应多种访问权位。要判断某个主体究竟能对对象执行什么操作，不能只看常规权限名称，还需要查看高级安全设置中的具体 ACE。






![Security properties of an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663508.webp)


图 16-6. 对象的安全属性

图 16-7 展示了“高级安全设置”窗口。与基本安全选项卡相比，这里能够看到更完整的 ACE 信息，也更适合排查复杂权限。列表中的“主体”标识受托用户或组；“类型”表示允许或拒绝；“访问”说明授予或拒绝的权限；“继承自”显示 ACE 的来源；“应用于”则说明该 ACE 的作用范围，例如仅当前对象、当前对象及其后代，或特定属性（如用户对象的 `telephoneNumber`）。

需要特别关注“继承自”和“应用于”两列。某条 ACE 即使显示在用户对象上，也不一定是直接配置在该用户对象上的；它可能来自父 OU 或更高层容器。反过来，父 OU 上存在某条 ACE，也不代表它一定会传播到所有后代对象。应结合继承标志、对象类范围和继承保护状态判断其实际效果。




![Advanced security Settings for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663509.webp)


图 16-7. 对象的高级安全设置

> **注意**：权限对话框包含大量信息，且通常尺寸过小，难以舒适地查看其中的内容。这使得查看权限变得颇为费力，因为你不得不频繁调整各列宽度或在对话框中来回滚动。遗憾的是，我们无法修改这些对话框以更好地展示其包含的信息。

若要查看或修改某个主体的具体权限，可以在高级安全设置窗口中选择现有主体并单击“编辑”，也可以单击“添加”后指定新的用户或组。随后会打开“权限项”（Permission Entry）窗口，如图 16-8 所示。在这里可以设置允许或拒绝的具体访问权，并选择这些权限应用于当前对象还是适用的后代对象。

![Permission Entry for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663510.webp)

图16-8. 对象的权限项

> **注意**：在你完全清楚自己在权限方面要做什么之前，我们建议你先用一个测试林来试验权限设置。最不希望发生的事情，就是因为对某个内置组或用户犯了一个简单的错误，结果把自己挡在目录树之外。如果你创建两个测试用户和三个测试组，让每个用户分别属于一个独立的组，再把这两个用户都加入第三个组，就搭建起了一个测试系统的基础。

权限项窗口标题会显示正在配置的对象，窗口顶部则显示当前受托主体。下方的权限列表会根据“应用于”选项而变化：如果选择“仅此对象”，界面显示适用于当前对象的权限；如果选择某类子对象或特定属性，则会显示与该范围相关的访问权。图 16-9 展示了“应用于”列表中可选范围较多的情况。

配置时，应先确认受托主体、允许或拒绝类型、具体访问权以及“应用于”的范围，再保存更改。尤其要避免只选择了正确的权限，却把作用范围设得过宽。例如，原本只想允许修改用户对象的某个属性，却误将权限应用到 OU 本身及所有子对象，可能造成不必要的管理权限扩张。




![Permission Entry window showing the large number of targets to which permissions can be applied](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663511.webp)


图 16-9. “权限条目”窗口显示了可以应用权限的大量目标对象

#### 还原为默认权限

在图 16-7中，您可能已经注意到屏幕底部的“还原默认值( Restore defaults )”按钮。此按钮允许您将当前权限集还原为默认值，这些默认值由对象的 `objectClass` 的架构( Schema )定义。如果对未修改过权限的对象点击“还原默认值”，您可能会注意到列表仍然会发生变化。如果您仔细观察，会发现被移除的是继承权限( Inherited permissions )。这是因为继承权限并未定义为对象默认安全( Default security )的一部分。即使您随后点击“确定”以应用权限，只要未按下“禁用继承( Disable inheritance )”按钮，继承权限仍将适用。能够应用默认权限( Default permissions )是一项有用的功能，尤其对于试图确定默认安装( Default installation )后发生了哪些更改的管理员而言。

#### 查看用户或组的有效权限

有效访问( Effective Access )选项卡(在某些 Windows 版本中也称为有效权限( Effective Permissions ))可从对象的高级安全设置( Advanced Security Settings )界面访问(在 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC)中查看对象属性、选择“安全”选项卡并单击“高级”按钮即可打开)。通过此界面，你可以选择一个用户或组，并在考虑组成员身份和权限继承的情况下，确定其对对象的有效(或实际)访问权限。图 16-10显示了经过身份验证的用户( Authenticated Users )对 People 组织单位( Organizational Unit ,OU)对象的有效权限。如你所见，经过身份验证的用户拥有“列出内容”、“读取所有属性”和“读取权限”权限。除非已阻止继承，否则林中的所有对象都将继承这些权限。正如你可能想到的，这是一项重要功能，可大大简化权限问题的故障排除。不过，需要注意一些限制。

![Viewing the effective permissions for Authenticated Users on the People OU object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663512.webp)

图 16-10. 查看经过身份验证的用户( Authenticated Users )对 People OU 对象的有效权限

有效权限工具仅提供用户或组实际权限的近似值，并未考虑许多众所周知的安全主体( Well-Known Security Principal )，例如匿名登录( Anonymous Logon )和网络( Network )。另一个需要注意的潜在问题是，运行有效权限工具的用户必须有权读取目标用户或组的组成员身份。默认情况下，经过身份验证的用户组具有此权限。

#### 使用控制委派向导( Delegation of Control Wizard )

为了帮助委派 Active Directory 中对象的权限，Active Directory 用户和计算机( Active Directory Users and Computers )自带一个称为*控制委派向导*的*向导*。它旨在允许管理员将某些类型对象的管理委派给组织中的关键人员或组。通过右键单击树中的几乎任何容器( Container )，然后从弹出菜单中选择该向导即可启动它。默认情况下，该向导对 Builtin 和 LostAndFound 这两个容器不起作用。

该向导仅适用于需要明确向容器下的一个或多个对象类型应用常规允许权限( Allow Permissions )的情况。如果要指定拒绝权限( Deny Permissions )(它不支持此操作)、删除以前委派的控制、委派对单个对象的控制，或者对树的分支应用特殊权限，则它并不适用。该向导的最大优势在于，能够设置权限并同时将其应用于多个用户和组。我们使用该向导来设置这类权限，但频率远低于使用标准图形用户界面( Graphical User Interface ,GUI )，因为它的功能要有限得多。使用 Active Directory 服务接口( Active Directory Service Interfaces ,ADSI )编写脚本也提供了一种更适应管理员自身需求的解决方案。

该向导提供多个屏幕供你导航浏览。第一个是欢迎屏幕，说明该向导的作用。第二个是对象选取器( Object Picker )，用于选择要委派给哪些用户或组。第三个屏幕询问你希望为该容器中的哪项任务委派控制。图 16-11 显示了此窗口。




![Delegation of Control wizard—task selection](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663513.webp)


图 16-11. 控制委派向导——任务选择

默认选项是为特定任务委派控制，并且有多项可供选择。由于列表在图 16-11中滚出了屏幕，我们在此列出它们：

- 创建、删除和管理用户账户
- 重置用户密码,并强制用户在下次登录时更改密码
- 读取所有用户信息
- 修改组的成员身份
- 将计算机加入域
- 管理组策略链接
- 生成策略结果集( Resultant Set of Policy ,RSoP )(规划)
- 生成策略结果集(日志记录)
- 创建、删除和管理 inetOrgPerson 账户
- 重置 inetOrgPerson 密码,并强制用户在下次登录时更改密码
- 读取所有 inetOrgPerson 信息

如果选中"自定义"单选按钮并单击"下一步",将打开一个额外的页面,让你可以指定单个对象。图 16-12 展示了这一页面。




![Delegation of Control wizard—choosing objects to delegate](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663514.webp)


图 16-12. 控制委派向导( Delegation of Control Wizard )——选择要委派的对象

如果希望将某些权限委派给特定容器或分支中的计算机对象或用户对象,可以在这里完成。向导的下一个屏幕允许你指定要为所选用户/组分配哪些权限。图 16-13 展示了该屏幕。




![Delegation of Control wizard—access rights selection](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663515.webp)


图 16-13. 控制委派向导——访问权限选择

该窗口最初打开时,只有第一个复选框处于选中状态。随着你逐个选中其他复选框,可委派的具体权限列表会变得非常庞大,因为它囊括了所有可能委派的权限。最后,向导的最后一个屏幕会汇总前面的各项选择,用户可以返回、取消,或者完成并授予权限。

然而，就像对象的"安全"属性中列出的权限（参见图 16-6）会发生变化一样，访问权限框中列出的权限也会根据权限所应用到的对象而有所不同。要很好地演示这一点，可以打开任一用户的安全属性，滚动浏览显示的权限列表。接着，在任一容器上打开该向导，选择"创建自定义任务委派"（参见图 16-11 所示的界面），并仅选择用户对象（参见图 16-12）。随后，图 16-13 所示的界面应显示与图 16-6 中界面相同的权限列表。这合乎情理——单个用户可用的权限应当与所有用户可用的权限相同——不过，能亲眼看到这种对应关系，也算是件好事。

### 16.3 使用图形界面检查审计

查看对象的审核设置与查看 DACL 的方式相似，但两者管理的是不同的 ACL：权限配置位于 DACL，审核配置位于 SACL。若要查看某个目录对象的审核规则，在 ADUC 中打开对象属性，进入“安全”→“高级”→“审核”选项卡。若未显示“安全”选项卡，先在“查看”菜单中启用“高级功能”。

![Advanced Security Settings window showing auditing entries](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663516.webp)

图 16-14. 显示审计条目的高级安全设置窗口

列表显示对象 SACL 中配置的审核 ACE。选择某条审核 ACE 并单击“编辑”，可以查看它针对哪个用户或组、审核哪些操作，以及记录成功、失败还是两者。图 16-15 展示了针对对象属性配置成功和失败审核的示例。

![Auditing entry for an object’s properties](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663517.webp)

图 16-15. 对象属性的审计条目

**SACL 与高级审核策略如何共同产生事件**

目录服务审核由两项配置共同控制：

1. **高级审核策略启用审核类别**：域控制器上的“目录服务访问”或“目录服务更改”子类别决定系统是否记录对应类型的目录活动。
2. **对象 SACL 指定审核范围**：SACL 中的审核 ACE 指定要监控的用户或组、目标对象或属性，以及记录成功访问、失败访问或两者。

只有操作属于已启用的审核类别，并且目标对象 SACL 中存在匹配该主体、操作和结果的审核 ACE，域控制器才会写入对应的安全事件。例如，要记录某个管理组成功修改用户对象的 `telephoneNumber`，需要在域控制器 GPO 中启用“目录服务更改”的成功审核，并在目标用户对象或其父 OU 上配置针对该组及该属性的成功写入审核 ACE。完成修改后，执行写入的域控制器会在 Security 日志中生成相应的 5136 事件。

反过来，如果只配置 SACL 而没有启用对应审核子类别，系统不会按该 SACL 生成所需的目录审核事件；如果只启用审核策略而没有配置匹配的 SACL，也不会自动记录目录中所有对象和属性的活动。

还要区分监控目标：

- **读取或访问尝试**：启用“目录服务访问”，并在 SACL 中配置对应的读取或访问审核 ACE。相关事件通常为 4662。
- **对象或属性更改**：启用“目录服务更改”，并配置匹配的更改审核 ACE。常见事件包括 5136、5137、5138、5139 和 5141。

审核范围应围绕具体调查目标设置。例如，调查谁修改员工电话号码，就把 SACL 限定在用户对象的 `telephoneNumber` 属性及相关管理主体，而不是对整个域的所有读取和写入操作进行无差别审核。这样既能获得与调查问题直接相关的事件，也能控制安全日志的事件量。

参考：[Microsoft Learn：Audit Directory Service Access](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-directory-service-access)、[Microsoft Learn：Audit Directory Service Changes](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-directory-service-changes)、[Microsoft Learn：Configure the Audit Directory Service Access setting](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/configure-the-audit-directory-service-access-setting)。

### 16.4. 设计权限方案( Permissions Schemes )

基于对多种域结构设计的经验，我们总结出了一系列规则或指南，帮助您有效构建权限设计流程。其理念在于：遵循这些规则设计权限方案，您将更有可能以最少的工作量创建出具有全局适用性的设计。

#### 权限设计的五条黄金法则

这份规则清单并非详尽无遗；我们相信您能想到其他规则。但是，如果这些规则能激发您的创造力并帮助您更有效地进行设计，那么它们就达到了目的。

规则如下：

1. 尽可能将对象权限分配给包含用户的安全组( Security Groups )，而非单个用户。
2. 设计组权限时，应尽量减少重复。
3. 尽可能全局管理权限。
4. 允许继承：不要阻止树中某些部分继承权限。
5. 记录您对树所做的每一次异常更改，尤其是当您阻止了某些部分继承权限或为特定用户应用了特殊权限时。

让我们更详细地研究这些规则。

##### 规则 1：将权限授予组，而不是直接授予个人账户

目录权限应尽量授予安全组，再通过组成员关系决定哪些用户获得这些权限。这样，人员调岗或离职时，管理员只需调整组成员关系，不必逐个查找并修改分散在不同 OU、用户对象和属性上的 ACE。

例如，Helpdesk 团队需要重置普通用户密码。可以创建一个专门的安全组，将该组加入相应 OU 上的委派权限；Helpdesk 员工加入或离开团队时，只调整组成员关系。不要直接把 Reset Password 权限逐一授予每名员工账户。

即使某项职责目前只有一名员工，也可以先建立职责组。这样后续交接只涉及组成员变化，不会把某个员工账户变成权限配置的一部分。组应按职责和权限范围命名，避免使用人员姓名或临时项目名称作为权限组名称。

##### 规则 2：拆分基础权限，再组合角色

设计组时，需要避免两种相反的问题：

- **权限组合组过多**：为每一种权限组合都建立一个组，会产生大量重叠组。人员职责稍有变化，就需要创建新组、迁移成员或反复检查多个组。
- **所有权限塞进一个大组**：虽然组数量少，但成员一旦加入，就同时获得该组包含的全部权限，难以按最小权限原则管理。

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

是否采用单层组或角色组加权限组，取决于环境规模和变更频率。小型环境中，直接把用户加入权限组通常足够；当多个角色需要重复组合相同权限、人员变动频繁，或需要清楚区分业务职责与技术授权时，再采用分层组模型。无论采用哪种方式，都要检查组嵌套后的有效成员关系，避免用户通过其他组意外获得额外权限。

##### 规则 3：根据授权粒度选择权限编辑方式

ADUC 的“安全”选项卡提供常用权限摘要，适合管理较宽泛的对象级权限，例如读取对象、修改对象或创建特定类型的子对象。这些显示名称是便于管理员操作的权限集合，并不总是一条独立 ACE，也不代表对象的所有底层权限。

当授权要求涉及具体属性、特定子对象类或特殊目录操作时，应使用“高级安全设置”配置对象特定 ACE。例如：

- 允许 Helpdesk 重置用户密码：使用针对用户对象的 Reset Password 扩展权限。
- 允许服务台修改用户的 `telephoneNumber`：使用 Write Property，并将 `ObjectType` 限定为该属性 GUID。
- 允许某个组在 OU 中创建用户，但不能创建计算机：使用 Create Child，并将对象类型限定为 `user` 类。
- 允许计算机账户更新自己的 SPN：使用对应的 Validated Write，而不是授予对所有对象的普通 SPN 写入权限。

权限粒度越细，越需要核对访问掩码、对象 GUID、继承范围和受托主体。不能为了避免高级权限界面而用“完全控制”或“写入所有属性”替代精确授权。

需要批量审查或脚本化管理目录 ACL 时，可以使用 `dsacls` 等工具。命令行输出能够帮助管理员检查 ACE 和权限范围，也适合把变更纳入脚本和配置记录；但脚本并不会自动保证权限设计正确，实施前仍应明确目标对象、受托主体、访问权和继承范围。

##### 规则 4：保留合理的权限继承

在 AD 目录树中，父容器上的 ACE 可以按继承标志传播到子 OU、用户和计算机对象。合理使用继承，可以让管理员在一个位置维护一组适用于整个分支的权限，而不必逐个对象配置相同 ACE。

例如，Sales OU 下所有用户都由 Helpdesk 管理电话号码时，可以在 Sales OU 上配置一条针对 `telephoneNumber` 的对象特定 ACE，并将继承范围限定为用户对象。之后在 Sales OU 中创建的新用户也会按继承规则获得该权限。若把每个用户对象的 ACE 都单独配置，后续新建用户时就必须重复操作，也更容易出现权限不一致。

阻止继承会改变这套管理方式。对象启用继承保护后，不再接收父容器传播下来的继承 ACE；管理员在启用保护时还必须决定保留现有继承 ACE（将其转换为显式 ACE）还是删除它们。这样做会使该对象的权限不再随父容器统一变化，后续需要单独维护。

因此，除非有明确的安全或管理理由，不应随意阻止继承。若确实需要保护某个对象或分支，应记录对象 DN、保护原因、被保留或删除的继承 ACE，以及负责维护该对象权限的团队。还应检查该对象是否依赖父容器提供的管理权限，避免在隔离继承时意外移除必要的运维访问。

##### 规则 5：记录每一次权限变更

目录权限问题往往不是某一条 ACE 单独造成的，而是对象默认安全描述符、父容器继承、组成员关系和后续手动修改共同作用的结果。没有变更记录时，管理员很难判断某项权限为何存在、由谁批准，以及它是否仍有业务必要。

每次修改 ACL 或相关架构权限时，至少记录：

- **目标对象**：对象 DN、对象类，以及所在域和 OU。
- **受托主体**：被授权或拒绝的用户/组 SID 和可读名称。
- **权限内容**：允许/拒绝、访问掩码、ObjectType、InheritedObjectType。
- **应用范围**：仅当前对象、子对象类型、继承标志，以及是否启用继承保护。
- **变更依据**：申请人、审批人、变更原因和关联工单。
- **变更记录**：操作时间、执行账户、执行 DC，以及修改前后的安全描述符。

还应记录架构默认安全描述符、属性集成员关系、属性 `searchFlags` 和敏感属性设置的变更。这些修改可能影响大量目录对象，不能只记录为某个用户权限的普通调整。

权限设计不是一次性工作。组织结构、应用程序和职责会变化，定期审查权限组成员、组嵌套和 ACL 变更记录，才能发现长期未清理的授权和逐渐扩大的管理范围。

现在可以根据这些规则规划实际权限方案。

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

对于属性级授权，应记录属性 LDAP Display Name、对应 GUID、Read/Write Property 权限和目标对象类。对于创建或删除子对象的授权，应明确目标子对象类，避免把创建用户的权限扩大为创建任意类型对象。

**第三步：确定授权主体和组结构**

把每项权限分配给专门的安全组，再根据人员职责组合这些权限。小型环境可以让用户直接加入权限组；当多种业务角色需要复用相同权限，或人员职责与技术授权需要分别维护时，可以使用角色组嵌套权限组。

例如：

| 角色组 | 嵌套的权限组 | 最终获得的权限 |
| --- | --- | --- |
| `GG-Sales-Helpdesk` | `GG-Sales-User-ResetPassword` | 重置 Sales OU 普通用户密码 |
| `GG-Sales-User-Maintainers` | `GG-Sales-User-WritePhone` | 修改用户电话号码 |
| `GG-Sales-User-Managers` | 上述两个权限组 | 重置密码并修改电话号码 |

这里的权限组负责与 AD 对象上的 ACE 关联，角色组负责表达人员职责。不要仅为了套用某种组命名模型而增加不必要的嵌套层级；组结构应当让成员关系和实际授权都容易追踪。

**第四步：检查继承范围和已有权限**

确定 ACE 应配置在域、OU 还是具体对象上，并明确它是否需要继承到子 OU、用户或计算机对象。随后检查目标对象的实际 DACL，确认权限没有被继承保护、其他拒绝 ACE 或额外组成员关系改变。

还要确认用户不会通过其他嵌套组获得更宽泛的权限。只检查新建的权限组是不够的，必须查看主体最终的有效组成员关系和目标对象上的全部适用 ACE。

**第五步：记录设计并安排复核**

每项授权至少记录目标 DN、对象类、受托组、具体权限、属性 GUID 或扩展权限 GUID、继承范围、业务负责人和审批依据。实施后，将实际 ACL 与设计清单对照；人员职责或业务系统变化时，再重新评估权限是否仍然必要。

**单组还是分层组？**

| 直接使用权限组 | 使用角色组与权限组 |
| --- | --- |
| 环境规模较小，职责简单 | 多种角色需要重复组合相同权限 |
| 人员变动少，授权关系容易追踪 | 人员经常调岗，角色与权限需要独立维护 |
| 每个组对应明确、稳定的职责 | 多个业务团队共享相同技术权限 |
| 不需要复杂的组嵌套 | 需要集中管理权限并单独维护人员角色 |

无论采用哪种结构，最终都应能回答三个问题：某个用户为什么拥有这项权限？这项权限具体允许他做什么？如果用户离开当前岗位，应该从哪里撤销授权？

#### 从混乱中建立秩序

接手一个权限结构混乱的 AD 环境时，不要一开始就批量删除 ACE 或重置所有对象权限。首先要弄清楚现有权限为何存在，以及哪些业务或系统仍依赖这些权限。未经分析就清理 ACL，可能导致用户管理、目录同步、身份验证或业务应用出现故障。

建议按以下顺序开展梳理：

**1. 盘点高权限主体和管理入口**

先识别 Domain Admins、Enterprise Admins、Schema Admins、内置运维组，以及组织自定义的委派组。检查这些组的直接成员和嵌套成员，确认哪些账户实际拥有高权限。随后检查是否存在直接授予个人账户的 ACE、异常的组嵌套，以及通过 OU 委派获得的管理权限。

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
- Reset Password、Validated Write、Extended Right 等特殊权限；
- 被阻止继承或拥有大量显式 ACE 的对象；
- 与应用程序安装、Exchange 或其他目录集成服务有关的权限。

对受保护账户和对象，还要区分 AdminSDHolder/SDProp 维护的权限与普通 OU 继承权限；这部分将在本章后面的 AdminSDHolder 一节详细说明。

**4. 将现有权限映射回实际管理任务**

与业务负责人和应用程序负责人确认每项权限的用途。例如，某个组拥有整个用户对象的 Write Property，实际工作却只是维护电话号码；这时应评估能否缩小为针对 `telephoneNumber` 的对象特定 ACE。不要仅凭权限名称判断它是否多余，也不要在没有确认依赖关系时直接删除。

**5. 分阶段整理，而不是一次性重建**

先处理明确的个人账户授权，将其迁移到职责清晰的安全组；再拆分过宽的权限组；随后整理重复组和不必要的组嵌套；最后处理继承保护、特殊 ACE 和历史遗留权限。每次变更都应保留原始 ACL、变更原因、审批记录和回退方式，并在变更后检查受影响对象及应用程序。

权限整理的目标不是让目录中 ACE 或组的数量尽可能少，而是让每项授权都有明确的业务用途、清楚的责任主体和可追踪的撤销方式。简化只有在不破坏必要业务功能和安全边界的前提下才有意义。

### 16.5. 设计审核方案

权限设计决定哪些主体能够执行目录操作，审核设计则决定哪些操作需要留下可调查的记录。审核方案应从调查目标出发，明确需要监控的对象、主体、操作类型和日志保留范围。

> **警告**：目录审核会增加域控制器的 CPU、存储 I/O 和安全日志写入负载。若在域根或高层容器上对所有主体、所有操作启用广泛 SACL，常见 LDAP 读取和管理操作都可能产生大量事件，导致日志快速增长并增加 DC 资源消耗。审核策略应围绕明确的调查目标设置，优先限制对象范围、主体和操作类型。

审核事件记录在处理相应访问或原始写入请求的域控制器上，而不是在目录分区的每个副本上重复生成。域命名上下文中的对象可以由承载该域可写副本的不同 DC 接收修改请求；事件因此可能分布在这些 DC 的 Security 日志中。配置命名上下文中的许多更改也可能由不同可写 DC 处理；架构命名上下文的架构修改则必须由 Schema Master 接受。目录更新随后会复制到其他 DC，但副本接收更新不会为同一项原始修改再次生成相同的目录服务更改事件。

因此，审核范围越大，事件量和日志收集要求越高。若要获得完整的域或林级视图，应集中收集所有可能处理相关操作的 DC 的 Security 日志，而不能假设每台承载该 NC 副本的 DC 都会记录同一项更改。Microsoft 的 Audit Directory Service Changes 子类别仅在配置了匹配 SACL 的域控制器上生成事件；复制过程本身则由独立的 Directory Service Replication 审核子类别记录。参见 [Microsoft：Audit Directory Service Changes](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-directory-service-changes) 和 [Advanced Audit Policy Configuration](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)。

以下是一些设计审核方案可能派上用场的示例：

- 有人抱怨用户详细信息在不明原因下被修改。
- 您注意到容器中意外创建或删除了对象。
- Active Directory 层次结构已更改，但您并未收到通知。
- 您怀疑存在安全问题。

尽管上述原因都是启用审核的充分理由，但它们也说明了为什么组织可以考虑减少直接修改目录的入口，并通过受控的身份预配系统（Provisioning System）推送变更。例如，可以评估 Microsoft Forefront Identity Manager（FIM，其产品线后来发展为 Microsoft Identity Manager，MIM）、Quest Active Roles Directory Management，或组织自行开发的 Web 管理工具。FIM 是历史产品名称，不应直接作为新部署的产品建议；选择具体平台前，应核对其当前支持生命周期、版本和与目标 AD DS 环境的兼容性。借助受控预配系统，可以集中实现以下功能：

- **集中式日志记录**

  使所有有关所有请求更改的信息能够轻松地汇集到一个位置，无需额外工作。

- **业务规则**

  允许您强制命名标准或明确允许/禁止属性中的特定值。

- **触发器**

  在请求某些操作时向不同人员发送通知，例如在向 Active Directory 添加新计算机时通知资产管理组。

- **自定义授权级别**

  允许您设置限制；例如，指定数据管理员每天最多只能创建五个用户。

- **预防胜于治疗**

对目录( Directory )进行审核( Auditing )，以查找本不该发生的事情，属于被动响应( Reactive )；保护目录，使这些情况从一开始就不会发生，则是主动措施( Proactive )，从长远看工作量要少得多。

在所有这些场景中，你都需要在容器( container )或叶对象( leaf object )上设置审核选项( Auditing Options )。这些审核条目( Auditing Entry )不必一直存在，因此你可以将其记录下来，再编入脚本，在出现问题的第一时间运行。这样，系统会立即更新并准备好监视情况。只有你做好准备，才能做到这一点。

你需要分析预想会出现的场景，然后将其转化为一组组确切的审核条目规范( Auditing Entry Specification )。一旦你完成每个场景的书面说明，如果发生紧急情况，你就能按照之前制定的确切说明操作，并建立适当的快速响应机制，而这正是审核的意义所在。

#### 实施审核

Windows Server 2008 引入了更细粒度的 Active Directory 目录服务更改审核能力。与早期系统主要通过通用目录服务访问事件记录访问行为不同，现代 AD DS 可以针对目录对象的创建、删除、移动和属性修改生成不同事件，并在适用情况下记录对象 DN、属性名称以及属性值变更方向。

**先区分两类目录服务审核**

| 高级审核子类别 | 主要用途 | 常见事件 |
| --- | --- | --- |
| Audit Directory Service Access（审核目录服务访问） | 记录对目录对象执行的访问尝试，是否生成事件取决于匹配的 SACL 和访问结果。适合关注对象/属性读取及访问失败等场景。 | 4662 |
| Audit Directory Service Changes（审核目录服务更改） | 记录目录对象的创建、修改、移动、取消删除和删除等更改操作。主要在域控制器上记录成功更改事件。 | 5136、5137、5138、5139、5141 |

不要把这两个子类别混为一谈。若要知道“谁尝试读取某个对象或属性”，应考虑 Directory Service Access 和对应的 SACL；若要知道“谁修改了对象、改了哪个属性”，通常应使用 Directory Service Changes，并为目标对象配置相应的更改审核 ACE。Directory Service Changes 子类别本身不提供失败审核事件；若要调查访问被拒绝的尝试，应检查 Directory Service Access 的配置和事件。

**常见目录服务更改事件**

| 事件 ID | 操作 | 说明 |
| --- | --- | --- |
| 5136 | 修改 | 目录对象的属性被修改。对单值属性的替换可能产生 Value Deleted 与 Value Added 两条记录，可通过 Operation Correlation ID 关联。 |
| 5137 | 创建 | 在父对象下创建目录对象。审核规则通常配置在父对象上，并匹配相应的创建子对象操作。 |
| 5138 | 取消删除 | 已删除的目录对象被恢复。 |
| 5139 | 移动 | 目录对象被移动到新的父容器。 |
| 5141 | 删除 | 目录对象被删除。 |

这些事件不是只要打开组策略就会自动覆盖整个目录。它们仍要求对象或父容器上存在与操作相匹配的 SACL；部分对象或属性还可能受架构审核设置影响。事件通常只记录在执行原始写入的域控制器上。目录更改随后会复制到其他 DC，但不能因此假定每台 DC 都会为同一项复制更改生成一份相同的 5136 事件。

Windows Server 2003 及更早版本常见的目录服务访问事件 ID 566，在后续系统中由 4662 等事件模型承接。分析旧系统资料时，要留意事件编号和审核机制的版本差异。

**启用审核的基本步骤**

1. **启用相应的高级审核策略。** 在应用于域控制器的 GPO 中，进入“计算机配置\策略\Windows 设置\安全设置\高级审核策略配置\系统审核策略\DS 访问”，根据目标分别启用“审核目录服务访问”或“审核目录服务更改”。目录服务更改审核通常启用“成功”；不要为了它配置不存在的失败事件。
2. **配置目标对象的 SACL。** 在需要监控的对象或父容器上添加审核 ACE，选择要审核的主体、操作类型、成功/失败，以及适当的继承范围。监控属性修改时，应把审核范围限制到目标属性或属性集；监控对象创建、删除时，则应在正确的父对象/对象类范围配置相应审核项。
3. **确认事件是否符合预期。** 在执行测试变更的域控制器上检查 Security 日志，核对事件 ID、对象 DN、对象类、属性 LDAP Display Name、操作类型和相关性 ID。多属性修改可能产生多条事件，应通过对象 GUID 和相关性 ID 还原同一操作。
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

Active Directory 支持一系列属性,在启用这些属性后,可将用户上次成功和失败的 Ctrl-Alt-Delete 登录的日期与时间,以及发生这些登录的计算机主机名存入目录中。这些属性是目录中 `user` 类的一部分。您可能想知道,它和 `lastLogonTimeStamp` 属性有什么区别。`lastLogonTimeStamp` 属性采用特殊机制,把更新频率限制在较低的区间(大致每 10 到 14 天一次),而且它不存储与登录尝试相关联的主机名。而这些新属性则会立即更新。

在评估此功能是否适合您的环境时,需要牢记它存在若干限制。首先,该功能仅跟踪交互式登录。换言之,只有用户在 Windows Vista 或更高版本的计算机上按下 Ctrl-Alt-Delete 时发生的登录才会被跟踪。若要启用跟踪,用户所在的域必须运行在 Windows Server 2008 功能级别( Functional Level )或更高版本,并且必须在客户端和域控制器( Domain Controller ,DC)上启用某个注册表设置。

该注册表设置是名为 `DisplayLastLogonInfo` 的 `REG_DWORD`,位于 `HKLM\Sotware\Microsoft\Windows\CurrentVersion\Policies\System`。如果在域控制器上将 `DisplayLastLogonInfo` 设置为 `1`,它便会开始将登录统计信息存储到 Active Directory 中。如果在客户端上将这个值设置为 `1`,那么当用户登录时,客户端将开始报告上次登录统计信息,类似于 Figure 16-17 所示的内容。




![Displaying last interactive logon statistics](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663519.png.webp)


图 16-17。显示上次交互式登录统计信息

与其设置注册表项,我们建议您改用此功能对应的组策略( Group Policy )设置。该组策略设置位于 *Computer Configuration\Policies\Administrative Templates\Windows Components\Windows Logon Options* 下。您要启用的具体设置是"Display information about previous logons during user logon"(在用户登录期间显示有关以前登录的信息)。若要分别启用登录统计信息的存储与显示,必须在同时应用于域控制器和客户端的策略中启用此设置。

如果在客户端( Client )上启用此设置，而这些客户端上的用户所登录的域( Domain )未运行在 Windows Server 2008 或更高功能级别( Functional Level )，则客户端将收到类似于图 16-18中所示的错误，并且无法登录。如果此设置已在客户端上启用，但未在域控制器( Domain Controller ,DC )上启用，则同样会收到图 16-18中的错误。

![Last interactive logon statistics failure](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663520.png.webp)

图 16-18. 上次交互式登录统计信息失败

目录中使用以下四个属性来提供此附加登录信息功能：

- **`msDS-LastSuccessfulInteractiveLogonTime`**

  这是用户上次成功进行 Ctrl-Alt-Delete 登录的时间。

- **`msDS-LastFailedInteractiveLogonTime`**

  这是用户上次失败的 Ctrl-Alt-Delete 登录的时间。

- **`msDS-FailedInteractiveLogonCount`**

  这是自启用该功能以来，用户发生的登录失败次数。

- **`msDS-FailedInteractiveLogonCount AtLastSuccessfulLogon`**

  这是自用户上次成功进行 Ctrl-Alt-Delete 登录以来，失败的 Ctrl-Alt-Delete 登录次数。

与 `lastLogonTimeStamp` 属性不同，这些属性没有更新频率保护机制。如果启用此功能，请记住，这些属性每次更新后，都会在下一个复制周期中进行复制。在繁忙的域中，这些属性每天可能会有数千次更新。此外，在域中有多台域控制器的环境中，无法保证向用户显示的值（如图 16-17所示）实际上就是最准确的值，因为这些属性会像目录中的任何其他更改一样进行复制。

> **警告**：如果已部署只读域控制器( Read-Only Domain Controller ,RODC),它们将在本地更新这些属性,但更改不会复制到域中的其他部分。

本节讨论的上次交互式登录统计信息功能的实现,主要是为了符合通用标准( Common Criteria )([http://www.commoncriteriaportal.org](http://www.commoncriteriaportal.org/))。除非您有业务需求,或者您是在小型(例如单站点)域中启用此功能,否则我们不建议启用它。

### 16.6. 实际环境中的 Active Directory 委派( Delegation )示例

现在似乎适合将本章所阐述的内容付诸实践。我们将使用一系列在日常管理员工作中可能遇到的任务。我们提出的解决方案可能并非这些问题的唯一解决方案。Active Directory 往往就是如此；同一个问题有多种解决方式。

#### 对组隐藏组织单位( Organizational Unit ,OU )中所有用户的特定个人详细信息

在本示例中，一个名为 Hardware Support Staff 的 OU 包含内部团队人员的用户帐户，这些人员负责修复组织内损坏的计算机。每当用户遇到故障时，他会拨打中央故障热线请求支持工程师。工程师被分配该任务，该任务会添加到她现有待处理故障列表的末尾。用户会被告知将由哪位工程师来电以及她大概何时到达。与所有此类任务一样，有些任务需要更长时间，用户已经发现如何找到分配给他们的工程师的手机或寻呼机号码，并开始直接致电工程师以获取到达时间更新，而不是拨打中央服务台。管理层已决定限制哪些人可以拨打寻呼机或手机，但他们不想停止提供工程师姓名，因为他们认为这是友好服务的一部分。因此，他们要求你找到一种方法，将 Active Directory ( AD ) 中的寻呼机和手机号码对所有不应具有访问权限的用户隐藏。

我们将采用的解决方案是：移除每个用户默认查看工程师对象的 `pager` 和 `mobile` 属性的能力。首先需要弄清当前是如何向用户授予权限的。我们查看用户对象上的访问控制列表( Access Control List ,ACL )，没有看到这两个属性中的任何一个被专门列出。不过，我们看到整个对象有一项继承的读取属性( Read Property ,RP )访问权限，授予给了 Windows 2000 之前兼容访问( Pre-Windows 2000 Compatible Access )组。我们还看到，若干属性集显式授予了经过身份验证的用户( Authenticated Users ) RP 访问权限。

接下来，我们查看这两个属性的架构定义( Schema Definition )，发现两者的 `attributeSecurityGUID` 都设置为 `{77B5B886-944A-11D1-AEBD-0000F80367C1}`，这意味着这些属性位于某个属性集( Property Set )中。我们扫描 `cn=extended-rights` 容器，确定这些属性所属的属性集是个人信息属性集( Personal Information Property Set )。再次查看访问控制列表( Access Control List ,ACL )，可以看到个人信息属性集是已向经过身份验证的用户( Authenticated Users )授予 RP( Read Property )访问权限的属性集之一。我们知道该域已启用 Windows 2000 之前兼容访问( Pre-Windows 2000 Compatible Access )，因此用户通过两个不同的访问控制项( Access Control Entry ,ACE )获得对 `pager` 和 `mobile` 属性的访问权限，这两个 ACE 分别为显式 ACE 和继承 ACE。回顾前面的权限锁定( Permission Lockdown )一节可知，显式属性集 ACE 是两者中更难处理的一个。我们将首先关注它。

我们要做的第一件事是，在 Hardware Support Staff 下创建一个名为 Engineers 的子组织单位( Organizational Unit ,OU )，并将所有工程师用户对象移动到该 OU 中。我们也可以尝试在父 OU 中逐个锁定工程师用户对象，但这会引入一层不必要的复杂性，应当避免。现在所有工程师都已隔离在自己的 OU 中，我们需要决定使用前面讨论过的哪种机制来锁定对 `pager` 和 `mobile` 属性的访问。这些选项同样包括：

1. 从个人信息属性集中删除 `pager` 和 `mobile` 属性。
2. 更改用户对象类( User Object Class )的 `defaultSD`，以移除个人信息属性集。
3. 从每个工程师对象中剥离个人信息 ACE，并为 `mobile` 和 `pager` 属性添加继承的拒绝 ACE。
4. 在每个工程师对象上为 `mobile` 和 `pager` 属性添加显式拒绝 ACE。

选项 1 和 2 可以使用，但我们必须回头遍历林( Forest )中的其余部分，并为经过身份验证的用户添加继承 ACE，以授予其对 `pager` 和 `mobile` 属性的 RP 访问权限。为了达到仅对目标 OU 更改权限的最终效果，所有这些额外工作都是必要的。如果你认为还需要为更多 OU 锁定这些属性，或者可能需要为林中的所有用户锁定这些属性，那么这些选项就会变得更容易接受。

使用选项 3 时，您仅针对工程师对象。当您剥离个人信息访问控制项( Personal Information Access Control Entry ,ACE)时，不仅会影响到对 `mobile` 和 `pager` 属性的访问，还会影响到对个人信息属性集( Personal Information property set )中所有其他属性的访问，该属性集在默认的 Windows Server 2008 林( Windows Server 2008 forest )中包含 46 个属性。

对于所有这三个选项，如果域处于 Windows 2000 之前兼容模式( Pre-Windows 2000 Compatible mode )，用户仍将通过授予 Windows 2000 之前兼容访问组( Pre-Windows 2000 Compatible Access group )的继承 ACE 访问所有属性。为了锁定这两个目标属性，我们还需要在 Engineers OU 上为每个属性添加一个继承的拒绝 ACE。这样做效果很好，大家都会满意，直到后来——可能是一两年后——当您已经完全忘记这个更改时，您决定“我们不再需要处于 Windows 2000 之前兼容模式”，并将经过身份验证的用户组( Authenticated Users group )从 Windows 2000 之前兼容访问组中移除。一旦这样做，选项 1、2 和 3 中移除的权限会突然影响到您，禁止访问个人信息属性集中的所有属性。显然，这可能会非常令人意外！您可能认为这是因为您仍然需要处于 Windows 2000 之前兼容模式，但实际上这只是一个委派问题。

最后一个选项，选项 4，将仅针对工程师用户对象，并且以后不会因其他域更改而产生意外的副作用。在这种情况下，这可能是最佳解决方案，尽管它需要大量的初始工作以及随着新工程师用户的添加而进行的持续维护。最好专门构建一个脚本来执行此工作。

您可能想知道，“这不是使用机密位( confidential bit )的好地方吗？”很遗憾，不是，这不是一个好的例子，因为它会影响林中的所有用户；更重要的是，`mobile` 和 `pager` 属性都是类别 1 属性( Category 1 attributes )，因此您无法修改它们使其机密。

#### 仅允许特定用户组访问新发布的资源

财务部门创建了一个名为 *Budget_Details* 的新共享,并将其发布到树中。共享本身的权限仅允许获得正确授权的员工读取和查看其内容,但默认情况下,所有人都能看见树中描述该共享的卷对象( Volume Object )。财务部门不希望非 Finance 组成员的任何人在 Active Directory 中看到该共享。

同样,我们需要确定的第一件事是当前如何向用户授予权限。我们查看卷对象上的访问控制列表( Access Control List ,ACL ),发现授予普通用户的唯一权限是针对经过身份验证的用户( Authenticated Users )的通用读取访问控制项( Generic Read ACE )。由于这是一个单独的对象,为其创建整个组织单位( Organizational Unit ,OU )可能并不合理,因此我们打开该卷对象的权限编辑器窗口,并删除“经过身份验证的用户”组条目。然后为 Finance 组添加一个条目,并分配“读取”和“列出”权限。



#### 使用机密位限制除 HR 以外的所有人查看国家/地区 ID 号

经过多次讨论,决定将国家/地区 ID 号从专有数据库迁移并插入到 Active Directory 中。由于默认情况下只有人力资源部门和域管理员( Domain Admins )才能看到该属性,因此对其可见性存在诸多顾虑。

您使用新的国家/地区 ID 号属性扩展架构( Schema ),并将 `searchFlags` 属性设置为 `128`,以指示应使用机密属性功能保护该属性。现在,您只需创建一个名为 *HR-Confidential* 的新组,并在每个域的根处分配一个可继承的访问控制项( Access Control Entry ,ACE ),授予该组对用户对象上国家/地区 ID 号属性的控制访问权限。

以后,如果有人决定还要保护该属性免受域管理员的访问,则需要逐一为每个对象应用针对该组的显式拒绝访问控制项。然而,试图拒绝对域管理员访问目录中数据的做法实际上并不具备可执行性。无论何时,只要域管理员想要再次访问该属性,她自己就可以直接修改 ACL。如果您绝对不能允许域管理员访问这些数据,则需要寻找其他方式来保护数据,例如使用第三方加密,或将数据放置在不属于该域、因而不受域管理员控制的计算机上。

### 16.7 AdminSDHolder 与受保护对象

Active Directory 需要防止普通 OU 管理委派意外影响域内高权限账户和组。假设 Helpdesk 被授权重置某个 OU 中普通用户的密码，如果域管理员账户也像普通用户一样继承该 OU 的权限，Helpdesk 的委派范围就可能意外扩展到域级管理账户。AdminSDHolder 机制就是为了解决这类权限边界问题。

**AdminSDHolder 是权限模板对象**

每个 AD 域的 System 容器中都有一个特殊对象：

`CN=AdminSDHolder,CN=System,<domain DN>`

该对象的 `nTSecurityDescriptor` 保存受保护账户和组使用的安全描述符模板。它本身也受到继承保护，避免父容器权限变化影响模板。

**SDProp 是定期执行模板维护的过程**

SDProp（Security Descriptor Propagator）默认每隔 60 分钟在该域 PDC Emulator 所在的域控制器上运行。它枚举当前域中属于受保护范围的安全主体，将其安全描述符与 AdminSDHolder 模板进行比较；如果需要修正，就把模板中的安全描述符应用到受保护对象，并禁用该对象的 DACL 继承。

因此，AdminSDHolder 和 SDProp 的分工是：

- AdminSDHolder：保存受保护对象应采用的权限模板。
- SDProp：识别受保护对象，并定期将模板权限应用到这些对象。
- 受保护对象：保存应用后的安全描述符，并关闭来自父 OU 的 DACL 继承。

这也解释了为什么管理员直接在某个受保护账户上添加的 ACL，之后可能被 SDProp 按模板重置。若需要调整受保护对象的通用权限，应评估并修改该域的 AdminSDHolder 模板，而不是只修改某个成员对象。

**哪些账户和组受到保护？**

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

保护范围不仅包括这些组对象本身，也包括直接或传递属于受保护组的安全主体。检查时必须考虑嵌套组成员关系，不能只查看用户的直接组成员列表。Microsoft 的受保护组清单和协议定义会随 Windows Server 版本演进，应以目标环境对应的官方文档为准。

**adminCount 的作用与局限**

受保护对象通常会将 `adminCount` 设置为 `1`，但这个属性只是保护状态的辅助线索，不是 SDProp 判断对象是否属于受保护范围的唯一条件。

尤其要注意：用户从受保护组移除后，AD DS 不会自动把 `adminCount` 清零，也不会自动恢复 DACL 继承。此时对象可能已经不再被 SDProp 维护，但仍保留继承保护标志和旧的安全描述符。因此：

- `adminCount=1` 不足以证明对象当前仍属于受保护组。
- `adminCount` 缺失或为 0，也不能代替对实际组成员关系和 ACL 的检查。
- 清理遗留对象时，必须先确认其不再直接或传递属于任何受保护组，再检查安全描述符、恢复继承，并按组织基线处理 `adminCount`。

不要只把 `adminCount` 改为 0 就认为保护已经解除。真正影响对象是否继续获得模板权限的是受保护组成员关系和 AdminSDHolder/SDProp 机制；真正影响对象是否重新接收 OU 权限的是其 DACL 继承状态。

**排查一个权限被覆盖的案例**

假设管理员在某个域管理员账户上手动添加了一条允许 Helpdesk 重置密码的 ACE。稍后 SDProp 执行时，会把该账户的安全描述符重新设置为 AdminSDHolder 模板中的权限。新加的 ACE 如果不在模板中，就会被覆盖。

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

生产环境通常应保留默认间隔。缩短间隔会增加域控制器 LSASS 的处理负载，且不能替代正确的权限模板设计。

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

这项排除会降低相应操作员组成员受到 AdminSDHolder 保护的程度，应先确认业务需求和风险，并记录变更审批。通常不建议修改默认保护范围。

参考：[Microsoft Learn：Appendix C - Protected Accounts and Groups in Active Directory](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory)、[MS-ADTS：AdminSDHolder](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/dd3d29f3-8e1e-4e8c-a210-9eaef3abd628)、[MS-ADTS：Configurable State / dwAdminSDExMask](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/50097362-ede5-40fa-973e-8d65e782e384)、[MS-ADTS：runProtectAdminGroupsTask](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f9dbd527-5594-4d27-be4b-ec16d23136e6)。

### 16.8 动态访问控制（Dynamic Access Control，DAC）

传统 Windows 文件访问控制主要依赖用户和组的 SID。假设财务部门的一份文件只能由“财务部员工”中的“经理”读取，传统做法通常需要创建一个“财务经理”组，再把符合条件的用户加入该组。若组织还要区分地区、雇佣类型、数据级别和设备归属，权限组合会越来越多，组成员关系也需要持续维护。

动态访问控制（DAC）为文件服务器增加了基于声明和资源属性的授权方式。它并不是取代 NTFS DACL，而是在原有访问检查基础上增加一套可集中管理的条件规则。授权条件可以同时引用：

- **用户声明（User Claims）**：描述用户的属性，例如部门、员工类型、工作地点或安全级别。
- **设备声明（Device Claims）**：描述发起访问的计算机，例如设备是否属于受管理的公司设备。
- **资源属性（Resource Properties）**：描述文件或文件夹，例如数据类别、机密级别或是否包含个人身份信息。
- **组成员关系**：继续使用用户或设备所属安全组作为授权条件。

这些信息可以组合成布尔表达式。例如，允许访问某份财务文件的条件可以是：

`用户属于 Finance 组 AND 用户类型为 FullTime AND 设备属于受管理设备`

若文件本身还标记为高敏感级别，规则也可以把资源属性纳入条件。这样，管理员不必为每一种属性组合都创建一个新组。

**声明不是普通的 AD 属性副本**

声明（Claim）是由 Windows 身份验证和授权机制携带的属性-值信息。AD 中的用户属性可以作为声明来源，但并不是所有 AD 属性都会自动进入用户令牌。管理员需要创建声明类型，指定从哪个目录属性取值，并通过域控制器的 KDC、Kerberos PAC 和 Windows 安全组件将适用的声明传递到资源服务器。

对于用户声明，文件服务器在处理 Kerberos 身份时，会使用票据及其 PAC 中的授权数据建立本机安全上下文。设备声明则依赖复合身份验证（Compound Authentication）：用户身份与客户端设备身份共同参与服务票据和资源访问检查。服务票据、PAC、声明和 Windows Access Token 属于不同层次，不能将它们视为同一个对象。

如果用户由较旧版本 DC 验证，而文件服务器需要用户声明，文件服务器可以按照相应策略向支持声明的 KDC 请求用户信息。相关机制涉及 S4U2Self 和 PAC 声明数据；这不是 DC 把已经构造好的 Windows Access Token 直接发送给文件服务器。参见 [Microsoft：Microsoft network server - Attempt S4U2Self to obtain claim information](https://learn.microsoft.com/en-us/windows-server/security/threat-protection/security-policy-settings/microsoft-network-server-attempt-s4u2self-to-obtain-claim-information) 和 [MS-SFU：S4U2Self](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/02636893-7a1f-4357-af9a-b672e3e3de13)。

设备声明还可以通过复合身份验证参与资源访问判断。例如，组织可以要求访问敏感文件的用户必须从受管理的公司计算机发起连接。此时，授权条件不只检查用户是谁，还会检查请求来自哪台设备。

文件和文件夹本身也可以具有资源属性。这些属性可由管理员手动分类，也可以由文件分类基础结构（File Classification Infrastructure，FCI）等机制根据文件内容或位置进行分类。DAC 因而把用户、设备和资源三个维度放进同一套授权模型。

**DAC 的几个组成部分**

| 组件 | 解决的问题 | 主要配置位置 |
| --- | --- | --- |
| 声明类型（Claim Type） | 哪个用户或设备属性可以作为授权条件？ | ADAC 的 Dynamic Access Control |
| 资源属性（Resource Property） | 文件或文件夹具有哪些分类信息？ | ADAC 的 Resource Properties |
| 中央访问规则（Central Access Rule） | 什么用户、设备和资源条件满足时，允许或拒绝访问？ | ADAC 的 Central Access Rules |
| 中央访问策略（Central Access Policy） | 哪些中央访问规则作为一组策略发布？ | ADAC 的 Central Access Policies |
| 组策略部署 | 哪些文件服务器可以使用这些中央访问策略？ | GPMC / GPO |
| 文件夹应用 | 哪个文件夹树实际应用哪项中央访问策略？ | 文件服务器的高级安全设置 |

需要注意，创建中央访问策略并不意味着它会自动作用于文件服务器上的所有文件。策略需要先发布到文件服务器，再明确应用到目标文件夹；资源属性也必须写入文件或文件夹，规则的条件才能匹配。

DAC 的部署横跨 AD、Kerberos、组策略和文件服务器。本文重点解释 AD 侧的声明与策略对象，以及它们如何与文件服务器授权衔接；文件服务器的完整分类和存储治理方案不在本节展开。

#### 为动态访问控制配置 Active Directory

DAC 可以从较简单的组条件开始使用，不必一开始就配置用户声明或资源分类。例如，Windows Server 2012 文件服务器支持在访问控制表达式中组合组成员关系，用 AND、OR 等逻辑判断用户是否属于指定的多个组。

当授权条件需要引用用户或设备属性时，就需要在 AD 中配置声明类型，并通过组策略启用 KDC 对声明和复合身份验证的支持。若还要依据文件自身属性授权，则需要定义资源属性、中央访问规则和中央访问策略，并将策略发布到文件服务器。

ADAC 的 Dynamic Access Control 节点集中管理声明类型、资源属性、中央访问规则和中央访问策略。跨林信任场景中的声明转换则需要额外配置信任属性和声明转换策略，不能只靠创建声明类型完成。

##### 配置声明类型（Claim Type）

声明类型（Claim Type）定义一类可用于访问控制判断的声明，并指定声明值从哪里取得。对于用户声明，来源通常是 AD 用户对象上的某个属性；对于设备声明，来源则是计算机对象或设备身份相关属性。声明类型本身只定义“读取哪个属性、以什么类型和值表示”，不会自动把该属性值写入每个用户的访问令牌。

例如，组织希望根据员工类型限制文件访问，可以创建名为 `Employee Type` 的声明类型，并将其来源映射到用户对象的 `employeeType` 属性。用户对象中存储的值，例如 `FullTime`、`Contractor` 或 `Vendor`，会成为声明值，供后续访问规则使用。

在 ADAC 中，打开 *Dynamic Access Control → Claim Types*，创建新的声明类型，并选择适用的用户或设备属性。图 16-20 展示了以 `employeeType` 创建 Employee Type 声明类型的示例。

![Creating the Employee Type claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663522.webp)

图 16-20. 创建 Employee Type 声明

**建议值只是管理界面的可选值提示**

如果属性通常只使用一组固定值，可以为声明类型配置建议值（Suggested Values）。例如，为 Employee Type 声明添加 `FullTime`、`Contractor` 和 `Vendor`。其中 Value 是实际写入 AD 属性、并参与条件比较的值；Display Name 是管理界面向管理员显示的名称。二者可以不同，但访问规则比较的是实际值，不是显示名称。

图 16-21 展示了为声明添加建议值的过程。

![Adding a suggested value for a claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663523.webp)

图 16-21. 为声明添加建议值

建议值主要帮助管理员在 ACL 或中央访问规则编辑器中选择一致的值。它不会自动验证用户对象属性，也不会阻止管理员或预配系统写入列表之外的值。如果组织要求属性只能使用固定值，还需要通过身份预配流程、管理应用或目录写入控制来保证数据质量。

**把属性发布为声明后，属性值格式就成为授权契约**

声明类型建立后，文件访问规则可能会直接比较声明值。例如，规则要求 `Employee Type = FullTime`。如果人力资源系统原先写入 `FullTime`，后来改为 `Full-Time`，用户对象中的属性虽然只是格式变化，但所有依赖旧值的访问规则都会停止匹配。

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

这一步只是把 CAP 定义发布到文件服务器，使服务器能够识别该策略；它还不会自动把 CAP 应用到文件服务器上的所有文件夹。

**第五步：在目标文件夹上应用中央访问策略**

在文件服务器上，打开目标文件夹的“属性”→“安全”→“高级”→“中央策略”，选择已经发布到该服务器的 CAP。图 16-26 展示了在文件夹上应用中央访问策略的过程。

![Central access policy application](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663528.webp)

图 16-26. 中央访问策略应用

此时，文件服务器在检查访问请求时，会同时考虑文件/文件夹原有的 NTFS DACL 和已应用的中央访问策略。CAP 不会简单替换 NTFS DACL：两者共同参与访问判断。用户必须通过 NTFS DACL 的访问检查，也必须满足适用的中央访问策略要求，才能获得相应访问权限。CAP 不能用来绕过原有 DACL 授予访问。

**建议模式与强制模式**

创建中央访问规则时，可以选择以建议（Staging）方式评估规则，或将规则作为实际访问控制要求执行。

- **建议模式（Staging）**：用于评估规则影响。文件服务器记录哪些访问请求会受到规则影响，但不会因为该建议规则而拒绝原本由 DACL 允许的访问。管理员可通过审核事件检查策略是否会误伤业务。
- **强制模式（Enforced）**：中央访问策略正式参与访问检查。请求必须同时满足适用的 NTFS DACL 和 CAP 条件；若 CAP 拒绝访问，即使 NTFS DACL 允许，也会被拒绝。

部署新 CAP 时，应先使用建议模式收集实际访问数据，确认资源分类、声明值和规则条件正确，再切换到强制模式。建议模式的审核结果必须结合事件中的主体、资源和策略信息分析，不能仅凭出现事件就认定用户已经被拒绝访问。

若要记录建议模式和文件访问相关事件，应在文件服务器 GPO 中启用相应的高级审核子类别，包括“审核中央访问策略暂存”（Audit Central Access Policy Staging）和“审核文件系统”（Audit File System），并在文件/文件夹 SACL 中配置匹配的审核 ACE。审核策略、SACL 和 CAP 的 Staging 规则承担不同职责，必须分别配置。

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
| Supported | 声明并支持这些功能；由客户端请求相应能力 | 逐步部署或域中仍有不支持新功能的 DC |
| Always provide claims | 对适用账户始终提供声明 | 域功能级别至少为 Windows Server 2012，且域内所有 DC 均运行支持该功能的 Windows Server 版本 |

同一域中的 DC 应使用一致的策略设置。部署声明和复合身份验证时，还必须保证有足够的受支持 DC 处理客户端请求；否则，客户端联系到不支持该功能的 DC 时，相关身份验证或声明获取会失败。Microsoft 的 DAC 部署指南明确要求域内具备足够的受支持 DC，并说明默认情况下客户端会优先使用站点内 DC。

**客户端：请求用户声明和复合身份材料**

在发起访问的 Windows 客户端上，进入：

`计算机配置 → 策略 → 管理模板 → 系统 → Kerberos`

启用 **Kerberos client support for claims, compound authentication and Kerberos armoring**。启用后，客户端会在域支持这些功能时请求声明，并提供建立复合身份验证所需的信息；未启用时，客户端不会主动请求这些信息。

**资源服务器：声明是否接受复合身份**

在文件服务器或其他承载目标服务的计算机上，配置 **Support compound authentication**。此策略控制该计算机的 AD 账户是否支持复合身份验证：

- **Never**：该计算机账户不提供复合身份验证。
- **Automatic**：当一个或多个应用程序配置为使用 DAC 时提供复合身份验证。
- **Always**：始终提供复合身份验证。

该设置属于资源服务器，不是客户端策略。若服务使用组托管服务账户（gMSA），应根据该服务账户和所用 Windows Server 版本的支持方式单独核对其复合身份验证配置，不要把计算机账户的策略选项直接等同于 gMSA 的配置属性。

**KDC 是否主动请求复合身份**

资源域的 KDC 还可以通过 **Request compound authentication** 策略主动请求复合身份验证。它与客户端的“Kerberos client support...”以及资源服务器的“Support compound authentication”是不同位置、不同职责的策略：

- 客户端策略：决定客户端是否请求声明并提供复合身份材料。
- 资源服务器策略：决定服务端计算机账户是否支持复合身份验证。
- KDC 策略：决定域控制器是否支持相关协议，以及是否主动请求复合身份验证。

不要把“客户端发送复合身份请求”“资源服务器声明支持”和“KDC 请求复合身份”当成同一个开关。三端配置必须匹配，服务票据中才会包含资源服务器可用于识别用户与设备的复合身份信息。

**部署顺序与检查重点**

建议先在测试域中按以下顺序配置：

1. 确认域功能级别和所有 DC 的操作系统版本。
2. 在相关 DC 上统一启用 KDC 声明与复合身份验证支持。
3. 在客户端启用 Kerberos 声明与复合身份验证支持。
4. 在资源服务器上启用复合身份验证支持。
5. 按设计决定是否启用 KDC 的 Request compound authentication。
6. 使用实际文件访问请求检查 Kerberos 服务票据、PAC 和资源访问结果，确认用户声明与设备身份确实参与了访问判断。

不要仅凭 GPO 显示“已启用”就认定 DAC 已经正常工作。真正的判断依据是目标服务获得的 Kerberos 身份信息，以及文件服务器在访问检查中是否按预期使用用户声明、设备身份和资源属性。

参考：[Microsoft Learn：Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)、[Kerberos Policy CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-kerberos)、[ADMX_Kerberos Policy CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-kerberos)、[Microsoft：Compound authentication and AD DS claims](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/operations/ad-fs-compound-authentication-and-ad-ds-claims)。

![DAC 用户声明与设备复合身份验证流程](./image/diagrams/dac-compound-authentication-flow.svg)

*流程图说明：用户声明由 KDC 按域策略提供；设备身份通过复合身份验证与用户身份共同进入资源服务器的安全上下文。文件服务器随后结合资源属性、NTFS DACL 和中央访问策略作出访问决定。*

#### 在文件服务器上使用动态访问控制

虽然我们已经探讨了如何通过中央访问策略应用访问控制列表，但也可以直接开始使用声明以及动态访问控制带来的新 ACL 功能，而不必经过中央访问策略流程。

##### 使用组成员关系构建复合条件

DAC 的条件表达式可以组合多个用户或设备组，而不必为每一种组合单独创建一个新组。例如，某个财务文件夹只允许同时属于 Finance Users 和 Managers 两个组的用户读取。

在文件夹的高级安全设置中添加允许 ACE，并为其配置条件：

`User is member of Finance Users AND User is member of Managers`

这里的 AND 表示两个条件都必须成立。若使用 OR，则任意一个条件成立即可。条件表达式是附加在 ACE 上的访问条件，不是把用户自动加入一个新的 AD 组，也不会改变用户的实际组成员关系。

设计条件时，应把逻辑写清楚：

| 表达式 | 含义 | 访问范围 |
| --- | --- | --- |
| Finance Users AND Managers | 同时属于两个组 | 仅同时满足两组条件的用户 |
| Finance Users OR Managers | 至少属于其中一个组 | 两组成员的并集 |
| Finance Users AND NOT Vendors | 属于财务组且不是供应商 | 排除供应商身份的财务用户 |

复合条件可以减少为每种组合建立的专用组，但不会消除组管理本身。管理员仍需维护 Finance Users、Managers 等基础组的成员关系，并检查用户是否通过嵌套组满足条件。

##### 在 ACL 条件中使用声明和资源属性

在 ACL 条件中，除了检查用户或设备是否属于某个组，还可以比较用户声明、设备声明和目标资源属性。例如，在前面的财务访问条件中加入一项限制：供应商不得访问内部财务文件。

假设用户声明类型为 `Employee Type`，来源属性为 `employeeType`，其值为 `FullTime`、`Contractor` 或 `Vendor`。可以把访问条件写为：

`User is member of Finance Users AND User is member of Managers AND User.Employee Type != Vendor`

该表达式要求用户同时属于两个指定组，并且 Employee Type 声明值不能是 Vendor。若用户对象没有该属性值，或声明未能通过 Kerberos 身份验证链路提供给文件服务器，条件就无法按预期成立。因此，部署前必须确认属性值已填充、声明类型映射正确、KDC 已提供用户声明，并检查文件服务器实际收到的声明。

资源属性也可以加入条件。例如，只有被标记为 PII 且影响级别为 High 的文件才执行更严格的访问规则：

`Resource.PII = True AND Resource.Impact = High`

这里的 `Resource.PII` 和 `Resource.Impact` 是文件或文件夹上的资源属性，不是用户声明。它们由文件分类或管理流程写入资源元数据，再由文件服务器在访问检查时读取。

设计表达式时，应分别确认三类数据：

- **用户/设备声明**：由 AD 属性和 Kerberos 声明、复合身份验证机制提供。
- **资源属性**：由文件分类或管理员写入文件/文件夹。
- **组成员关系**：由 AD 安全组及其嵌套成员关系提供。

不要把三种数据源混为一谈。条件表达式只是引用这些数据进行判断；它不会自动填充员工类型、识别供应商，也不会自动给文件分类。

##### 使用 DAC 条件配置审核

DAC 不仅能为文件访问配置条件授权，也可以为审核设置条件。传统文件系统审核通常针对某个用户或组、某类文件操作配置 SACL；DAC 则允许审核 ACE 使用用户声明、设备声明和资源属性作为条件，从而把审核范围限定到特定数据或特定访问者。

例如，组织希望记录对包含 PII 的文件的访问，可以在文件或文件夹的 SACL 中配置审核 ACE，并将审核条件限定为：

`Resource.PII = True`

也可以进一步加入用户或设备条件，例如只记录供应商账户访问 PII 文件的行为。图 16-29 展示了按 PII 资源属性配置审核条件的示例。

![Configuring auditing of access to personally identifiable information](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663531.webp)

图 16-29. 配置对个人身份信息访问的审核

要使条件审核生成事件，需要完成三项配置：

1. 在文件或文件夹 SACL 中添加审核 ACE，指定需要审核的操作、成功/失败以及 DAC 条件。
2. 在文件服务器上启用匹配的高级审核策略，例如“审核文件系统”（Audit File System）；若要评估中央访问策略的建议模式，还要启用“审核中央访问策略暂存”（Audit Central Access Policy Staging）。
3. 确保文件服务器安全日志有足够容量，并将事件转发到集中日志系统，便于关联主体、资源路径、访问类型和策略条件。

SACL 决定哪些访问需要审核，审核策略启用相应事件类别，DAC 条件则进一步筛选符合条件的用户、设备或资源。三者职责不同。若只配置条件审核 ACE 而没有启用相应审核策略，文件服务器不会按预期记录审核事件；若只启用审核策略而没有匹配的 SACL，也不会自动记录所有文件访问。

还要区分文件系统访问审核与中央访问策略建议模式审核：前者记录符合 SACL 的文件访问行为；后者用于评估中央访问策略如果强制执行，会对哪些访问产生影响。建议模式用于部署前验证策略，不等于实际拒绝访问。

参考：[Microsoft Learn：Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)、[Microsoft Learn：Audit File System](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/audit-file-system)。

### 16.9 本章小结

Active Directory 的权限管理不仅是为对象添加允许或拒绝 ACE，还需要同时考虑对象类默认安全描述符、父容器继承、组成员关系、属性级权限和特殊目录操作。设计权限时，应先明确管理任务，再确定目标对象、访问权、受托组和继承范围；不要用“管理用户”或“完全控制”这样的宽泛描述代替具体授权要求。

本章介绍的权限管理重点包括：

- **对象与属性权限**：通过 DACL、ACE、访问掩码和对象 GUID，控制谁可以读取、修改、创建或删除目录对象及其属性。
- **继承与默认安全描述符**：理解对象类默认权限、父容器继承和对象自身显式 ACE 的来源，检查对象的实际 DACL，而不是只依据父 OU 的权限界面推断。
- **权限组与委派设计**：将权限授予职责清晰的安全组，按需要使用角色组嵌套权限组，并记录每项授权的业务目的和撤销方式。
- **审核**：通过 SACL 指定需要记录的访问，再启用匹配的高级审核策略。读取访问与目录更改使用不同的审核类别，事件也会记录在执行操作的域控制器上。
- **AdminSDHolder 与受保护对象**：AdminSDHolder 保存权限模板，SDProp 定期维护受保护对象的安全描述符。移出受保护组不会自动恢复对象的 DACL 继承。
- **动态访问控制（DAC）**：把用户声明、设备身份和资源属性纳入文件访问条件。声明类型、资源属性、中央访问规则和中央访问策略各自承担不同职责；中央访问策略需要发布到文件服务器并应用到目标文件夹。

合理的权限方案应当让每项授权都有明确的责任主体、具体的操作范围和可追踪的变更记录。审核则应围绕需要回答的安全问题设计，明确要记录的对象、属性、主体和操作，不应无差别地记录整个目录树的所有活动。



---

## 第 17 章 设计和实现架构扩展

Active Directory 的架构（Schema）定义目录中可以创建哪些对象，以及每类对象可以包含哪些属性。用户、组、计算机等对象类，以及它们的名称、邮箱、电话号码和组成员关系等属性，都由架构定义。应用程序若需要在 AD 中保存默认架构没有提供的数据，就需要评估是否扩展架构。

架构扩展不是简单地“增加一个字段”。架构对象在林范围内共享，并通过目录复制传播；新建的类和属性会成为林架构的一部分，供该林中的域和应用程序共同使用。因此，设计阶段必须考虑数据语义、属性语法、对象类关系、唯一标识符、复制范围和长期兼容性。

进行架构扩展时，需要牢记以下原则：

- **先检查现有架构**：确认是否已有语义相符的类或属性。不要仅为了获得更合适的显示名称，就创建重复字段或改变系统属性的用途。
- **谨慎设计新对象**：属性的语法、取值范围、是否多值、是否允许索引，以及是否加入全局编录部分属性集，都会影响后续应用和目录运行。
- **将架构变更视为长期承诺**：架构对象不能像普通目录对象一样删除。Windows Server 2003 及更高版本允许将部分架构对象标记为失效（Defunct），但这不等于从架构数据库中彻底删除；已经部署的应用和数据仍需迁移与清理。
- **评估复制与应用依赖**：架构修改会复制到林中的域控制器。将属性加入全局编录部分属性集，还会影响 GC 保存和复制的数据。

本章先讨论架构扩展前的数据建模和治理，再介绍如何创建类与属性、如何使用 LDIF 导入扩展，以及如何处理架构冲突和失效对象。示例以新增通用类和扩展用户对象为主。

> **前置知识**：本章会直接使用 Schema、Class、Attribute、OID、Schema Master 和部分属性集等概念。若对架构分区、类继承和属性定义还不熟悉，请先复习第 5 章。

### 17.1 在组织中指定负责人

架构扩展涉及两类需要明确的责任：OID 命名空间管理，以及 AD 架构变更管理。组织可以由同一团队承担这两项工作，但必须明确谁负责分配标识符、谁审批架构设计，以及谁负责在生产林中实施变更。

**OID 管理职责**

对象标识符（Object Identifier，OID）是用于唯一标识架构类、属性及其他目录定义的数字标识。组织应为自己的架构扩展规划一段专用 OID 命名空间，并维护分配记录。OID 管理员负责：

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

架构修改通常要求执行账户具有 Schema Admins 所需权限，并且变更必须由 Schema Master 处理。生产环境不应长期保留不必要的 Schema Admins 成员；完成变更后，应按组织的特权账户管理流程撤销临时授权。

**向应用供应商交付架构扩展**

如果软件产品需要修改客户的 AD 架构，供应商应随安装包提供完整的架构变更清单，说明将创建或修改哪些类和属性、每项变更的用途、OID、语法、默认值和兼容性要求。最好同时提供 LDIF 文件，使客户可以在导入前审查具体内容，并纳入自己的架构变更审批流程。

不要让安装程序在没有明确说明的情况下直接修改客户林架构。架构是林级共享定义，客户需要知道变更内容、执行账户要求、复制影响，以及卸载软件后哪些架构对象和数据仍会保留。

OID 管理员与 AD 架构管理员可以由同一人或团队担任。关键不在于岗位数量，而在于每个 OID 都有唯一分配记录，每次架构修改都有明确的设计责任、审批和实施记录。

### 17.2 更改架构前的考量

修改架构之前，先确定要保存的数据、使用这些数据的系统，以及数据需要在哪些目录范围内可见。架构扩展会影响整个林的目录定义，而数据值会按照所在命名上下文的复制拓扑传播。因此，不能只因为某个应用需要一个新字段，就立即创建属性。

#### 设计数据

首先列出应用真正需要保存的数据，并为每项数据明确：

- 数据代表什么，采用什么业务定义；
- 由哪个系统创建和维护；
- 哪些用户、计算机或应用程序需要读取或修改；
- 数据是否敏感，是否适合存入 AD；
- 数据更新频率和预期规模；
- 需要在哪些域、DC 或全局编录中查询。

例如，办公地点、电话号码和部门信息通常适合放在用户对象中，因为这些数据需要被身份验证、地址簿和目录查询使用。鞋码、衬衫尺码或其他与目录身份管理无关的数据，即使技术上可以创建属性，也不代表应当放入 AD。

**数据放在哪里，会决定它的复制范围。**

- 域命名上下文中的对象和属性值会复制到该域的域控制器。
- 如果某个属性被加入全局编录的部分属性集（Partial Attribute Set，PAS），该属性值还会复制到林中的全局编录服务器，供跨域搜索使用。
- 应用程序分区只复制到加入该分区复制范围的 DC。
- AD LDS 实例和 SQL Server 等独立数据存储可以避免把与目录身份无关的数据放入 AD DS 林。

因此，不能笼统地说“添加一个属性就会复制到林中的所有 DC”。应区分属性定义在 Schema NC 中的林级复制，以及属性值所在对象的域命名上下文复制；是否进入 GC，则取决于该属性是否属于 PAS。

数据量和更新频率同样重要。把大量频繁变化的业务数据放进域命名上下文，会增加 DC 之间的复制负载；把不需要跨域查询的属性加入 PAS，则会增加 GC 的存储和复制成本。架构设计时，应根据查询需求决定是否将属性加入 PAS，而不是默认所有新属性都应进入全局编录。

对于敏感数据，还要考虑目录复制和高权限读取边界。AD DS 的复制会把数据传播到相关 DC，不能把“用户界面隐藏属性”当作数据隔离。若数据只供某个应用使用，或需要更严格的数据访问与保留控制，AD LDS、应用数据库或其他专用存储可能更合适。

#### 是否真的需要修改架构

发现某个业务字段没有对应的 AD 属性时，先检查现有架构中是否已有语义相符的属性。判断标准不是属性名称看起来是否合适，而是它的定义、语法、取值范围和预期用途是否与业务数据一致。

例如，组织需要保存员工编号，应先检查用户类现有属性中是否有专门用于员工标识的字段。若现有属性的语义、格式和应用兼容性均符合要求，就可以直接使用；若只是名称相似，但属性有其他系统用途或格式限制，则不能为了省去架构扩展而强行复用。

原书以大学保存 UCAS 编号为例：当时学校评估后选择了语义接近的现有属性，而不是创建一个新的 `UCAS-Number` 属性。这个例子说明，复用现有属性可以避免不必要的架构对象，但前提是数据定义确实匹配。不要把基础架构属性当成任意可用的空字段；操作系统、Exchange 或其他目录应用可能依赖其原始语义。

如果林中已安装 Exchange，架构中还可能包含 `extensionAttribute1`、`extensionAttribute2` 等扩展属性。它们常被 Exchange 和组织内部应用用于存放自定义业务信息，但并不是可以不经评估随意占用的通用空白字段。使用前应检查现有 Exchange 配置、同步规则、地址簿策略和其他应用是否已经依赖这些属性。没有部署 Exchange 架构扩展的林，也不能假定这些属性一定存在。

当需要保存大量结构化数据、需要定义新的对象类型，或现有属性无法准确表达业务语义时，才应认真考虑创建新的类和属性。不要为了给一个现有字段换个更漂亮的名称而扩展架构。

#### 从全局角度进行设计

如果确认需要扩展架构，应把所有相关类和属性作为一个整体的数据模型设计，而不是每出现一个需求就单独添加一个字段。对每个新类和属性，至少回答以下问题：

- **是否已经存在等价定义？** 检查默认架构和已有第三方扩展，避免重复创建。
- **数据语义是否稳定？** 明确属性的业务含义、语法、长度、范围、是否多值，以及是否允许空值。
- **属性应属于哪个类？** 如果这些属性只适用于某一类对象，应考虑新建结构化类或辅助类，而不是把它们全部加入过于宽泛的基础类。
- **是否需要继承？** 多个对象类共享一组属性时，可以考虑辅助类（Auxiliary Class）；但应评估它对目标对象类和现有应用的影响。
- **是否需要索引或加入 PAS？** 只有在查询模式确实需要时才启用索引或全局编录复制。索引和 PAS 都会增加目录维护成本。
- **管理工具能否使用新属性？** 新属性不会自动出现在 ADUC 或其他管理界面中。应用程序、脚本、同步工具和自定义管理界面都需要知道该属性的 LDAP Display Name、语法和用途。
- **变更会影响谁？** 评估其他域、应用团队、身份同步系统、第三方产品和未来升级的兼容性。

属性语法是架构设计中的重要决定。创建后，不能像修改普通业务配置那样随意把属性从一种语法改成另一种语法。例如，字符串属性和整数属性的存储、比较和应用程序处理方式不同。若最初定义为不区分大小写的字符串，后来业务要求区分大小写，通常需要创建新属性、迁移数据并更新依赖应用，而不是直接改变既有属性的语法。

如果某项数据只适用于少数特定对象，可以考虑使用辅助类把相关属性作为一组加入对象，而不是将所有自定义属性都塞进 User 或 Computer 等基础类。这样可以让数据模型表达对象实际具备的扩展能力，也便于后续应用识别。

架构扩展还必须考虑管理工具。即使新属性已经成功写入用户对象，ADUC 也不会自动为它生成属性页或编辑控件。需要使用该属性的应用程序必须显式支持它，或由组织提供相应的管理工具和预配流程。

#### 选择合理的命名前缀

自定义架构对象的名称必须避免与 Microsoft 或其他供应商的对象发生冲突。为属性和类使用组织专属前缀，是区分不同来源的基本方法。

例如，组织可以使用 `Contoso` 作为前缀，创建 `contosoEmployeeCategory`、`contosoAssetOwner` 等属性。不要只使用 `custom1`、`attribute2` 这样的通用名称，因为其他软件供应商可能采用相同名称。

如果两个供应商在同一个林中创建同名属性，AD 无法同时保留两个同名架构定义。冲突可能导致应用安装失败，或迫使组织重新设计并迁移其中一方的数据。因此，前缀应在组织或产品范围内唯一，并与 OID 分配记录一起维护。

此外，不要修改 Microsoft 定义的默认系统属性的名称、语法或原始用途。向现有类添加自定义属性与改变现有属性定义是两种不同操作；前者通常是架构扩展的常见方式，后者会破坏系统或应用程序对原有属性语义的依赖。

### 17.3 创建架构扩展

确定需要扩展架构后，下一步是把设计转换成可审查、可重复执行的变更。AD DS 提供多种修改架构的方式，常见方法包括：

- **Active Directory Schema MMC 管理单元**：以图形界面创建和修改类、属性，适合在开发林中探索和设计。
- **LDIF 文件**：以文本形式描述要添加或修改的目录对象，便于审查、版本管理、归档和在不同环境中重复实施。
- **ADSI / LDAP 程序接口**：由脚本或应用程序通过 LDAP 操作直接创建和修改架构对象，适合自动化部署，但必须清楚记录实际执行的变更。

生产环境的架构修改应当能够被审查和追踪。LDIF 的优势在于它是可读的文本文件，管理员可以在导入前检查每个类和属性的定义、OID、语法和必需字段，也可以把变更文件纳入代码仓库和审批流程。不要让供应商安装程序在没有清单和审批的情况下静默修改林架构。

一种常见的工作方式是：先在开发林或 AD LDS 测试实例中设计类和属性，再使用 LDIFDE 或 AD Schema Analyzer 导出架构变更，最后由生产环境的架构管理员审查并导入。这样可以把“设计和试验”与“修改生产林”分开，降低直接在生产架构中试错的风险。

无论采用哪种方式，架构修改最终都由 Schema Master 协调，并受到 Schema Admins 权限和目录服务校验规则约束。导入 LDIF 并不意味着所有定义一定会被接受；每个架构对象仍必须满足必需属性、OID 唯一性、语法组合和类关系等要求。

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

每台域控制器都会在内存中维护架构缓存。目录服务在创建或修改对象时，需要根据架构检查对象类、属性、语法、必需属性和允许属性等规则。如果每次目录操作都重新读取并解析 Schema Naming Context 中的全部定义，成本会很高，因此 DC 会把架构定义加载到内存中供目录服务快速使用。

架构缓存来源于该 DC 本地数据库中的 Schema Naming Context。缓存包含目录服务解释类和属性定义所需的信息，并提供按 OID、LDAP Display Name 等标识查找架构对象的能力。它不是一个供管理员独立编辑的目录分区，也不是另一个需要单独复制的架构副本；真正参与林范围复制的是 Schema NC 中的架构对象。

**为什么架构修改后不会立即在每台 DC 上生效？**

架构更新首先由 Schema Master 处理，随后 Schema NC 的更改通过正常目录复制传播到其他 DC。每台 DC 收到更新后，还要更新自己的内存架构缓存。因此，需要区分两个时间点：

1. **架构对象已写入并复制到某台 DC**：该 DC 的 Schema NC 已包含新定义。
2. **该 DC 的内存缓存已刷新**：目录服务开始使用新定义执行对象创建和属性验证。

Microsoft 文档说明，架构缓存会在最后一次架构更改后的五分钟自动刷新；如果五分钟窗口内又发生新的架构修改，计时会重新开始。因此，刚刚创建的属性或类可能已经存在于 Schema NC，但目录服务在缓存刷新前还不能按新定义使用它。

如果应用程序必须立即使用刚创建的架构定义，可以对目标 DC 的 RootDSE（空 DN）执行 `schemaUpdateNow` 操作。该操作会立即重新加载该 DC 的架构缓存；它不会代替 Schema NC 复制，也不会让其他 DC 的缓存同时刷新。需要在其他 DC 上立即使用新定义时，应先确认 Schema NC 已复制到该 DC，再对该 DC 执行缓存刷新。

LDIF 操作示例：

```ldif
dn:
changetype: modify
add: schemaUpdateNow
schemaUpdateNow: 1
-
```

执行该操作需要对相应 DC 的 `nTDSDSA` 对象或 Schema NC 根对象拥有 `Update-Schema-Cache` 控制访问权。操作成功返回后，该 DC 的内存架构缓存已重新加载；若操作返回错误，应先处理权限或目录服务错误，不能继续假定新定义已可用。

在 LDIF 中创建类或修改类的 `mayContain`、`mustContain` 等属性时，如果引用的是新属性的 LDAP Display Name，目标 DC 必须能够在架构缓存中解析该名称。如果使用属性的 OID 作为引用，系统可以直接识别其标识，但这不意味着新架构定义已经在该 DC 的缓存中生效。对实际创建对象或写入属性的操作，仍应确认目标 DC 已完成 Schema NC 复制和缓存刷新。

参考：[Microsoft Learn：Updating the Schema Cache](https://learn.microsoft.com/en-us/windows/win32/ad/updating-the-schema-cache)、[MS-ADTS：schemaUpdateNow](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1c672104-f8c2-45f5-889f-f7738dcb8356)。

#### Schema Master FSMO

Schema Master 是林范围的 FSMO 角色。一个林中只有一个 Schema Master，负责处理 Schema Naming Context 的架构更新。其他 DC 不能各自独立提交架构更改；当架构更新请求到达非角色持有者时，目录服务会将请求引导到当前 Schema Master。

部署新林时，第一台域控制器最初持有 Schema Master 角色。之后可以将角色正常转移到林中的另一台适用 DC。转移角色不会移动或复制架构数据本身；架构对象仍然通过 Schema NC 的目录复制传播。FSMO 角色只决定哪台 DC 有权处理新的架构更新。

**如何查找当前 Schema Master**

可以使用以下 PowerShell 命令查看当前林的 Schema Master：

```powershell
Get-ADForest | Select-Object SchemaMaster
```

也可以通过 RootDSE 和 Schema 容器上的 `fSMORoleOwner` 属性定位角色持有者。该属性引用持有角色的 DC 的 NTDS Settings 对象。

**正常转移 Schema Master**

计划维护或替换角色持有者时，应使用正常转移（Transfer），而不是 Seize。可以使用 Active Directory Schema MMC 管理单元，也可以使用 PowerShell：

```powershell
Move-ADDirectoryServerOperationMasterRole -Identity "DC02" -OperationMasterRole SchemaMaster
```

其中 `DC02` 是准备接管角色的目标域控制器。执行前应确认目标 DC 是可写 DC、复制健康，并且能够正常访问 Schema NC。转移成功后，使用 `Get-ADForest` 再次确认角色持有者。

**Schema Master 故障时的角色夺取**

如果原 Schema Master 永久损坏或无法恢复，才需要在另一台 DC 上夺取（Seize）角色。夺取意味着管理操作将角色所有权强制转移到新 DC；如果旧 DC 随后重新上线，不能让它继续以旧角色持有者身份参与运行，必须按 FSMO 夺取后的恢复要求处理，通常需要清理或重新安装旧服务器的目录服务角色。

Schema Master 不需要持续在线才能处理普通 LDAP 读写和已经存在的目录对象。它必须在执行架构更新时可用。若没有架构变更计划，角色持有者短暂离线通常不会阻止日常域身份验证和普通目录操作。

参考：[Microsoft Learn：Active Directory FSMO Roles](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-roles)、[Microsoft Learn：View and Transfer FSMO Roles](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/view-transfer-fsmo-roles)、[Microsoft Learn：Schema Master FSMO Role](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/f15ace51-4dc7-478c-8a7a-86ecc3c00914)。

#### 使用 LDIF 扩展架构

扩展 Active Directory 架构最常用的方法之一是使用 LDAP 数据交换格式（LDAP Data Interchange Format，LDIF）。LDIF 在 RFC 2849 中定义，使用人类可读的文本文件表示目录数据。管理员既可以使用 LDIF 导出 Active Directory 中的数据，也可以通过 LDIF 添加、修改或删除目录数据。

Windows Server 自带的 `ldifde` 程序可以导入和导出 LDIF 文件。要导入 LDIF 文件，可以运行：

~~~
C:\> ldifde -v -i -f import.ldf
~~~

其中，`import.ldf` 是要导入的 LDIF 文件名。

LDIF 文件由一个或多个条目组成，每个条目描述要添加、修改、重命名或删除的目录对象。每个条目以对象的 DN 开始，随后通过 `changetype` 指定操作类型。下面的示例在 Users 容器中创建一个启用安全功能的全局组：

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



使用 LDIF 创建可移植的架构扩展也很方便。只需在 LDIF 文件中添加或修改所需的 `classSchema` 和 `attributeSchema` 对象，管理员就可以使用 Windows 自带的 `ldifde` 或其他 LDIF 客户端将其导入 Active Directory。

下面的 LDIF 示例会创建一个属性，以及一个包含该属性的辅助类：

~~~
dn: cn=myCorp-ITUserBuilding,cn=schema,cn=configuration,dc=X
changetype: add
attributeID: 1.2.3.4.111.1
attributeSyntax: 2.5.5.1
oMSyntax: 127
isSingleValued: TRUE
lDAPDisplayName: myCorp-ITUserBuilding
objectClass: attributeSchema

dn:
changetype: modify
add: schemaUpdateNow
schemaUpdateNow: 1
-

dn: cn=myCorp-ITUser,cn=schema,cn=configuration,dc=X
changetype: add
objectclass: classSchema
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

导入这个示例前，需要将占位符 DN 替换为实际的架构命名上下文（Schema Naming Context，Schema NC）的 DN。可以使用 `ldifde` 的 `-c` 开关和宏扩展功能完成替换：

~~~
C:\> ldifde -i -f schema-extension.ldf -c "cn=schema,cn=configuration,dc=x" "#schemaNamingContext"
~~~

前面已经提到，创建 `attributeSchema` 和 `classSchema` 对象时，必须提供所有必需属性，而且创建顺序也很重要。由于新类需要引用新属性，因此必须先创建属性。

此外，在通过 `lDAPDisplayName` 引用新属性之前，还需要刷新架构缓存。否则，系统可能无法根据名称查找到新属性。为此，需要对 RootDSE（空 DN）执行修改操作，并写入 `schemaUpdateNow` 属性。

> **注意**：如果在 `myCorp-ITUser` 类的 `mayContain` 属性中直接使用属性 OID `1.2.3.4.111.1`，而不是使用 `lDAPDisplayName` 值 `myCorp-ITUserBuilding`，就可以跳过创建属性后的架构缓存刷新。因为使用 OID 时，系统不需要通过名称查找属性。

使用 LDIF 实施架构扩展有两个主要优势。首先，LDIF 是人类可读且语法明确的格式，管理员可以审查实际将要执行的操作。如果使用管理员无法查看源代码的程序进行修改，就很难了解其具体变更。其次，LDIF 文件本身也可以作为架构扩展的文档。由于它只是文本文件，架构管理员可以将其归档，以便以后准确查看某个应用程序曾经实施过哪些修改。

#### 修改架构时系统执行的检查

创建新的类或属性时，Active Directory 会执行一系列检查，以确认架构数据有效。表 17-1 列出了创建属性时系统执行的检查，表 17-2 列出了创建类时执行的检查。

表 17-1. 创建新属性时需要关注的主要检查

| 属性 | 检查内容 |
| --- | --- |
| `lDAPDisplayName` | 必须在架构中唯一，并符合 LDAP Display Name 的命名规则。 |
| `attributeID` | 对应的属性 OID 必须唯一，不能与已有属性或类的 OID 冲突。 |
| `mAPIID` | 如果设置，必须符合 MAPI 属性标识的分配要求，不能与已有定义冲突。 |
| `schemaIDGUID` | 必须唯一，用于标识该架构属性。 |
| `attributeSyntax` 与 `oMSyntax` | 两者必须是协议定义中允许的有效组合；不能任意搭配。某些语法还要求设置 `oMObjectClass`。 |
| `rangeLower`、`rangeUpper` | 若同时设置，范围下限必须小于上限；范围值还必须与属性语法兼容。 |
| `linkID` | 用于定义链接属性。链接 ID 必须遵循偶数/奇数配对规则，反向链接必须对应有效的正向链接，且链接 ID 不能与已有链接冲突。 |
| `searchFlags` | 是多个位标志的组合，控制索引、ANR、机密属性等行为。设置某一标志前必须确认该属性语法和架构类别满足相应要求。 |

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
| `mustContain` | 引用一个或多个已存在的 `attributeSchema` 属性，定义该类实例必须包含的属性。 |
| `systemMustContain` | 由系统维护的必需属性列表，引用的是属性定义。 |
| `auxiliaryClass` | 引用已存在的辅助类（Auxiliary Class）定义；被引用类的 `objectClassCategory` 必须为 `3`。 |
| `systemAuxiliaryClass` | 由系统维护的辅助类列表；被引用类必须是辅助类。 |
| `possSuperiors` | 引用允许作为该类对象父容器的结构类或 88 类；被引用类的 `objectClassCategory` 必须为 `1`（Structural）或 `0`（88-class）。 |
| `systemPossSuperiors` | 由系统维护的允许父类列表；被引用类必须符合结构类或 88 类的要求。 |

这里有一个特别容易混淆的地方：`mayContain`、`mustContain` 描述的是**属性**，而 `auxiliaryClass`、`possSuperiors` 描述的是**类**。前者决定对象实例可以或必须具有哪些属性；后者决定类之间如何组合，以及哪些类的对象可以作为当前对象的父容器。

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

解除类定义中的引用后，还要迁移或清理现有对象上的属性值。完成这些工作，才能将属性标记为失效。

**使类失效前**

类仍被其他活动类引用时，也不能直接失效。需要检查：

- 是否仍被其他类的 `subClassOf` 引用；
- 是否仍被其他类的 `auxiliaryClass` 或 `systemAuxiliaryClass` 引用；
- 是否仍被其他类的 `possSuperiors` 或 `systemPossSuperiors` 引用；
- 目录中是否仍存在该类的对象实例；
- 应用程序是否仍依赖该类创建、查询或识别对象。

解除活动类之间的引用后，还要迁移或删除该类的现有对象实例，再执行失效操作。

**失效后的状态**

失效对象仍保留在 Schema NC 中，其 OID、LDAP Display Name 和架构对象 DN 也继续存在。目录服务不再允许使用失效类创建新实例，也不允许向对象写入失效属性；但管理员仍可以查询相关架构对象，并查找、迁移或删除遗留实例和属性值。

例如，将自定义属性 `contosoEmployeeCode` 标记为失效后，已有用户对象中的该属性值不会自动消失。管理员需要先查询保存该属性的对象，迁移或清理这些值。对于失效类，原有对象实例也仍留在目录中，需要按应用迁移方案处理。

因此，停用某个应用时，应先迁移数据并更新依赖该类或属性的应用程序，再检查目录中是否还存在相关引用和对象实例，最后执行失效操作。

**重新启用失效对象**

满足架构验证规则时，可以将 `isDefunct` 改回 `FALSE`，重新启用该定义。重新启用时，目录服务会重新检查架构对象定义及其依赖关系。重新启用只恢复定义的可用状态，不会自动恢复已经迁移或删除的数据，也不会修复应用程序配置。

架构对象失效或重新启用后，变更需要通过 Schema NC 复制传播，各 DC 还要更新自己的架构缓存。若要在某台 DC 上立即使用变更，应先确认该 DC 已收到 Schema NC 更新，再按前文介绍的方法刷新该 DC 的架构缓存。

**架构标识的后续处理**

失效对象仍保留原来的 OID、LDAP Display Name 和对象 DN，这些标识不会因失效而自动空出来。后续新增类或属性时，应为新定义分配新的 OID 和名称，并在架构记录中保留旧定义的信息。

在 AD Schema MMC 中，可以通过“视图”→“失效对象”显示已失效的类和属性，查看历史架构扩展及其迁移情况。

参考：[Microsoft Learn：Defunct Schema Objects](https://learn.microsoft.com/en-us/windows/win32/ad/defunct-schema-objects)、[MS-ADTS：Schema Object Constraints](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/)。

#### 缓解架构冲突

架构冲突通常发生在不同供应商或内部团队为类、属性分配了重复的标识符，或创建了重复的 LDAP Display Name。最严重的情况之一，是第三方扩展错误地使用了不属于自己的 OID 命名空间。导入时，目录服务会检查当前架构中的唯一性；但某些冲突只有在以后安装 Microsoft 架构更新或运行 `adprep` 时才会暴露。

**为什么 OID 冲突会影响后续升级？**

架构对象使用 OID 作为稳定标识。Microsoft 发布新版本 Windows Server 时，`adprep` 会向现有林导入该版本需要的架构定义。如果林中已有第三方对象占用了 Microsoft 后续版本要使用的 OID，升级过程就无法把新的定义作为独立架构对象加入林中。结果可能是架构准备失败，域控制器升级或新版本域控制器部署也就无法按计划继续。

因此，自定义架构扩展必须使用组织自己获得并管理的 OID 命名空间，并维护完整的 OID 分配记录。不能从网上随意复制一段 OID，也不能因为某个编号当前没有出现在自己的林中，就推断它属于组织。

**adprep 的 LDIF 签名**

从 Windows Server 2008 开始，Microsoft 对随 Windows Server 提供的架构更新文件增加了数字签名验证机制。架构更新使用配套的编录文件（Catalog File）验证文件来源和完整性。管理员不应直接编辑 Microsoft 提供的架构 LDIF 来删除冲突条目或绕过验证；这样会破坏签名验证，也会使林中的架构偏离 Microsoft 发布的标准定义。

 参数用于指定验证 Microsoft 签名架构 LDIF 时使用的配套编录文件。该参数属于 Microsoft 架构更新包的签名验证流程，不是导入普通自定义 LDIF 扩展时必须使用的通用参数，也不是解决 OID 冲突的开关。

**发现冲突后的处理顺序**

如果架构升级因自定义对象与 Microsoft 定义冲突而失败，应先根据 `adprep` 输出和架构对象信息确认冲突的 OID、LDAP Display Name 及对象类型，再制定迁移方案。处理顺序如下：

1. **备份并记录现状**：备份系统状态，导出冲突架构对象及其引用关系，记录相关对象实例和属性值。
2. **确认依赖关系**：检查冲突属性是否被活动类引用、是否被加入 PAS、是否被应用程序或同步系统使用；检查冲突类是否仍有实例或被其他类继承、引用。
3. **迁移数据和应用依赖**：为替代定义分配组织自己的新 OID 和唯一 LDAP Display Name，创建新属性或类，并更新应用程序、脚本、同步规则和管理工具。
4. **迁移现有对象数据**：把旧属性值迁移到新属性；若冲突涉及类，则按新类定义创建或迁移对象实例，并验证查询和应用功能。
5. **解除旧定义引用并标记失效**：移除活动类对旧定义的引用，清理旧属性值或旧类实例，确认满足失效条件后再将旧架构对象标记为 Defunct。
6. **重新执行架构准备**：确认新旧定义及依赖关系符合架构约束后，再按 Microsoft 支持的流程运行对应版本的 `adprep`。

不能把“标记失效”当作自动修复冲突的快捷操作。失效对象仍保留在架构中，其 OID 和名称也不会自动释放；具体如何处理冲突，必须依据冲突类型和 Microsoft 的架构升级错误信息制定方案。涉及 Microsoft 保留 OID 或系统架构对象时，应使用 Microsoft 支持的修复指导，不要自行重命名或重新分配系统定义。

参考：[Microsoft Learn：Prepare a Forest for a Windows Server Domain Controller](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/upgrade-domain-controllers)、[Microsoft Learn：Adprep](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/adprep)、[RFC 2849：LDAP Data Interchange Format](https://www.rfc-editor.org/rfc/rfc2849)。


### 17.4 本章小结

Active Directory 架构定义了林中可以创建的对象类、属性及其相互关系。扩展架构能够让目录保存组织和应用程序需要的数据，但这类变更会成为林级架构的一部分，并通过 Schema NC 复制到林中的域控制器。因此，架构扩展必须经过需求评估、数据建模、OID 分配、兼容性审查和变更审批。

本章介绍了架构扩展的主要工作：

- **确定数据是否适合存入 AD**：先检查现有类和属性，再决定是否创建新的架构定义；同时评估数据敏感性、更新频率、复制范围和 GC 查询需求。
- **设计类和属性**：明确 OID、LDAP Display Name、属性语法、取值范围、多值性、索引和 PAS 设置；需要让多个对象类共享属性时，评估辅助类的适用性。
- **实施架构变更**：使用 Schema MMC、LDIF 或 LDAP 接口创建架构对象，并由当前 Schema Master 协调更新。
- **理解架构缓存**：区分 Schema NC 的目录复制与各 DC 的内存缓存刷新；`schemaUpdateNow` 只刷新执行该操作的 DC。
- **管理失效对象**：将类或属性标记为 Defunct 后，目录服务不再允许用该定义创建新对象或写入属性值；Schema NC 中仍保留原定义，现有对象和属性值需要另行迁移或清理。
- **处理架构冲突**：使用组织分配的 OID，维护架构清单；发生冲突时先确认依赖并迁移数据，再按支持的流程处理旧定义和架构升级。

架构扩展的目标不是尽可能增加属性，而是建立稳定、语义明确、可供应用程序长期使用的数据模型。每项变更都应有明确的所有者、用途、依赖关系和维护记录。架构对象一旦进入生产林，就应按长期基础设施管理，而不是当作可以随时删除的临时配置。

---

## 第 18 章 备份、恢复和维护

Active Directory 的日常运行依赖多个域控制器、目录复制、DNS 和 SYSVOL 等组件。单台域控制器故障并不一定意味着整个域不可用，但目录数据损坏、误删对象、复制异常或 FSMO 角色持有者永久丢失，都可能影响身份验证和目录管理。发生故障时，临时寻找恢复方法往往会扩大影响，因此组织应提前制定并演练备份与恢复流程。

本章介绍如何备份域控制器的系统状态，如何根据故障范围选择重建、非权威还原或权威还原，如何使用 Active Directory 回收站恢复已删除对象，以及如何处理 FSMO 角色故障。最后还会介绍可重启的目录服务、数据库维护和其他预防性维护操作。重点是理解不同恢复方式的适用场景，避免把单台 DC 恢复、对象恢复和整个林恢复混为一谈。

### 18.1. 备份 Active Directory

Active Directory Domain Services（AD DS）不是一组可以随意复制的普通文件，而是一个依靠多个域控制器（Domain Controller，DC）共同维护的分布式目录服务。域控制器之间通过复制保持目录数据一致。因此，备份必须使用受支持的系统状态备份（System State Backup）或经过验证、支持 AD DS 的备份方案，不能简单地复制 `ntds.dit`、事务日志，或把虚拟机磁盘镜像当成常规目录备份。

#### 为什么要备份系统状态

系统状态备份包含恢复 Windows Server 关键系统组件所需的数据。对于域控制器，重点包括：

- **AD DS 数据库与事务日志**：包括目录对象、属性及其复制元数据。
- **SYSVOL**：保存组策略模板（GPT）、登录脚本等需要在域控制器之间复制的文件。
- **注册表与启动相关组件**：恢复系统配置和启动所需的信息。
- **其他受保护的系统组件**：具体内容取决于 Windows Server 版本及服务器安装的角色，例如是否同时运行证书服务。

系统状态备份可以在 AD DS 正常运行时执行。Windows Server Backup 使用卷影复制服务（Volume Shadow Copy Service，VSS）协调备份过程，以便在服务运行期间获得一致的备份数据。

> **核心区别**：系统状态备份保存的是一组可用于恢复域控制器的系统组件，不等于只备份 `ntds.dit`。恢复域控制器时，也不能只把数据库文件复制回原目录。

#### 使用 Windows Server Backup 或 wbadmin

Windows Server Backup 可以通过图形界面执行系统状态备份；在自动化环境中，也可以使用 `wbadmin`。下面的示例将系统状态备份保存到独立的 E: 卷：

~~~powershell
PS C:\> wbadmin start systemstatebackup -backupTarget:E:
~~~

执行该命令时，需要使用提升权限的命令提示符。执行账户必须属于 Administrators 或 Backup Operators 组，或拥有等效的委派权限。备份完成后，可以列出可用备份版本：

~~~powershell
PS C:\> wbadmin get versions -backupTarget:E:
~~~

输出中包含备份时间和版本标识。恢复时需要使用对应的版本标识，因此应将备份时间、目标位置和执行结果纳入备份记录。

备份目标不应只保存在被保护的域控制器本机。生产环境应将备份存放在独立存储或受控的远程备份位置，并限制能够读取、删除或覆盖备份的账户。域控制器备份本身包含高度敏感的目录数据，应按特权凭据材料保护。

#### 备份计划与恢复边界

备份计划应覆盖林中的每个域，并明确哪些域控制器可以作为恢复目标。仅仅看到备份任务显示“成功”并不足够；还应定期验证备份可读取、版本可识别，并在隔离实验环境中演练恢复流程。

还需要关注已删除对象的保留期限。AD DS 会保留删除状态一段时间，以便删除操作复制到其他域控制器。如果恢复的备份过旧，可能重新引入已经在其他域控制器上清理的对象，形成残留对象（Lingering Objects）或复制一致性问题。因此，不应机械地使用“60 天”或“180 天”作为所有林的统一判断值；应检查当前林实际配置，并遵循适用于当前 Windows Server 版本的林恢复指南。

可以通过 Active Directory PowerShell 模块检查目录服务对象上的相关属性：

~~~powershell
PS C:\> $directoryServiceDN = "CN=Directory Service,CN=Windows NT,CN=Services,CN=Configuration,DC=corp,DC=example"
PS C:\> Get-ADObject -Identity $directoryServiceDN -Properties tombstoneLifetime,msDS-DeletedObjectLifetime |
    Select-Object DistinguishedName,tombstoneLifetime,msDS-DeletedObjectLifetime
~~~

其中，`tombstoneLifetime` 与 `msDS-DeletedObjectLifetime` 共同决定删除对象在目录中的保留阶段。它们不是备份保留策略的替代品，但会影响旧备份是否适合用于恢复。恢复前必须确认备份时间、林内复制状态和删除对象保留配置。

**建议将备份、恢复和验证作为一个完整流程管理：**

1. 定期创建系统状态备份，并将备份存放在独立、受控的存储位置。
2. 记录备份版本、所属域控制器、所在域和备份时间。
3. 监控 AD DS 复制与 SYSVOL 复制健康状况，避免把已经损坏或不一致的状态当作可信备份源。
4. 定期在隔离环境中演练恢复，并确认恢复后的域控制器能够正常启动、完成复制及提供目录服务。

参考：[Microsoft Learn：Back up the System State data](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-backing-up-system-state)、[wbadmin start systemstatebackup](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wbadmin-start-systemstatebackup)。

### 18.2 还原域控制器

域控制器发生故障时，不应立即假设必须从备份恢复。首先要判断：域中是否还有健康的域控制器？目录数据是否仍然完整？故障服务器是否持有 FSMO 角色、全局编录（Global Catalog，GC）或 DNS 服务？其他业务系统是否依赖这台 DC？

如果域中还有健康的 DC，通常可以通过重新部署一台服务器并将其提升为域控制器来恢复冗余。只有当需要保留故障 DC 的本地状态、无法通过重新部署满足恢复目标，或正在执行专门的灾难恢复计划时，才考虑从系统状态备份恢复。

#### 先判断故障影响

排查时重点确认以下信息：

- **域内是否还有健康 DC**：如果只剩一台 DC，故障可能影响整个域的身份验证和目录查询。
- **FSMO 角色由谁持有**：角色持有者永久丢失时，需要评估是否转移或夺取角色。不要在原服务器仍可能恢复并重新上线时贸然夺取角色。
- **GC 与 DNS 是否仍可用**：它们会影响登录、域控制器定位、目录查询和应用程序发现服务。
- **复制是否正常**：确认其他 DC 的目录数据是否一致，不能把存在复制问题的伙伴直接视为可信恢复源。
- **SYSVOL 是否正常复制**：SYSVOL 保存组策略文件和登录脚本，其复制状态与 AD DS 数据库复制不是同一个检查项。

可以先使用以下命令了解域控制器和 FSMO 角色：

~~~powershell
PS C:\> Get-ADDomainController -Filter * |
    Select-Object HostName,Site,IsGlobalCatalog,IsReadOnly

C:\> netdom query fsmo

C:\> repadmin /replsummary
~~~

这些命令分别帮助确认 DC 清单、FSMO 角色持有者和复制概况。若复制伙伴存在严重错误，应先查明数据是否可信，再决定恢复方式。

#### 其他 DC 健康时：重建并重新提升

如果故障 DC 已经无法修复，而其他 DC 仍保存正确的目录数据，常见做法是清理故障 DC 的目录元数据，然后重建服务器并重新提升为 DC。

需要区分两种情况：

- **可以正常降级的 DC**：优先执行正常降级流程，让 AD DS 正常移除该 DC 的角色和相关目录信息。
- **永久离线、无法正常降级的 DC**：需要执行元数据清理（Metadata Cleanup），从目录复制拓扑中移除已经不存在的 DC。

在当前 Windows Server 管理工具中，可以使用 Active Directory 用户和计算机（ADUC）或 Active Directory 管理中心（ADAC）执行元数据清理。删除域控制器对象时，应明确确认该 DC 已永久脱机、不能再正常降级。受支持的 RSAT 管理工具会自动清理相关元数据。Active Directory 站点和服务中对应的 NTDS Settings 对象及服务器对象也需要检查。

只有在图形管理工具不可用或需要脚本化操作时，才考虑使用 `ntdsutil metadata cleanup`。 不需要把旧版逐级菜单操作当作现代环境的默认流程。

元数据清理完成后，确认旧 DC 不再出现在域控制器列表和站点拓扑中，并检查相关 DNS 记录。若故障 DC 持有 FSMO 角色，还必须按实际情况转移或夺取这些角色。随后重新安装服务器、配置 DNS 客户端指向健康的域 DNS，并将其提升为域控制器。

现代 Windows Server 可以使用 AD DS Deployment PowerShell 模块执行提升：

~~~powershell
PS C:\> Install-WindowsFeature AD-Domain-Services -IncludeManagementTools

PS C:\> Install-ADDSDomainController -DomainName "corp.example" -InstallDns -SiteName "Branch-Site"
~~~

执行提升前，必须确认服务器名称、静态 IP、DNS 客户端配置、站点与子网映射、时间同步和复制源都正确。提升过程中会要求设置 DSRM 密码；该密码用于目录服务还原模式下的本地维护登录，不是域用户密码。提升完成后，验证 AD DS、DNS、SYSVOL 和目录复制状态，而不是只根据向导显示成功就认定恢复完成。

#### 使用 IFM 减少新 DC 的初始复制流量

从媒体安装（Install from Media，IFM）不是一种灾难恢复模式，而是部署新 DC 时减少初始目录复制流量的方法。它适用于目录数据库较大、站点之间带宽有限，或需要通过受控介质向远程站点传送初始目录数据的场景。

IFM 媒体应从可信且健康的可写 DC 创建。它包含敏感的目录数据，必须加密传输并限制访问。为 RODC 创建的媒体与完整可写 DC 使用的媒体不同；不能把 RODC 媒体用于提升完整可写 DC。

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

IFM 只提供初始数据库内容。新 DC 完成安装后，仍然需要与复制源交换媒体创建之后发生的目录更新，才能达到当前状态。

参考：[Microsoft Learn：Clean up AD DS server metadata](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-ds-metadata-cleanup)、[Install-ADDSDomainController](https://learn.microsoft.com/en-us/powershell/module/addsdeployment/install-addsdomaincontroller)、[Active Directory Forest Recovery：Redeploy remaining DCs](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-restore-additional-dcs)。

### 18.3 还原 Active Directory



恢复 Active Directory 时，首先要分清两个层次：

- **系统状态还原（System State Restore）**：把某台 DC 的本地系统状态和 AD DS 数据恢复到备份时的状态。
- **权威还原（Authoritative Restore）**：在系统状态还原的基础上，将指定对象或子树标记为权威版本，使这些对象的更新能够复制到其他 DC。

两者不是同一个操作。系统状态还原本身不会自动撤销已经复制到其他 DC 的更改。

![按故障场景区分 AD 对象恢复、DC 恢复与新 DC 部署](./image/diagrams/ad-restore-decision.svg)

*图 18-1. 三种不同场景的处理方式。IFM 是新 DC 部署的加速方法，不是 AD 数据恢复模式。*

#### 非权威还原：让故障 DC 重新跟上健康伙伴

当一台 DC 的本地数据库损坏或状态落后，而其他 DC 仍保存正确数据时，可以使用非权威还原。恢复后的 DC 会从健康复制伙伴接收更新，使本地目录重新与域内当前状态一致。

这也意味着：如果某个对象的删除操作已经复制到其他健康 DC，那么非权威还原后，该删除操作仍会重新复制回来。非权威还原的目的不是撤销整个域中已经发生的更改，而是让恢复的 DC 重新加入一致的复制拓扑。

#### 在 DSRM 中执行系统状态还原

在恢复 AD DS 数据库之前，需要将域控制器启动到目录服务还原模式（Directory Services Restore Mode，DSRM）。DSRM 让 AD DS 离线运行，以便还原系统状态。登录时使用 DSRM 管理员账户及其密码，而不是依赖正在恢复的域身份验证服务。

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

系统状态恢复完成后，按恢复流程重启服务器并退出 DSRM 启动设置：

~~~powershell
C:\> bcdedit /deletevalue safeboot
C:\> shutdown /r /t 0
~~~

重新启动后，等待 DC 与复制伙伴同步，并检查复制、DNS、SYSVOL 和系统事件日志。不要在尚未确认复制状态之前，将这台 DC 视为健康的目录服务节点。

> **注意：AD DS 与 SYSVOL 是两条不同的恢复边界。** `wbadmin` 的 `-authsysvol` 参数用于对 SYSVOL 执行权威同步，不等于将 AD DS 中的用户、组或 OU 对象标记为权威。SYSVOL 当前使用 DFS Replication（DFSR）时，应遵循对应的 DFSR 权威或非权威同步流程。

#### 权威还原：让指定对象重新传播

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

应尽可能选择最小的恢复范围。权威还原一个 OU 子树时，该子树中的其他对象和属性也会回到备份时的状态；备份创建后对这些对象所做的合法修改可能因此丢失。不要为了恢复一个用户，就不加区分地对整个域执行权威还原。

执行权威还原时，`ntdsutil` 会提高目标对象的版本号，使其在后续复制中优先于其他 DC 上的对应对象。对于涉及链接属性（Linked Attributes）的对象，工具还可能生成用于恢复链接关系的 LDIF 文件。恢复用户、组或计算机对象时，应特别检查组成员关系等关联数据，不能只确认对象名称重新出现就认为恢复完整。

#### 完整权威还原与林恢复

完整权威还原会影响非常大范围的目录对象，可能覆盖大量在备份之后产生的有效更改。它不是常规的单对象恢复方式，也不应被用作一般的“撤销操作”。

如果整个林或多个域受到破坏，应按照 Active Directory 林恢复（Forest Recovery）流程进行规划：先确认可信备份、恢复关键域控制器、隔离不可信复制伙伴，再逐步恢复域间信任、DNS、GC、FSMO 角色及其他 DC。不能将单台 DC 的普通还原步骤直接套用到整个林。

参考：[Microsoft Learn：Perform a nonauthoritative restore of AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-perform-nonauthoritative-restore)、[Microsoft：Restore user accounts and groups in AD](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/retore-deleted-accounts-and-groups-in-ad)、[wbadmin start systemstaterecovery](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wbadmin-start-systemstaterecovery)。

### 18.4 使用快照

Active Directory 数据库快照（Snapshot）用于保存某个时间点的目录数据库副本。管理员可以挂载快照，并通过 LDAP 客户端读取其中的历史数据，与当前目录进行比较。

快照最适合用于**查看和比较历史目录状态**，例如确认某个用户在修改前的属性值、检查 OU 的历史结构，或找回需要重新录入的属性。它不是系统状态备份的替代品，也不应被当作可以直接回滚生产 AD DS 的按钮。

可以使用 `ntdsutil` 管理 AD DS 快照：

~~~text
C:\> ntdsutil
ntdsutil: snapshot
snapshot: activate instance ntds
snapshot: create
snapshot: list all
snapshot: mount <Snapshot-GUID>
~~~

挂载后，使用 `dsamain` 将快照中的数据库作为独立 LDAP 端点提供服务：

~~~text
C:\> dsamain -dbpath "<MountedSnapshotPath>\Windows\NTDS\ntds.dit" -ldapport 51389
~~~

随后，可以使用 LDP 或其他 LDAP 客户端连接到本机的 51389 端口，读取快照中的目录对象。需要将历史属性恢复到生产目录时，应先比较当前对象和快照对象，再通过受控的 LDAP 或 PowerShell 操作修改目标属性；不要直接覆盖生产数据库文件。

使用完成后，停止 `dsamain`，再通过 `ntdsutil snapshot` 卸载快照。快照保存的是某个时间点的本地数据库状态，不能代替独立、可验证的系统状态备份。

参考：[Microsoft Learn：VSS Backup and Restore of the Active Directory](https://learn.microsoft.com/en-us/windows/win32/vss/vss-backup-and-restore-of-the-active-directory)。

### 18.5. Active Directory 回收站

Active Directory Recycle Bin（Active Directory 回收站）用于恢复意外删除的目录对象。它与文件系统回收站的作用类似，但其工作方式属于 AD DS 的目录对象生命周期管理：删除对象后，目录会在一段时间内保留对象的属性和状态，使管理员能够在不从系统状态备份恢复整台 DC 的情况下找回对象。

回收站不是默认启用的功能。启用前应确认林功能级别满足要求，并评估目录同步工具、审计系统和依赖删除事件的应用程序是否能够正确处理回收站状态。该功能启用后不能再禁用，因此应在变更前完成测试和审批。

#### 已删除对象的生命周期

删除 Active Directory 对象，并不意味着目录服务会立即从数据库中物理移除它。删除状态需要先复制到其他域控制器；如果某台 DC 长时间离线，保留删除记录也能避免它重新上线后把已经删除的对象当成有效对象。因此，AD 会在一段时间内保留已删除对象，再由垃圾回收（Garbage Collection）最终清理。

这里最容易混淆的是：**Tombstone、Deleted Object 和 Recycled Object 不是同一个状态。** 它们取决于林是否启用了 Active Directory Recycle Bin。

| 状态 | 什么时候出现 | 对象还保留什么 | 能否通过回收站恢复 |
| --- | --- | --- | --- |
| Tombstone（墓碑） | 未启用 Recycle Bin 时，对象被删除后 | 大部分原始属性已被移除，只保留传播删除状态所需的信息 | 不能使用普通的 Recycle Bin 恢复流程 |
| Deleted Object（已删除对象） | 启用 Recycle Bin 时，对象刚被删除 | 几乎保留删除前的全部状态；少数属性例外 | 可以，在 Deleted Object Lifetime 到期前使用 `Restore-ADObject` |
| Recycled Object（已回收对象） | 启用 Recycle Bin，且 Deleted Object Lifetime 已到期 | 大部分原始属性已被清理，保留删除状态所需的信息 | 不能再通过普通的 Recycle Bin 恢复流程 |

![未启用和启用 Active Directory Recycle Bin 时，对象删除后的状态变化](./image/diagrams/ad-recycle-bin-lifecycle.svg)

*补充示意图：Tombstone 只对应未启用回收站的路径；启用回收站后，对象依次经过 Deleted Object 和 Recycled Object。*

**未启用回收站时：**

对象删除后会成为 Tombstone。它不再保留大部分原始属性，但仍会留在目录中一段时间，让删除状态能够复制到其他 DC。经过 Tombstone Lifetime 后，垃圾回收才会将其从数据库中清除。

**启用回收站时：**

对象删除后首先成为 Deleted Object。此时对象仍保留几乎全部原始属性，因此管理员可以在保留期限内使用 `Restore-ADObject` 将其恢复。等到 Deleted Object Lifetime 到期后，对象会转换为 Recycled Object；此时大部分原始属性已被清理，不能再通过普通的回收站恢复流程还原为原对象。Recycled Object 继续保留一段时间，随后才会被垃圾回收。

这两个保留期限由不同的目录属性控制：

- `msDS-DeletedObjectLifetime`：控制 Deleted Object 阶段持续多久。如果该属性没有显式设置，其默认值使用计算后的 `tombstoneLifetime`。
- `tombstoneLifetime`：未启用回收站时，控制 Tombstone 的保留时间；启用回收站时，控制 Recycled Object 的保留时间。

因此，启用回收站后，删除对象的完整保留过程通常包含两个阶段：先经过 Deleted Object Lifetime，再经过 Tombstone Lifetime。不要把这两个阶段合并成一个期限，也不要把 Recycled Object 误称为 Tombstone。

Microsoft 协议规范对这些状态和期限有明确区分，可参阅 [MS-ADTS：Tombstone Lifetime and Deleted-Object Lifetime](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1887de08-2a9e-4694-95e2-898cde411180)、[MS-ADTS：Delete Operation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6c21dd2f-40cd-4963-90a2-a7f657f319a4) 和 [MS-ADTS：Deleted Objects Container](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf613581-7be9-4195-b8fd-f78f65bad6bc)。

![Deleted object lifecycle (without Active Directory Recycle Bin)](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663551.webp)

图 18-2. 未启用 Active Directory 回收站时已删除对象的生命周期

![Deleted object lifecycle with Active Directory Recycle Bin enabled](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663552.webp)

图 18-3. 启用 Active Directory 回收站后的已删除对象生命周期

> **注意**：垃圾回收会定期检查达到保留期限的对象并将其清理。它不是对象删除时立即执行的操作。

#### 启用回收站

启用 Active Directory Recycle Bin 前，需要确认林和域功能级别至少达到 Windows Server 2008 R2，并使用持有 Domain Naming Master FSMO 角色的域控制器执行操作。Windows Server 2008 R2 是该功能的最低兼容性要求；现代环境可以直接通过 Active Directory PowerShell 模块管理该功能。

下面的示例为 `corp.example` 林启用回收站：

~~~powershell
PS C:\> Enable-ADOptionalFeature -Identity 'Recycle Bin Feature' -Scope ForestOrConfigurationSet -Target 'corp.example'
~~~

启用操作是林范围的变更，且不可逆。执行前应确认功能级别、复制健康状况和应用程序兼容性；执行后应等待相关配置复制到林中的域控制器。还要注意：启用回收站之前已经存在的 Tombstone 会转换为 Recycled Object，不能再通过回收站恢复；如果确实需要找回这些旧对象，只能评估使用启用回收站之前创建的 AD DS 备份执行权威还原。

#### 查找并恢复已删除对象

使用 `Get-ADObject` 时，需要指定 `-IncludeDeletedObjects`，才能查询已删除对象。下面先查找被删除的用户，再检查其对象标识和原父容器：

~~~powershell
PS C:\> $deleted = Get-ADObject -LDAPFilter '(&(isDeleted=TRUE)(objectClass=user)(sAMAccountName=jsmith)(!(isRecycled=TRUE)))' -IncludeDeletedObjects -Properties lastKnownParent,isDeleted,isRecycled

PS C:\> $deleted | Select-Object Name,ObjectGUID,LastKnownParent,isDeleted,isRecycled
~~~

确认结果确实对应需要恢复的对象后，使用对象 GUID 执行恢复：

~~~powershell
PS C:\> Restore-ADObject -Identity $deleted.ObjectGUID
~~~

默认情况下，对象会恢复到原来的父容器。如果原父容器已经不存在，或者希望将对象恢复到其他位置，可以使用 `-TargetPath` 指定新的父容器，并在必要时使用 `-NewName` 指定恢复后的名称。

恢复 OU 及其子对象时，需要先恢复父 OU，再恢复其中的用户、组、计算机和其他子对象。原因是子对象的 DN 依赖父容器；父对象尚未恢复时，子对象无法回到原来的目录路径。

回收站的主要价值，是在 Deleted Object 阶段保留对象属性及链接关系。恢复后仍应检查对象的组成员关系、关键属性、委派权限和应用程序引用，确认恢复结果符合预期。

参考：[Microsoft Learn：Enable and use Active Directory Recycle Bin](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/active-directory-recycle-bin?tabs=powershell)。

### 18.6. FSMO 恢复

Active Directory 使用多主机复制，让多个 DC 能够同时处理大多数目录更新。但有些操作必须由一个明确的角色持有者协调，以避免多个 DC 同时执行相互冲突的管理操作。这些单主机职责由灵活单主机操作（Flexible Single Master Operations，FSMO）角色承担。

林中共有五个 FSMO 角色：

- **林范围角色**：架构主控（Schema Master）和域命名主控（Domain Naming Master），每个林各有一个。
- **域范围角色**：RID 主控（RID Master）、PDC 仿真器（PDC Emulator）和基础结构主控（Infrastructure Master），每个域各有一个。

FSMO 角色持有者故障，并不意味着整个域会立即停止工作。许多目录操作仍可由其他 DC 处理；但依赖特定角色的管理操作可能无法完成。因此，管理员需要知道角色当前由谁持有，并在维护或故障时决定是否转移角色。

#### 转移与夺取的区别

**转移（Transfer）**适用于原角色持有者仍然可用的情况。管理员可以在计划维护、服务器替换或角色重新布局时，将角色正常交给另一台健康 DC。

**夺取（Seizure）**只适用于原角色持有者已经永久丢失、无法再联系的情况。夺取会在新的 DC 上强制接管角色。不要把夺取当作普通的故障转移，也不要在网络暂时中断或原服务器仍可能恢复时贸然执行。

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

\`-Force\` 用于强制夺取角色。执行前应再次确认目标 DC 健康、目录复制正常，并确认原角色持有者确实无法恢复。角色被夺取后，不应让原 DC 以旧状态重新上线；应按故障 DC 的重建流程处理，完成元数据清理并重新部署。

角色操作完成后，再次查询 FSMO 角色持有者，并检查复制状态：

~~~powershell
PS C:\> netdom query fsmo

PS C:\> repadmin /replsummary
~~~

角色转移或夺取只解决 FSMO 所有权问题，并不会自动修复 DNS、GC、SYSVOL、目录复制或依赖旧 DC 的应用配置。这些项目仍需分别验证。

参考：[Microsoft Learn：Understand FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles)、[Transfer FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/manage-fsmo-roles)、[Move-ADDirectoryServerOperationMasterRole](https://learn.microsoft.com/en-us/powershell/module/activedirectory/move-addirectoryserveroperationmasterrole)。

### 18.7. 可重启的目录服务

Windows Server 允许管理员单独停止和启动 Active Directory 域服务（Active Directory Domain Services，AD DS），而不必为了每项目录维护任务都重新启动整台服务器。这种能力称为可重启的目录服务（Restartable AD DS）。

当 AD DS 服务停止时，这台服务器暂时不能作为正常的域控制器处理目录请求。依赖 AD DS 的服务也可能受到影响，例如 Kerberos、Netlogon，以及使用 AD 集成区域的 DNS 服务。因此，在生产环境停止 AD DS 前，应确认其他 DC 能够承担身份验证和目录查询负载。

可以使用服务管理工具，也可以通过命令行停止和启动 AD DS：

~~~text
C:\> net stop ntds

C:\> net start ntds
~~~

停止服务时，系统可能提示同时停止依赖服务。执行前应检查这些依赖项，并在维护结束后确认它们已按预期恢复。

**停止 AD DS 与进入 DSRM 不是同一件事：**

| 比较项 | 停止 AD DS 服务 | DSRM |
| --- | --- | --- |
| Windows 是否正常运行 | 是 | 以目录服务还原模式启动 |
| AD DS 是否运行 | 否 | 否 |
| 主要用途 | 需要短时间停止目录服务的维护任务 | 系统状态还原、离线数据库维护和目录修复 |
| 身份验证上下文 | 仍受正常 Windows 登录与其他 DC 可用性影响 | 使用本地 SAM 中的 DSRM 管理员账户 |

可重启的目录服务减少了部分维护任务所需的停机范围，但它不能替代 DSRM，也不能代替受支持的系统状态备份和恢复流程。

### 18.8. DIT 维护

Active Directory 数据库文件通常称为目录信息树（Directory Information Tree，DIT），主要文件为 `ntds.dit`。它由可扩展存储引擎（Extensible Storage Engine，ESE）管理。理解数据库维护时，需要区分数据库内部的可用空间、文件系统中的可用空间，以及数据库结构和目录语义是否一致。

#### 在线碎片整理与脱机碎片整理

AD DS 会定期执行在线碎片整理，整理数据库内部空间，使已释放的页面能够被后续目录操作重新使用。在线整理不会缩小磁盘上的 `ntds.dit` 文件；即使数据库内部出现大量可用空间，文件系统看到的文件大小也可能保持不变。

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

两者不能互相替代。ESE 结构检查通过，不代表目录对象和引用关系一定符合 Active Directory 的语义要求；反过来，语义分析也不能替代底层数据库完整性检查。

这些检查通常用于诊断数据库错误或配合 Microsoft 支持流程，不应为了“例行优化”而随意执行。如果数据库出现严重损坏，应先收集事件日志和错误信息，再依据错误类型决定是执行受支持的检查、从备份恢复，还是重建 DC。不要将可能丢弃数据的强制修复当成常规解决方案。

参考：[Microsoft：Offline defragmentation of Active Directory database](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/ad-database-offline-defragmentation)、[Microsoft：Semantic database analysis](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/complete-semantic-database-analysis-ad-db)。

#### 更改目录服务还原模式管理员密码

DSRM 管理员账户是域控制器进入目录服务还原模式时使用的本地维护账户。它不等同于域管理员账户，也不会因为域用户密码发生变化而自动同步。应将 DSRM 密码纳入特权凭据管理，限制知悉人员，并按组织的凭据轮换策略定期更改。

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

选择恢复方式时，首先要明确恢复目标：单台 DC 故障且其他 DC 健康时，通常可以清理故障 DC 元数据并重新部署；需要让故障 DC 恢复后重新跟上健康伙伴时，使用非权威还原；需要恢复已经传播删除的对象时，优先使用 Active Directory 回收站，回收站无法满足需求时再评估权威还原。IFM 用于新 DC 部署时减少初始复制流量，不是数据恢复方式。

本章还介绍了 FSMO 角色的正常转移与故障夺取、可重启的 AD DS、DIT 在线和脱机维护，以及 DSRM 密码管理。所有恢复和维护操作都应先确认数据来源及影响范围，选择符合故障场景的受支持流程，并在完成后检查目录复制、DNS、SYSVOL 和相关服务是否恢复正常。

---

## 第 19 章 升级 Active Directory

升级 Active Directory，不只是把域控制器上的 Windows Server 换成新版本。AD DS 还涉及目录架构、复制、域和林功能级别、DNS、SYSVOL，以及应用程序对目录服务的依赖。升级前必须先理解这些概念之间的关系，再决定升级顺序。

现代环境通常采用**部署新服务器、提升为额外域控制器、验证复制、再逐步移除旧域控制器**的方式。与直接对现有 DC 执行就地升级相比，这种方式更容易控制风险，也便于在迁移过程中保留可用的目录服务。

本章重点介绍四个概念：域控制器操作系统版本、Active Directory 架构版本、域功能级别和林功能级别；随后说明现代 DC 升级的准备步骤、功能级别调整及常见风险。早期 Windows Server 版本的历史功能只保留必要背景，不再逐项展开。

### 19.1. Active Directory 版本与升级概念

讨论升级时，首先要区分四个容易混淆的概念。

| 概念 | 作用范围 | 决定什么 | 是否等同于 Windows Server 版本 |
| --- | --- | --- | --- |
| 域控制器操作系统版本 | 单台 DC | 该服务器实际运行的 Windows Server 版本 | 是，指 DC 的 OS 版本 |
| 架构版本（Schema Version） | 整个林 | 目录中可使用的对象类、属性及其定义 | 否 |
| 域功能级别（Domain Functional Level，DFL） | 单个域 | 该域可以启用的 AD DS 功能，以及该域支持的 DC 操作系统范围 | 否 |
| 林功能级别（Forest Functional Level，FFL） | 整个林 | 林范围的 AD DS 功能，以及林中 DC 必须满足的操作系统兼容要求 | 否 |

![域控制器操作系统、架构版本、域功能级别和林功能级别之间的关系](./image/diagrams/ad-upgrade-version-model.svg)

*图 19-1. 四个概念具有不同的作用范围。升级 DC 操作系统、更新架构和提升功能级别是相关但不同的操作。*

#### 域控制器操作系统版本

域控制器运行的 Windows Server 版本，决定了它具备哪些操作系统层面的能力，也决定它能否加入当前域和林。一个域可以同时包含多个受支持版本的 DC，但所有 DC 必须满足当前域和林功能级别的兼容要求。

Windows Server 2019 和 Windows Server 2022 使用 Windows Server 2016 功能级别；它们并没有各自独立的新功能级别。Windows Server 2025 引入了新的 Windows Server 2025 域和林功能级别。

#### 架构版本

Active Directory 架构（Schema）定义目录中可以存储哪些对象类和属性，以及这些定义之间的关系。例如，用户对象可以具有哪些属性、计算机对象属于哪些对象类，均由架构定义。

引入较新版本的域控制器时，可能需要更新林架构。架构更新是林范围的变更，会通过架构命名上下文复制到林中的其他 DC。它通常由 AD DS 部署流程中的准备步骤完成，也可以在变更管理要求下使用目标 Windows Server 安装介质中的 ADPREP 工具单独执行。

**架构更新不会自动提升域或林功能级别。** 架构版本与功能级别是两个独立的状态，不能通过其中一个值推断另一个值。

#### 域功能级别与林功能级别

域功能级别控制单个域可使用的域级 AD DS 功能，并限制该域中可以运行的 DC 操作系统版本。林功能级别控制整个林的林级功能，并对林中的所有域控制器施加兼容要求。

两者之间有一个重要约束：**域功能级别不能低于林功能级别，但可以高于林功能级别。** 因此，在多域林中，不同域的 DFL 可以不同，而 FFL 必须满足整个林的最低兼容要求。

功能级别只影响域控制器如何协同工作，不会限制加入域的工作站或成员服务器可以运行哪个 Windows 版本。提升功能级别也不会自动启用所有可选功能；某些功能仍需管理员单独启用，例如 Active Directory Recycle Bin 或 Windows Server 2025 的 32 KB 数据库页功能。

#### 当前 Windows Server 功能级别

现代部署主要需要关注 Windows Server 2016 和 Windows Server 2025 两个功能级别：

| 域控制器操作系统 | 可使用的最高功能级别 | 说明 |
| --- | --- | --- |
| Windows Server 2016 | Windows Server 2016 | 可作为 Windows Server 2016 功能级别环境中的 DC |
| Windows Server 2019 | Windows Server 2016 | 没有单独的 Windows Server 2019 功能级别 |
| Windows Server 2022 | Windows Server 2016 | 没有单独的 Windows Server 2022 功能级别 |
| Windows Server 2025 | Windows Server 2025 | 可加入 Windows Server 2016 或 Windows Server 2025 功能级别环境；要使用 2025 功能级别，林和域中的 DC 都必须满足相应版本要求 |

新建林的最低域和林功能级别为 Windows Server 2016。向现有林添加 Windows Server 2025 DC 时，现有域和林的功能级别都必须至少达到 Windows Server 2016。若要将域和林功能级别提升到 Windows Server 2025，则相关域和林中的所有 DC 都必须运行 Windows Server 2025。

Windows Server 2003、2008、2008 R2、2012 和 2012 R2 的功能级别仍可能出现在旧环境中。实际升级时，只需要确认当前环境是否仍有这些旧级别，以及它们是否阻碍目标 DC 加入；不需要记忆每个旧版本曾经增加的全部功能。某些历史功能仍可能构成兼容性边界，例如 Active Directory Recycle Bin 的最低功能级别要求。

参考：[Microsoft Learn：Active Directory Domain Services functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels)、[Windows Server 2025 中的新增功能](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-windows-server-2025)。

### 19.2. 查看和提升功能级别

提升功能级别之前，必须先确认所有域控制器都运行在目标功能级别所要求的 Windows Server 版本上，并确认目录复制正常。不能仅因为已经安装了一台新版本 DC，就直接提升整个林的功能级别。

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
PS C:\> Get-ADDomainController -Filter * |
    Select-Object HostName,OperatingSystem,OperatingSystemVersion,Site
~~~

#### 提升前的条件

提升域或林功能级别之前，至少需要确认：

1. 域或林中的所有 DC 都运行在目标功能级别所支持的 Windows Server 版本上。
2. AD DS 复制健康，没有未解决的复制错误或长期离线的 DC。
3. DNS、全局编录（GC）和 SYSVOL 均正常。
4. 已确认所有 FSMO 角色持有者，并完成可验证的系统状态备份。
5. 依赖旧功能级别或旧 DC 行为的应用程序已经完成兼容性测试。

Windows Server 2016 功能级别要求 SYSVOL 使用 DFS Replication（DFSR）。如果环境仍使用旧式 FRS 复制 SYSVOL，必须先完成 SYSVOL 从 FRS 到 DFSR 的迁移，不能直接跳过这一条件。

#### 提升域和林功能级别

提升域功能级别时，需要为每个域选择合适的目标级别。只有在林中所有域都满足目标要求后，才能提升林功能级别。

例如，只有在所有相关 DC 都运行 Windows Server 2025、复制健康且准备工作完成后，才可以将域功能级别提升到 Windows Server 2025：

~~~powershell
PS C:\> Set-ADDomainMode -Identity "corp.example" -DomainMode Windows2025Domain
~~~

完成所有域的准备后，再提升林功能级别：

~~~powershell
PS C:\> Set-ADForestMode -Identity "corp.example" -ForestMode Windows2025Forest
~~~

如果环境由 Windows Server 2016、2019 和 2022 的 DC 组成，则最高只能使用 Windows Server 2016 功能级别：

~~~powershell
PS C:\> Set-ADDomainMode -Identity "corp.example" -DomainMode Windows2016Domain

PS C:\> Set-ADForestMode -Identity "corp.example" -ForestMode Windows2016Forest
~~~

命令执行时会要求确认操作。提升后，应重新查询 DomainMode 和 ForestMode，并检查目录复制状态。

> **重要**：不要把“安装了新版本 Windows Server”与“提升了功能级别”当成同一件事。可以先在较低功能级别的环境中逐步替换 DC；只有当所有 DC 都满足要求、且确认需要启用相应功能时，才提升 DFL 和 FFL。

参考：[Microsoft Learn：Raise domain and forest functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/raise-domain-forest-functional-levels)、[Set-ADDomainMode](https://learn.microsoft.com/en-us/powershell/module/activedirectory/set-addomainmode)、[Set-ADForestMode](https://learn.microsoft.com/en-us/powershell/module/activedirectory/set-adforestmode)。

### 19.3 升级域控制器的推荐流程

现代 AD DS 环境通常采用逐台替换域控制器的方式完成升级：先部署新服务器，将其提升为额外 DC；确认目录数据、DNS 和 SYSVOL 均正常后，再迁移 FSMO 角色并降级旧 DC。迁移期间新旧 DC 可以共同提供目录服务，管理员也能在每一步检查结果。

#### 第一步：盘点现有环境

记录林和域的结构、各 DC 的操作系统版本、站点和子网、DNS、GC、FSMO 角色、SYSVOL 复制方式，以及依赖 AD DS 的业务应用。

```powershell
Get-ADForest | Select-Object Name,ForestMode,Domains

Get-ADDomain | Select-Object DNSRoot,DomainMode,PDCEmulator,RIDMaster,InfrastructureMaster

Get-ADDomainController -Filter * |
    Select-Object HostName,OperatingSystem,Site,IsGlobalCatalog,IsReadOnly
```

这一步要回答三个问题：现有林和域使用什么功能级别；哪些 DC 承担 DNS、GC 和 FSMO 角色；是否仍有旧版 DC 或依赖旧目录行为的应用。盘点结果将决定目标 Windows Server 版本、架构准备要求和替换顺序。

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

若计划提升到 Windows Server 2016 或 Windows Server 2025 功能级别，SYSVOL 必须已经使用 DFSR，迁移状态应达到 `Eliminated`（状态值 3）。如果仍处于迁移过程，或复制、DNS、SYSVOL 存在未解决的问题，应先完成修复，再开始替换 DC。

同时创建系统状态备份，并确认备份文件可读取、备份版本可识别。备份应存放在受控的独立存储中，不能只保存在准备升级的 DC 本机。

#### 第三步：准备架构并部署新 DC

添加新版本 DC 前，先确认目标 Windows Server 版本要求的架构更新已经完成。AD DS 部署向导可以在执行账户具备所需权限、Schema Master 可用且环境满足要求时自动完成准备；组织也可以根据变更管理流程，使用目标 Windows Server 安装介质中的 `adprep` 单独执行架构准备。

架构准备属于林范围的变更。执行前应确认 Schema Master 角色持有者和 Schema Admins 授权，检查复制健康状况，并保留备份和变更记录。不要编辑 Microsoft 提供的架构 LDIF 文件来绕过冲突。

准备完成后，在新服务器上安装 AD DS 角色，将其提升为额外域控制器。根据设计配置 DNS、GC、站点和复制源。提升完成后，等待初始复制结束，再检查新 DC 是否能够正常提供 LDAP、Kerberos、DNS 和 SYSVOL 服务。

#### 第四步：迁移角色并移除旧 DC

新 DC 正常运行并完成复制后，再迁移由旧 DC 持有的 FSMO 角色。若旧 DC 还承载 DNS、GC 或其他业务服务，应先将这些职责迁移到新 DC 或其他合适的服务器。

旧 DC 仍可正常运行时，应使用正常降级流程将其移出域控制器角色。只有在服务器永久离线、无法正常降级时，才执行元数据清理。不要直接删除仍在运行的 DC 对象，也不要在旧 DC 仍可能以原状态重新上线时夺取其 FSMO 角色。

旧 DC 降级后，检查域控制器列表、DNS 记录、站点拓扑、GC 和 FSMO 角色，清理已经失效的服务器引用，并确认其他 DC 的复制状态正常。

#### 第五步：最后提升功能级别

当所有域控制器都已替换为符合目标功能级别要求的 Windows Server 版本，且复制、DNS 和 SYSVOL 均正常后，再考虑提升 DFL 和 FFL。

多域林中，应先确认每个域都满足目标要求，再逐个提升域功能级别；所有域完成后，才提升林功能级别。提升前还应检查依赖旧功能级别的应用和服务。功能级别提升是启用相应 AD DS 功能的步骤，不是替换 DC 操作系统的步骤。

### 19.4 升级中的常见风险

升级 AD DS 时，影响最大的往往是新旧 DC 之间的目录依赖和基础服务衔接。以下项目应纳入升级前检查：

- **目录复制**：新 DC 通过复制获得目录数据。部署前应修复现有复制错误；部署后应确认新 DC 与伙伴之间的入站、出站复制均正常。
- **DNS**：客户端通过 DNS 中的 SRV 记录定位域控制器。新 DC 应使用正确的域 DNS，并确认主机记录和服务定位记录已经注册。
- **SYSVOL**：Windows Server 2016 及更高功能级别要求 SYSVOL 使用 DFSR。仍使用 FRS 的旧环境，应先完成 SYSVOL 迁移。
- **架构准备**：ADPREP 需要联系当前 Schema Master，并由具备相应权限的账户执行。执行前应检查角色持有者、复制状态和架构变更审批。
- **功能级别**：DFL 和 FFL 应在所有 DC 完成替换、环境满足目标版本要求后再提升。提升前还要确认没有仍需旧功能级别的 DC 或应用。
- **应用程序兼容性**：目录集成应用可能依赖特定 LDAP 属性、身份验证方式、加密类型或 DC 行为。升级前应根据应用供应商文档和实际使用方式进行兼容性测试。

功能级别提升后能否降低，以及可以降低到哪个级别，取决于当前功能级别、域控制器操作系统版本和已经启用的 AD DS 功能。规划升级时，应先查阅目标 Windows Server 版本对应的 Microsoft 功能级别说明，确认可用的回退范围。对于已经启用且无法撤销的功能，回退功能级别并不能恢复原来的目录状态。因此，升级计划应包含系统状态备份、应用回退安排和目录恢复方案，而不能只把降低功能级别作为回滚步骤。

### 19.5 本章小结

升级 Active Directory 时，需要分别考虑域控制器操作系统版本、架构版本、域功能级别和林功能级别。它们的作用范围不同，彼此有关联，但不能互相替代。

现代环境通常先盘点林和域的结构，检查 DC、复制、DNS 和 SYSVOL 的状态并创建备份；随后完成架构准备，部署新版本 DC，验证目录服务，再迁移 FSMO 角色并逐步移除旧 DC。所有域控制器都满足目标版本要求后，再提升各域的功能级别，最后提升林功能级别。

升级计划还应覆盖应用程序兼容性、架构变更审批和恢复方案。按照这个顺序分阶段实施，可以在替换 DC 的过程中持续检查目录服务状态，并把操作范围控制在每个阶段之内。

---
