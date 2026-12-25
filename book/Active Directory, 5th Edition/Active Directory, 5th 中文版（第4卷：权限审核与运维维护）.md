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

| 属性名称 | 示例值及含义 |
| --- | --- |
| `Trustee` | 指定获得或被拒绝访问权限的安全主体。 |
| `AccessMask` | 指定授予的访问权限，例如对特定属性的写入权限。 |
| `AceType` | 指定这是一个允许访问的 ACE。 |
| `AceFlags` | 指示该 ACE 仅通过继承应用于对象；子对象可以继续继承此 ACE。 |
| `Flags` | 指示同时设置了 `ObjectType` 和 `InheritedObjectType`。 |
| `ObjectType` | `description` 属性的 `schemaIDGUID`。 |
| `InheritedObjectType` | `User` 类的 `schemaIDGUID`。 |

目录权限通常由 DACL 中的 ACE 与调用主体的安全上下文共同决定。如果普通访问检查结束后仍有请求权限未满足，访问就会失败。显式拒绝 ACE 可以用于排除本来可能由较宽泛的允许规则授予的权限，但最终结果取决于 ACE 顺序、请求掩码、对象类型等因素，以及适用的其他安全规则。

这种权限模型允许不同用户或组对同一个对象拥有不同且非常细粒度的权限。例如，可以允许所有用户读取电话号码和电子邮件地址，但只允许特定用户修改描述属性。

#### 属性集、验证写入与扩展权限

AD 通过属性集（Property Set）、验证写入（Validated Write）与扩展权限（Extended Right）支持更加细粒度的目录访问控制。三者虽然都可通过对象特定 ACE 引用，却代表不同类型的操作。

这些权限定义以 `controlAccessRight` 对象保存在配置命名上下文的 `CN=Extended-Rights` 容器中。ACE 可以通过相应的 `rightsGuid` 引用这些定义，同时通过访问掩码表达实际请求的操作类型。

> **注意**：属性集、验证写入和扩展权限都以 `controlAccessRight` 对象的形式存储。可以使用 LDP 或 ADSI Edit 等能够查看对象全部属性值的工具，检查对象的 `validAccesses` 属性，从而判断它属于哪一种 `controlAccessRight` 类型。

三种类型对应的 `validAccesses` 值分别为：

- 属性集：`48`
- 验证写入：`8`
- 扩展权限：`256`

更多信息请参阅[此网站](http://bit.ly/YEGdJg)。

属性集将多个目录属性组织在一个权限集合中。通过引用属性集的 GUID，一条 Read Property 或 Write Property ACE 可以控制该集合中相应属性的访问权限，从而减少逐项为属性设置权限的管理开销。属性与属性集的关联由属性架构定义中的 `attributeSecurityGUID` 表示。

默认林中包含多个预定义属性集，例如个人信息（Personal Information）、公共信息（Public Information）、Web 信息（Web Information）和账户限制（Account Restrictions）。管理员也可以根据需要创建自己的属性集。Exchange 还会添加若干属性集，以简化权限委派，例如 Exchange-Personal-Information 和 Exchange-Information。

属性集虽然简化了目录权限管理，但也存在一个重要限制：**一个属性只能属于一个属性集**。许多基础架构属性已经被分配到现有属性集中。虽然其中大部分属性可以从原属性集中移除，或移动到其他属性集，但无法保证这种调整不会影响依赖这些属性的应用程序。因此，通常更安全的做法是：只为自己添加到目录中的自定义属性创建并管理属性集。

验证写入允许主体在满足服务端额外验证规则时修改属性值。它不同于一般的 Write Property 权限：拥有验证写入权限不意味着可以写入该属性的任意值。验证逻辑由目录服务实现，管理员仅创建一个权限定义对象并不会使 AD 自动支持新的验证逻辑。原书列举了以下常见验证写入：

- 服务主体名称（Service Principal Name，SPN）的验证写入；
- DNS 主机名（DNS Host Name）的验证写入；
- 将自身添加为某个组的成员或从组中移除自身。

扩展权限表示目录服务或应用程序定义的特定操作。例如 Change Password 和 Reset Password 是不同的权限：前者用于密码更改，后者用于设置新密码时相应的重置操作。自定义 `controlAccessRight` 对象只定义用于标识该权限的信息，不会自动实现新的服务端操作；需要由使用该权限的组件执行相关检查。

#### 继承权限与显式权限

“拒绝优先于允许”并不是可以脱离 ACE 顺序理解的绝对规则。AD 的对象访问检查会结合 DACL 中 ACE 的实际顺序、适用范围和请求权限进行判断。理解规范顺序（Canonical Order）时，尤其需要区分显式 ACE 与继承 ACE。

显式 ACE 是直接配置在目标对象 DACL 上的条目；继承 ACE 则来自上级容器，并依据继承标志、目标对象类型和继承保护等条件传播。继承 ACE 并不是简单复制父容器上的所有权限。

对于常见的规范排序 DACL，可以按以下方式理解不同 ACE 的处理关系：

1. 在同一相应的显式或继承层级内，通常先排列拒绝 ACE，再排列允许 ACE。
2. 显式 ACE 位于继承 ACE 之前。
3. 继承 ACE 通常按继承来源组织，来自较近祖先的条目先于较远祖先的条目；同一来源仍需考虑 ACE 类型及相关排序规则。

访问检查按 DACL 实际顺序处理适用 ACE。如果允许 ACE 已满足请求中的某些权限位，后续拒绝 ACE 对这些已满足权限位的影响不能简单按“拒绝覆盖允许”理解。排查继承效果时，应同时查看目标对象实际 DACL、ACE 继承来源、SID、GUID 和访问掩码，而不能只根据权限在目录树中配置的位置推断结果。


#### 默认安全描述符

`defaultSecurityDescriptor` 是 `classSchema` 类定义上的属性，用于以*安全描述符定义语言*（SDDL）描述该类新建实例的默认安全描述符（SD）。它不是每个已创建目录对象都具有的架构属性。创建对象时，如果调用方没有显式提供安全描述符，目录服务会根据对象类定义及其继承关系生成默认安全描述符。

在基础架构的许多类定义中，默认 DACL 包含显式 ACE。显式 ACE 在规范 DACL 中位于继承 ACE 之前，因此某些显式允许 ACE 可能先满足请求的权限位，使后续继承的拒绝 ACE 无法产生预期效果。这并不意味着“允许总是覆盖拒绝”；实际结果仍取决于 DACL 顺序、ACE 适用范围和请求的访问掩码。用户对象类默认安全描述符的 DACL 示例列于表 16-2。

表16-2. 用户对象类默认安全描述符的 DACL

> **版本说明**：该表用于说明基础架构中用户类的默认权限模型，不应视为所有现代林的固定有效 ACL。Windows Server 版本、架构扩展、Exchange 等应用安装以及管理员自定义都可能改变类默认安全描述符或对象实例的实际 DACL。排查时应分别读取 `classSchema.defaultSecurityDescriptor` 与目标对象的 `nTSecurityDescriptor`，并检查继承后的最终结果。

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

#### 权限锁定( Permission Lockdown )

从表 16-2可以看出，在默认活动目录( Active Directory )安装中，经过身份验证的用户( Authenticated Users )组成员可以访问相当多的信息。如果将经过身份验证的用户添加到 Windows 2000 之前版本兼容访问（Pre-Windows 2000 Compatible Access）组，则还可获得更多信息，因为该组在相关默认 ACL 中可以获得对组、用户以及 `inetOrgPerson` 对象属性的读取权限。**实际效果取决于该组当前的成员身份和对象 ACL**：不同建域选项及后续管理操作可能使该组包含 `Authenticated Users` 或其他主体；不要仅凭组名推断匿名用户或所有员工是否具有访问权限。Windows Server 2003 起，`Everyone` 默认不再包含 `ANONYMOUS LOGON`，这也会影响旧环境的兼容性行为。开放访问这些信息对许多公司来说都是一个痛点，它们不希望员工能获得这么多信息；也许它们想限制对员工电话号码、地址或其他个人信息的访问。

要移除查看这些信息的能力可能很难做到，尤其是对于那些通过显式属性集访问控制项( Access Control Entry ,ACE)授予的项。此外，所做的任何修改都需要经过全面测试，以确保不会破坏任何业务线应用程序。Microsoft Exchange 对权限锁定尤其敏感；如果取消经过身份验证的用户组对某些属性的访问权限，则可能需要将权限重新授予 Exchange 服务器。ADSI 是另一种常用工具，对默认权限的更改非常敏感。如果已移除假定的权限，你可能会发现 ADSI 调用会失败并出现难以解释的错误。

> **警告**：在默认管理模型下，不能把 DACL 锁定视为能够永久阻止域管理员（Domain Admins）管理目录对象的安全边界。具备相应权限的域管理员可以取得对象所有权、修改 DACL，或通过其他受信任的管理路径恢复访问。林中应只保留少量经过严格管理的域管理员账户；“五个或更少”是本书作者给出的运维经验值，不是 Microsoft 的硬性限制。实际设计应结合分层管理、紧急访问账户和特权访问工作站等控制措施。

一旦决定继续执行锁定，下一步就是确定如何实现。具体“如何”实施以及由此产生的工作量和影响，完全取决于所涉及的属性以及访问权限的授予方式。

迄今为止，最简单的情形是访问权限通过继承授予。如果只是这一个属性，你可以移除继承的授予；也可以为希望保护的一个或多个属性添加继承的拒绝。你可能想要移除的继承权限的一个示例是对 `employeeID` 属性的读取访问权限。经过身份验证的用户( Authenticated Users )对 `employeeID` 的读取访问权限是通过一条应用于域根的访问控制项( Access Control Entry ,ACE )授予的，该 ACE 向 Windows 2000 之前兼容访问( Pre-Windows 2000 Compatible Access )组授予读取用户所有属性的权限。在域根或其他容器( Container )上为经过身份验证的用户插入可继承的拒绝读取 ACE，将有效阻止继承的授予对该属性的读取访问权限。如果需要，可以在拒绝 ACE 下方的树( Tree )中更深处重新添加读取访问权限，方法是使用额外的显式授予读取访问 ACE 或继承的授予读取访问 ACE。

如果访问权限是通过显式 ACE 授予的，则锁定会复杂得多，甚至可能困难到不可行。有多种机制可用于锁定显式授予的访问权限：

- 如果访问权限是通过属性集( Property Set )授予的，请修改所涉属性集的成员身份。
- 更改架构( Schema )中对象类定义( Object Class Definition )的默认安全设置，以删除针对经过身份验证的用户( Authenticated Users )的显式权限，或者为特定属性添加拒绝访问控制项( Access Control Entry ,ACE )，然后对目录中存在的该对象的每个实例“修复”访问控制列表( Access Control List ,ACL )。任何新对象都将使用新的安全描述符( Security Descriptor )创建。
- 从目录中该对象的每个实例中删除显式授予 ACE。每当创建新的对象实例，或者有人将任何对象的 ACL 重置为架构默认值时，都需要持续执行此操作。
- 在目录中该对象的每个实例上添加显式拒绝 ACE。与上一解决方案类似，这需要“修复”已创建或已重置为架构默认值的新对象实例。
- 您或许可以使用机密性位( Confidentiality Bit )。此功能将在下一节中介绍。

#### 机密性位( Confidentiality Bit )

在客户与前面概述的目录锁定难题周旋了五年之后，Microsoft 添加了一项称为“机密属性( Confidential Attributes )”的功能。作为该功能的一部分，新增了一个名为*机密性位*的 `searchFlags` 位。它是位 `7`，值为 `128`。启用该位后，该属性会被视为机密属性。只有对对象上的该属性同时拥有读取属性（Read Property）权限和控制访问（Control Access）权限的用户才能读取该属性。完全控制通常同时包含这两类权限；“所有扩展权限”（All Extended Rights）或针对该属性的控制访问 ACE 只满足 Control Access 检查，调用方仍必须另有 Read Property 权限。假设采用默认权限，这意味着访问权限将授予：

- Builtin\Administrators（继承的完全控制）
- Builtin\Account Operators（显式完全控制）
- NT Authority\System（显式完全控制）
- Domain\Domain Admins（显式完全控制）
- Domain\Enterprise Admins（继承的控制访问）
- Object Creator\Owner（显式的控制访问）

如你所见，对于前面提到的带显式权限的问题，这似乎提供了一个很棒的新解决方案。理论上，你只需将任何有问题的属性标记为机密，普通用户便无法再看到它们。这是一个很好的方案，但仍有一个挑战：你不能对类别 1 属性( Category 1 Attributes )（更通用的叫法是*基础架构属性( Base-Schema Attributes )*）设置机密性位。因此，公司可能试图锁定的许多属性无法通过此功能进行锁定。

遗憾的是，目前没有一种简单的机制可通过 GUI 工具授予控制访问权限。可用的最佳工具是 LDP。ADUC 和 ADSI Edit 中的 ACL 编辑器仅支持授予对某个对象所有属性的控制访问（通过“所有扩展权限”权限），而不支持仅针对单个属性。有关使用 LDP 管理 ACL 的详细信息，请参阅第 20 章。

#### 防止对象被意外删除

Active Directory 管理员经常面临的一个问题是，某个对象或整个组织单位(Organizational Unit, OU)树被意外删除。这通常是因为在使用 Active Directory 用户和计算机(Active Directory Users and Computers, ADUC)工具时犯下的疏忽所致。随后的恢复过程通常涉及权威还原和业务停机。较新版本的 ADUC 在微软管理控制台（Microsoft Management Console，MMC）中包含一个名为“防止对象被意外删除”的复选框。该选项不是只在目标对象上添加一条 ACE；它通常会创建三条拒绝 ACE：在目标对象的 DACL 上拒绝 `DELETE` 和 `DELETE TREE`，并在其父对象的 DACL 上拒绝针对该对象类的 `DELETE CHILD`。前两条用于阻止删除目标对象或对其执行树删除，父对象上的 `DELETE CHILD` 则阻止目标对象被从当前父容器中删除或移动出去。

> **注意**：保护一个 OU 不等于递归保护其中的每个子对象。它主要保护被勾选的对象本身及其在父容器中的位置；OU 内的用户、计算机或组对象仍可能被单独删除，除非这些对象也配置了相应保护。要删除或移动受保护对象，管理员必须先取消该复选框，或移除对应的拒绝 ACE。参见 [Microsoft：恢复已删除对象及防止意外删除](https://learn.microsoft.com/en-us/troubleshoot/windows-server/identity/retore-deleted-accounts-and-groups-in-ad)。

要看到“防止对象被意外删除”复选框，必须先在 ADUC 中选择“查看” → “高级功能”。完成此操作后，可以右键单击目录中的对象，选择“属性”，然后访问“对象”选项卡。图 16-2 显示了在 ADUC 中保护 People OU 的情况，图 16-3 显示了使用 Active Directory 管理中心(Active Directory Administrative Center, ADAC)保护 People OU 的情况。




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

### 16.2. 使用 GUI 检查权限

要访问任何对象的权限，请选择"Active Directory 用户和计算机"MMC 管理单元，然后右键单击该对象。从下拉菜单中选择"属性"，并在显示的属性窗口中选择"安全"选项卡。

> **注意**：若要使“安全”选项卡可见,需要选择“查看”→“高级功能”。重新打开想要为其分配权限的对象的属性窗口后,即可看到“安全”选项卡。

图 16-6所示的窗口是您接触权限设置的起点。顶部区域列出了当前所查看属性对象的全部授权组和用户的完整清单。清单下方的“权限”部分显示了所选用户或组在各项常规权限上的允许与拒绝情况。所列出的常规权限仅涵盖那些被认为最常设置的权限。每个常规权限只是一个总括性术语,其背后代表着一组复杂的、实际生效的具体权限。例如,名为“读取”的常规权限实际对应的是“读取所有属性”和“列出内容”等具体权限,稍后将会说明。




![Security properties of an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663508.webp)


图 16-6. 对象的安全属性

虽然图 16-7所示的高级安全设置窗口比前一窗口提供的信息仅略多一些,但它具有重要作用:它是通往某些最底层、最细粒度权限的入口。“高级”窗口允许您查看图 16-6中所设置的全局权限,以及可能为每个对象设置的高级权限的简要摘要。虽然“主体”和“访问”列实际上与图 16-6中的信息重复,但“类型”字段显示了此用户或组对该对象的权限是允许还是拒绝。如果某个组既有允许权限又有拒绝权限,则此窗口中会记录两条条目。“继承自”列允许您查看该权限是从哪个对象继承而来(如果有的话)。“应用到”列则清晰地指示了权限的应用范围:可以是仅此对象、此对象及其所有子对象,或仅某个单独属性(例如用户对象的 `telephoneNumber` 属性)。




![Advanced security Settings for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663509.webp)


图 16-7. 对象的高级安全设置

> **注意**：权限对话框包含大量信息，且通常尺寸过小，难以舒适地查看其中的内容。这使得查看权限变得颇为费力，因为你不得不频繁调整各列宽度或在对话框中来回滚动。遗憾的是，我们无法修改这些对话框以更好地展示其包含的信息。

现在，你有两种方式查看原子权限。你可以点击“添加”，弹出一个窗口，允许你向已设置权限的用户或组中添加新的用户或组。另一种方式是，选中一个现有的用户或组，然后点击“编辑”按钮。无论是选中用户或组，还是通过弹出窗口添加，接下来你将看到的是权限项( Permission Entry ,PE)窗口，如图16-8所示。

![Permission Entry for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663510.webp)

图16-8. 对象的权限项

> **注意**：在你完全清楚自己在权限方面要做什么之前，我们建议你先用一个测试林来试验权限设置。最不希望发生的事情，就是因为对某个内置组或用户犯了一个简单的错误，结果把自己挡在目录树之外。如果你创建两个测试用户和三个测试组，让每个用户分别属于一个独立的组，再把这两个用户都加入第三个组，就搭建起了一个测试系统的基础。

对象名称显示在权限编辑器窗口的标题中，拥有权限的用户或组名称则醒目地显示在窗口顶部的字段里。随后，通过列中的条目为该用户或组授予允许或拒绝的权限。窗口中的条目是相对的，会随“应用于”标题下下拉列表中所选的条目而变化。从这个窗口并不能一眼看出下拉框实际上能有多长。这一点在图 16-9 中得到了很好的展示。如果你看一下滚动条，就能大致了解当前还有多少项没有显示出来。

要在权限编辑器窗口中设置权限，先选择要应用该权限的位置，然后选中相应的“允许”和“拒绝”复选框，完成后单击“确定”。由于 Microsoft 没有提供“应用”按钮，你无法先为一组权限指定某个应用区域、单击“应用”，再重复这一过程，直到完成对该用户和组的全部设置。你必须单击“确定”，这意味着窗口会关闭，随后你又得再次单击“添加”，如此反复。如果你要根据一组预先准备好的设计方案实施多项更改，这确实是个令人厌烦的问题；但只要选择用图形用户界面( Graphical User Interface ,GUI )来设置权限，就只能忍受它。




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

### 16.3. 使用图形界面检查审计

检查审计条目与查看权限条目几乎完全相同。如果你回到图 16-6所示的界面，并点击“审计”选项卡，将显示一个类似于图 16-14的界面。




![Advanced Security Settings window showing auditing entries](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663516.webp)


图 16-14. 显示审计条目的高级安全设置窗口

此窗口显示了已在对象上定义的审计条目( Auditing Entry ,AE )列表。不过，从这里查看它们帮助不大，因为详细信息有限。因此，正如你对权限所做的那样，你可以选择一个条目，点击“编辑”按钮，深入查看并查看单个审计条目本身。

图 16-15显示了正在被审计的成功和失败项目。




![Auditing entry for an object’s properties](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663517.webp)


图 16-15. 对象属性的审计条目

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

##### 规则 1：尽可能将权限应用于组

默认情况下，您应使用组来管理用户权限。简而言之，当您需要为多个用户设置特定权限时，这条规则就很有意义。

我们并非提倡使用一个或两个组，正如我们将在下一节关于如何规划权限的内容中更详细地解释的那样。我们提倡的是，无论您选择以何种方式实现组权限，都应将用户添加到组并将权限应用于组，即使该组最初只包含一个用户。这样可以消除组织对某个特定帐户的依赖。

我们多次看到，在有些组织中，拥有大量针对各种对象权限的单个用户突然离职或更改角色。新管理员随后不得不介入，梳理该帐户上各不相同的权限设置。我们甚至见过一位管理员，面对刚离职管理员的帐户中一团乱麻的权限设置，感到非常苦恼，于是删除了自己的帐户，并重命名了离职用户的帐户，只为不必厘清混乱就能获得正确的权限集！如果旧管理员曾是（比如）五个不同组的成员，每个组都具有相关权限，那么新管理员只需用自己的新帐户替换旧帐户的组成员身份即可。这是一种简单得多的方法，我们确信，上述常识对系统管理员来说并不新鲜。

##### 规则 2：设计组权限( Group Permission )，使重复降到最低

创建具有简单、独立权限集( Permission Set )的组，远比创建多个权限重叠的组更合理。如果你决定，某些用户需要比如创建和修改权限，而另一些用户需要修改和删除权限，第三组用户只需要修改权限，那么创建三个单独的组，分别具有创建、删除和修改权限，要比创建上述权限集的三个组合理得多。让我们考虑一个例子。假设我们要创建三个组，分别名为 *Create and Modify*、*Modify and Delete* 和 *Modify*。现在假设我们向每个组添加了 10 个用户。如果这些组唯一会发生的修改只是偶尔的成员身份变更，那么该方案足够适用。然而，假设（正如每个大型组织都会发生的那样）权限要求随时间发生变化。如果 *Create and Modify* 的成员 Dave Peace 现在需要删除权限，我们该怎么办？我们是否将 Dave 的账户作为特例，仅向其账户添加删除权限？可以说，这是最简单的解决方案，但根据规则 1，我们确实应该创建一个组来管理该权限集。我们是创建一个 *Delete* 组并将 Dave 的账户添加到其中，还是创建一个 *Create, Modify, and Delete* 组，并将其成员身份从 *Create and Modify* 移到新组？两种方案都有效。

假设我们采用前者，创建一个 *Delete* 组，并将 Dave 添加为该组的成员。后来情况又变了，Mark Newell 加入组织。Mark 需要全部三种权限，因此我们将其添加到 *Create and Modify*——但还要将他添加到 *Modify and Delete*，还是仅添加到 *Delete*？无论采用哪种方式，我们现在都可能产生混淆。每当我们必须检查哪些成员可以修改和删除时，都必须检查三个组，而不是一个组。

如果我们采用第二种方法，并选择创建 *Create, Modify, and Delete* 组而不是 *Delete* 组，那么当 Mark 加入时，我们只需将他添加到 *Modify and Delete* 组，这样似乎就能正常工作。现在假设 Paul Burke 从另一个团队调来，并且只需要创建权限，因此创建了一个 *Create* 组，并将他的帐户添加到该组。后来，又有三人加入 *Create* 组，但 Paul 现在需要创建和删除权限，因此创建了 *Create and Delete* 组，并将他移到该组。现在我们有六个组：*Create*、*Modify*、*Create and Delete*、*Create and Modify*、*Modify and Delete* 和 *Create, Modify, and Delete*。遗憾的是，如果我们需要检查谁拥有创建和修改权限，就必须检查三个组：*Create*、*Modify* 和 *Create and Modify*。

所需访问控制项( Access Control Entry ,ACE)和组数量最少的解决方案是，为授予的每一项权限分别创建一个组：*Create*、*Modify* 和 *Delete*。然后可以根据需要将用户添加到这些组中。如果你更喜欢基于“角色”的方法，可以创建基于角色的组，例如 *Create and Modify* 及其他组，并将它们嵌套到目录中拥有实际权限的 *Create* 和 *Modify* 组中。

这个示例非常牵强。不过，我们希望它能说明：只要有些用户需要对某个对象或属性拥有各项独立权限，而另一些用户需要这些权限的组合，就会出现重复。正是出于这个原因，我们建议为你需要设置的最细粒度基础权限分别创建组。请牢记未来可能的增强和角色重新定义，因为通常你不会希望每当出现新需求时，就随意更改目录中的权限。

如果有些用户始终需要读取、列出和创建权限，但需要的删除和修改权限组合各不相同，那么再创建三个组——分别为读取、列出和创建各建一个组——可能就不合理。相反，你可以创建一个组，为其分配读取、列出和创建权限；再创建一个用于删除的组，以及一个用于修改的组。然后，你可以利用多个组成员身份，根据需要组合这些组权限。当然，如果以后你需要仅授予读取或创建权限，最终还是要将这些权限拆分出来。请尽量提前考虑。

最重要的一点是，我们讨论的是尽量减少并简化应用于目录的访问控制项( Access Control Entry ,ACE )数量。如果你需要为某个对象统一授予创建、修改和删除权限，那么可能并不需要创建三个组。但如果你认为需求很容易发生变化，也不要完全排除这种做法。

如果在创建了具有多个权限的组之后，你发现现在需要具有单独权限的组，那么随时可以创建更小的组并迁移用户。Active Directory 足够灵活，允许你这样做，但事后清理可能相当繁琐，并且必须以缓慢、细致的方式进行，以免影响用户。

##### 规则 3：仅在绝对必要时管理高级权限

（请注意，这里说的是“权限”而不是“审核”。审核条目只能从“高级”选项卡访问，因此此规则对审核条目不太适用。）

每当右键单击某个对象以查看其属性时，出现的安全属性窗口( Security Properties Window )上都有一个“高级”按钮。这在“使用 GUI 检查权限”一节的图 16-6中展示过（第 451 页）。安全属性窗口本身通常提供以下作为常规权限( General Permissions )的允许和拒绝选项：

- 完全控制( Full Control )
- 读取( Read )
- 写入( Write )
- 创建所有子对象( Create All Child Objects )
- 删除所有子对象( Delete All Child Objects )

不过，常规权限并不限于这五项，实际上它们会随着你查看的对象而变化。例如，任何用户对象的安全属性都会显示额外的常规权限，如重置密码( Reset Password )、修改 Web 信息( Modify Web Information )和发送为( Send As )。虽然这些常规权限对用户对象有意义，但它们并非都适用于其他对象。此规则建议尽可能经常从安全属性窗口管理对象的权限。只有当你希望针对对象的某个方面而不是整个对象允许或拒绝某项权限时，才使用“高级”按钮。例如，操作读取或修改用户对象电话号码的权限，而不是整个帐户详细信息。

虽然管理对象和属性的原子权限( Atomic Permissions )并没有错，但从更高级别管理权限要容易得多。管理员可能希望设置的主要权限放在这里正是为此目的，以便用户和组可以轻松管理目录树，而不必担心大量单个属性。

如果你选择将权限划分得非常精细，则应考虑在命令行中使用 *DSACLS* 来设置权限。*DSACLS* 能更好地显示所有权限，并且在某些情况下，对于已应用的访问控制项( Access Control Entry ,ACE )，它比 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC )处理得更智能。最后，*DSACLS* 可用于脚本，以获得一致的结果。

##### 规则 4:允许继承,不要阻止域树( Domain Tree )中的某些部分继承权限

如果为某个组或用户授予或拒绝针对容器中某一类型全部对象的权限,默认情况下,这些权限会以递归方式应用到树中所有子容器内该类型的所有对象。阻止继承是可以做到的,但我们建议保留继承(即默认设置),仅在确有充分理由时才针对单个分支进行保护。原因很简单:如果指定子对象不从父对象继承权限,就会给 Active Directory 环境增添额外的复杂性。在每个默认域中都能找到若干阻止继承的示例。你只需查看任意一个管理 ID,或者逐层展开到 System 容器,再进入 Policies 容器,查看其中任意一个 `groupPolicyContainer` 对象即可。

出于类似的安全考虑,`groupPolicyContainer` 对象同样受到了保护。如第 11 章所述,这些对象包含有关应用于域的安全策略( Security Policy )的信息。Microsoft 有充分理由决定保护这些对象,使其免遭目录中更高层级权限委派( Permission Delegation )的意外影响。一般来说,你无需直接操作这些对象,因此即便管理 Active Directory 多年也可能从未注意到它们;为保护它们而涉及的复杂性不会直接影响到你。

归根结底,将对象或树中的某些部分保护起来以免继承并无不妥。但要切记,每这么做一次,都可能为自己和其他管理员带来更多工作量和潜在的困惑。作为管理员,你应在日志中记录这些更改,以便在需要时能够轻松查阅这些特殊情况。

##### 规则 5:记录变更日志

这听起来可能显而易见,但令人惊讶的是,许多管理员都忽略了这样一个简单要求。简而言之,明智的做法始终是记录你对默认安装所做的自定义变更,以便你和他人日后可以参考。有时你可能无法在场,而又需要这类信息。以下列表展示了基本 Active Directory ACL 日志的相关字段:

- 对象的唯一名称或对象在树中的 LDAP 位置
- 正在修改的对象类
- 正在修改的对象或属性
- 被授予权限的用户或组
- 正在授予的权限
- 关于进行此变更原因的备注

除 ACL 变更之外,还有一些值得记录的额外项目,包括架构默认安全描述符变更、属性集修改、属性索引变更以及属性机密性变更。

现在让我们来看看如何在你自己的设计中实践这些规则。

#### 如何规划权限

在 Active Directory 用户和计算机( Active Directory Users and Computers )中，管理员可能需要在其组织中实现许多权限集( permission sets )。例如：

- 一组集中式团队，每个团队负责某些区域。用户可以属于多个团队：账户修改者、打印机管理员、计算机账户管理员、发布管理员等。
- 域( Domain )下每个单独的主要组织单位( Organizational Unit ,OU )的管理员。
- 域下每个单独的主要组织单位的管理员，并且该管理员能够委派树中较低层级的组织单位的职责。

虽然我们可以逐一检查每种情况并展示如何为每种情况设计权限，但每个组织各不相同。因此，最好尝试展示我们认为在为所有类型的组织设计 Active

现在,请通读你的 Active Directory 设计,开始填充允许( Allow )表和拒绝( Deny )表。第一轮应专注于设计一份全面的方案,列出你认为需要的所有权限( Permission )。打印若干份表格副本。当你手头有了清单后,就可以开始将相同的权限合并成组。你很可能需要经过多轮设计迭代,直到得到一份精简后令你满意的清单。在设计过程中,你会逐渐识别出需要应用权限的用户组( User Group )。设计组时,有两种选择,如前文规则 2 所述。你可以创建一个既应用权限又包含用户的单一组,也可以创建两个组:一个用于应用权限,另一个用于存放用户,并将后者嵌套到前者中。

决定采用单组还是双组并非总是易事。我们倾向于尽可能使用单组,除非需要额外的灵活性,或者有许多权限要分配给多个组。为了帮助你更好地理解这一决策,表 16-3 中列出了一些你可能考虑其中一种方案的理由。

表 16-3. 何时考虑用户组与权限组( Permission Group )或组合组( Combined Group )

| 符合以下情况时，应考虑使用一个组 | 符合以下情况时，应考虑使用两个组 |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 你希望将组的数量保持在最低限度。          | 你希望获得更大的灵活性。使用一个组来应用权限，使用另一个组来容纳用户，意味着你始终能够以最小的麻烦来管理系统。 |
| 你只有一个较小或简单的树，在其中追踪问题相当容易。 | 你有一个大型或复杂的树，在其中你需要能够快速识别任何问题。 |
| 你只需要分配少量简单的权限。            | 你需要分配大量权限。 |
| 你的组成员身份几乎不会发生变化，权限也极少更改。 | 你的组成员身份或权限会定期发生变化。 |
| 你的组之间几乎没有交叉成员关系。                  | 你的组之间存在大量交叉成员关系，即一个用户可能存在于多个具有冲突权限的组中。（两个组使得在大型环境中调试问题更加容易。） |
| 你极少需要新建组。                             | 你经常需要新建组，以便容纳被分配了某项任务的现有用户的子集。 |
| 你极少需要拆分用户组，使每个用户组子集拥有与原始组不同的权限。 | 你经常需要将现有组拆分为多个组，因为每个组所需的权限集与旧组曾经使用的不同。 |

最后一点：如果你正在创建权限组和用户组，请记住从一开始就对它们进行合理的命名。例如，可以对授予 Finance OU 用户修改权限的组使用类似 *Finance – Allow User Modify* 的名称，对 Finance OU 的用户管理员角色使用 *Finance – User Admins* 的名称。如果你能够轻松识别哪些组属于哪种类型，那么管理和编写脚本就会更加容易。

#### 从混乱中建立秩序

我们遇到过有人询问：对于加入一家新公司的人，而前任目录服务管理员留下的目录树( Tree )既没有恰当的权限设计，也缺乏一致性，我们会建议他怎么做。在这种情况下，首先分析组织的需求，再以此为出发点开展工作。同时，还应分析 Active Directory 当前已分配了哪些权限，不过只把注意力集中在这方面可能有害。毕竟，如果上一任管理员能力不足或知识不够，从一开始就无法建立合理的权限方案，那么他可能也没有准确实现组织所需的权限。

分析 Active Directory 时，首先需要识别服务器上内置组( Built-in Groups )的成员，例如域管理员( Domain Admins )、备份操作员( Backup Operators )等。然后，对组织中特有的其他组执行同样的操作。完成这些之后，使用前面描述的表，列出你负责的树中第一个域( Domain )的根上的权限。接着查看该列表中第一个容器( Container )或组织单位( Organizational Unit ,OU)的权限。接下来，浏览该容器所代表的分支，依次查看子容器，并在树中持续递归。一旦根的这个第一分支的容器权限已梳理清楚，你就应该开始了解需要哪些权限。现在，遍历该分支中的所有对象，包括打印机、用户、共享等。这耗时且烦人，但一段时间后，你应该会开始了解当前状况。所有这些只是遍历 Active Directory 的一种合理方法，并不是快速修复方案。你仍然必须继续遍历你负责的所有域，才能完成整个过程。使用脚本遍历 Active Directory 并显示某个对象的所有 ACL，通常也很有帮助。

你的首要目标应该是尽可能将单个用户权限迁移到组中，并为这些组分配用户，从而使 Active Directory 更易于管理和理解。这些组的命名应基于其用途，而不是其包含哪些用户（毕竟，你首先要理解 Active Directory）。理想情况下，你可以开始将具有相同权限的用户合并到同一个组中。

你的第二个目标是删除用户或新建组不应拥有的权限。当然,这可能意味着需要将新组的成员拆分到两个或更多单独的附加组中。例如,一个对某对象拥有读取所有属性( Read All Properties )权限和写入所有属性( Write All Properties )权限的组,可能需要拆分为三个权限更受限的组:一个拥有读取所有属性权限,一个拥有写入所有属性权限,还有一个仅拥有选定的写入权限而非完整的写入访问权限。这一点可能从你的 Active Directory 分析中显而易见,也可能来自与用户或其管理者的讨论。在实施更改之前,你至少应与他们确认这些更改,以确保你的分析准确无误。

最终,在理顺了 Active Directory 权限体系之后,你的第三个目标是尝试限制对象和分支的继承阻止,并尽可能将更多高级权限转换为一般权限。你可能会认为更早执行这一步更为合理,在某些情况下确实如此。然而,如果先完成前两个目标,你将获得一棵自己能够理解的 Active Directory 树,并且它已重新符合合理的规则。一旦拥有了一棵可管理且条理清晰的树,修复继承阻止和高级权限的问题就会容易得多。你最终可能需要回头更改在实现前两个目标时已经理顺的组或权限,但请想一想,如果试图同时完成这些工作,难度将会大得多。毕竟,你本就是在一项已经够烦人的任务中尽力而为。试图一次性完成所有工作毫无意义。在遍历树以检查继承阻止时,应按照规则 5 的要求记录被阻止的对象和分支,就像你自己从头设置阻止一样。这样,你就可以利用这些表格进行分析和跟踪,在理顺树的过程中划掉那些无用的条目。

整个这一节可以归结为两个简单的词:简化和安全。你希望在满足当前需求的前提下,实现尽可能简单、委派最少的模型,从而得到一个尽可能锁定、又切实可用的目录。

### 16.5. 设计审核方案

与权限相比,设计审核方案( Auditing Scheme )相对简单。设想一下可能需要检查 Active Directory 中正在发生的情况,然后据此进行相应设置。

> **警告**：必须谨记，每一个被审核的 Active Directory 事件都会导致系统产生额外的处理开销。如果始终在根级别为任何人的每次修改启用审核，那么当这些域控制器( Domain Controller ,DC)上发生大量 Active Directory 访问时，这将是使所有 DC 变得非常缓慢的绝佳方式。

这一点值得反复强调。目录更改由接受写入请求的域控制器处理；不要把多主机复制理解为同一项原始更改必然会在每台副本 DC 上生成一条相同的 5136–5141 事件。若要获得完整审计视图，应收集所有可能接受管理写入的 DC 的安全日志，因为管理员或应用程序可能连接到不同 DC。若还要审计目录分区复制活动，应另行启用“审核目录服务复制”（Audit Directory Service Replication），该子类别记录复制同步开始和结束事件（例如 4932、4933），与对象更改事件不是同一类记录。参见 [Microsoft：高级审核策略配置](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)。

以下是一些设计审核方案可能派上用场的示例：

- 有人抱怨用户详细信息在不明原因下被修改。
- 您注意到容器中意外创建或删除了对象。
- Active Directory 层次结构已更改，但您并未收到通知。
- 您怀疑存在安全问题。

尽管上述原因都是启用审核的充分理由，但它们更是移除对目录的原生更新访问权限并通过某种配置系统( Provisioning System )推送更新的更好理由，例如 Microsoft 的 Forefront Identity Manager 产品( FIM ，前身为 ILM 和 MIIS)、Quest 的 Active Roles Directory Management 工具，甚至自研的基于 Web 的工具。借助这类工具，您可以实现 Active Directory 中严重缺失的良好、可靠的功能，例如以下各项：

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

Windows Server 2008 引入了全新的活动目录( Active Directory ,AD)审核功能，较 Windows Server 2003 中的功能有大幅改进。在 Windows Server 2003 域控制器( Domain Controller ,DC)上，如果启用了“审核目录服务访问”设置，则每当用户成功或失败访问定义了系统访问控制列表( System access control list ,SACL)的对象时，都会记录一个通用事件。从实用性角度来看，此功能价值有限，并且很容易使域控制器上的安全日志( security log )泛滥。

活动目录现在允许您以细粒度审核目录更改，并在更改发生时查看先前值和当前值。图 16-16 展示了一个属性修改审核事件示例。已创建许多新的审核事件，当更改发生时会将这些事件记录到安全日志。这些事件的列表见表 16-4。




![Attribute change audit](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663518.webp)


图 16-16. 属性更改审核



表 16-4. Windows Server 2008 及更高版本的审核事件

| 事件 ID | 更改类型 | 说明                                                  |
| -------- | ----------- | ------------------------------------------------------------ |
| 5136     | 修改      | 被修改对象的 SACL 对相应属性设置“写入属性（Write）”审核时生成。一次属性替换通常会产生两条事件：先记录旧值删除（Value Deleted），再记录新值添加（Value Added）。 |
| 5137     | 创建      | 父容器的 SACL 对相应对象类设置“创建（Create）”审核时生成。 |
| 5138     | 取消删除    | 对象从 Deleted Objects 恢复到目标容器时，如果目标容器的 SACL 对相应对象类设置“创建（Create）”审核，则生成事件。 |
| 5139     | 移动        | 对象从源容器移动到目标容器时，如果源容器或目标容器的 SACL 对相应对象类设置了匹配的“删除子对象（Delete Child）”或“创建子对象（Create Child）”审核，则生成事件。 |
| 5141     | 删除      | 被删除对象的 SACL 对该对象设置“删除（Delete）”审核，或父容器的 SACL 对相应对象类设置“删除子对象（Delete Child）”审核时生成；事件还包含对象是否涉及树删除的信息。 |

> **注意**：Windows Server 2003 和 Windows 2000 中记录的目录服务访问( Directory Service Access )事件 566 仍然存在;但事件 ID 已更改为 4662。

启用现代目录更改审核需要以下步骤：

1. 在应用于域控制器（Domain Controller，DC）的 GPO 中启用“高级审核策略配置\系统审核策略\DS 访问\审核目录服务更改（Audit Directory Service Changes）”的**成功**审核。
2. 在目标对象或父容器上配置与所需操作匹配的 SACL。属性修改通常在对象上审核“写入属性”；创建、恢复和移动对象通常需要在目标父容器上审核相应对象类的“创建”。
3. 如果还需要记录读取或访问尝试（例如 4662），另行启用“审核目录服务访问（Audit Directory Service Access）”，并配置相应 SACL。它与生成 5136–5141 的“审核目录服务更改”子类别用途不同。
4. 对确实不应记录属性值的敏感属性，可考虑使用 `searchFlags` 的 `fNEVERVALUEAUDIT` 位。该标志只控制此属性的值审计，不是关闭目录更改审核的全局开关；具体事件是否仍显示属性名称、操作类型等元数据，应在目标 Windows Server 版本上用非敏感测试属性验证。

“审核目录服务更改”只在域控制器上记录事件，且仅当对象或父容器存在匹配的 SACL 时生成。该子类别提供成功事件，不提供失败事件。若要启用旧式“审核目录服务访问”设置，可在应用于 DC 的 GPO 中浏览到*计算机配置\策略\Windows 设置\安全设置\本地策略\审核策略*，按需要启用成功或失败审核；但不要将该旧式类别与现代的“审核目录服务更改”子类别混为一谈。

“审核目录服务更改”的高级审核策略设置位于*计算机配置\策略\Windows 设置\安全设置\高级审核策略配置\系统审核策略\DS 访问*下。

为了记录更改审核,需要像本章前面所述那样,在要审核的对象上配置 SACL。确保启用正确的审核条目,如图 16-15所示。

通过修改 Active Directory 架构中 `attributeSchema` 对象上的 `searchFlags` 属性，可以阻止指定属性的值被写入目录更改审核事件。相关标志是 `fNEVERVALUEAUDIT`，数值为 `0x100`（十进制 `256`，按从 1 开始计数时为第九位）。**它不是关闭目录更改审核的全局开关；它只要求目录服务不审计该属性的值。**要使用 *adfind* 和 *admod* 为 `info` 属性设置此标志，可以运行以下命令：




```
adfind -sc s:info searchFlags -adcsv | admod searchFlags::{{.:SET:256}} -upto 1
```


要启用 `info` 属性的审核,请运行以下命令:




```
adfind -sc s:info searchFlags -adcsv | admod searchFlags::{{.:CLR:256}} -upto 1
```


默认情况下，需要使用 Schema Admins 组成员账户修改该架构属性；如果组织通过 ACL 显式委派了等效的架构写入权限，也可以由具备相应权限的账户执行。修改前还必须确认能够联系当前 Schema Master，并在测试林验证 `searchFlags` 变更及其审核效果。

#### 跟踪上次交互式登录信息

Active Directory 支持一组用于记录上次交互式登录信息的属性。启用后，目录可以保存用户最近一次成功和失败的交互式登录时间，以及相关客户端计算机信息。这些属性属于 `user` 类。它们与 `lastLogonTimeStamp` 不同：后者是复制属性，默认更新阈值会在约 9 至 14 天的范围内变化，而且不记录登录所用的客户端主机名；交互式登录统计属性则会在相应登录事件发生后更新，并参与正常目录复制。

该功能跟踪的是 Windows 交互式登录，而不是所有 Kerberos、网络、服务或批处理身份验证。Ctrl+Alt+Delete 是常见的交互式登录入口，但不应把它理解为协议层必须出现的按键序列。启用该功能要求用户所在域达到 Windows Server 2008 或更高域功能级别，并且客户端负责报告、域控制器负责接收和保存相关统计信息。

该注册表设置是名为 `DisplayLastLogonInfo` 的 `REG_DWORD`，位于 `HKLM\Software\Microsoft\Windows\CurrentVersion\Policies\System`。如果在域控制器上将 `DisplayLastLogonInfo` 设置为 `1`,它便会开始将登录统计信息存储到 Active Directory 中。如果在客户端上将这个值设置为 `1`,那么当用户登录时,客户端将开始报告上次登录统计信息,类似于 Figure 16-17 所示的内容。




![Displaying last interactive logon statistics](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663519.png.webp)


图 16-17。显示上次交互式登录统计信息

与其设置注册表项,我们建议您改用此功能对应的组策略( Group Policy )设置。该组策略设置位于 *Computer Configuration\Policies\Administrative Templates\Windows Components\Windows Logon Options* 下。您要启用的具体设置是"Display information about previous logons during user logon"(在用户登录期间显示有关以前登录的信息)。若要分别启用登录统计信息的存储与显示,必须在同时应用于域控制器和客户端的策略中启用此设置。

如果在客户端( Client )上启用此设置，而这些客户端上的用户所登录的域( Domain )未运行在 Windows Server 2008 或更高功能级别( Functional Level )，则客户端将收到类似于图 16-18中所示的错误，并且无法登录。如果此设置已在客户端上启用，但未在域控制器( Domain Controller ,DC )上启用，则同样会收到图 16-18中的错误。

![Last interactive logon statistics failure](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663520.png.webp)

图 16-18. 上次交互式登录统计信息失败

目录中使用以下四个属性来提供此附加登录信息功能：

- **`msDS-LastSuccessfulInteractiveLogonTime`**

  用户上次成功进行交互式登录的时间。协议规范将这类登录称为 Ctrl-Alt-Del logon。

- **`msDS-LastFailedInteractiveLogonTime`**

  用户上次失败的交互式登录时间。

- **`msDS-FailedInteractiveLogonCount`**

  自启用此功能以来，用户发生的交互式登录失败总次数。

- **`msDS-FailedInteractiveLogonCountAtLastSuccessfulLogon`**

  截至用户上一次成功交互式登录为止，累计发生的交互式登录失败总次数。注意，它不是“自上次成功登录以来”的失败次数。

这些属性用于登录提示中的历史交互式登录信息，不等同于账户锁定计数器，也不能替代 `badPwdCount`、`lockoutTime` 等账户锁定状态属性。

这四个属性的定义分别见 [MS-ADA2：msDS-FailedInteractiveLogonCount](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/08610403-9716-4b81-b4fc-7d9841843db2) 和 [MS-ADA2：msDS-FailedInteractiveLogonCountAtLastSuccessfulLogon](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/afc5fd06-9212-43ac-861e-a73179a20730)。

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

选项 1 和 2 的影响范围并不相同。选项 1 是从 `pager` 和 `mobile` 的 `attributeSecurityGUID` 中移除个人信息属性集关联，这会影响所有现有对象；如果仍要让其他 OU 的用户读取这两个属性，就必须在相应范围重新授予 `Read Property`。选项 2 是修改 `user` 类的 `defaultSecurityDescriptor`，它只影响之后创建的用户对象，不会自动改写现有用户对象的 `nTSecurityDescriptor`。因此，选项 2 不能单独解决当前已有工程师账户的访问问题；还必须另外处理现有对象的 ACL。若组织希望从源头统一调整新用户默认权限，或计划在全林范围重新设计属性访问模型，这两种方案才更值得考虑。

使用选项 3 时，您仅针对工程师对象。当您剥离个人信息访问控制项( Personal Information Access Control Entry ,ACE)时，不仅会影响到对 `mobile` 和 `pager` 属性的访问，还会影响到对个人信息属性集( Personal Information property set )中所有其他属性的访问，该属性集在默认的 Windows Server 2008 林( Windows Server 2008 forest )中包含 46 个属性。

对于所有这三个选项，如果域处于 Windows 2000 之前兼容模式( Pre-Windows 2000 Compatible mode )，用户仍将通过授予 Windows 2000 之前兼容访问组( Pre-Windows 2000 Compatible Access group )的继承 ACE 访问所有属性。为了锁定这两个目标属性，我们还需要在 Engineers OU 上为每个属性添加一个继承的拒绝 ACE。这样做效果很好，大家都会满意，直到后来——可能是一两年后——当您已经完全忘记这个更改时，您决定“我们不再需要处于 Windows 2000 之前兼容模式”，并将经过身份验证的用户组( Authenticated Users group )从 Windows 2000 之前兼容访问组中移除。一旦这样做，选项 1、2 和 3 中移除的权限会突然影响到您，禁止访问个人信息属性集中的所有属性。显然，这可能会非常令人意外！您可能认为这是因为您仍然需要处于 Windows 2000 之前兼容模式，但实际上这只是一个委派问题。

最后一个选项，选项 4，将仅针对工程师用户对象，并且以后不会因其他域更改而产生意外的副作用。在这种情况下，这可能是最佳解决方案，尽管它需要大量的初始工作以及随着新工程师用户的添加而进行的持续维护。最好专门构建一个脚本来执行此工作。

您可能想知道，“这不是使用机密位( confidential bit )的好地方吗？”很遗憾，不是，这不是一个好的例子，因为它会影响林中的所有用户；更重要的是，`mobile` 和 `pager` 属性都是类别 1 属性( Category 1 attributes )，因此您无法修改它们使其机密。

#### 仅允许特定用户组访问新发布的资源

财务部门创建了一个名为 *Budget_Details* 的新共享,并将其发布到树中。共享本身的权限仅允许获得正确授权的员工读取和查看其内容,但默认情况下,所有人都能看见树中描述该共享的卷对象( Volume Object )。财务部门不希望非 Finance 组成员的任何人在 Active Directory 中看到该共享。

同样,我们需要确定的第一件事是当前如何向用户授予权限。我们查看卷对象上的访问控制列表( Access Control List ,ACL ),发现授予普通用户的唯一权限是针对经过身份验证的用户( Authenticated Users )的通用读取访问控制项( Generic Read ACE )。由于这是一个单独的对象,为其创建整个组织单位( Organizational Unit ,OU )可能并不合理,因此我们打开该卷对象的权限编辑器窗口,并删除“经过身份验证的用户”组条目。然后为 Finance 组添加一个条目,并分配“读取”和“列出”权限。



#### 使用机密位限制除 HR 以外的所有人查看国家/地区 ID 号

经过多次讨论，决定将国家/地区 ID 号从专有数据库迁移并插入到 Active Directory 中。业务部门希望普通用户不能读取该属性，因此需要为它设置比普通用户属性更严格的访问控制。需要注意，机密位不会自动把访问范围缩小为“只有 HR 和 Domain Admins”：默认用户对象 DACL 中的 Builtin Administrators、Account Operators、Enterprise Admins、SYSTEM、对象创建者/所有者等主体，可能已经具有足以通过 Control Access 检查的权限。

您使用新的国家/地区 ID 号属性扩展架构（Schema），并将 `searchFlags` 属性设置为 `128`（`0x80`，即 `fCONFIDENTIAL`），以启用机密属性访问检查。然后创建一个名为 *HR-Confidential* 的新组，并在每个域的根处配置可继承的访问控制项（Access Control Entry，ACE），向该组授予针对用户对象上此属性的 `Read Property` 和 `Control Access` 权限。机密属性的读取检查同时要求调用方具有这两类权限；普通用户即使通过其他 ACL 获得了读取其他用户属性的权限，也不会因此自动获得该机密属性的读取权限。若要求访问者严格限定为 HR 组，还必须审查并处理默认 DACL 中其他具有 Control Access 或 Full Control 的主体；否则这些主体仍可能读取该属性。参见 [Microsoft：机密属性](https://learn.microsoft.com/en-us/windows/win32/ad/confidential-attributes)。

以后,如果有人决定还要保护该属性免受域管理员的访问,则需要逐一为每个对象应用针对该组的显式拒绝访问控制项。然而,试图拒绝对域管理员访问目录中数据的做法实际上并不具备可执行性。无论何时,只要域管理员想要再次访问该属性,她自己就可以直接修改 ACL。如果您绝对不能允许域管理员访问这些数据,则需要寻找其他方式来保护数据,例如使用第三方加密,或将数据放置在不属于该域、因而不受域管理员控制的计算机上。

### 16.7 AdminSDHolder 进程

AdminSDHolder 是 AD 域 System 容器中的一个特殊对象，用于保存受保护账户和组的权限模板。负责周期性维护这些对象权限的是安全描述符传播过程（SDProp）。理解这一机制时，应将作为权限模板的 AdminSDHolder 对象与实际执行检查的 SDProp 过程区分开来。

受保护范围包括特定内置账户、组以及相关组的直接或传递成员；嵌套关系也会被纳入判断，分发组成员关系同样可能影响保护范围。具体范围会随 Windows Server 版本而变化。当前适用于 Windows Server 2016、2019、2022 和 2025 的 Microsoft 受保护对象清单包括：

- 账户操作员（Account Operators）
- 管理员组（Administrators）
- 备份操作员（Backup Operators）
- 域管理员（Domain Admins）
- 域控制器（Domain Controllers）
- 企业管理员（Enterprise Admins）
- 企业密钥管理员（Enterprise Key Admins）
- 密钥管理员（Key Admins）
- 打印操作员（Print Operators）
- 只读域控制器（Read-Only Domain Controllers）
- 复制器（Replicator）
- 服务器操作员（Server Operators）
- 架构管理员（Schema Admins）

此外，以下账户本身也属于受保护对象：

- `Administrator`
- `krbtgt`

> **范围例外**：`Domain Controllers` 和 `Read-only Domain Controllers` 组对象本身受到保护，但其计算机账户成员不会仅因属于这两个组就自动获得 AdminSDHolder 成员保护。不要把“组对象受保护”推断为“组中每个计算机对象都受保护”。参见 [Microsoft：受保护账户和组](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory)。

这一保护机制旨在避免普通 OU 管理委派意外影响高权限账户和组。例如，帮助台管理员可能被授予普通用户账户的密码重置权限，但这类委派不应自动扩展到域级管理账户。对受保护对象采用单独的权限模板，可以降低一般管理任务与高权限身份管理之间的冲突。

SDProp 默认每隔 60 分钟在持有 PDC Emulator FSMO 角色的域控制器上执行。它检查受保护对象的权限，并根据 `CN=AdminSDHolder,CN=System` 对象的 `nTSecurityDescriptor` 中的权限模板维护这些对象的 ACL，同时禁用受保护对象的常规权限继承。`AdminSDHolder` 模板对象自身也禁用继承，以免其父容器的权限变化影响模板。受保护对象通常会设置 `adminCount=1`。该属性可以作为历史保护状态的线索，但不是判定当前保护范围的唯一依据。参见 [Microsoft：受保护账户和组](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory)。

![AdminSDHolder 与 SDProp 的关系](./image/diagrams/adminsdholder-sdprop.svg)

*补充示意图：AdminSDHolder 是模板对象，SDProp 是执行维护的过程；adminCount=1 并不能单独证明当前仍属于受保护范围。*

> **注意**：如果确实需要调整 *AdminSDHolder* 的运行频率，可以修改注册表项 `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters` 下的 `AdminSDProtectFrequency`（`REG_DWORD`）。该值可设置为 60 至 7200 秒。建议保留默认值 3600 秒。

管理员通常会在以下场景中注意到这一机制。第一种情况是：某个用户曾经属于受保护的管理员组，后来被移出了该组，但对象上的特殊 ACL 仍然存在。第二种情况常见于 Exchange 2010 及更高版本。如果管理员使用日常用户账户执行管理任务（这并不推荐），那么该账户首次尝试通过 ActiveSync 连接移动设备时，可能会遇到失败。原因是 Exchange 需要额外的访问权限，才能在该用户账户下创建用于跟踪移动设备的特殊对象。

对象不再属于受保护范围后，系统不会自动将其 ACL 恢复到原先的 OU 继承状态，`adminCount` 也可能继续保留为 1。管理员需要先确认该对象已经不存在其他直接或传递的受保护成员关系，再按组织的权限基线恢复正常继承并清理过期的 `adminCount` 标记。仅修改 `adminCount` 并不能取消仍然适用的 SDProp 保护。

按照最小特权原则，将日常使用的账户与高权限管理账户分离，可以减少受保护对象机制与普通应用授权之间的冲突。修改 AdminSDHolder 的权限模板可能影响域内大量高权限对象，因此必须作为域级安全配置变更审慎评估，而不应仅为解决某个普通应用的权限问题随意调整。

在某些环境中，管理员可能确实需要将部分组排除在 AdminSDHolder 保护范围之外。Active Directory 允许排除以下组及其成员，但一般不建议采用这种做法：

- 账户操作员（Account Operators）
- 服务器操作员（Server Operators）
- 打印操作员（Print Operators）
- 备份操作员（Backup Operators）

> **注意**：如果某个用户既属于上述可排除的组，又属于其他受保护组，那么该用户仍然会受到 *AdminSDHolder* 保护。

若要排除其中某个组，需要通过 ADSI Edit 修改 `dsHeuristics` 属性：

1. 启动 ADSI Edit（“开始”→“运行”→`adsiedit.msc`），然后连接到配置命名上下文（Configuration Naming Context，NC）。
2. 浏览到 `CN=Windows NT,CN=Services`。
3. 打开 `CN=Directory Service` 对象的属性。
4. 如果尚未设置 `dsHeuristics` 属性，先使用 Microsoft 文档规定的前 15 个字符作为基础值：`000000000100000`。第 16 个字符是 AdminSDHolder 排除掩码，使用十六进制数字表示；如果属性已经存在，则必须保留前 15 个字符及其他已有设置，只修改第 16 个字符。

   > **警告**：不要直接将现有 `dsHeuristics` 覆盖为示例字符串。该属性还控制其他林范围行为；修改前应读取并记录完整原值，并确认没有覆盖其他功能设置。

5. 第 16 个字符 `dwAdminSDExMask` 是一个十六进制位掩码，按位控制要排除的组：

   | 掩码位 | 值 | 被排除的组 |
   | --- | --- | --- |
   | bit 0 | `1` | 账户操作员（Account Operators） |
   | bit 1 | `2` | 服务器操作员（Server Operators） |
   | bit 2 | `4` | 打印操作员（Print Operators） |
   | bit 3 | `8` | 备份操作员（Backup Operators） |

   如果当前没有其他 `dsHeuristics` 设置，以下是分别排除单个组时的示例值：

   1. 排除账户操作员：`0000000001000001`。
   2. 排除服务器操作员：`0000000001000002`。
   3. 排除打印操作员：`0000000001000004`。
   4. 排除备份操作员：`0000000001000008`。

   多个组可以通过按位 OR 合并掩码；例如 `f`（`0x1 | 0x2 | 0x4 | 0x8`）表示排除上述四组。此设置位于配置命名上下文，对整个林生效。参见 [MS-ADTS：可配置状态](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/50097362-ede5-40fa-973e-8d65e782e384) 和 [Microsoft 支持：委派权限不可用且继承自动禁用](https://support.microsoft.com/en-us/servicing/os/windows-server/2020/12/delegated-permissions-are-not-available-and-inheritance-is-automatically-disabled)。

修改完成后，可能需要手动触发 *AdminSDHolder* 进程，才能立即验证设置是否生效。可以使用 LDP，通过一个*操作属性（Operational Attribute）*触发该后台任务：

1. 启动 LDP，并绑定到持有 PDC 模拟器 FSMO 角色的域控制器。
2. 打开“浏览”→“修改”对话框。
3. 在“属性”字段中输入 `RunProtectAdminGroupsTask`，如图 16-19 所示。
4. 在“值”字段中输入 `1`，然后按 Enter。
5. 将操作类型改为“替换”。
6. 单击“运行”。

![LDP attribute Modify dialog](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663521.webp)

图 16-19. LDP 属性修改对话框


### 16.8. 动态访问控制

Windows Server 2012 中最炙手可热的新功能之一便是动态访问控制( Dynamic Access Control ,DAC )。DAC 试图解决一个长期困扰 Windows 管理员的难题——管理文件系统访问控制列表和不断变化的组成员资格。NTFS ACL 结构面临的挑战之一是无法构建复合表达式。也就是说,你不能为同时属于财务用户组和经理组的用户授予对文件或文件夹的读取权限。为满足这一需求,你必须创建一个新组——比如财务经理组——并为该组授予读取权限。随着时间推移,类似这样的常见情景所产生的排列组合会导致 Active Directory 中组的数量激增、令牌膨胀问题,以及使所有这些组保持最新的 IT 管理挑战。

DAC 旨在通过为文件系统引入基于表达式的 ACL 结构来解决上述两个问题,该结构同时基于组成员资格和 AD 中用户对象的属性。这些属性以声明( Claim )的形式表示,并在用户通过 Windows Server 2012 域控制器( Domain Controller ,DC )进行身份验证时添加到用户的安全令牌中。

> **注意**：如果用户由运行 Windows Server 2012 之前版本 Windows 的域控制器( Domain Controller ,DC)进行身份验证，则 Windows Server 2012 文件服务器可以联系该文件服务器所在站点( Site )中的 Windows Server 2012 DC，并获取包含声明数据( Claims Data )的访问令牌( Access Token )。

除了用户的属性之外，Windows 8 工作站还可以通过一项称为 *复合标识*( Compound Identity )的功能参与动态访问控制( Dynamic Access Control ,DAC)。复合标识使来自用户工作站的声明可以包含在用户的令牌中，从而也包含在资源上的访问控制表达式( Access Control Expression )中。例如，借助此功能，你可以强制要求用户从公司计算机访问文件夹。

最后，文件和文件夹的属性可以包含在访问和审核表达式( Auditing Expression )中。这些属性可以来自手动最终用户分类，也可以来自 Windows Server 中的文件分类基础结构( File Classification Infrastructure ,FCI )功能。

如你所见，DAC 是一项广泛的功能，成功部署需要整个组织内 IT 部门内外的资源共同参与。我们将在此讨论此功能的 Active Directory 配置组件，以及用于验证配置步骤的快速演练。关于如何最好地部署 DAC 以及各种文件服务器特定功能的讨论，我们将留给更有资格讨论这些主题的其他出版物。

#### 为动态访问控制( Dynamic Access Control ,DAC)配置 Active Directory

部署 DAC 有几种不同的范式，这使得相关讨论更加复杂。只需组成员身份，无需任何额外配置，即可利用复合访问控制列表( Access Control List ,ACL)功能。但是，如果你希望开始基于用户（或其设备）的属性构造 ACL，则需要在 Active Directory 中配置*声明类型( claim types )*以及一些组策略( Group Policy )设置。

最后，你可以发布文件系统访问策略，这些策略根据文件自身的属性，动态地将 ACL 应用或模拟到文件系统数据。这些策略称为*中央访问策略( central access policies )*。中央访问策略由一系列*中央访问规则( central access rules )*组成，这些规则用于控制将应用于匹配文件和文件夹的 ACL。可在文件和文件夹上设置的属性通过*资源属性( resource properties )*发布。

幸运的是，Microsoft 提供了一个图形用户界面( Graphical User Interface ,GUI)，用于配置大多数 DAC 功能集。如果你尚未浏览过 Active Directory 管理中心( Active Directory Administrative Center ,ADAC)中的动态访问控制节点，请花几分钟时间了解一下。我们刚才讨论的每个组件都可在动态访问控制节点下配置。唯一必须仅通过 Windows PowerShell 配置的组件是声明转换功能，当你需要跨林信任( forest trust )传递声明时会用到该功能。

##### 配置声明类型( Claim Type )

你很可能要处理的第一个任务，是让属性( attribute )可用作声明( claim )。这可通过在 Active Directory 中创建声明类型来配置。声明类型将 Active Directory 中用户或其设备的某个属性映射为用户访问令牌( access token )中包含的声明。要创建声明类型，请启动 Active Directory 管理中心( Active Directory Administrative Center ,ADAC )，然后浏览到 *Dynamic Access Control\Claim Types*（即动态访问控制( Dynamic Access Control ,DAC )下的声明类型）。在图 16-20中，我们将创建一个名为 *Employee Type* 的声明类型。此声明来源于 `employeeType` 属性。




![Creating the Employee Type claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663522.webp)


图 16-20. 创建 Employee Type 声明

如果声明中将包含一组已知值，你可以在屏幕底部配置建议值( suggested value )，这些值会显示在访问控制列表( Access Control List ,ACL )编辑器的下拉列表中。图 16-21展示了如何为全职员工( full-time employee )添加建议值。值字段对应 Active Directory 属性中存储的实际数据，而显示名称( display name )字段则是 ACL 编辑器中显示的内容。创建声明类型后，它将在整个林( forest )中的 Windows Server 2012 文件服务器( file server )上可用。




![Adding a suggested value for a claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663523.webp)


图 16-21. 为声明添加建议值

非常重要的一点是，你必须考虑将属性发布为声明时，对属性中的数据所创建的新依赖关系。一旦将某个属性发布为声明，若不同步更新所有引用该属性格式的 ACL，就无法更改该属性中存储的数据格式。如果直接从另一个系统（例如人力资源数据库）获取属性值，则需要将此依赖关系告知源系统( source system )的所有者。若未在 Active Directory 团队和文件服务器团队之间进行协调，就无法更改源系统中的值。

##### 配置中央访问策略

中央访问策略( Central Access Policies )使组织能够基于数据的属性，从中央位置（Active Directory）对数据应用访问规则。当您有机制对数据进行分类，并且需要遵守特定的策略或法规时，此功能尤其有用。例如，您可能有一个策略，规定任何包含个人身份信息( Personally Identifiable Information ,PII )（例如，国家/地区身份证号）且分类为中等影响或更高级别的数据，只能由全职员工访问。

首先，使用 Active Directory 管理中心( Active Directory Administrative Center ,ADAC )启用个人身份信息资源属性( Resource Property )。这是一个动态访问控制( Dynamic Access Control ,DAC )开箱即用的资源属性。您可以根据需要添加任意数量的资源属性，和/或自定义包含的资源属性。

接下来，您需要使用 ADAC 定义中央访问规则( Central Access Rule )，该规则描述您想要实现的访问控制。中央访问规则由确定规则适用数据的范围条件( Scoping Criteria )以及应用于该数据的 ACL 组成。要将规则范围限定为仅适用于 PII，请编辑目标资源条件，如图 16-22所示。




![Central access rule targeting criteria](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663524.webp)


图 16-22. 中央访问规则目标条件

接下来，配置权限以仅限制具有 Employee Type 声明且值为 Full Time Employee 的 Domain Users 访问，如图 16-23所示。您可以将权限配置为以“建议”模式运行，在此模式下，权限与策略不匹配的资源将记录在事件日志中，也可以对所有匹配的资源强制执行权限。我们建议您从审核/建议模式开始，以评估策略的影响。




![Central access rule permissions editor](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663525.webp)


图 16-23. 中央访问规则权限编辑器

完成后，您的中央访问规则应类似于图 16-24。

创建好要应用到资源的规则后，需将其添加到中央访问策略( Central Access Policy )中。图 16-25 展示了一个包含刚创建规则的基本策略。策略准备好应用后，需通过组策略( Group Policy )将其提供给文件服务器。




![Central access rule configuration](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663526.webp)


图 16-24. 中央访问规则( Central Access Rule )配置

在将要应用中央访问策略的组策略中，浏览到*计算机配置\策略\Windows 设置\安全设置\文件系统\中央访问策略*节点。右键单击并选择“管理中央访问策略”，可以应用一个或多个策略。添加上一步中创建的策略。




![New central access policy](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663527.webp)


图 16-25. 新建中央访问策略

您还需要启用中央访问策略审核功能，以利用我们在中央访问规则中选择的审核/建议模式。为此，请在组策略管理编辑器中的*安全设置*下，浏览到*高级审核策略配置\审核策略\对象访问*节点。为*审核中央访问策略暂存( Audit Central Access Policy Staging )*和*审核文件系统( Audit File System )*条目启用成功和失败审核。

将中央访问策略发布到文件服务器后，必须将该策略应用到文件夹结构。只有完成此步骤，策略中的规则才会生效。要完成此步骤，请打开要应用策略的文件夹的属性，并访问“安全”选项卡。单击“高级”，切换到“中央策略”选项卡，然后应用之前创建的策略，如图 16-26 所示。




![Central access policy application](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663528.webp)


图 16-26. 中央访问策略应用

##### Kerberos 策略

动态访问控制（Dynamic Access Control，DAC）的 Kerberos 前提条件应从**域功能级别（DFL）**判断，而不是简单地看林功能级别（FFL）是否为 Windows Server 2012。`Always provide claims` 和 `Fail unarmored authentication requests` 这两个 KDC 策略选项要求域功能级别至少为 Windows Server 2012；在 Windows Server 2008 R2 或更低 DFL 中，即使选择这些选项，域控制器也会按 `Supported` 模式处理。Windows Server 2016、2025 等更高 DFL 满足这一功能级别要求。

在所有域控制器都运行支持声明、复合身份验证和 Kerberos 强化的 Windows Server 版本时，可以在应用于 DC 的 GPO 中浏览到 *Computer Configuration\Policies\Administrative Templates\System\KDC*，启用“KDC 支持声明、复合身份验证和 Kerberos 强化”（KDC support for claims, compound authentication, and Kerberos armoring），并按部署选择 `Always provide claims`。若 DC 版本混合，则只能使用 `Supported`，并确保有足够的受支持 DC 能够处理所有需要 DAC 的客户端请求；不能假定任意站点总有支持声明的 DC。

`Fail unarmored authentication requests` 会拒绝不支持 Kerberos armoring（FAST）的客户端请求。Windows 7 及更早版本，以及未启用相应 Kerberos 客户端策略的系统，可能因此无法完成身份验证。除非已验证所有客户端和服务端兼容，否则不要启用该选项。

如果文件服务器的 DACL 使用声明，但用户取得的服务票证中不包含声明，文件服务器还必须配置为按需向支持声明的 KDC 请求包含用户声明的服务票证。跨林访问时，用户域、资源域及林根域的功能级别和信任关系也必须满足 DAC 的跨林要求。参见 [Microsoft：动态访问控制概述](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview) 和 [KDC 策略说明](https://learn.microsoft.com/en-gb/windows/client-management/mdm/policy-csp-admx-kdc)。

如果使用 Windows 8 或更高版本的客户端并希望利用设备声明（Device Claims），还必须在客户端 GPO 中启用 Kerberos 客户端对声明、复合身份验证和 Kerberos 强化的支持，并启用复合身份验证。设备声明需要客户端、KDC 和资源服务器共同支持；仅在 ADAC 中创建声明类型并不会自动让设备声明出现在访问令牌中。

#### 在文件服务器上使用动态访问控制

虽然我们已经探讨了如何通过中央访问策略应用访问控制列表，但也可以直接开始使用声明以及动态访问控制带来的新 ACL 功能，而不必经过中央访问策略流程。

##### 使用组进行复合表达式配置

开箱即用，您可以在 Windows Server 2012 文件服务器上直接创建仅涉及现有组成员身份的 ACL。这项新功能的强大之处在于，您可以使用 *AND* 和 *OR* 运算符定义布尔表达式，并设置匹配条件（例如要求用户是列表中一个或多个组的成员）。

回顾之前的示例，我们需要将文件夹的访问权限限制为同时属于财务用户组和管理人员组的用户。要完成此任务，请打开文件夹的安全属性，然后单击“高级”。将财务用户组添加到 ACL 并配置权限（例如读取或写入访问权限）。接下来，添加一个条件，要求用户同时也是管理人员组的成员，如图 16-27所示。

![Compound group expression](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663529.webp)

图 16-27. 复合组表达式

虽然这只是一个仅包含两个组的简单示例，但您可以看到，利用现有的 Active Directory 组，可以轻松构建更为复杂的表达式来映射组织结构。只需在文件服务器上利用此功能，就能大幅减少某些用户所属的组数量，这完全可行。

##### 在 ACL 中使用声明

图 16-27中使用的同一个编辑器，也可用于基于用户和设备声明以及目标资源属性来构建表达式。举一个简单的例子，让我们扩展之前构建的表达式——该表达式允许财务用户和管理人员组的成员访问——增加一个要求：用户不得为供应商。

为此，添加一条规则，指明“员工类型”不等于“供应商”，如图 16-28所示。您会看到，下拉列表中已预填充了我们在创建声明类型时定义的推荐值列表。

![Excluding vendors from access to data](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663530.webp)

图 16-28. 将供应商排除在数据访问之外

##### 审核

你可以运用我们刚刚探讨过的文件访问概念来配置审核。这极大地提升了 Windows 中文件系统审核功能的实用性。以往，审核功能往往会造成信息过载，因为在配置需要审核哪些操作方面缺乏灵活性。

考虑到能够基于用户、设备和资源属性构建表达式，你可以配置一条审核规则，仅审核对包含个人身份信息( Personally Identifiable Information ,PII )的资源的访问，如图 16-29 所示。




![Configuring auditing of access to personally identifiable information](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663531.webp)


图 16-29. 配置对个人身份信息访问的审核

### 16.9. 总结

安全始终重要，而当涉及对组织网络的访问时，它更是至关重要。我们希望本章能让您理解，如何对整个域( Domain )或单个对象的各个属性( Property )允许或拒绝访问权限( Permission )。审核( Auditing )也是安全的一部分，而预先设计好相关机制——使其能够持续运行，或在需要时随时启用——是跟踪此类系统的最佳方式。

向对象分配权限和审核条目( Auditing Entry )表面上似乎很简单。然而，一旦开始深入探究设置权限和审核条目的艺术，就会很快发现需要考虑的事项非常多。全局设计( Global Design )是必要的第一步。动态访问控制( Dynamic Access Control ,DAC)使规划变得更加重要，因为它能够针对活动目录( Active Directory ,AD)中的各个属性值( Attribute Value )创建安全依赖关系( Security Dependency )。

尽管以后通过添加额外容器( Container )来扩展目录树( Tree )很少会成为问题，但在大型目录树中，制定一些总体准则或规则，以便为整个设计和重新设计过程赋予一定的结构感，是很有意义的。理想情况下，我们在此处展示的黄金规则( Golden Rule )和表格应能让您规划和实施合理的权限方案( Permission Scheme )，而这正是本章的目标。

---

## 第 17 章 设计和实现架构扩展

在考虑扩展 Active Directory 架构时，需要牢记几项重要原则：

- Microsoft 设计 Active Directory 时，已经包含了大多数组织通常需要的对象和属性。但 Microsoft 无法预先知道每家公司需要保存的所有对象类型和业务属性，因此架构本身被设计为可以扩展。如果某些数据需要在日常工作中使用，那么对相应对象和属性的设计就不应草率处理。管理员需要理解架构的作用，以及如何安全地扩展架构。扩展架构是一种解决实际问题的有效方式；如果不了解这种可能性，就可能无法意识到它正是某个问题的合适解决方案。
- 架构扩展必须经过认真设计，因为新建的类或属性会成为架构中的永久组成部分。在 Windows Server 2003 及更高版本的林中，可以禁用或重新定义架构对象，但不能将其彻底删除。
- 尽管扩展 Active Directory 并不困难，许多组织仍然担心架构扩展会影响现有环境。Windows 2000 中一个较大的障碍是：每次扩展部分属性集（Partial Attribute Set，即向全局编录添加属性）时，都需要对所有全局编录（Global Catalog，GC）服务器执行完整重新同步。Microsoft 在 Windows Server 2003 中解决了这个问题，不再要求执行完整重新同步。

本章将介绍从设计到实施架构扩展的完整过程，并讨论如何避免常见问题。我们会先分析如何决定是否需要修改架构，再介绍类和属性的设计方式，最后说明如何实际创建架构扩展，以及管理过程中需要注意的事项。

本章不会尝试列举所有可能的架构扩展示例，因为组织需要的数据类型各不相同。示例主要使用一个新的通用类，以及对默认用户对象添加少量属性。涉及修改现有类时，我们将以扩展用户对象类为例。

> **注意**：如果尚未阅读第 5 章，建议先阅读该章，以充分理解 Active Directory 架构。本章将直接使用第 5 章介绍的相关概念。

### 17.1 在组织中指定负责人

如果组织尚未指定专人集中管理对象标识符（Object Identifier，OID）命名空间，就应当明确这一职责。负责 OID 的管理员需要完成以下工作：

- 获取组织可用的 OID 命名空间；
- 为该命名空间设计适合组织使用的层次结构；
- 维护命名空间结构图和已经分配的 OID 清单；
- 根据需要为新的架构类和属性分配唯一 OID；
- 记录每个 OID 的用途、申请原因，以及对应架构扩展的目标。

每当组织需要在架构中添加新的类或属性时，OID 管理员都应为其分配唯一 OID，并将相关信息记录在案。请记住，除了 Active Directory，组织中的其他团队也可能需要使用 OID。例如，其他 LDAP 目录和简单网络管理协议（Simple Network Management Protocol，SNMP）应用程序同样会使用 OID。

Active Directory 管理员则负责为林设计和创建适当的架构类，并实施第三方应用程序所需的架构扩展。其职责包括：根据组织内部的需求实际修改架构；避免创建功能重复的对象；合理利用继承；为需要高效查询的属性建立索引；以及确保部分属性集包含正确的属性。

> **注意**：如果你正在开发会修改其他组织架构的代码，例如某个软件产品的安装程序，随附文档应明确列出将创建的类和属性，并解释创建它们的原因。执行架构修改的代码需要使用具有“架构管理员（Schema Admins）”组权限的账户运行，因为许多组织默认不会将任何用户加入该组。

更好的做法是向组织提供用于架构修改的 LDIF 文件。这样，组织可以先审查实际变更，再将其与其他架构修改合并到批量更新流程中，从而更容易完成测试和生产部署。一些大型组织有严格的架构变更控制流程，要求所有变更都必须以 LDIF 文件形式提交。在这种组织中，如果没有提供所要求的 LDIF 文件，架构更新可能会被拒绝。

OID 管理员与 Active Directory 管理员不一定由不同人员担任；在实际组织中，两项职责完全可能由同一个人或同一团队负责。

### 17.2 更改架构前的考量

在决定修改架构之前，不仅要检查命名空间，还要充分了解计划存储在 Active Directory 中的数据。只有先明确数据的内容和用途，才能判断需要做出哪些架构更改，以及这些更改可能产生什么影响。

#### 设计数据

无论组织采用哪种方式将数据迁移到 Active Directory，最终都必须明确需要在目录对象中保存哪些数据。

例如，是否可以使用用户对象现有的 `physicalDeliveryOfficeName` 属性？是否需要使用 `telephonePager`？在迁移过程中，是否要合并办公地点清单和电话数据库？如果还需要记录员工掌握的语言、持有的资质、鞋码、衬衫尺码、子女数量或其他信息，又应该如何处理？

其中一部分属性已经存在于 Active Directory 架构中，另一部分则没有。你必须决定哪些数据确实需要加入目录。并不是所有数据都适合保存在 Active Directory 中。即使在目录中保存鞋码数据在技术上没有问题，也未必具有业务价值。

应当考虑这样一个问题：这些数据是否需要在某个域的所有域控制器（Domain Controller，DC）或林中的所有全局编录服务器上复制和保存？

对于某些数据，应用程序分区（Application Partition）、Active Directory 轻型目录服务（Active Directory Lightweight Directory Services，AD LDS），甚至 SQL Server 数据库可能是更合适的存储位置。当数据具有敏感性或保密性时，尤其应考虑将其存储在 Active Directory 林之外。

还要记住，添加到目录中的每项数据都需要参与复制。这会增加网络流量和存储需求，也可能延长新域控制器的部署时间。如果数据经常发生变化，还必须考虑额外的复制负载。复制负载过高时，额外开销可能导致整个目录的复制延迟增加。

#### 是否真的需要修改架构

当发现 Active Directory 架构缺少某个属性时，首先要判断修改架构是否确实是解决问题的最佳方式。

例如，发现架构缺少一整套对象和多个属性，与发现打印机对象缺少一个用于记录“需要为打印机补充碳粉的人员”的属性，是完全不同的情况。即使只是希望在现有对象上增加三个属性，也没有规定必须立即修改架构。这取决于实际需求和可用方案。

在做出决定之前，应先检查现有对象和属性，看看是否已经有可以满足需求的字段。

假设需要在用户对象中保存员工识别编号（Staff Identification Number）。此时应先检查用户对象是否已有某个尚未使用、且适合保存该编号的属性。如果存在合适的属性，就可以避免修改架构。

例如，莱斯特大学（Leicester University）曾需要为大量学生保存一个用于识别申请人的编号。英国大学和学院招生服务机构（Universities and Colleges Admissions Service，UCAS）会在申请人开始申请时分配一个 10 位数字的 Personal ID（也称 UCAS ID）。它用于识别 UCAS 申请记录，并非由每所大学分配的内部学籍号，也不应被描述为贯穿学生整个本科阶段的永久学籍标识。若大学需要内部学生编号，应由大学自身的学生信息系统分配并维护。参见 [UCAS：术语说明](https://www.ucas.com/ucas-terms-explained)。

默认架构中没有名为 `UCAS-Number` 的属性，因此当时有两种选择：寻找一个名称和用途合适、但尚未使用的现有属性，或者修改架构创建新属性。

原案例曾考虑将 `employeeID` 用于保存 UCAS 编号，但这只能作为历史案例看待，不应直接当作当前设计建议。UCAS 编号标识学生，而 `employeeID` 的语义是员工编号；两者并不相同。若组织没有正式定义一个跨员工、学生等主体通用的标识语义，就不应为了避免架构扩展而复用 `employeeID`。更稳妥的方案是选择语义完全匹配且已获授权的现有属性；如果不存在这样的属性，就创建专用自定义属性。

这个例子真正要说明的是：修改架构之前应先检查现有属性，但“属性当前没有值”并不等于“属性可以被任意改作他用”。

> **警告**：不要将基础架构属性改作与其原始用途无关的数据字段。Windows 后续版本、Exchange 或第三方应用程序可能会基于该属性的原始语义作出假设。如果已经错误复用某个属性，后续可能需要迁移数据、创建正确的自定义属性，并更新所有依赖该属性的应用程序。

如果林中已经安装 Microsoft Exchange，架构中通常会有一组可供收件人管理使用的扩展属性。Exchange 提供 15 个单值自定义属性（`CustomAttribute1` 至 `CustomAttribute15`，对应 AD 中的 `ms-Exch-Extension-Attribute1` 至 `ms-Exch-Extension-Attribute15`），以及 5 个多值扩展自定义属性（`ExtensionCustomAttribute1` 至 `ExtensionCustomAttribute5`）。Exchange 2010 SP2 及之后版本还在架构中加入 `ms-Exch-Extension-Attribute-16` 至 `-45`，但这些属性保留供 Exchange 将来功能使用，不应使用非 Exchange 工具自行写入。只有在 Exchange 架构已安装、属性尚未被组织中的其他流程占用，并且邮件/目录服务负责人同意的情况下，才应将前 15 个自定义属性用于组织数据。参见 [Microsoft：Exchange 自定义属性](https://learn.microsoft.com/en-us/Exchange/recipients/mailbox-custom-attributes)。

在少数情况下，使用扩展属性或未使用的现有属性确实很方便。但如果需要保存 20 或 30 个复杂属性，而且每个属性都有特定语法；或者需要创建 20 种对象类型，每种对象又包含 30 个属性，那么继续使用这些备用属性就会变得困难。这时就需要从整体上重新设计数据模型。

#### 从全局角度进行设计

在列出所有数据后，如果发现现有架构无法保存这些数据，或者无法以合适的方式保存，就需要考虑组织架构的长期设计。对于每个准备新增的类或属性，都应考虑以下问题：

- **该类或属性是否已经以某种形式存在？**

  先检查该属性是否已经包含在默认架构中，或者是否已经由其他管理员创建。如果已经存在，应先判断能否直接使用。如果无法满足需求，则需要进一步考虑修改现有属性，还是创建新的属性。

  如果现有属性已经没有用途，也可以考虑创建新属性、迁移现有数据，再将旧属性标记为失效。以上都是需要事先评估的方案。

- **该类或属性只服务于某个特定用途，还是可能被组织中的其他团队使用？**

  如果它只用于一个特定应用，提出变更的一方应清楚自己需要什么。如果其他团队也可能使用该类或属性，就应当考虑更广泛的需求，确保其设计能够适应未来的扩展，并且不会因为更新架构对象而影响现有对象实例。

  例如，设计属性时应考虑语法（Syntax）以及字符串或整数的最大值和最小值是否合适。假设现在创建了一个长度为 5 至 20 个字符的 `CASE_INSENSITIVE_STRING` 属性，日后却需要将其改为长度相同的 `CASE_SENSITIVE_STRING`。由于属性创建后无法直接更改语法，因此只能创建新属性并迁移数据。

- **是否正在通过新增属性扩展现有类？**

  如果是，应该考虑将这些属性放入一个辅助类（Auxiliary Class），再将辅助类添加到目标对象，而不是直接把每个属性都加入现有类。

- **是否要为通常通过标准 GUI 工具管理的类增加属性？**

  例如，管理员可能使用 Active Directory 用户和计算机（Active Directory Users and Computers，ADUC）管理用户对象。新添加的属性不会自动显示在现有 GUI 中，因此可能需要修改管理工具，或者扩展工具（如果支持）。在设计扩展时，必须考虑这些变更对现有工具和自定义管理工具的影响。

归纳起来，架构设计需要回答四个问题：

- 这项更改是否适用于该对象的所有潜在用途和使用者？
- 这项更改是否会影响将来对该对象或其他对象进行的扩展？
- 这项更改现在或将来是否会影响其他团队或人员？
- 这项更改是否会影响组织内部或外部人员正在开发的应用程序？

> **注意**：与规划 OID 命名空间一样，类和属性也应使用合理的名称。建议使用能够唯一标识组织的前缀，并采用由连字符分隔、单词首字母大写的命名方式。有关前缀选择的更多说明，请参阅下面的侧栏。

#### 选择合理的命名前缀

乍看之下，为架构扩展使用唯一前缀似乎并不重要。但如果另一家公司使用了相同的前缀，问题就可能变得十分棘手，尤其是在该公司是应用程序供应商的情况下。

例如，假设 MyCorp Financial Services 使用 `myCorp` 作为架构扩展前缀，并创建了两个属性：`myCorpAttrib1` 和 `myCorpAttrib2`。后来，MyCorp Financial Services 从另一家公司 MyCorp Software Solutions 购买了一套软件，而该软件也使用了相同的属性名称。

此时，MyCorp Financial Services 就会陷入困境。它只能考虑修改自己原有属性的名称及其所有引用，才能让新购买的软件正常使用。如果不重命名原有属性，就无法在目录中再次创建同名属性。

还有一条重要原则：不要修改默认系统属性。这样可以避免与操作系统预期使用的属性发生冲突，降低系统升级或与 Exchange 等其他应用程序配合使用时出现问题的风险。向现有类添加额外属性通常没有问题，但应避免改变已有属性的定义或原始用途。

### 17.3 创建架构扩展

可以通过三种方式修改 Active Directory 架构：

- 使用 Active Directory Schema MMC 管理单元；
- 使用 LDIF 文件；
- 通过 ADSI 或 LDAP 以编程方式修改架构。

Active Directory Schema MMC 管理单元的使用方式比较直观，本章不会花太多篇幅介绍其基本操作；后面会在讨论 Schema Master FSMO 角色时再次涉及。通常不建议直接使用该管理单元在生产环境中实施架构扩展。更推荐使用 LDIF 文件，因为 LDIF 是一种特殊格式的文本文件，易于审阅、记录和归档。大多数供应商也会提供包含架构扩展内容的 LDIF 文件，供管理员检查并在合适的时间导入。

手工编写完整的 LDIF 架构扩展文件可能比较繁琐。一个更方便的方式是先在开发林（Development Forest）或 AD LDS 实例中，使用 Active Directory Schema MMC 管理单元创建架构扩展。完成后，再通过 `ldifde` 或 AD Schema Analyzer 将更改导出为 LDIF 文件，并将该文件交付给生产环境管理员。有关 AD LDS 和 AD Schema Analyzer 的更多信息，请参阅第 20 章。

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

##### 允许在 Windows 2000 上修改架构

在 Windows 2000 中，还需要解除一项额外限制，Schema Master FSMO 角色持有者才会允许修改架构。

首先，执行架构修改的用户必须属于位于林根域中的 Schema Admins 组。其次，还需要在准备执行修改的域控制器上调整注册表。

在 Schema Master 本身上，使用 `regedt32.exe` 或 `regedit.exe` 打开注册表，定位到：

~~~
HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters
~~~

创建一个名为 `Schema Update Allowed` 的 `REG_DWORD` 值，并将其设置为 `1`。完成后，该域控制器就允许执行架构修改。

也可以将以下内容保存为扩展名为 `.reg` 的文件，然后在需要启用架构更新的域控制器上运行：

~~~
REGEDIT4
[HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\NTDS\Parameters]
"Schema Update Allowed"=dword:00000001
~~~

在目标域控制器上完成注册表设置，并确保执行修改的账户属于 Schema Admins 组后，就可以在该域控制器上执行架构更改。

#### 架构缓存

每台域控制器都会在内存中保存一份完整的 Active Directory 架构副本，这份副本称为*架构缓存（Schema Cache）*。其主要用途是在系统根据名称查询架构对象 OID 时，提供快速响应。

架构缓存实际上由一组哈希表构成，其中包含系统已知的所有 `classSchema` 和 `attributeSchema` 对象，以及用于快速查找的索引。例如，`attributeSchema` 对象会根据 `attributeID`、`mAPIId` 和 `lDAPDisplayName` 建立索引；`classSchema` 对象则会根据 `governsID` 和 `lDAPDisplayName` 建立索引。

域控制器启动时会加载架构缓存。架构发生更新后，系统还会在后续的五分钟更新周期中重新加载缓存。如果刚刚创建了新的类或属性，并且需要立即使用它们，也可以手动触发缓存刷新。

将架构缓存在内存中，是为了让需要频繁访问架构的操作能够快速完成。如果每次创建对象时都直接访问并解析完整架构，系统需要执行大量检查，并设置对象的默认值，性能开销会很高。因此，底层架构发生变化后，缓存不会立即同步，而是存在一定延迟。实际环境中，架构通常也是批量更新的。如果在一次五分钟更新完成后仍持续创建架构对象，系统会在后续周期继续按五分钟间隔刷新缓存。

在底层架构已经更新、但缓存尚未刷新这段时间内，系统无法根据新类或新属性创建对象实例。原因是对象创建过程使用的是缓存，而不是直接查询底层架构。此时尝试创建对象可能会失败。

如果需要立即刷新架构缓存，可以修改 RootDSE 上的特殊操作属性。后面介绍如何使用 Schema MMC 管理单元创建和禁用类时，还会再次涉及这一操作。类似地，将架构对象标记为失效后，变更也要等到缓存刷新才会完全生效。

虽然缓存刷新之前不能使用新类或新属性创建对象实例，但仍然可以将刚创建的属性或类添加到其他正在创建的类中。原因是这类操作可以通过 OID 引用属性或类，无需根据名称在架构缓存中查找。Active Directory 仍然会执行验证数据有效性的系统检查，但这些检查针对的是底层架构，而不是缓存。

因此，如果在类定义中使用 `lDAPDisplayName` 引用新属性，就需要先刷新架构缓存，以便系统查找该属性对应的 OID；如果直接使用 OID，则可以跳过这一步。

#### Schema Master FSMO

Schema Master 是五个灵活单主机操作（Flexible Single Master Operations，FSMO）角色之一，负责协调架构更改。通过将架构修改集中到一台域控制器，可以避免多个管理员或应用程序同时在不同域控制器上修改架构。

部署 Active Directory 时，林根域中的第一台域控制器会自动成为 Schema Master。之后，所有架构修改都需要由当前 Schema Master 协调。

可以通过以下三种方式转移 Schema Master 角色：

- 使用 Microsoft 管理控制台（MMC）中的 Active Directory Schema 管理单元；
- 使用 `ntdsutil` 工具；
- 使用 ADSI 或 LDAP 编写代码进行转移。

使用 Active Directory Schema MMC 管理单元转移角色的过程比较简单。首先，连接到准备成为新 Schema Master 的域控制器，然后在管理单元中选择更改操作主机。

具体步骤如下：

1. 启动 MMC，并打开 Active Directory Schema 管理单元。
2. 在左侧作用域窗格中右键单击“Active Directory Schema”。
3. 选择“更改 Active Directory 域控制器”，连接到准备接管角色的服务器。
4. 再次右键单击“Active Directory Schema”，选择“操作主机（Operations Master）”。
5. 在弹出的对话框中确认当前角色持有者，并单击“更改”，将角色转移到当前连接的服务器。

图 17-1 展示了操作主机对话框。

![Transferring the schema master FSMO](./image/17.%20Designing%20and%20Implementing%20Schema%20Extensions/httpatomoreillycomsourceoreillyimages1663532.webp)

图 17-1. 转移 Schema Master FSMO 角色

如果 Schema Master 永久不可用，例如硬件故障或操作系统损坏，就需要在另一台域控制器上*夺取（Seize）*该角色。夺取 FSMO 角色需要使用 `ntdsutil`。有关 FSMO 角色夺取的详细说明，请参阅第 18 章。

#### 使用 LDIF 扩展架构

扩展 Active Directory 架构最常用的方法之一是使用 LDAP 数据交换格式（LDAP Data Interchange Format，LDIF）。LDIF 在 RFC 2849 中定义，使用人类可读的文本文件表示目录数据。管理员既可以使用 LDIF 导出 Active Directory 中的数据，也可以通过 LDIF 添加、修改或删除目录数据。

Windows Server 自带的 `ldifde` 程序可以导入和导出 LDIF 文件。要导入 LDIF 文件，可以运行：

~~~
C:\> ldifde -v -i -f import.ldf
~~~

其中，`import.ldf` 是要导入的 LDIF 文件名。

LDIF 文件由一个或多个条目组成，每个条目描述需要添加、替换或删除的属性。格式比较简单，但语法要求严格。下面的示例展示了如何在 Users 容器中创建一个组对象：

~~~
dn: cn=mygroup,cn=users,dc=mycorp,dc=com
changetype: add
objectclass: group
description: My Group
member: cn=administrator,cn=users,dc=mycorp,dc=com
member: cn=guest,cn=users,dc=mycorp,dc=com
~~~

第一行必须指定对象的 DN。第二行是 `changetype`，可使用 `add`、`modify`、`modrdn` 或 `delete`。如果使用 `add`，就必须提供创建该对象所需的全部必需属性。本例中的组对象只需要指定 `objectClass`；`cn` 已经包含在 DN 中，因此不需要单独指定。

> **注意**：Windows 2000 Active Directory 还要求在创建新用户和组时指定 `sAMAccountName` 属性。

使用 LDIF 创建可移植的架构扩展也很方便。只需在 LDIF 文件中添加或修改所需的 `classSchema` 和 `attributeSchema` 对象，管理员就可以使用 Windows 自带的 `ldifde` 或其他 LDIF 客户端将其导入 Active Directory。

下面的 LDIF 示例会创建一个 Unicode 字符串属性，以及一个包含该属性的辅助类。示例中的 OID 是占位符，导入前必须替换为组织已分配的企业 OID 命名空间下的唯一 OID；不要直接在生产林中使用 `1.2.3.4` 之类的示例编号。对于 Unicode 字符串，`attributeSyntax` 与 `oMSyntax` 应使用匹配的组合 `2.5.5.12` 和 `64`。如果选择 `oMSyntax: 127`，还必须按语法要求提供 `oMObjectClass`。

~~~
dn: cn=myCorp-ITUserBuilding,cn=schema,cn=configuration,dc=X
changetype: add
attributeID: 1.3.6.1.4.1.<EnterpriseNumber>.<AttributeArc>
attributeSyntax: 2.5.5.12
oMSyntax: 64
isSingleValued: TRUE
lDAPDisplayName: myCorp-ITUserBuilding
adminDisplayName: MyCorp IT User Building
searchFlags: 0
isMemberOfPartialAttributeSet: FALSE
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
governsID: 1.3.6.1.4.1.<EnterpriseNumber>.<ClassArc>
objectClassCategory: 3
subClassOf: top
mayContain: myCorp-ITUserBuilding

dn:
changetype: modify
add: schemaUpdateNow
schemaUpdateNow: 1
-
~~~

> **注意**：`schemaIDGUID` 在新增 `attributeSchema` 或 `classSchema` 对象时可由目录服务自动生成；如果同一架构扩展需要部署到多个独立林，并且要在这些林中使用相同的对象类型 ACE，应预先分配并在各林保持一致的 `schemaIDGUID`。`isMemberOfPartialAttributeSet: FALSE` 表示该属性默认不复制到全局编录；只有在确有跨域查询需求时才应将其加入部分属性集。参见 [Microsoft：定义新属性](https://learn.microsoft.com/en-us/windows/win32/ad/defining-a-new-attribute) 和 [Microsoft：属性语法](https://learn.microsoft.com/en-us/windows/win32/ad/syntaxes-for-attributes-in-active-directory-domain-services)。

导入这个示例前，需要将占位符 DN 替换为实际的架构命名上下文（Schema Naming Context，Schema NC）的 DN。可以使用 `ldifde` 的 `-c` 开关和宏扩展功能完成替换：

~~~
C:\> ldifde -i -f schema-extension.ldf -c "cn=schema,cn=configuration,dc=x" "#schemaNamingContext"
~~~

前面已经提到，创建 `attributeSchema` 和 `classSchema` 对象时，必须提供所有必需属性，而且创建顺序也很重要。由于新类需要引用新属性，因此必须先创建属性。

此外，在通过 `lDAPDisplayName` 引用新属性之前，还需要刷新架构缓存。否则，系统可能无法根据名称查找到新属性。为此，需要对 RootDSE（空 DN）执行修改操作，并写入 `schemaUpdateNow` 属性。

> **注意**：如果在 `myCorp-ITUser` 类的 `mayContain` 属性中直接使用前面分配给该属性的 OID，而不是使用 `lDAPDisplayName` 值 `myCorp-ITUserBuilding`，就可以跳过创建属性后的架构缓存刷新。因为使用 OID 时，系统不需要通过名称查找属性。

使用 LDIF 实施架构扩展有两个主要优势。首先，LDIF 是人类可读且语法明确的格式，管理员可以审查实际将要执行的操作。如果使用管理员无法查看源代码的程序进行修改，就很难了解其具体变更。其次，LDIF 文件本身也可以作为架构扩展的文档。由于它只是文本文件，架构管理员可以将其归档，以便以后准确查看某个应用程序曾经实施过哪些修改。

#### 修改架构时系统执行的检查

创建新的类或属性时，Active Directory 会执行一系列检查，以确认架构数据有效。表 17-1 列出了创建属性时系统执行的检查，表 17-2 列出了创建类时执行的检查。

表 17-1. 创建新属性时系统执行的检查

| 属性 | 系统执行的检查 |
| --- | --- |
| `lDAPDisplayName` | 在 Active Directory 中必须唯一。 |
| `attributeId` | 在 Active Directory 中必须唯一。 |
| `mapiId` | 如果存在，在 Active Directory 中必须唯一。 |
| `schemaIDGUID` | 在 Active Directory 中必须唯一。 |
| `attributeSyntax` | 必须与 `oMSyntax` 相匹配。 |
| `oMSyntax` | 必须与 `attributeSyntax` 相匹配。 |
| `rangeLower` | 如果同时设置了 `rangeUpper`，则必须满足 `rangeUpper > rangeLower`。 |
| `rangeUpper` | 如果同时设置了 `rangeLower`，则必须满足 `rangeUpper > rangeLower`。 |
| `linkID` | 在 Active Directory 中必须唯一；反向链接必须有对应的正向链接。 |
| `searchFlags` | 如果属性用于模糊名称解析（Ambiguous Name Resolution，ANR），其语法必须是 Unicode 或 Teletex。 |

表 17-2. 创建新类时系统执行的检查

| 属性 | 系统执行的检查 |
| --- | --- |
| `lDAPDisplayName` | 在 Active Directory 中必须唯一。 |
| `governsID` | 在 Active Directory 中必须唯一。 |
| `schemaIDGUID` | 在 Active Directory 中必须唯一。 |
| `subClassOf` | 必须符合 X.500 规范。例如，辅助类不能继承结构类，抽象类只能继承其他抽象类。该属性引用的类必须已经存在。 |
| `rDNAttID` | 对应属性的语法必须是 Unicode 字符串。 |
| `mayContain` | 引用的属性必须已经在架构中定义。 |
| `systemMayContain` | 所引用的属性必须已经存在。 |
| `mustContain` | 所引用的属性必须已经存在。 |
| `systemMustContain` | 所引用的属性必须已经存在。 |
| `auxiliaryClass` | 所引用的类必须已经存在，并且其 `objectClassCategory` 必须为 `88-Class` 或 `Auxiliary`。 |
| `systemAuxiliaryClass` | 所引用的类必须已经存在，并且其 `objectClassCategory` 必须为 `88-Class` 或 `Auxiliary`。 |
| `possSuperiors` | 所引用的类必须已经存在，并且其 `objectClassCategory` 必须为 `88-Class` 或 `Structural Class`。 |
| `systemPossSuperiors` | 所引用的类必须已经存在，并且其 `objectClassCategory` 必须为 `88-Class` 或 `Structural Class`。 |

#### 使类和属性失效

Active Directory 不允许从架构中物理删除架构对象。`isDefunct` 属性从 Windows 2000 起就可用于将类或属性标记为失效；设置为 `TRUE` 后，该架构对象不能再用于创建新对象或修改现有对象。需要区分的是：Windows Server 2003 林功能级别引入了更宽松的架构标识符唯一性规则，只有在该级别或更高版本中，某些失效类或属性的 LDAP 显示名称、OID 等标识符才可以在满足约束的情况下重新使用。该功能使管理员能够停用不再使用的架构对象，并在设计错误或 OID 冲突时规划替代对象。

如果某个类或属性已经不再需要，可以将其禁用，这通常称为将架构对象标记为*失效（Defunct）*。可以将架构对象的 `isDefunct` 属性设置为 `TRUE`，也可以在 Active Directory Schema MMC 管理单元中取消选中“属性处于活动状态”或“类处于活动状态”选项。

要使属性成功失效，系统会检查该属性是否仍被任何未失效类用作必需属性或可选属性，以及它是否仍被用作某个类的 RDN 属性（`rDNAttID`）。

要使类成功失效，系统会检查该类是否仍被其他未失效类用作父类、辅助类或可能的上级类。如果以后需要重新启用该架构对象，可以将 `isDefunct` 设置为 `FALSE`。重新启用时，系统会执行与创建相应类型架构对象时相同的检查。

> **注意**：若要在 Active Directory Schema MMC 管理单元中查看已经失效的属性和类，需要启用失效对象的显示。可以通过“视图”→“失效对象”完成。

将架构对象标记为失效，不会删除 Active Directory 中已经保存的相关数据。因此，在使类失效之前，应先从目录中删除该类的所有实例；在使属性失效之前，也应清除所有对象上该属性的值。

架构对象失效后，系统会将其视为不可用于创建新实例或写入新值。尝试创建该类的对象，或向现有对象写入该失效属性，都会失败。不过，作为失效类实例的对象仍然可以删除。

当林功能级别低于 Windows Server 2003 时，搜索过滤器中提到失效类或属性的行为与它们仍处于活动状态时相同。林功能级别达到 Windows Server 2003 或更高版本后，失效属性的实例值不能再读取；失效类的实例仍可通过 `(objectClass=*)` 搜索找到。读取架构对象中引用失效类或属性的 OID 型属性时，目录服务返回相应 OID，而不是失效对象的 `lDAPDisplayName`。因此，在失效属性之前必须先清除现有对象中的属性值，并在失效类之前确认现有实例已迁移或清理。参见 [MS-ADTS：失效属性和类的影响](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/fe577946-f34c-4a34-a38d-5a67f8943229)。

> **注意**：架构对象失效后，其 `distinguishedName`、OID 和 `lDAPDisplayName` 仍然保留在 Schema NC 中。林功能级别低于 Windows Server 2003 时，失效对象仍参与标识符唯一性检查，不能直接复用这些值；达到 Windows Server 2003 或更高林功能级别后，通常可以在满足约束的情况下复用失效对象的 `lDAPDisplayName`、OID 或 GUID。例外是：若属性被用作某个类的 RDN 属性（`rDNAttID`），或其 `systemFlags` 包含 `FLAG_ATTR_IS_RDN`，相应标识符仍受唯一性约束。不要仅凭对象已失效就假定其所有标识符都可安全复用。参见 [MS-ADTS：架构属性唯一性规则](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9)。

#### 缓解架构冲突

有些扩展 Active Directory 架构的应用程序并没有遵循本章介绍的最佳实践。最严重的情况之一是：第三方使用了 Microsoft OID 命名空间中的任意 OID。管理员导入这些架构扩展时，操作可能成功，表面上也没有任何问题。但如果 Microsoft 后来在自己的架构更新中使用了相同 OID，就可能导致林升级失败，例如在运行 `adprep` 时无法完成架构升级。

在 Windows Server 2008 之前，可以直接编辑 `adprep` 使用的 LDIF 文件，绕过冲突。但这样做会使林中的基础架构偏离 Microsoft 随各版本 Active Directory 提供的标准架构。

为避免这种情况，Microsoft 从 Windows Server 2008 开始修改了 `adprep` 过程，要求其使用的 Microsoft 架构更新 LDIF 文件通过数字签名验证。数字签名用于确保这些随安装介质提供的更新文件没有被修改或篡改。

> **注意**：这里的签名要求针对 `adprep` 使用的 Microsoft 更新文件及其编录文件（Catalog File），不是所有管理员自编的 LDIF 文件都必须经过 Microsoft 签名。自定义架构扩展仍可使用 `ldifde` 导入，但必须自行保证 OID、语法、GUID、依赖顺序和变更审查正确。`ldifde` 提供了 `----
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

| 属性名称 | 示例值及含义 |
| --- | --- |
| `Trustee` | 指定获得或被拒绝访问权限的安全主体。 |
| `AccessMask` | 指定授予的访问权限，例如对特定属性的写入权限。 |
| `AceType` | 指定这是一个允许访问的 ACE。 |
| `AceFlags` | 指示该 ACE 仅通过继承应用于对象；子对象可以继续继承此 ACE。 |
| `Flags` | 指示同时设置了 `ObjectType` 和 `InheritedObjectType`。 |
| `ObjectType` | `description` 属性的 `schemaIDGUID`。 |
| `InheritedObjectType` | `User` 类的 `schemaIDGUID`。 |

目录权限通常由 DACL 中的 ACE 与调用主体的安全上下文共同决定。如果普通访问检查结束后仍有请求权限未满足，访问就会失败。显式拒绝 ACE 可以用于排除本来可能由较宽泛的允许规则授予的权限，但最终结果取决于 ACE 顺序、请求掩码、对象类型等因素，以及适用的其他安全规则。

这种权限模型允许不同用户或组对同一个对象拥有不同且非常细粒度的权限。例如，可以允许所有用户读取电话号码和电子邮件地址，但只允许特定用户修改描述属性。

#### 属性集、验证写入与扩展权限

AD 通过属性集（Property Set）、验证写入（Validated Write）与扩展权限（Extended Right）支持更加细粒度的目录访问控制。三者虽然都可通过对象特定 ACE 引用，却代表不同类型的操作。

这些权限定义以 `controlAccessRight` 对象保存在配置命名上下文的 `CN=Extended-Rights` 容器中。ACE 可以通过相应的 `rightsGuid` 引用这些定义，同时通过访问掩码表达实际请求的操作类型。

> **注意**：属性集、验证写入和扩展权限都以 `controlAccessRight` 对象的形式存储。可以使用 LDP 或 ADSI Edit 等能够查看对象全部属性值的工具，检查对象的 `validAccesses` 属性，从而判断它属于哪一种 `controlAccessRight` 类型。

三种类型对应的 `validAccesses` 值分别为：

- 属性集：`48`
- 验证写入：`8`
- 扩展权限：`256`

更多信息请参阅[此网站](http://bit.ly/YEGdJg)。

属性集将多个目录属性组织在一个权限集合中。通过引用属性集的 GUID，一条 Read Property 或 Write Property ACE 可以控制该集合中相应属性的访问权限，从而减少逐项为属性设置权限的管理开销。属性与属性集的关联由属性架构定义中的 `attributeSecurityGUID` 表示。

默认林中包含多个预定义属性集，例如个人信息（Personal Information）、公共信息（Public Information）、Web 信息（Web Information）和账户限制（Account Restrictions）。管理员也可以根据需要创建自己的属性集。Exchange 还会添加若干属性集，以简化权限委派，例如 Exchange-Personal-Information 和 Exchange-Information。

属性集虽然简化了目录权限管理，但也存在一个重要限制：**一个属性只能属于一个属性集**。许多基础架构属性已经被分配到现有属性集中。虽然其中大部分属性可以从原属性集中移除，或移动到其他属性集，但无法保证这种调整不会影响依赖这些属性的应用程序。因此，通常更安全的做法是：只为自己添加到目录中的自定义属性创建并管理属性集。

验证写入允许主体在满足服务端额外验证规则时修改属性值。它不同于一般的 Write Property 权限：拥有验证写入权限不意味着可以写入该属性的任意值。验证逻辑由目录服务实现，管理员仅创建一个权限定义对象并不会使 AD 自动支持新的验证逻辑。原书列举了以下常见验证写入：

- 服务主体名称（Service Principal Name，SPN）的验证写入；
- DNS 主机名（DNS Host Name）的验证写入；
- 将自身添加为某个组的成员或从组中移除自身。

扩展权限表示目录服务或应用程序定义的特定操作。例如 Change Password 和 Reset Password 是不同的权限：前者用于密码更改，后者用于设置新密码时相应的重置操作。自定义 `controlAccessRight` 对象只定义用于标识该权限的信息，不会自动实现新的服务端操作；需要由使用该权限的组件执行相关检查。

#### 继承权限与显式权限

“拒绝优先于允许”并不是可以脱离 ACE 顺序理解的绝对规则。AD 的对象访问检查会结合 DACL 中 ACE 的实际顺序、适用范围和请求权限进行判断。理解规范顺序（Canonical Order）时，尤其需要区分显式 ACE 与继承 ACE。

显式 ACE 是直接配置在目标对象 DACL 上的条目；继承 ACE 则来自上级容器，并依据继承标志、目标对象类型和继承保护等条件传播。继承 ACE 并不是简单复制父容器上的所有权限。

对于常见的规范排序 DACL，可以按以下方式理解不同 ACE 的处理关系：

1. 在同一相应的显式或继承层级内，通常先排列拒绝 ACE，再排列允许 ACE。
2. 显式 ACE 位于继承 ACE 之前。
3. 继承 ACE 通常按继承来源组织，来自较近祖先的条目先于较远祖先的条目；同一来源仍需考虑 ACE 类型及相关排序规则。

访问检查按 DACL 实际顺序处理适用 ACE。如果允许 ACE 已满足请求中的某些权限位，后续拒绝 ACE 对这些已满足权限位的影响不能简单按“拒绝覆盖允许”理解。排查继承效果时，应同时查看目标对象实际 DACL、ACE 继承来源、SID、GUID 和访问掩码，而不能只根据权限在目录树中配置的位置推断结果。


#### 默认安全描述符

`defaultSecurityDescriptor` 是 `classSchema` 类定义上的属性，用于以*安全描述符定义语言*（SDDL）描述该类新建实例的默认安全描述符（SD）。它不是每个已创建目录对象都具有的架构属性。创建对象时，如果调用方没有显式提供安全描述符，目录服务会根据对象类定义及其继承关系生成默认安全描述符。

在基础架构的许多类定义中，默认 DACL 包含显式 ACE。显式 ACE 在规范 DACL 中位于继承 ACE 之前，因此某些显式允许 ACE 可能先满足请求的权限位，使后续继承的拒绝 ACE 无法产生预期效果。这并不意味着“允许总是覆盖拒绝”；实际结果仍取决于 DACL 顺序、ACE 适用范围和请求的访问掩码。用户对象类默认安全描述符的 DACL 示例列于表 16-2。

表16-2. 用户对象类默认安全描述符的 DACL

> **版本说明**：该表用于说明基础架构中用户类的默认权限模型，不应视为所有现代林的固定有效 ACL。Windows Server 版本、架构扩展、Exchange 等应用安装以及管理员自定义都可能改变类默认安全描述符或对象实例的实际 DACL。排查时应分别读取 `classSchema.defaultSecurityDescriptor` 与目标对象的 `nTSecurityDescriptor`，并检查继承后的最终结果。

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

#### 权限锁定( Permission Lockdown )

从表 16-2可以看出，在默认活动目录( Active Directory )安装中，经过身份验证的用户( Authenticated Users )组成员可以访问相当多的信息。如果将经过身份验证的用户添加到 Windows 2000 之前版本兼容访问( Pre-Windows 2000 Compatible Access )组，则还可获得更多信息，因为这样他们就能查看组、用户以及 `inetOrgPerson` 对象的所有属性。开放访问这些信息对许多公司来说都是一个痛点，它们不希望员工能获得这么多信息；也许它们想限制对员工电话号码、地址或其他个人信息的访问。

要移除查看这些信息的能力可能很难做到，尤其是对于那些通过显式属性集访问控制项( Access Control Entry ,ACE)授予的项。此外，所做的任何修改都需要经过全面测试，以确保不会破坏任何业务线应用程序。Microsoft Exchange 对权限锁定尤其敏感；如果取消经过身份验证的用户组对某些属性的访问权限，则可能需要将权限重新授予 Exchange 服务器。ADSI 是另一种常用工具，对默认权限的更改非常敏感。如果已移除假定的权限，你可能会发现 ADSI 调用会失败并出现难以解释的错误。

> **警告**：你无法永久地将目录锁定到让域管理员( Domain Admins )无法访问的程度。该组中的任何人在任何时候都可以取得任何对象的所有权(如果他们尚未拥有该所有权)，并重写安全描述符( Security Descriptor )，以向域管理员或任何其他安全主体( Security Principal )授予访问权限。你的林( Forest )中应只有极少数的域管理员。我们通常建议总数控制在五个或更少，*即使对于规模最大的组织也是如此*。

一旦决定继续执行锁定，下一步就是确定如何实现。具体“如何”实施以及由此产生的工作量和影响，完全取决于所涉及的属性以及访问权限的授予方式。

迄今为止，最简单的情形是访问权限通过继承授予。如果只是这一个属性，你可以移除继承的授予；也可以为希望保护的一个或多个属性添加继承的拒绝。你可能想要移除的继承权限的一个示例是对 `employeeID` 属性的读取访问权限。经过身份验证的用户( Authenticated Users )对 `employeeID` 的读取访问权限是通过一条应用于域根的访问控制项( Access Control Entry ,ACE )授予的，该 ACE 向 Windows 2000 之前兼容访问( Pre-Windows 2000 Compatible Access )组授予读取用户所有属性的权限。在域根或其他容器( Container )上为经过身份验证的用户插入可继承的拒绝读取 ACE，将有效阻止继承的授予对该属性的读取访问权限。如果需要，可以在拒绝 ACE 下方的树( Tree )中更深处重新添加读取访问权限，方法是使用额外的显式授予读取访问 ACE 或继承的授予读取访问 ACE。

如果访问权限是通过显式 ACE 授予的，则锁定会复杂得多，甚至可能困难到不可行。有多种机制可用于锁定显式授予的访问权限：

- 如果访问权限是通过属性集( Property Set )授予的，请修改所涉属性集的成员身份。
- 更改架构( Schema )中对象类定义( Object Class Definition )的默认安全设置，以删除针对经过身份验证的用户( Authenticated Users )的显式权限，或者为特定属性添加拒绝访问控制项( Access Control Entry ,ACE )，然后对目录中存在的该对象的每个实例“修复”访问控制列表( Access Control List ,ACL )。任何新对象都将使用新的安全描述符( Security Descriptor )创建。
- 从目录中该对象的每个实例中删除显式授予 ACE。每当创建新的对象实例，或者有人将任何对象的 ACL 重置为架构默认值时，都需要持续执行此操作。
- 在目录中该对象的每个实例上添加显式拒绝 ACE。与上一解决方案类似，这需要“修复”已创建或已重置为架构默认值的新对象实例。
- 您或许可以使用机密性位( Confidentiality Bit )。此功能将在下一节中介绍。

#### 机密性位( Confidentiality Bit )

在客户与前面概述的目录锁定难题周旋了五年之后，Microsoft 添加了一项称为“机密属性( Confidential Attributes )”的功能。作为该功能的一部分，新增了一个名为*机密性位*的 `searchFlags` 位。它是位 `7`，值为 `128`。启用该位后，该属性会被视为机密属性。只有对对象上的该属性同时拥有读取属性( Read Property )权限*和*控制访问( Control Access )权限的用户才能查看该属性。这意味着，任何拥有完全控制( Full Control )、所有扩展权限( All Extended Rights )（对象的控制访问），或针对该特定属性的控制访问的用户都可以查看。假设采用默认权限，这意味着访问权限将授予：

- Builtin\Administrators（继承的完全控制）
- Builtin\Account Operators（显式完全控制）
- NT Authority\System（显式完全控制）
- Domain\Domain Admins（显式完全控制）
- Domain\Enterprise Admins（继承的控制访问）
- Object Creator\Owner（显式的控制访问）

如你所见，对于前面提到的带显式权限的问题，这似乎提供了一个很棒的新解决方案。理论上，你只需将任何有问题的属性标记为机密，普通用户便无法再看到它们。这是一个很好的方案，但仍有一个挑战：你不能对类别 1 属性( Category 1 Attributes )（更通用的叫法是*基础架构属性( Base-Schema Attributes )*）设置机密性位。因此，公司可能试图锁定的许多属性无法通过此功能进行锁定。

遗憾的是，目前没有一种简单的机制可通过 GUI 工具授予控制访问权限。可用的最佳工具是 LDP。ADUC 和 ADSI Edit 中的 ACL 编辑器仅支持授予对某个对象所有属性的控制访问（通过“所有扩展权限”权限），而不支持仅针对单个属性。有关使用 LDP 管理 ACL 的详细信息，请参阅第 20 章。

#### 防止对象被意外删除

Active Directory 管理员经常面临的一个问题是，某个对象或整个组织单位(Organizational Unit, OU)树被意外删除。这通常是因为在使用 Active Directory 用户和计算机(Active Directory Users and Computers, ADUC)工具时犯下的疏忽所致。随后的恢复过程通常涉及权威还原和业务停机。较新版本的 ADUC 在微软管理控制台(Microsoft Management Console, MMC)中包含一个名为“防止对象被意外删除”的复选框。实际上，该复选框只是添加一个访问控制项(Access Control Entry, ACE)到应用该复选框的对象的访问控制列表(Access Control List, ACL)，并阻止删除。因此，由于无法删除其父对象，这也会阻止删除整个树。要删除该对象或树，管理员必须先取消选中该复选框，或手动删除该 ACE。

要看到“防止对象被意外删除”复选框，必须先在 ADUC 中选择“查看” → “高级功能”。完成此操作后，可以右键单击目录中的对象，选择“属性”，然后访问“对象”选项卡。图 16-2 显示了在 ADUC 中保护 People OU 的情况，图 16-3 显示了使用 Active Directory 管理中心(Active Directory Administrative Center, ADAC)保护 People OU 的情况。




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

### 16.2. 使用 GUI 检查权限

要访问任何对象的权限，请选择"Active Directory 用户和计算机"MMC 管理单元，然后右键单击该对象。从下拉菜单中选择"属性"，并在显示的属性窗口中选择"安全"选项卡。

> **注意**：若要使“安全”选项卡可见,需要选择“查看”→“高级功能”。重新打开想要为其分配权限的对象的属性窗口后,即可看到“安全”选项卡。

图 16-6所示的窗口是您接触权限设置的起点。顶部区域列出了当前所查看属性对象的全部授权组和用户的完整清单。清单下方的“权限”部分显示了所选用户或组在各项常规权限上的允许与拒绝情况。所列出的常规权限仅涵盖那些被认为最常设置的权限。每个常规权限只是一个总括性术语,其背后代表着一组复杂的、实际生效的具体权限。例如,名为“读取”的常规权限实际对应的是“读取所有属性”和“列出内容”等具体权限,稍后将会说明。




![Security properties of an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663508.webp)


图 16-6. 对象的安全属性

虽然图 16-7所示的高级安全设置窗口比前一窗口提供的信息仅略多一些,但它具有重要作用:它是通往某些最底层、最细粒度权限的入口。“高级”窗口允许您查看图 16-6中所设置的全局权限,以及可能为每个对象设置的高级权限的简要摘要。虽然“主体”和“访问”列实际上与图 16-6中的信息重复,但“类型”字段显示了此用户或组对该对象的权限是允许还是拒绝。如果某个组既有允许权限又有拒绝权限,则此窗口中会记录两条条目。“继承自”列允许您查看该权限是从哪个对象继承而来(如果有的话)。“应用到”列则清晰地指示了权限的应用范围:可以是仅此对象、此对象及其所有子对象,或仅某个单独属性(例如用户对象的 `telephoneNumber` 属性)。




![Advanced security Settings for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663509.webp)


图 16-7. 对象的高级安全设置

> **注意**：权限对话框包含大量信息，且通常尺寸过小，难以舒适地查看其中的内容。这使得查看权限变得颇为费力，因为你不得不频繁调整各列宽度或在对话框中来回滚动。遗憾的是，我们无法修改这些对话框以更好地展示其包含的信息。

现在，你有两种方式查看原子权限。你可以点击“添加”，弹出一个窗口，允许你向已设置权限的用户或组中添加新的用户或组。另一种方式是，选中一个现有的用户或组，然后点击“编辑”按钮。无论是选中用户或组，还是通过弹出窗口添加，接下来你将看到的是权限项( Permission Entry ,PE)窗口，如图16-8所示。

![Permission Entry for an object](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663510.webp)

图16-8. 对象的权限项

> **注意**：在你完全清楚自己在权限方面要做什么之前，我们建议你先用一个测试林来试验权限设置。最不希望发生的事情，就是因为对某个内置组或用户犯了一个简单的错误，结果把自己挡在目录树之外。如果你创建两个测试用户和三个测试组，让每个用户分别属于一个独立的组，再把这两个用户都加入第三个组，就搭建起了一个测试系统的基础。

对象名称显示在权限编辑器窗口的标题中，拥有权限的用户或组名称则醒目地显示在窗口顶部的字段里。随后，通过列中的条目为该用户或组授予允许或拒绝的权限。窗口中的条目是相对的，会随“应用于”标题下下拉列表中所选的条目而变化。从这个窗口并不能一眼看出下拉框实际上能有多长。这一点在图 16-9 中得到了很好的展示。如果你看一下滚动条，就能大致了解当前还有多少项没有显示出来。

要在权限编辑器窗口中设置权限，先选择要应用该权限的位置，然后选中相应的“允许”和“拒绝”复选框，完成后单击“确定”。由于 Microsoft 没有提供“应用”按钮，你无法先为一组权限指定某个应用区域、单击“应用”，再重复这一过程，直到完成对该用户和组的全部设置。你必须单击“确定”，这意味着窗口会关闭，随后你又得再次单击“添加”，如此反复。如果你要根据一组预先准备好的设计方案实施多项更改，这确实是个令人厌烦的问题；但只要选择用图形用户界面( Graphical User Interface ,GUI )来设置权限，就只能忍受它。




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

### 16.3. 使用图形界面检查审计

检查审计条目与查看权限条目几乎完全相同。如果你回到图 16-6所示的界面，并点击“审计”选项卡，将显示一个类似于图 16-14的界面。




![Advanced Security Settings window showing auditing entries](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663516.webp)


图 16-14. 显示审计条目的高级安全设置窗口

此窗口显示了已在对象上定义的审计条目( Auditing Entry ,AE )列表。不过，从这里查看它们帮助不大，因为详细信息有限。因此，正如你对权限所做的那样，你可以选择一个条目，点击“编辑”按钮，深入查看并查看单个审计条目本身。

图 16-15显示了正在被审计的成功和失败项目。




![Auditing entry for an object’s properties](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663517.webp)


图 16-15. 对象属性的审计条目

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

##### 规则 1：尽可能将权限应用于组

默认情况下，您应使用组来管理用户权限。简而言之，当您需要为多个用户设置特定权限时，这条规则就很有意义。

我们并非提倡使用一个或两个组，正如我们将在下一节关于如何规划权限的内容中更详细地解释的那样。我们提倡的是，无论您选择以何种方式实现组权限，都应将用户添加到组并将权限应用于组，即使该组最初只包含一个用户。这样可以消除组织对某个特定帐户的依赖。

我们多次看到，在有些组织中，拥有大量针对各种对象权限的单个用户突然离职或更改角色。新管理员随后不得不介入，梳理该帐户上各不相同的权限设置。我们甚至见过一位管理员，面对刚离职管理员的帐户中一团乱麻的权限设置，感到非常苦恼，于是删除了自己的帐户，并重命名了离职用户的帐户，只为不必厘清混乱就能获得正确的权限集！如果旧管理员曾是（比如）五个不同组的成员，每个组都具有相关权限，那么新管理员只需用自己的新帐户替换旧帐户的组成员身份即可。这是一种简单得多的方法，我们确信，上述常识对系统管理员来说并不新鲜。

##### 规则 2：设计组权限( Group Permission )，使重复降到最低

创建具有简单、独立权限集( Permission Set )的组，远比创建多个权限重叠的组更合理。如果你决定，某些用户需要比如创建和修改权限，而另一些用户需要修改和删除权限，第三组用户只需要修改权限，那么创建三个单独的组，分别具有创建、删除和修改权限，要比创建上述权限集的三个组合理得多。让我们考虑一个例子。假设我们要创建三个组，分别名为 *Create and Modify*、*Modify and Delete* 和 *Modify*。现在假设我们向每个组添加了 10 个用户。如果这些组唯一会发生的修改只是偶尔的成员身份变更，那么该方案足够适用。然而，假设（正如每个大型组织都会发生的那样）权限要求随时间发生变化。如果 *Create and Modify* 的成员 Dave Peace 现在需要删除权限，我们该怎么办？我们是否将 Dave 的账户作为特例，仅向其账户添加删除权限？可以说，这是最简单的解决方案，但根据规则 1，我们确实应该创建一个组来管理该权限集。我们是创建一个 *Delete* 组并将 Dave 的账户添加到其中，还是创建一个 *Create, Modify, and Delete* 组，并将其成员身份从 *Create and Modify* 移到新组？两种方案都有效。

假设我们采用前者，创建一个 *Delete* 组，并将 Dave 添加为该组的成员。后来情况又变了，Mark Newell 加入组织。Mark 需要全部三种权限，因此我们将其添加到 *Create and Modify*——但还要将他添加到 *Modify and Delete*，还是仅添加到 *Delete*？无论采用哪种方式，我们现在都可能产生混淆。每当我们必须检查哪些成员可以修改和删除时，都必须检查三个组，而不是一个组。

如果我们采用第二种方法，并选择创建 *Create, Modify, and Delete* 组而不是 *Delete* 组，那么当 Mark 加入时，我们只需将他添加到 *Modify and Delete* 组，这样似乎就能正常工作。现在假设 Paul Burke 从另一个团队调来，并且只需要创建权限，因此创建了一个 *Create* 组，并将他的帐户添加到该组。后来，又有三人加入 *Create* 组，但 Paul 现在需要创建和删除权限，因此创建了 *Create and Delete* 组，并将他移到该组。现在我们有六个组：*Create*、*Modify*、*Create and Delete*、*Create and Modify*、*Modify and Delete* 和 *Create, Modify, and Delete*。遗憾的是，如果我们需要检查谁拥有创建和修改权限，就必须检查三个组：*Create*、*Modify* 和 *Create and Modify*。

所需访问控制项( Access Control Entry ,ACE)和组数量最少的解决方案是，为授予的每一项权限分别创建一个组：*Create*、*Modify* 和 *Delete*。然后可以根据需要将用户添加到这些组中。如果你更喜欢基于“角色”的方法，可以创建基于角色的组，例如 *Create and Modify* 及其他组，并将它们嵌套到目录中拥有实际权限的 *Create* 和 *Modify* 组中。

这个示例非常牵强。不过，我们希望它能说明：只要有些用户需要对某个对象或属性拥有各项独立权限，而另一些用户需要这些权限的组合，就会出现重复。正是出于这个原因，我们建议为你需要设置的最细粒度基础权限分别创建组。请牢记未来可能的增强和角色重新定义，因为通常你不会希望每当出现新需求时，就随意更改目录中的权限。

如果有些用户始终需要读取、列出和创建权限，但需要的删除和修改权限组合各不相同，那么再创建三个组——分别为读取、列出和创建各建一个组——可能就不合理。相反，你可以创建一个组，为其分配读取、列出和创建权限；再创建一个用于删除的组，以及一个用于修改的组。然后，你可以利用多个组成员身份，根据需要组合这些组权限。当然，如果以后你需要仅授予读取或创建权限，最终还是要将这些权限拆分出来。请尽量提前考虑。

最重要的一点是，我们讨论的是尽量减少并简化应用于目录的访问控制项( Access Control Entry ,ACE )数量。如果你需要为某个对象统一授予创建、修改和删除权限，那么可能并不需要创建三个组。但如果你认为需求很容易发生变化，也不要完全排除这种做法。

如果在创建了具有多个权限的组之后，你发现现在需要具有单独权限的组，那么随时可以创建更小的组并迁移用户。Active Directory 足够灵活，允许你这样做，但事后清理可能相当繁琐，并且必须以缓慢、细致的方式进行，以免影响用户。

##### 规则 3：仅在绝对必要时管理高级权限

（请注意，这里说的是“权限”而不是“审核”。审核条目只能从“高级”选项卡访问，因此此规则对审核条目不太适用。）

每当右键单击某个对象以查看其属性时，出现的安全属性窗口( Security Properties Window )上都有一个“高级”按钮。这在“使用 GUI 检查权限”一节的图 16-6中展示过（第 451 页）。安全属性窗口本身通常提供以下作为常规权限( General Permissions )的允许和拒绝选项：

- 完全控制( Full Control )
- 读取( Read )
- 写入( Write )
- 创建所有子对象( Create All Child Objects )
- 删除所有子对象( Delete All Child Objects )

不过，常规权限并不限于这五项，实际上它们会随着你查看的对象而变化。例如，任何用户对象的安全属性都会显示额外的常规权限，如重置密码( Reset Password )、修改 Web 信息( Modify Web Information )和发送为( Send As )。虽然这些常规权限对用户对象有意义，但它们并非都适用于其他对象。此规则建议尽可能经常从安全属性窗口管理对象的权限。只有当你希望针对对象的某个方面而不是整个对象允许或拒绝某项权限时，才使用“高级”按钮。例如，操作读取或修改用户对象电话号码的权限，而不是整个帐户详细信息。

虽然管理对象和属性的原子权限( Atomic Permissions )并没有错，但从更高级别管理权限要容易得多。管理员可能希望设置的主要权限放在这里正是为此目的，以便用户和组可以轻松管理目录树，而不必担心大量单个属性。

如果你选择将权限划分得非常精细，则应考虑在命令行中使用 *DSACLS* 来设置权限。*DSACLS* 能更好地显示所有权限，并且在某些情况下，对于已应用的访问控制项( Access Control Entry ,ACE )，它比 Active Directory 用户和计算机( Active Directory Users and Computers ,ADUC )处理得更智能。最后，*DSACLS* 可用于脚本，以获得一致的结果。

##### 规则 4:允许继承,不要阻止域树( Domain Tree )中的某些部分继承权限

如果为某个组或用户授予或拒绝针对容器中某一类型全部对象的权限,默认情况下,这些权限会以递归方式应用到树中所有子容器内该类型的所有对象。阻止继承是可以做到的,但我们建议保留继承(即默认设置),仅在确有充分理由时才针对单个分支进行保护。原因很简单:如果指定子对象不从父对象继承权限,就会给 Active Directory 环境增添额外的复杂性。在每个默认域中都能找到若干阻止继承的示例。你只需查看任意一个管理 ID,或者逐层展开到 System 容器,再进入 Policies 容器,查看其中任意一个 `groupPolicyContainer` 对象即可。

出于类似的安全考虑,`groupPolicyContainer` 对象同样受到了保护。如第 11 章所述,这些对象包含有关应用于域的安全策略( Security Policy )的信息。Microsoft 有充分理由决定保护这些对象,使其免遭目录中更高层级权限委派( Permission Delegation )的意外影响。一般来说,你无需直接操作这些对象,因此即便管理 Active Directory 多年也可能从未注意到它们;为保护它们而涉及的复杂性不会直接影响到你。

归根结底,将对象或树中的某些部分保护起来以免继承并无不妥。但要切记,每这么做一次,都可能为自己和其他管理员带来更多工作量和潜在的困惑。作为管理员,你应在日志中记录这些更改,以便在需要时能够轻松查阅这些特殊情况。

##### 规则 5:记录变更日志

这听起来可能显而易见,但令人惊讶的是,许多管理员都忽略了这样一个简单要求。简而言之,明智的做法始终是记录你对默认安装所做的自定义变更,以便你和他人日后可以参考。有时你可能无法在场,而又需要这类信息。以下列表展示了基本 Active Directory ACL 日志的相关字段:

- 对象的唯一名称或对象在树中的 LDAP 位置
- 正在修改的对象类
- 正在修改的对象或属性
- 被授予权限的用户或组
- 正在授予的权限
- 关于进行此变更原因的备注

除 ACL 变更之外,还有一些值得记录的额外项目,包括架构默认安全描述符变更、属性集修改、属性索引变更以及属性机密性变更。

现在让我们来看看如何在你自己的设计中实践这些规则。

#### 如何规划权限

在 Active Directory 用户和计算机( Active Directory Users and Computers )中，管理员可能需要在其组织中实现许多权限集( permission sets )。例如：

- 一组集中式团队，每个团队负责某些区域。用户可以属于多个团队：账户修改者、打印机管理员、计算机账户管理员、发布管理员等。
- 域( Domain )下每个单独的主要组织单位( Organizational Unit ,OU )的管理员。
- 域下每个单独的主要组织单位的管理员，并且该管理员能够委派树中较低层级的组织单位的职责。

虽然我们可以逐一检查每种情况并展示如何为每种情况设计权限，但每个组织各不相同。因此，最好尝试展示我们认为在为所有类型的组织设计 Active

现在,请通读你的 Active Directory 设计,开始填充允许( Allow )表和拒绝( Deny )表。第一轮应专注于设计一份全面的方案,列出你认为需要的所有权限( Permission )。打印若干份表格副本。当你手头有了清单后,就可以开始将相同的权限合并成组。你很可能需要经过多轮设计迭代,直到得到一份精简后令你满意的清单。在设计过程中,你会逐渐识别出需要应用权限的用户组( User Group )。设计组时,有两种选择,如前文规则 2 所述。你可以创建一个既应用权限又包含用户的单一组,也可以创建两个组:一个用于应用权限,另一个用于存放用户,并将后者嵌套到前者中。

决定采用单组还是双组并非总是易事。我们倾向于尽可能使用单组,除非需要额外的灵活性,或者有许多权限要分配给多个组。为了帮助你更好地理解这一决策,表 16-3 中列出了一些你可能考虑其中一种方案的理由。

表 16-3. 何时考虑用户组与权限组( Permission Group )或组合组( Combined Group )

| 符合以下情况时，应考虑使用一个组 | 符合以下情况时，应考虑使用两个组 |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 你希望将组的数量保持在最低限度。          | 你希望获得更大的灵活性。使用一个组来应用权限，使用另一个组来容纳用户，意味着你始终能够以最小的麻烦来管理系统。 |
| 你只有一个较小或简单的树，在其中追踪问题相当容易。 | 你有一个大型或复杂的树，在其中你需要能够快速识别任何问题。 |
| 你只需要分配少量简单的权限。            | 你需要分配大量权限。 |
| 你的组成员身份几乎不会发生变化，权限也极少更改。 | 你的组成员身份或权限会定期发生变化。 |
| 你的组之间几乎没有交叉成员关系。                  | 你的组之间存在大量交叉成员关系，即一个用户可能存在于多个具有冲突权限的组中。（两个组使得在大型环境中调试问题更加容易。） |
| 你极少需要新建组。                             | 你经常需要新建组，以便容纳被分配了某项任务的现有用户的子集。 |
| 你极少需要拆分用户组，使每个用户组子集拥有与原始组不同的权限。 | 你经常需要将现有组拆分为多个组，因为每个组所需的权限集与旧组曾经使用的不同。 |

最后一点：如果你正在创建权限组和用户组，请记住从一开始就对它们进行合理的命名。例如，可以对授予 Finance OU 用户修改权限的组使用类似 *Finance – Allow User Modify* 的名称，对 Finance OU 的用户管理员角色使用 *Finance – User Admins* 的名称。如果你能够轻松识别哪些组属于哪种类型，那么管理和编写脚本就会更加容易。

#### 从混乱中建立秩序

我们遇到过有人询问：对于加入一家新公司的人，而前任目录服务管理员留下的目录树( Tree )既没有恰当的权限设计，也缺乏一致性，我们会建议他怎么做。在这种情况下，首先分析组织的需求，再以此为出发点开展工作。同时，还应分析 Active Directory 当前已分配了哪些权限，不过只把注意力集中在这方面可能有害。毕竟，如果上一任管理员能力不足或知识不够，从一开始就无法建立合理的权限方案，那么他可能也没有准确实现组织所需的权限。

分析 Active Directory 时，首先需要识别服务器上内置组( Built-in Groups )的成员，例如域管理员( Domain Admins )、备份操作员( Backup Operators )等。然后，对组织中特有的其他组执行同样的操作。完成这些之后，使用前面描述的表，列出你负责的树中第一个域( Domain )的根上的权限。接着查看该列表中第一个容器( Container )或组织单位( Organizational Unit ,OU)的权限。接下来，浏览该容器所代表的分支，依次查看子容器，并在树中持续递归。一旦根的这个第一分支的容器权限已梳理清楚，你就应该开始了解需要哪些权限。现在，遍历该分支中的所有对象，包括打印机、用户、共享等。这耗时且烦人，但一段时间后，你应该会开始了解当前状况。所有这些只是遍历 Active Directory 的一种合理方法，并不是快速修复方案。你仍然必须继续遍历你负责的所有域，才能完成整个过程。使用脚本遍历 Active Directory 并显示某个对象的所有 ACL，通常也很有帮助。

你的首要目标应该是尽可能将单个用户权限迁移到组中，并为这些组分配用户，从而使 Active Directory 更易于管理和理解。这些组的命名应基于其用途，而不是其包含哪些用户（毕竟，你首先要理解 Active Directory）。理想情况下，你可以开始将具有相同权限的用户合并到同一个组中。

你的第二个目标是删除用户或新建组不应拥有的权限。当然,这可能意味着需要将新组的成员拆分到两个或更多单独的附加组中。例如,一个对某对象拥有读取所有属性( Read All Properties )权限和写入所有属性( Write All Properties )权限的组,可能需要拆分为三个权限更受限的组:一个拥有读取所有属性权限,一个拥有写入所有属性权限,还有一个仅拥有选定的写入权限而非完整的写入访问权限。这一点可能从你的 Active Directory 分析中显而易见,也可能来自与用户或其管理者的讨论。在实施更改之前,你至少应与他们确认这些更改,以确保你的分析准确无误。

最终,在理顺了 Active Directory 权限体系之后,你的第三个目标是尝试限制对象和分支的继承阻止,并尽可能将更多高级权限转换为一般权限。你可能会认为更早执行这一步更为合理,在某些情况下确实如此。然而,如果先完成前两个目标,你将获得一棵自己能够理解的 Active Directory 树,并且它已重新符合合理的规则。一旦拥有了一棵可管理且条理清晰的树,修复继承阻止和高级权限的问题就会容易得多。你最终可能需要回头更改在实现前两个目标时已经理顺的组或权限,但请想一想,如果试图同时完成这些工作,难度将会大得多。毕竟,你本就是在一项已经够烦人的任务中尽力而为。试图一次性完成所有工作毫无意义。在遍历树以检查继承阻止时,应按照规则 5 的要求记录被阻止的对象和分支,就像你自己从头设置阻止一样。这样,你就可以利用这些表格进行分析和跟踪,在理顺树的过程中划掉那些无用的条目。

整个这一节可以归结为两个简单的词:简化和安全。你希望在满足当前需求的前提下,实现尽可能简单、委派最少的模型,从而得到一个尽可能锁定、又切实可用的目录。

### 16.5. 设计审核方案

与权限相比,设计审核方案( Auditing Scheme )相对简单。设想一下可能需要检查 Active Directory 中正在发生的情况,然后据此进行相应设置。

> **警告**：必须谨记，每一个被审核的 Active Directory 事件都会导致系统产生额外的处理开销。如果始终在根级别为任何人的每次修改启用审核，那么当这些域控制器( Domain Controller ,DC)上发生大量 Active Directory 访问时，这将是使所有 DC 变得非常缓慢的绝佳方式。

这一点值得反复强调。目录更改由接受写入请求的域控制器处理；不要把多主机复制理解为同一项原始更改必然会在每台副本 DC 上生成一条相同的 5136–5141 事件。若要获得完整审计视图，应收集所有可能接受管理写入的 DC 的安全日志，因为管理员或应用程序可能连接到不同 DC。若还要审计目录分区复制活动，应另行启用“审核目录服务复制”（Audit Directory Service Replication），该子类别记录复制同步开始和结束事件（例如 4932、4933），与对象更改事件不是同一类记录。参见 [Microsoft：高级审核策略配置](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)。

以下是一些设计审核方案可能派上用场的示例：

- 有人抱怨用户详细信息在不明原因下被修改。
- 您注意到容器中意外创建或删除了对象。
- Active Directory 层次结构已更改，但您并未收到通知。
- 您怀疑存在安全问题。

尽管上述原因都是启用审核的充分理由，但它们更是移除对目录的原生更新访问权限并通过某种配置系统( Provisioning System )推送更新的更好理由，例如 Microsoft 的 Forefront Identity Manager 产品( FIM ，前身为 ILM 和 MIIS)、Quest 的 Active Roles Directory Management 工具，甚至自研的基于 Web 的工具。借助这类工具，您可以实现 Active Directory 中严重缺失的良好、可靠的功能，例如以下各项：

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

Windows Server 2008 引入了全新的活动目录( Active Directory ,AD)审核功能，较 Windows Server 2003 中的功能有大幅改进。在 Windows Server 2003 域控制器( Domain Controller ,DC)上，如果启用了“审核目录服务访问”设置，则每当用户成功或失败访问定义了系统访问控制列表( System access control list ,SACL)的对象时，都会记录一个通用事件。从实用性角度来看，此功能价值有限，并且很容易使域控制器上的安全日志( security log )泛滥。

活动目录现在允许您以细粒度审核目录更改，并在更改发生时查看先前值和当前值。图 16-16 展示了一个属性修改审核事件示例。已创建许多新的审核事件，当更改发生时会将这些事件记录到安全日志。这些事件的列表见表 16-4。




![Attribute change audit](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663518.webp)


图 16-16. 属性更改审核



表 16-4. Windows Server 2008 及更高版本的审核事件

| 事件 ID | 更改类型 | 说明                                                  |
| -------- | ----------- | ------------------------------------------------------------ |
| 5136     | 修改      | 被修改对象的 SACL 对相应属性设置“写入属性（Write）”审核时生成。一次属性替换通常会产生两条事件：先记录旧值删除（Value Deleted），再记录新值添加（Value Added）。 |
| 5137     | 创建      | 父容器的 SACL 对相应对象类设置“创建（Create）”审核时生成。 |
| 5138     | 取消删除    | 对象从 Deleted Objects 恢复到目标容器时，如果目标容器的 SACL 对相应对象类设置“创建（Create）”审核，则生成事件。 |
| 5139     | 移动        | 对象移动到目标容器时，如果目标容器的 SACL 对相应对象类设置“创建（Create）”审核，则生成事件。 |
| 5141     | 删除      | 被删除对象的 SACL 对该对象设置“删除（Delete）”审核时生成；事件还包含对象是否涉及树删除的信息。 |

> **注意**：Windows Server 2003 和 Windows 2000 中记录的目录服务访问( Directory Service Access )事件 566 仍然存在;但事件 ID 已更改为 4662。

启用现代目录更改审核需要以下步骤：

1. 在应用于域控制器（Domain Controller，DC）的 GPO 中启用“高级审核策略配置\系统审核策略\DS 访问\审核目录服务更改（Audit Directory Service Changes）”的**成功**审核。
2. 在目标对象或父容器上配置与所需操作匹配的 SACL。属性修改通常在对象上审核“写入属性”；创建、恢复和移动对象通常需要在目标父容器上审核相应对象类的“创建”。
3. 如果还需要记录读取或访问尝试（例如 4662），另行启用“审核目录服务访问（Audit Directory Service Access）”，并配置相应 SACL。它与生成 5136–5141 的“审核目录服务更改”子类别用途不同。
4. 对确实不应记录属性值的敏感属性，可考虑使用 `searchFlags` 的 `fNEVERVALUEAUDIT` 位。该标志只控制此属性的值审计，不是关闭目录更改审核的全局开关；具体事件是否仍显示属性名称、操作类型等元数据，应在目标 Windows Server 版本上用非敏感测试属性验证。

“审核目录服务更改”只在域控制器上记录事件，且仅当对象或父容器存在匹配的 SACL 时生成。该子类别提供成功事件，不提供失败事件。若要启用旧式“审核目录服务访问”设置，可在应用于 DC 的 GPO 中浏览到*计算机配置\策略\Windows 设置\安全设置\本地策略\审核策略*，按需要启用成功或失败审核；但不要将该旧式类别与现代的“审核目录服务更改”子类别混为一谈。

“审核目录服务更改”的高级审核策略设置位于*计算机配置\策略\Windows 设置\安全设置\高级审核策略配置\系统审核策略\DS 访问*下。

为了记录更改审核,需要像本章前面所述那样,在要审核的对象上配置 SACL。确保启用正确的审核条目,如图 16-15所示。

通过修改 Active Directory 架构中 `attributeSchema` 对象上的 `searchFlags` 属性，可以阻止指定属性的值被写入目录更改审核事件。相关标志是 `fNEVERVALUEAUDIT`，数值为 `0x100`（十进制 `256`，按从 1 开始计数时为第九位）。**它不是关闭目录更改审核的全局开关；它只要求目录服务不审计该属性的值。**要使用 *adfind* 和 *admod* 为 `info` 属性设置此标志，可以运行以下命令：




```
adfind -sc s:info searchFlags -adcsv | admod searchFlags::{{.:SET:256}} -upto 1
```


要启用 `info` 属性的审核,请运行以下命令:




```
adfind -sc s:info searchFlags -adcsv | admod searchFlags::{{.:CLR:256}} -upto 1
```


默认情况下，需要使用 Schema Admins 组成员账户修改该架构属性；如果组织通过 ACL 显式委派了等效的架构写入权限，也可以由具备相应权限的账户执行。修改前还必须确认能够联系当前 Schema Master，并在测试林验证 `searchFlags` 变更及其审核效果。

#### 跟踪上次交互式登录信息

Active Directory 支持一组用于记录上次交互式登录信息的属性。启用后，目录可以保存用户最近一次成功和失败的交互式登录时间，以及相关客户端计算机信息。这些属性属于 `user` 类。它们与 `lastLogonTimeStamp` 不同：后者是复制属性，默认更新阈值会在约 9 至 14 天的范围内变化，而且不记录登录所用的客户端主机名；交互式登录统计属性则会在相应登录事件发生后更新，并参与正常目录复制。

该功能跟踪的是 Windows 交互式登录，而不是所有 Kerberos、网络、服务或批处理身份验证。Ctrl+Alt+Delete 是常见的交互式登录入口，但不应把它理解为协议层必须出现的按键序列。启用该功能要求用户所在域达到 Windows Server 2008 或更高域功能级别，并且客户端负责报告、域控制器负责接收和保存相关统计信息。

该注册表设置是名为 `DisplayLastLogonInfo` 的 `REG_DWORD`，位于 `HKLM\Software\Microsoft\Windows\CurrentVersion\Policies\System`。如果在域控制器上将 `DisplayLastLogonInfo` 设置为 `1`,它便会开始将登录统计信息存储到 Active Directory 中。如果在客户端上将这个值设置为 `1`,那么当用户登录时,客户端将开始报告上次登录统计信息,类似于 Figure 16-17 所示的内容。




![Displaying last interactive logon statistics](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663519.png.webp)


图 16-17。显示上次交互式登录统计信息

与其设置注册表项,我们建议您改用此功能对应的组策略( Group Policy )设置。该组策略设置位于 *Computer Configuration\Policies\Administrative Templates\Windows Components\Windows Logon Options* 下。您要启用的具体设置是"Display information about previous logons during user logon"(在用户登录期间显示有关以前登录的信息)。若要分别启用登录统计信息的存储与显示,必须在同时应用于域控制器和客户端的策略中启用此设置。

如果在客户端( Client )上启用此设置，而这些客户端上的用户所登录的域( Domain )未运行在 Windows Server 2008 或更高功能级别( Functional Level )，则客户端将收到类似于图 16-18中所示的错误，并且无法登录。如果此设置已在客户端上启用，但未在域控制器( Domain Controller ,DC )上启用，则同样会收到图 16-18中的错误。

![Last interactive logon statistics failure](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663520.png.webp)

图 16-18. 上次交互式登录统计信息失败

目录中使用以下四个属性来提供此附加登录信息功能：

- **`msDS-LastSuccessfulInteractiveLogonTime`**

  用户上次成功进行交互式登录的时间。协议规范将这类登录称为 Ctrl-Alt-Del logon。

- **`msDS-LastFailedInteractiveLogonTime`**

  用户上次失败的交互式登录时间。

- **`msDS-FailedInteractiveLogonCount`**

  自启用此功能以来，用户发生的交互式登录失败总次数。

- **`msDS-FailedInteractiveLogonCountAtLastSuccessfulLogon`**

  截至用户上一次成功交互式登录为止，累计发生的交互式登录失败总次数。注意，它不是“自上次成功登录以来”的失败次数。

这些属性用于登录提示中的历史交互式登录信息，不等同于账户锁定计数器，也不能替代 `badPwdCount`、`lockoutTime` 等账户锁定状态属性。

这四个属性的定义分别见 [MS-ADA2：msDS-FailedInteractiveLogonCount](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/08610403-9716-4b81-b4fc-7d9841843db2) 和 [MS-ADA2：msDS-FailedInteractiveLogonCountAtLastSuccessfulLogon](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/afc5fd06-9212-43ac-861e-a73179a20730)。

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

### 16.7 AdminSDHolder 进程

AdminSDHolder 是 AD 域 System 容器中的一个特殊对象，用于保存受保护账户和组的权限模板。负责周期性维护这些对象权限的是安全描述符传播过程（SDProp）。理解这一机制时，应将作为权限模板的 AdminSDHolder 对象与实际执行检查的 SDProp 过程区分开来。

受保护范围包括特定内置账户、组以及相关组的直接或传递成员；嵌套关系也会被纳入判断，分发组成员关系同样可能影响保护范围。具体范围会随 Windows Server 版本而变化。当前适用于 Windows Server 2016、2019、2022 和 2025 的 Microsoft 受保护对象清单包括：

- 账户操作员（Account Operators）
- 管理员组（Administrators）
- 备份操作员（Backup Operators）
- 域管理员（Domain Admins）
- 域控制器（Domain Controllers）
- 企业管理员（Enterprise Admins）
- 企业密钥管理员（Enterprise Key Admins）
- 密钥管理员（Key Admins）
- 打印操作员（Print Operators）
- 只读域控制器（Read-Only Domain Controllers）
- 复制器（Replicator）
- 服务器操作员（Server Operators）
- 架构管理员（Schema Admins）

此外，以下账户本身也属于受保护对象：

- `Administrator`
- `krbtgt`

> **范围例外**：`Domain Controllers` 和 `Read-only Domain Controllers` 组对象本身受到保护，但其计算机账户成员不会仅因属于这两个组就自动获得 AdminSDHolder 成员保护。不要把“组对象受保护”推断为“组中每个计算机对象都受保护”。参见 [Microsoft：受保护账户和组](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory)。

这一保护机制旨在避免普通 OU 管理委派意外影响高权限账户和组。例如，帮助台管理员可能被授予普通用户账户的密码重置权限，但这类委派不应自动扩展到域级管理账户。对受保护对象采用单独的权限模板，可以降低一般管理任务与高权限身份管理之间的冲突。

SDProp 默认每隔 60 分钟在持有 PDC Emulator FSMO 角色的域控制器上执行。它检查受保护对象的权限，并根据 `CN=AdminSDHolder,CN=System` 对象的 `nTSecurityDescriptor` 中的权限模板维护这些对象的 ACL，同时禁用受保护对象的常规权限继承。`AdminSDHolder` 模板对象自身也禁用继承，以免其父容器的权限变化影响模板。受保护对象通常会设置 `adminCount=1`。该属性可以作为历史保护状态的线索，但不是判定当前保护范围的唯一依据。参见 [Microsoft：受保护账户和组](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory)。

![AdminSDHolder 与 SDProp 的关系](./image/diagrams/adminsdholder-sdprop.svg)

*补充示意图：AdminSDHolder 是模板对象，SDProp 是执行维护的过程；adminCount=1 并不能单独证明当前仍属于受保护范围。*

> **注意**：如果确实需要调整 *AdminSDHolder* 的运行频率，可以修改注册表项 `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters` 下的 `AdminSDProtectFrequency`（`REG_DWORD`）。该值可设置为 60 至 7200 秒。建议保留默认值 3600 秒。

管理员通常会在以下场景中注意到这一机制。第一种情况是：某个用户曾经属于受保护的管理员组，后来被移出了该组，但对象上的特殊 ACL 仍然存在。第二种情况常见于 Exchange 2010 及更高版本。如果管理员使用日常用户账户执行管理任务（这并不推荐），那么该账户首次尝试通过 ActiveSync 连接移动设备时，可能会遇到失败。原因是 Exchange 需要额外的访问权限，才能在该用户账户下创建用于跟踪移动设备的特殊对象。

对象不再属于受保护范围后，系统不会自动将其 ACL 恢复到原先的 OU 继承状态，`adminCount` 也可能继续保留为 1。管理员需要先确认该对象已经不存在其他直接或传递的受保护成员关系，再按组织的权限基线恢复正常继承并清理过期的 `adminCount` 标记。仅修改 `adminCount` 并不能取消仍然适用的 SDProp 保护。

按照最小特权原则，将日常使用的账户与高权限管理账户分离，可以减少受保护对象机制与普通应用授权之间的冲突。修改 AdminSDHolder 的权限模板可能影响域内大量高权限对象，因此必须作为域级安全配置变更审慎评估，而不应仅为解决某个普通应用的权限问题随意调整。

在某些环境中，管理员可能确实需要将部分组排除在 AdminSDHolder 保护范围之外。Active Directory 允许排除以下组及其成员，但一般不建议采用这种做法：

- 账户操作员（Account Operators）
- 服务器操作员（Server Operators）
- 打印操作员（Print Operators）
- 备份操作员（Backup Operators）

> **注意**：如果某个用户既属于上述可排除的组，又属于其他受保护组，那么该用户仍然会受到 *AdminSDHolder* 保护。

若要排除其中某个组，需要通过 ADSI Edit 修改 `dsHeuristics` 属性：

1. 启动 ADSI Edit（“开始”→“运行”→`adsiedit.msc`），然后连接到配置命名上下文（Configuration Naming Context，NC）。
2. 浏览到 `CN=Windows NT,CN=Services`。
3. 打开 `CN=Directory Service` 对象的属性。
4. 如果尚未设置 `dsHeuristics` 属性，先使用 Microsoft 文档规定的前 15 个字符作为基础值：`000000000100000`。第 16 个字符是 AdminSDHolder 排除掩码，使用十六进制数字表示；如果属性已经存在，则必须保留前 15 个字符及其他已有设置，只修改第 16 个字符。

   > **警告**：不要直接将现有 `dsHeuristics` 覆盖为示例字符串。该属性还控制其他林范围行为；修改前应读取并记录完整原值，并确认没有覆盖其他功能设置。

5. 第 16 个字符 `dwAdminSDExMask` 是一个十六进制位掩码，按位控制要排除的组：

   | 掩码位 | 值 | 被排除的组 |
   | --- | --- | --- |
   | bit 0 | `1` | 账户操作员（Account Operators） |
   | bit 1 | `2` | 服务器操作员（Server Operators） |
   | bit 2 | `4` | 打印操作员（Print Operators） |
   | bit 3 | `8` | 备份操作员（Backup Operators） |

   如果当前没有其他 `dsHeuristics` 设置，以下是分别排除单个组时的示例值：

   1. 排除账户操作员：`0000000001000001`。
   2. 排除服务器操作员：`0000000001000002`。
   3. 排除打印操作员：`0000000001000004`。
   4. 排除备份操作员：`0000000001000008`。

   多个组可以通过按位 OR 合并掩码；例如 `f`（`0x1 | 0x2 | 0x4 | 0x8`）表示排除上述四组。此设置位于配置命名上下文，对整个林生效。参见 [MS-ADTS：可配置状态](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/50097362-ede5-40fa-973e-8d65e782e384) 和 [Microsoft 支持：委派权限不可用且继承自动禁用](https://support.microsoft.com/en-us/servicing/os/windows-server/2020/12/delegated-permissions-are-not-available-and-inheritance-is-automatically-disabled)。

修改完成后，可能需要手动触发 *AdminSDHolder* 进程，才能立即验证设置是否生效。可以使用 LDP，通过一个*操作属性（Operational Attribute）*触发该后台任务：

1. 启动 LDP，并绑定到持有 PDC 模拟器 FSMO 角色的域控制器。
2. 打开“浏览”→“修改”对话框。
3. 在“属性”字段中输入 `RunProtectAdminGroupsTask`，如图 16-19 所示。
4. 在“值”字段中输入 `1`，然后按 Enter。
5. 将操作类型改为“替换”。
6. 单击“运行”。

![LDP attribute Modify dialog](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663521.webp)

图 16-19. LDP 属性修改对话框


### 16.8. 动态访问控制

Windows Server 2012 中最炙手可热的新功能之一便是动态访问控制( Dynamic Access Control ,DAC )。DAC 试图解决一个长期困扰 Windows 管理员的难题——管理文件系统访问控制列表和不断变化的组成员资格。NTFS ACL 结构面临的挑战之一是无法构建复合表达式。也就是说,你不能为同时属于财务用户组和经理组的用户授予对文件或文件夹的读取权限。为满足这一需求,你必须创建一个新组——比如财务经理组——并为该组授予读取权限。随着时间推移,类似这样的常见情景所产生的排列组合会导致 Active Directory 中组的数量激增、令牌膨胀问题,以及使所有这些组保持最新的 IT 管理挑战。

DAC 旨在通过为文件系统引入基于表达式的 ACL 结构来解决上述两个问题,该结构同时基于组成员资格和 AD 中用户对象的属性。这些属性以声明( Claim )的形式表示,并在用户通过 Windows Server 2012 域控制器( Domain Controller ,DC )进行身份验证时添加到用户的安全令牌中。

> **注意**：如果用户由运行 Windows Server 2012 之前版本 Windows 的域控制器( Domain Controller ,DC)进行身份验证，则 Windows Server 2012 文件服务器可以联系该文件服务器所在站点( Site )中的 Windows Server 2012 DC，并获取包含声明数据( Claims Data )的访问令牌( Access Token )。

除了用户的属性之外，Windows 8 工作站还可以通过一项称为 *复合标识*( Compound Identity )的功能参与动态访问控制( Dynamic Access Control ,DAC)。复合标识使来自用户工作站的声明可以包含在用户的令牌中，从而也包含在资源上的访问控制表达式( Access Control Expression )中。例如，借助此功能，你可以强制要求用户从公司计算机访问文件夹。

最后，文件和文件夹的属性可以包含在访问和审核表达式( Auditing Expression )中。这些属性可以来自手动最终用户分类，也可以来自 Windows Server 中的文件分类基础结构( File Classification Infrastructure ,FCI )功能。

如你所见，DAC 是一项广泛的功能，成功部署需要整个组织内 IT 部门内外的资源共同参与。我们将在此讨论此功能的 Active Directory 配置组件，以及用于验证配置步骤的快速演练。关于如何最好地部署 DAC 以及各种文件服务器特定功能的讨论，我们将留给更有资格讨论这些主题的其他出版物。

#### 为动态访问控制( Dynamic Access Control ,DAC)配置 Active Directory

部署 DAC 有几种不同的范式，这使得相关讨论更加复杂。只需组成员身份，无需任何额外配置，即可利用复合访问控制列表( Access Control List ,ACL)功能。但是，如果你希望开始基于用户（或其设备）的属性构造 ACL，则需要在 Active Directory 中配置*声明类型( claim types )*以及一些组策略( Group Policy )设置。

最后，你可以发布文件系统访问策略，这些策略根据文件自身的属性，动态地将 ACL 应用或模拟到文件系统数据。这些策略称为*中央访问策略( central access policies )*。中央访问策略由一系列*中央访问规则( central access rules )*组成，这些规则用于控制将应用于匹配文件和文件夹的 ACL。可在文件和文件夹上设置的属性通过*资源属性( resource properties )*发布。

幸运的是，Microsoft 提供了一个图形用户界面( Graphical User Interface ,GUI)，用于配置大多数 DAC 功能集。如果你尚未浏览过 Active Directory 管理中心( Active Directory Administrative Center ,ADAC)中的动态访问控制节点，请花几分钟时间了解一下。我们刚才讨论的每个组件都可在动态访问控制节点下配置。唯一必须仅通过 Windows PowerShell 配置的组件是声明转换功能，当你需要跨林信任( forest trust )传递声明时会用到该功能。

##### 配置声明类型( Claim Type )

你很可能要处理的第一个任务，是让属性( attribute )可用作声明( claim )。这可通过在 Active Directory 中创建声明类型来配置。声明类型将 Active Directory 中用户或其设备的某个属性映射为用户访问令牌( access token )中包含的声明。要创建声明类型，请启动 Active Directory 管理中心( Active Directory Administrative Center ,ADAC )，然后浏览到 *Dynamic Access Control\Claim Types*（即动态访问控制( Dynamic Access Control ,DAC )下的声明类型）。在图 16-20中，我们将创建一个名为 *Employee Type* 的声明类型。此声明来源于 `employeeType` 属性。




![Creating the Employee Type claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663522.webp)


图 16-20. 创建 Employee Type 声明

如果声明中将包含一组已知值，你可以在屏幕底部配置建议值( suggested value )，这些值会显示在访问控制列表( Access Control List ,ACL )编辑器的下拉列表中。图 16-21展示了如何为全职员工( full-time employee )添加建议值。值字段对应 Active Directory 属性中存储的实际数据，而显示名称( display name )字段则是 ACL 编辑器中显示的内容。创建声明类型后，它将在整个林( forest )中的 Windows Server 2012 文件服务器( file server )上可用。




![Adding a suggested value for a claim](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663523.webp)


图 16-21. 为声明添加建议值

非常重要的一点是，你必须考虑将属性发布为声明时，对属性中的数据所创建的新依赖关系。一旦将某个属性发布为声明，若不同步更新所有引用该属性格式的 ACL，就无法更改该属性中存储的数据格式。如果直接从另一个系统（例如人力资源数据库）获取属性值，则需要将此依赖关系告知源系统( source system )的所有者。若未在 Active Directory 团队和文件服务器团队之间进行协调，就无法更改源系统中的值。

##### 配置中央访问策略

中央访问策略( Central Access Policies )使组织能够基于数据的属性，从中央位置（Active Directory）对数据应用访问规则。当您有机制对数据进行分类，并且需要遵守特定的策略或法规时，此功能尤其有用。例如，您可能有一个策略，规定任何包含个人身份信息( Personally Identifiable Information ,PII )（例如，国家/地区身份证号）且分类为中等影响或更高级别的数据，只能由全职员工访问。

首先，使用 Active Directory 管理中心( Active Directory Administrative Center ,ADAC )启用个人身份信息资源属性( Resource Property )。这是一个动态访问控制( Dynamic Access Control ,DAC )开箱即用的资源属性。您可以根据需要添加任意数量的资源属性，和/或自定义包含的资源属性。

接下来，您需要使用 ADAC 定义中央访问规则( Central Access Rule )，该规则描述您想要实现的访问控制。中央访问规则由确定规则适用数据的范围条件( Scoping Criteria )以及应用于该数据的 ACL 组成。要将规则范围限定为仅适用于 PII，请编辑目标资源条件，如图 16-22所示。




![Central access rule targeting criteria](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663524.webp)


图 16-22. 中央访问规则目标条件

接下来，配置权限以仅限制具有 Employee Type 声明且值为 Full Time Employee 的 Domain Users 访问，如图 16-23所示。您可以将权限配置为以“建议”模式运行，在此模式下，权限与策略不匹配的资源将记录在事件日志中，也可以对所有匹配的资源强制执行权限。我们建议您从审核/建议模式开始，以评估策略的影响。




![Central access rule permissions editor](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663525.webp)


图 16-23. 中央访问规则权限编辑器

完成后，您的中央访问规则应类似于图 16-24。

创建好要应用到资源的规则后，需将其添加到中央访问策略( Central Access Policy )中。图 16-25 展示了一个包含刚创建规则的基本策略。策略准备好应用后，需通过组策略( Group Policy )将其提供给文件服务器。




![Central access rule configuration](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663526.webp)


图 16-24. 中央访问规则( Central Access Rule )配置

在将要应用中央访问策略的组策略中，浏览到*计算机配置\策略\Windows 设置\安全设置\文件系统\中央访问策略*节点。右键单击并选择“管理中央访问策略”，可以应用一个或多个策略。添加上一步中创建的策略。




![New central access policy](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663527.webp)


图 16-25. 新建中央访问策略

您还需要启用中央访问策略审核功能，以利用我们在中央访问规则中选择的审核/建议模式。为此，请在组策略管理编辑器中的*安全设置*下，浏览到*高级审核策略配置\审核策略\对象访问*节点。为*审核中央访问策略暂存( Audit Central Access Policy Staging )*和*审核文件系统( Audit File System )*条目启用成功和失败审核。

将中央访问策略发布到文件服务器后，必须将该策略应用到文件夹结构。只有完成此步骤，策略中的规则才会生效。要完成此步骤，请打开要应用策略的文件夹的属性，并访问“安全”选项卡。单击“高级”，切换到“中央策略”选项卡，然后应用之前创建的策略，如图 16-26 所示。




![Central access policy application](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663528.webp)


图 16-26. 中央访问策略应用

##### Kerberos 策略

动态访问控制（Dynamic Access Control，DAC）的 Kerberos 前提条件应从**域功能级别（DFL）**判断，而不是简单地看林功能级别（FFL）是否为 Windows Server 2012。`Always provide claims` 和 `Fail unarmored authentication requests` 这两个 KDC 策略选项要求域功能级别至少为 Windows Server 2012；在 Windows Server 2008 R2 或更低 DFL 中，即使选择这些选项，域控制器也会按 `Supported` 模式处理。Windows Server 2016、2025 等更高 DFL 满足这一功能级别要求。

在所有域控制器都运行支持声明、复合身份验证和 Kerberos 强化的 Windows Server 版本时，可以在应用于 DC 的 GPO 中浏览到 *Computer Configuration\Policies\Administrative Templates\System\KDC*，启用“KDC 支持声明、复合身份验证和 Kerberos 强化”（KDC support for claims, compound authentication, and Kerberos armoring），并按部署选择 `Always provide claims`。若 DC 版本混合，则只能使用 `Supported`，并确保有足够的受支持 DC 能够处理所有需要 DAC 的客户端请求；不能假定任意站点总有支持声明的 DC。

`Fail unarmored authentication requests` 会拒绝不支持 Kerberos armoring（FAST）的客户端请求。Windows 7 及更早版本，以及未启用相应 Kerberos 客户端策略的系统，可能因此无法完成身份验证。除非已验证所有客户端和服务端兼容，否则不要启用该选项。

如果文件服务器的 DACL 使用声明，但用户取得的服务票证中不包含声明，文件服务器还必须配置为按需向支持声明的 KDC 请求包含用户声明的服务票证。跨林访问时，用户域、资源域及林根域的功能级别和信任关系也必须满足 DAC 的跨林要求。参见 [Microsoft：动态访问控制概述](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview) 和 [KDC 策略说明](https://learn.microsoft.com/en-gb/windows/client-management/mdm/policy-csp-admx-kdc)。

如果使用 Windows 8 或更高版本的客户端并希望利用设备声明（Device Claims），还必须在客户端 GPO 中启用 Kerberos 客户端对声明、复合身份验证和 Kerberos 强化的支持，并启用复合身份验证。设备声明需要客户端、KDC 和资源服务器共同支持；仅在 ADAC 中创建声明类型并不会自动让设备声明出现在访问令牌中。

#### 在文件服务器上使用动态访问控制

虽然我们已经探讨了如何通过中央访问策略应用访问控制列表，但也可以直接开始使用声明以及动态访问控制带来的新 ACL 功能，而不必经过中央访问策略流程。

##### 使用组进行复合表达式配置

开箱即用，您可以在 Windows Server 2012 文件服务器上直接创建仅涉及现有组成员身份的 ACL。这项新功能的强大之处在于，您可以使用 *AND* 和 *OR* 运算符定义布尔表达式，并设置匹配条件（例如要求用户是列表中一个或多个组的成员）。

回顾之前的示例，我们需要将文件夹的访问权限限制为同时属于财务用户组和管理人员组的用户。要完成此任务，请打开文件夹的安全属性，然后单击“高级”。将财务用户组添加到 ACL 并配置权限（例如读取或写入访问权限）。接下来，添加一个条件，要求用户同时也是管理人员组的成员，如图 16-27所示。

![Compound group expression](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663529.webp)

图 16-27. 复合组表达式

虽然这只是一个仅包含两个组的简单示例，但您可以看到，利用现有的 Active Directory 组，可以轻松构建更为复杂的表达式来映射组织结构。只需在文件服务器上利用此功能，就能大幅减少某些用户所属的组数量，这完全可行。

##### 在 ACL 中使用声明

图 16-27中使用的同一个编辑器，也可用于基于用户和设备声明以及目标资源属性来构建表达式。举一个简单的例子，让我们扩展之前构建的表达式——该表达式允许财务用户和管理人员组的成员访问——增加一个要求：用户不得为供应商。

为此，添加一条规则，指明“员工类型”不等于“供应商”，如图 16-28所示。您会看到，下拉列表中已预填充了我们在创建声明类型时定义的推荐值列表。

![Excluding vendors from access to data](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663530.webp)

图 16-28. 将供应商排除在数据访问之外

##### 审核

你可以运用我们刚刚探讨过的文件访问概念来配置审核。这极大地提升了 Windows 中文件系统审核功能的实用性。以往，审核功能往往会造成信息过载，因为在配置需要审核哪些操作方面缺乏灵活性。

考虑到能够基于用户、设备和资源属性构建表达式，你可以配置一条审核规则，仅审核对包含个人身份信息( Personally Identifiable Information ,PII )的资源的访问，如图 16-29 所示。




![Configuring auditing of access to personally identifiable information](./image/16.%20Active%20Directory%20Security%20Permissions%20and%20Auditing/httpatomoreillycomsourceoreillyimages1663531.webp)


图 16-29. 配置对个人身份信息访问的审核

### 16.9. 总结

安全始终重要，而当涉及对组织网络的访问时，它更是至关重要。我们希望本章能让您理解，如何对整个域( Domain )或单个对象的各个属性( Property )允许或拒绝访问权限( Permission )。审核( Auditing )也是安全的一部分，而预先设计好相关机制——使其能够持续运行，或在需要时随时启用——是跟踪此类系统的最佳方式。

向对象分配权限和审核条目( Auditing Entry )表面上似乎很简单。然而，一旦开始深入探究设置权限和审核条目的艺术，就会很快发现需要考虑的事项非常多。全局设计( Global Design )是必要的第一步。动态访问控制( Dynamic Access Control ,DAC)使规划变得更加重要，因为它能够针对活动目录( Active Directory ,AD)中的各个属性值( Attribute Value )创建安全依赖关系( Security Dependency )。

尽管以后通过添加额外容器( Container )来扩展目录树( Tree )很少会成为问题，但在大型目录树中，制定一些总体准则或规则，以便为整个设计和重新设计过程赋予一定的结构感，是很有意义的。理想情况下，我们在此处展示的黄金规则( Golden Rule )和表格应能让您规划和实施合理的权限方案( Permission Scheme )，而这正是本章的目标。

---

## 第 17 章 设计和实现架构扩展

在考虑扩展 Active Directory 架构时，需要牢记几项重要原则：

- Microsoft 设计 Active Directory 时，已经包含了大多数组织通常需要的对象和属性。但 Microsoft 无法预先知道每家公司需要保存的所有对象类型和业务属性，因此架构本身被设计为可以扩展。如果某些数据需要在日常工作中使用，那么对相应对象和属性的设计就不应草率处理。管理员需要理解架构的作用，以及如何安全地扩展架构。扩展架构是一种解决实际问题的有效方式；如果不了解这种可能性，就可能无法意识到它正是某个问题的合适解决方案。
- 架构扩展必须经过认真设计，因为新建的类或属性会成为架构中的永久组成部分。在 Windows Server 2003 及更高版本的林中，可以禁用或重新定义架构对象，但不能将其彻底删除。
- 尽管扩展 Active Directory 并不困难，许多组织仍然担心架构扩展会影响现有环境。Windows 2000 中一个较大的障碍是：每次扩展部分属性集（Partial Attribute Set，即向全局编录添加属性）时，都需要对所有全局编录（Global Catalog，GC）服务器执行完整重新同步。Microsoft 在 Windows Server 2003 中解决了这个问题，不再要求执行完整重新同步。

本章将介绍从设计到实施架构扩展的完整过程，并讨论如何避免常见问题。我们会先分析如何决定是否需要修改架构，再介绍类和属性的设计方式，最后说明如何实际创建架构扩展，以及管理过程中需要注意的事项。

本章不会尝试列举所有可能的架构扩展示例，因为组织需要的数据类型各不相同。示例主要使用一个新的通用类，以及对默认用户对象添加少量属性。涉及修改现有类时，我们将以扩展用户对象类为例。

> **注意**：如果尚未阅读第 5 章，建议先阅读该章，以充分理解 Active Directory 架构。本章将直接使用第 5 章介绍的相关概念。

### 17.1 在组织中指定负责人

如果组织尚未指定专人集中管理对象标识符（Object Identifier，OID）命名空间，就应当明确这一职责。负责 OID 的管理员需要完成以下工作：

- 获取组织可用的 OID 命名空间；
- 为该命名空间设计适合组织使用的层次结构；
- 维护命名空间结构图和已经分配的 OID 清单；
- 根据需要为新的架构类和属性分配唯一 OID；
- 记录每个 OID 的用途、申请原因，以及对应架构扩展的目标。

每当组织需要在架构中添加新的类或属性时，OID 管理员都应为其分配唯一 OID，并将相关信息记录在案。请记住，除了 Active Directory，组织中的其他团队也可能需要使用 OID。例如，其他 LDAP 目录和简单网络管理协议（Simple Network Management Protocol，SNMP）应用程序同样会使用 OID。

Active Directory 管理员则负责为林设计和创建适当的架构类，并实施第三方应用程序所需的架构扩展。其职责包括：根据组织内部的需求实际修改架构；避免创建功能重复的对象；合理利用继承；为需要高效查询的属性建立索引；以及确保部分属性集包含正确的属性。

> **注意**：如果你正在开发会修改其他组织架构的代码，例如某个软件产品的安装程序，随附文档应明确列出将创建的类和属性，并解释创建它们的原因。执行架构修改的代码需要使用具有“架构管理员（Schema Admins）”组权限的账户运行，因为许多组织默认不会将任何用户加入该组。

更好的做法是向组织提供用于架构修改的 LDIF 文件。这样，组织可以先审查实际变更，再将其与其他架构修改合并到批量更新流程中，从而更容易完成测试和生产部署。一些大型组织有严格的架构变更控制流程，要求所有变更都必须以 LDIF 文件形式提交。在这种组织中，如果没有提供所要求的 LDIF 文件，架构更新可能会被拒绝。

OID 管理员与 Active Directory 管理员不一定由不同人员担任；在实际组织中，两项职责完全可能由同一个人或同一团队负责。

### 17.2 更改架构前的考量

在决定修改架构之前，不仅要检查命名空间，还要充分了解计划存储在 Active Directory 中的数据。只有先明确数据的内容和用途，才能判断需要做出哪些架构更改，以及这些更改可能产生什么影响。

#### 设计数据

无论组织采用哪种方式将数据迁移到 Active Directory，最终都必须明确需要在目录对象中保存哪些数据。

例如，是否可以使用用户对象现有的 `physicalDeliveryOfficeName` 属性？是否需要使用 `telephonePager`？在迁移过程中，是否要合并办公地点清单和电话数据库？如果还需要记录员工掌握的语言、持有的资质、鞋码、衬衫尺码、子女数量或其他信息，又应该如何处理？

其中一部分属性已经存在于 Active Directory 架构中，另一部分则没有。你必须决定哪些数据确实需要加入目录。并不是所有数据都适合保存在 Active Directory 中。即使在目录中保存鞋码数据在技术上没有问题，也未必具有业务价值。

应当考虑这样一个问题：这些数据是否需要在某个域的所有域控制器（Domain Controller，DC）或林中的所有全局编录服务器上复制和保存？

对于某些数据，应用程序分区（Application Partition）、Active Directory 轻型目录服务（Active Directory Lightweight Directory Services，AD LDS），甚至 SQL Server 数据库可能是更合适的存储位置。当数据具有敏感性或保密性时，尤其应考虑将其存储在 Active Directory 林之外。

还要记住，添加到目录中的每项数据都需要参与复制。这会增加网络流量和存储需求，也可能延长新域控制器的部署时间。如果数据经常发生变化，还必须考虑额外的复制负载。复制负载过高时，额外开销可能导致整个目录的复制延迟增加。

#### 是否真的需要修改架构

当发现 Active Directory 架构缺少某个属性时，首先要判断修改架构是否确实是解决问题的最佳方式。

例如，发现架构缺少一整套对象和多个属性，与发现打印机对象缺少一个用于记录“需要为打印机补充碳粉的人员”的属性，是完全不同的情况。即使只是希望在现有对象上增加三个属性，也没有规定必须立即修改架构。这取决于实际需求和可用方案。

在做出决定之前，应先检查现有对象和属性，看看是否已经有可以满足需求的字段。

假设需要在用户对象中保存员工识别编号（Staff Identification Number）。此时应先检查用户对象是否已有某个尚未使用、且适合保存该编号的属性。如果存在合适的属性，就可以避免修改架构。

例如，莱斯特大学（Leicester University）曾需要为大量学生保存一个用于识别申请人的编号。英国大学和学院招生服务机构（Universities and Colleges Admissions Service，UCAS）会在申请人开始申请时分配一个 10 位数字的 Personal ID（也称 UCAS ID）。它用于识别 UCAS 申请记录，并非由每所大学分配的内部学籍号，也不应被描述为贯穿学生整个本科阶段的永久学籍标识。若大学需要内部学生编号，应由大学自身的学生信息系统分配并维护。参见 [UCAS：术语说明](https://www.ucas.com/ucas-terms-explained)。

默认架构中没有名为 `UCAS-Number` 的属性，因此当时有两种选择：寻找一个名称和用途合适、但尚未使用的现有属性，或者修改架构创建新属性。

原案例曾考虑将 `employeeID` 用于保存 UCAS 编号，但这只能作为历史案例看待，不应直接当作当前设计建议。UCAS 编号标识学生，而 `employeeID` 的语义是员工编号；两者并不相同。若组织没有正式定义一个跨员工、学生等主体通用的标识语义，就不应为了避免架构扩展而复用 `employeeID`。更稳妥的方案是选择语义完全匹配且已获授权的现有属性；如果不存在这样的属性，就创建专用自定义属性。

这个例子真正要说明的是：修改架构之前应先检查现有属性，但“属性当前没有值”并不等于“属性可以被任意改作他用”。

> **警告**：不要将基础架构属性改作与其原始用途无关的数据字段。Windows 后续版本、Exchange 或第三方应用程序可能会基于该属性的原始语义作出假设。如果已经错误复用某个属性，后续可能需要迁移数据、创建正确的自定义属性，并更新所有依赖该属性的应用程序。

如果林中已经安装 Microsoft Exchange，架构中通常会有一组可供收件人管理使用的扩展属性。Exchange 提供 15 个单值自定义属性（`CustomAttribute1` 至 `CustomAttribute15`，对应 AD 中的 `ms-Exch-Extension-Attribute1` 至 `ms-Exch-Extension-Attribute15`），以及 5 个多值扩展自定义属性（`ExtensionCustomAttribute1` 至 `ExtensionCustomAttribute5`）。Exchange 2010 SP2 及之后版本还在架构中加入 `ms-Exch-Extension-Attribute-16` 至 `-45`，但这些属性保留供 Exchange 将来功能使用，不应使用非 Exchange 工具自行写入。只有在 Exchange 架构已安装、属性尚未被组织中的其他流程占用，并且邮件/目录服务负责人同意的情况下，才应将前 15 个自定义属性用于组织数据。参见 [Microsoft：Exchange 自定义属性](https://learn.microsoft.com/en-us/Exchange/recipients/mailbox-custom-attributes)。

在少数情况下，使用扩展属性或未使用的现有属性确实很方便。但如果需要保存 20 或 30 个复杂属性，而且每个属性都有特定语法；或者需要创建 20 种对象类型，每种对象又包含 30 个属性，那么继续使用这些备用属性就会变得困难。这时就需要从整体上重新设计数据模型。

#### 从全局角度进行设计

在列出所有数据后，如果发现现有架构无法保存这些数据，或者无法以合适的方式保存，就需要考虑组织架构的长期设计。对于每个准备新增的类或属性，都应考虑以下问题：

- **该类或属性是否已经以某种形式存在？**

  先检查该属性是否已经包含在默认架构中，或者是否已经由其他管理员创建。如果已经存在，应先判断能否直接使用。如果无法满足需求，则需要进一步考虑修改现有属性，还是创建新的属性。

  如果现有属性已经没有用途，也可以考虑创建新属性、迁移现有数据，再将旧属性标记为失效。以上都是需要事先评估的方案。

- **该类或属性只服务于某个特定用途，还是可能被组织中的其他团队使用？**

  如果它只用于一个特定应用，提出变更的一方应清楚自己需要什么。如果其他团队也可能使用该类或属性，就应当考虑更广泛的需求，确保其设计能够适应未来的扩展，并且不会因为更新架构对象而影响现有对象实例。

  例如，设计属性时应考虑语法（Syntax）以及字符串或整数的最大值和最小值是否合适。假设现在创建了一个长度为 5 至 20 个字符的 `CASE_INSENSITIVE_STRING` 属性，日后却需要将其改为长度相同的 `CASE_SENSITIVE_STRING`。由于属性创建后无法直接更改语法，因此只能创建新属性并迁移数据。

- **是否正在通过新增属性扩展现有类？**

  如果是，应该考虑将这些属性放入一个辅助类（Auxiliary Class），再将辅助类添加到目标对象，而不是直接把每个属性都加入现有类。

- **是否要为通常通过标准 GUI 工具管理的类增加属性？**

  例如，管理员可能使用 Active Directory 用户和计算机（Active Directory Users and Computers，ADUC）管理用户对象。新添加的属性不会自动显示在现有 GUI 中，因此可能需要修改管理工具，或者扩展工具（如果支持）。在设计扩展时，必须考虑这些变更对现有工具和自定义管理工具的影响。

归纳起来，架构设计需要回答四个问题：

- 这项更改是否适用于该对象的所有潜在用途和使用者？
- 这项更改是否会影响将来对该对象或其他对象进行的扩展？
- 这项更改现在或将来是否会影响其他团队或人员？
- 这项更改是否会影响组织内部或外部人员正在开发的应用程序？

> **注意**：与规划 OID 命名空间一样，类和属性也应使用合理的名称。建议使用能够唯一标识组织的前缀，并采用由连字符分隔、单词首字母大写的命名方式。有关前缀选择的更多说明，请参阅下面的侧栏。

#### 选择合理的命名前缀

乍看之下，为架构扩展使用唯一前缀似乎并不重要。但如果另一家公司使用了相同的前缀，问题就可能变得十分棘手，尤其是在该公司是应用程序供应商的情况下。

例如，假设 MyCorp Financial Services 使用 `myCorp` 作为架构扩展前缀，并创建了两个属性：`myCorpAttrib1` 和 `myCorpAttrib2`。后来，MyCorp Financial Services 从另一家公司 MyCorp Software Solutions 购买了一套软件，而该软件也使用了相同的属性名称。

此时，MyCorp Financial Services 就会陷入困境。它只能考虑修改自己原有属性的名称及其所有引用，才能让新购买的软件正常使用。如果不重命名原有属性，就无法在目录中再次创建同名属性。

还有一条重要原则：不要修改默认系统属性。这样可以避免与操作系统预期使用的属性发生冲突，降低系统升级或与 Exchange 等其他应用程序配合使用时出现问题的风险。向现有类添加额外属性通常没有问题，但应避免改变已有属性的定义或原始用途。

### 17.3 创建架构扩展

可以通过三种方式修改 Active Directory 架构：

- 使用 Active Directory Schema MMC 管理单元；
- 使用 LDIF 文件；
- 通过 ADSI 或 LDAP 以编程方式修改架构。

Active Directory Schema MMC 管理单元的使用方式比较直观，本章不会花太多篇幅介绍其基本操作；后面会在讨论 Schema Master FSMO 角色时再次涉及。通常不建议直接使用该管理单元在生产环境中实施架构扩展。更推荐使用 LDIF 文件，因为 LDIF 是一种特殊格式的文本文件，易于审阅、记录和归档。大多数供应商也会提供包含架构扩展内容的 LDIF 文件，供管理员检查并在合适的时间导入。

手工编写完整的 LDIF 架构扩展文件可能比较繁琐。一个更方便的方式是先在开发林（Development Forest）或 AD LDS 实例中，使用 Active Directory Schema MMC 管理单元创建架构扩展。完成后，再通过 `ldifde` 或 AD Schema Analyzer 将更改导出为 LDIF 文件，并将该文件交付给生产环境管理员。有关 AD LDS 和 AD Schema Analyzer 的更多信息，请参阅第 20 章。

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

##### 允许在 Windows 2000 上修改架构

在 Windows 2000 中，还需要解除一项额外限制，Schema Master FSMO 角色持有者才会允许修改架构。

首先，执行架构修改的用户必须属于位于林根域中的 Schema Admins 组。其次，还需要在准备执行修改的域控制器上调整注册表。

在 Schema Master 本身上，使用 `regedt32.exe` 或 `regedit.exe` 打开注册表，定位到：

~~~
HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters
~~~

创建一个名为 `Schema Update Allowed` 的 `REG_DWORD` 值，并将其设置为 `1`。完成后，该域控制器就允许执行架构修改。

也可以将以下内容保存为扩展名为 `.reg` 的文件，然后在需要启用架构更新的域控制器上运行：

~~~
REGEDIT4
[HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\NTDS\Parameters]
"Schema Update Allowed"=dword:00000001
~~~

在目标域控制器上完成注册表设置，并确保执行修改的账户属于 Schema Admins 组后，就可以在该域控制器上执行架构更改。

#### 架构缓存

每台域控制器都会在内存中保存一份完整的 Active Directory 架构副本，这份副本称为*架构缓存（Schema Cache）*。其主要用途是在系统根据名称查询架构对象 OID 时，提供快速响应。

架构缓存实际上由一组哈希表构成，其中包含系统已知的所有 `classSchema` 和 `attributeSchema` 对象，以及用于快速查找的索引。例如，`attributeSchema` 对象会根据 `attributeID`、`mAPIId` 和 `lDAPDisplayName` 建立索引；`classSchema` 对象则会根据 `governsID` 和 `lDAPDisplayName` 建立索引。

域控制器启动时会加载架构缓存。架构发生更新后，系统还会在后续的五分钟更新周期中重新加载缓存。如果刚刚创建了新的类或属性，并且需要立即使用它们，也可以手动触发缓存刷新。

将架构缓存在内存中，是为了让需要频繁访问架构的操作能够快速完成。如果每次创建对象时都直接访问并解析完整架构，系统需要执行大量检查，并设置对象的默认值，性能开销会很高。因此，底层架构发生变化后，缓存不会立即同步，而是存在一定延迟。实际环境中，架构通常也是批量更新的。如果在一次五分钟更新完成后仍持续创建架构对象，系统会在后续周期继续按五分钟间隔刷新缓存。

在底层架构已经更新、但缓存尚未刷新这段时间内，系统无法根据新类或新属性创建对象实例。原因是对象创建过程使用的是缓存，而不是直接查询底层架构。此时尝试创建对象可能会失败。

如果需要立即刷新架构缓存，可以修改 RootDSE 上的特殊操作属性。后面介绍如何使用 Schema MMC 管理单元创建和禁用类时，还会再次涉及这一操作。类似地，将架构对象标记为失效后，变更也要等到缓存刷新才会完全生效。

虽然缓存刷新之前不能使用新类或新属性创建对象实例，但仍然可以将刚创建的属性或类添加到其他正在创建的类中。原因是这类操作可以通过 OID 引用属性或类，无需根据名称在架构缓存中查找。Active Directory 仍然会执行验证数据有效性的系统检查，但这些检查针对的是底层架构，而不是缓存。

因此，如果在类定义中使用 `lDAPDisplayName` 引用新属性，就需要先刷新架构缓存，以便系统查找该属性对应的 OID；如果直接使用 OID，则可以跳过这一步。

#### Schema Master FSMO

Schema Master 是五个灵活单主机操作（Flexible Single Master Operations，FSMO）角色之一，负责协调架构更改。通过将架构修改集中到一台域控制器，可以避免多个管理员或应用程序同时在不同域控制器上修改架构。

部署 Active Directory 时，林根域中的第一台域控制器会自动成为 Schema Master。之后，所有架构修改都需要由当前 Schema Master 协调。

可以通过以下三种方式转移 Schema Master 角色：

- 使用 Microsoft 管理控制台（MMC）中的 Active Directory Schema 管理单元；
- 使用 `ntdsutil` 工具；
- 使用 ADSI 或 LDAP 编写代码进行转移。

使用 Active Directory Schema MMC 管理单元转移角色的过程比较简单。首先，连接到准备成为新 Schema Master 的域控制器，然后在管理单元中选择更改操作主机。

具体步骤如下：

1. 启动 MMC，并打开 Active Directory Schema 管理单元。
2. 在左侧作用域窗格中右键单击“Active Directory Schema”。
3. 选择“更改 Active Directory 域控制器”，连接到准备接管角色的服务器。
4. 再次右键单击“Active Directory Schema”，选择“操作主机（Operations Master）”。
5. 在弹出的对话框中确认当前角色持有者，并单击“更改”，将角色转移到当前连接的服务器。

图 17-1 展示了操作主机对话框。

![Transferring the schema master FSMO](./image/17.%20Designing%20and%20Implementing%20Schema%20Extensions/httpatomoreillycomsourceoreillyimages1663532.webp)

图 17-1. 转移 Schema Master FSMO 角色

如果 Schema Master 永久不可用，例如硬件故障或操作系统损坏，就需要在另一台域控制器上*夺取（Seize）*该角色。夺取 FSMO 角色需要使用 `ntdsutil`。有关 FSMO 角色夺取的详细说明，请参阅第 18 章。

#### 使用 LDIF 扩展架构

扩展 Active Directory 架构最常用的方法之一是使用 LDAP 数据交换格式（LDAP Data Interchange Format，LDIF）。LDIF 在 RFC 2849 中定义，使用人类可读的文本文件表示目录数据。管理员既可以使用 LDIF 导出 Active Directory 中的数据，也可以通过 LDIF 添加、修改或删除目录数据。

Windows Server 自带的 `ldifde` 程序可以导入和导出 LDIF 文件。要导入 LDIF 文件，可以运行：

~~~
C:\> ldifde -v -i -f import.ldf
~~~

其中，`import.ldf` 是要导入的 LDIF 文件名。

LDIF 文件由一个或多个条目组成，每个条目描述需要添加、替换或删除的属性。格式比较简单，但语法要求严格。下面的示例展示了如何在 Users 容器中创建一个组对象：

~~~
dn: cn=mygroup,cn=users,dc=mycorp,dc=com
changetype: add
objectclass: group
description: My Group
member: cn=administrator,cn=users,dc=mycorp,dc=com
member: cn=guest,cn=users,dc=mycorp,dc=com
~~~

第一行必须指定对象的 DN。第二行是 `changetype`，可使用 `add`、`modify`、`modrdn` 或 `delete`。如果使用 `add`，就必须提供创建该对象所需的全部必需属性。本例中的组对象只需要指定 `objectClass`；`cn` 已经包含在 DN 中，因此不需要单独指定。

> **注意**：Windows 2000 Active Directory 还要求在创建新用户和组时指定 `sAMAccountName` 属性。

使用 LDIF 创建可移植的架构扩展也很方便。只需在 LDIF 文件中添加或修改所需的 `classSchema` 和 `attributeSchema` 对象，管理员就可以使用 Windows 自带的 `ldifde` 或其他 LDIF 客户端将其导入 Active Directory。

下面的 LDIF 示例会创建一个 Unicode 字符串属性，以及一个包含该属性的辅助类。示例中的 OID 是占位符，导入前必须替换为组织已分配的企业 OID 命名空间下的唯一 OID；不要直接在生产林中使用 `1.2.3.4` 之类的示例编号。对于 Unicode 字符串，`attributeSyntax` 与 `oMSyntax` 应使用匹配的组合 `2.5.5.12` 和 `64`。如果选择 `oMSyntax: 127`，还必须按语法要求提供 `oMObjectClass`。

~~~
dn: cn=myCorp-ITUserBuilding,cn=schema,cn=configuration,dc=X
changetype: add
attributeID: 1.3.6.1.4.1.<EnterpriseNumber>.<AttributeArc>
attributeSyntax: 2.5.5.12
oMSyntax: 64
isSingleValued: TRUE
lDAPDisplayName: myCorp-ITUserBuilding
adminDisplayName: MyCorp IT User Building
searchFlags: 0
isMemberOfPartialAttributeSet: FALSE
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
governsID: 1.3.6.1.4.1.<EnterpriseNumber>.<ClassArc>
objectClassCategory: 3
subClassOf: top
mayContain: myCorp-ITUserBuilding

dn:
changetype: modify
add: schemaUpdateNow
schemaUpdateNow: 1
-
~~~

> **注意**：`schemaIDGUID` 在新增 `attributeSchema` 或 `classSchema` 对象时可由目录服务自动生成；如果同一架构扩展需要部署到多个独立林，并且要在这些林中使用相同的对象类型 ACE，应预先分配并在各林保持一致的 `schemaIDGUID`。`isMemberOfPartialAttributeSet: FALSE` 表示该属性默认不复制到全局编录；只有在确有跨域查询需求时才应将其加入部分属性集。参见 [Microsoft：定义新属性](https://learn.microsoft.com/en-us/windows/win32/ad/defining-a-new-attribute) 和 [Microsoft：属性语法](https://learn.microsoft.com/en-us/windows/win32/ad/syntaxes-for-attributes-in-active-directory-domain-services)。

导入这个示例前，需要将占位符 DN 替换为实际的架构命名上下文（Schema Naming Context，Schema NC）的 DN。可以使用 `ldifde` 的 `-c` 开关和宏扩展功能完成替换：

~~~
C:\> ldifde -i -f schema-extension.ldf -c "cn=schema,cn=configuration,dc=x" "#schemaNamingContext"
~~~

前面已经提到，创建 `attributeSchema` 和 `classSchema` 对象时，必须提供所有必需属性，而且创建顺序也很重要。由于新类需要引用新属性，因此必须先创建属性。

此外，在通过 `lDAPDisplayName` 引用新属性之前，还需要刷新架构缓存。否则，系统可能无法根据名称查找到新属性。为此，需要对 RootDSE（空 DN）执行修改操作，并写入 `schemaUpdateNow` 属性。

> **注意**：如果在 `myCorp-ITUser` 类的 `mayContain` 属性中直接使用前面分配给该属性的 OID，而不是使用 `lDAPDisplayName` 值 `myCorp-ITUserBuilding`，就可以跳过创建属性后的架构缓存刷新。因为使用 OID 时，系统不需要通过名称查找属性。

使用 LDIF 实施架构扩展有两个主要优势。首先，LDIF 是人类可读且语法明确的格式，管理员可以审查实际将要执行的操作。如果使用管理员无法查看源代码的程序进行修改，就很难了解其具体变更。其次，LDIF 文件本身也可以作为架构扩展的文档。由于它只是文本文件，架构管理员可以将其归档，以便以后准确查看某个应用程序曾经实施过哪些修改。

#### 修改架构时系统执行的检查

创建新的类或属性时，Active Directory 会执行一系列检查，以确认架构数据有效。表 17-1 列出了创建属性时系统执行的检查，表 17-2 列出了创建类时执行的检查。

表 17-1. 创建新属性时系统执行的检查

| 属性 | 系统执行的检查 |
| --- | --- |
| `lDAPDisplayName` | 在 Active Directory 中必须唯一。 |
| `attributeId` | 在 Active Directory 中必须唯一。 |
| `mapiId` | 如果存在，在 Active Directory 中必须唯一。 |
| `schemaIDGUID` | 在 Active Directory 中必须唯一。 |
| `attributeSyntax` | 必须与 `oMSyntax` 相匹配。 |
| `oMSyntax` | 必须与 `attributeSyntax` 相匹配。 |
| `rangeLower` | 如果同时设置了 `rangeUpper`，则必须满足 `rangeUpper > rangeLower`。 |
| `rangeUpper` | 如果同时设置了 `rangeLower`，则必须满足 `rangeUpper > rangeLower`。 |
| `linkID` | 在 Active Directory 中必须唯一；反向链接必须有对应的正向链接。 |
| `searchFlags` | 如果属性用于模糊名称解析（Ambiguous Name Resolution，ANR），其语法必须是 Unicode 或 Teletex。 |

表 17-2. 创建新类时系统执行的检查

| 属性 | 系统执行的检查 |
| --- | --- |
| `lDAPDisplayName` | 在 Active Directory 中必须唯一。 |
| `governsID` | 在 Active Directory 中必须唯一。 |
| `schemaIDGUID` | 在 Active Directory 中必须唯一。 |
| `subClassOf` | 必须符合 X.500 规范。例如，辅助类不能继承结构类，抽象类只能继承其他抽象类。该属性引用的类必须已经存在。 |
| `rDNAttID` | 对应属性的语法必须是 Unicode 字符串。 |
| `mayContain` | 引用的属性必须已经在架构中定义。 |
| `systemMayContain` | 所引用的属性必须已经存在。 |
| `mustContain` | 所引用的属性必须已经存在。 |
| `systemMustContain` | 所引用的属性必须已经存在。 |
| `auxiliaryClass` | 所引用的类必须已经存在，并且其 `objectClassCategory` 必须为 `88-Class` 或 `Auxiliary`。 |
| `systemAuxiliaryClass` | 所引用的类必须已经存在，并且其 `objectClassCategory` 必须为 `88-Class` 或 `Auxiliary`。 |
| `possSuperiors` | 所引用的类必须已经存在，并且其 `objectClassCategory` 必须为 `88-Class` 或 `Structural Class`。 |
| `systemPossSuperiors` | 所引用的类必须已经存在，并且其 `objectClassCategory` 必须为 `88-Class` 或 `Structural Class`。 |

#### 使类和属性失效

Active Directory 不允许从架构中删除对象。不过，如果林运行在 Windows Server 2003 或更高版本的功能级别上，就可以重新定义或禁用类和属性。这使管理员能够纠正设计错误，或者停用已经不再使用的类和属性。

如果某个类或属性已经不再需要，可以将其禁用，这通常称为将架构对象标记为*失效（Defunct）*。可以将架构对象的 `isDefunct` 属性设置为 `TRUE`，也可以在 Active Directory Schema MMC 管理单元中取消选中“属性处于活动状态”或“类处于活动状态”选项。

要使属性成功失效，系统会检查该属性是否仍被任何未失效类用作必需属性或可选属性，以及它是否仍被用作某个类的 RDN 属性（`rDNAttID`）。

要使类成功失效，系统会检查该类是否仍被其他未失效类用作父类、辅助类或可能的上级类。如果以后需要重新启用该架构对象，可以将 `isDefunct` 设置为 `FALSE`。重新启用时，系统会执行与创建相应类型架构对象时相同的检查。

> **注意**：若要在 Active Directory Schema MMC 管理单元中查看已经失效的属性和类，需要启用失效对象的显示。可以通过“视图”→“失效对象”完成。

将架构对象标记为失效，不会删除 Active Directory 中已经保存的相关数据。因此，在使类失效之前，应先从目录中删除该类的所有实例；在使属性失效之前，也应清除所有对象上该属性的值。

架构对象失效后，系统会将其视为不可用于创建新实例。尝试创建该类的对象，或向现有对象写入该失效属性，都会失败。不过，作为失效类实例的对象仍然可以删除；搜索失效类的实例也仍然有效。搜索包含失效属性的未失效类同样可以成功，而且所有属性（无论是否失效）仍然可以读取。

保留这些行为，是为了让管理员和应用程序能够找到并清理失效对象实例，以及删除失效属性中遗留的值。

> **注意**：架构对象失效后，其 `distinguishedName`、OID 和 `lDAPDisplayName` 仍然存在。不能创建另一个使用这些相同值的架构对象，不过在大多数情况下，可以修改失效对象的这些值。一个例外是：如果某个 OID 曾用于 `objectClass` 的 RDN 属性，则不能重新使用该 OID。

#### 缓解架构冲突

有些扩展 Active Directory 架构的应用程序并没有遵循本章介绍的最佳实践。最严重的情况之一是：第三方使用了 Microsoft OID 命名空间中的任意 OID。管理员导入这些架构扩展时，操作可能成功，表面上也没有任何问题。但如果 Microsoft 后来在自己的架构更新中使用了相同 OID，就可能导致林升级失败，例如在运行 `adprep` 时无法完成架构升级。

在 Windows Server 2008 之前，可以直接编辑 `adprep` 使用的 LDIF 文件，绕过冲突。但这样做会使林中的基础架构偏离 Microsoft 随各版本 Active Directory 提供的标准架构。

 参数，用于指定验证签名时使用的编录文件。

由于基础架构 LDIF 文件现在具有数字签名，因此不能再通过直接修改这些文件来绕过升级冲突。正确的处理方式是：先将发生冲突的类或属性标记为失效，再使用有效 OID 重新创建它们，最后迁移属性值或重新创建相应对象。完成这些工作后，便可以继续执行 `adprep`。


### 17.4. 总结

对于大型企业或应用程序开发人员而言，精心设计对 Active Directory 架构( Schema )所做的更改，其重要性再怎么强调也不为过。扩展 Active Directory 架构并不是管理员或组织应该害怕的事情，但它是你应该仔细考虑并妥善规划的事情。遵循第5章以及本章中概述的指导，将确保你的架构扩展得到妥善规划。如果某些事情确实没有规划好，你可以使用架构的失效功能来禁用并隐藏类( Class )或属性( Attribute )，以便可以重用它们的名称和唯一标识符。

希望我们不仅向你展示了修改架构的风险和陷阱，还展示了架构为何必要以及它如何支撑整个 Active Directory。虽然修改 Active Directory 时应谨慎，但明智的管理员对 Active Directory 架构应该像对 Windows 注册表一样，没什么可恐惧的。

---

## 第18章 备份、恢复和维护

维护活动目录( Active Directory ,AD)时，一个非常重要但常被忽视的方面是制定可靠的灾难恢复计划( Disaster Recovery Plan )。虽然报告的 Active Directory 损坏事件很少，但确实发生过，无论发生的可能性有多低，你都应该做好准备。你需要恢复意外删除的对象的可能性远高于处理完全损坏，因此你也应该为此做好准备。如果拥有 FSMO 角色的域控制器( Domain Controller ,DC)突然离线，且你无法将其恢复，你是否已经制定了应对计划？这些都是充满压力的场景：客户端在抱怨，或者应用程序不再正常工作，人们怨声载道。在这种时候，你不会希望手忙脚乱地寻找解决方案。拥有文档齐全且经过测试的流程来处理这些问题至关重要。

在本章中，我们将了解如何通过备份 Active Directory 来为故障做好准备。然后，我们将介绍如何从备份中恢复 Active Directory 的全部或部分内容，以及如何从活动目录回收站( Active Directory Recycle Bin )中恢复已删除的对象。接着，我们将介绍如何从 FSMO 故障中恢复。最后，我们将探讨其他可以执行的预防性维护( Preventive Maintenance )操作，以确保 Active Directory 的健康。

### 18.1. 备份 Active Directory

备份 Active Directory 是一项简单的操作。可以使用 Windows 2000 和 2003 附带的 NT Backup 实用工具、Windows Server 2008 及更高版本附带的 Windows Server Backup 实用工具或第三方备份软件包来完成。幸运的是，可以在 Active Directory 联机时对其进行备份，因此不必像某些其他系统那样为了执行备份而担心造成中断。

要备份 Active Directory，必须备份林( Forest )中每个域内一个或多个域控制器( Domain Controller ,DC)的系统状态( System State )。如果希望能够还原林中的任何域控制器，则需要备份每个域控制器。在 Windows 2000 或 Windows Server 2003 域控制器上，系统状态包含以下内容：

- **Active Directory**

  这包括 NTDS 文件夹中的文件，其中包含 Active Directory 数据库(*ntds.dit*)、检查点文件(*edb.chk*)、事务日志文件(*edb\*.log*)以及保留事务日志(*res1.log* 和 *res2.log*)。

- **启动文件**

  计算机启动所需的文件。

- **COM+ 类注册数据库**

  已注册 COM 组件的数据库。

- **注册表**

  注册表的内容。

- **SYSVOL**

  这是 *SYSVOL* 共享，包含所有基于文件的组策略对象( Group Policy Object ,GPO)信息以及 *NETLOGON* 共享，后者通常包含用户登录和注销脚本。

- **证书服务( Certificate Services )**

  这仅适用于运行证书服务的 DC。

> **注意**：尽管大多数备份软件包允许你执行增量备份或差异备份，但在 Active Directory 中，你只能对系统状态执行完整备份。

Windows Server 2008 及更高版本的域控制器( Domain Controller ,DC )系统状态备份除了包含前面列出的组件外，几乎还包含所有操作系统文件。因此，你会注意到 Windows Server 2008 及更高版本 DC 上系统状态备份的大小会大幅增加。

执行备份的用户必须是 Backup Operators 组的成员，或者具备与 Domain Admins 等效的权限。

由于 Active Directory 处理已删除对象的方式，你的备份仅在特定时间段内有效。在 Active Directory 中删除对象时，这些对象最初并不会被完全移除。如果启用了 Active Directory 回收站( Active Directory Recycle Bin )，已删除对象在已删除对象生存期( deleted object lifetime )内会继续驻留在 Active Directory 中，随后还会继续保留至墓碑生存期( tombstone lifetime )结束。已删除对象生存期决定了 Active Directory 将对象保留在回收站中以供恢复的时间长短。墓碑生存期值则决定了在已删除对象超过已删除对象生存期之后，Active Directory 在将其完全移除之前继续保留这些已删除对象的时间长短。这两个生存期均可配置。已删除对象生存期由属性 `msDS-DeletedObjectLifetime` 定义，而墓碑生存期则由以下对象上的 `tombStoneLifetime` 属性定义：




```
cn=Directory Services, cn=Windows NT, cn=Services, cn=Configuration, <ForestDN>
```


不同操作系统版本中新建林的 `tombStoneLifetime` 默认值记录在表 18-1中。默认情况下，`msDS-DeletedObjectLifetime` 属性不会被填充值，因此默认情况下它会使用与 `tombstoneLifetime` 相同的值。这两个值都可以修改，因此你应检查你所在林中的取值分别是多少。就备份而言，你不应还原早于已删除对象生存期与墓碑生存期两者中较小值的备份，否则已删除对象会被重新引入。如果由于某种原因，你无法在这两个值中较小者的时间范围内成功完成备份，请考虑增大这两个值。



表 18-1. 新建林的墓碑生存期

| 操作系统 | 墓碑生存时间( Tombstone Lifetime ,TSL ) |
| ----------------------- | ----------------------------------------- |
| Windows 2000            | 60 天                                   |
| Windows Server 2003     | 180 天                                  |
| Windows Server 2003 R2  | 60 天(R2 中的回归缺陷) |
| Windows Server 2003 SP2 | 180 天                                  |
| Windows Server 2008     | 180 天                                  |
| Windows Server 2008 R2  | 180 天                                  |
| Windows Server 2012     | 180 天                                  |

在考虑保留备份副本的时长时，还有一个需要注意的问题与密码有关。默认情况下，计算机账户( Computer Account )和托管服务账户( Managed Service Account ,MSA )每 30 天更改一次密码。域控制器( Domain Controller ,DC )会接受当前密码以及前一个密码，因此，如果从超过 60 天的备份中还原计算机对象，这些计算机很可能需要重置密码。信任关系( Trust Relationship )也可能受到影响。与计算机账户一样，信任对象中也会存储当前密码和前一个密码，但与计算机账户密码不同，信任密码每 7 天更改一次。这意味着，如果从超过 14 天的备份中以授权方式还原信任对象，则可能需要重置信任。

> **警告**：域控制器备份明确不支持磁盘映像。这涵盖了所有映像实例，从虚拟硬件磁盘备份到使用 Ghost 等磁盘映像软件，再到各种附加存储产品中提供的特殊映像功能。活动目录( Active Directory )是一个跨多个域控制器( Domain Controller ,DC)运行的分布式系统，每个域控制器都为其他域控制器维护状态。对分布式系统的各个部分进行映像并单独恢复，可能对整个目录的一致性造成灾难性后果。可能出现的问题包括 USN 回滚、残留对象以及 SID 回滚。

使用磁盘映像的唯一安全方式是关闭林中的所有域控制器，然后对磁盘进行映像。当需要恢复时，同样关闭所有域控制器，并将每个域控制器回滚到同一时间点。尽管这是一种安全的方式，但 Microsoft 仍不支持，且仅应在测试环境中使用。

有关更多详细信息，请参阅 MS 知识库文章 [875495](http://bit.ly/16IjhbM)。

#### 使用 NT 备份实用工具

NT 备份实用工具( NT Backup utility )安装在所有 Windows 2000 和 Windows Server 2003 计算机上。可以通过转到“开始”→“所有程序”→“附件”→“系统工具”→“备份”来使用它。也可以转到“开始”→“运行”，输入 **`ntbackup`**，然后单击“确定”来启动它。图 18-1 显示了 Windows Server 2003 下 NT 备份实用工具的第一个屏幕。




![NT Backup or Restore Wizard](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663533.webp)


图 18-1. NT 备份或还原向导( NT Backup or Restore Wizard )

NT 备份实用工具可用于备份系统，也可用于执行还原。我们将在本章后面介绍还原。如果在第一个屏幕上单击“高级模式”( Advanced Mode )链接，则会看到如图 18-2 所示的屏幕。




![Advanced mode NT backup](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663534.webp)


图 18-2. 高级模式 NT 备份

在本例中，我们单击了“备份”( Backup )选项卡，然后选中了“系统状态”( System State )旁边的复选框。如果需要，我们也可以备份任何其他驱动器，但在执行 Active Directory 的基本还原时，只需要系统状态。

单击“开始备份”( Start Backup )按钮，即可启动备份。在图 18-2中，我们将 *D:* 驱动器配置为存储备份文件的位置。如果需要，这也可以是远程文件服务器或其他备份介质。

还可以通过单击“开始备份”按钮，然后单击“计划”( Schedule )按钮，按我们选择的时间间隔计划备份。之后，单击“属性”( Properties )按钮，将弹出如图 18-3 所示的屏幕。




![Scheduling NT Backup](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663535.webp)


图 18-3. 计划 NT 备份

在本例中，我们将备份配置为每天上午 7:30 运行一次。图 18-3 中的屏幕实际上是计划任务( Scheduled Tasks )的一部分，计划任务是 Windows 2000 和 Windows Server 2003 中可用的作业计划系统。

#### 使用 Windows Server Backup

Windows Server 2008 引入了一个完全重构的备份和还原实用工具。如果您习惯了 NT Backup，则需要做一些调整，因为该工具已经完全重新设计，并有一些重大的新限制。为了节省篇幅，本书中我们只讨论特定于备份和还原 Active Directory 的功能。有关 Windows Server Backup (WSB) 的完整介绍，请访问[此网站](http://bit.ly/ZqhgKH)。

> **注意**：Windows Server Backup 默认情况下不会安装。要使用它，必须使用服务器管理器( Server Manager )安装该功能。

要启动 WSB，请转到“开始” → “管理工具” → “Windows Server Backup”。该工具已转换为 MMC 管理单元，如图 18-4 所示。

> **注意**：你可以直接通过“开始”→“运行”→**`wbadmin.msc`** 启动 WSB，而无需在开始菜单中查找。

![Windows Server Backup](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663536.webp)

图 18-4. Windows Server 备份

Windows Server 备份必须备份到不包含系统状态备份任何组件的卷。这意味着你不能选择包含系统文件、活动目录数据库（*ntds.dit*）、Sysvol、活动目录事务日志等的卷。备份将在指定驱动器上按 *<Drive>:\WindowsImageBackup\<HostName>\Backup <time stamp>* 的目录结构创建。有关绕过此限制的信息，请参阅即将出现的侧边栏允许系统状态备份到任意卷。如果你未启用此设置，并且指定了一个不在备份范围内的卷，你将收到类似于图 18-5的错误。你也可以指定网络路径进行备份。

![Windows Server Backup error](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663537.webp)

图 18-5. Windows Server 备份错误

允许系统状态备份到任意卷

默认情况下，你不能在包含备份文件所在卷上创建系统状态备份。然而，你可以设置一个注册表值来绕过此限制。你还需要使用两倍的空间，因为卷影复制（参见配方 18.4）将创建备份的卷影副本。

要启用此功能，请在 `HKLM\SYSTEM\CurrentControlSet\Services\wbengine\SystemStateBackup` 下创建一个名为 `AllowSSBToAnyVolume` 的 `REG_DWORD`。将 `AllowSSBToAnyVolume` 的值设置为 `1`，以启用将系统状态备份到包含在备份中的卷。

有关此注册表设置的更多信息，请参阅 http://support.microsoft.com/kb/944530。

由于进行此更改存在风险，我们建议如果你打算在域控制器上使用 Windows Server 备份，请专门设置分区方案，以便有一个单独的卷用于存储备份。

若要创建系统状态备份( System State Backup )，请在备份向导( Backup Wizard )中选择“自定义备份配置”。接下来，单击“添加项”，然后选择“系统状态”。您可能还需要选择文件，例如非 AD 集成的 DNS 区域( DNS Zone )或任何其他特定于域控制器( Domain Controller ,DC)的数据。在下一页上，选择目标位置，例如网络共享( Network Share )或另一个本地驱动器，然后完成向导。在我们的测试系统上，在 Windows Server 2008 R2 Enterprise 上新建 Active Directory 林( Active Directory Forest )时，系统状态备份总大小约为 10 GB。

如果要从命令行创建系统状态备份，该怎么办？创建存储在 *E:* 驱动器上的备份的命令为 *wbadmin start systemstatebackup -backuptarget:E: -quiet*。如果未指定 *-quiet*，系统将在备份完成前提示您继续。

#### 备注

有关 Windows Server Backup 和 Active Directory 的详细信息,请参阅[此链接](http://bit.ly/13yca7R)中的“AD DS Backup and Recovery Step-by-Step Guide”。

### 18.2 还原域控制器

当域控制器发生故障时，首先需要评估故障对整个域环境的影响。可以先回答以下问题：

- **该域控制器是否是域中唯一的一台域控制器？**

  这是最严重的情况。只有当一个域中部署了多台域控制器时，Active Directory 的冗余机制才能发挥作用。如果域中只有一台域控制器，就存在单点故障。除非能够让这台服务器重新上线，或者从备份中恢复，否则整个域都可能无法挽回地丢失。

- **该域控制器是否持有 FSMO 角色？**

  第 2 章介绍的五个 FSMO 角色在 Active Directory 中承担重要职责。这些角色本身并不提供自动冗余。如果角色持有者不可用，可能需要在另一台域控制器上夺取相应角色。更多信息请参阅本章第 18.6 节。

- **该域控制器是否是全局编录（Global Catalog，GC）服务器？**

  全局编录可以部署在任意域控制器上。如果某个站点只有一台 GC，而该服务器不可用，就可能影响用户登录。只要客户端能够访问其他位置的 GC，通常仍然可以登录；但如果一个没有 GC 的站点与网络其余部分断开连接，用户登录就可能受到影响。

  Windows Server 2003 及更高版本支持按站点启用通用组缓存（Universal Group Caching），以降低这种风险。不过，如果用户使用 `userPrincipalName` 进行身份验证，这项机制可能无法解决相应问题。

- **从容量角度看，该域控制器是否不可或缺？**

  如果现有域控制器已经接近容量上限，其中一台发生故障后，其余服务器可能无法承受额外负载。客户端身份验证可能因此变得缓慢，甚至出现登录失败。

- **是否有其他服务依赖这台特定域控制器？**

  Exchange 会大量使用 Active Directory，尤其是全局编录。Exchange 所依赖的域控制器发生故障时，可能对邮件环境造成较大影响，具体程度取决于 Outlook 和 Exchange 的版本。较新版本（2003 及更高版本）比旧版本更能应对这类中断，但邮件传递和客户端查找仍可能受到影响。Exchange 只是一个例子；部署任何依赖 Active Directory 的服务时，都应考虑其对特定域控制器的依赖关系。

这些问题有助于判断是否必须立即恢复域控制器。如果所有问题的答案都是“否”，那么该域控制器暂时停机，可能不会造成严重影响。

确定需要恢复域控制器后，通常有两种选择：通过复制恢复，或者从备份恢复。

#### 从复制恢复

一种恢复方式是重新安装或修复服务器，然后将其重新提升为 Active Directory 域控制器。当单台域控制器因硬件故障而失效、又没有近期备份，或者不希望通过备份恢复时，可以采用这种方式。

整个过程包括以下步骤：

1. **从 Active Directory 中移除故障域控制器。** 在重新提升新服务器之前，必须清理旧域控制器在目录中留下的对象和元数据。
2. **重建操作系统。** 重新安装操作系统，以及该域控制器上需要运行的其他应用程序。
3. **提升服务器。** 等待移除旧域控制器的操作复制到整个林之后，再将新服务器提升为域控制器。
4. **配置必要角色。** 如果故障服务器原本持有 FSMO 角色，或者承担全局编录、DNS 等角色，需要在新服务器上重新配置相应功能。

> **注意**：一种可行的做法是准备一台已经安装操作系统和所需软件的备用服务器。发生严重故障时，可以直接使用备用服务器，而不必等待故障硬件维修完成。另一种常见做法是在影响最大的主要站点预留额外的域控制器容量，尤其是在运行 Exchange 的站点。与在每个地点都准备备用硬件相比，后一种方式通常更常见。

这种恢复方式的主要缺点是恢复时间。根据目录信息树（Directory Information Tree，DIT）的大小，以及新域控制器与复制伙伴之间的网络带宽，复制整个目录可能需要数小时甚至数天。

使用从媒体安装（Install from Media，IFM）可以显著缩短这一过程。IFM 允许从另一台域控制器的系统状态备份中提取数据库文件，用这些文件快速提升新的域控制器。与通过 WAN 复制整个 DIT 相比，先压缩备份文件，再通过网络传输或其他介质运送到远程站点，可能会快得多。后面会详细介绍 IFM。

##### 手动从 Active Directory 中移除域控制器

从复制恢复时，一个关键步骤是在重新加入新域控制器之前，清理旧域控制器在 Active Directory 中留下的对象。

Windows Server 2008 允许通过 Active Directory 用户和计算机 MMC 管理单元删除故障域控制器。选择代表故障域控制器的计算机对象并将其删除。系统会显示类似图 18-6 的确认对话框，要求确认该域控制器已经永久离线。确认后，系统会自动执行元数据清理。

![Windows Server 2008 removing a failed domain controller](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663538.webp)

图 18-6. Windows Server 2008 移除故障域控制器

在 Windows Server 2003 中，这一过程需要使用 `ntdsutil` 分多个步骤完成。下面以从 `emea.mycorp.com` 域中移除 RTP 站点的 `DC3` 为例。

首先启动 `ntdsutil`，进入元数据清理模式，再进入连接菜单：

~~~
C:\> ntdsutil
ntdsutil: metadata cleanup
metadata cleanup: connections
~~~

接下来连接到域中一台仍然正常运行的域控制器。本例连接到 `DC2`：

~~~
server connections: connect to server dc2
Binding to dc2 ...
Connected to dc2 using credentials of locally logged on user.
server connections: quit
metadata cleanup: select operation target
~~~

然后选择目标域。本例中的目标域是 `emea.mycorp.com`：

~~~
select operation target: list domains
Found 2 domain(s)
0 - DC=mycorp,DC=com
1 - DC=emea,DC=mycorp,DC=com
select operation target: select domain 1
No current site
Domain - DC=emea,DC=mycorp,DC=com
No current server
No current Naming Context
~~~

接下来选择域控制器所在的站点。本例是 RTP：

~~~
select operation target: list sites
Found 4 site(s)
0 - CN=Default-First-Site-Name,CN=Sites,CN=Configuration,DC=mycorp,DC=com
1 - CN=RTP,CN=Sites,CN=Configuration,DC=mycorp,DC=com
2 - CN=SJC,CN=Sites,CN=Configuration,DC=mycorp,DC=com
3 - CN=NYC,CN=Sites,CN=Configuration,DC=mycorp,DC=com
select operation target: select site 1
Site - CN=RTP,CN=Sites,CN=Configuration,DC=mycorp,DC=com
Domain - DC=emea,DC=mycorp,DC=com
No current server
No current Naming Context
~~~

列出该站点中的服务器，并选择要移除的域控制器。本例选择 `DC3`：

~~~
select operation target: list servers in site
Found 3 server(s)
0 - CN=DC1,CN=Servers,CN=RTP,CN=Sites,CN=Configuration,DC=mycorp,DC=com
1 - CN=DC2,CN=Servers,CN=RTP,CN=Sites,CN=Configuration,DC=mycorp,DC=com
2 - CN=DC3,CN=Servers,CN=RTP,CN=Sites,CN=Configuration,DC=mycorp,DC=com
select operation target: select server 2
Site - CN=RTP,CN=Servers,CN=RTP,CN=Sites,CN=Configuration,DC=mycorp,DC=com
Domain - DC=emea,DC=mycorp,DC=com
Server - CN=DC3,CN=Servers,CN=RTP,CN=Sites,CN=Configuration,DC=mycorp,DC=com
   DSA object - CN=NTDS Settings,CN=DC3,CN=Servers,CN=RTP,CN=Sites,
                CN=Configuration,DC=mycorp,DC=com
   Computer object - CN=DC3,OU=Domain Controllers,DC=emea,DC=mycorp,DC=com
No current Naming Context
select operation target: quit
~~~

> **注意**：Windows Server 2003 Service Pack 1 简化了这一过程，但仍需要知道配置容器中该域控制器 `server` 对象的 `distinguishedName`。通常建议遵循前面介绍的完整选择流程，以降低误操作的风险。

最后，删除所选域控制器的元数据：

~~~
metadata cleanup: remove selected server
~~~

如果操作成功，系统会显示域控制器已被删除的确认信息。如果收到“找不到对象”的错误，可能是因为之前已经尝试使用 `dcpromo` 降级该服务器，并且相关对象已经被删除。

如果执行操作的域控制器运行的是 Windows Server 2003 SP1 之前的版本，还需要手动删除 Active Directory 中的少量其他对象。详细步骤请参阅 Microsoft 知识库文章 [216498](http://support.microsoft.com/kb/216498)。

无论使用哪个 Windows 版本，都需要检查配置分区中对应站点下的服务器对象，并在必要时手动删除。

#### 从备份还原

另一种恢复故障域控制器的方式，是使用备份还原该计算机。这种方式称为*非权威还原（Nonauthoritative Restore）*，不需要先从 Active Directory 中删除该域控制器的对象。

从备份还原域控制器后，系统会通过复制获取最新更改，使目录数据重新同步。如果备份文件已经可用，而且恢复时间比较紧迫，这种方式可能更快，因为只需要复制自备份以来发生的更改，而不必重新复制整个目录树。

恢复步骤应以受支持的 Active Directory 感知型备份和还原方式为准：

1. **确认恢复目标和场景。** 对仍有其他健康域控制器的常规单 DC 恢复，通常在原域控制器上使用 AD 感知型备份执行非权威系统状态还原；若原服务器可以通过裸机恢复（Bare Metal Recovery，BMR）恢复，应按备份产品的完整服务器恢复流程还原原服务器。
2. **进入 DSRM 并还原系统状态。** 使用包含系统状态数据的备份，通过 Windows Server Backup、`wbadmin` 或受支持的第三方备份软件执行还原。恢复后应按产品流程退出 DSRM，并允许该 DC 从健康复制伙伴重新获取更新。
3. **验证目录状态。** 检查目录复制、SYSVOL、DNS、事件日志和 FSMO 角色状态；确认恢复过程没有造成 USN 回滚或复制拓扑异常。

> **备用服务器还原的边界**：不能把系统状态备份当作通用的服务器迁移包，也不能通过手动复制 `ntds.dit` 将旧 DC 克隆到任意新硬件。但部分备份产品提供受支持的备用服务器恢复流程。例如，Azure Backup 可以先将系统状态文件恢复到备用服务器，再通过 Windows Server Backup 将其应用到目标服务器；该流程有专门的域控制器恢复步骤和操作系统版本约束，不能与普通的跨硬件恢复混为一谈。若原服务器永久失效、林中仍有健康 DC，通常应清理旧 DC 元数据并在新服务器上重新提升；若整个林已没有可用 DC，则应遵循微软的林恢复流程，评估是否使用产品支持的备用服务器系统状态恢复。参见 [Microsoft：将系统状态还原到 Windows Server](https://learn.microsoft.com/en-us/azure/backup/backup-azure-restore-system-state)、[检测并恢复 USN 回滚](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/detect-and-recover-from-usn-rollback) 和 [Active Directory 林恢复指南](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-guide)。

#### 从媒体安装（Install from Media，IFM）

在大型分布式环境中部署 Active Directory 时，提升新域控制器所需的初始数据库复制可能带来很大负担。如果 DIT 很大，而且站点之间使用速度较慢的 WAN 链路，初始复制可能持续数天甚至数周。整个过程还可能占用大量 WAN 带宽，而这些链路可能已经接近容量上限。

Windows Server 2003 引入了从媒体安装（Install from Media，IFM）功能。它允许使用域中另一台域控制器的备份来提升新域控制器。这样，网络上只需要复制备份创建后发生的更改。备份映像可以通过 SMB 或其他协议传输，也可以使用物理介质带外运送到目标站点。与直接通过 WAN 复制整个 Active Directory 数据库相比，这种方式可能大幅减少网络负载并缩短提升时间。

Windows Server 2003 与 Windows Server 2008 及更高版本使用 IFM 的方式存在明显差异：

- 在 Windows Server 2008 及更高版本中，需要使用 `ntdsutil` 创建 IFM 媒体，然后让提升向导使用该目录。
- 在 Windows Server 2003 中，需要使用 NT Backup 创建系统状态备份，将其还原到备用位置，再让 `dcpromo` 向导使用该目录。

##### 在 Windows Server 2003 上创建和使用 IFM 媒体

在 Windows Server 2003 中，使用 IFM 需要注意三个区别：

- 必须使用 NT Backup 创建系统状态备份。
- 必须通过“将文件还原到：备用位置”选项，将备份还原到目标系统。
- 必须通过运行 `dcpromo /adv`，以高级模式启动提升向导。

![Restoring to an alternate location](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663539.webp)

图 18-7. 还原到备用位置

##### 在 Windows Server 2008 及更高版本上创建和使用 IFM 媒体

在 Windows Server 2008 及更高版本中，创建 IFM 媒体的过程比较直接。系统会要求选择要创建的媒体类型：

- 完整可写域控制器媒体（不包含 SYSVOL）；
- 完整可写域控制器媒体（包含 SYSVOL）；
- 只读域控制器媒体（不包含 SYSVOL）；
- 只读域控制器媒体（包含 SYSVOL）。

完整域控制器媒体与 RODC 媒体的主要区别在于：RODC 媒体不包含密码或其他机密信息。虽然可以选择将 SYSVOL 内容包含在媒体中，但提升向导不会使用这些内容来填充本地 SYSVOL 共享。

下面的示例展示了如何使用 `ntdsutil` 创建完整可写域控制器的 IFM 媒体：

~~~
ntdsutil: activate instance ntds
Active instance set to "ntds".
ifm: create full c:\ifmmedia
Creating snapshot...
Snapshot set {f15b79ab-9b0b-4845-9583-eb6c7a49bee9} generated successfully.
Snapshot {b1681552-114b-44b9-b547-9a1b15104907} mounted as C:\$SNAP_200807012230
_VOLUMEC$\
Snapshot {b1681552-114b-44b9-b547-9a1b15104907} is already mounted.
Initiating DEFRAGMENTATION mode...
     Source Database: C:\$SNAP_200807012230_VOLUMEC$\Windows\NTDS\ntds.dit
     Target Database: c:\ifmmedia\Active Directory\ntds.dit

                  Defragmentation  Status (% complete)

          0    10   20   30   40   50   60   70   80   90  100
          |----|----|----|----|----|----|----|----|----|----|
          ...................................................

Copying registry files...
Copying c:\ifmmedia\registry\SYSTEM
Copying c:\ifmmedia\registry\SECURITY
Snapshot {b1681552-114b-44b9-b547-9a1b15104907} unmounted.
IFM media created successfully in c:\ifmmedia
~~~

> **注意**：Windows Server 2008 R2 及更高版本的 Windows Server Backup 也可以通过“备用位置”选项，从系统状态备份创建 IFM 媒体。

上面的示例创建了不包含 SYSVOL 内容的完整可写域控制器媒体。图 18-8 展示了 `C:\ifmmedia` 目录中的内容。

![Contents of IFM media](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663540.webp)

图 18-8. IFM 媒体的内容

> **注意**：可以使用在 32 位域控制器上创建的 IFM 媒体提升 64 位域控制器，反过来也可以。但不能使用 RODC 媒体提升完整可写域控制器。

创建 IFM 媒体后，可以通过网络或其他方式将其复制到目标域控制器。要使用该媒体，需要以高级模式启动 `dcpromo`。可以在向导第一页选中“使用高级模式安装”，如图 18-9 所示；也可以直接运行 `dcpromo /adv`。

![Starting dcpromo in advanced mode](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663541.webp)

图 18-9. 以高级模式启动 dcpromo

继续向导时，会看到类似图 18-10 的页面，其中提供了使用 IFM 媒体的选项。

![Using Install from Media](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663542.webp)

图 18-10. 使用从媒体安装

向导完成后，系统会使用 IFM 媒体中的数据库文件初始化目标域控制器，再复制自创建备份以来发生的更改。

### 18.3 还原 Active Directory

没有人希望必须还原 Active Directory，但仍然需要为这种情况做好准备。充分的规划和准备，可以减少灾难发生时遇到的意外情况。

Active Directory 还原有几种不同类型，下面分别介绍。

#### 非权威还原（Nonauthoritative Restore）

非权威还原是指使用备份将域控制器恢复到一个已知良好的状态，然后通过复制重新同步目录数据，使其反映备份创建后发生的更改。

前面介绍的从备份恢复故障域控制器，就是非权威还原的一个例子。这里讨论的场景有所不同：目标计算机仍然是域控制器，并且能够正常启动，但管理员希望撤销该服务器上的某些更改。

例如，如果你能够在某些更改复制到其他域控制器之前，及时将目标域控制器从网络中断开，就可以通过非权威还原将其恢复到更改发生之前的状态。只要这些更改尚未复制到其他服务器，就可以使它们失效。

非权威还原只负责恢复 Active Directory 数据，不会将任何对象或属性标记为权威。因此，自备份以来其他域控制器上发生的更改会重新复制到已还原的服务器；而该服务器上尚未复制出去的更改则会丢失。

执行非权威还原时，需要先将域控制器启动到目录服务还原模式（Directory Services Restore Mode，DSRM）。原因是，域控制器正常运行时会以独占方式锁定 Active Directory 数据库 `ntds.dit`，其他进程无法直接修改其内容。若要通过覆盖数据库文件进行还原，就必须让 Active Directory 保持离线。

可以在系统启动期间按 F8，进入 DSRM。随后会看到图 18-11 所示的启动选项。

![Directory Services Restore Mode](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663543.webp)

图 18-11. 目录服务还原模式

出现登录提示后，需要使用 DSRM 管理员账户及其密码登录。该密码是在最初通过 `dcpromo` 将计算机提升为域控制器时设置的。

由于 DSRM 下的 Active Directory 处于离线状态，登录时使用的是保存在本地 SAM 中的管理员账户，而不是域账户。如果不知道 DSRM 密码，可以参阅 Microsoft 知识库文章 [322672](http://support.microsoft.com/kb/322672)，了解重置密码的方法。

##### 使用 NT Backup 进行还原

登录 DSRM 后，启动 NT Backup 或其他备份软件。下面以 NT Backup 为例说明恢复过程。

在向导的初始界面单击“下一步”，然后选择“还原文件和设置”，如图 18-12 所示。

![Backup or restore options](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663544.webp)

图 18-12. 备份或还原选项

接下来选择需要还原的内容。至少应还原系统状态；如果有需要，也可以同时还原系统驱动器和其他驱动器。图 18-13 展示了内容选择界面。

![Restore selection](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663545.webp)

图 18-13. 还原选择

完成选择并继续后，向导会显示还原摘要。单击“高级”并检查高级设置，确保选中了还原交接点（Junction Points），如图 18-14 所示。

![Restore junction points](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663546.webp)

图 18-14. 还原交接点

单击“完成”启动还原。还原结束后，重新启动计算机并进入正常模式。域控制器随后会与复制伙伴同步最新更改。应留出足够时间让复制完成，并检查服务器状态及事件日志，确认其运行正常。

##### 使用 Windows Server Backup 进行还原

也可以使用 Windows Server Backup 从系统状态备份执行还原。

在任务窗格中选择“恢复（Recover）”，启动恢复向导。首先选择包含目标备份的驱动器或网络共享，然后在日历中选择备份日期，并在右侧下拉列表中选择备份时间，如图 18-15 所示。

![Selecting a backup to restore from with Windows Server Backup](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663547.webp)

图 18-15. 选择用于 Windows Server Backup 还原的备份

“执行 Active Directory 文件的权威还原（Perform an authoritative restore of Active Directory files）”选项并不只是对 SYSVOL 执行权威还原。它用于将恢复的 Active Directory 数据作为权威数据发布；只有在确实需要对恢复的 AD DS 数据执行权威还原时才应选择。若目标是让 AD DS 以非权威方式恢复、同时仅对 SYSVOL 执行权威恢复，应使用相应的 SYSVOL 恢复流程，例如在系统状态恢复命令中指定 `-authsysvol`。Microsoft 的系统状态恢复指南明确区分了“全部 AD 数据的权威还原”与“AD DS 非权威还原、SYSVOL 权威还原”这两种场景。图 18-16 展示了系统状态恢复位置的设置。参见 [Microsoft：将系统状态还原到 Windows Server](https://learn.microsoft.com/en-us/azure/backup/backup-azure-restore-system-state)。

在当前 Windows Server 的命令行恢复流程中，`wbadmin start systemstaterecovery` 默认用于执行 AD DS 非权威还原。若还需要让本次恢复的 SYSVOL 成为权威副本，可附加 `-authsysvol`：

~~~cmd
wbadmin get versions -backuptarget:<BackupTarget>
wbadmin start systemstaterecovery -version:<VersionIdentifier> -backuptarget:<BackupTarget> -authsysvol
~~~

将 `<BackupTarget>` 和 `<VersionIdentifier>` 替换为实际备份位置及 `wbadmin get versions` 返回的版本标识。

这里的 `-authsysvol` 只控制 SYSVOL 的权威恢复，不会把整个 AD DS 数据库中的用户、组或 OU 标记为权威。若要恢复特定 AD 对象并使其通过复制重新发布，应在系统状态还原后、重新启动进入正常模式前，使用 `ntdsutil authoritative restore` 标记所需对象或子树。SYSVOL 若使用 DFSR 复制，还必须遵循 DFSR 的权威同步流程；不要把 SYSVOL 权威同步与 AD DS 对象的权威还原混为一谈。参见 [Microsoft：非权威还原 AD DS](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-perform-nonauthoritative-restore)、[DFSR SYSVOL 权威同步](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-authoritative-recovery-sysvol) 和 [恢复已删除的用户账户与组](https://learn.microsoft.com/en-us/troubleshoot/windows-server/identity/retore-deleted-accounts-and-groups-in-ad)。

![System State Recovery location](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663548.webp)

图 18-16. 系统状态恢复位置

完成向导后，重新启动并进入正常模式。域控制器会与复制伙伴同步最新更改。应等待复制完成，并检查服务器和事件日志，确认运行正常。如果需要执行权威还原，则应在重新启动之前继续阅读后面的步骤。

#### 部分权威还原（Partial Authoritative Restore）

在某些情况下，需要恢复 Active Directory 中的特定数据，而不仅仅是让域控制器重新上线。常见场景包括：

- 意外删除了重要对象；
- 意外删除了整个子树（Subtree）；
- 对象或整个目录发生损坏；
- 需要撤销某些对象的添加或修改。

这些情况可以通过部分权威还原处理。如果整个目录都已损坏，则可能需要执行完整权威还原，后面会简要介绍。

> **警告**：不能对架构命名上下文（Schema Naming Context）执行权威还原。如果需要回滚架构更改，必须从头重建整个林，或者使用早于架构修改的一组系统状态备份重建整个林。在大多数环境中，这种方式都很难实际采用。

执行权威还原有两种数据来源：可以从仍然保留所需数据的域控制器中恢复，例如某项更改尚未复制到该域控制器；也可以从备份中恢复。无论使用哪种方式，都需要按照前面非权威还原一节介绍的方法，先启动到 DSRM。原因仍然是：域控制器正常运行时，Active Directory 数据库处于锁定状态，无法直接修改。

进入 DSRM 后，如果需要，可以先按照前面的步骤从备份还原。随后使用 `ntdsutil`，将需要恢复的对象标记为权威。

在 `ntdsutil` 的 `authoritative restore` 菜单中，可以使用以下命令：

~~~
ntdsutil: authoritative restore
authoritative restore: ?
 ?                             - Show this help information
 Create ldif file(s) from %s   - Creates ldif file(s) using specified
                                 authoritatively restored objects list
                                 to recreate back-links of those objects.
 Help                          - Show this help information
 List NC CRs                   - Lists Partitions and cross-refs.  You need
                                 the cross-ref of a Application Directory
                                 Partition to restore it.
 Quit                          - Return to the prior menu
 Restore database              - Authoritatively restore entire database
 Restore database verinc %d    - ... and override version increase
 Restore object %s             - Authoritatively restore an object
 Restore object %s verinc %d   - ... and override version increase
 Restore subtree %s            - Authoritatively restore a subtree
 Restore subtree %s verinc %d   - ... and override version increase
authoritative restore:
~~~

执行部分还原时，可以使用 `restore object %s` 恢复单个对象，或者使用 `restore subtree %s` 恢复整个对象子树。下面的示例将恢复用户对象 *jsmith*：

~~~
authoritative restore: restore object cn=jsmith,ou=sales,dc=mycorp,dc=com
Opening DIT database... Done.
 The current time is 08-10-05 00:15.25.
Most recent database update occured at 08-09-05 21:48.51.
Increasing attribute version numbers by 100000.
 Counting records that need updating...
Records found: 0000000001
Done.
  Found 1 records to update.
 Updating records...
Records remaining: 0000000000
Done.
Successfully updated 1 records.
 The following text file with a list of authoritatively restored
objects has been created in the current working directory:
        ar_20050810-001525_objects.txt
 One or more specified objects have back-links in this domain.
The following LDIF files with link restore operations have
 been created in the current working directory:
        ar_20050810-001525_links_ad.loc.ldf
Authoritative Restore completed successfully.
authoritative restore: quit
~~~

可以看到，`ntdsutil` 会将对象的版本号增加 100,000，以便将其标记为权威数据。

重新启动并进入正常模式后，该域控制器会与复制伙伴比较对象版本。由于恢复对象的版本号高于复制伙伴上的版本，因此该对象会从恢复后的域控制器复制到其他伙伴。与此同时，复制伙伴上已经更新的其他对象也会正常复制到这台域控制器。

> **注意**：如果某种特殊情况需要的版本增量超过默认的 100,000，可以使用 `restore object %s verinc %d` 子命令指定增量值。原文建议根据自备份以来经过的天数计算所需的版本增量。

不同版本的 `ntdsutil` 可能显示不同的输出。Windows Server 2003 SP1 对该工具进行了重要改进，例如会创建 LDF 文件，其中包含同一域中与恢复对象关联的链接属性值。这样可以恢复组成员资格及其他链接属性。

#### 完整权威还原

完整权威还原在概念上与恢复单个对象或子树相同，但它会将整个 Active Directory 数据库（架构除外）中的对象标记为权威。

这项操作风险很高，只应在极端情况下执行。强烈建议先在实验室环境中完整测试，并确保已经记录恢复流程，且执行人员具备实际操作经验。

与其他权威还原一样，必须先启动到 DSRM，并按照前面介绍的方法恢复系统状态。然后使用 `restore database` 子命令执行完整权威还原。下面是一个示例：

~~~
authoritative restore: restore database
Opening DIT database... Done.
  The current time is 08-10-05 00:39.46.
Most recent database update occured at 08-09-05 21:48.51.
Increasing attribute version numbers by 100000.
 Counting records that need updating...
Records found: 0000001725
Done.
  Found 1725 records to update.
 Updating records...
Records remaining: 0000000000
Done.
  Successfully updated 1725 records.
 The following text file with a list of authoritatively
restored objects has been created in the current working directory:
        ar_20050810-003946_objects.txt
 One or more specified objects have back-links in this domain.
The following LDIF files with link restore operations have
 been created in the current working directory:
        ar_20050810-003946_links_ad.loc-Configuration.ldf
        ar_20050810-003946_links_ad.loc.ldf
Authoritative Restore completed successfully.
authoritative restore: quit
~~~

如果必须执行完整权威还原，通常意味着域控制器遭遇了灾难性故障，导致 Active Directory 出现全局性且无法修复的损坏。在这种情况下，较安全的做法可能是为每个域恢复一台域控制器，再重建其余域控制器。

重建其他域控制器时，需要先从 Active Directory 中手动删除原有域控制器对象，再重新提升服务器。以上只是建议方案；采取如此大规模的恢复措施之前，必须充分评估实际情况，并确保已经理解和演练相关流程。

有关 Active Directory 林恢复最佳实践，可参阅 Microsoft 文档：[林恢复指南](http://bit.ly/Yg3M8U)。

### 18.4 使用快照

Windows Server 2008 引入了 Active Directory 数据库快照（Snapshot）功能。快照可以创建某一时间点的 Active Directory 数据库副本。

该功能使用卷影复制服务（Volume Shadow Copy Service，VSS）创建快照。创建完成后，可以使用 `dsamain` 命令行工具挂载快照，再通过 `ldp`、Active Directory 用户和计算机（ADUC）或其他支持 LDAP 的工具访问其中的数据，就像浏览实时 Active Directory 一样。

> **重要：快照不是域控制器备份。** `ntdsutil snapshot` 与 `dsamain` 适合读取和比较历史目录状态，不能代替 Active Directory 感知型系统状态备份，也不应把虚拟机快照回滚当作生产域控制器的常规恢复方法。即使虚拟化平台支持 VM-Generation ID，微软仍建议使用 Windows Server Backup 或其他基于 VSS Writer 的 AD 感知型备份方案。参见 [Microsoft：安全虚拟化 AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/introduction-to-active-directory-domain-services-ad-ds-virtualization-level-100)。

快照可以用于多种场景，例如：

- 在修改权限或其他设置之前保存一个时间点副本，以便需要时进行比较或回滚；
- 导出被错误修改的对象或属性值，再将其重新导入生产目录；
- 比较不同时间点的目录状态，以判断应该从哪个备份恢复；
- 配合第三方工具恢复完整对象。

使用 `ntdsutil` 创建快照的过程比较简单：

~~~
C:\> ntdsutil
ntdsutil: snapshot
snapshot: activate instance ntds
Active instance set to "ntds".
snapshot: create
Creating snapshot...
Snapshot set {e73b71cd-7e2b-40ee-8871-69575f4b1e66} generated successfully.
~~~

创建快照后，可以将其挂载到文件系统中，再通过 LDAP 客户端访问。挂载时可以直接指定前一步生成的 GUID，也可以先列出快照，再按列表中的编号选择。

下面的示例通过列表选择快照：

~~~
snapshot: list all
 1: 2008/06/30:22:44 {e73b71cd-7e2b-40ee-8871-69575f4b1e66}
 2:   C: {c8bc59c0-f20b-4bac-a12a-ab6eab737f0c}

snapshot: mount 1
Snapshot {c8bc59c0-f20b-4bac-a12a-ab6eab737f0c} mounted as
C:\$SNAP_200806302244_VOLUMEC$\
~~~

快照挂载到文件系统后，还需要使用 `dsamain` 将快照中的 Active Directory 数据库挂载为 LDAP 服务。该工具需要指定数据库路径和监听端口。

如果只指定 LDAP 端口，`dsamain` 会自动使用后续三个端口，分别用于 LDAPS、全局编录以及全局编录 SSL 连接。例如，如果 LDAP 端口指定为 10389，那么 10390、10391 和 10392 也会被占用。

本例中的命令如下：

~~~
C:\> dsamain -dbpath C:\$SNAP_200806302244_VOLUMEC$\Windows\NTDS\ntds.dit
-ldapport 10389
~~~

之后，可以使用 LDP 或其他 LDAP 客户端连接到 10389 端口，如图 18-17 所示。

![Connecting to a mounted snapshot](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663549.webp)

图 18-17. 连接到已挂载的快照

也可以使用 Active Directory 用户和计算机连接到已挂载的快照：

1. 启动 ADUC。
2. 右键单击域，选择“更改域控制器”。
3. 选择“此域控制器或 AD LDS 实例”。
4. 单击“在此处键入目录服务器名称[:端口]”。
5. 输入域控制器名称或本地主机名，并指定 LDAP 端口，如图 18-18 所示，然后单击“确定”。

![Connecting to a mounted snapshot with ADUC](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663550.webp)

图 18-18. 使用 ADUC 连接到已挂载的快照

完成快照操作后，应停止 `dsamain` 实例并卸载快照。停止 `dsamain` 的方法是在其命令窗口中按 Ctrl-C。

卸载快照的步骤与挂载类似：

~~~
C:\> ntdsutil
ntdsutil: snapshot
snapshot: list all
 1: 2008/06/30:22:44 {e73b71cd-7e2b-40ee-8871-69575f4b1e66}
 2:   C: {c8bc59c0-f20b-4bac-a12a-ab6eab737f0c} C:\$SNAP_200806302244_VOLUMEC$\

snapshot: unmount 1
Snapshot {c8bc59c0-f20b-4bac-a12a-ab6eab737f0c} unmounted.
~~~

总之，Active Directory 快照可以在域控制器上保存数据库的时间点副本，并通过 LDAP 挂载，使管理员能够在不影响实时目录的情况下访问历史数据。有关该功能的更多信息，可参阅[此处的指南](http://bit.ly/15VP7PR)。


### 18.5. Active Directory 回收站

Active Directory 管理员最常遇到的灾难之一，是意外删除目录对象。有时被误删的不只是单个对象，而是多个对象。虽然这类事故本可以避免，却仍时有发生。长期以来，不少第三方厂商提供商业恢复工具，管理员可以借助这些工具直接恢复目录对象及其属性值，而不必执行传统的系统状态备份（System State Backup）还原。Windows Server 2008 R2 引入了 Active Directory 回收站（Active Directory Recycle Bin），为已删除对象的恢复提供了 Microsoft 自身的解决方案。

在 Active Directory 回收站出现之前，删除对象时，系统也会移除该对象的大部分属性。因此，撤销删除或重新激活墓碑对象（Tombstone Object）时，原对象的许多属性值已经不存在。只有架构（Schema）中明确标记为应在墓碑上保留的属性才会留下。原有属性值即使能够通过相应设置保留，链接属性（Linked Attributes），例如组成员资格（Group Membership），也不能保留在墓碑对象中。

#### 已删除对象的生命周期

从 Active Directory 中删除对象时，目录会发生一系列变化。其中最重要的一点是：为了让删除操作能够复制到整个林，被删除的对象不会立即从数据库中彻底清除，而是会继续保留相当长的一段时间。未启用回收站时，处于这种状态的对象称为*墓碑（Tombstone）*。对象在删除后仍保留于数据库中的期限，称为*墓碑生存时间（Tombstone Lifetime）*。超过这一期限后，各域控制器上的垃圾回收（Garbage Collection）进程会清除相应的数据库记录。图 18-19 展示了未启用回收站时已删除对象的生命周期。




![Deleted object lifecycle (without Active Directory Recycle Bin)](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663551.webp)


图 18-19. 未启用 Active Directory 回收站时已删除对象的生命周期

启用 Active Directory 回收站后，对象被删除时会先进入*已删除对象状态（Deleted Object State）*，而不会立即丢失大部分属性和链接，如图 18-20 所示。在这一阶段，对象的所有属性以及与其他对象的链接都会得到保留。与未启用回收站时类似，对象的 `isDeleted` 属性会被设置为 `TRUE`，对象也会被移动到 Deleted Objects 容器中。

> **注意**：默认情况下，垃圾回收( Garbage Collection )每隔 12 小时在每个域控制器( Domain Controller ,DC)上运行。垃圾回收期间，会检查墓碑( Tombstone )，以确定其删除时间是否超过墓碑生存时间( Tombstone Lifetime )。如果超过，则删除这些记录。

可以通过使用 *ldp* 或 *admod* 之类的工具，在给定域控制器上将 `doGarbageCollection` 操作属性( Operational Attribute )设置为 `1`，从而按需触发垃圾回收运行。例如，可使用以下 *admod* 命令在服务器 *DC01* 上运行垃圾回收：

> **当前行为补充**：正常运行的域控制器会按计划自动执行垃圾回收，通常无需管理员手动触发。手动设置 `doGarbageCollection=1` 只会请求该 DC 立即运行一次垃圾回收，不会绕过 `msDS-deletedObjectLifetime` 或 `tombstoneLifetime` 规定的最短保留期限；执行该操作还需要对该 DC 的 DSA 对象具有相应的 Do-Garbage-Collection 控制访问权。




```
admod -h dc01 -sc gc
```





![Deleted object lifecycle with Active Directory Recycle Bin enabled](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663552.webp)


图 18-20. 启用 Active Directory 回收站( Active Directory Recycle Bin )后的已删除对象生命周期

超过已删除对象生存时间（Deleted Object Lifetime）后，垃圾回收进程会将该对象转换为*已回收对象（Recycled Object）*。在这一过程中，系统会移除未标记为应在墓碑上保留的属性，并将 `isRecycled` 设置为 `TRUE`。这一状态相当于此前所说的墓碑状态。最后，已回收对象生存时间（Recycled Object Lifetime，即此前所说的墓碑生存时间）结束后，垃圾回收进程才会从数据库中物理删除这条记录。



> **注意**：与墓碑不同，已回收对象无法重新激活。若要在对象进入已回收状态后恢复该对象，必须从备份对对象执行权威还原，而该备份是在对象仍处于已删除状态时创建的。



#### 启用回收站

Active Directory 回收站要求域功能级别（Domain Functional Level，DFL）和林功能级别（Forest Functional Level，FFL）均至少达到 Windows Server 2008 R2（级别 4）。满足这两个条件后，才可以启用回收站这一可选功能（Optional Feature）。使用 PowerShell 是启用该功能最简单的方式。



> **警告**：启用 Active Directory 回收站是一项不可逆的操作，之后不能再将其禁用。因此，应先在测试环境中评估启用回收站的影响，包括对所有与 Active Directory 集成的工具的影响。例如，使用 LDAP DirSync 将目录变更同步到本地数据库的工具，就可能受到这一变更的影响。

Microsoft Identity Lifecycle Manager (ILM) 和某些版本的 Office365 DirSync 是受回收站影响的两个应用程序示例。

在已安装适用于 Windows PowerShell 的 Active Directory 模块的计算机上，运行以下两个命令：




```
Enable-ADOptionalFeature -Identity 'CN=Recycle Bin Feature,
CN=Optional Features,CN=Directory Service,CN=Windows NT,
CN=Services,CN=Configuration,'<Forest Root DN>'
-Scope ForestOrConfigurationSet
-Target '<Forest DNS Name>' `'CN=Recycle Bin Feature, ` CN=Optional Features, `
CN=Directory Service,CN=Windows NT,CN=Services,CN=Configuration,
<Forest Root DN>' -Scope ForestOrConfigurationSet -Target '<Forest DNS Name>'
```





```
WARNING: Enabling 'Recycle Bin Feature' on 'CN=Partitions,CN=Configuration,
<Forest Root DN>' is anirreversible action! You will not be able to disable
'Recycle Bin Feature' on 'CN=Partitions,CN=Configuration,<Forest Root DN>'
if you proceed.
```


如果要为 *contoso.com* 林启用回收站，请将示例中的 *<Forest Root DN>* 替换为 `DC=contoso,DC=com`，并将 *<Forest DNS Name>* 替换为 `contoso.com`。

> **注意**：您也可以使用 Windows Server 2012 版本的活动目录管理中心( Active Directory Administrative Center )启用活动目录回收站( Active Directory Recycle Bin )。只需右键单击林根域，然后单击"启用回收站"。

启用回收站后，由于会为林中的每个对象更新 `isRecycled` 属性，因此环境中可能会出现一些额外的复制流量。此外，之前处于墓碑状态的对象将进入回收状态，不再支持复活。最后，启用回收站后，基础结构主机 FSMO 角色不再需要执行任何工作，因此其位置不再重要。有关 FSMO 角色的详细信息，请参阅第 2 章。

#### 恢复已删除对象

从回收站恢复对象，也称为撤销对象删除。这项操作在某些情况下并不简单。例如，某个组织单位（Organizational Unit，OU）被误删时，可能需要恢复整棵对象树。此时必须按照正确的层次顺序恢复对象：先恢复父对象，才能恢复其下的子对象。

Microsoft 提供了多种工具来简化这一过程。在 Windows 8 远程服务器管理工具（Remote Server Administration Tools，RSAT）中，可以使用 Active Directory 管理中心（Active Directory Administrative Center，ADAC）恢复对象。如果使用的是 Windows Server 2008 R2 版本的 RSAT，或者需要更细致地控制恢复过程，则可以使用 PowerShell。

##### 使用 ADAC

使用 ADAC 恢复单个对象比较简单。启用回收站后，可以在 ADAC 的域根节点下看到“已删除对象”容器。找到需要恢复的对象并右键单击，选择“还原”，即可将对象恢复到原来的位置；如果需要将对象恢复到另一个 OU，则选择“还原到”。不过，ADAC 不支持直接恢复整棵对象树。要恢复完整的 OU 层次结构，需要使用 PowerShell，以及下一节介绍的对象树恢复脚本。

##### 使用 PowerShell

使用 PowerShell 从回收站恢复对象时,你最需要熟悉的 cmdlet 是 *Restore-ADObject*。要恢复一个或多个对象,首先需要识别它们并将其提供给 *Restore-ADObject* cmdlet。你可以提供要恢复的特定对象的 DN(或 GUID),也可以将 *Get-ADObject* cmdlet 的结果通过管道传递给 *Restore-ADObject*。

熟悉这些选项最简单的方法是通过几个示例。在第一个示例中,我们将恢复用户 *gwashington* 的帐户。我们能够根据先前的相对可分辨名称( Relative Distinguished Name ,RDN)定位该用户。对于用户(或计算机)而言,RDN 是对象 DN 中的 `CN=` 部分。对于组织单位( Organizational Unit ,OU)而言,RDN 是对象 DN 中的 `OU=` 部分。我们按如下方式恢复该用户对象:




```
Get-ADObject -IncludeDeletedObjects -LdapFilter `
"(&(objectClass=user)(msDS-lastKnownRDN=gwashington))" | Restore-ADObject
```


再考虑另一个示例:你不小心删除了一个包含多个对象的 OU。在这种情况下,你需要先恢复该 OU,然后再恢复其中的对象。在本示例中,我们将恢复一个名为 Presidents 的 OU,如图 18-21所示,然后恢复该 OU 中的所有对象。




![Hierarchy for object recovery](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663553.webp)


图 18-21. 对象恢复的层次结构

为了恢复已删除的 Presidents OU 及其中的所有对象,我们使用以下 PowerShell 命令(每条命令一行):




```
Get-ADObject -IncludeDeletedObjects -LdapFilter ` "(&(objectClass=organizationalUnit)
(msDS-lastKnownRDN=Presidents))" `
| Restore-ADObject

Get-ADObject -IncludeDeletedObjects -LdapFilter `
"(&(objectClass=user)(lastKnownParent=OU=Presidents,
OU=People,DC=contoso,DC=com))"
| Restore-ADObject
```


如果你在恢复对象的父对象之前尝试恢复该对象,将会收到类似如下的错误:




```
Restore-ADObject : The operation could not be performed because the object's
parent is either uninstantiated or deleted
```


幸运的是,*Restore-ADObject* cmdlet 提供了许多参数,如表 18-2所示,使你能够修改该 cmdlet 的默认行为。



表 18-2. Restore-ADObject 参数

| *Parameter*  | Description                                                  |
| ------------ | ------------------------------------------------------------ |
| *Identity*   | 指定要还原的对象。你可以提供已删除对象(位于“已删除对象”容器中)的 DN,也可以提供该对象的 GUID。 |
| *NewName*    | 指定对象还原后要使用的新 RDN。如果未提供此值,则改用 `msDS-lastKnownRDN` 值。例如,当有人手动重新创建了同名 OU 之后,你又要恢复已删除的该 OU 时,会发现此参数很有用。 |
| *TargetPath* | 指定将对象还原到目录中的哪个位置。如果对象的父级已不存在,或者你希望将对象还原到新位置,则应在此处提供该位置的 DN。如果未提供值,则改用已还原对象的 `lastKnownParent` 值。 |

与可能发生的误删除场景相比,我们目前看到的示例都微不足道——在那些场景中,复杂层次的 OU 和对象可能已被删除。此类层次结构必须自上而下进行还原。手动执行这一操作,即便再顺利也会既复杂又耗时。所幸,Microsoft 提供了一个脚本 *Restore-ADTree.ps1*,可用于恢复某一层次结构中的多个对象。此脚本可从[此链接](http://bit.ly/16iiqy7)获取。

例如,如果 图 18-21 中所示的 People OU 被意外删除,你可以使用 *Restore-ADTree.ps1* 按如下方式恢复该层次结构:




```
Restore-ADTree.ps1 -lastKnownRDN "People" -lastKnownParent "dc=contoso,dc=com"
```

> **注意**：如果运行脚本时收到类似以下错误,则需要修改 PowerShell 执行策略( Execution Policy )。




```
File C:\Restore-ADTree.ps1 cannot be loaded because the execution of 
scripts is disabled on this system. Please see 
"get-help about_signing" for more details.
```


要将执行策略设置为 `RemoteSigned`,请运行以下命令:




```
Set-ExecutionPolicy -ExecutionPolicy:RemoteSigned
```


有关执行策略的详细信息,请参阅[此网站](http://bit.ly/10af0dc)。

### 18.6. FSMO 恢复

第 2 章已经介绍了灵活单主机操作（Flexible Single Master Operations，FSMO）角色。与 Active Directory 的一般多主机复制机制不同，每个 FSMO 角色在其所属的林或域范围内，都只由一台域控制器持有。虽然 Active Directory 本身具有较高的冗余性，但 FSMO 角色并不会自动由另一台域控制器接管。因此，管理员需要事先制定 FSMO 角色的故障恢复计划。

理想情况下，域控制器在即将关闭时，应能自动将自己持有的 FSMO 角色转移给其他域控制器，但 Active Directory 并不会自动完成这一过程。当需要转移角色时，管理员必须手动操作。在相应的 Active Directory 管理单元中打开 FSMO 属性页，选择新的角色持有者，再执行角色转移。下面列出了五种 FSMO 角色及其对应的管理单元：

- 架构主控( Schema Master )：Active Directory 架构
- 域命名主控( Domain Naming Master )：Active Directory 域和信任关系
- RID 主控( RID Master )：Active Directory 用户和计算机
- PDC 仿真器( PDC Emulator )：Active Directory 用户和计算机
- 基础结构主控( Infrastructure Master )：Active Directory 用户和计算机

> **注意**：你可以使用命令行工具 *netdom* 通过单条命令查询给定域的所有 FSMO：




```
netdom query fsmo /domain:domainname
```


当某个 FSMO 角色所有者永久失效且无法恢复联机时，便无法再执行正常转移，而必须将角色强行夺取（Seize）到健康的域控制器。Windows Server 2008 及更高版本的元数据清理流程会尝试转移或夺取失效域控制器持有的 FSMO 角色；在图形界面中，管理员需要确认将角色移动到系统显示的目标域控制器。该流程并不意味着所有角色在任何情况下都会自动成功转移，因此操作后仍须逐一检查角色持有者。若要将角色明确夺取到指定的域控制器，可以使用 `ntdsutil`，也可以使用 Active Directory PowerShell 模块的 `Move-ADDirectoryServerOperationMasterRole -Force`。一旦角色已被夺取，旧角色持有者不得再以原来的 DC 身份直接重新加入生产网络；如果计划重新使用该计算机，微软建议格式化并重建系统，再将其提升为新的域控制器，以免旧角色状态与新持有者冲突。下面继续介绍用于夺取角色的 *ntdsutil* 命令。请注意，由于输出宽度所限，部分文本会换行显示到下一行。

首先进入 *ntdsutil* 交互模式，并查看 *roles* 命令的选项：




```
C:\> ntdsutil
ntdsutil: roles
fsmo maintenance: ?
 ?                             - Show this help information
 Connections                   - Connect to a specific domain controller
 Help                          - Show this help information
 Quit                          - Return to the prior menu
 Seize domain naming master    - Overwrite domain role on connected server
 Seize infrastructure master   - Overwrite infrastructure role on connected 
                                 server
 Seize PDC                     - Overwrite PDC role on connected server
 Seize RID master              - Overwrite RID role on connected server
 Seize schema master           - Overwrite schema role on connected server
 Select operation target       - Select sites, servers, domains, roles and
                                 naming contexts
 Transfer domain naming master - Make connected server the domain naming master
 Transfer infrastructure master - Make connected server the infrastructure master
 Transfer PDC                  - Make connected server the PDC
 Transfer RID master           - Make connected server the RID master
 Transfer schema master        - Make connected server the schema master
```


现在必须连接到我们希望夺取角色的目标域控制器。在本例中，我们将连接到 *DC1*：




```
fsmo maintenance: connections
server connections: connect to server dc1
Binding to dc1 ...
Connected to dc1 using credentials of locally logged on user.
server connections: quit
```


此时，我们可以将任何可用的 FSMO 角色转移或夺取到 *DC1* 域控制器。在下一个示例中，我们将尝试夺取架构主机( Schema Master )角色。当前架构主机为 *DC2*。如果我们尝试执行夺取，而 *DC2* 仍正常运行，实际上会以平稳方式将该角色转移到 *DC1*。如果 *DC2* 未运行，则会执行强行夺取，如下方输出所示（请注意，某些行可能因长度过长而换行）：




```
fsmo maintenance: seize schema master
Attempting safe transfer of schema FSMO before seizure.
ldap_modify_sW error 0x34(52 (Unavailable).
Ldap extended error message is 000020AF: SvcErr: DSID-03210300, problem 5002
(UNAVAILABLE), data 1753
 Win32 error returned is 0x20af(The requested FSMO operation failed. The current
FSMO holder could not be contacted.)

Depending on the error code this may indicate a connection,
ldap, or role transfer error.
Transfer of schema FSMO failed, proceeding with seizure ...
Server "dc1" knows about 5 roles
Schema - CN=NTDS Settings,
CN=DC1,CN=Servers,CN=RTP,CN=Sites,
CN=Configuration,
DC=mycorp,DC=com
Domain - CN=NTDS Settings,CN=DC1,CN=Servers,CN=RTP,CN=Configuration, 
DC=mycorp,DC=com
PDC - CN=NTDS Settings,CN=DC1,CN=Servers,CN=RTP,CN=Sites,CN=Configuration,
DC=mycorp,DC=com
RID - CN=NTDS Settings,CN=DC1,CN=Servers,CN=RTP,CN=Sites,CN=Configuration,
DC=mycorp,DC=com
Infrastructure - CN=NTDS Settings,CN=DC1,CN=Servers,CN=RTP,CN=Sites,
CN=Configuration,DC=mycorp,DC=com
```


请注意，系统会首先尝试连接当前角色所有者；如果无法连接，*ntdsutil* 便会执行强行夺取。

这个奇特的 *ntdsutil* 命令有一项不错的功能：既可像刚才所示那样以交互模式运行，也可以从单条命令行运行。若要用单条命令行完成同样的夺取操作，可以使用：




```
C:\> ntdsutil roles conn "connect to server dc1" q "seize schema master" q q
```


根据你的需求，你可以编写一个批处理脚本( Batch Script )，提示输入要夺取的角色以及要转移或夺取该角色的目标域控制器。当进入关键时刻、需要快速夺取角色，而又不想翻阅本书查找所有命令时，这会大有帮助。

### 18.7. 可重启的目录服务

从 Windows Server 2008 开始，管理员可以像管理普通 Windows 服务一样启动和停止 Active Directory 域服务（Active Directory Domain Services，AD DS）。这样一来，大多数需要目录离线的操作都可以在不重新启动域控制器的情况下完成。AD DS 停止期间，该域控制器不会处理登录请求；如果它还承载了 Active Directory 集成的 DNS 区域，对这些区域的查询也将受到影响。本章介绍的离线维护任务大多可以在服务停止后执行，但从备份还原仍然需要进入目录服务还原模式（Directory Services Restore Mode，DSRM）。

一旦您停止了 Active Directory 服务，如果另一个域控制器可用于处理请求，您可以使用域凭据登录到该域控制器。如果没有其他域控制器可用于处理请求，您将无法登录。如果您希望可以选择使用目录服务还原模式密码，则必须修改注册表。此配置更改在接下来的侧边栏“修改 DSRM 登录行为”中概述。

修改 DSRM 登录行为

默认情况下，您必须使用域帐户登录到已停止 Active Directory 服务的域控制器。

要更改此行为，您需要在 `HKLM\System\CurrentControlSet\Control\Lsa` 下创建或修改 `REG_DWORD DSRMAdminLogonBehavior` 注册表值。

此注册表值有三个可能的值：

表 18-3.

| 值   | 描述                                                         |
| ---- | ------------------------------------------------------------ |
| 0    | 您只能使用域帐户登录到域控制器，这要求另一个域控制器可用于处理请求。这是默认设置。 |
| 1    | 仅当 Active Directory 服务停止时，您可以使用域帐户或目录服务还原模式帐户登录到域控制器。 |
| 2    | 无论 Active Directory 服务是停止还是启动，您都可以使用目录服务还原模式帐户登录到域控制器。 |

如果您域中只有一个域控制器，或者预计会出现无法联系另一个域控制器的情况，则必须将此注册表值设置为 `1`，否则您将无法以 DS 还原模式登录到域控制器。通常，我们建议所有部署都使用值 `1`。

> **注意**：如果你尝试登录到一台目录服务( Directory Service )已停止的 Windows Server 2008 域控制器( Domain Controller ,DC)，并且在使用目录服务还原模式( Directory Services Restore Mode ,DSRM)凭据时登录失败，请确保你并未尝试登录到域。如果需要显式指定本地管理员账户，请在登录屏幕上单击“切换用户”，并指定用户名 *.\administrator*。

若要停止 Active Directory 服务，请转到“开始”→“运行”→**`services.msc`**，以打开“服务”MMC 管理单元，右键单击“Active Directory 域服务( Active Directory Domain Services ,AD DS)”，然后选择“停止”。系统将提示你同时停止依赖服务，如图 18-22所示。也可以在命令提示符下运行 *net stop ntds* 来停止 Active Directory。

![Stopping dependent services](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663554.webp)

图 18-22. 停止依赖服务

重新启动 AD DS 服务后，需要手动启动每个依赖服务。

### 18.8. DIT 维护

使用 `ntdsutil` 可以检查 Active Directory 数据库的完整性及语义一致性，并回收数据库中的空闲空间，从而减小目录信息树（Directory Information Tree，DIT）文件的大小。此外，除了林中管理员账户的密码，还应当妥善管理目录服务还原模式（DSRM）的管理员密码。例如，当有人员离开管理团队、不应再掌握该密码时，就需要考虑及时更改密码。

遗憾的是，在 Windows Server 2003 及更早版本的域控制器( Domain Controller ,DC)上完成所有这些任务（更改 DSRM 管理员密码除外）时，必须将域控制器启动到 DSRM。这意味着必须为计算机安排停机时间。此外，要使用 DSRM，需要控制台访问权限，可以是通过物理方式在计算机旁，也可以通过带外访问，例如使用 HP Integrated Lights-Out (iLO) 连接。

如果无法访问计算机的物理控制台，在修改 DC 的启动配置后，也可以通过远程桌面( Remote Desktop )连接。如果需要将 Windows Server 2008 或更高版本的域控制器配置为自动启动到 DSRM，则需要使用 *bcdedit* 命令行实用工具重新配置域控制器的启动设置。这是一个三步过程。首先，发出以下命令：

bcdedit /copy {current} /d “DC-DS Restore Mode”

该工具将输出类似下面的 GUID 响应：

```
The entry was successfully copied to {49fa7976-5065-11dd-ae21-000c291a8e6c}
```

bcdedit /set *`{49fa7976-5065-11dd-ae21-000c291a8e6c}`* safeboot dsrepair

bcdedit /default *`{49fa7976-5065-11dd-ae21-000c291a8e6c}`*

重新启动域控制器时，它将启动到 DSRM。然后，需要将域控制器的默认启动选项改回原始设置。这是一个两步过程。首先，发出以下命令：

**`bcdedit /enum`**

这将输出所有启动管理器选项的列表。找到正常 Windows 实例的 GUID，然后发出以下命令：

**`bcdedit /default`** *`<guid of normal Windows instance>`*

#### 检查 DIT 的完整性

可以通过多种检查评估 DIT 文件的健康状况。首先是数据库完整性检查（Integrity Check），它检查 ESE 数据库的底层结构，包括数据库头部、表结构及其一致性，以发现文件损坏。由于检查过程需要读取整个数据库文件，所需时间取决于 DIT 文件的大小、磁盘性能及服务器硬件配置。《Active Directory Cookbook》记录的早期 Windows 2000 环境估计值为每小时约 2 GB；这一数字仅具有历史参考意义，不能作为现代服务器上的固定性能指标。

完整性检查和语义数据库分析（Semantic Database Analysis）是两个不同层次的检查。前者关注 ESE 数据库文件结构和索引的一致性；后者按照 Active Directory 的目录语义检查数据库记录，并可生成包含记录数量（包括已删除记录和 phantom records）的报告。底层数据库结构完好，并不代表目录内容在语义层面一定正确，因此两项检查不能互相替代。执行检查前，应使 AD DS 数据库处于脱机状态；在支持可重启目录服务的 Windows Server 版本中，可以停止 AD DS 服务，而不必仅为了检查而重新启动整个服务器。参见 [Microsoft：语义数据库分析](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/complete-semantic-database-analysis-ad-db)。

#### 回收空间

如果域控制器的磁盘空间即将耗尽，或者自服务器提升为域控制器以来，目录中已经删除了大量对象，就可能需要对 DIT 文件执行脱机碎片整理（Offline Defragmentation）。在目录服务事件日志中，管理员可能见过与联机碎片整理（Online Defragmentation）有关的事件：事件 700 表示联机碎片整理即将开始，事件 701 表示整理已经完成。默认情况下，联机碎片整理每天运行两次，用于整理和合并 DIT 文件内部的空闲空间，但不会缩小 DIT 文件在磁盘上所占用的空间。要将这些空间归还给文件系统，需要执行脱机碎片整理。有关如何查看 DIT 文件中可用空间的说明，请参阅后面的“配置可用数据库空间的日志记录”部分。

> **注意**：如果将 Windows 2000 域控制器就地升级到 Windows Server 2003，*ntds.dit* 中可能会产生大量可用空间。这是因为 Windows Server 2003 的一项改进：在整个数据库中只存储一次唯一的安全描述符，而不是每次使用时都存储。部分 Active Directory 管理员在此升级后，发现其 Active Directory 数据库文件的大小缩减了多达 40%。如果希望回收磁盘上的这部分空间，需要对 *ntds.dit* 文件执行脱机碎片整理。

脱机碎片整理要求 AD DS 数据库处于脱机状态，但不一定必须重启到目录服务还原模式。在支持可重启目录服务的 Windows Server 版本中，可以先停止 AD DS 服务；也可以按维护流程启动到 DSRM。随后使用 *ntdsutil* 的 `files` 和 `compact to` 命令压缩 *ntds.dit*。该操作会在指定目录创建新的数据库文件；确认压缩成功后，按照工具输出的步骤删除旧日志文件，并将新数据库文件复制到原数据库路径。保留足够的临时磁盘空间，并在操作前后分别进行可验证的系统状态备份。参见 [Microsoft：脱机碎片整理 Active Directory 数据库](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/ad-database-offline-defragmentation)。

配置可用数据库空间的日志记录

如果想知道 *ntds.dit* 中还有多少可用空间，可以设置一个注册表值，让 Active Directory 在联机碎片整理完成后记录一个附加事件——事件 1646。

图 18-23 展示了 Windows Server 2008 域控制器上的此事件。在此场景中，Active Directory 数据库大小为 12 MB，数据库文件中有 1 MB 可用空间。可以利用此信息帮助判断对数据库执行脱机碎片整理是否有任何好处。

要启用此日志记录，请将 `HKLM\System\CurrentControlSet\Services\NTDS\Diagnostics` 下的 `REG_DWORD` 值 `6 Garbage Collection` 设置为 `1`。此更改无需重启即可生效。

![Available space in the database](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663555.webp)

图 18-23。数据库中的可用空间

下面展示了如何使用 *ntdsutil* 执行脱机碎片整理。进入 `files` 菜单后，需要发出 *compact to* *<directorypath>* 命令。*<directorypath>* 应为将在其中创建新的压缩后 *ntds.dit* 文件的目录。如果该目录不存在，将自动创建。执行碎片整理的方式如下：

```
ntdsutil: files
file maintenance: compact to c:\windows\ntds\compact
Opening database [Current].
Creating dir: c:\windows\ntds\compact
Executing Command: C:\WINDOWS\system32\esentutl.exe /d"C:\WINDOWS\NTDS\ntds.dit"
 /t"c:\windows\ntds\compact\ntds.dit" /p /o
Initiating DEFRAGMENTATION mode...
            Database: C:\WINDOWS\NTDS\ntds.dit
      Temp. Database: c:\windows\ntds\compact\ntds.dit
                  Defragmentation Status (% complete)
          0    10   20   30   40   50   60   70   80   90  100
          |----|----|----|----|----|----|----|----|----|----|
          ...................................................
Note:
  It is recommended that you immediately perform a full backup
  of this database. If you restore a backup made before the
  defragmentation, the database will be rolled back to the state
  it was in at the time of that backup.
Operation completed successfully in 20.961 seconds.
Spawned Process Exit code 0x0(0)
If compaction was successful you need to:
   copy "c:\windows\ntds\compact\ntds.dit" "C:\WINDOWS\NTDS\ntds.dit"
and delete the old log files:
   del C:\WINDOWS\NTDS\*.log
file maintenance: quit
```

完成压缩后，就可以决定是否要用其覆盖当前的 *ntds.dit* 文件。

对域控制器( Domain Controller ,DC)执行脱机碎片整理只影响该 DC。若要在其他域控制器上回收空间,则需要对所有其他服务器执行相同的操作。

执行脱机碎片整理后,应确保尽快进行备份。如果由于某种原因必须执行还原,而自执行脱机碎片整理后尚未进行备份,则域控制器上的 *ntds.dit* 文件将直接恢复到碎片整理前的大小。

#### 更改目录服务还原模式管理员密码

定期更改域管理员账户的密码是一种良好做法。这样做可以避免密码扩散到超出必要范围的人员手中，也能防止那些已不在相应 AD 组中的前任管理员尝试执行其本不应执行的任务。

不过，需要关注的不仅仅是域管理员账户。目录服务还原模式( Directory Services Restore Mode ,DSRM )管理员账户同样重要，因为利用它可以执行极具破坏性的操作，例如直接修改 Active Directory 数据库的内容。因此，您也应定期轮换 DSRM 管理员密码。

在域控制器( Domain Controller ,DC )联机状态下，您可以使用 *ntdsutil* 命令更改 DSRM 密码。在 `set dsrm password` 菜单中可使用 *reset password on server %s* 子命令，其中 *%s* 是要作为目标的服务器名称。若要在本地计算机上更改密码，请将 *%s* 留空。在以下示例中，我们为 *DC1* 域控制器设置密码：




```
ntdsutil: set dsrm password
Reset DSRM Administrator Password: reset password on server dc1
Please type password for DS Restore Mode Administrator Account: **********
Please confirm new password: **********
Password has been set successfully.
Reset DSRM Administrator Password: quit
```




> **警告**：如果目标计算机当前处于 DSRM 模式，则无法使用 *ntdsutil* 设置 DSRM 管理员密码。

Windows Server 2008 R2 引入的一项功能允许您使用 *ntdsutil* 将域账户的密码复制到域控制器上的 DSRM 密码。这样一来，在整个域中维护 DSRM 密码就轻松许多，因为您可以在每台 DC 上安排一项任务，定期复制该域账户的密码。



> **注意**：此功能也以修补程序的形式提供给了 Windows Server 2008 域控制器。您可以从 MS 知识库文章 [961320](http://support.microsoft.com/kb/961320) 获取此修补程序。

要使用此功能，请先在 AD 中创建一个已禁用用户账户，用于保存 DSRM 密码。接着运行以下 *ntdsutil* 命令。请务必替换为您所使用账户的用户名：




```
ntdsutil: set dsrm password
Reset DSRM Administrator Password: sync from domain account dsrm-sync-user
Password has been synchronized successfully.
Reset DSRM Administrator Password: quit
```

> **注意**：如果你的林中有多个域，则需要在每个域中创建并维护一个用户账户，用于同步 DSRM 密码。

定期轮换 DSRM 密码最简单的方法之一是使用组策略首选项( Group Policy Preferences )安排计划任务。为此，首先创建一个名为 DSRM Password Sync Policy 的组策略，并将其链接到域控制器组织单位( Domain Controllers OU )。编辑该组策略，导航到*计算机配置\\首选项\\计划任务*。创建一个新的计划任务，如图 18-24所示。使用以下输入填充任务属性：

- 名称：*DSRM Password Sync*
- 运行：*%windir%\\System32\\ntdsutil.exe*
- 参数：*“set dsrm password” “sync from domain account* *dsrm-sync-user” q q*
- 备注：*Synchronizes the DSRM Password with the* *dsrm-sync-user* *domain account.*




![Creating the scheduled task](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663556.webp)


图 18-24. 创建计划任务

在“计划”选项卡上将任务设置为定期运行（例如，每天上午 9 点运行一次）。创建策略并等待其生效后，通过检查域控制器的任务计划程序来验证任务是否已成功创建，如图 18-25所示。等待计划时间过后，将域控制器重启进入目录服务还原模式( Directory Services Restore Mode )，以确保密码确实已按预期同步。




![DSRM Password Sync scheduled task](./image/18.%20Backup,%20Recovery,%20and%20Maintenance/httpatomoreillycomsourceoreillyimages1663557.webp)


图 18-25. DSRM 密码同步计划任务

### 18.9. 本章小结

本章介绍了制定 Active Directory 灾难恢复计划时需要考虑的各项因素，包括 Active Directory 的备份方式、墓碑生存时间（Tombstone Lifetime）以及密码更改周期。随后，我们讨论了多种目录恢复方案，包括通过复制恢复、权威还原、非权威还原，以及利用 Active Directory 回收站恢复已删除对象。本章还介绍了 FSMO 角色的转移与夺取，最后讨论了针对 DIT 文件的相关维护任务。

---

## 第 19 章 升级 Active Directory

与其他服务和应用程序一样，Active Directory 也会随着 Windows 的版本更新和组织信息技术环境的变化而不断演进。因此，管理员需要提前为目录服务的升级做好准备。由于 Active Directory 是许多核心 IT 服务赖以运行的基础，升级这套系统往往会让管理员格外谨慎。

不过，只要事先做好规划和必要的调查工作，就可以顺利升级组织的 Active Directory 环境，在使用新功能的同时，确保目录服务继续运行于受支持的平台上。

本章将介绍不同版本的 Active Directory 所引入的新功能、制定升级计划时需要完成的准备工作，以及如何启动升级流程。最后还会讨论一些已知问题，供组织制定 Active Directory 升级方案时参考。

### 19.1. Active Directory 版本

在讨论升级流程之前，需要先了解 Active Directory 各版本引入的功能和改进。截至本书编写时，Active Directory 已发展了十多年，历次版本更新都带来了新的功能和改进，为使用 Active Directory 的组织提供了更多选择。

阅读本节时，可以结合组织的实际需求，评估后续 Windows 版本提供的新功能，并据此分析升级的业务价值（Business Case）。另一方面，在了解新版本的功能之后，也可能发现这些变化并不能为组织带来足够的收益，不值得投入相应的成本和人力。在这种情况下，可以等到下一个 Windows 版本发布时再进行评估。

如果决定等待下一个版本，还需要考虑当前 Windows 版本的 Microsoft 产品支持生命周期（Product Support Lifecycle），以及下一版本发布时，当前版本将处于生命周期的哪个阶段。产品支持生命周期规定了 Microsoft 在多长时间内为产品提供技术支持、发布安全补丁，以及修复软件缺陷并提供修补程序（Hotfix）。如果正在使用的 Windows 版本已经结束支持，或者将在下一个版本发布之前结束支持，那么即使没有使用新功能的需求，也应为维持产品支持而制定升级计划。

你可以在 http://support.microsoft.com/lifecycle/ 在线查找 Microsoft 的支持生命周期策略。

下面各节将版本变更分为两类：新增功能和现有功能的行为差异。评估本次升级时，建议将所有相关的新增功能划分为以下类别：

- 我会立即使用该功能。
- 我最终会使用该功能。
- 我永远不会使用该功能，或者该功能并不重要。

> **注意**：这里所说的“功能”是指新增的功能，而不是仅仅改变早期 Windows 版本中 Active Directory 的工作方式。换言之，这些新功能通常需要管理员主动采用或部署。

评估每个功能将有助于确定你可以从升级中获得多少好处。与新功能一样，建议你仔细查看每个差异，并将其归入以下类别：

- 对我的环境有较大程度的积极影响。
- 对我的环境有较小程度的积极影响。
- 对我的环境有负面影响。

绝大多数行为差异实际上是对原有功能的改进，通常会带来积极影响。不过，一些变更（例如安全机制方面的调整）也可能在升级初期增加管理员的工作量。

#### Windows Server 2003

Windows Server 2003 是自 Windows 2000 首次发布以来对活动目录( Active Directory ,AD)的第一次升级。Active Directory 在 Windows 2000 中是一款极其可靠的产品，但 Windows Server 2003 带来了新功能、更佳的性能和增强的安全性。但愿此时您阅读本节是为了了解背景，而不是规划从 Windows 2000 升级！

##### 新功能

- **应用程序分区( Application Partitions )**

  可以创建可复制到林中任意域控制器( Domain Controller ,DC)的分区（命名上下文( Naming Context )）。有关应用程序分区的详细信息，请参阅 第 4 章。

- **并发 LDAP 绑定( Concurrent LDAP Binds )**

  并发 LDAP 绑定，也称为*快速绑定( Fast Binds )*，不会生成 Kerberos 票据和安全令牌( Security Token )，因此比简单 LDAP 绑定( Simple LDAP Binds )快得多。

- **跨林信任( Cross-Forest Trust )**

  这是一种传递信任( Transitive Trust )，允许两个不同林中的所有域通过两个林根域( Forest Root Domain )之间定义的单个信任相互信任。这需要 Windows Server 2003 林功能级别( Forest Functional Level )。

- **域控制器重命名( Domain Controller Rename )**

  域控制器的重命名过程只需一次重新启动。以前，如果不先降级域控制器，然后重命名并重新提升它，则无法重命名域控制器。

- **域重命名( Domain Rename )**

  现在可以对域进行重命名，但会对用户群产生重大影响（例如，所有成员计算机( Member Computer )必须重新启动两次）。有关详细信息，请查看以下[白皮书](http://bit.ly/XfJZXx)。这需要 Windows Server 2003 林功能级别。

- **动态辅助类( Dynamic Auxiliary Classes )**

  现在支持基于标准的动态辅助类实现。在 Windows 2000 中，辅助类被视为“静态”，因为它们在架构( Schema )中静态链接到结构类( Structural Class )。使用动态辅助类，可以在创建对象时链接动态辅助类（或在创建后添加）。辅助类不需要在架构中定义为对象 `objectClass` 的辅助类。这需要 Windows Server 2003 林功能级别。

- **动态对象( Dynamic Objects )**

  传统上，对象存储在 Active Directory 中，直到被显式删除。使用动态对象，可以创建具有生存时间( Time-to-Live ,TTL)值的对象，该值指定它们何时自动删除（除非刷新）。动态对象因过期而被删除时不会保留为

网络环境中的一个经典难题是确定用户或计算机的最后登录时间。新增的 `lastLogonTimeStamp` 属性会被复制，这意味着只需一次查询即可找出在特定时间段内未登录网络的所有用户或计算机。默认情况下，该属性大约每 10 天更新一次。这要求域运行在 Windows Server 2003 功能级别。有关该属性的更多信息，请访问 http://blog.joeware.net/2007/05/01/864/。

- **MMC 和 CLI 增强**

  活动目录用户和计算机( Active Directory Users and Computers ,ADUC )工具已增强，支持多选对象；其他工具(如 *repadmin* 和 *netdom* )也新增了选项。

- **新的 DS CLI 工具**

  一组新的命令行工具为从命令行管理 Active Directory 提供了更大的灵活性。这些工具包括 *dsadd*、*dsmod*、*dsrm*、*dsget* 和 *dsquery*。

- **组策略 RSoP**

  策略结果集( Resultant Set of Policy ,RSoP )已内置于 ADUC 中，并可通过组策略管理控制台( Group Policy Management Console ,GPMC )充分利用。RSoP 允许管理员确定组策略对象( Group Policy Object ,GPO )的哪些设置将应用于最终用户和计算机。

- **`objectClass` 更改**

  你可以将用户对象更改为 `inetOrgPerson` 对象，也可以将 `inetOrgPerson` 对象更改为用户对象。这要求 Windows Server 2003 林功能级别。

- **TLS 支持**

  在 Windows 2000 中，仅支持安全套接字层( Secure Sockets Layer ,SSL )来加密网络传输。传输层安全( Transport Layer Security ,TLS )——最新的基于标准的 LDAP 流量加密方法——现在也受到支持。

- **配额**

  在 Windows 2000 中，如果用户有权创建对象，他们可以创建任意数量的对象，且无法限制。配额允许你定义用户或用户组可以创建多少个对象。配额还可以规定可以创建某个 `objectClass` 的多少个对象。

- **重定向用户和计算机**

  你可以分别使用 *redirusr* 和 *redircmp* 命令重定向存储新用户和计算机的默认位置。

- **架构重定义**

  在发生架构冲突时，或者如果你只是想隐藏未使用的类和属性，你可以将属性和类标记为失效，然后在架构中重新定义它们。这要求 Windows Server 2003 林功能级别。

- **通用组成员身份缓存**

此功能免除了登录期间为扩展通用组而必须存在全局编录服务器( Global Catalog Server )的要求。此功能在站点级别启用,适用于登录到该站点中域控制器( Domain Controller ,DC)的任何客户端。`userPrincipalName` 身份验证仍需要全局编录。

- **GPO 的 WMI 筛选**

  除了可用于筛选组策略对象( Group Policy Object ,GPO)的 OU、站点、域和安全组条件外,现在还可以使用客户端计算机上的 Windows Management Instrumentation( Windows Management Instrumentation ,WMI)信息来确定是否应应用某个 GPO。此功能仅适用于 Windows XP/2003 及更高版本的客户端。

- **用于信任和复制监视的 WMI 提供程序**

  这些新的 WMI 提供程序支持以编程方式查询和监视信任与复制的运行状况。

##### 功能差异

- **对 \*Pre-Windows 2000 Compatible Access\* 组的更改**

  为了增强安全性，Everyone 安全主体不再等同于所有未经身份验证和经过身份验证的用户。相反，它仅代表经过身份验证的用户。若要在 Windows Server 2003 中授予等效的匿名访问权限，必须将 Anonymous Logon 安全主体添加到 Pre-Windows 2000 Compatible Access 组中。

- **分布式链接跟踪( Distributed Link Tracking ,DLT)服务默认禁用**

  DLT 服务可能会产生成千上万（甚至数百万）个嵌套在域的 System 容器内的 `linkTrackOMTEntry` 对象。默认情况下，DLT 服务在 Windows Server 2003 域控制器( Domain Controller ,DC)上处于禁用状态。注意 Microsoft 在知识库文章 [315229](http://support.microsoft.com/kb/315229) 中提供了一个脚本来清理 DLT 对象。

- **更快的全局编录( Global Catalog ,GC)删除**

  在 Windows 2000 中，当您在域控制器上禁用全局编录时，全局编录删除过程每 15 分钟只能删除 500 个对象。此行为已更改，因此该过程要快得多。

- **站点内复制( Intrasite Replication )频率更改为 15 秒**

  之前的默认站点内复制间隔为 5 分钟，现已更改为 15 秒。对于从 Windows 2000 升级的任何域控制器，这要求 Windows Server 2003 林功能级别。

- **站点间拓扑生成器( Inter-Site Topology Generator ,ISTG)和知识一致性检查器( Knowledge Consistency Checker ,KCC)的可伸缩性改进**

  用于生成站点间连接的算法已大幅改进，以至于之前 300 到 400 个站点的软限制已提高到支持大约 3,000 到 5,000 个站点。这种新的复制机制要求 Windows Server 2003 临时模式或 Windows Server 2003 林功能级别。

- **链接值复制( Link Value Replication ,LVR)**

  Active Directory 中的复制是在属性级别进行的。也就是说，当修改某个属性时，会复制整个属性。这对于某些属性来说是有问题的，例如组对象上的 `member` 属性，它只能存储大约 5,000 个成员。LVR 复制意味着链接属性（如 `member`）在更新时只会复制属性内的更改，而不会复制整个属性的内容。这要求 Windows Server 2003 临时模式或 Windows Server 2003 林功能级别。

- **添加部分属性集( Partial Attribute Set ,PAS)时无需全局编录同步**

在 Windows Server 2003 中，每当将属性添加到部分属性集( Partial Attribute Set ,PAS)时，不再像 Windows 2000 那样执行完整的全局编录( Global Catalog ,GC)重新同步。这对大型、全球分散的 Windows 2000 域的管理员来说尤其痛苦。

- **经过签名和密封的 LDAP 流量**

  不再通过 ADUC 和 ADSI Edit 等工具以明文形式在网络上发送包含用户名和密码的 LDAP 流量，而是对流量进行数字签名和加密。

- **单实例 ACL 存储**

  唯一的安全描述符( Security Descriptor )无论使用多少次，都只存储一次，而不是为每个实例单独存储。此功能可以将 *ntds.dit* 文件缩小约 20%–40%。

#### Windows Server 2008

Windows Server 2008 引入了许多引人注目的功能，包括支持在服务器核心( Server Core )上运行、只读域控制器( Read-Only Domain Controller ,RODC )以及细化密码策略( Fine-Grained Password Policy )。

##### 新增功能

- **管理角色分离( Administrative Role Separation )**

  非域管理员的用户也可以被安全地委派 RODC 的管理控制权,而无需向其授予可写 Active Directory 的访问权限(即他们除了 RODC 之外无法修改任何内容)。

- **ADMX 存储库( ADMX Repository )**

  升级后的组策略模板文件可以在每个域中仅于 Sysvol 内存储一份,从而大幅缩减许多组织的 Sysvol 体积。

- **数据库快照( Database Snapshots )**

  可以获取 Active Directory 数据库的时间点快照,作为灾难恢复以及其他对象还原和比较操作的基础。

- **DNS 服务器功能( DNS Server Features )**

  新增了对以下功能的支持:新的定位器选项、安装期间自动配置、后台区域加载以及多播 DNS。

- **DFS-R Sysvol 复制**

  现在可以使用新的 DFS-R 复制引擎复制 Sysvol,与 NTFRS 相比,其可靠性和可扩展性都大幅提升。

- **细粒度密码策略( Fine-Grained Password Policies )**

  现在可以按用户定义密码策略和帐户锁定策略。有关细粒度密码策略的详细信息,请参阅第 12 章。

- **GlobalNames DNS 区域**

  这是一种新型 DNS 区域,可通过解析非限定主机名,为摆脱 WINS 的迁移工作铺平道路。

- **组策略首选项( Group Policy Preferences )**

  组策略首选项让您可以控制此前只能通过脚本访问的众多设置和 Windows 功能。

- **上次登录统计( Last-Logon Statistics )**

  Windows Vista 和 Windows Server 2008 客户端可以将详细的上次登录成功与失败信息直接存储在目录中的用户对象上。此功能是为满足通用标准( Common Criteria )合规要求而实现的。

- **所有者访问权限( Owner Access Rights )**

  现在新增了一个众所周知的安全主体,用于表示对象的所有者。

- **语音名称索引( Phonetic Name Indexing )**

  `displayName` 属性在日语区域设置的域控制器上可按语音排序。

- **只读 DNS**

  RODC 可以承载动态 DNS 区域,并将所有更新转交给可写的域控制器处理。

- **只读域控制器**

只读域控制器( Read-Only Domain Controller ,RODC )不允许本地写入,并且即使这些域控制器被入侵,也不会复制到域中的可写域控制器。默认情况下,它们也不存储密码及其他机密信息。对于物理安全存疑的位置,此功能大大增强了域控制器的安全性。有关 RODC 的详细信息,请参阅第 9 章。

- **可重启目录服务( Restartable Directory Service )**

  可以停止 Active Directory,以便在无需以目录服务修复模式( Directory Services Repair Mode )重启域控制器的情况下执行某些离线操作。

- **Server Core 支持**

  域控制器现在可以运行在 Windows Server 2008 操作系统的某个版本上,该版本更为精简,因此更加安全。资源管理器外壳、Internet Explorer 以及其他对服务器运行并非必需的组件均已从 Server Core 中移除。

- **入门组策略**

  可以定义组策略( Group Policy )模板,管理员可基于这些模板创建新策略。

##### 功能差异

- **审核与日志记录基础结构增强**

  对 Active Directory 访问与更改以及其他各种操作的审核功能已大幅更新。

- **委派的域控制器提升**

  域控制器( Domain Controller ,DC)提升可拆分为两步流程,从而允许将提升域控制器时需现场动手操作的部分委派给非域管理员用户,例如本地站点支持技术人员。

- **域 DFS 可伸缩性增强**

  基于域的 DFS 根可承载超过 5,000 个链接,还可利用基于访问权限的枚举( Access-Based Enumeration ,ABE)。

- **ESE 单位错误纠正**

  Active Directory 使用的 JET 数据库引擎现已能够检测并纠正单位错误,从而减少因损坏而导致数据库故障的情况。

- **Kerberos AES 密钥长度升级**

  Kerberos 支持的高级加密标准( Advanced Encryption Standard ,AES)最大密钥长度已从 128 位加长至 256 位。

#### Windows Server 2008 R2

就新功能的数量而言,Windows Server 2008 R2 对 Active Directory 而言是一个相对较小的版本。其中最引人注目的是,活动目录回收站( Active Directory Recycle Bin ,ADRB )随 Windows Server 2008 R2 一同推出。

##### 新功能

- **活动目录管理中心( Active Directory Administrative Center ,ADAC )**

  ADAC 是 Microsoft 用于管理 Active Directory 的新款图形用户界面( Graphical User Interface ,GUI )。

- **活动目录 Web 服务( Active Directory Web Service )**

  这是一个额外的协议终结点,现在运行在域控制器( Domain Controller ,DC )和活动目录轻型目录服务( Active Directory Lightweight Directory Services ,AD LDS )服务器上。所有 Active Directory PowerShell cmdlet 都会调用该 Web 服务,而不再直接进行 LDAP 或 RPC 调用。尽管名称如此,它与 Internet 信息服务( Internet Information Services ,IIS )等传统 Web 服务器技术并无关联。

- **身份验证机制保证( Authentication Mechanism Assurance ,AMA )**

  借助 AMA,管理员可以定义特殊 SID,当用户使用特定类型的智能卡证书登录时,这些 SID 将被注入该用户的安全令牌中。

- **Kerberos 林搜索顺序( Kerberos Forest Search Order )**

  当 Kerberos 服务主体名称( Service Principal Name ,SPN )无法在域控制器所在的林中找到时,域控制器可以自动到受信任林中搜索该 SPN。

- **托管服务账户( Managed Service Account ,MSA )**

  服务账户是 Active Directory 环境中由来已久的安全问题。服务账户密码往往极少更改(甚至从不更改),且为多人所知。MSA 通过定期自动轮换账户密码解决了这一问题。

- **PowerShell cmdlet**

  这是适用于 Windows PowerShell 的 Active Directory 模块的第一个版本。该模块包含的 cmdlet 主要用于管理用户、组和计算机。

- **回收站( Recycle Bin )**

  ADRB 使管理员无需借助备份即可恢复已删除的对象,且不会丢失对象的任何属性。有关 ADRB 的详细信息,请参阅第 18 章。

##### 功能差异

- **桥头服务器负载均衡**

  对活动目录( Active Directory )中复制拓扑生成过程的这一改进,可确保传入的复制连接在站点中的各服务器之间实现负载均衡。

- **离线域加入**

  通过在活动目录( Active Directory )中预先暂存计算机账户信息,Windows 7 客户端无需网络连接即可加入域。

- **弱加密类型已禁用**

  默认情况下,Windows Server 2008 R2 域控制器( Domain Controller ,DC )禁用对 DES 和 3DES 加密类型的支持。可通过组策略显式启用这些加密类型来还原此设置。

#### Windows Server 2012

Windows Server 2012 为 Active Directory 提供了大量新功能，并针对长期挑战（例如安全地虚拟化域控制器( Domain Controller ,DC)）提供了解决方案。

##### 新功能

- **基于 Active Directory 的激活**

  Windows 8 和 Windows Server 2012 安装现在可以基于发布到 Active Directory 的许可数据进行激活。这消除了以前企业环境中激活所需的密钥管理服务器( Key Management Server ,KMS )。

- **域控制器克隆**

  运行在支持虚拟机代 ID( Virtual Machine Generation ID ,VM Gen ID )的虚拟机监控程序上的 Windows Server 2012 域控制器，可以通过克隆域控制器的虚拟硬盘文件进行复制。有关域控制器克隆的详细信息，请参阅第 9 章。

- **动态访问控制( Dynamic Access Control ,DAC )**

  Active Directory 中的动态访问控制功能扩展了安全令牌，使其包含声明。这些声明基于 Active Directory 中用户对象的属性以及用户登录所用工作站的属性。用于评估声明的复合表达式可应用于 Windows Server 2012 文件和文件夹权限，以代替复杂的组成员身份。有关 DAC 的详细信息，请参阅第 16 章。

- **灵活身份验证安全隧道( Flexible Authentication Secure Tunneling ,FASt )**

  域控制器实现 [RFC 6113](http://tools.ietf.org/html/rfc6113)，也称为 *Kerberos 强化*。此功能通过消除欺骗和字典攻击的途径来增强安全性。

- **组托管服务账户( Group Managed Service Account ,gMSA )**

  托管服务账户( Managed Service Account ,MSA )有一个重大限制，即当服务必须跨多台服务器运行时无法使用它们。组托管服务账户通过允许多台服务器共享 MSA 并在密码更改时获取密码，解决了此问题。

- **组策略( Group Policy )基础结构状态**

  组策略管理控制台( Group Policy Management Console ,GPMC )现在可以报告存储在 Active Directory 中的组策略信息以及域控制器上组策略信息的运行状况。

##### 功能差异

- **Active Directory 管理中心增强**

  Active Directory 管理中心( Active Directory Administrative Center ,ADAC )图形用户界面已得到增强，现支持管理回收站( Recycle Bin )和细粒度密码策略( Fine-Grained Password Policy )。用户界面也比 Windows Server 2008 R2 版本快得多。

- **跨域 Kerberos 约束委派**

  Kerberos 约束委派( Kerberos Constrained Delegation ,KCD )现在可以跨域边界执行。

- **延迟索引创建**

  Active Directory 属性的索引创建现在可以延迟到域控制器( Domain Controller ,DC )重新启动或显式请求索引时再进行。这解决了大型林( Forest )中的性能问题，此前在创建索引时，为属性编制索引可能会对所有域控制器造成显著的性能影响。

- **部署简化**

  经典的 dcpromo 向导和 *adprep* 升级准备实用工具已被淘汰，取而代之的是服务器管理器( Server Manager )中的集成部署向导，可处理域控制器提升和 Active Directory 升级的所有方面。这些步骤也可以通过新的 Windows PowerShell cmdlet 执行。

- **Kerberos 约束委派配置变更**

  KCD 现在可以在被委派*至*的服务上配置，而不是在执行委派的服务上配置。这些变更还消除了配置 KCD 时需要域管理员( Domain Admin )级别访问权限的要求。

- **离线域加入 DirectAccess 支持**

  离线域加入( Offline Domain Join )已得到增强，现在还包含计算机连接到 DirectAccess 所需的前提条件。这使计算机能够通过 Internet 加入域。

- **PowerShell 增强**

  Windows PowerShell 的 Active Directory 模块已得到增强，新增了用于管理复制和域控制器生命周期(提升、降级等)的 cmdlet。

- **RID 池消耗警告**

  全局 RID 池的大小已从约十亿个 RID 翻倍至二十亿个 RID。为防止在管理员不知情的情况下耗尽 RID 池，系统现在会在全局 RID 池使用率达到 90% 时记录事件。此外还设置了发放新 RID 的软阻止( Soft Block )，必须由管理员解除。

- **虚拟化安全性**

在支持虚拟机代 ID( VM Gen ID )的虚拟机监控程序( hypervisor )上运行的 Windows Server 2012 域控制器( Domain Controller ,DC ),能够感知到可能导致域控制器状态回滚的变更。一旦检测到此类变更,域控制器便会采取保护措施,确保复制( Replication )及其他功能不受影响。有关此变更的详细信息,请参阅第 9 章。

### 19.2. 功能级别

了解各版本引入的新功能之后，接下来需要讨论如何启用这些功能。*功能级别（Functional Level）*决定了域控制器可以运行哪些版本的操作系统。通过规定域内或整个林内域控制器必须满足的最低操作系统版本，Active Directory 可以确定哪些目录功能能够使用或启用。

下面通过两个例子说明为什么需要功能级别。第一个例子是 Windows Server 2003 引入的上次登录时间戳功能。用户或计算机登录域时，系统可以更新 `lastLogonTimeStamp` 属性，并将其复制到域内的所有域控制器。与不参与复制的 `lastLogon` 不同，`lastLogonTimeStamp` 使管理员能够更方便地判断用户或计算机近期是否登录过域，而无需逐台查询域控制器上的 `lastLogon` 属性。

要使该机制正常工作，域中的所有域控制器都必须知道如何在处理登录请求时更新 `lastLogonTimeStamp`。其他域的域控制器只需要处理各自域内的对象，因此这项功能的作用范围是单个域。Windows 2000 域控制器不认识 `lastLogonTimeStamp`，也不会更新它。为了使该属性能够得到一致的更新，域内所有域控制器都必须至少运行 Windows Server 2003。域控制器可以通过查询域功能级别，确认其他域控制器已经满足这一要求，从而开始使用相应功能级别提供的功能。

有些功能则要求整个林中的域控制器都达到特定操作系统版本。Active Directory 回收站（Active Directory Recycle Bin）就是一个例子。启用回收站会改变目录对象的删除方式，而一个对象（例如组）可能引用其他域中的对象，因此必须确保林中的所有域控制器以一致的方式处理删除操作。为此，林中的每台域控制器都必须至少运行 Windows Server 2008 R2，才能使用回收站功能。当所有域控制器满足这一要求后，便可以提升林功能级别（Forest Functional Level，FFL），随后启用回收站。

与以前版本的 Windows 不同，Windows Server 2012 功能级别几乎没有任何益处。在 Windows Server 2012 中，Microsoft 致力于(且相当成功地)使所有新的 Active Directory 功能无需提升域或林功能级别即可使用。提升域功能级别( Domain Functional Level ,DFL)只会启用两个通过组策略( Group Policy )配置的 Kerberos 功能(“始终提供声明”(Always provide claims)[位于“KDC 支持声明、复合身份验证和 Kerberos 强化”(KDC support for claims, compound authentication and Kerberos armoring)内]以及“当 Kerberos 强化不可用时使身份验证请求失败”(Fail authentication requests when Kerberos armoring is not available))。提升林功能级别不会增加任何附加功能。

> **版本范围说明**：上一段描述的是 Windows Server 2012 发布时的功能级别设计，不能据此推断后续版本的功能级别也不再提供新能力。Windows Server 2016 引入了新的域与林功能级别；Windows Server 2019 和 2022 沿用 Windows Server 2016 功能级别；Windows Server 2025 又引入了新的域与林功能级别。

#### 补充原理：Windows Server 2016 与 2025 功能级别

功能级别需要同时从两个维度理解：**域功能级别（Domain Functional Level，DFL）**决定单个域可使用的域级功能，并约束该域中域控制器的最低兼容版本；**林功能级别（Forest Functional Level，FFL）**决定林范围的功能，并约束林中域控制器的兼容版本。域功能级别可以高于林功能级别，但不能低于林功能级别。功能级别不会限制已加入域的工作站或成员服务器可以运行的 Windows 版本；它主要约束域控制器之间的互操作性。

截至 Windows Server 2025，微软当前文档列出的主要受支持功能级别及域控制器兼容性如下：

| 域/林功能级别 | 可作为域控制器运行的 Windows Server 版本 |
| --- | --- |
| Windows Server 2025 | Windows Server 2025 |
| Windows Server 2016 | Windows Server 2016、2019、2022、2025 |
| Windows Server 2012 R2 | Windows Server 2012 R2、2016、2019、2022 |

Windows Server 2019 和 Windows Server 2022 没有各自独立的功能级别，二者使用 Windows Server 2016 功能级别。Windows Server 2025 域控制器不能加入仍处于 Windows Server 2012 R2 或更低功能级别的现有域；现有环境至少需要先达到 Windows Server 2016 域功能级别。Windows Server 2025 新建林的最低域和林功能级别同样是 Windows Server 2016。

**Windows Server 2016 功能级别的新增能力**包括：

- 林功能级别：支持通过 Microsoft Identity Manager（MIM）实现特权访问管理（Privileged Access Management，PAM）。
- 域功能级别：支持为配置为要求 PKI 身份验证的用户账户自动轮换 NTLM 等基于密码的机密；支持对限定登录设备的用户使用网络 NTLM；并支持 Kerberos PKInit Freshness Extension 返回新的公钥身份 SID。

**Windows Server 2025 功能级别**在早期功能基础上增加了 Active Directory 数据库 32K 页面这一可选功能。它并不意味着所有 Windows Server 2025 域控制器在提升功能级别后会立即切换到 32K 页面格式。Windows Server 2025 的新安装会创建具备 32K 页面能力的数据库，但默认仍以 8K 页面兼容模式运行；通过就地功能更新升级的旧数据库则继续保持 8K 格式。启用 32K 页面功能需要林内所有域控制器都运行 Windows Server 2025 或更高版本、数据库均具备 32K 页面能力，并且域与林功能级别均已提升到 Windows Server 2025。该操作是林范围的数据库格式变更，必须先完成兼容性评估、备份和复制健康检查。参见 [Microsoft：AD DS 功能级别](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels)、[Windows Server 2025 的 32K 数据库页面](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/32k-pages-optional-feature)。

**查看和提升功能级别**

可以使用 Active Directory 域和信任关系 MMC 管理单元查看功能级别，也可以通过 Active Directory PowerShell 模块查询：

```powershell
Get-ADForest | Select-Object ForestMode
Get-ADForest | Select-Object -ExpandProperty Domains |
    ForEach-Object { Get-ADDomain $_ } |
    Select-Object DNSRoot, DomainMode
```

提升前应确认目录复制健康、所有域控制器版本满足目标功能级别，并完成可验证的系统状态备份。提升域功能级别需要域管理员或等效权限；提升林功能级别需要企业管理员或等效权限。对于 Windows Server 2025，只有当目标域内所有域控制器都运行 Windows Server 2025 时，才能提升该域的功能级别；提升林功能级别还要求林内所有域控制器均满足版本要求，并且各域的功能级别已达到目标值。若林中所有域控制器均运行 Windows Server 2025，将林功能级别提升到 Windows Server 2025 时，系统会自动将各域功能级别一并提升。

PowerShell 示例：

```powershell
# 先提升域功能级别
Set-ADDomainMode -Identity "contoso.com" -DomainMode Windows2025Domain

# 再提升林功能级别
Set-ADForestMode -Identity "contoso.com" -ForestMode Windows2025Forest
```

实际执行时应将示例域名替换为目标域或林的标识，并按变更流程逐步确认。若只准备提升到 Windows Server 2016，应分别使用 `Windows2016Domain` 和 `Windows2016Forest`。参见 [Microsoft：提升域和林功能级别](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/raise-domain-forest-functional-levels)、[Set-ADDomainMode](https://learn.microsoft.com/en-us/powershell/module/activedirectory/set-addomainmode) 和 [Set-ADForestMode](https://learn.microsoft.com/en-us/powershell/module/activedirectory/set-adforestmode)。

#### 提升功能级别

您可以使用几种不同的工具来提升域和林功能级别。无论您运行的是哪个版本的 Windows，Active Directory 域和信任关系( Active Directory Domains and Trusts ) MMC 管理单元都是一种选择。如果您运行的是 Windows Server 2012，还可以使用 Active Directory 管理中心( Active Directory Administrative Center ,ADAC )。

若要使用 ADAC 提升域或林功能级别，请在导航窗格中选择要修改的域，然后在任务窗格中单击“提升域功能级别”或“提升林功能级别”。该对话框将类似于图 19-1。您可以提升到的功能级别将列在下拉列表中。单击“确定”后，系统将通知您更改可能需要一些时间才能复制到整个环境，如图 19-2所示。提升功能级别的操作会像对目录的任何其他更改一样进行复制。有关与功能级别更改相关的已知问题列表，请参阅[此网站](http://bit.ly/10RdjU9)。




![Raising the domain functional level in ADAC](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663558.webp)


图 19-1. 在 ADAC 中提升域功能级别




![Domain functional level raise confirmation](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663559.webp)


图 19-2. 域功能级别提升确认

若要使用 Active Directory 域和信任关系提升域的功能级别，请打开该管理单元，浏览到要提升的域，在左侧窗格中右键单击该域，然后选择“提升域功能级别”。随后您将看到类似于图 19-3的屏幕。




![Raising the domain functional level with AD Domains and Trusts](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663560.webp)


图 19-3. 使用 AD 域和信任关系提升域功能级别

选择新的功能级别，然后单击“提升”按钮。随后您将收到操作成功的确认信息，或者指出无法提升功能级别的原因的错误信息。图 19-4显示了成功提升功能级别后返回的消息。按照相同的步骤提升林的功能级别，但在左侧窗格中右键单击 Active Directory 域和信任关系，然后选择“提升林功能级别”。




![The result of raising the domain functional level with AD Domains and Trusts](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663561.webp)

图 19-4. 使用 AD Domains and Trusts 提升域功能级别后的结果

您还可以通过其他几种方式确定域或林的功能级别。首先，对于域，可以查看域命名上下文(例如 `dc=cohovines, dc=com`)上的 `msDS-Behavior-Version` 属性；对于林，可以查看配置命名上下文中的 Partitions 容器(例如 `cn=partitions, cn=configuration, dc=cohovines, dc=com`)。表 19-1 列出了该属性的取值及其对应的功能级别。



表 19-1. 功能级别

| msDS-Behavior-Version 值 | 功能级别                    |
| --------------------------- | --------------------------- |
| `0`  | Windows 2000（历史值；混合模式/本机模式由域的其他状态单独区分） |
| `1`  | Windows Server 2003 Interim |
| `2`  | Windows Server 2003 |
| `3`  | Windows Server 2008 |
| `4`  | Windows Server 2008 R2 |
| `5`  | Windows Server 2012 |
| `6`  | Windows Server 2012 R2 |
| `7`  | Windows Server 2016 |
| `10` | Windows Server 2025 |

> **注意**：Windows 2000 没有功能级别( Functional Level )这一概念。取而代之的是,你可以选择 Windows 2000 混合模式(支持 Windows NT 4 域控制器( Domain Controller ,DC))或 Windows 2000 本机模式(仅支持 Windows 2000 域控制器)。这两种模式不会记录在 `msDS-Behavior-Version` 属性中。

此外,你也可以直接查看域控制器的 *RootDSE* 来获取此信息。*RootDSE* 包含两个描述当前功能级别的属性:

- **domainFunctionality**

  该值与域命名上下文( Domain Naming Context )上的 `msDS-Behavior-Version` 值一致。

- **forestFunctionality**

  该值与分区容器( Partitions Container )上的 `msDS-Behavior-Version` 值一致。

#### 功能级别回滚

对于实施变更控制流程的组织来说，提升功能级别面临的一个问题是：过去，这项操作通常无法直接回退，除非完整恢复整个域或林。由于变更申请中难以提供切实可行的回退计划，相关操作也就很难获得批准。

在较新的 Windows Server 版本中，提升功能级别并非在所有情况下都永久不可逆；但降低功能级别必须满足明确的兼容性前提，不能把它当作常规回退方案。当前微软支持的回退边界取决于林或域中运行的域控制器版本：如果包含 Windows Server 2022 或更早版本的域控制器，最低可回退到 Windows Server 2008；如果包含 Windows Server 2025 域控制器，最低只能回退到 Windows Server 2016。

降低林功能级别前，必须确认没有使用仅在当前林功能级别提供的功能；一旦启用了依赖当前林功能级别的功能，就不能再降到不支持该功能的级别。降低域功能级别前，也必须确认没有使用当前域功能级别独有的功能，并且目标域功能级别不得低于当前林功能级别。Active Directory 回收站从 Windows Server 2008 R2 功能级别起即可使用，因此它不是所有降级操作的一律阻断项；只有当目标级别不支持已启用的功能时，才会阻止相应降级。回收站启用本身不可撤销。

例如，在满足所有先决条件时，可以使用以下命令降低功能级别：

~~~powershell
# 先降低林功能级别，再降低域功能级别
Set-ADForestMode -Identity "contoso.com" -ForestMode Windows2016Forest
Set-ADDomainMode -Identity "contoso.com" -DomainMode Windows2016Domain
~~~

降低林功能级别前，应先检查域级别、林级别、域控制器版本及当前启用的功能，并按微软文档规定的权限与顺序执行。参见 [Microsoft：降低域和林功能级别](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/lower-domain-forest-functional-levels)。

### 19.3. 开始升级

在环境中部署第一台运行新版本 Windows 的域控制器之前，需要先完成一系列更新。其中既包括对 Active Directory 架构的修改，也包括其他运行机制方面的调整，例如添加目录服务正常运行所需的权限。

如果曾经将 Active Directory 从 Windows 2000 升级至后续版本，可能已经熟悉 Windows 安装介质中的 `adprep` 工具。管理员首先运行 `adprep /forestprep` 升级架构，之后执行 `adprep /domainprep` 和 `adprep /rodcprep` 等准备步骤。这些操作都有可能失败，而且在早期版本的安装介质中，找到该工具本身也并不容易。

从 Windows Server 2012 开始，部署第一台运行该版本的域控制器时，安装流程会自动完成上述准备工作。

> **注意**：如果你希望手动执行 Windows Server 2012 准备步骤，或者在引入第一台 Windows Server 2012 域控制器( Domain Controller ,DC)之前提前执行这些步骤，*adprep* 仍然可用。

> **当前版本补充**：这一自动化方式延续至 Windows Server 2025。向现有林添加新版本域控制器时，Server Manager 和 AD DS PowerShell 部署流程会按需要集成运行 `adprep /forestprep`、`adprep /domainprep` 等准备操作；如果安装账户权限不足，向导会要求提供相应凭据。若要对现有域控制器执行就地操作系统升级，则应按微软当前升级指南手动运行所需的 `adprep` 命令。每个新版本都应按其升级指南核对所需的林级和域级准备步骤，不能将“提升新 DC 时自动执行”理解为“所有升级路径都无需手动准备”。Windows Server 2025 域控制器加入现有域还要求现有域至少达到 Windows Server 2016 域功能级别。参见 [Microsoft：升级域控制器](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/upgrade-domain-controllers)、[Adprep 命令参考](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/adprep)。

`adprep` 以及 Windows Server 2012 新增的准备流程有一个重要特点：操作进度会记录在 Active Directory 中。因此，如果准备工作在执行过程中失败，就可以根据已保存的进度恢复操作。这些记录也便于快速确认所有必需的操作是否已经完成，以及 `adprep` 是否执行成功。如果遇到问题并需要联系 Microsoft 产品支持服务（Microsoft Product Support Services，PSS），管理员还可以查看相应的容器，列出已经成功完成的操作，帮助支持人员定位发生故障的步骤。

在配置容器（Configuration Container）下会直接创建 Forest Updates 容器，其中又包含 Operations 和 ActiveDirectoryUpdate 两个容器。Operations 容器下的每个子容器都代表 `adprep` 已完成的一项具体任务，例如创建新的 `displaySpecifier` 对象。这些子容器以 GUID 命名，其对象本身并不包含其他有意义的信息。

Forest Updates 容器内的另一个容器称为 ActiveDirectoryUpdate。此容器在林升级准备过程完成后创建和/或更新。图 19-5 显示了使用 ADSI Edit 管理单元查看时这些容器的外观。除了 ActiveDirectoryUpdate 和 Operations 容器之外，还有当你运行 Windows 2003 版本的 *adprep* 时创建的 Windows2003Update 容器，以及由 RODC 准备步骤产生的 ActiveDirectoryRodcUpdate 容器。

![Forest Updates Operations container](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663562.webp)

图 19-5. 林更新操作容器

与林更新容器类似，每个域都有一个域更新容器( Domain Updates container )，用于跟踪域的升级。你可以通过在域的根下的系统容器( System container )中浏览来找到此容器，如图 19-6所示。

![Domain Updates Operations container](./image/19.%20Upgrading%20Active%20Directory/httpatomoreillycomsourceoreillyimages1663563.webp)

图 19-6. 域更新操作容器

### 19.4. 已知问题

虽然大多数 Active Directory 升级都能顺利完成，但仍可能遇到问题。结合自身环境进行充分的规划、测试和沟通，是升级项目成功的关键。自 Windows Server 2003 发布以来，作者参与过许多 Active Directory 升级项目。在这些项目中，失败案例往往都与规划、测试或沟通这三个环节中的某一项缺失有关。

Microsoft 在 TechNet 上维护了一份出色的文档，随着 Microsoft 支持团队处理客户在升级林时遇到的问题，该文档会频繁更新。此文档可在 [microsoft.com](http://bit.ly/11NrA73) 找到，我们强烈建议您在着手升级项目之前先行查阅。

### 19.5. 小结

在本章中,我们介绍了自 Windows Server 2003 以来各个版本的活动目录( Active Directory ,AD )新增功能及功能差异。随后,我们讨论了功能级别( Functional Level ),以及如何升级域或林的功能级别,并在必要时进行回滚。最后,我们讨论了为新域控制器( Domain Controller ,DC )准备域和林所需的前期步骤。
