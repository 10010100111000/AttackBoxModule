---
summary: 《Windows Security Internals》第3卷围绕本地安全机构（LSA）与 Windows 身份验证体系展开，介绍 SAM/SECURITY 数据库、LSA Secrets、SSPI/SSP、Active Directory 目录结构与安全描述符、交互式登录、NTLM 与中继、Kerberos 票据与委派，以及协商身份验证、凭据保护、审计和实验域搭建。
---

## 10. Windows 身份验证

Windows 身份验证的任务是确认用户或其他安全主体的身份，并为后续操作建立相应的安全上下文。以交互式登录为例，用户提交凭据后，系统调用适用的身份验证组件验证凭据；验证成功后，LSA 建立登录会话，并根据认证结果及本机安全策略创建访问令牌。进程随后在该令牌所代表的安全上下文中运行，系统据此执行后续授权检查。

身份验证与授权是两个不同阶段：身份验证回答“当前主体是谁”，授权则判断该主体是否可以执行某项操作。成功通过身份验证，并不意味着主体自动获得对所有本地或远程资源的访问权限。

Windows 身份验证由多个相互协作的组件和接口构成。本章及下一章介绍身份验证的基本概念、本地账户与安全策略的存储方式，以及如何检查这些配置。随后将讨论交互式登录，即用户登录 Windows 并建立本地会话的过程。后续章节转向网络身份验证：客户端通过网络向远程服务证明身份，服务再根据建立的安全上下文执行授权检查。例如，客户端通过 SMB 访问文件共享时，文件服务器必须确认请求代表哪个安全主体，并判断该主体是否有权访问共享及其文件。

本章先区分本地身份验证与域身份验证，再介绍本地账户及安全策略的存储位置，以及如何通过 PowerShell 查询这些配置。随后将进一步介绍本地账户数据库的组织方式，以及 Windows 如何保存和使用密码验证材料。

涉及域身份验证的实验需要相应的域环境。可以按照附录 A 建立独立的域网络虚拟机；本章中的许多本地账户示例则不依赖域。凡是需要域控制器或域账户的命令，都应在具备相应配置的实验环境中执行。命令输出可能因 Windows 版本、账户状态和实验环境而异，阅读时应重点理解其反映的安全机制，而不是将示例输出视为固定结果。

### 补充原理：Windows 身份验证体系的分层

本卷会反复出现一些名称相近、职责却不同的组件：LSA、LSASS、Authentication Package、SSP、SSPI，以及负责对象访问检查的 SRM。它们共同构成 Windows 安全体系，但分别处于不同层次，不能将它们视为同一种服务或相互替代的接口。

![Windows 身份验证体系：登录与网络安全上下文](./image/diagrams/windows-authentication-architecture.svg)

*补充示意图：本地登录接口和网络安全接口具有不同入口，可利用共同的身份验证组件和安全策略。应用安全上下文与内核令牌并非同一种对象；图示为职责关系，不表示所有调用都必须经过同一条内部函数路径。*

| 名称 | 所在层次与职责 |
| --- | --- |
| LSASS（Local Security Authority Subsystem Service） | Windows 系统进程，承载 LSA 相关服务及安全组件 |
| LSA（Local Security Authority） | 本地安全机构，负责本地安全策略、登录会话和身份验证协调等安全职能 |
| Authentication Package（AP） | 处理提交给 LSA 的登录认证信息，并返回建立登录会话和访问令牌所需的身份资料 |
| SSP（Security Support Provider） | 向应用提供安全上下文及身份验证、完整性和机密性等安全服务 |
| SSP/AP | 同时实现 SSP 接口和身份验证包接口的安全组件 |
| SSPI（Security Support Provider Interface） | 应用调用安全包的编程接口，本身不是身份验证协议或安全包 |
| SRM（Security Reference Monitor） | Windows 内核安全机制的一部分，依据令牌和安全描述符执行对象访问检查等操作 |

理解这些组件时，可以从应用程序要完成的任务出发。用户登录 Windows 时，Winlogon 等登录组件会将凭据交给 LSA 的登录认证路径，由适用的身份验证包处理。SMB 客户端或 HTTP 应用需要与远程服务建立安全上下文时，则通常通过 SSPI 调用适用的 SSP。两种场景可能使用同一套 Kerberos 实现，但调用入口、处理过程和返回结果并不相同。

身份验证包需要相应的账户信息和认证依据。本地账户通常由本机 SAM 管理；域账户则由 Active Directory 域服务及相应的认证协议提供支持，例如 Kerberos 身份验证需要与域控制器上的 KDC 交互。登录权利等本机安全策略仍由目标计算机评估。LSA 不会仅凭账户名称决定主体能够访问哪些资源；同样，域控制器也不会直接裁决每一次本地文件访问。

例如，Alice 完成域登录后，系统为她建立本地登录会话，并创建供其进程使用的访问令牌。随后，她访问文件服务器时，SMB 客户端通过 SSPI 使用 Kerberos 建立网络安全上下文。文件服务器验证收到的认证信息，并在服务器端建立代表 Alice 的安全上下文，再依据服务器本地的授权规则检查文件访问请求。客户端的本地内核访问令牌不会作为一个完整对象通过网络传递给服务器。

参考：[Windows Authentication Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture)、[LSA Authentication Model](https://learn.microsoft.com/en-us/windows/win32/secauthn/lsa-authentication-model)、[SSP/AP](https://learn.microsoft.com/en-us/windows/win32/secauthn/security-support-provider-authentication-packages)、[SSPI Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture)。

### 域身份验证

Windows 既支持由本机 SAM 管理的本地账户，也支持由 Active Directory 管理的域账户。两种账户模型的身份信息、认证材料和管理范围不同。无论采用哪一种方式，身份验证都用于确认主体身份；身份验证成功后，系统仍需依据登录策略和资源访问规则决定主体能够执行哪些操作。理解后续的账户存储与认证机制之前，先要区分独立计算机和企业域中的账户模型。

![Windows 身份验证与授权的区别](./image/diagrams/authentication-authorization.svg)

*补充示意图：以正常 Windows 登录及后续资源访问为例；网络服务可能建立不同类型的安全上下文。*

#### 本地身份验证

未加入 Active Directory 域的 Windows 计算机仍具有自己的本地账户和组命名空间，如图 10-1 所示。为便于与 AD 域对照，原书将这一范围称为“本地域”；这里的“本地域”是描述本机账户管理范围的概念，不是一个由域控制器管理的 Active Directory 域。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-1.webp)

图 10-1：独立计算机上的本地域

本地账户和组由当前计算机的安全账户管理器（SAM）维护，其 SID 与该计算机的本地账户数据库相关联。本地安全策略也作用于这台计算机，控制账户权利分配及其他本机安全设置。本地账户并非只能用于物理控制台登录：如果目标计算机上的网络服务允许，远程客户端也可以使用该计算机的本地账户进行身份验证。图 10-1 中的计算机名为 *GRAPHITE*，因此本地账户可以使用 `GRAPHITE\用户名` 的形式表示。

#### 企业网络域

图 10-2 展示了下一级别的复杂性，即企业网络域。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-2.webp)

图 10-2：单一企业网络域

Active Directory 域将域用户、组和计算机账户等目录对象集中存储在域目录中，并由域控制器提供目录和身份验证服务。加入域的计算机仍保留自己的本地账户数据库；本地账户与域账户是两套不同的身份。域用户登录时，Windows 根据登录类型和所采用的协议与相应的认证组件交互，例如 Kerberos 身份验证会使用域控制器上的 KDC。无法联系域控制器时，交互式登录还可能使用此前缓存的域登录验证信息，这与在线联系 KDC 完成身份验证并不是同一过程。后续章节将分别介绍交互式登录和 Kerberos 的具体机制。

一个域可以部署多台域控制器，它们利用 AD 复制机制同步目录数据。由于复制需要时间，各 DC 的数据不一定在每个瞬间完全一致。部署多台可用 DC 有助于避免单台服务器故障导致域服务中断，但实际可用性还取决于网络连接、站点配置及复制健康状况。

域成员可以通过组策略（Group Policy）应用集中管理的用户和计算机配置。GPO 的组策略容器（GPC）存储在 Active Directory 中，组策略模板（GPT）则存储在 SYSVOL 中；两部分分别通过目录复制和 SYSVOL 复制机制在域控制器之间同步。客户端根据作用域、安全筛选和策略处理规则，获取并应用适用的设置。

域成员计算机还拥有自己的计算机账户。计算机可以使用该身份与域服务建立安全通道、执行计算机级身份验证，并在没有交互式用户登录时处理适用的计算机策略。

从 Windows 2000 开始，AD 域使用 DNS 域名，例如图 10-2 中的 *mineral.local*。为了兼容传统 Windows 名称格式及应用程序，每个域还具有 NetBIOS 域名，例如 *MINERAL*。这两个名称可以分别用于不同的名称表示方式，部署时需要考虑名称冲突及兼容性。

加入 AD 域并不会取消域成员计算机自身的本地账户命名空间。只要账户状态和登录策略允许，用户仍可以使用目标计算机的本地账户进行身份验证。本地账户也可以用于访问该计算机所提供的远程服务，但其身份不会因为计算机加入域而自动成为域账户，也不会自动获得其他计算机上资源的访问权限。

域用户在成员计算机上获得的本地权限，还取决于该计算机的本地组成员关系和策略配置。例如，域用户或域组被加入某台计算机的本地 *Administrators* 组后，该用户在该计算机上可以获得相应的本地管理员身份。但这项本地组授权不会自动扩展到其他计算机：用户在一台计算机上属于本地 Administrators，并不意味着他们在网络中的另一台计算机上也具有管理员权限。

#### 域林

再进一步看，多个相关的 AD 域可以组成一个*林（Forest）*。林是 AD 的顶层逻辑边界，林中的域共享架构、配置和全局编录等目录服务基础，但每个域仍维护自己的域对象和域级管理边界。图 10-3 展示了一个包含三个域的林：*mineral.local* 是林根域，*engineering.mineral.local* 和 *sales.mineral.local* 是其子域。每个域都有自己的域目录分区和域控制器；用户、计算机及组等对象属于相应的域。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-3.webp)

图10-3：域林

林中的重要机制之一是信任关系（Trust Relationship）。信任允许一方在满足信任方向、范围及认证规则的条件下，接受另一方域中主体的身份验证结果。信任具有方向性：单向信任只允许一个方向上的认证信任，双向信任则允许双方相互接受对方的身份验证。图 10-3 中，林根域与两个子域之间均存在双向信任。创建子域时，父域与子域之间会建立默认的双向、可传递信任。这为跨域身份验证提供了路径，但不会自动授予用户访问另一域资源的权限；目标资源仍需执行自己的授权检查。

因此，*engineering.mineral.local* 与 *sales.mineral.local* 通常不需要再建立一条直接信任，就可以通过共同的父域及林内可传递信任形成跨域认证路径。一个域中的用户可以在信任路径和协议条件允许时向另一域的服务进行身份验证，但能否访问目标资源仍由目标域中的组关系、资源 ACL 和其他授权规则决定。第 14 章将介绍 Kerberos 如何沿信任路径使用跨域票据。

林还提供全局编录（Global Catalog，GC）。启用 GC 的域控制器保存其所在域的完整目录数据，并保存林中其他域对象的部分属性集合。客户端因此可以通过 GC 执行林范围的对象搜索，而不必逐个连接每个域查询。GC 是由域控制器承载的目录服务视图和查询能力，并不是独立于 AD 域控制器的另一套中央数据库。

不同的 AD 林也可以通过信任关系建立跨林认证路径，如图 10-4 所示。建立信任不会合并两个林的目录、架构或账户数据库；双方仍保留各自的目录管理边界。管理员可以在两个林之间建立林信任，也可以在特定域之间建立外部信任，并根据需要配置单向或双向关系。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-4.webp)

图10-4：具有信任关系的多个林

需要区分林信任和外部信任。林信任建立在两个林之间，并可在这两个林各自的域之间提供可传递的认证路径；但它不会自动把信任扩展到与其中一方建立信任的第三个林。外部信任则通常连接两个指定域，属于非传递信任。因此，图 10-4 中 *vegetable.local* 与 *mineral.local* 之间的信任，并不意味着 *vegetable.local* 会自动信任与 *mineral.local* 存在其他信任关系的所有林。

> 注意
>
> *管理信任关系可能很复杂，尤其是当域和林的数量增长时。可能会无意中创建信任关系，恶意用户可利用这些关系来危害企业网络。我不会讨论如何分析这些关系以发现安全问题；但是，安全工具BloodHound (*https://github.com/SpecterOps/BloodHound*) 可以帮助解决此问题。*

接下来的章节将重点介绍本地账户环境和较简单的 AD 林配置。更复杂的多林信任设计涉及信任方向、传递范围和名称后缀路由等问题，可进一步参考 Microsoft 的技术文档。下面回到本机安全体系，了解 Windows 如何存储本地身份验证所需的账户信息和安全配置。

### 本地域配置

在 Windows 为登录会话创建相应的访问令牌之前，系统必须先验证登录主体的身份。用户需要提供适用于当前登录方式的凭据，例如用户名和密码、智能卡凭据，或由 Windows Hello 等组件处理的生物识别凭据。不同凭据类型的验证过程并不相同，但其结果都用于建立后续安全上下文。

Windows 必须安全地维护账户信息、凭据验证材料和本地安全策略，但这些数据并不是以用户原始密码的形式统一保存。本地安全机构（Local Security Authority，LSA）负责协调多项本地安全功能，其用户态服务主要由 LSASS 进程承载，并与身份验证包、SAM 及其他安全组件协作。图 10-5 概述了本地账户信息与 LSA 安全策略的存储关系。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-5.webp)

图10-5：本地域配置数据库

Windows 为本地账户管理和 LSA 安全策略管理提供相应接口，PowerShell 等应用可以利用这些接口查询或修改获准访问的数据。账户数据库与 LSA 策略数据库承担不同职责：前者提供本地账户及组信息，后者管理本地安全策略及相关对象。不能因为两类接口都由安全子系统提供，就将它们视为同一数据库。

#### 用户数据库

本地 SAM 数据库主要维护本地用户和本地组的信息。用户记录包括账户名称、SID、账户控制属性及用于密码验证的材料；组记录则包括组名称、SID 和成员关系。这里保存的是身份管理和认证所需的数据，并不是用户可直接读取的明文密码。下面分别介绍如何查询这些账户信息。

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

该命令列出本机的本地用户账户，并显示账户名称、SID 及启用状态。若账户被禁用，使用该账户进行新的登录身份验证通常会失败，即使提交的密码正确也不例外。账户是否启用只是登录判断的一项条件；实际登录还可能受到登录权利、账户限制和其他安全策略约束。

这些本地账户 SID 具有相同的前缀，末尾的相对标识符（Relative Identifier，RID）各不相同。共同前缀通常称为本机账户域 SID 或机器 SID；本地用户和本地组的 SID 由这一前缀与各自 RID 组合而成。Windows 在安装或系统准备过程中生成该 SID，但不应将“每台机器必然唯一”视为无条件保证：不正确地克隆或复制系统映像可能造成 SID 冲突。可以使用 `Get-NtSid` 并指定本机名称查询该 SID，如代码清单 10-2 所示。


```
PS> Get-NtSid -Name $env:COMPUTERNAME
Name      Sid
----      ---
GRAPHITE\ S-1-5-21-2318445812-3516008893-216915059
```


*代码清单 10-2：查询机器SID*

Windows 不提供用于读取本地用户明文密码的常规 API。对于传统 NT 密码验证，SAM 中保存的是密码派生的验证材料，其中包括通常所说的 *NT 哈希*。NT 哈希由密码的 UTF-16LE 表示经过 MD4 运算得到；它不是加密后的明文密码，也不能通过反向计算直接还原原始密码。

本地交互式登录时，LSA 的相应身份验证包会使用用户提交的凭据执行验证，并与 SAM 中保存的验证材料进行比较。验证成功后，身份验证包返回建立登录会话所需的身份信息。这里不应简化为“LSA 直接读取哈希并进行一次比较”，因为实际过程由 LSA 与身份验证包协作完成。

NT 哈希采用的 MD4 算法已不符合现代密码存储的安全要求。NT 哈希一旦泄露，攻击者可以尝试离线猜测密码，也可能在支持 NTLM 的网络认证场景中将其作为认证材料使用，这类攻击通常称为*传递哈希（Pass-the-Hash）*。因此，NT 哈希本身应视为敏感凭据，而不是普通的账户标识信息。

> 注意
>
> *早期 Windows 版本还可能保存 LAN Manager（LM）哈希。LM 哈希采用的算法和密码处理方式存在严重缺陷，例如密码长度受限，并且会先转换为大写形式再分段处理。Windows Vista 及更新版本默认不再生成 LM 哈希，但升级系统或旧环境中仍可能存在历史配置。LM 哈希比 NT 哈希更容易受到离线破解攻击。*

您可以使用New-LocalUser命令创建新的本地用户，如代码清单 10-3所示。您需要为用户提供用户名和密码。您还需要以管理员身份运行此命令；否则，很容易在本地系统上获得额外特权。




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

要创建新的本地用户，首先我们必须获取用户的密码❶。此密码必须是安全字符串，因此我们将AsSecureString参数传递给Read-Host命令。然后我们使用New-LocalUser命令创建用户，向其传递用户名和安全密码❷。如果未返回错误，则创建成功。

创建用户后，我们可以查询LSA为新用户分配的SID。为此，我们使用`Get-NtSid`命令，并传入用户的完整名称，包括本地计算机名❸。您会注意到，该SID由机器SID和递增的最终RID组成。在此例中，下一个RID是1003，但根据本地创建的其他用户或组，它可能是任何值。

安全字符串

PowerShell 的 `Read-Host -AsSecureString` 返回 .NET 的 `System.Security.SecureString` 对象，而不是普通字符串。它的设计目标是减少敏感文本在托管内存中以明文形式长期存在的机会。在 Windows 上，SecureString 会对其内部内容进行保护，并在调用者需要使用明文时通过受控接口访问内容。

但 SecureString 不能保证密码在整个处理过程中始终安全。调用代码仍可能将其转换为普通字符串或复制到其他缓冲区；一旦解密或转换，明文就可能出现在托管或非托管内存中。它也无法防止进程内恶意代码、调试器或具有足够权限的攻击者读取进程内存。因此，应将 SecureString 理解为降低意外暴露风险的辅助类型，而不是可靠的密码保险箱。实际使用时，应尽量缩短明文凭据的生命周期，并在不再需要时释放相关对象和缓冲区。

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
Awesome Users           S-1-5-21-2318445812-3516008893-216915059-1004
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

要向组中添加新成员，我们使用`Add-LocalGroupMember`命令，指定组和要添加的成员❸。查询组成员身份显示用户已成功添加❹。请注意，将用户加入本地组不会修改该用户已经创建的访问令牌。现有进程和登录会话仍使用创建时的组成员信息；用户需要重新登录并建立新的登录会话，新的令牌才会反映更新后的组成员关系。

要删除在代码清单 10-6中添加的本地组，请使用`Remove-LocalGroup`命令：


```
PS> Remove-LocalGroup -Name $name
```


关于用户数据库，我们就说到这里。接下来，让我们转向LSA维护的另一个数据库：策略数据库。

#### LSA 策略数据库

本地安全机构（Local Security Authority，LSA）还维护与本地安全策略相关的数据库，其中包括账户权利分配、系统审计策略以及供系统服务和凭据管理使用的机密对象（LSA Secret）。本节先讨论账户权利，后文介绍 LSA 策略数据库的访问机制。

Windows 的用户权利分配（User Rights Assignment）包含两类不同的配置。**登录权利（Logon Right）**用于控制账户能否采用某种登录类型，例如交互式登录、网络登录或作为服务登录；**系统特权（Privilege）**则授予主体执行特定系统操作的资格，例如备份文件或更改系统时间。两者都由本地安全策略管理，并通过用户或组的 SID 分配，但它们并不是同一种权限，也不会以相同方式参与登录和访问检查。代码清单 10-7 使用 `Get-NtAccountRight` 查询特权分配。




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

本例通过 `-Type Privilege` 只枚举系统特权的分配情况。输出列出特权名称，以及获分配该特权的用户或组 SID。这里显示的是本地安全策略中的分配关系，不是当前系统中每个进程令牌实际包含的特权列表。调用者能够查询的策略信息还取决于其对本地安全策略的访问权限。

输出中有些特权没有列出账户或组 SID。这不一定表示系统中不存在拥有该特权的主体；部分特权可能由系统在创建特定类型的令牌时直接赋予。例如，*SYSTEM* 令牌包含若干系统级特权，其来源不一定是本机用户权利分配列表中的显式条目。

> 注意
>
> *向普通账户分配高权限特权可能使其获得远超普通用户的系统能力。例如，`SeTcbPrivilege`（Act as part of the operating system）允许主体代表操作系统执行特定安全操作，具有极高的信任级别。拥有某项特权并不意味着该账户在所有方面都与 Administrators 组等价；具体影响取决于特权本身以及系统如何使用它。第 12 章讨论令牌创建时，将进一步说明这类特权的安全影响。*

使用相同的 `Get-NtAccountRight` 命令，并将 `-Type` 设置为 `Logon`，即可查看登录权利的分配情况。代码清单 10-8 展示了本机当前配置的登录权利。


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

这些名称与系统特权一样以 `Se` 开头，但它们表示的是登录权利，而不是访问令牌中的 `TokenPrivileges`。登录权利决定主体能否建立特定类型的登录会话。常见登录类型具有对应的允许和拒绝权利，见表 10-1。

| 允许权限                     | 拒绝权限                          | 描述                                                         |
| :--------------------------- | :-------------------------------- | :----------------------------------------------------------- |
| SeInteractiveLogonRight      | SeDenyInteractiveLogonRight       | 进行交互式会话的身份验证。                                   |
| SeNetworkLogonRight          | SeDenyNetworkLogonRight           | 从网络进行身份验证。                                         |
| SeBatchLogonRight            | SeDenyBatchLogonRight             | 在没有交互式控制台会话的情况下对本地系统进行身份验证。       |
| SeServiceLogonRight          | SeDenyServiceLogonRight           | 对服务进程进行身份验证。                                     |
| SeRemoteInteractiveLogonRight | SeDenyRemoteInteractiveLogonRight | 进行身份验证以与远程桌面交互。                               |

对于受登录权利约束的登录类型，系统会综合检查账户 SID 及其组成员关系对应的允许和拒绝分配。凭据正确并不保证登录成功：如果主体不具备相应的允许权利，或命中对应的拒绝权利，登录仍可能失败。例如，交互式登录受 `SeInteractiveLogonRight` 及其拒绝项约束；网络登录则使用 `SeNetworkLogonRight` 及其拒绝项。拒绝登录权利优先于相应的允许权利。即使网络登录成功，访问文件共享仍需通过共享权限和文件系统 DACL 等资源授权检查。

NtObjectManager 还提供了修改用户权利分配的命令。可以使用 `Add-NtAccountRight` 将用户或组 SID 添加到指定权利的分配列表中，并使用 `Remove-NtAccountRight` 删除相应 SID。修改这些设置会影响后续适用的登录或令牌创建过程；它不会自动重写已经存在的访问令牌。第 12 章将进一步展示这些命令的使用方式。

##### 补充原理：账户信息、登录权利与资源权限的来源

Windows 并不存在一张能够完整列出用户所有有效权限的“账户权限表”。账户数据库维护主体身份和组成员关系；本机安全策略保存登录权利和特权分配；登录过程据此构造访问令牌；资源安全描述符则在实际访问时参与授权检查。这些信息由不同组件维护，并在不同阶段发挥作用。

![账户信息、安全策略与令牌构造的关系](./image/diagrams/account-policy-token-authorization.svg)

*补充示意图：身份数据与本机安全策略在登录及令牌构造过程中汇合；资源的安全描述符和访问掩码在实际访问时另行参与授权。图为逻辑关系，不代表固定的内部调用顺序。*

| 层次 | 主要内容 | 解决的问题 |
| --- | --- | --- |
| 本机 SAM 或 AD DS | 账户身份、SID、组关系、认证所需的验证材料 | 主体身份从何处确认 |
| 本机 LSA Policy | 登录权利、系统特权分配及其他本地安全策略 | 主体可采用何种登录类型、可获得哪些系统能力 |
| Access Token | 当前安全上下文的用户、组、特权及其他属性 | 此次访问由谁代表、使用哪些有效安全属性 |
| Security Descriptor | 所有者、DACL、SACL 及相关控制信息 | 资源自身采用哪些保护规则 |
| Desired Access | 本次请求所需的访问掩码 | 本次访问具体需要哪些操作权限 |

以域用户 Alice 为例，她的账户 SID 和域组成员关系由 Active Directory 维护。当 Alice 登录 FILE01 时，FILE01 仍需应用本机的登录权利和安全策略，并根据认证结果及本地组关系构造相应的访问令牌。即使 Alice 的域账户和组成员关系没有变化，FILE01 与 FILE02 仍可能配置不同的登录限制、本地特权分配和资源 ACL，因此她在两台计算机上的有效权限也可能不同。

登录权利、特权及访问权限虽然都与“权限”有关，却具有不同的判断对象：

- 登录权利用于判断是否允许相应登录操作。例如允许网络登录，不表示自动允许读取某个共享文件。
- 系统特权用于规定特定系统操作的资格。策略中已分配某项特权，不表示当前每个令牌都包含并启用了该特权。
- 对象访问权限描述对某个对象的具体操作，例如读取文件数据或修改注册表值。通常由访问令牌、资源的保护规则及本次访问要求共同决定。

组策略更新用户权利分配后，新的策略会在相应的策略刷新和后续登录、令牌创建过程中体现。已经创建的访问令牌不会因为策略数据库发生变化就自动更新。排查用户无法执行某项操作的原因时，应分别检查策略中的权利分配、当前令牌的实际用户和组属性，以及目标对象的安全描述符，不能只根据账户所属组推断其当前权限。

参考：[Account Rights Constants](https://learn.microsoft.com/en-us/windows/win32/secauthz/account-rights-constants)、[Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges)、[Assigning Privileges to an Account](https://learn.microsoft.com/en-us/windows/win32/secbp/assigning-privileges-to-an-account)、[Access Rights and Access Masks](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-rights-and-access-masks)。

### 远程 LSA 服务

前面使用 `Get-LocalUser` 和 `Get-NtAccountRight` 等 PowerShell 命令查看本地账户和安全策略。这些命令通过 Windows 提供的管理接口访问相应服务，并不是直接解析 SAM 或 SECURITY 数据库文件。图 10-6 展示了应用程序如何通过系统接口访问 SAM 与 LSA 策略对象。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-6.webp)

图 10-6：LSA 的远程服务和对象

以 `Get-LocalUser` 为例，该命令通过 Windows 账户管理接口枚举本地用户。账户记录由安全账户管理器（Security Account Manager，SAM）维护；SAM 也提供基于远程协议的管理接口，允许经过授权的客户端连接服务器，并访问域、用户、组和别名等对象。客户端必须先取得服务器和相应对象的句柄，再根据句柄授予的访问权限执行具体操作。

另一方面，本地 LSA 策略数据由系统的 SECURITY 注册表配置单元及相关安全机制维护。应用程序通过 LSA 策略 API 查询或修改获准访问的策略对象；远程管理则可以使用 Windows 定义的 LSA 远程协议访问受支持的策略信息。LSA 策略对象与 SAM 用户、组对象属于不同的管理模型。

SAM 远程协议（SAMR）与 LSA 远程协议（LSARPC）管理不同类别的安全信息，但都采用基于句柄和访问权限的对象管理方式。一般过程包括：

- 客户端先连接目标服务，并打开服务器或策略对象。
- 在取得所需访问权限后，再打开域、用户、组或策略等具体对象。
- 服务根据对象的安全描述符、句柄授予的访问权限及操作要求，判断客户端能否执行相应操作。

因此，能够连接服务并不意味着可以执行所有管理操作；后续每个对象和操作仍受到各自访问权限的约束。

高级 PowerShell 命令可以在本机调用相关接口，而支持远程访问的协议也可用于经过授权的远程管理。为了理解其对象模型和权限检查行为，后续章节将通过底层 API 解释如何访问相应的账户及策略对象。

#### SAM 远程服务

Microsoft 在 *[MS-SAMR] SAM Remote Protocol* 规范中描述了 SAM 的远程管理协议。应用程序通常不需要自行实现该协议，而是可以使用 Windows 提供的 `SamConnect` API 连接到 SAM 服务。调用成功后会返回服务器连接句柄，后续打开域、用户、组或别名对象的操作都通过相应句柄完成。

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

可以通过 `-ServerName` 指定提供 SAM 服务的计算机。本例使用 *localhost* 连接本机；由于本机是该命令的默认目标，因此显式指定它只是为了让示例更清楚。连接对象本身也具有安全描述符，可以使用第 5 章介绍的 `Format-NtSecurityDescriptor` 查看其访问控制规则。

> 注意
>
> *在 第 6 章 中，我们讨论了使用 `Set-NtSecurityDescriptor` 命令修改安全描述符。您可以使用它来授予其他用户对 SAM 的访问权限，但不建议这样做；如果操作不当，可能会授予低权限用户 SAM 访问权限，从而导致权限提升，甚至远程入侵 Windows 系统。*

可以使用 `-Access` 指定连接 SAM 服务器时请求的访问权限。如果未指定，示例命令会请求由安全描述符允许的最大访问权限（`MAXIMUM_ALLOWED`）。SAM 服务器连接对象定义了以下访问权：

Connect  允许连接到 SAM 服务器

Shutdown  允许关闭 SAM 服务器

Initialize  允许初始化 SAM 数据库

CreateDomain  允许在 SAM 数据库中创建新域

EnumerateDomains  允许枚举 SAM 数据库中的域

LookupDomain  允许从 SAM 数据库中查找域信息

建立 SAM 服务器连接至少需要获得 `Connect` 访问权。`Shutdown`、`Initialize` 和 `CreateDomain` 虽然仍出现在访问权定义中，但对应操作在现代 Windows SAM 服务中并非可供普通客户端使用的常规管理功能。不能仅因为这些访问权名称仍存在，就认为调用者可以实际执行相应操作。

> 注意
>
> *Windows 对远程 SAM 管理实施了额外限制。即使 SAM 服务器对象的安全描述符授予了相应权限，远程调用者仍可能受到系统版本、安全策略和远程 SAM 限制机制的约束。因而，不能仅凭安全描述符就断定远程客户端一定能够枚举本地账户。域控制器上的 SAMR 行为与成员计算机的本地 SAM 管理也有所不同。*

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

首先枚举 SAM 服务公开的域对象。指定 `-InfoOnly` 时，命令只返回域名称和 SID 等基本信息，不会为每个域打开可供后续操作的对象句柄。本例连接的是工作站，因此列出两个域：本地账户域 *GRAPHITE*，其 SID 为本机账户域 SID；以及内置域 *Builtin*，其中包含 *BUILTIN\Administrators* 等内置别名。

如果连接的是域控制器，情况则不同。域控制器不维护成员计算机那样的本地用户账户数据库；SAMR 服务会将域账户管理请求映射到 Active Directory 中的域对象。因此，在域控制器上不能像在成员计算机上那样查询一套独立的本地用户账户。第 11 章将介绍如何通过 Active Directory 的原生目录协议访问域目录信息。

也可以使用域名称或 SID 打开相应的 SAM 域对象。本例通过名称打开本地账户域。域对象本身是可安全保护的对象，打开时需要请求相应的访问权。常见访问权包括：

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

获得 `ListAccounts` 访问权后，还可以通过域对象枚举该域中的三类 SAMR 对象：用户（User）、组（Group）和别名（Alias）。它们分别代表不同的账户和成员关系模型，下面逐一介绍。

##### 用户对象

SAMR 的*用户对象（User Object）*代表一个账户记录。在本例中，域对象是本机 SAM 的本地账户域，因此这些用户对象对应本地用户账户。可以使用 `SamOpenUser` API 或 NtObjectManager 的 `Get-SamUser` 命令打开用户对象。代码清单 10-11 展示如何枚举并查询本地账户。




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

这里返回的用户名和 SID 应与代码清单 10-1 中 `Get-LocalUser` 的结果对应。若要读取账户控制标志或安全描述符等详细信息，需要进一步打开具体的用户对象❶。

打开用户对象后，可以查询其 `UserAccountControl` 标志。该字段包含多个描述账户状态和属性的标志，并非只表示账户是否启用。本例中的 *WDAGUtilityAccount* 带有 `AccountDisabled` 标志❷，与代码清单 10-1 中 `Enabled` 为 `False` 的结果一致。

与 SAM 服务器连接和域对象一样，用户对象也具有自己的安全描述符。其 DACL 可以向不同主体授予以下用户对象访问权：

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

这里值得关注的是 `ChangePassword` 与 `ForcePasswordChange`。前者用于允许用户在提供当前密码的情况下更改自己的密码，例如通过 `SamChangePassword` API 提交旧密码和新密码；如果旧密码验证失败，服务器就会拒绝更改请求。代码清单 10-11 中，*Everyone*❸ 和 *WDAGUtilityAccount* 自身都获得了 `ChangePassword` 访问权。

管理员处理忘记密码等情况时，可能需要在不知道旧密码的前提下重设账户密码。具有 `ForcePasswordChange` 访问权的主体可以通过相应的 SAM 操作设置新密码，而不要求提供旧密码。代码清单 10-11 中，*Administrators* 组通过完全访问权获得了这一能力❹。这里的两种访问权用途不同：前者支持用户验证旧密码后自行更改，后者允许受信任的管理主体重设密码。

##### 组对象

SAMR 的*组对象（Group Object）*表示本地账户域中的域组（Domain Group），与稍后介绍的别名对象不同。组成员关系会参与用户登录时的身份和组信息构造。可以使用 `Get-SamGroup` 枚举域组，并使用 `Get-SamGroupMember` 查看其成员，如代码清单 10-12 所示。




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

这里的输出可能会让人疑惑：为什么没有出现代码清单 10-4 中 `Get-LocalGroup` 列出的那些组？反而出现了此前没有看到的 *None* 组？原因在于，`Get-LocalGroup` 主要列出本地账户域和 *BUILTIN* 域中的别名对象，而本例查询的是本地账户域中的 SAMR 组对象。两类对象的用途和成员关系表示方式不同。

首先，`Get-LocalGroup` 会将本地账户域和 *BUILTIN* 域中的别名对象统一呈现为本地组。代码清单 10-12 只枚举本地账户域中的 SAMR Group，因此不会显示 *BUILTIN\Administrators* 等属于 *BUILTIN* 域的别名对象。

其次，*None* 是本地账户域中的特殊组对象，RID 为 513。它用于表示本地用户账户的默认主组关系，不是供管理员像普通本地别名那样管理的常规安全组，因此高层的 `Get-LocalGroup` 不会将它作为普通本地组列出。新建本地用户时，SAM 会为账户设置相应的默认主组 RID。

打开 *None* 组❶，并使用 `Get-SamGroupMember` 枚举成员❷，可以看到成员以相对标识符（RID）表示，并附带相应的组属性。由于组成员记录使用当前域中的 RID，而不是任意完整 SID，这种 SAMR Group 的成员关系局限于同一账户域中的主体。它与可以包含跨域 SID 的 Alias 对象不同。

本例中的域对象默认安全描述符没有向普通主体授予 `CreateGroup` 访问权。该权限用于创建新的 SAMR Group 对象。对于一般本地账户管理，Windows 更常通过 Alias 对象表示可管理的本地组；因此，不应将这里的 Group 对象与 `Get-LocalGroup` 显示的本地组简单等同。

##### 别名对象

第三类对象是*别名（Alias）对象*。这类对象对应通常所说的本地组，也是 `Get-LocalGroup` 等高层账户管理命令主要呈现的对象类型。例如，*BUILTIN* 域中包含 *BUILTIN\Administrators* 等内置别名，这些别名用于定义本机资源访问时常见的本地组成员关系。

如代码清单 10-13所示，我们可以使用`Get-SamAlias`命令枚举域中的别名，并使用`Get-SamAliasMember`查询其成员。




```
PS> Get-SamAlias -Domain $domain -InfoOnly
Name          Sid
----          ---
❶ Awesome Users S-1-5-21-2318445812-3516008893-216915059-1004

❷ PS> $alias = Get-SamAlias -Domain $domain -Name "Awesome Users"
❸ PS> Get-SamAliasMember -Alias $alias
Name                     Sid
----                     ---
NT AUTHORITY\INTERACTIVE S-1-5-4
GRAPHITE\admin           S-1-5-21-2318445812-3516008893-216915059-1001
```


*代码清单 10-13：列出域别名对象并枚举成员*

本例中，本地账户域包含一个名为 *Awesome Users* 的别名❶。按名称打开该对象❷，再使用 `Get-SamAliasMember` 查询其成员❸。与 SAMR Group 仅使用本域 RID 表示成员不同，Alias 成员记录保存完整 SID，因此可以包含来自其他域或本机内置主体的成员。这使 Alias 更适合表达 Windows 管理员熟悉的本地组成员关系。

Group 与 Alias 对象都支持成员管理、信息读取和信息写入等访问操作，但各自定义的访问掩码值并不相同。常见操作包括：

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

打开策略对象并获得相应访问权限后，客户端便可以查询或管理 LSA 所维护的策略信息。LSA 策略接口还提供三类可安全保护的对象：账户（Account）、机密（Secret）和受信任域（Trusted Domain）。它们与 SAMR 中的用户、组和别名对象不同，分别用于管理账户权利分配、保存系统机密，以及维护域间信任信息。以下各节将分别介绍这些对象。

##### 账户对象

LSA 的*账户对象（Account Object）*不同于前面通过 SAMR 打开的用户对象。它并不代表一条本地用户账户记录，而是用于保存分配给某个 SID 的特权和登录权利等信息。若要为某个用户或组分配特定权利，LSA 策略数据库中需要存在与该 SID 对应的账户对象；随后，管理员才能在该对象上设置相应的权利。

如果策略句柄具有 `CreateAccount` 访问权，可以使用 `LsaCreateAccount` 创建账户对象。不过，常见的账户权利管理工具通常会在需要时处理账户对象的创建和打开，管理员一般不必直接调用该 API。代码清单 10-15 展示了如何枚举和打开现有账户对象。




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

首先以 `ViewLocalInformation` 权限打开 LSA 策略对象❶，再使用 `Get-LsaAccount` 枚举可见的账户对象❷。输出中包含服务 SID、内置组和其他系统主体，而不是前面通过 SAMR 枚举的本地用户账户。这是因为 LSA 账户对象按 SID 保存权利分配信息，其集合与 SAM 用户数据库并不相同。

可以通过 SID 打开具体账户对象。本例打开 *BUILTIN\Users* 对应的账户对象❸。账户对象具有自己的安全描述符，因此能否读取或修改其中的权利信息，还取决于该对象的 DACL。示例中，*Administrators* 获得完全访问权❹，而 *Everyone* 仅获得 `ReadControl`，这并不包含读取账户权利数据所需的 `View` 权限。账户对象定义的主要访问权包括：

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

这里可以看到，特权与登录权利在账户对象中采用不同的数据表示方式。特权以 LUID（Locally Unique Identifier）列表保存，这与访问令牌中用于标识特权的方式相同；登录权利则通过 `SystemAccess` 属性中的位标志表示。

这是 LSA 内部账户对象数据模型的差异。更高层的账户权利 API 将这些不同表示统一为名称与 SID 的形式，因此 `Get-NtAccountRight` 等命令更适合日常查询和修改。直接操作 LSA 账户对象时，则需要理解底层字段及其权限要求。

##### 秘密对象

LSA 可以为 Windows 组件和服务保存需要保护的敏感数据，并通过 *Secret 对象* 提供相应的管理接口。Secret 对象通常保存服务凭据、密钥材料或其他安全配置数据。创建 Secret 需要策略句柄具有 `CreateSecret` 权限。代码清单 10-17 展示如何打开并查询一个现有的 LSA Secret。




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

我们首先打开策略，然后使用 `Get-LsaSecret` 命令按名称打开一个秘密 ❶。没有 API 可以枚举存储的秘密；您必须知道它们的名称才能打开它们。本例打开名为 *DPAPI_SYSTEM* 的系统 Secret。它保存 DPAPI 用于机器范围数据保护操作的系统级密钥材料。DPAPI（Data Protection API）用于保护应用程序和系统保存的敏感数据；用户范围的 DPAPI 主密钥通常与用户凭据及登录上下文相关联，而机器范围的 DPAPI 操作则使用系统级密钥材料。`DPAPI_SYSTEM` 并不是所有用户 DPAPI 主密钥的统称，也不应简单描述为“用来加密用户密码的系统主密钥”。

Secret 对象也具有安全描述符，可以通过 DACL 控制哪些主体能够设置或查询其值❷。主要访问权包括：

SetValue  启用设置秘密的值

QueryValue  启用查询秘密的值

拥有 `QueryValue` 权限后，可以调用对象的 `Query` 方法读取 Secret 内容❸。返回结果包含当前值、上一次保存的值，以及对应的更新时间。代码清单 10-17 将当前值以十六进制形式显示❹。Secret 的具体数据格式由使用它的 Windows 组件定义；本例只展示如何通过 LSA 接口读取，不进一步解析 DPAPI_SYSTEM 的内部结构。

##### 受信任域对象

第三类对象是受信任域对象（Trusted Domain Object，TDO）。它保存本域与其他 Windows 域或受支持 Kerberos Realm 之间的信任信息。对于 AD DS 域，相关信任状态也以目录中的 `trustedDomain` 对象形式保存；LSA 策略接口提供了访问这些信任信息的另一种对象模型。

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

可以使用 AD 管理工具查看域信任，也可以通过 LSA 策略接口查询受信任域对象。下面的补充内容将目录中的 `trustedDomain` 对象与 LSA 信任模型联系起来；第 11 章还会介绍如何使用 Active Directory PowerShell 模块查看信任配置。

> 注意
>
> *TDO 虽然通过 LSA 策略接口呈现为可安全保护的对象，但 LSA 远程策略接口并不提供用于修改其安全描述符的常规操作。对于 AD DS 中的 TDO，相关目录对象安全描述符由 Active Directory 管理，需要通过适用的目录管理接口进行配置；不能将 LSA 策略句柄与 AD 目录对象句柄混为一谈。*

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
S-1-5-21-2318445812-3516008893-216915059-501
```


*代码清单 10-19：从策略中查找SID或名称*

在较早的 Windows 配置中，匿名用户可能获得 LSA 策略对象的 `LookupNames` 权限，从而利用名称查找接口探测本机或域中的账户信息。攻击者可以结合 SID 的 RID 范围进行枚举，这类方法通常称为 *RID 枚举（RID Cycling）*。现代 Windows 默认会限制匿名主体对名称查找接口的访问，但具体行为仍取决于系统版本和安全策略。经过身份验证的普通域用户在某些环境中仍可能通过其他目录或 SAMR 接口枚举账户，因此不能将 LSA 的匿名访问限制理解为完全消除了 RID 枚举风险。

Windows 还允许为某些未注册在 SAM 或 AD 中的 SID 建立名称映射，使系统能够将 SID 解析为可读名称。Win32 API `LsaManageSidNameMapping` 用于管理这类映射；服务控制管理器（SCM）会利用它注册服务 SID，以便通过安全描述符控制服务资源的访问。应用程序也可以调用该 API，但必须满足以下限制：

- 调用者必须启用 `SeTcbPrivilege`，并且只能管理本机 LSA 中的名称映射。
- 要注册的 SID 必须属于 NT 安全机构（`S-1-5`）。
- 域 SID 的首个相对标识符必须位于 80 至 111 的允许范围内。
- 必须先注册域 SID，之后才能在该域 SID 下注册子 SID。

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

首先创建一个满足 LSA 名称映射规则的域 SID（本例使用 RID 99）❶，再以该 SID 为基础构造一个子 SID❷。随后在 *SYSTEM* 安全上下文中执行注册操作，因为该操作要求启用 `SeTcbPrivilege`。使用 `Add-NtSidName -Register` 时，必须先注册域 SID，再注册其下属名称映射❸。接着通过 LSA 策略查询接口确认映射结果❹，最后按相反顺序注销子 SID 和域 SID，清理本例添加的映射❺。

至此，我们已经介绍了 LSA 策略对象及其管理接口。接下来转向本地存储层，了解 SAM 与 SECURITY 配置单元如何保存账户和安全策略数据，以及这些数据与前面介绍的远程服务接口之间的关系。

### SAM 和 SECURITY 数据库

前面介绍了如何通过 SAMR 和 LSA 策略接口访问账户与安全策略信息。这些服务接口只公开经过授权的管理操作；底层数据则由 Windows 保存在受保护的注册表配置单元中。了解其本地存储结构，有助于理解账户记录、策略数据和凭据验证材料之间的关系。不过，直接读取注册表配置单元属于低层系统管理与取证操作，可能接触到高度敏感的凭据材料，不能将其视为常规账户管理方式。

警告

*SAM 和 SECURITY 配置单元的注册表结构属于 Windows 内部实现细节，并非供应用程序直接访问的稳定接口。其内部格式可能随 Windows 版本和安全更新而变化，因此本节的结构说明只适用于相应的实验环境。直接访问这些位置可能暴露密码验证材料和其他敏感数据；应仅在隔离的实验或经授权的取证环境中进行，并遵循组织的凭据保护要求。安全产品也可能将此类访问行为视为高风险操作。*

#### 通过注册表访问 SAM 数据库

SAM 数据库存储在注册表的 `HKEY_LOCAL_MACHINE\SAM` 配置单元中（内核对象路径为 `\REGISTRY\MACHINE\SAM`）。该配置单元受到严格保护，常规访问通常仅允许系统级主体读取或修改。虽然可以在授权实验中使用 *SYSTEM* 身份访问这些注册表项，但本节示例将展示 Windows 备份特权如何影响注册表读取访问检查。

在受控实验环境中，管理员可以启用 `SeBackupPrivilege`，并通过支持备份语义的访问方式读取受保护的注册表数据。该特权并不是普通的 DACL 授权，也不意味着对注册表的所有操作都不受限制；它允许调用者在满足备份访问规则时绕过相应的读取访问检查。代码清单 10-21 使用 NtObjectManager 的注册表驱动器提供程序演示这一机制。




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

SAM 将每个本地用户的账户记录保存在对应的注册表子键中，子键名称是该用户 RID 的十六进制表示。例如，内置 *Administrator* 账户的 RID 固定为十进制 500，转换为十六进制就是 `0x1F4`，因此对应的子键名称为 `000001F4`❶。其他用户则使用各自的 RID。

该子键包含若干二进制值❷。示例中主要展示了三个字段：`F` 保存固定长度的账户数据；`V` 保存用户名、安全描述符等可变长度属性；`SupplementalCredentials` 用于保存额外的凭据材料。它们是 SAM 内部账户记录的不同组成部分，不能将 `SupplementalCredentials` 简单理解为某一种特定登录方式或单一凭据格式。

`V` 值采用带有索引信息的可变长度数据布局。索引表中的条目描述各属性在数据缓冲区中的位置和长度，后续解析器据此定位相应字段。以下列出本例涉及的几个属性索引：

**索引 0**：用户对象的安全描述符❸。

**索引 1**：用户名❹。

**索引 13**：LM 密码验证材料❺。

**索引 14**：NT 密码验证材料❻。

这些字段并不是直接以可读的明文形式保存。SAM 会使用由系统启动密钥和密码加密密钥等材料构成的保护机制，保护账户密码验证数据。不同 Windows 版本及数据格式可能采用不同的加密封装，例如旧格式使用 RC4，较新的格式则使用 AES。这里需要区分：NT 哈希是由密码派生的验证值；注册表中保存的则是经过额外保护的哈希数据。下面原书通过代码示例说明这些保护层次之间的关系。

##### 提取SysKey

早期 Windows NT 版本对 SAM 中密码验证材料的保护方式较为简单。自 Windows 2000 起，系统引入了额外的系统级密钥材料，通常称为 *Boot Key* 或 *System Key*。它由 `SYSTEM` 注册表配置单元中的数据派生，用于保护 SAM 数据库中的密码加密密钥，也参与保护 SECURITY 配置单元中的部分 LSA Secret 数据。这里的 Boot Key 不是用户密码，也不是用于登录认证的会话密钥。

要理解 SAM 中密码验证材料的保护结构，首先需要认识 Boot Key 的来源。代码清单 10-23 展示了原书如何从 `SYSTEM` 配置单元中的相关数据重建该密钥。这里关注的是系统密钥在不同存储区域之间的保护关系，而不是把这段脚本当作日常账户管理工具。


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

Boot Key 的组成数据分散保存在 `SYSTEM\CurrentControlSet\Control\Lsa` 下的多个注册表子键中❶。相关字节并不直接存放在普通注册表值里，而是编码在这些键的类信息中。示例通过读取键的 `ClassName` 并将十六进制文本转换为字节，取得各部分数据❷。

取得各部分字节后，还需要按照 Windows 使用的固定置换顺序重新排列，才能得到最终的 Boot Key❸。代码清单 10-23 的输出展示了当前实验系统上的结果❹。Boot Key 是每台系统各自的保护材料，因此不同计算机上的值通常不同。

值得注意的是，读取 `SYSTEM` 配置单元中的部分 Boot Key 组成数据，与读取受保护的 SAM 或 SECURITY 配置单元并不是同一权限问题。若攻击者能够在没有足够授权的情况下取得相关注册表配置单元文件，就可能削弱这些数据之间原本预期的隔离效果。因此，保护系统备份、注册表配置单元文件及其副本，与保护在线注册表访问同样重要。

##### 解密密码加密密钥

Boot Key 本身并不直接用于逐个加密每个用户的密码哈希。SAM 数据库还保存一个密码加密密钥（Password Encryption Key，PEK）；Boot Key 用于保护该密钥，而 PEK 再用于保护账户记录中的密码验证材料。代码清单 10-24 展示原书如何识别 `F` 值中的 PEK 相关数据，并根据记录的格式选择相应处理路径。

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

首先读取 SAM 账户域对象的 `F` 值❶。示例随后从特定偏移位置解析 PEK 保护数据❷，其中包含格式标识、数据长度及加密内容。该布局属于 SAM 的内部数据格式，偏移量和字段解释可能随 Windows 版本或格式变化；不能把 `0x68` 当作稳定的公开 API 偏移。解析出格式后，代码再选择对应的解密分支❸。

让我们来看一下解密函数。代码清单 10-25 展示了如何使用 RC4 解密密码。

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

本例首先定义若干辅助函数，其中 `Get-MD5Hash` 用于计算 MD5 摘要❶。随后进入旧格式的 RC4 处理分支❷。传入的 `$Data` 是从 SAM 账户域对象的固定属性数据中解析出的 PEK 保护结构。这里的 MD5 和 RC4 属于历史数据格式的组成部分，不应被理解为现代密码存储建议。

该分支将数据中的固定字段、系统密钥及格式定义的常量组合起来，生成 RC4 所需的密钥材料❸。需要注意，示例中的常量是旧版 SAM 数据格式的一部分；它们不是用户密码，也不是可以单独用于登录的密钥。

组合后的数据经过 MD5 运算，生成 RC4 分支使用的密钥材料；随后示例解密相应的数据区❹。解密结果包含 PEK 以及用于检查结果一致性的摘要值。代码将计算出的摘要与记录中的值比较❺，以判断解析和解密是否成功。该校验只用于验证这一步数据处理是否一致，不代表对用户身份进行了认证。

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

接下来定义 AES 格式的处理函数。该格式使用 Boot Key 作为保护密钥❷，并从数据头部解析初始化向量（IV）❸；加密数据及其长度信息随后用于确定需要处理的缓冲区范围。这里展示的是特定 SAM 数据格式的解析方式，而不是通用 AES 文件解密流程。

与旧格式分支一样，数据中还包含用于验证解密结果的校验材料。示例先处理这部分数据❹，再计算 PEK 的 SHA-256 摘要并进行比较❺。校验通过说明读取到的数据符合预期格式并且解密结果一致；它并不说明 PEK 可用于验证某个特定用户。

在代码清单 10-27中，我们使用 `Unprotect-PasswordEncryptionKey` 函数来解密密码密钥。

```
PS> Unprotect-PasswordEncryptionKey | Out-HexDump
E1 59 B0 6A 50 D9 CA BE C7 EA 6D C5 76 C3 7A C5
```

*代码清单 10-27：测试密码加密密钥解密*

不同系统上的 PEK 值各不相同。此处示例中的 PEK 长度为 16 字节；应将其理解为所讨论数据格式的特征，而不是所有 Windows 版本和未来格式都必须遵循的公开接口承诺。

##### 解密密码哈希

取得 PEK 后，才具备继续处理用户记录中受保护密码验证材料所需的密钥。代码清单 10-22 中的 `V` 值索引指向相应用户记录的数据，而代码清单 10-28 则根据该记录中的格式标识选择处理方式。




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

`Unprotect-PasswordHash` 接收 PEK、用户记录中的受保护数据、账户 RID 和数据类型。类型字段用于区分不同的密码验证材料，例如 LM 与 NT 密码哈希。RID 参与旧格式的保护过程，因此解析账户记录时必须使用该账户自身的 RID，不能将其他账户的 RID 代入。

用户记录中的数据头部包含其保护格式标识。示例涵盖 RC4 和 AES 两种历史格式；PEK 的保护格式与单个用户哈希字段的保护格式并不一定相同。因此，不能根据 PEK 使用的算法推断所有用户记录都采用同一种算法。Windows 可以在更新账户数据时逐步使用较新的保护格式，而旧记录可能仍保留原有格式。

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

首先检查记录长度❶。如果数据不足以包含相应的旧格式结构，示例就将其视为没有可处理的哈希材料。现代 Windows 默认通常不再保存 LM 哈希，因此示例中对应字段为空。这里的空结果表示该记录没有提供可用的 LM 哈希数据，并不是解密失败后得到的“空密码”。

假设存在要解密的哈希，我们随后需要根据要解密的哈希类型构造一个 IV 字符串 ❷。除了 LM 和 NT 哈希之外，LSA 还可以解密其他几种哈希类型，例如密码历史记录，它存储以前的密码哈希，以防止用户改回旧密码。

该分支将 PEK、账户 RID 的字节表示及与数据类型对应的固定常量组合起来，再通过 MD5 派生 RC4 密钥❸。随后使用该密钥处理相应的加密数据区❹。这里 RID 的作用是将保护材料与具体账户记录关联起来；它本身不是密码，也不能单独用于身份验证。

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

AES 格式的数据头部包含加密内容长度❶。若长度为零，示例将该字段视为没有可用的哈希数据；否则，便从记录中解析 IV❷，并使用 PEK 处理后续加密内容❸。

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

本例中的账户没有可用的 LM 哈希材料，因此对应处理结果为空❶。NT 哈希字段则得到一个 16 字节的验证值❷。这里展示的是数据结构解析后的中间结果；在继续理解后续保护层之前，不应把它误认为已经可以直接使用的明文密码。

##### 去混淆密码哈希

即使 PEK 保护层已经处理完成，得到的数据仍不是最终的 NT 哈希。该格式还保留了一层基于 RID 派生 DES 密钥的保护。这一层源自早期 Windows NT 的哈希保护设计；后续版本在其外部增加了 Boot Key 和 PEK 等保护层。因此，RC4 或 AES 处理只是移除外层保护，不能直接将中间数据当作最终的密码哈希。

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

这一步根据账户 RID 派生两把 DES 密钥。每把 DES 密钥实际包含 56 位有效密钥材料，另有 8 个奇偶校验位组成 64 位密钥表示。代码将 RID 的字节按指定顺序拆分为两组，再为每组补入奇数校验位。这里的 RID 不是随机数，而是账户 SID 的最后一个组成部分；不同账户使用不同 RID，因此派生出的 DES 密钥也不同。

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

这里定义的 DES 解密函数采用电子密码本（ECB）模式，并关闭填充处理。随后，哈希数据的两个 8 字节块分别使用前面派生的两把 DES 密钥处理，再拼接为 16 字节结果。DES 已不适合现代密码保护；本节讨论它只是为了说明历史 SAM 数据格式如何沿用早期 NT 哈希保护结构。

最后，我们可以解密密码哈希并将其与真实值进行比较，如代码清单 10-34所示。



```
PS> Unprotect-PasswordHashDES -Hash $nt_dec -Rid 500 | Out-HexDump
51 1A 3B 26 2C B6 D9 32 0E 9E B8 43 15 8D 85 22

PS> Get-MD4Hash -String "adminpwd" | Out-HexDump
51 1A 3B 26 2C B6 D9 32 0E 9E B8 43 15 8D 85 22
```


*代码清单 10-34：验证NT哈希*

如果前面的解析和解密过程正确，最终得到的 NT 哈希应与示例密码按 NT 哈希算法计算出的结果一致。本例使用了一个仅供演示的弱密码，因此两者能够匹配。这个比较验证的是示例数据处理链是否得到预期结果；它不表示 NT 哈希是一种安全的现代密码存储方案。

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

这里不必逐项分析所有内部键，先关注与本章内容直接相关的几类数据。*Cache* 键❶保存缓存域登录所需的验证数据。当计算机暂时无法联系域控制器时，系统可以在满足条件的情况下使用这些缓存数据验证此前登录过的域用户。它们不是用户明文密码，也不是可直接用于访问网络服务的 Kerberos 票据；第 12 章将进一步介绍缓存域登录。

*SAM* 键❷是指向 SAM 配置单元相关位置的注册表链接，方便从 SECURITY 配置单元的视图中访问 SAM 数据。*Policy\\Accounts* 键❸保存 LSA 策略账户对象相关信息。*Policy* 下还有多种本地安全策略数据；例如，*PolAdtEv*❹和 *PolAdtLg*❺与系统审计配置有关，第 9 章已经介绍过这些内容。

策略对象的安全描述符保存在 *Policy\\SecDesc* 键❻中。LSA 需要持久化这些安全描述符，以便在系统重启后继续执行相应的对象访问控制。

最后，*Policy\\Secrets* 键❼保存 LSA Secret 对象的持久化数据。代码清单 10-36 将进一步查看其中的子项。这里展示的是内部存储结构，实际访问仍受系统安全边界和相应特权控制。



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

[代码清单 10-36 列出了 *Secrets* 下的 Secret 对象名称❶。这些名称与通过 LSA 策略接口打开 Secret 时使用的名称相对应。例如，列表中包含前面介绍过的 *DPAPI_SYSTEM*。

每个 Secret 子键又包含若干字段❷，用于保存当前值、旧值、更新时间以及安全描述符等信息。示例读取 `CurrVal` 下的数据，并以十六进制形式显示❸。这里看到的是注册表中的持久化表示，并不是 LSA 策略接口返回的明文 Secret 值。LSA 会对 Secret 数据进行额外保护；因此，两种接口呈现出的字节内容并不相同。其具体保护格式属于内部实现细节，可能随 Windows 版本变化。

### 实际示例

下面通过几个场景，将本章介绍的账户管理和 LSA 接口联系起来。示例用于理解权限边界与系统行为；执行前应确认目标是自己管理或明确获准测试的计算机。

#### RID 循环枚举

前面“名称查找与映射”一节介绍了 RID 枚举。它利用 LSA 名称查找接口，将一组候选 SID 映射为账户名称，从而识别目标域中存在的用户或组；这一过程不要求调用者拥有 SAMR 中用于枚举账户的权限。代码清单 10-37 展示了原书中的实现思路。该示例应仅在授权实验环境中使用，同时要注意目标系统的匿名访问限制、远程策略权限和审计配置都会影响结果。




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

函数接收目标服务器、域名称以及 RID 检查范围等参数❶。示例将范围默认设为 500 至 1499；这只是实验中选取的范围，并不能保证覆盖目标环境中的所有账户或组。

随后，脚本打开目标系统的 LSA 策略对象，并请求 `LookupNames` 访问权❷。它先将域名称解析为域 SID❸，再根据给定 RID 范围构造候选 SID，并批量查询对应名称❹。返回结果中的 `NameUse` 用于说明 SID 对应的对象类别；值为 `Unknown` 表示此次查找未能将该 SID 映射到已知名称❺。过滤这些结果后，就能看到成功解析的账户或组。

最后，示例连接到另一台实验计算机执行查询❻。是否能够成功取决于调用者是否能够建立远程连接、通过身份验证，并获得目标 LSA 策略对象所需的访问权。RID 枚举并不是绕过认证的方式，也不意味着任何经过身份验证的普通用户都能在所有 Windows 配置中执行此查询。

#### 强制更改用户密码

前面介绍 SAM 用户对象时，已经区分了 `ChangePassword` 和 `ForcePasswordChange`。后者允许获授权的管理主体在不知道旧密码的情况下重设账户密码。代码清单 10-38 展示了如何通过 SAMR 用户对象执行这一管理操作。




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

首先定义辅助函数，在指定服务器上连接 SAM、打开相应域，再以 `ForcePasswordChange` 访问权请求目标用户对象。如果用户对象的 DACL 没有向调用者授予该权限，打开操作就会失败。

随后，设置密码的函数通过控制台读取新密码，并以 `SecureString` 形式传递给用户对象的 `SetPassword` 方法。`Expired` 参数用于控制是否要求用户在后续登录时更改密码。这里演示的是管理员重设密码的管理路径，与要求用户提供旧密码的自助式密码更改不同。

我们可以通过以管理员身份运行代码清单 10-39中的脚本来测试密码设置函数。




```
PS> Set-UserPassword -Server $env:COMPUTERNAME "user"
New Password: *********
```


*代码清单 10-39：在当前计算机上设置用户密码*

本例中的调用者通过目标计算机上的本地管理员权限获得 `ForcePasswordChange`。对远程计算机执行相同操作时，必须使用远程服务器认可的身份进行连接，并且该身份需要在目标用户对象的安全描述符上获得相应权限。是否属于本地管理员只是常见的授权途径之一，真正决定操作能否执行的是目标对象授予的访问权及服务器端策略。

#### 提取所有本地用户哈希

前面已经介绍了 SAM 账户记录中密码验证材料的存储结构及其保护层次。代码清单 10-40 将前述解析逻辑组合起来，对本地账户记录进行汇总。需要强调，输出是密码验证哈希，不是用户明文密码；取得这些材料会显著增加账户遭受离线猜测或凭据重用攻击的风险。此类检查只应在隔离实验或经授权的取证环境中进行，并应妥善保护输出数据。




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

第一个函数负责从单条用户记录中定位相应的密码验证字段❶。根据是否指定 `LmHash`，它选择 LM 或 NT 对应的数据索引和类型标识，再将数据交给前面介绍的格式处理函数。第二个函数则负责读取账户 RID、用户名及对应的验证材料，并整理成便于查看的结果对象❷。

示例先取得用于处理账户记录的 PEK❸，再枚举本地用户记录并逐条传入汇总函数❹。输出中的 LM 和 NT 字段分别代表不同类型的密码验证材料；空字段表示该账户记录没有提供相应数据，并不表示账户没有密码。请勿将这些哈希导出到普通日志、共享目录或未经保护的文件中。

### 总结

本章先回答「账户由谁管理」：本地账户由计算机自己的账户数据库管理，域账户由 AD 域管理；域林则组织一个或多个域及其共享的目录基础。随后用示例查看本地用户、组和 SID，并区分创建账户、加入组和改变账户状态这几种操作。能在管理工具里看到一个账户，并不代表它已通过身份验证或取得资源权限。

接着，本章转向 LSA 策略数据库，区分登录权利与系统特权，并介绍 LSA 账户对象、Secret 对象和受信任域对象。通过 SAMR 与 LSA 远程策略接口，可以在授权范围内查询或管理本地账户、账户权利、秘密和信任信息。这里还说明了 SAMR Group 与 Alias 的区别：Windows 管理工具中常见的本地组，通常对应 SAMR 的 Alias 对象。

本章最后介绍 SAM 与 SECURITY 配置单元的本地存储结构，解释账户记录、Boot Key、PEK、密码验证材料和 LSA Secrets 之间的关系，并通过示例说明这些内部数据如何受到额外保护。注册表结构属于 Windows 内部实现细节；理解其组织方式有助于理解安全体系，但直接访问其中的凭据材料不应成为常规管理方式。

下一章将从本地账户与策略转向 Active Directory，介绍域目录如何保存用户、组、计算机和信任关系，以及目录对象如何通过 LDAP 等协议提供访问。

## 第 11 章 Active Directory

上一章介绍了本地域中的身份验证配置。本章将转向企业网络域，说明 Active Directory 如何存储域中的用户和组配置。我们会先使用 PowerShell 检查域配置，并枚举其中的信任关系、用户和组；随后再分析 Active Directory 的内部结构，以及如何通过网络访问目录中的原始信息。

了解 Active Directory 的结构后，我们还会进一步考察 Windows 如何控制对这些信息的读取和修改。与 Windows 的许多其他组件一样，Active Directory 使用安全描述符定义访问权限，并据此允许或拒绝访问。

### Active Directory 简史

在 Windows 2000 之前，Windows NT 企业网络域使用域控制器上的 SAM 数据库维护域用户和组。域成员通过 Netlogon 相关机制与域控制器协作完成域身份验证，传统 NTLM 认证依赖基于 MD4 的 NT 密码哈希。管理员可以通过上一章介绍的 SAM 远程管理接口维护域账户。

Windows 2000 引入 Active Directory 目录服务，并将 Kerberos 纳入 Windows 域身份验证体系，改变了域账户的存储、查询和认证方式。Netlogon 并没有因此被淘汰：它仍负责域控制器定位、机器安全通道及适用的传递认证等任务。Kerberos 与 Netlogon 在现代域环境中承担不同职责，不能简单理解为新旧协议之间的替代关系。

与传统 SAM 账户数据库相比，Active Directory 是通用目录服务，能够存储多种类型的目录对象及其属性。除了用户、组和计算机账户，目录还可以保存组织单位、站点、服务连接点及其他应用程序对象。管理员可以扩展目录架构，为对象增加适用的属性和类定义；也可以通过对象的安全描述符，将特定目录对象或属性的管理职责委派给不同主体。目录中保存的信息可以参与应用程序的授权决策，但目录属性本身并不会自动转化为 Windows 访问令牌中的权限。

Active Directory 数据库保存在域控制器本地，客户端和管理工具通常通过轻量级目录访问协议（Lightweight Directory Access Protocol，LDAP）查询和修改目录对象。LDAP 通常使用 TCP 389；启用 LDAP over TLS（LDAPS）时通常使用 TCP 636。域控制器之间的目录复制则使用其他专门协议和机制，不能把 LDAP 查询与 AD 复制视为同一操作。

LDAP 的设计受到 X.500 目录服务模型的影响。X.500 定义了目录信息树、对象名称及目录访问等概念；LDAP 提供了更轻量的网络访问协议。X.509 证书格式也与 X.500 命名和目录概念有历史联系，但证书编码与 LDAP 目录查询是不同的技术。


### 探索 Active Directory 域与 PowerShell

让我们从域配置的高层概览开始探索 Active Directory。图 11-1 展示了一个示例林（当然，你的配置可能有所不同）。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-1.webp)

图 11-1：一个 Windows 林示例

为了探索这个林，我们将运行各种 PowerShell 命令来枚举其域、用户、组和设备。如果你想跟着操作，可以在附录 A 中找到类似域配置的设置说明。

#### 远程服务器管理工具

Windows 提供的 Active Directory PowerShell 模块封装了常见的目录管理操作，例如查询林、域、用户、组和计算机对象。该模块包含在远程服务器管理工具（Remote Server Administration Tools，RSAT）的 AD DS 与 AD LDS 工具功能中。域控制器通常已安装相应管理工具；管理工作站则可以按需安装 RSAT，不必为了运行这些命令而将客户端提升为域控制器。

运行本章示例前，需要确认系统已安装 Active Directory PowerShell 模块。较新的 Windows 客户端版本可通过“可选功能”安装 RSAT；较旧版本的安装方式则可能不同。代码清单 11-1 使用 Windows Capability 接口查找并安装 AD DS 与 AD LDS 管理工具。实际可用的功能名称和安装方式取决于 Windows 版本及系统更新状态。




```
PS> $cap_name = Get-WindowsCapability -Online |
Where-Object Name -Match 'Rsat.ActiveDirectory.DS-LDS.Tools'
PS> Add-WindowsCapability -Name $cap_name.Name -Online
```


*代码清单 11-1：安装远程服务器管理工具*

本节示例需要能够连接到 Active Directory 域，并使用具备相应目录读取权限的账户执行。可以在附录 A 所述的实验域中运行；如果计算机未加入域，也可以在已配置 DNS、网络连通性和适当凭据的情况下显式指定目标域控制器。

#### 基本林和域信息

首先收集当前连接环境中的林和域信息。代码清单 11-2 假定命令在示例林的根域 *mineral.local* 中执行，并使用当前登录凭据查询 Active Directory。若在多域或多林环境中操作，应留意命令实际连接的域控制器和查询范围。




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

首先，使用 `Get-ADForest` 获取当前林的信息❶。返回对象包含多个林级属性，其中 `Domains` 列出林中的域 DNS 名称❷；`GlobalCatalogs` 则列出承担全局编录（Global Catalog，GC）角色的域控制器❸。GC 保存本域的完整目录数据，以及林中其他域对象的部分属性集合，可用于林范围的目录搜索。

随后使用 `Get-ADDomain` 查询当前域的信息❹。示例选择了四个属性。`PDCEmulator` 表示当前域中承担 PDC 模拟器操作主机角色的域控制器。传统 Windows NT 域曾采用主域控制器和备份域控制器模型；Active Directory 则允许多个域控制器共同处理目录读写和身份验证请求，不再依赖单一 PDC 作为唯一权威数据库。

不过，PDC 模拟器仍承担若干重要职责。例如，域控制器在处理密码验证失败时，可以联系 PDC 模拟器检查密码是否刚刚发生更改；密码更改也会触发向 PDC 模拟器的优先复制通知。因此，PDC 模拟器对密码相关操作具有特殊地位，但不能简单说所有密码更改都必须先在 PDC 模拟器上完成。它还承担时间同步、账户锁定处理和部分旧版客户端兼容等职责。

`DomainSID` 是该域中用户、组和计算机等安全主体 SID 的共同前缀，后面再附加各对象的 RID。它与第 10 章介绍的本地账户域 SID 具有相同的 SID 结构，但作用范围是整个 AD 域。`DNSRoot` 和 `NetBIOSName` 分别表示域的 DNS 名称和 NetBIOS 名称；后者用于兼容传统 Windows 命名方式。

用户账户可以通过不同名称形式表示。用户主体名称（User Principal Name，UPN）通常采用 `alice@mineral.local` 的格式；传统的下级登录名（Down-Level Logon Name）则采用 `MINERAL\\alice` 的格式。两者是同一账户的不同登录名称表示方式，并不意味着账户在目录中有两份独立记录。实际登录时可使用哪种名称，取决于登录界面、认证协议及域配置。

随后使用 `Get-ADDomainController` 列出当前域中的域控制器❺。本例只返回 `PRIMARYDC`。域控制器为域目录和身份验证服务提供支持；一个域可以部署多台域控制器，以提高可用性并分担请求。

`Get-ADTrust` 可用于查询当前域对象所记录的信任关系❻。本例显示两个双向信任。`Uplevel` 表示对端是基于 Active Directory 的 Windows 域；`Downlevel` 则表示传统 Windows NT 域类型。`Direction` 是从当前查询域的角度解释的信任方向，`TrustType` 表示信任类别。单凭这两个字段不能完整判断父子域、快捷、外部或林信任的所有属性；查询当前域的信任对象，也不等于已经枚举整个林中的全部认证路径。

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

[`Get-ADUser`](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduser) 查询的是目录中的用户对象，而 `Get-LocalUser` 查询的是本机账户。已知账户的标识时，可用 `-Identity` 查一个对象；需要找一批对象时，才用 `-Filter` 或 `-LDAPFilter`。代码清单 11-3 使用 `-Filter *` 请求当前范围内的所有用户；实际管理中，通常把查询基点限定到相关容器或 OU，再按条件筛选。

输出显示 `SamAccountName`、账户启用状态和 SID。域用户 SID 通常以当前域的 `DomainSID` 为前缀，最后的 RID 用于区分域内对象。需要注意，默认的 `Get-ADUser` 输出属性有限；如需其他属性，应显式使用 `-Properties` 请求。

Active Directory 不会以可供 LDAP 客户端直接读取的明文属性保存用户密码。域账户的密码验证材料由目录服务以受保护的形式维护，并通过受限的认证与复制机制处理。拥有普通目录读取权限，并不意味着可以读取这些密码验证材料；但具有足够目录复制权限或能够访问域控制器备份的主体，可能获得高度敏感的凭据数据。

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

输出同时包含 *BUILTIN* 域中的组（例如 *BUILTIN\\Administrators*）和当前 AD 域中的组（例如 *Enterprise Admins*）。可以通过 SID 前缀区分它们：本例的域 SID 前缀为 `S-1-5-21-1195776225-522706947-2538775957`；而 BUILTIN 组使用固定的 `S-1-5-32` 前缀。

域目录的 `Builtin` 容器保存[内置本地组（Builtin Local）](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups)。它们是目录对象，成员关系由该域的目录维护，在同一域的域控制器之间复制。成员计算机各自的本地内置组则由本机管理。即使两边的组都叫 `Administrators`，也使用相同的内置组 SID，仍不能据此断定它们有相同成员。某个组是否出现在令牌中，还取决于登录使用的账户、组作用域及目标计算机。

AD 安全组具有三种常见作用域：全局、通用和域本地。它们主要规定组成员可以来自哪些账户范围，以及组可以在哪些资源域中用于授权；作用域并不决定 LDAP 客户端能否查询该组对象。

- **全局组（Global）**：通常包含同一域中的用户、计算机和全局组，可用于对其他受信任域中的资源进行授权。
- **通用组（Universal）**：可以包含林中不同域的账户、全局组和通用组，适用于林内及满足信任条件的跨林授权。其成员关系信息会参与全局编录相关处理。
- **域本地组（Domain Local）**：可以包含适用信任范围内的账户及其他组，主要用于授权本域中的资源。

这些规则决定成员关系和授权范围，但不应将组作用域理解为资源访问权限本身。最终访问仍由目标资源的 ACL、访问令牌和请求权限共同决定。SAMR 的 Group 与 Alias 对象是另一套管理接口中的对象类型，不应与 AD 的三种组作用域直接一一对应。

以默认的 *Enterprise Admins* 和 *Domain Admins* 为例。*Enterprise Admins* 定义在林根域中，默认采用通用作用域，主要用于林级管理。其成员关系受通用组规则约束；它在默认安全配置下拥有广泛的林级管理权限，但具体操作仍受目录对象 ACL、委派设置和安全保护机制约束。

*Domain Admins* 则是每个域各自维护的全局安全组。其成员必须符合全局组的成员规则，默认情况下在所属域内拥有重要的管理能力。其他域可以在适用的信任与授权场景中引用该组，但不能因此认为它在其他域自动具有同等的管理员权限。需要区分组成员资格、默认权限分配和目标资源上的实际有效权限。

在 SAMR 接口中，域本地组通常以 Alias 对象表示，而全局组和通用组则以 Group 对象表示。这种划分与前一章本地 SAM 中 Group 和 Alias 的区别有关，但 AD 目录本身的组作用域语义更丰富。SAMR Group 的成员操作使用域内 RID 表示成员，因此不能简单通过这组接口完成所有跨域通用组成员管理。管理 Active Directory 组时，应优先使用 AD 管理接口，例如 Active Directory PowerShell 模块或 LDAP，而不是把 SAMR 当作完整的 AD 组管理接口。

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

参考：[MS-NRPC：Pass-Through Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/70697480-f285-4836-9ca7-7bb52f18c6af)、[Active Directory domain join permissions](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/active-directory-domain-join-permissions)、[KB5008383：Active Directory permissions updates](https://support.microsoft.com/help/5008383)、[KB5020276：Netjoin domain join hardening changes](https://support.microsoft.com/en-us/servicing/os/windows/2022/10/kb5020276-netjoin-domain-join-hardening-changes)、[计算机账户重用相关错误](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/failure-when-you-use-an-existing-computer-account-to-join-a-domain)、[机器账户密码更新策略](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/domain-member-disable-machine-account-password-changes)。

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

**搜索范围、过滤条件与返回属性是三个不同的维度。** 搜索基点（Search Base）确定从目录树中的哪个对象开始，搜索范围（Search Scope）确定检查该对象本身、直接子对象还是整个子树，过滤器（Filter）则决定哪些候选对象符合查询条件。请求属性列表只决定匹配对象返回哪些属性，并不会扩大搜索范围，也不会授予读取这些属性的权限。

LDAP 搜索通常使用三种范围：

| 范围 | 检查的对象 | 典型用途 |
| --- | --- | --- |
| Base | 仅搜索基点对象本身 | 读取 RootDSE、命名上下文根或已知 DN 对象 |
| One-Level | 仅搜索基点的直接子对象 | 枚举某个 OU 或容器的直接成员 |
| Subtree | 搜索基点及其所有后代对象 | 在一个域或 OU 子树中查找用户、计算机或组 |

例如，以 `OU=IT,DC=mineral,DC=local` 为搜索基点时，One-Level 可以列出 IT OU 的直接子对象；Subtree 则还会搜索其下级 OU 中的对象。若把搜索基点改为域根，Subtree 的范围就可能覆盖整个域的目录分支。搜索范围是查询语义，不是安全边界：即使某个对象位于搜索范围内，服务器仍会根据请求者的安全上下文和目录访问规则决定对象是否可见、属性是否可读。

LDAP 过滤器表达的是匹配条件。例如，`(&(objectCategory=person)(objectClass=user)(sAMAccountName=alice))` 表示查找同时满足这些条件的对象。但在 AD DS 中，过滤器并不能绕过属性访问控制：服务器通常要求调用者对候选对象的父对象具有 `List Contents` 权限，并要求调用者对参与过滤的属性具有相应的 `Read Property` 权限。若调用者无权读取某个属性，该属性在搜索过滤器求值和结果返回时通常都按“不存在”处理。因此，即使过滤器引用了某个属性，也不能借此读取其受保护的值，或可靠判断该属性是否设置了特定内容。

默认情况下，AD DS 只依据父对象上的 `List Contents` 权限决定其子对象是否可见。如果启用 `List Object` 模式，则在调用者没有父对象 `List Contents` 权限时，只有同时对目标对象及其父对象拥有 `List Object` 权限，目标对象才可见。该模式由 `dSHeuristics` 的相应字符控制，默认关闭。参见 [MS-ADTS：Checking Object Visibility](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/4a7705f7-c61e-4020-86a7-41a44fb233e5)。

请求返回属性与过滤条件中的属性都受属性级访问检查约束，但二者仍是不同的请求用途。特殊属性还可能要求额外权限，例如读取 `nTSecurityDescriptor` 的 DACL 信息需要 `READ_CONTROL`，读取 SACL 则需要 `ACCESS_SYSTEM_SECURITY`。因此，知道对象 DN、把属性写进过滤器或把属性列入返回列表，都不会自动获得读取权限。详细规则见 [MS-ADTS：Access Checks](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8271b44d-a755-4872-a762-1ac57152099d) 和 [MS-ADTS：Extended Access Checks](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e6685d31-5d87-42d0-8a5f-e55d337f47cd)。

因此，分析一次 LDAP 查询时，应分别记录：搜索基点、搜索范围、过滤器、请求返回的属性，以及实际返回的对象和属性。查询结果是服务器在当前连接身份、目录副本和请求条件下返回的数据，不是目录中全部数据的清单，也不能单独证明请求者拥有修改对象或执行其他目录操作的权限。

![LDAP 搜索范围、对象可见性与属性访问检查](./image/diagrams/ad-ldap-search-access-check.svg)

*补充示意图：AD DS 在确定候选对象后，还会检查对象可见性和属性读取权限；不可读取的属性值在过滤器求值和结果返回中通常按不存在处理。*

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

这里需要区分三个层次：`classSchema` 对象定义一种对象类，`attributeSchema` 对象定义一种属性；目录中的实际用户、组或计算机对象则是这些类定义的实例。对象的 `objectClass` 是多值属性，记录其类层次中的类；这些类共同决定对象允许具有哪些属性。属性值保存在对象实例上，而不是保存在 `classSchema` 定义中。换言之，架构描述“对象可以是什么、可以有哪些属性”，对象实例才保存具体的目录数据。

对象类可通过 `subClassOf` 形成继承关系，并可通过辅助类扩展属性集合。因此，判断某个实例是否允许包含某属性，不能只查看最具体类的 `mayContain` 或 `mustContain`：还要考虑父类继承、辅助类，以及系统维护的属性列表。`mustContain` 表示创建或维护对象时必须满足的架构要求；它并不意味着该属性对所有用户可读，也不意味着该属性只能由系统写入。属性能否读取或修改，还要结合属性自身定义、对象安全描述符和目录服务的额外规则判断。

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

目录对象的安全描述符存储于 `nTSecurityDescriptor`，可包含所有者、主组、DACL 和 SACL。DACL 中的 ACE 参与访问判定；SACL 可以包含用于审核的 ACE。能够读取对象的普通属性，并不等于能读取完整的安全描述符：读取所有者、主组或 DACL 通常需要 `READ_CONTROL`；读取 SACL 需要相应的系统安全访问权和特权。LDAP 的 Security Descriptor Flags 控制只指定要返回哪些部分，不会授予读取这些部分的权限。

安全描述符保护的是目录对象及其访问操作，但目录服务还支持更细粒度的授权。一个对象的 DACL 可以包含普通 ACE，也可以包含对象特定 ACE；后者通过 GUID 将访问权限定到特定属性、属性集、子对象类或控制访问权。因而，“能读取对象”与“能读取对象的每个属性”不是同一结论，“能读取属性”也不意味着可以写入该属性。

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

**目录对象的 ACE 继承需要同时考虑父对象、目标对象类型和继承标志。** 父对象上的 ACE 可以通过 `OBJECT_INHERIT_ACE`、`CONTAINER_INHERIT_ACE` 等标志传递到适用的子对象；目录服务还会根据对象类和对象特定 ACE 中的 `InheritedObjectType` 判断该规则是否适用于当前子对象类型。`ObjectType` 则限定 ACE 所授予或拒绝的访问权对象，例如某个属性或子对象类。两种 GUID 作用不同：前者限定访问权针对什么，后者限定继承到哪类对象。

继承标志还决定 ACE 在当前对象上是否立即生效，或仅作为后代对象的继承模板。`INHERIT_ONLY_ACE` 表示该 ACE 不作用于当前对象；`NO_PROPAGATE_INHERIT_ACE` 限制继承继续向更深层级传播。对象的 DACL 保护标志（`SE_DACL_PROTECTED`，在管理界面中常显示为“禁用继承”）则阻止父对象的可继承 ACE 自动合并到该对象。保护 DACL 不会删除对象上已有的显式 ACE，也不意味着对象不再执行访问检查。

因此，检查某个 OU 或用户对象的权限时，不能只看该对象当前显示的 ACE 列表。还应区分显式 ACE 与继承 ACE，确认 ACE 的继承来源、适用对象类、访问权 GUID、是否为 inherit-only，以及目标对象是否启用了 DACL 保护。父 OU 上一条允许写入属性的 ACE，只有在继承范围和对象类型均匹配时，才会对下级对象产生相应效果。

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

本节建立在第 2 卷第 4、5、7 章介绍的访问令牌、安全描述符和访问检查算法之上。AD DS 沿用 Windows 的 SID、DACL、ACE 与访问掩码模型，同时增加目录服务专用的访问权类别，以及由架构 GUID 标识的属性、属性集和子对象类范围。理解普通访问检查的输入和 ACE 匹配过程后，再看 AD 的对象类型树与扩展权利，就不会把目录服务权限误认为一套与 Windows 安全模型无关的独立机制。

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

例如，人事 OU 中有一条允许 HR Readers 读取用户对象 telephoneNumber 属性的规则。其语义可以描述为：受托主体是 HR Readers，访问权类别是 Read Property，ObjectType 对应 telephoneNumber 属性的 schemaIDGUID，InheritedObjectType 对应 user 类的 schemaIDGUID，并具有适当的继承范围。此例仅用于解释字段含义，不是可以直接应用的配置；实际继承结果与其他 ACE 仍需检查。

**属性集与服务器约束**

属性集将若干属性组织成共同的授权范围。相关属性定义可以关联属性集 GUID；服务器可以依据适用的属性和属性集规则检查具体属性操作。授予某一属性的访问权与授予整个属性集的访问权并不等价。

DACL 检查通过也不意味着 LDAP 操作一定成功。目录服务器还要处理对象架构、必需属性、语法、值约束和具体操作的额外安全规则。验证写入与普通属性写入的区别，正体现在服务器对操作语义的额外要求上。

阅读目录对象权限时，先确认操作、目标对象及其类，再识别 ACE 的访问掩码、GUID 类型、受托主体与继承状态。不要仅依据工具显示的友好名称推断最终权限。

还要区分**查询可见性、属性读取权和目录修改权**。LDAP 搜索返回某个对象，说明该对象在本次搜索中对调用者可见；返回某个属性值，说明服务器允许本次读取该属性。两者都不能证明调用者拥有 `WriteProperty`、`CreateChild`、`DeleteChild`、`WriteDacl` 或控制访问权。反过来，调用者可能知道对象的 DN，却因缺少 List 或 ListObject 等权限而无法通过父对象枚举发现它；这也不代表对象不存在。

目录服务器对一次操作的处理不仅包括 DACL 访问检查，还可能包括架构约束、属性语法和值检查、对象状态限制，以及针对特定操作的附加安全规则。例如，读取 `unicodePwd` 不会因为普通 `ReadProperty` ACE 而变得可行；密码修改使用专门的控制访问权和密码操作规则。由此可见，LDAP 查询结果反映的是一次具体请求的结果，而不是对目录对象全部有效权限的完整报告。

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

当我们运行访问检查时，可以看到拒绝 ACE 已从 `pwdLastSet` 属性中移除了 `ReadProp` 访问权限 ❸。集合中的其他属性仍保留其 `ReadProp` 访问权限。对象类型树中的属性集节点代表对该组属性的整体检查；由于其中有一个成员属性不可读，该节点不会被报告为整体具有 `ReadProp` 权限。这不表示属性集中的所有属性都被拒绝，实际读取其他未受拒绝 ACE 影响的属性仍可成功。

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

使用 `IsControl` 属性，我们过滤输出，使其仅包含名称中包含 password 的控制访问权限。如果扩展权限上的 `validAccesses` 属性设置为 `ControlAccess`，则 `IsControl` 属性为 true。结果包括两个常用的控制访问权限：`User-Change-Password` 和 `User-Force-Change-Password`。它们分别控制密码更改与密码重置操作；这两种操作都通过目录服务专门处理的密码属性更新完成，不能用普通的 `WriteProp` 权限替代。相关定义见 [User-Change-Password](https://learn.microsoft.com/en-us/windows/win32/adschema/r-user-change-password) 和 [User-Force-Change-Password](https://learn.microsoft.com/en-us/windows/win32/adschema/r-user-force-change-password)。

这两个权限对应不同的密码操作。`User-Change-Password` 用于密码更改：被修改账户的调用者必须拥有该对象上的此控制访问权，并在操作中提供当前密码。`User-Force-Change-Password` 用于密码重置：调用者必须在目标账户对象上拥有此控制访问权，操作不要求提供目标账户的旧密码。两者不能互相替代，也不能仅凭拥有其中一个权限就认定密码操作必然成功；目录服务器还会检查密码编码、密码策略及其他适用约束。它们与第 10 章介绍的 SAM 用户访问权限 `ChangePassword` 和 `ForcePasswordChange` 在用途上相对应。

为了举例说明目录服务器如何检查控制访问权限，假设管理员需要重置另一个用户的密码。代码清单 11-35 将展示服务器所需的控制访问权检查。




```
❶ PS> $sd = New-NtSecurityDescriptor -Type DirectoryService -Owner "SY" 
-Group "SY"
PS> $right = Get-DsExtendedRight -Name 'User-Force-Change-Password'
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type AllowedObject
-Access ControlAccess -ObjectType $right.RightsId
❷ PS> $user = Get-DsSchemaClass user
PS> $obj_tree = New-ObjectTypeTree -SchemaObject $user
PS> Add-ObjectTypeTree -Tree $obj_tree -SchemaObject $right
❸ PS> $change = Get-DsExtendedRight -Name 'User-Change-Password'
PS> Add-ObjectTypeTree -Tree $obj_tree -SchemaObject $change
❹ PS> Get-NtGrantedAccess $sd -ObjectType $obj_tree -ResultList -PassResult |
Format-Table Status, SpecificGrantedAccess, Name
              Status SpecificGrantedAccess Name
              ------ --------------------- ----
STATUS_ACCESS_DENIED                  None user
      STATUS_SUCCESS         ControlAccess User-Force-Change-Password
STATUS_ACCESS_DENIED                  None User-Change-Password
```


*代码清单 11-35：检查 User-Force-Change-Password 控制访问权限*

首先，我们创建一个新的安全描述符，获取 `User-Force-Change-Password` 控制访问权，并向安全描述符中添加一个 ACE，授予该权限❶。接下来，我们查询用户架构类，并使用它构建对象类型树❷。为了对比，我们还将 `User-Change-Password` 控制访问权加入树中❸。

执行访问检查后❹，可以看到该安全描述符授予了 `User-Force-Change-Password`，但没有授予 `User-Change-Password`。这符合管理员重置其他用户密码的授权模型。此处展示的是访问权匹配，不是完整的密码重置过程；实际操作仍须满足 LDAP 密码修改格式、连接保护要求和域密码策略等条件。

与其他类型的访问一样，安全描述符可以通过非对象ACE或在对象类上授予ControlAccess权限。从访问检查的角度来看，ControlAccess获得控制访问权限；目录服务器不一定知道其中的区别。管理员也可以扩展控制访问权限列表，尽管这通常需要第三方应用程序来检查该权限，因为目录服务器不会知道它。

#### 分析写入验证访问权限

最后讨论验证写入（Validated Write）。它与扩展权利、属性集一样可以通过 controlAccessRight 对象表达相关定义，但验证写入使用 SELF 类别的访问掩码。该操作还要求目录服务器实施额外的语义验证；创建自定义权利定义并不会让服务器自动实现新的验证逻辑。代码清单 11-36 通过 IsValidatedWrite 属性列出相应定义。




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

验证写入（Validated Write）允许调用者在没有普通 `WriteProperty` 权限的情况下，执行目录服务明确支持的特定属性更新；服务器会在写入前执行该权利对应的语义验证。它不是对任意属性开放的通用写入权限，也不能通过自行创建一个 `controlAccessRight` 对象来增加新的验证写入行为。

例如，组对象的 `member` 属性保存组成员的 DN。拥有该属性 `WriteProperty` 权限的主体可以在其他约束允许的范围内修改成员列表；而仅拥有组对象 `Self-Membership` 验证写入权的调用者，只能将代表自己的用户对象 DN 添加到组中，或从组中移除自己的 DN，不能借此添加或删除其他成员。服务器会将提交的值与当前调用者对应的用户对象进行匹配，并拒绝不符合该规则的修改。

这里的 `Self` 是访问掩码中的验证写入权限类别（`RIGHT_DS_WRITE_PROPERTY_EXTENDED`），与 ACE 中可能出现的 `SELF` 安全主体 SID 是两个不同概念。前者表示请求执行某种受验证约束的写入操作；后者用于在适用的目录对象安全描述符中代表对象自身对应的安全主体。分析 ACE 时必须分别识别访问掩码和 Trustee SID，不能因名称相似而混淆。

验证写入的可用范围由 AD DS 预定义的权利及对应服务器逻辑决定。`Self-Membership` 是其中一个例子；其他验证写入还可以约束计算机对象的 DNS 主机名或 SPN 等属性。具体可写属性、允许值及验证条件由 MS-ADTS 定义，而不是由架构中的普通属性语法单独决定。参见 [MS-ADTS：Validated Writes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/20504d60-43ec-458f-bc7a-754eb64446df) 和 [MS-ADTS：Member](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1dea6a2c-a692-427f-8571-68a8a5c7b735)。

我们不会为写入验证访问权限执行示例访问检查，因为它与代码清单 11-35中针对控制访问权限的检查相同；只需更改查询的扩展权限，并检查是否授予了Self访问权限。与ControlAccess一样，非对象ACE也可能授予Self访问权限，而无需针对写入验证访问权限的特定ACE。

请注意，管理员无法修改写入验证访问权限列表；这是因为目录服务器不知道如何强制执行该限制。第三方应用程序也无法实现此行为，因为其目的是限制可以对目录进行的更改。

#### 访问 SELF SID

ACE 中的 `SELF`（S-1-5-10）是一个占位 Trustee SID，表示安全主体对象自身所代表的安全主体。它不是请求者当前登录身份的别名，也不是安全描述符的 Owner SID。对 AD DS 安全主体对象 O 执行访问检查时，目录服务器在评估 O 的 `nTSecurityDescriptor` 之前，将其中 Trustee SID 为 `S-1-5-10` 的 ACE 替换为 O 的 `objectSid`。随后，替换后的 SID 才与请求者安全上下文中的用户 SID 和组 SID 进行匹配，以确定该 ACE 是否适用于请求者。这个替换以被访问对象为基准，不是把请求者 SID 填入 ACE。

`SELF` 只用于代表具有 `objectSid` 的安全主体对象自身，例如用户、组和计算机账户；它不是所有目录对象的通用占位符。`objectSid` 属性保存的是该安全主体的 SID，而不是当前请求者的 SID，也不等于该对象的 Owner SID。

代码清单 11-37 展示了如何提取计算机账户的 `objectSid`。

```
PS> $computer = Get-ADComputer -Identity $env:COMPUTERNAME
PS> $computer.SID.ToString()
S-1-5-21-1195776225-522706947-2538775957-1104

PS> Get-DsObjectSid -DistinguishedName $computer.DistinguishedName
Name              Sid
----              ---
MINERAL\GRAPHITE$ S-1-5-21-1195776225-522706947-2538775957-1104
```

*代码清单 11-37：获取计算机账户的 objectSid*

访问该属性有多种方式。最简单的方法是使用 `Get-ADComputer`、`Get-ADUser` 或 `Get-ADGroup` 命令，这些命令会自动提取 SID。在代码清单 11-37 中，我们获取了当前计算机账户的 SID。或者，使用 `Get-ADObject` 时也可以请求 `objectSid` 属性。

NtObjectManager 模块提供的 `Get-DsObjectSid` 命令也能完成此操作。该命令需要对象的完整可分辨名称，并返回可直接用于访问检查的 SID 对象。将目标对象的 SID 传递给 `Get-NtGrantedAccess` 的 `Principal` 参数，可以在本地访问检查示例中模拟 AD DS 对 `SELF` 的替换。`Principal` 是调用者显式提供的替换值；访问检查辅助函数不会自动查询目录对象。模拟 AD DS 对象访问时，应传入被访问对象的 `objectSid`，而不是默认传入当前调用者的用户 SID。

#### 执行额外的安全检查

在大多数情况下，访问检查过程基于分配给对象的安全描述符授予对目录的访问权限，但也有几个例外。例如，目录支持`SeRestorePrivilege`和`SeTakeOwnershipPrivilege`等特权，用于更改安全描述符的组件。让我们讨论一些额外的非标准检查。

##### 将工作站添加到域

`SeMachineAccountPrivilege`（Add workstations to domain）是用户权利，不是 DACL 中的 ACE，也不等同于 OU 上的 `CreateChild` 权限。在传统默认配置中，经过身份验证的用户可以使用这项权利创建数量受限的计算机账户。域加入时，如果目标计算机对象不存在，客户端会使用加入凭据执行 LDAP Add；调用者必须具有 `SeMachineAccountPrivilege`，或在目标 OU/容器上具有针对 `computer` 类的 `CreateChild` 权限。这是两条不同的授权路径：前者受域对象上的 `ms-DS-MachineAccountQuota` 配额限制，后者属于委派的目录对象创建权限，不受该配额限制。

`ms-DS-MachineAccountQuota` 属性位于域对象上，默认值为 10。通过用户权利路径创建计算机账户时，目录服务使用 `mS-DS-CreatorSID` 记录创建者 SID，并根据该属性统计由该安全主体创建的计算机对象数量。`mS-DS-CreatorSID` 是创建者标识，不是安全描述符中的 Owner SID；两者可以指向不同的安全主体。

SAMR 的 `SamrCreateUser2InDomain` 方法定义了更具体的计算机账户创建路径：当客户端没有目标容器的 `ACTRL_DS_CREATE_CHILD` 权限、请求创建工作站信任账户且令牌具有 `SE_MACHINE_ACCOUNT_NAME` 特权时，域控制器会检查配额。配额未超限时，服务器将调用者 SID 写入 `mS-DS-CreatorSID`，并将新对象默认安全描述符的 Owner 和 Group 设置为该域的 *Domain Admins* SID。因此，在这条 SAMR 特权路径中，创建者 SID 与对象所有者 SID 并不相同。配额检查只发生在缺少 `CreateChild` 权限的特权回退路径中；通过 `CreateChild` 委派权限创建对象时，不进入这条配额检查路径。

代码清单 11-38 查询域对象的配额值，以及计算机对象上的创建者 SID。输出中的 SID 来自 `mS-DS-CreatorSID`，不能将它解释为对象所有者。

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

*代码清单 11-38：查询用于强制执行计算机账户创建配额的 SID*

可以使用 `New-ADComputer` 命令创建计算机对象，并指定所需属性。例如，代码清单 11-39 创建了具有已知密码的计算机账户 *DEMOCOMP*。

```
PS> $pwd = ConvertTo-SecureString -String "Passw0rd1!!!" -AsPlainText -Force
PS> $name = "DEMOCOMP"
PS> $dnsname = "$name.$((Get-ADDomain).DNSRoot)"
PS> New-ADComputer -Name $name -SAMAccountName ($name + '$') -DNSHostName $dnsname
-ServicePrincipalNames "HOST/$name" -AccountPassword $pwd -Enabled $true
```

*代码清单 11-39：在域中创建新的计算机账户*

也可以通过 SAM 远程服务创建工作站信任账户，如代码清单 11-40 所示。

```
PS> $sam = Connect-SamServer -ServerName PRIMARYDC
PS> $domain = Get-SamDomain -Server $sam -User
PS> $user = New-SamUser -Domain $domain -Name 'DEMOCOMP$' -AccountType 
Workstation
PS> $pwd = ConvertTo-SecureString -String "Passw0rd1!!!" -AsPlainText -Force
PS> $user.SetPassword($pwd, $false)
```

*代码清单 11-40：通过 SAM 远程服务创建工作站信任账户*

`New-ADComputer` 和 SAM 远程服务展示的是不同的目录访问接口。SAMR 的配额检查和默认 Owner/Group 行为不能直接推广为所有 LDAP Add 操作的完整处理流程；域加入客户端使用的协议路径取决于具体操作接口。

计算机账户的创建权限与配额规则见 [MS-SAMR：SamrCreateUser2InDomain](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-samr/a98d7fbb-1735-4fbf-b41a-ef363c899002)、[MS-ADA2：mS-DS-CreatorSID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/50194611-d0ba-45d4-ba52-108945342c44) 和 [Microsoft：Default limit to number of workstations a user can join to the domain](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/default-workstation-numbers-join-domain)。

##### 复用已有计算机对象加入域

如果目录中已经存在同名计算机对象，域加入操作不会再创建一个新对象，而是使用加入凭据对已有对象执行 LDAP Modify。加入者需要在该计算机对象上获得相应的修改权限，至少包括：

- 读取所有属性和列出对象内容。
- `Allowed to Authenticate` 控制访问权。
- `Change Password` 和 `Reset Password` 控制访问权。
- 对 `dNSHostName` 的验证写入权限。
- 对 `servicePrincipalName` 的验证写入权限。
- 对账户限制属性的写入权限，以便更新 `userAccountControl`。

如果域加入过程还需要重命名计算机账户，加入者还需要写入 `sAMAccountName`（用于 Pre-Windows 2000 兼容的账户名称）、`displayName` 和 `description` 的权限。预先创建对象的管理员需要在目标 OU/容器上具有 `CreateChild` 权限；执行域加入的另一个用户则需要上述已有对象修改权限。创建对象的权限不能代替对已有对象执行修改所需的权限。

自 2022 年 10 月 11 日起发布的 Windows 更新进一步加固了已有计算机账户的重用。即使加入者已经拥有对象上的修改权限，域加入客户端仍会检查账户创建者或所有者是否满足信任条件。允许重用的信任条件包括：执行域加入的用户就是该计算机账户的创建者（由 `mS-DS-CreatorSID` 匹配）；执行域加入的用户本身就是该对象的 Owner；对象 Owner 属于 Administrators 组；或者对象 Owner（或包含该 Owner 的组）被列入 `Domain controller: Allow computer account re-use during domain join` 策略的可信所有者列表。常见的受信任 Owner 包括 *Domain Admins*、*Enterprise Admins* 和内置 *Administrators*。使用可信所有者列表策略需要所有成员计算机和域控制器安装 2023 年 3 月 14 日或之后发布的更新。详细条件见 [Microsoft：Failure when you use an existing computer account to join a domain](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/failure-when-you-use-an-existing-computer-account-to-join-a-domain) 和 [Microsoft：Active Directory domain join permissions](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/active-directory-domain-join-permissions)。

这里必须区分两个身份字段：`mS-DS-CreatorSID` 记录通过相应创建路径写入的创建者 SID；安全描述符的 Owner 字段记录对象所有者。通过 `SeMachineAccountPrivilege` 的 SAMR 路径创建对象时，Owner 和 Group 默认可以是 *Domain Admins*，而 `mS-DS-CreatorSID` 仍记录实际创建者。因此，账户重用加固中的“创建者匹配”和“可信所有者”是两种不同的信任条件，不能仅凭 Owner SID 或 `mS-DS-CreatorSID` 中的一个字段推断全部结果。最终重用必须同时满足账户重用信任检查和已有计算机对象上的 ACL 权限要求。

离线域加入（`djoin /requestODJ`）属于不同流程：应用离线域加入数据时，不要求执行加入的计算机账户对目录中的计算机对象具有上述修改权限；这不改变生成离线加入数据时所需的预配置权限。

##### 用户委派权限

`SeEnableDelegationPrivilege`（`SE_ENABLE_DELEGATION_PRIVILEGE`）是用户权利，不是目录对象 DACL 中的访问控制项。在域控制器上，该用户权利的有效默认分配对象是 *Administrators* 组。它决定哪些用户可以将用户或计算机账户设置为受信任的委派主体；执行配置的主体还必须对目标账户的账户控制标志具有写入权限。仅具有该用户权利，并不会自动获得目标对象的 `WriteProperty` 权限，也不会绕过对象 DACL。

Kerberos 委派配置涉及不同的账户控制标志和属性。`TRUSTED_FOR_DELEGATION` 表示账户允许不受约束的 Kerberos 委派；`TRUSTED_TO_AUTH_FOR_DELEGATION` 是用于协议转换的独立标志。在 Active Directory PowerShell 中，该标志对应 `TrustedToAuthForDelegation` 属性；MS-SFU 的抽象数据模型将其称为 `TrustedToAuthenticationForDelegation`。它控制 KDC 是否在 S4U2Self 服务票据中设置 `FORWARDABLE`，不授予服务本机的 `SeTcbPrivilege`。`msDS-AllowedToDelegateTo` 保存经典约束委派所允许访问的后端服务 SPN。对于 `msDS-AllowedToDelegateTo` 的 LDAP Add 或 Modify，MS-ADTS 明确要求请求者具有 `SE_ENABLE_DELEGATION_PRIVILEGE`；普通的属性写入权限本身不足以满足这项检查。相关规则见 [MS-ADTS：Security Considerations for Add](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/af608d52-1427-4dbc-aa74-dd51b33ae46b)、[MS-ADTS：Security Considerations](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7afacb02-548b-4e74-bf96-04b0bf0c71b6) 和 [MS-ADTS：Security Privilege Flags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/0a1ecc7f-1e7b-4f2c-9fdd-232c3c029338)。

基于资源的约束委派（RBCD）使用另一种配置模型。目标账户上的 `msDS-AllowedToActOnBehalfOfOtherIdentity` 属性保存安全描述符，供访问检查判断某个请求者是否可以代表其他身份访问以该账户运行的服务。它不是 `msDS-AllowedToDelegateTo` 的别名，不能将经典约束委派的属性和权限检查直接套用到 RBCD。第14章将进一步讨论这些委派类型及其 Kerberos 处理过程。

##### 受保护对象

架构命名上下文（Schema NC）和配置命名上下文（Configuration NC）是林范围的目录分区，其内容会复制到林中的域控制器。对这些分区中对象执行某些操作时，Active Directory 会应用额外的安全约束。相关对象的安全描述符可以包含 `SECURITY_PRIVATE_OBJECT` 位（`0x01`），该位位于 `SECURITY_DESCRIPTOR` 结构的 Resource Manager Control 字段，也就是 `Sbz1` 字节中。它不是普通对象属性，也不是 DACL 中的一条拒绝 ACE。

是否触发这类保护应检查安全描述符的 RM Control 字段，而不能只检查对象属性或 DACL。

该标志对不同目录操作施加不同的附加条件：

| 操作 | 附加条件 |
| --- | --- |
| 对 Schema NC 或 Configuration NC 中带有该标志的对象执行 `Modify DN`（重命名或移动） | 请求者必须是该对象的所有者；操作本身仍须满足名称写入、目标父对象 `CreateChild` 以及源对象删除等常规权限要求。 |
| 修改这类对象的安全描述符 Owner 或 Group 字段 | 处理请求的域控制器必须属于林根域，或属于该对象当前 Owner 所在的域；请求者仍须满足安全描述符所有者/组字段的常规写入授权。 |

修改 Active Directory 安全描述符的各部分还有独立授权要求。写入 DACL 时，请求者必须在对象上获得显式 `RIGHT_WRITE_DAC`，或者作为对象所有者获得且未被阻止的隐式 Owner 权限。写入 Owner 或 Group 字段时，请求者必须获得 `RIGHT_WRITE_OWNER`、具有 `SE_TAKE_OWNERSHIP_PRIVILEGE`，或在该对象所属命名上下文的根对象上获得 `DS-Set-Owner` 控制访问权。即使满足其中一项，Owner SID 仍受限制：通常只能设置为请求者自己的 SID，或请求者所属的默认管理员组（DAG）SID；具有 `SE_RESTORE_PRIVILEGE` 时才可以指定其他 SID。写入 SACL 则要求 `SE_SECURITY_PRIVILEGE`。

这与第2卷介绍的所有者检查保持一致：对象所有者默认获得的是 `READ_CONTROL` 和 `WRITE_DAC`，并不会仅因 Owner SID 匹配而自动获得 `WRITE_OWNER`。`OWNER RIGHTS` ACE 可以限制所有者默认获得的这两项权限；AD DS 的 `BlockOwnerImplicitRights` 启发式还可以在规定的计算机对象和请求者条件下阻止隐式 Owner 权限。`SeTakeOwnershipPrivilege`、`SeRestorePrivilege` 和 `DS-Set-Owner` 分别参与不同的安全描述符修改检查，不能统称为“所有者可以修改安全描述符”。

代码清单 11-41 同时扫描 Schema NC 和 Configuration NC，查找 RM Control 字段中包含 `SECURITY_PRIVATE_OBJECT` 位的对象。

```
PS> $rootdse = Get-ADRootDSE
PS> $ncs = @(
    @{ Name = 'Schema'; DistinguishedName = $rootdse.schemaNamingContext },
    @{ Name = 'Configuration'; DistinguishedName = $rootdse.configurationNamingContext }
)
PS> foreach ($nc in $ncs) {
    Get-ADObject -SearchBase $nc.DistinguishedName -SearchScope Subtree -Filter * |
    ForEach-Object {
        $sd = Get-Win32SecurityDescriptor -Name $_.DistinguishedName -Type Ds
        if (($sd.RmControl -band 0x01) -ne 0) {
            [pscustomobject]@{
                NamingContext = $nc.Name
                DistinguishedName = $_.DistinguishedName
            }
        }
    }
}
```

*代码清单 11-41：查找受保护的架构和配置对象*

扫描结果由当前目录中保存的安全描述符决定。空结果表示这两个命名上下文中没有读取到该位；它不是协议规定的固定结果。发现匹配对象后，还需要结合对象所属的命名上下文、Owner SID 和正在执行的目录操作，判断适用的附加约束。相关规则见 [MS-ADTS：Processing Specifics](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e42f988c-72a0-4f8d-a705-7235eac175d9)、[MS-ADTS：Security Considerations](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7afacb02-548b-4e74-bf96-04b0bf0c71b6)、[MS-ADTS：Blocking Implicit Owner Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/fb7c101d-ec8b-4fbf-bca8-7d7c2d747d0c) 和 [MS-ADTS：Modify DN Security Considerations](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8b33677d-490f-4f6d-864f-d9677a8f3cff)。

### 声明与中央访问策略

在前面的章节中，我们讨论了用户和设备声明、令牌如何将它们存储为安全属性，以及访问检查如何使用它们。声明对于实现中央访问策略尤为重要，正如我们在第7章中所讨论的那样。

Active Directory 在目录中保存声明类型、资源属性以及中央访问策略和中央访问规则的定义。这些定义的存储位置并不意味着它们在目录查询时就自动生效：域控制器在适用的身份验证过程中，根据声明配置和账户属性等信息生成用户或设备声明，并将相关安全属性提供给后续授权过程；中央访问策略则由组策略部署到需要执行集中式访问控制的资源服务器，由资源服务器在访问检查时结合资源条件、用户或设备声明及资源 DACL 进行评估。

需要区分架构定义与配置实例：`msDS-ClaimType` 是在架构命名上下文中定义的对象类，而实际声明类型对象保存在配置命名上下文的 Claims Configuration 容器中，通常位于 `CN=Claim Types,CN=Claims Configuration,CN=Services` 下。`Get-ADClaimType` 查询的是这些配置分区中的声明类型实例，而不是直接枚举架构对象。代码清单 11-42 展示如何使用该命令查询声明类型。相关目录位置见 [Dynamic Access Control objects in Active Directory](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/dacx/dynamic-access-control-containers-in-active-directory)；类定义见 [MS-ADSC：msDS-ClaimType](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adsc/21975fac-3e8d-43e3-ad2d-ec17eea22487)。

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

`SourceAttribute` 指向声明值的来源属性定义。这里需要注意：架构中存在某个属性，并不意味着该属性会自动进入用户令牌。管理员必须在声明类型配置中定义声明 ID、值类型、来源属性以及适用的对象类，并在域控制器支持动态访问控制的条件下，由 KDC 在适用的 Kerberos 身份验证过程中将相应声明放入票据。用户声明来自用户对象的属性；设备声明来自计算机对象的属性。某些声明也可以由系统根据登录条件动态生成，例如与智能卡登录相关的声明。

`AppliesToClasses` 指定该声明类型适用于哪些架构类。在本例中，只有用户类，因此它用于生成用户声明；若适用类包含计算机对象类，则可用于生成设备声明。用户声明和设备声明会在适用的 Kerberos 身份验证过程中由 KDC 提供，并通过 Kerberos 复合身份验证（Compound Authentication）将用户身份与设备身份关联到资源访问上下文。设备声明并不是简单地把计算机账户的所有属性复制到用户令牌；它受声明配置、设备身份验证和 KDC 支持条件约束。

要让这套机制正常工作，域控制器需要启用支持动态访问控制的 KDC 策略配置，并保持林中域控制器的配置一致；资源服务器也必须运行支持动态访问控制的 Windows 版本并正确配置相关策略。仅在 AD 中创建声明类型对象，并不会自动使声明进入票据或使文件服务器开始执行声明式授权。Microsoft 将相关 KDC 设置列在“Support Dynamic Access Control and Kerberos armoring”策略中，见 [Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)。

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

管理员通过组策略将中央访问策略部署到选定的文件服务器或其他支持该机制的资源服务器，使这些系统能够执行相应的集中式访问检查。中央访问策略及其规则定义存储在 Active Directory 中，而策略的部署状态由目标计算机上的组策略处理过程决定。访问资源时，资源服务器会将适用的中央访问策略与资源 DACL 共同纳入授权判断；中央访问策略不是对 DACL 的替代品。

中央访问策略（Central Access Policy，CAP）由一个策略对象及其引用的一个或多个中央访问规则（Central Access Rule，CAR）组成。它们分别由 `msAuthz-CentralAccessPolicy` 和 `msAuthz-CentralAccessRule` 类定义，并存储在 Active Directory 的配置命名上下文中。策略对象维护策略标识和成员规则引用；规则对象则包含资源条件（Resource Condition）以及访问表达式（例如允许或拒绝哪些主体访问）。

CAP 不是在每次访问时由资源服务器临时查询 AD 中的全部规则。管理员通过组策略将 CAP 部署到文件服务器，服务器据此获得可用的策略定义；随后，管理员将相应 CAP 关联到需要保护的文件或文件夹。资源安全描述符中的 CAPID 用于引用应用于该资源的中央访问策略。也就是说，策略定义、策略部署和资源上的策略关联是三个不同环节，缺少其中任何一环，都不能仅凭目录中存在 CAP 对象就认为资源已经受到该策略保护。

每条中央访问规则还可能包含有效策略描述符（Effective Policy）和暂存策略描述符（Staging Policy）。有效策略描述符参与实际授权；暂存策略描述符只用于比较和审核，不会改变当前访问结果。如果资源指定的 CAPID 无法匹配本机已部署的策略，Windows 还具有 Recovery Central Access Policy 的处理机制。CAP 的访问检查阶段、有效与暂存规则以及恢复策略的差异，已在第 7 章“中央访问策略”一节详细说明；这里重点关注 AD 中策略和规则对象的存储及部署关系。

在代码清单 11-43 中，我们首先使用 `Get-ADCentralAccessPolicy` 查询名为 Secure Room Policy 的策略。从策略中可以看到其标识符以及成员规则的 DN 列表。随后读取每个 CAR，查看其资源条件和访问表达式。这里显示的是策略定义，不是某个文件当前的完整有效访问结果。

> 注意
>
> *`Get-ADCentralAccessPolicy`命令与我在第7章中演示的`Get-CentralAccessPolicy`命令不同。前者从Active Directory服务器读取所有策略，而后者仅显示配置为在本地系统上启用的策略。*

然后，我们使用 `Get-ADCentralAccessRule` 获取策略中的规则。本例只有一个规则。`ResourceCondition` 用于判断资源是否满足规则的适用条件；`CurrentAcl` 则包含规则的条件访问控制表达式，表达式可以引用用户声明、设备声明、资源属性以及组成员关系。资源属性通常通过分类规则或管理员手动分类写入文件的元数据，例如文件的敏感级别或所属项目。

访问检查时，资源服务器将普通 DACL 与适用的中央访问策略共同考虑。DACL 仍然是基础授权条件：如果 DACL 已拒绝访问，CAP 不能把它改成允许；如果 DACL 允许访问，CAP 还可以依据声明和资源属性施加额外限制。因此，CAP 是附加的集中式约束，不是替代 DACL 的第二套独立授权系统。若规则表达式不适用或条件不满足，具体结果还要按该规则的允许/拒绝语义和资源服务器的策略配置判断。有关动态访问控制的完整组成，参见 [Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)、[Scenario: Central Access Policy](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/scenario--central-access-policy) 和 [Dynamic Access Control Glossary](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/appendix-a--dynamic-access-control-glossary)。关于 Windows 如何把用户/设备声明、资源属性、DACL 与 CAPR 组合成最终访问掩码，请同时参阅第 2 卷第 7 章“访问检查过程”中的“中央访问策略检查”。

![动态访问控制中的声明与中央访问策略](./image/diagrams/ad-dynamic-access-control.svg)

*补充示意图：KDC 提供用户和设备声明，资源服务器读取资源属性，并结合资源 DACL 与已部署、已关联的中央访问策略执行授权检查。*

### 组策略

在独立系统上，本地策略结合了LSA策略配置中的信息与定义应用程序可执行操作的多种注册表设置。在域网络中，管理员可以使用*组策略*为整个网络配置策略。加入域的计算机会在启动、用户登录以及后台刷新时处理组策略。客户端计算机的默认后台刷新间隔通常为 90 分钟，并带有随机延迟；域控制器的默认后台刷新间隔通常为 5 分钟。刷新时，客户端会检查策略版本并获取需要更新的策略内容，而不是每次都无条件重新下载全部文件。随后，计算机将适用的域组策略与本地策略设置结合，形成当前生效的策略配置。

图11-6展示了域网络如何配置组策略。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-6.webp)

图11-6：组策略的配置

站点、域和组织单位（OU）对象都可以包含 `gpLink` 属性，用于记录链接到该位置的组策略对象。*组织单位*是域目录中的管理容器，管理员可以按照组织结构、地理位置或管理职责划分 OU，并将用户或计算机对象放入相应的 OU，以确定它们可能接收的组策略范围。

`gpLink` 并不是域名列表，而是一个包含一个或多个组策略容器（Group Policy Container，GPC）可分辨名称及链接选项的字符串。链接选项记录该链接是否启用、是否强制执行等状态。GPO 本身由两部分组成：存储在 Active Directory 域分区中的 GPC，以及存储在 SYSVOL 文件共享中的组策略模板（Group Policy Template，GPT）。GPC 保存版本、路径等目录侧信息；其 `gPCFileSysPath` 属性指向 GPT 所在的网络路径，GPT 才保存具体的策略文件和设置。

组策略的适用范围需要区分用户配置与计算机配置。计算机配置依据计算机所在的站点，以及计算机账户所在域和 OU 的 GPO 链接处理；用户配置通常依据用户登录时所处的站点，以及用户账户所在域和 OU 的链接处理。启用用户组策略环回处理（Loopback Processing）时，用户配置的范围和处理方式会受到计算机所在位置影响。图 11-6 以计算机配置为例：管理员创建 *Servers* OU，将 *CINNABAR* 计算机账户放入其中，并将相应 GPO 链接到该 OU。

客户端处理组策略时，默认按本地、站点、域、父 OU 到子 OU 的顺序处理，通常称为 LSDOU。后续处理的设置在发生冲突时通常覆盖先前设置，但不能简单概括为“最具体的策略永远优先”。同一站点、域或 OU 上可以链接多个 GPO，其链接顺序决定同一层级内的优先级；此外，强制（Enforced）链接可以阻止下级容器覆盖相冲突的设置，阻止继承（Block Inheritance）则会阻止继承非强制的上级链接。GPO 的安全筛选、WMI 筛选、用户与计算机配置部分是否启用，以及环回处理等设置，也会影响最终应用结果。因此，判断一台计算机实际接收哪些策略，必须检查完整的链接层次和筛选条件，而不能只看它所在 OU 的直接链接。有关 GPO 的处理顺序、链接优先级和继承例外，可参阅 [Group Policy processing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing) 与 [Group Policy scope](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope)。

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

在代码清单 11-44 中，我们检索默认域控制器策略 ❹，以检查其中对这两项用户权利的配置。域控制器通常还会继承域级别及站点级别的其他 GPO；这里检查的是指定策略文件中的设置，并不代表它是该域控制器实际处理的唯一 GPO。要确定最终生效的用户权利分配，还必须结合 LSDOU 顺序、链接顺序、强制链接、继承阻止及安全筛选等因素。然后，我们使用简单的字符串选择从该策略文件中提取所声明的 SID。在此示例中，我们找到默认配置：*Authenticated Users* 获得 `SeMachineAccountPrivilege`，而 *BUILTIN\Administrators* 获得 `SeEnableDelegationPrivilege` ❺。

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
        $group = Get-ADGroup $name -Properties MemberOf, GroupCategory
        if ($group.GroupCategory -ne "Security") {
            continue
        }
        if ($Set.Add($group.DistinguishedName)) {
            Add-Member $Set $group.MemberOf
        }
    }
}

❷ PS> function Get-UserGroupMembership($User) {
    $groups = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::OrdinalIgnoreCase
    )

  ❸ $domain_sid = $User.SID.AccountDomainSid.Value
    $primary_group_sid = "$domain_sid-$($User.primaryGroupID)"
    $primary_group = Get-ADGroup -Identity $primary_group_sid
    Add-Member $groups $primary_group.DistinguishedName
    Add-Member $groups $User.MemberOf

  ❹ $auth_users = Get-ADObject -Filter {
        ObjectClass -eq "foreignSecurityPrincipal" -and Name -eq "S-1-5-11"
    } -Properties memberOf
    Add-Member $groups $auth_users.MemberOf
  ❺ $groups | ForEach-Object {Get-DsObjectSid $_}
}

PS> function Get-AuthContext($username, $rm) {
  ❻ $user = Get-ADUser -Identity $username -Properties memberOf, primaryGroupID -ErrorAction SilentlyContinue
    if ($null -eq $user) {
        $user = Get-ADComputer -Identity $username -Properties memberOf, primaryGroupID
    }
    $sids = Get-UserGroupMembership $user

  ❼ $ctx = New-AuthZContext -ResourceManager $rm -Sid $user.SID.Value -Flags SkipTokenGroups
  ❽ Add-AuthZSid $ctx -KnownSid World
    Add-AuthZSid $ctx -KnownSid AuthenticatedUsers
    Add-AuthZSid $ctx -Sid $sids
    $ctx
}

❾ PS> $rm = New-AuthZResourceManager
❿ PS> $ctx = Get-AuthContext "alice" $rm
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

在目录中，用户和组对象具有一个 `memberOf` 属性，该属性列出对象直接所属的组的可分辨名称。我们可以利用此列表递归查询组对象的 `memberOf`，以展开嵌套组关系。这就是 `Add-Member` 函数正在执行的操作 ❶。函数还会检查 `GroupCategory`，只把安全组加入授权上下文；通讯组（Distribution Group）用于邮件分发，不应作为 DACL 访问检查中的授权组 SID。这里的递归查询只是根据当前查询到的链接关系收集组，并不自动等同于 Windows 为特定登录类型、资源域和信任路径计算出的完整访问令牌组集合。

接下来，函数从用户或计算机对象取得本例需要的组 SID ❷。这里有一个重要细节：主组不包含在 `memberOf` 中，而由 `primaryGroupID` 属性单独表示。该属性保存的是主组 RID，不是组 DN，也不是完整 SID。因此，代码先取账户 SID 中的域 SID，再将 `primaryGroupID` 拼接为主组 SID，通过该 SID 查询主组对象，并把主组 DN 加入递归收集过程 ❸。`memberOf` 与 `primaryGroupID` 必须同时考虑，否则默认的 Domain Users 等主组关系可能遗漏。Microsoft 对这一差异有明确说明：[memberOf](https://learn.microsoft.com/en-us/windows/win32/ad/security-properties) 与 [primaryGroupID](https://learn.microsoft.com/en-us/windows/win32/adschema/a-primarygroupid)。

然后，示例再考虑通过外部安全主体（Foreign Security Principal，FSP）表达的适用成员关系。FSP 是资源域中对外部安全主体 SID 的目录引用，不是被复制到本域的新账户或新组。示例还纳入 Authenticated Users 所代表的认证主体成员关系 ❹；它不是普通用户对象的 `memberOf` 属性值。最后将收集到的组 DN 转为 SID，加入本例授权上下文 ❺。

**这一段代码仍然是教学用的近似组关系收集器，不是完整的 Windows Token 生成器。** `memberOf` 是反向链接，其结果会受到查询域控制器和目录分区的影响；它不包含主组，也不能单独完整表达跨域域本地组、通用组及信任边界下的所有成员关系。尤其是资源域的域本地组、跨域嵌套和信任处理，不能只从账户所在域的 `memberOf` 反向链接推导。需要取得目录计算的传递组 SID 时，可研究 `tokenGroups` 或 `tokenGroupsGlobalAndUniversal`；后者也是 AuthZ 从 SID 初始化上下文时会使用的组信息来源之一。实际登录令牌还可能包含登录类型相关 SID、资源域本地组、SID History、受限或拒绝仅组、特权和声明等信息。不要把本示例输出直接当作某个用户真实登录令牌的完整组列表。

接下来，我们构建授权上下文本身。首先查询用户对象 ❻；如果未找到，则尝试查询计算机对象，并取得该账户的 SID 与组关系。随后，创建 AuthZ 资源管理器 ❼。资源管理器负责管理 AuthZ 访问检查所需的资源，并可用于在上下文之间缓存访问检查结果。

使用 `New-AuthZContext` 命令创建授权上下文时，指定 `SkipTokenGroups`，避免自动从本机环境取得组列表；本例随后手动加入前面收集的组 SID。这里将 AuthZ 资源管理器作为参数传入函数，而不是在函数内部创建后立即释放。**资源管理器必须保持有效，直到使用它创建的授权上下文完成访问检查；释放顺序应是先释放上下文，再释放资源管理器。**

然后，我们使用 `Add-AuthZSid` 命令将组 SID 添加到上下文中 ❽，并确保包含 *World* 和 *Authenticated Users* 这两个适用的众所周知 SID。最后创建资源管理器并构造用户 *alice* 的上下文 ❾❿，查看示例收集到的组 SID。

AuthZ API 也提供从 SID 初始化上下文的机制。`AuthzInitializeContextFromSid` 会尝试通过 S4U 登录取得组信息；在不支持该路径时，它会查询 AD 中的 `tokenGroupsGlobalAndUniversal` 属性。该属性包含适用的全局组和通用组 SID，但不等同于某次登录生成的完整访问令牌；调用者还必须拥有读取该属性的权限，否则初始化可能因 `ACCESS_DENIED` 失败。Microsoft 建议在条件允许时优先使用基于现有登录令牌的 `AuthzInitializeContextFromToken`，因为它创建的上下文更完整、准确。参见 [AuthzInitializeContextFromSid](https://learn.microsoft.com/en-us/windows/win32/api/authz/nf-authz-authzinitializecontextfromsid)。本例选择手动构造上下文，是为了展示组 SID 如何参与访问检查，而不是声称它比 Windows 自身的组计算更完整。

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

这是一种替代本地构造组列表的方法，但它并不意味着可以无条件使用。要使用远程访问检查协议，需要通过 `New-AuthZResourceManager` 命令的 `Server` 参数指定域控制器的 DNS 名称，并且调用者必须具有使用该远程服务的权限。然后，使用用户 SID 创建 AuthZ 上下文；服务根据域控制器上的身份和组信息构造上下文。我们可以检查返回的用户和组，以确认服务提供的授权上下文。

这段代码是独立的替代示例。若在同一个 PowerShell 会话中先运行代码清单 11-45，再运行此远程示例，应先释放先前的 `$ctx` 和 `$rm`，或改用不同变量名；不要覆盖仍被上下文引用的资源管理器。远程访问检查上下文同样需要在完成后释放。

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
    Get-AuthZGrantedAccess -Context $ctx -ObjectType $ObjTree `
        -SecurityDescriptor $Obj.SecurityDescriptor -Principal $Obj.Principal `
        -Access $Access | Where-Object IsSuccess
}

PS> function Get-PropertyObjTree($Obj) {
    $obj_tree = New-ObjectTypeTree $obj.SchemaClass
  ❷ foreach($prop_set in $Obj.PropertySets) {
        Add-ObjectTypeTree $obj_tree $prop_set
    }

  ❸ $fake_set = Add-ObjectTypeTree $obj_tree -PassThru `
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

      ❻ $obj_tree = New-ObjectTypeTree `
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

我们首先定义几个辅助函数。第一个是 `Test-Access`，它基于授权上下文、安全描述符、对象类型树和所需访问掩码 ❶ 来运行 AuthZ 访问检查。访问检查会为每个被检查的对象类型返回一个结果列表。我们只对成功授予某些访问权限的结果感兴趣。这里得到的是给定授权上下文与安全描述符下的访问检查结果；它不是对真实登录令牌的自动重建，也不是目录服务器对 LDAP 操作的完整执行模拟。

下一个辅助函数是 `Get-PropertyObjTree`，它构建用于检查属性集和属性的对象类型树。树的根是对象的架构类标识符。从那里，我们首先填充所有可用的属性集 ❷。然后，我们将所有尚未包含在属性集中的剩余属性添加到一个单独的虚拟集中 ❸。

现在我们可以继续讨论多个访问检查函数。首先，我们根据对象的可分辨名称获取其信息❹。然后，我们请求对象类对应的 `MaximumAllowed`，以取得该授权上下文针对该对象类和当前安全描述符所能获得的最大访问掩码。这可以帮助识别对象级权限，例如删除对象或修改 DACL 的能力，但它只回答这次访问检查所询问的对象类型，并不等于对对象所有属性、所有子对象类和所有扩展权利的完整枚举。

接下来，我们为属性集和属性构建树❺，并使用Test-Access函数运行访问检查。我们只对授予WriteProp访问权限的结果感兴趣（大多数对象允许任何用户读取其属性，因此这些信息不太有趣）。我们将访问检查结果分为可写的属性集和可写的单个属性。

现在，我们通过从模式类标识符构建对象类型树来关注子类❻。即使目录服务器一次只检查一个类，我们也会一次性执行所有检查。我们运行两个访问检查，一个用于CreateChild访问，一个用于DeleteChild访问。

需要注意的一点是，我们使用虚拟标识符作为根对象类型。如果我们改用对象的模式类标识符，授予该类的访问权限将传播到所有子对象，可能导致错误的结果。使用一个不是真实模式类的标识符应该能避免这种情况。

我们对控制访问权限❼和写验证访问权限❽运行类似的访问检查，分别请求ControlAccess和Self。最后，我们将所有结果打包到一个自定义对象中返回给调用者❾。

代码清单 11-49演示了如何为Active Directory对象调用Get-AccessCheckResult函数。




```
PS> $dn = "CN=GRAPHITE,CN=Computers,DC=mineral,DC=local"
PS> $ctx = Get-AuthContext 'alice' $rm ❶
PS> Get-AccessCheckResult $ctx $dn ❷
Name              : CN=GRAPHITE,CN=Computers,DC=mineral,DC=local
Access            : List, ReadProp, ListObject, ControlAccess, ReadControl
WriteAttributes   : {displayName, sAMAccountName, description, accountExpires...}
WritePropertySets : {User-Account-Restrictions, User-Logon}
CreateChild       :
DeleteChild       :
Control           : {Allowed-To-Authenticate, Receive-As, Send-As,...}
WriteValidated    : Validated-SPN

PS> $ctx = Get-AuthContext $dn $rm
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

接下来，我们运行访问检查并将结果显示到控制台❷。`Access` 属性中出现 `ControlAccess`，表示在对象类这一层级，当前安全描述符向 *alice* 授予了未限定具体扩展权利 GUID 的控制访问权限。因此，在后续针对该对象的扩展权利检查中，这条宽泛 ACE 可能覆盖多个控制访问权；但这只是 DACL 访问检查的结果，不代表每一种目录操作都必然成功。目录服务仍会执行对应操作的额外验证和限制。例如，用户对象上的“用户无法更改密码”配置会通过专门的拒绝 ACE 阻止相应的密码更改权，即使其他宽泛 ACE 看起来授予了 `ControlAccess`。

我们可以看到该用户拥有一些可写的属性和属性集，但不能创建或删除任何子对象。此外，我们还看到了授予的控制和写验证访问权限列表。控制访问权限基于顶级授予的访问权限授予，但Validated-SPN访问权限必须被明确授予。

接下来，我们释放上一个上下文，再使用计算机账户重复检查❸。资源管理器 `$rm` 继续复用，但上下文 `$ctx` 不再复用；在覆盖变量前必须先释放旧上下文：

```
$ctx.Dispose()
$ctx = Get-AuthContext $dn $rm
```

如果你将输出与*alice*的输出进行比较，会发现几个差异。首先，用户可以写入的属性和属性集发生了变化。更重要的是，计算机账户在该对象上获得了针对输出所列若干子对象类的创建和删除权限；这不代表它可以创建或删除任意类型的子对象。计算机账户还拥有较少的控制访问权限，但获得了更多写入验证权限。

你可以使用 `Get-ADObject` 枚举当前命名上下文中可见的对象，再将每个可分辨名称传递给 `Get-AccessCheckResult`，以汇总当前授权上下文下由对象安全描述符授予的部分写入能力。扫描范围仍受 LDAP 搜索可见性、搜索基点和搜索范围限制；结果也不是服务器对每项目录操作的最终裁决。

特别注意：该脚本枚举的是 DACL 访问检查可表达的权限类别。它不会完整模拟 AD DS 对每种 LDAP 修改操作执行的架构验证、属性值约束、密码策略、Validated Write 语义、对象保护规则、调用者特权以及跨域信任处理。`ControlAccess` 或 `WriteValidated` 列表表示对应访问权在当前对象安全描述符和授权上下文下通过了访问检查，并不意味着任何应用程序都能不受其他条件限制地完成该操作。类似地，`ListObject` 即使出现在访问检查结果中，也要考虑 AD DS 是否启用了该检查机制。应把输出理解为**权限审计线索**，而不是“这个用户一定可以成功执行这些操作”的结论。

完成所有访问检查后，应先释放本例创建的 AuthZ 上下文，再释放资源管理器，例如：

```
$ctx.Dispose()
$rm.Dispose()
```

如果创建了多个上下文，应逐一释放所有上下文后，再释放它们共用的资源管理器。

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

表格输出概括了当前身份对各个可见对象的部分访问检查结果：`Modifiable` 表示工具判断该对象是否具有可识别的修改能力，`Controllable` 表示是否检测到相应的控制访问权。它们是工具归纳后的审计指标，不等于对每种 LDAP 操作的实际执行测试；对象可见性、属性级权限、特殊操作规则和目录服务附加约束仍需分别核对。

### 总结

我们以高层视角开启了这漫长的一章，概述了存储在 Active Directory 中的信息，例如域中的用户和组，并通过 PowerShell 使用远程服务器管理工具检查了目录的配置。

随后，我们深入探讨了 Active Directory 服务器，从定义目录结构的架构开始。Active Directory 以分层目录对象保存信息，对象通过属性保存命名值。架构中的对象类定义目录对象的类型及其允许包含的属性，属性架构则定义属性的名称、语法和其他约束；目录中的用户、组和计算机对象是这些架构定义的实例，而不是各自独立的架构对象。

接下来，我们讨论了 Active Directory 服务器如何通过强制性的安全描述符属性来保护对象。我们查看了查询现有对象安全描述符的示例，以及如何为新对象创建安全描述符。我们还了解了如何将安全描述符分配给现有对象。

一旦我们理解了对象的安全描述符如何配置，我们便探索了目录服务器如何确定用户对对象及其属性的访问权限。此访问检查过程使用架构表示中的唯一标识符来构建对象类型树。这些树使访问检查变得精细，能够仅授予用户对特定属性的访问权限，而无需数千个硬编码检查。

还需要将 LDAP 搜索与授权判断区分开来：搜索基点和搜索范围决定查询从哪里开始、覆盖哪些目录对象；过滤器决定候选对象是否匹配；请求属性决定客户端希望读取哪些值。对象可见性、属性读取、属性写入、子对象创建与删除，以及控制访问和验证写入，分别对应不同的访问权与目录服务检查。一次 LDAP 搜索返回结果，并不代表调用者拥有修改这些对象或执行其他目录操作的权限。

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

LsaLogonUser 是 LSA 提供的登录入口，不是具体的密码验证算法，也不直接实现 Kerberos、NTLM 等协议。调用者指定身份验证包及其所需的认证数据；LSA 将请求分派给相应身份验证包，由身份验证包按照自身协议检查凭据、执行账户验证，并在成功时建立登录会话、返回验证信息。LSA 再结合本机策略及验证信息构造访问令牌，并将令牌句柄等结果返回给调用者。不能把“调用 LsaLogonUser”“身份验证包验证凭据”和“LSA 构造令牌”写成同一个组件完成的单一步骤。

LsaLogonUser 接收的数据格式由身份验证包决定，并非只支持用户名和密码。Windows 还支持智能卡、PIN 和生物特征等登录方式。凭据提供程序负责用户交互和认证数据准备；例如 PIN 或生物特征可以用于解锁受保护的密钥，并不意味着系统必须将 PIN 或生物特征转换为用户的域密码。

#### 安全注意序列

Windows NT 最初引入了一项称为安全注意序列（Secure Attention Sequence，SAS）的安全功能。用户可以通过按下 Ctrl-Alt-Delete 触发 SAS。该组合键由操作系统处理，普通应用程序无法拦截或阻止。

当用户按下 Ctrl-Alt-Delete 时，系统会通知 Winlogon。Winlogon 随后切换桌面，显示身份验证提示或可用选项。由于应用程序无法阻止 SAS，Windows 可以确保用户始终能够在受系统控制的界面中输入凭据。

在现代 Windows 中，LogonUI 通常会在登录界面需要显示时由系统启动，用户不必先按 Ctrl-Alt-Delete 才能看到登录界面。Ctrl-Alt-Delete 仍然是由 Winlogon 注册和识别的标准 SAS：按下后，Winlogon 切换到受保护的 Winlogon 桌面，并显示登录界面或安全选项。是否要求用户在登录前必须按下该组合键，是另一项可配置的交互式登录安全策略；不能将“LogonUI 自动显示”理解为 Windows 已经取消 SAS。Windows Vista 起，旧式 GINA 扩展机制被凭据提供程序（Credential Provider）架构取代，但 Winlogon 与 SAS 的安全边界仍然存在。参见 [Initializing Winlogon](https://learn.microsoft.com/en-us/windows/win32/secauthn/initializing-winlogon)、[Responsibilities of Winlogon](https://learn.microsoft.com/en-us/windows/win32/secauthn/responsibilities-of-winlogon) 和 [Credential Providers](https://learn.microsoft.com/en-us/windows/win32/secauthn/credential-providers-in-windows)。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/pg399.webp)

### LsaLogonUser API

前面介绍了 Windows 创建用户桌面的基本过程。现在进一步分析 `LsaLogonUser` API，了解它如何为 Winlogon 以及本地系统中的其他应用程序提供交互式身份验证服务。

这个 API 看起来比较复杂。调用者除了指定登录类型，还必须提供 LSA 连接句柄、登录来源名称、身份验证包标识符，以及由该身份验证包定义的认证数据缓冲区和长度。身份验证包标识符通常通过 `LsaLookupAuthenticationPackage` 查询；认证数据并不固定为用户名和密码，例如 MSV1_0 与 Kerberos 使用不同的输入结构。调用者还可以提供可选的 `LocalGroups` 和 `TOKEN_SOURCE`。`LocalGroups` 用于向新令牌额外加入组 SID，不是读取用户原有组成员关系的参数；只要该参数非空，调用者就必须具有 `SeTcbPrivilege`。`TOKEN_SOURCE` 则记录发起登录请求的来源模块及其上下文信息，随后可通过 `GetTokenInformation(TokenSource)` 从令牌中查询；它不是身份验证包名称，也不决定用户身份。

API 还会返回多个彼此独立的结果：身份验证包定义的 `ProfileBuffer` 及其长度、唯一标识登录会话的 `LogonId`、新建的用户令牌句柄、主令牌对应的进程配额，以及用于解释账户限制失败原因的 `SubStatus`。例如，外层返回 `STATUS_ACCOUNT_RESTRICTION` 时，`SubStatus` 可能进一步指出登录时间受限、工作站限制、密码过期或账户已禁用。不能把 `NTSTATUS` 与 `SubStatus` 当成同一个错误码：前者说明 API 调用是否成功，后者在特定账户限制失败时提供更具体的原因。返回的 `ProfileBuffer` 内容由身份验证包决定，并通过 LSA 返回给调用者；调用者使用完毕后必须调用 `LsaFreeReturnBuffer` 释放；令牌句柄则使用 `CloseHandle` 关闭。参见 [Microsoft：LsaLogonUser](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsalogonuser)。

![LsaLogonUser：身份验证包与 LSA 的职责边界](./image/diagrams/lsalogonuser-boundary.svg)

*补充示意图：身份验证包负责按自身协议验证凭据、建立登录会话并返回令牌所需信息；LSA 负责分派请求、结合本机策略构造访问令牌并返回调用结果。*

API 使用*登录类型（Logon Type）*区分不同的身份验证场景。表 12-1 列出了应用程序最常使用的登录类型。

| 登录类型 | 描述 |
| --- | --- |
| 交互式（Interactive，2） | 用户以交互方式登录，例如本地控制台登录。 |
| 网络（Network，3） | 用户通过网络向目标计算机进行身份验证，例如访问 SMB 或其他网络服务。 |
| 批处理（Batch，4） | 用于计划任务等非交互式批处理登录。 |
| 服务（Service，5） | 用于以服务账户身份启动服务进程。 |
| 解锁（Unlock，7） | 验证用户凭据，以解除已锁定的工作站。 |
| 网络明文（NetworkCleartext，8） | 本机身份验证包接收未经哈希处理的密码，并可将其保留供后续网络认证使用。这个类型名称不表示密码在网络上传输时未受保护。 |
| 新凭据（NewCredentials，9） | 复制调用者当前的本地身份上下文，为出站网络连接指定另一组凭据；本机访问检查不会因此改用另一个用户的身份。 |
| 远程交互式（RemoteInteractive，10） | 通过终端服务或远程桌面建立远程交互式会话。 |
| 缓存交互式（CachedInteractive，11） | 使用本机缓存的域登录信息进行交互式登录，不需要当次联系域控制器。 |
| 缓存解锁（CachedUnlock，13） | 使用缓存登录信息完成工作站解锁。 |

上述数值来自 `SECURITY_LOGON_TYPE` 枚举。枚举还定义了 `UndefinedLogonType`（0）、`Proxy`（6）和 `CachedRemoteInteractive`（12）：`UndefinedLogonType` 常用于没有通过常规用户登录建立的系统会话；`Proxy` 在当前文档中标记为不支持；`CachedRemoteInteractive` 与 `RemoteInteractive` 语义相同，但用于内部审计。`CachedUnlock` 是缓存凭据参与的解锁类型，不应与每次解锁都创建新用户登录会话混为一谈。阅读[事件 4624 的登录类型](https://learn.microsoft.com/windows/security/threat-protection/auditing/event-4624)时，也要分清枚举值、实际登录流程和审计事件对登录类型的呈现；这些编号不代表每一种类型都适合由普通应用直接传给 `LsaLogonUser`。参见 [Microsoft：SECURITY_LOGON_TYPE](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ne-ntsecapi-security_logon_type)。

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

本例列出了 Negotiate❶ 和与 NTLM 相关的安全包❷。MSV1_0（Microsoft Authentication Package V1.0）是 Windows 的身份验证包名称，负责处理本地账户密码登录，也支持通过 Netlogon 向域控制器执行传递身份验证；NTLM 则是相关的网络质询—响应协议。对域密码登录而言，MSV1_0 并不会因为账户属于域就自动变成 Kerberos：它可以把请求转交给域控制器上的 MSV1_0 实例验证。应区分软件组件名称、API 接口和实际在线路上使用的协议。

Negotiate 则是面向 SSPI 的安全支持提供程序（SSP）。当应用使用 SSPI 请求 Negotiate 时，它根据目标名称信息和系统策略在 Kerberos 与 NTLM 之间选择：通常优先 Kerberos；如果无法使用 Kerberos，或调用者没有提供足够的目标身份信息，则使用 NTLM。选择依据不是简单的“本地账户用 NTLM、域账户用 Kerberos”。这也与 `LsaLogonUser` 的调用契约不同：该 API 接收明确的身份验证包标识符及与该包匹配的认证数据，不能把它概括为每次登录都由 Negotiate 自动选择协议。参见 [Microsoft：Negotiate SSP](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-negotiate) 和 [MSV1_0 Authentication Package](https://learn.microsoft.com/en-us/windows/win32/secauthn/msv1-0-authentication-package)。

不同身份验证包支持的认证数据类型及登录方式并不相同。NTLM 的质询—响应证明依赖适用的密码派生凭据；Kerberos 的初始认证除密码方式外，还可以使用 PKINIT 等公钥机制。在网络认证中，应用也可使用既有安全上下文或系统管理的凭据，而不必每次重新收集用户密码。

#### 本地身份验证

下面详细分析 `LsaLogonUser` 如何验证用户身份。图 12-2 展示了针对本地 SAM 数据库中用户的身份验证过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure12-2.webp)

图 12-2：使用 LsaLogonUser 的本地身份验证过程

由于 `LsaLogonUser` API 的参数较多，应用程序有时会改用 Win32 `LogonUserW`。后者接收用户名、域名或账户数据库名称、密码、登录类型和登录提供程序，并尝试在调用它的本地计算机上建立登录上下文。域名参数指定账户数据库，不表示 `LogonUserW` 会把用户登录到远程计算机；若要使用本地 SAM 验证，域名可指定为 `.`。密码参数以明文形式提供给 API，不代表密码必然以明文在网络上传输。两种 API 的选择机制不同：`LsaLogonUser` 要求调用者传入已经查询到的身份验证包标识符和该包专用的认证数据；`LogonUserW` 则由 `dwLogonProvider` 指定登录提供程序。

`LogonUserW` 根据登录提供程序和账户类型进入相应的系统登录路径，再由 LSA 将认证请求交给身份验证包❶。本例使用由 MSV1_0.DLL 实现的 MSV1_0 身份验证包。这是本地账户登录流程，不需要因此假设一定发生了 NTLM 网络质询—响应交换。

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

本节所示的传统用户名/密码 Winlogon 域交互式登录路径中，Winlogon 将认证数据交给 LSA 的 `LsaLogonUser`，并指定 MSV1_0 身份验证包及其 `MSV1_0_INTERACTIVE_LOGON` 输入结构❶。智能卡、Windows Hello 等其他登录凭据可以进入不同的身份验证路径，不能据此推断所有交互式登录都使用 MSV1_0。`LsaLogonUser` 本身不会自动挑选 Negotiate；调用者必须明确指定身份验证包标识符。

这里讨论的是 MSV1_0 的域传递身份验证路径：本机 MSV1_0 通过 Netlogon 安全通道联系域控制器上的 MSV1_0，由域控制器验证域账户。它不是 NTLM 网络登录时在客户端与目标服务器之间执行的质询—响应流程。若应用程序改用 Win32 `LogonUserW`，则由 `dwLogonProvider` 决定提供程序：`LOGON32_PROVIDER_DEFAULT` 通常使用 Negotiate；`LOGON32_PROVIDER_WINNT50` 使用 Negotiate；`LOGON32_PROVIDER_WINNT40` 使用 NTLM。`DEFAULT` 在域名为 NULL 且用户名不是 UPN 格式时会回退到 NTLM。这里的登录提供程序选择与 `LsaLogonUser` 的 `AuthenticationPackage` 参数不是同一概念。

![LogonUserW 与 LsaLogonUser 的选择边界](./image/diagrams/logonuser-provider-vs-package.svg)

*补充示意图：`LsaLogonUser` 要求调用者明确指定身份验证包；`LogonUserW` 则接收登录提供程序，由系统按提供程序和账户信息选择相应认证路径。*

Kerberos 交互式登录则可以直接指定 Kerberos 身份验证包，并提供 `KERB_INTERACTIVE_LOGON` 等对应输入结构。它与 MSV1_0 通过 Netlogon 执行的域传递身份验证是不同的路径。Kerberos 的完整交互过程将在第 14 章介绍。

Windows 还支持云身份验证，例如 Microsoft 账户和 Microsoft Entra ID（原 Azure Active Directory）账户。Windows 在相应的云账户登录流程中使用 *CloudAP*（Cloud Authentication Provider）处理云身份验证，并可与 Microsoft Entra ID 交互以取得 Primary Refresh Token（PRT）。CloudAP 是独立的云身份验证组件，不是 Negotiate 在 Kerberos 与 NTLM 之间选择时的第三个候选协议；登录界面、凭据提供程序和 LSA 会根据账户类型及登录配置进入相应的 CloudAP 流程。参见 [Microsoft：Understanding the Primary Refresh Token](https://learn.microsoft.com/en-us/entra/identity/devices/concept-primary-refresh-token) 和 [Microsoft：Windows Hello for Business authentication](https://learn.microsoft.com/en-us/windows/security/identity-protection/hello-for-business/how-it-works-authentication)。

本例使用 MSV1_0 处理域交互式登录。成员计算机不能将本机 SAM 作为域账户的权威身份来源，因此需要定位相应域控制器，并通过 Netlogon 安全通道提交适用的交互式登录验证信息。MS-NRPC 定义了不同登录信息结构及相应保护规则。这里讨论的是域交互式登录，不应与第 13 章中向成员服务器传递 NTLM 网络质询—响应数据的场景混为一谈。

虽然 Kerberos 是现代域环境中常见的网络身份验证协议，但 Netlogon 并未从系统中移除；它仍承担成员计算机与域控制器之间的安全通道及 MSV1_0 传递身份验证等职责。协议长期兼容并不代表其实现没有安全风险。例如，CVE-2020-1472（又称 *Zerologon*）就是 Netlogon 安全通道认证机制中的严重漏洞。关于 MSV1_0 如何通过 Netlogon 将域身份验证请求传递给域控制器，可参阅 [MSV1_0 Authentication Package](https://learn.microsoft.com/en-us/windows/win32/secauthn/msv1-0-authentication-package) 和 [Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication)。

域控制器会在域用户数据库中验证用户凭据❷。域账户的权威目录数据存储在 Active Directory Domain Services（AD DS）中；在 MSV1_0 的传递身份验证路径中，成员计算机通过 Netlogon 与域控制器上的认证组件交互，域控制器端的 SAM 接口访问由 AD DS 承载的域账户数据，而不是成员计算机自己的本地 SAM。用户账户还必须处于启用状态，并满足适用的账户限制，身份验证才能成功。如果凭据匹配，域控制器会返回相应的验证信息，供成员计算机上的 LSA 继续完成登录会话和令牌创建。

用户凭据验证成功后，客户端系统还会检查本地策略❸，以确定是否允许该用户使用所请求的登录类型，以及是否满足时间等其他限制。如果所有检查都通过，LSA 就会创建令牌并将其返回给应用程序❹。

#### 缓存域凭据

当加入域的 Windows 计算机与企业网络断开连接，或者域控制器暂时不可用时，用户如何登录计算机？如果每次身份验证都必须通过网络联系域控制器，那么用户可能连登录系统并修改网络配置的机会都没有。虽然可以为每个用户额外创建一个本地账户，但这并不是理想的解决方案。

为支持离线登录，Windows 可以根据本机安全策略保存此前成功域交互式登录的缓存验证信息。域控制器不可达且满足缓存登录条件时，本机 MSV1_0 可以使用 LSA 中保存的缓存登录数据验证用户，而不必联系域控制器。缓存是否启用、保存哪些用户的信息以及保留数量取决于配置和实现；并非每次任意形式的域网络身份验证都会更新这一缓存。

缓存域登录不是一次在线 KDC 认证，也不会因为本地缓存验证成功就签发新的 TGT。缓存数据是用于验证离线登录的本机验证材料，不能将其当作用户的明文密码、Kerberos TGT 或可直接用于远程网络认证的凭据。用户进入桌面后，如果要访问要求域身份验证的远程资源，仍需要适用的在线认证机制；域控制器恢复可达后，系统才可以按相应路径执行新的网络身份验证。缓存登录的数量由本机安全策略控制，对应 `HKLM\Software\Microsoft\Windows NT\CurrentVersion\Winlogon\CachedLogonsCount`。Microsoft 文档列出的有效范围为 0–50；大多数 Windows 版本默认缓存最近 10 次成功登录（Windows Server 2008 是例外）。将其设为 0 会关闭缓存登录。域控制器不可用时，缓存登录的用户不能访问要求域控制器验证身份的网络资源，但仍可访问不要求域验证的资源。参见 Microsoft 的 [Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information)。

上一章提到，这些缓存凭据保存在 SECURITY 注册表配置单元中。本书不再深入讨论其内部存储方式，因为该实现可能会随着 Windows 版本变化。

#### 登录会话与控制台会话

`LsaLogonUser` 请求本地安全机构执行登录操作。身份验证成功后，相关身份验证包和 LSA 建立登录会话（Logon Session），并构造与该会话相关的安全上下文及访问令牌。本节讨论这一过程所涉及的会话信息，而不是某一种认证协议的所有实现细节。

第 4 章介绍过访问令牌的 Authentication ID。它是一个局部唯一标识符（Locally Unique Identifier，LUID），用于标识令牌所代表的登录会话。Token ID 则标识具体的令牌对象；因此，同一登录会话可以被多个不同 Token ID 的令牌引用。复制令牌、创建主令牌或模拟令牌时，不能仅凭 Token ID 的变化就断定发生了新的身份验证。反过来，若 Authentication ID 不同，则表示令牌引用的是不同的登录会话。Windows Session ID 又是另一项信息，用于标识终端服务/交互会话，不能与 Authentication ID 混为一谈。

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

本例中同一个用户对应两个登录会话，与示例所展示的 UAC 登录及令牌拆分行为有关。第 4 章已介绍过 UAC；后面的令牌创建部分将结合此处输出进一步解释相关登录会话与令牌之间的关系。

输出中的 `LogonId` 是标识 LSA 登录会话的 LUID；`SessionId` 则是与该登录会话记录关联的 Terminal Services 会话编号。它们描述不同层次：一个 Windows 交互会话可以包含用户、DWM、UMFD 等多个 LSA 登录会话。`Session` 字段为 0 是有效值，常见于服务和非交互式系统上下文，并不表示没有登录会话。访问令牌也有独立的 `TokenSessionId` 信息；通常它与创建该令牌时的终端会话一致，但具有 `SeTcbPrivilege` 且满足系统检查的调用者可以通过 `SetTokenInformation(TokenSessionId)` 修改令牌的会话编号。因此，不能把 `AuthenticationId` 与 `SessionId` 当成同一个标识，也不能认为它们之间存在不可改变的一一映射。参见 [Microsoft：SECURITY_LOGON_SESSION_DATA](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ns-ntsecapi-security_logon_session_data) 和 [TOKEN_INFORMATION_CLASS](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ne-winnt-token_information_class)。

![Logon ID、Token ID 与 Session ID](./image/diagrams/logon-id-session-id.svg)

*补充示意图：示意同一交互会话中多个登录安全上下文，以及多个令牌可引用同一登录会话。编号仅用于区分关系。*

`Get-NtLogonSession` 显示的是 LSA 登录会话记录中的 `Session` 字段；`Get-NtConsoleSession` 则查询 Windows Terminal Services 会话本身。前者回答“这个登录上下文关联哪个 Windows 会话”，后者回答“系统有哪些控制台或远程交互会话，以及它们当前处于什么状态”。代码清单 12-3 使用 `Get-NtConsoleSession` 查看 Windows 会话信息。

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

可以看到，控制台会话 0 包含服务登录会话，例如 Local System、Network Service 和 Local Service。Local System 登录会话也用于在控制台会话 2 中运行的 LogonUI 进程。右下方的控制台会话 1 则包含同一用户的两个登录会话：一个对应 UAC 管理员完整令牌，另一个对应经过筛选的令牌。两个登录会话各有自己的 LUID；这不意味着创建了两个 Windows Terminal Services 会话。

##### 登录会话的引用生命周期

登录会话不是简单地与某个进程或桌面窗口同生共死。身份验证成功后，身份验证包建立登录会话，并向 LSA 返回创建访问令牌所需的信息；令牌中的 `AuthenticationId` 保存该登录会话的 LUID。创建令牌时，登录会话的引用计数增加；复制令牌、为进程创建主令牌、生成模拟令牌等操作也会增加相应引用。令牌及其副本不再使用并被释放后，引用计数才会递减；当计数归零时，LSA 才删除该登录会话。

因此，关闭某个进程或关闭一个令牌句柄，并不必然意味着登录会话立即消失：只要另一个进程、线程或令牌副本仍然引用该登录上下文，登录会话就可能继续存在。反过来，身份验证失败时，身份验证包不应留下一个未清理的登录会话；若它必须先建立会话才能完成后续验证，则验证失败时必须删除该会话。参见 [Microsoft：LSA Logon Sessions](https://learn.microsoft.com/en-us/windows/win32/secauthn/lsa-logon-sessions)。

#### 网络凭据

安全包可以管理与登录会话相关联的网络认证凭据，使应用访问其他服务时不必重复要求用户输入信息。可用凭据的种类与保留条件取决于登录类型、认证包、登录方式及系统保护策略。普通 Network 登录通常不会为服务端提供可任意用于后续网络认证的用户凭据；NetworkCleartext 则是具有不同凭据处理语义的登录类型。其名称描述本地登录接口如何处理凭据，不应直接理解为某个网络协议必然以明文传输密码。

新凭据（NewCredentials）登录类型的行为有所不同：它不会对另一个用户执行新的本地身份验证。相反，系统会复制调用者当前的本地身份上下文，建立新的登录会话，并将调用者提供的凭据仅用于后续出站网络身份验证。

这种方式允许用户在本地继续使用原来的身份，同时在访问远程资源时使用另一组凭据。新凭据不会在创建登录会话时立即向域控制器验证；只有在后续实际使用这些凭据进行网络身份验证时，系统才会验证它们。因此，即使提供了错误的凭据，`LogonUserW` 的 `NewCredentials` 登录也可能成功返回，而错误会在凭据真正用于访问网络资源时才显现。该登录类型在 Win32 `LogonUserW` 中仅支持 `LOGON32_PROVIDER_WINNT50`，不能使用 `LOGON32_PROVIDER_DEFAULT`。

后续章节会进一步介绍网络身份验证，以及它如何使用登录会话中保存的网络凭据。

##### 补充原理：身份上下文与凭据缓存

用户账户是一种身份记录，可以由 SID 唯一标识。登录会话是某次认证或相应登录操作建立的本机安全上下文记录，使用 Logon ID（LUID）区分。访问令牌则是内核管理的安全对象，用来表达某个进程或线程进行访问时所代表的身份及授权属性。

这三者不能互相替代。同一用户可能通过桌面、远程桌面、计划任务等方式形成不同登录会话；同一登录会话也可能关联多个令牌实例。令牌的 Authentication ID 关联登录会话，而 Token ID 区分令牌对象。Windows Session ID 则描述会话环境，不是账户 SID 或登录会话的唯一身份标识。

**容易混淆的三类缓存或记录**

| 数据 | 管理目的 | 与登录状态的关系 |
| --- | --- | --- |
| 缓存域登录信息 | 支持域控制器不可达时的适用本地交互式登录 | 可在后续登录中使用，不表示当前存在在线域会话 |
| 安全包管理的登录会话凭据 | 支持该安全上下文的后续身份验证 | 受登录类型、凭据形式及保护策略影响 |
| Kerberos 票据缓存 | 保存特定登录上下文中的票据及相应凭据 | 受票据有效期、续订、登录会话及安全包管理规则约束 |

同一台计算机可能同时存在上述不同数据。缓存域登录成功不等于已经取得 TGT；存在 TGT 也不等于当前所有应用会话都已经完成远程认证。

资源访问时，系统关注的是请求对应的有效访问令牌及资源安全描述符，而不是重新让用户输入密码，也不是通过查询缓存中是否存在 TGT 来直接决定是否允许文件访问。阅读第 4 章的访问令牌、第 12 章的登录会话和第 14 章的 Kerberos 时，应将这三部分知识连贯起来。

参考：[LSA Logon Sessions](https://learn.microsoft.com/en-us/windows/win32/secauthn/lsa-logon-sessions)、[LSA Authentication Functions](https://learn.microsoft.com/en-us/windows/win32/secauthn/authentication-functions)、[Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information)、[Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication)、[MS-NRPC：NETLOGON_INTERACTIVE_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/af76351f-ef69-46bc-a451-e4c4b99bac4a)。

#### 令牌创建

登录会话建立后，LSA 根据认证结果和本机安全策略收集创建访问令牌所需的信息，例如用户 SID、组 SID、特权、Authentication ID 以及其他安全属性。这些数据随后通过相应内核接口构造令牌对象。本书以 `NtCreateToken` 说明底层令牌创建机制；具体系统路径还取决于登录类型、认证包及安全配置。

令牌中的组身份并非只来自一种目录查询。以域用户的 Winlogon 交互登录为例，域认证可以提供账户及组相关授权信息，本机还会依据本地组关系、登录类型和本地安全策略构造最终的组及特权集合。本地账户登录则主要使用本机账户及安全策略信息。表 12-3 展示了示例用户 *alice* 的组分配结果。

| 组名 | 组来源 |
| --- | --- |
| `MINERAL\alice` | 域用户账户 |
| `MINERAL\Domain Users` | 域组成员资格 |
| `Authentication authority asserted identity` | 认证机构基于凭据持有证明断言身份时加入 |
| `NT AUTHORITY\Claims Valid` | 账户域中的声明被查询等适用条件满足时加入 |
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

接下来是域组成员资格。这些组来自前一章讨论过的通用组和全局组范围。在本例中，*alice* 属于 *Domain Users* 组。另外两项不是每次登录都会无条件加入的普通组，而是取决于身份验证和声明处理结果的上下文 SID。*Authentication authority asserted identity*（`S-1-18-1`）表示认证机构基于客户端持有凭据的证明断言了客户端身份；Kerberos KDC 可以在适用的认证流程中提供这一 SID。与之不同，*Claims Valid*（`S-1-5-21-0-0-0-497`）表示账户域中的声明已被查询；如果跨越林边界，还可能涉及声明转换。它们描述认证机构的身份断言和声明处理上下文，不应当作授予一般资源访问权的业务组。相关定义见 [MS-DTYP：Well-Known SID Structures](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/81d92bba-d22b-4a8c-908a-554ab29148ab)。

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

对于属于 Administrators 等管理组、且适用管理员批准模式的账户，交互式登录在启用 UAC 的情况下通常会产生一对关联的令牌：完整管理员令牌和经过筛选的标准用户令牌。筛选令牌会移除或禁用部分管理组与特权；完整令牌保留相应的管理能力。两者通过 LinkedToken 关系关联，但并不因此共享同一个 Authentication ID：这对令牌可分别引用不同的登录会话 LUID。初始桌面通常使用筛选令牌，用户同意提升后，获准启动的进程才使用完整令牌。这也解释了为什么代码清单 12-2 中同一个账户可能出现两个关联的登录会话。事件 4624 版本 2 的 `Linked Logon ID` 字段记录配对登录会话的 LUID；它关联的是登录会话，不是 `LinkedToken` 句柄本身。UAC 的完整令牌与筛选令牌具有不同的 `AuthenticationId`，但通常处于同一个 Windows `SessionId`。是否拆分取决于账户类型、登录路径和 UAC 策略，不能仅凭账户名称判断。参见 [Microsoft：事件 4624](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4624) 和 [Google Project Zero：Windows Administrator Protection](https://projectzero.google/2026/26/windows-administrator-protection.html)。

可以通过调整系统的 UAC 设置禁用令牌拆分。内置 *Administrator* 账户的 SID 最后一个 RID 固定为 500；在默认策略下，该账户不启用 Admin Approval Mode，因此使用完整管理员令牌，不创建 UAC 受限令牌与完整令牌的关联对。此行为由策略“User Account Control: Admin Approval Mode for the built-in Administrator account”控制，对应注册表值 `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\FilterAdministratorToken`：默认值 `0` 表示禁用，设为 `1` 后，内置 Administrator 也进入 Admin Approval Mode，按 UAC 规则使用受限令牌并在获准提升时使用完整令牌。因此，RID 500 只标识内置账户，不能单独作为“必定跳过令牌拆分”的判断条件。参考：[Microsoft：User Account Control settings and configuration](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/settings-and-configuration)、[MS-GPSB：FilterAdministratorToken](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpsb/7c705718-f58e-4886-8057-37c8fd9aede1)。

### 使用 NtObjectManager 获取登录令牌

前面介绍的是原生 `LsaLogonUser` 的调用契约。下面的 PowerShell 示例则演示如何通过 NtObjectManager 的 `Get-NtToken -Logon` 获取登录令牌；需要注意，它并不是对原生 `LsaLogonUser` 的直接调用。

原生 `LsaLogonUser` 的 `SeTcbPrivilege` 要求取决于调用参数：普通登录请求在不使用子身份验证包、不以需要模拟令牌的方式调用 `KERB_S4U_LOGON`，且 `LocalGroups` 为空时，可以通过 `LsaConnectUntrusted` 取得不受信任的 LSA 连接句柄执行登录。只有使用子身份验证包、以特定方式使用 `KERB_S4U_LOGON` 请求模拟令牌，或传入非空 `LocalGroups` 时，调用者才需要 `SeTcbPrivilege`。需要受信任 LSA 连接的登录进程可以使用 `LsaRegisterLogonProcess`；这与普通应用建立不受信任连接是两种不同的权限路径。因而，知道用户名和密码通常足以发起普通登录，但不意味着调用者可以任意向目标令牌添加组 SID。参见 [Microsoft：LsaLogonUser](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsalogonuser)、[LsaConnectUntrusted](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsaconnectuntrusted) 和 [LsaRegisterLogonProcess](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsaregisterlogonprocess)。

**本例的实际调用路径：** 当前仓库使用的 NtObjectManager 版本中，`Get-NtToken -Logon` 先进入 `GetNtTokenCmdlet.GetLogonToken`，再调用库内部的 `Win32Security.LsaLogonUser` 辅助方法；该辅助方法实际调用 `Advapi32!LogonUserW`，而不是 `Secur32!LsaLogonUser`。如果指定 `-AdditionalGroup`，实现则改用 `LogonUserExExW`。这里的辅助方法名称是 NtObjectManager 的内部命名，不代表底层调用了同名原生 API。参见该版本的 [`GetNtTokenCmdlet`](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/852b1586b8c4527f8be3f486801e4830220c76d0/NtObjectManager/Cmdlets/Object/GetNtTokenCmdlet.cs#L589-L623)、[`Win32Security`](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/852b1586b8c4527f8be3f486801e4830220c76d0/NtCoreLib/Win32/Security/Win32Security.cs#L604-L655) 和 [`SecurityNativeMethods`](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/852b1586b8c4527f8be3f486801e4830220c76d0/NtCoreLib/Win32/Security/Interop/SecurityNativeMethods.cs#L751-L768)。原生 `LsaLogonUser` 则由 `LsaLogonHandle.LsaLogonUser` 直接封装，调用时显式提供身份验证包、来源名称、`TOKEN_SOURCE` 和包专用认证数据。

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

然后调用 `Get-NtToken`，指定用户名、域名和密码。本例将域设置为本地计算机名，表示使用本机 SAM 中的账户进行身份验证。未指定 `-LogonProvider` 时，cmdlet 使用 `LOGON32_PROVIDER_DEFAULT`；这通常表示 Negotiate，但若域名为 NULL 且用户名不是 UPN 格式，则会使用 NTLM。可以指定不同的登录类型；这里选择 `Network`，因为 Win32 `LogonUserW` 对该登录类型返回模拟令牌，适合演示身份验证与令牌检查，而不要求创建交互式桌面进程。`LogonUserW` 对其他常见登录类型通常返回主令牌；`Network` 是明确的例外。是否允许这次登录，取决于被验证的账户在本机是否获授 `SeNetworkLogonRight`（从网络访问此计算机）。如果同一账户也适用 `SeDenyNetworkLogonRight`，拒绝优先。这里检查的是被验证账户的登录权利，不是调用者令牌中的特权。其他登录类型适用各自的登录权利及策略。参见 Microsoft 的 [LogonUserW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-logonuserw) 和[网络登录拒绝策略](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/deny-access-to-this-computer-from-the-network)。

> **注意**
>
> 如果目标计算机启用了[使用空密码的本地账户只允许进行控制台登录](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/accounts-limit-local-account-use-of-blank-passwords-to-console-logon-only)策略，本例中的本地账户不能用空密码完成 `Network` 登录。这是对本地账户的策略限制，不是 `LsaLogonUser` 对所有账户一概施加的限制；这项策略不影响物理控制台登录，也不适用于域账户。

登录类型会影响登录会话的建立方式、令牌类型以及后续凭据处理，但不能把它理解为只负责选择主令牌或模拟令牌。Microsoft 对原生 `LsaLogonUser` 明确说明：`Interactive` 和 `Batch` 会生成主令牌，`Network` 会生成模拟令牌；Win32 `LogonUserW` 对 `Network` 登录也返回模拟令牌。其他类型的具体行为还应结合相应登录路径理解。表 12-5 总结常见行为，不应被当作所有 Windows 版本和所有身份验证包都必须遵守的无例外映射。主令牌与模拟令牌也可在满足访问权限和模拟级别要求时通过复制或转换得到。

表 12-5. 常见登录类型与令牌行为

| 登录类型 | 常见令牌行为 | 关键区别 |
| --- | --- | --- |
| Interactive | 主令牌 | 用于本地交互式登录；可建立桌面登录上下文。 |
| Batch | 主令牌 | 用于计划任务等批处理登录；通常由任务计划程序管理所需凭据。 |
| Service | 主令牌 | 由服务控制管理器（SCM）用于启动服务进程；受服务登录权利和服务配置约束。 |
| Network | 模拟令牌 | 用于访问本机网络服务；通常不向目标计算机提供可供再次向外认证的可重用用户凭据。 |
| NetworkCleartext | 主令牌（Win32 `LogonUserW`） | 认证包保留可用于后续认证的用户名和密码；“Cleartext”描述凭据交给认证包的形式，不表示密码必然以明文在网络上传输。 |
| NewCredentials | 主令牌 | 复制当前本地身份上下文，但为后续出站网络连接指定另一组凭据；`LogonUserW` 仅允许与 `LOGON32_PROVIDER_WINNT50` 配合使用，且不支持 gMSA。 |
| RemoteInteractive | 主令牌 | 用于远程桌面等远程交互式登录；建立独立的登录/桌面上下文。 |
| Unlock | 使用现有登录上下文 | 用于解锁已存在的工作站会话，不应理解为每次解锁都创建一个全新的用户登录会话。 |
| CachedInteractive | 主令牌 | 使用本机缓存的域登录信息完成适用的交互式登录，不代表完成在线域控制器或 KDC 认证。 |

**注意：** 上表描述的是典型登录语义，而不是仅由登录类型决定的全部安全结果。令牌中的组、特权、完整性级别和会话信息还取决于账户、认证包、本机策略及登录流程。

还要区分“登录类型”和“登录会话中是否保留可重用凭据”。例如，Network 登录通常不会在目标计算机的 LSA 登录会话中保留可供再次向其他网络资源认证的用户凭据；NetworkCleartext、Batch、Service 和 RemoteInteractive 等场景则可能保留可重用凭据，具体形式可能是密码、密码哈希或 Kerberos 票据。NewCredentials 会为出站连接使用另一组凭据，而不改变本地令牌所代表的用户身份。缓存交互式登录则是使用本机缓存完成登录，并不表示本次登录已经联系域控制器。此处的“保留”描述 LSASS 中登录会话的凭据暴露面，不等于应用程序可以直接读取明文密码。可参阅 Microsoft 的[登录类型与凭据暴露参考](https://learn.microsoft.com/en-us/windows-server/identity/securing-privileged-access/reference-tools-logon-types)。

代码清单 12-4 中的命令通过 `LogonUserW` 返回了一个模拟令牌。`LOGON32_LOGON_NETWORK` 是该 API 的高性能登录类型，不会为该登录缓存凭据。如果将这个模拟令牌复制为主令牌并用它启动进程，该进程通常不能再通过 Windows 网络重定向器访问其他受访问控制的网络资源；这与普通交互式登录令牌的网络访问能力不同。你可能会疑惑：如果令牌属于另一个用户，而调用者没有启用 `SeImpersonatePrivilege`，为什么仍然允许模拟它？

这里涉及令牌的 Origin（起源登录会话）信息。Windows 的 `ImpersonateLoggedOnUser` 等模拟函数允许在若干条件下执行模拟：调用者具有 `SeImpersonatePrivilege`；或者目标令牌是由调用者（或其登录会话中的进程）通过 `LogonUser` / `LsaLogonUser` 使用显式凭据创建的；或者目标身份与调用者相同。因而，示例并不是“因为 Origin ID 与 Authentication ID 相同，所以任何令牌都可模拟”，而是显式凭据创建令牌这一情形适用系统规定的例外。该例外仍受令牌句柄访问权限和模拟级别约束：传给 `ImpersonateLoggedOnUser` 的令牌必须达到 `SecurityImpersonation` 或 `SecurityDelegation` 级别；`SecurityIdentification` 只能用于读取客户端身份并执行访问验证，不能让线程以客户端身份访问本机资源；`SecurityAnonymous` 则连客户端身份信息也不向服务器公开。即使调用者拥有 `SeImpersonatePrivilege`，也不能把 Identification 级别的令牌提升为可模拟令牌。

`TOKEN_ORIGIN` 中的 `OriginatingLogonSession` 记录令牌来源登录会话的 LUID；对于网络身份验证产生的令牌，该字段可能为零。因此，不应把 Origin ID 当作每个令牌都必然等于其 Authentication ID 的字段。代码清单 12-5 展示的是本例显式凭据登录路径下的具体结果，而不是所有登录类型的普遍规律。参见 Microsoft 的 [ImpersonateLoggedOnUser](https://learn.microsoft.com/zh-cn/windows/desktop/api/securitybaseapi/nf-securitybaseapi-impersonateloggedonuser) 和 [TOKEN_ORIGIN](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-token_origin)。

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

不过，模拟该令牌仍有一个限制：如果被验证的账户属于 *Administrators* 等需要 UAC 管理员批准模式处理的强权限主体，而身份验证使用的登录类型不是 `Interactive`，该调用路径可能不会像交互式登录那样创建一对完整与筛选令牌，而是返回具有高完整性级别的完整令牌。具有高完整性级别的令牌不能由中等完整性级别的进程直接模拟。需要注意，这里讨论的是本地 `LsaLogonUser` 调用所采用的登录类型与 UAC 令牌拆分行为；远程网络登录还可能受到本地账户远程 UAC 限制等其他策略影响，不能把两种机制混为一谈。

由于返回的令牌句柄具有写访问权限，可以先将令牌的完整性级别降低为中等，再尝试模拟。代码清单 12-6 展示了这一过程。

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

你会发现创建新进程会失败。这不是因为目标令牌不是有效令牌，而是因为“持有令牌句柄”和“有权把该令牌指定为新进程的主令牌”是两件不同的事。`CreateProcessAsUserW` 的调用者通常需要 `SeIncreaseQuotaPrivilege`；如果目标令牌不是调用者可直接分配的令牌，还可能需要 `SeAssignPrimaryTokenPrivilege`。如果目标令牌只是调用者自身主令牌的受限版本，则不需要 `SeAssignPrimaryTokenPrivilege`。因此，普通用户即使通过凭据成功取得一个主令牌，也不代表可以任意用它创建另一安全主体的进程。目标令牌必须是主令牌，句柄还必须具有 `TOKEN_QUERY`、`TOKEN_DUPLICATE` 和 `TOKEN_ASSIGN_PRIMARY` 等 API 要求的访问权限。

如果以管理员身份重新运行该命令，`New-Win32Process` 可能改用另一条创建路径。它首先尝试调用 `CreateProcessAsUserW`；失败后，模块可以回退到 `CreateProcessWithTokenW`。后者明确要求调用进程具有 `SeImpersonatePrivilege`，但不以 `SeAssignPrimaryTokenPrivilege` 或 `SeIncreaseQuotaPrivilege` 作为该 API 的调用前提。传入的令牌仍必须是主令牌，且句柄必须具有 `TOKEN_QUERY`、`TOKEN_DUPLICATE` 和 `TOKEN_ASSIGN_PRIMARY` 访问权限。管理员令牌通常包含 `SeImpersonatePrivilege`，但这不是“管理员组成员身份自动等于任意令牌模拟权”；特权必须实际存在于调用令牌中，并处于可用状态。`SeImpersonatePrivilege` 允许在满足认证和模拟规则时代表客户端执行操作，它本身既不创建令牌，也不自动授予目标令牌的所有权或任意进程访问权。

`CreateProcessWithTokenW` 也有自身限制。例如，在终端服务环境中，它会在调用者所在的会话中创建进程，而不是自动切换到目标令牌的 Session ID；需要指定目标会话时，应使用适当的 `CreateProcessAsUserW` 路径。它也不支持 `CreateProcessAsUserW` 的所有功能。参见 [CreateProcessAsUserW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw) 和 [CreateProcessWithTokenW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithtokenw)。

此外，非管理员用户也可以使用另一条路径创建以其他用户身份运行的进程：`CreateProcessWithLogonW`。该 API 接收用户名、域名和密码，而不是现成的令牌句柄；调用者不需要特殊特权；在默认登录模式下，目标账户必须获准在本机执行交互式登录（`SeInteractiveLogonRight`），并且调用仍可能受账户限制和安全策略影响。默认模式会通过系统登录机制验证凭据并创建目标进程；若使用 `LOGON_NETCREDENTIALS_ONLY`，新进程沿用调用者的本地令牌，只为出站网络连接指定凭据，系统不会在创建进程时验证这些凭据。该 API 不能由运行在 `LocalSystem` 身份下的进程调用，因为调用进程必须具有登录 SID；以 SYSTEM 身份运行的服务应改用 `CreateProcessAsUserW` 或 `CreateProcessWithTokenW`，并提供适用的用户令牌。三种 API 的边界可概括为：`CreateProcessAsUserW` 使用现成主令牌，通常检查 `SeIncreaseQuotaPrivilege`，并可能需要 `SeAssignPrimaryTokenPrivilege`；`CreateProcessWithTokenW` 使用现成主令牌并要求 `SeImpersonatePrivilege`；`CreateProcessWithLogonW` 使用凭据建立登录上下文，不要求调用者拥有特殊特权，但要求目标账户允许本地交互式登录。`SeTcbPrivilege` 不是这三种进程创建 API 的通用前置条件。参见 [Microsoft：CreateProcessAsUserW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw)、[CreateProcessWithTokenW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithtokenw) 和 [CreateProcessWithLogonW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithlogonw)。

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

这里我们读取*alice*用户的凭据，并使用`New-Win32Process`创建新进程，通过`Credential`参数指定凭据。这将调用`CreateProcessWithLogonW` API。

该API会返回进程和线程句柄以供使用。例如，我们可以查询进程用户，结果显示它是使用*alice*用户的认证令牌创建的。

该 API 不允许你任意指定用户的登录类型（默认使用交互式登录），但可以在 `LogonFlags` 参数中指定 `NetCredentialsOnly` 标志，以改用 `NewCredentials` 登录类型。对直接调用 `LogonUserW` 的代码而言，`LOGON32_LOGON_NEW_CREDENTIALS` 仅支持 `LOGON32_PROVIDER_WINNT50`；Microsoft 还明确说明该登录类型不支持 gMSA。

### 服务登录类型

服务控制管理器（Service Control Manager，SCM）负责读取服务配置，并在启动服务时使用配置的账户执行服务登录。登录成功后，系统取得相应访问令牌，并将其用于服务进程；该令牌决定服务访问文件、注册表、命名管道等受保护对象时所代表的主体。服务可以独占一个进程，也可以与其他服务托管在共享进程中，因此“一个服务”与“一个进程”并不总是一一对应。普通本地或域账户要以服务身份登录，必须具有 `SeServiceLogonRight`（作为服务登录）；如果该账户也适用 `SeDenyServiceLogonRight`，拒绝优先。这两项决定账户能否完成服务登录，不决定服务进程启动后能访问哪些资源。服务还必须获得资源 ACL、组成员资格及令牌特权所需的授权。参见 Microsoft 的[服务用户账户](https://learn.microsoft.com/en-us/windows/win32/services/service-user-accounts)和[作为服务登录](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/log-on-as-a-service)。

然而，LSA 还支持若干预定义的服务或服务相关安全主体。其中，LocalSystem、LocalService 和 NetworkService 是 Windows 内置服务账户；IUSR 则是 IIS 匿名身份验证使用的内置安全主体。它们具有固定的众所周知 SID，不应将它们都视为普通 SAM 用户账户。表 12-6 列出本节要讨论的四个主体。通过指定域名为 `NT AUTHORITY`、选择服务登录类型及相应用户名，可以在具备所需权限的条件下请求创建相应令牌。

| 用户名                           | 用户 SID |
| :------------------------------- | :------- |
| IUSR                             | S-1-5-17 |
| SYSTEM                           | S-1-5-18 |
| LOCAL SERVICE 或 LocalService    | S-1-5-19 |
| NETWORK SERVICE 或 NetworkService | S-1-5-20 |

*LocalSystem*（`NT AUTHORITY\SYSTEM`）具有极高的本地权限，通常能够访问本机的大多数系统资源，并以计算机账户身份访问网络。LocalService 和 NetworkService 则是为服务设计的低权限身份：它们在本机通常只有接近普通用户的权限，区别在于访问网络时使用的身份不同——LocalService 通常使用匿名凭据，NetworkService 使用计算机账户凭据。

`SeImpersonatePrivilege` 不是 LocalService 或 NetworkService 独有的特权。默认用户权利分配还包括 `Administrators` 和 `NT AUTHORITY\SERVICE`；由 SCM 启动的服务进程会在令牌中包含内置 Service 组（`S-1-5-6`），因此通常也会取得这项用户权利。不过，服务的 `RequiredPrivileges` 配置可以让 SCM 在启动时从进程令牌中移除未列出的特权，所以不能仅凭账户名称或“由 SCM 启动”就断言运行中的令牌一定保留 `SeImpersonatePrivilege`。IUSR 用于 IIS 匿名访问，不应与 Service 组或 LocalService、NetworkService 的默认权利分配混为一谈。参见 [LocalSystem Account](https://learn.microsoft.com/en-us/windows/win32/services/localsystem-account)、[LocalService Account](https://learn.microsoft.com/en-us/windows/win32/services/localservice-account)、[NetworkService Account](https://learn.microsoft.com/en-us/windows/win32/services/networkservice-account)、[Impersonate a client after authentication](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/impersonate-a-client-after-authentication) 和 [IUSR](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups)。

*IUSR* 是 IIS 匿名身份验证默认使用的内置安全主体之一。当请求没有提供用户凭据且站点启用了匿名身份验证时，IIS 会使用配置的匿名身份（默认通常为 *IUSR*）代表该请求进行身份验证和授权。实际访问文件或其他资源时使用的安全上下文，还取决于 IIS 的匿名身份验证设置、应用程序池身份及应用程序是否启用了模拟；不能笼统认为所有请求都会在整个处理过程中始终以 IUSR 令牌运行。使用受限的匿名身份，可以避免把匿名请求直接赋予应用程序池或其他高权限账户的全部访问能力。

#### 虚拟服务账户与服务 SID

Windows 还支持虚拟服务账户（Virtual Service Account），名称通常为 `NT SERVICE\<ServiceName>`。它是系统自动管理的本地登录身份，与 `LocalService`、`NetworkService` 这类可由多个服务共用的预定义账户不同。管理员无须为虚拟账户分配或维护密码。

虚拟服务账户的主要安全价值是为服务提供独立的本地登录身份。管理员可以在文件、注册表、命名对象等资源的 ACL 中授予 `NT SERVICE\<ServiceName>` 对应 SID 所需的最小权限，而不必把多个服务都加入同一个宽泛的本地用户组。若服务以虚拟服务账户登录，该 SID 就是令牌所代表的用户身份；如果服务改用 LocalSystem、NetworkService 或域账户登录，SCM 仍可以把该服务的 SID 作为附加组加入服务进程令牌。`SERVICE_SID_TYPE` 配置控制的是这项附加服务 SID 的加入方式，而不是服务实际使用哪个账户登录。

虚拟服务账户回答的是「以哪个账户身份登录」；服务 SID 类型回答的是「SCM 是否把该服务 SID 作为附加组放入进程令牌，以及是否把它列为受限 SID」。这里的 `UNRESTRICTED` 和 `RESTRICTED` 描述的是服务 SID 在令牌中的状态，不是说整个进程令牌因此变成了“无限制”或“受限”令牌。`SERVICE_SID_TYPE_NONE` 不添加附加服务 SID；`SERVICE_SID_TYPE_UNRESTRICTED` 将服务 SID 作为启用的组 SID 加入进程令牌，使资源 ACL 可以单独授权该服务；`SERVICE_SID_TYPE_RESTRICTED` 则包含 Unrestricted 的行为，并把该服务 SID 额外加入令牌的 Restricted SID 列表。若服务本身以 `NT SERVICE\<ServiceName>` 虚拟账户登录，该 SID 仍然作为令牌的用户 SID 存在；`NONE` 只表示 SCM 不再额外注入服务组 SID。

| 服务 SID 类型 | 令牌中的处理方式 | 安全效果 |
| --- | --- | --- |
| `SERVICE_SID_TYPE_NONE` | 不添加服务 SID | 兼容性模式；无法仅凭该服务 SID 对服务资源进行独立授权。 |
| `SERVICE_SID_TYPE_UNRESTRICTED` | 将服务 SID 作为启用的组 SID 加入进程令牌 | 资源 DACL 可以允许或拒绝该服务 SID；但不会因此对服务进程实施 Restricted SID 双重检查。 |
| `SERVICE_SID_TYPE_RESTRICTED` | 添加普通服务 SID，并将其加入 Restricted SID 列表 | 在普通 SID 检查之外，还必须通过受限 SID 检查；适合进一步限制服务可访问的资源。 |

![服务登录账户与服务 SID 的关系](./image/diagrams/service-account-and-service-sid.svg)

*补充示意图：登录账户决定令牌代表的用户身份和网络凭据；服务 SID 类型独立控制每服务 SID 如何进入进程令牌；服务登录 SID 则标识登录会话。*

SCM 还会把服务登录 SID 和 Local SID（`S-1-2-0`）加入服务进程令牌。启用 Restricted 模式时，Restricted SID 列表另外包含 World SID（`S-1-1-0`）、服务登录 SID 和写入受限 SID（`S-1-5-33`）；其中写入受限 SID 用于写入受限访问检查，不能把它与整个 Restricted SID 列表的第二次访问检查混为一谈。SCM 还会在服务进程令牌对象的安全描述符中加入允许服务登录 SID 完全访问该令牌对象的 ACE。服务登录 SID（通常形如 `S-1-5-5-X-Y`）是登录会话相关的 SID，不是服务 SID（`S-1-5-80-...`）。若多个服务托管在同一进程中，只要其中一个服务配置为 `SERVICE_SID_TYPE_RESTRICTED`，同一进程中的其他服务也必须采用该类型；这是因为 Restricted SID 限制施加在共享的进程令牌上，而不是为每个服务自动创建独立的线程令牌。该配置变更要到系统下一次启动时才生效。参见 [Microsoft：SERVICE_SID_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winsvc/ns-winsvc-service_sid_info) 和 [Raymond Chen：Windows service SID types](https://devblogs.microsoft.com/oldnewthing/20231004-00/?p=108849)。

虚拟服务账户在本机仍以服务自身的身份访问资源；在加入域的计算机上，它访问网络资源时使用计算机账户的凭据，远端看到的通常是 `DOMAIN\COMPUTER$`。因此，给某个虚拟账户授予本地文件权限，并不会让它在远端也以这个虚拟账户出现。若服务需要独立的域身份访问远程资源，可评估组托管服务账户（gMSA）。

组托管服务账户（gMSA）与虚拟服务账户也不能混为一谈。gMSA 是 Active Directory 中的域账户对象，可以让多个获授权的 Windows Server 域成员主机以同一个域身份运行服务。gMSA 依赖 Windows Server 2012 或更高版本的 AD DS/KDS 能力；域和林功能级别应满足相应版本要求，并且域内必须建立并复制 KDS 根密钥。域控制器通过 Key Distribution Service（KDS）和根密钥计算 gMSA 的托管密码；授权主机从 AD DS 的 `msDS-ManagedPassword` 属性取得密码材料。密码检索权限由 gMSA 对象上的 `msDS-GroupMSAMembership` 安全描述符控制，PowerShell 的 `PrincipalsAllowedToRetrieveManagedPassword` 参数用于配置获准的计算机账户或安全组。能够通过 LDAP 连接域控制器，并不等于主机自动获准读取该属性。

每台要运行该 gMSA 的主机都必须先安装并验证账户。`Install-ADServiceAccount` 会检查当前计算机是否有资格托管该账户，并准备本地使用所需的状态；`Test-ADServiceAccount` 可验证主机是否能够使用它。配置 Windows 服务时，服务账户名称使用 `DOMAIN\gmsaName---
summary: 《Windows Security Internals》第3卷围绕本地安全机构（LSA）与 Windows 身份验证体系展开，介绍 SAM/SECURITY 数据库、LSA Secrets、SSPI/SSP、Active Directory 目录结构与安全描述符、交互式登录、NTLM 与中继、Kerberos 票据与委派，以及协商身份验证、凭据保护、审计和实验域搭建。
---

## 10. Windows 身份验证

Windows 身份验证的任务是确认用户或其他安全主体的身份，并为后续操作建立相应的安全上下文。以交互式登录为例，用户提交凭据后，系统调用适用的身份验证组件验证凭据；验证成功后，LSA 建立登录会话，并根据认证结果及本机安全策略创建访问令牌。进程随后在该令牌所代表的安全上下文中运行，系统据此执行后续授权检查。

身份验证与授权是两个不同阶段：身份验证回答“当前主体是谁”，授权则判断该主体是否可以执行某项操作。成功通过身份验证，并不意味着主体自动获得对所有本地或远程资源的访问权限。

Windows 身份验证由多个相互协作的组件和接口构成。本章及下一章介绍身份验证的基本概念、本地账户与安全策略的存储方式，以及如何检查这些配置。随后将讨论交互式登录，即用户登录 Windows 并建立本地会话的过程。后续章节转向网络身份验证：客户端通过网络向远程服务证明身份，服务再根据建立的安全上下文执行授权检查。例如，客户端通过 SMB 访问文件共享时，文件服务器必须确认请求代表哪个安全主体，并判断该主体是否有权访问共享及其文件。

本章先区分本地身份验证与域身份验证，再介绍本地账户及安全策略的存储位置，以及如何通过 PowerShell 查询这些配置。随后将进一步介绍本地账户数据库的组织方式，以及 Windows 如何保存和使用密码验证材料。

涉及域身份验证的实验需要相应的域环境。可以按照附录 A 建立独立的域网络虚拟机；本章中的许多本地账户示例则不依赖域。凡是需要域控制器或域账户的命令，都应在具备相应配置的实验环境中执行。命令输出可能因 Windows 版本、账户状态和实验环境而异，阅读时应重点理解其反映的安全机制，而不是将示例输出视为固定结果。

### 补充原理：Windows 身份验证体系的分层

本卷会反复出现一些名称相近、职责却不同的组件：LSA、LSASS、Authentication Package、SSP、SSPI，以及负责对象访问检查的 SRM。它们共同构成 Windows 安全体系，但分别处于不同层次，不能将它们视为同一种服务或相互替代的接口。

![Windows 身份验证体系：登录与网络安全上下文](./image/diagrams/windows-authentication-architecture.svg)

*补充示意图：本地登录接口和网络安全接口具有不同入口，可利用共同的身份验证组件和安全策略。应用安全上下文与内核令牌并非同一种对象；图示为职责关系，不表示所有调用都必须经过同一条内部函数路径。*

| 名称 | 所在层次与职责 |
| --- | --- |
| LSASS（Local Security Authority Subsystem Service） | Windows 系统进程，承载 LSA 相关服务及安全组件 |
| LSA（Local Security Authority） | 本地安全机构，负责本地安全策略、登录会话和身份验证协调等安全职能 |
| Authentication Package（AP） | 处理提交给 LSA 的登录认证信息，并返回建立登录会话和访问令牌所需的身份资料 |
| SSP（Security Support Provider） | 向应用提供安全上下文及身份验证、完整性和机密性等安全服务 |
| SSP/AP | 同时实现 SSP 接口和身份验证包接口的安全组件 |
| SSPI（Security Support Provider Interface） | 应用调用安全包的编程接口，本身不是身份验证协议或安全包 |
| SRM（Security Reference Monitor） | Windows 内核安全机制的一部分，依据令牌和安全描述符执行对象访问检查等操作 |

理解这些组件时，可以从应用程序要完成的任务出发。用户登录 Windows 时，Winlogon 等登录组件会将凭据交给 LSA 的登录认证路径，由适用的身份验证包处理。SMB 客户端或 HTTP 应用需要与远程服务建立安全上下文时，则通常通过 SSPI 调用适用的 SSP。两种场景可能使用同一套 Kerberos 实现，但调用入口、处理过程和返回结果并不相同。

身份验证包需要相应的账户信息和认证依据。本地账户通常由本机 SAM 管理；域账户则由 Active Directory 域服务及相应的认证协议提供支持，例如 Kerberos 身份验证需要与域控制器上的 KDC 交互。登录权利等本机安全策略仍由目标计算机评估。LSA 不会仅凭账户名称决定主体能够访问哪些资源；同样，域控制器也不会直接裁决每一次本地文件访问。

例如，Alice 完成域登录后，系统为她建立本地登录会话，并创建供其进程使用的访问令牌。随后，她访问文件服务器时，SMB 客户端通过 SSPI 使用 Kerberos 建立网络安全上下文。文件服务器验证收到的认证信息，并在服务器端建立代表 Alice 的安全上下文，再依据服务器本地的授权规则检查文件访问请求。客户端的本地内核访问令牌不会作为一个完整对象通过网络传递给服务器。

参考：[Windows Authentication Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture)、[LSA Authentication Model](https://learn.microsoft.com/en-us/windows/win32/secauthn/lsa-authentication-model)、[SSP/AP](https://learn.microsoft.com/en-us/windows/win32/secauthn/security-support-provider-authentication-packages)、[SSPI Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture)。

### 域身份验证

Windows 既支持由本机 SAM 管理的本地账户，也支持由 Active Directory 管理的域账户。两种账户模型的身份信息、认证材料和管理范围不同。无论采用哪一种方式，身份验证都用于确认主体身份；身份验证成功后，系统仍需依据登录策略和资源访问规则决定主体能够执行哪些操作。理解后续的账户存储与认证机制之前，先要区分独立计算机和企业域中的账户模型。

![Windows 身份验证与授权的区别](./image/diagrams/authentication-authorization.svg)

*补充示意图：以正常 Windows 登录及后续资源访问为例；网络服务可能建立不同类型的安全上下文。*

#### 本地身份验证

未加入 Active Directory 域的 Windows 计算机仍具有自己的本地账户和组命名空间，如图 10-1 所示。为便于与 AD 域对照，原书将这一范围称为“本地域”；这里的“本地域”是描述本机账户管理范围的概念，不是一个由域控制器管理的 Active Directory 域。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-1.webp)

图 10-1：独立计算机上的本地域

本地账户和组由当前计算机的安全账户管理器（SAM）维护，其 SID 与该计算机的本地账户数据库相关联。本地安全策略也作用于这台计算机，控制账户权利分配及其他本机安全设置。本地账户并非只能用于物理控制台登录：如果目标计算机上的网络服务允许，远程客户端也可以使用该计算机的本地账户进行身份验证。图 10-1 中的计算机名为 *GRAPHITE*，因此本地账户可以使用 `GRAPHITE\用户名` 的形式表示。

#### 企业网络域

图 10-2 展示了下一级别的复杂性，即企业网络域。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-2.webp)

图 10-2：单一企业网络域

Active Directory 域将域用户、组和计算机账户等目录对象集中存储在域目录中，并由域控制器提供目录和身份验证服务。加入域的计算机仍保留自己的本地账户数据库；本地账户与域账户是两套不同的身份。域用户登录时，Windows 根据登录类型和所采用的协议与相应的认证组件交互，例如 Kerberos 身份验证会使用域控制器上的 KDC。无法联系域控制器时，交互式登录还可能使用此前缓存的域登录验证信息，这与在线联系 KDC 完成身份验证并不是同一过程。后续章节将分别介绍交互式登录和 Kerberos 的具体机制。

一个域可以部署多台域控制器，它们利用 AD 复制机制同步目录数据。由于复制需要时间，各 DC 的数据不一定在每个瞬间完全一致。部署多台可用 DC 有助于避免单台服务器故障导致域服务中断，但实际可用性还取决于网络连接、站点配置及复制健康状况。

域成员可以通过组策略（Group Policy）应用集中管理的用户和计算机配置。GPO 的组策略容器（GPC）存储在 Active Directory 中，组策略模板（GPT）则存储在 SYSVOL 中；两部分分别通过目录复制和 SYSVOL 复制机制在域控制器之间同步。客户端根据作用域、安全筛选和策略处理规则，获取并应用适用的设置。

域成员计算机还拥有自己的计算机账户。计算机可以使用该身份与域服务建立安全通道、执行计算机级身份验证，并在没有交互式用户登录时处理适用的计算机策略。

从 Windows 2000 开始，AD 域使用 DNS 域名，例如图 10-2 中的 *mineral.local*。为了兼容传统 Windows 名称格式及应用程序，每个域还具有 NetBIOS 域名，例如 *MINERAL*。这两个名称可以分别用于不同的名称表示方式，部署时需要考虑名称冲突及兼容性。

加入 AD 域并不会取消域成员计算机自身的本地账户命名空间。只要账户状态和登录策略允许，用户仍可以使用目标计算机的本地账户进行身份验证。本地账户也可以用于访问该计算机所提供的远程服务，但其身份不会因为计算机加入域而自动成为域账户，也不会自动获得其他计算机上资源的访问权限。

域用户在成员计算机上获得的本地权限，还取决于该计算机的本地组成员关系和策略配置。例如，域用户或域组被加入某台计算机的本地 *Administrators* 组后，该用户在该计算机上可以获得相应的本地管理员身份。但这项本地组授权不会自动扩展到其他计算机：用户在一台计算机上属于本地 Administrators，并不意味着他们在网络中的另一台计算机上也具有管理员权限。

#### 域林

再进一步看，多个相关的 AD 域可以组成一个*林（Forest）*。林是 AD 的顶层逻辑边界，林中的域共享架构、配置和全局编录等目录服务基础，但每个域仍维护自己的域对象和域级管理边界。图 10-3 展示了一个包含三个域的林：*mineral.local* 是林根域，*engineering.mineral.local* 和 *sales.mineral.local* 是其子域。每个域都有自己的域目录分区和域控制器；用户、计算机及组等对象属于相应的域。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-3.webp)

图10-3：域林

林中的重要机制之一是信任关系（Trust Relationship）。信任允许一方在满足信任方向、范围及认证规则的条件下，接受另一方域中主体的身份验证结果。信任具有方向性：单向信任只允许一个方向上的认证信任，双向信任则允许双方相互接受对方的身份验证。图 10-3 中，林根域与两个子域之间均存在双向信任。创建子域时，父域与子域之间会建立默认的双向、可传递信任。这为跨域身份验证提供了路径，但不会自动授予用户访问另一域资源的权限；目标资源仍需执行自己的授权检查。

因此，*engineering.mineral.local* 与 *sales.mineral.local* 通常不需要再建立一条直接信任，就可以通过共同的父域及林内可传递信任形成跨域认证路径。一个域中的用户可以在信任路径和协议条件允许时向另一域的服务进行身份验证，但能否访问目标资源仍由目标域中的组关系、资源 ACL 和其他授权规则决定。第 14 章将介绍 Kerberos 如何沿信任路径使用跨域票据。

林还提供全局编录（Global Catalog，GC）。启用 GC 的域控制器保存其所在域的完整目录数据，并保存林中其他域对象的部分属性集合。客户端因此可以通过 GC 执行林范围的对象搜索，而不必逐个连接每个域查询。GC 是由域控制器承载的目录服务视图和查询能力，并不是独立于 AD 域控制器的另一套中央数据库。

不同的 AD 林也可以通过信任关系建立跨林认证路径，如图 10-4 所示。建立信任不会合并两个林的目录、架构或账户数据库；双方仍保留各自的目录管理边界。管理员可以在两个林之间建立林信任，也可以在特定域之间建立外部信任，并根据需要配置单向或双向关系。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-4.webp)

图10-4：具有信任关系的多个林

需要区分林信任和外部信任。林信任建立在两个林之间，并可在这两个林各自的域之间提供可传递的认证路径；但它不会自动把信任扩展到与其中一方建立信任的第三个林。外部信任则通常连接两个指定域，属于非传递信任。因此，图 10-4 中 *vegetable.local* 与 *mineral.local* 之间的信任，并不意味着 *vegetable.local* 会自动信任与 *mineral.local* 存在其他信任关系的所有林。

> 注意
>
> *管理信任关系可能很复杂，尤其是当域和林的数量增长时。可能会无意中创建信任关系，恶意用户可利用这些关系来危害企业网络。我不会讨论如何分析这些关系以发现安全问题；但是，安全工具BloodHound (*https://github.com/SpecterOps/BloodHound*) 可以帮助解决此问题。*

接下来的章节将重点介绍本地账户环境和较简单的 AD 林配置。更复杂的多林信任设计涉及信任方向、传递范围和名称后缀路由等问题，可进一步参考 Microsoft 的技术文档。下面回到本机安全体系，了解 Windows 如何存储本地身份验证所需的账户信息和安全配置。

### 本地域配置

在 Windows 为登录会话创建相应的访问令牌之前，系统必须先验证登录主体的身份。用户需要提供适用于当前登录方式的凭据，例如用户名和密码、智能卡凭据，或由 Windows Hello 等组件处理的生物识别凭据。不同凭据类型的验证过程并不相同，但其结果都用于建立后续安全上下文。

Windows 必须安全地维护账户信息、凭据验证材料和本地安全策略，但这些数据并不是以用户原始密码的形式统一保存。本地安全机构（Local Security Authority，LSA）负责协调多项本地安全功能，其用户态服务主要由 LSASS 进程承载，并与身份验证包、SAM 及其他安全组件协作。图 10-5 概述了本地账户信息与 LSA 安全策略的存储关系。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-5.webp)

图10-5：本地域配置数据库

Windows 为本地账户管理和 LSA 安全策略管理提供相应接口，PowerShell 等应用可以利用这些接口查询或修改获准访问的数据。账户数据库与 LSA 策略数据库承担不同职责：前者提供本地账户及组信息，后者管理本地安全策略及相关对象。不能因为两类接口都由安全子系统提供，就将它们视为同一数据库。

#### 用户数据库

本地 SAM 数据库主要维护本地用户和本地组的信息。用户记录包括账户名称、SID、账户控制属性及用于密码验证的材料；组记录则包括组名称、SID 和成员关系。这里保存的是身份管理和认证所需的数据，并不是用户可直接读取的明文密码。下面分别介绍如何查询这些账户信息。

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

该命令列出本机的本地用户账户，并显示账户名称、SID 及启用状态。若账户被禁用，使用该账户进行新的登录身份验证通常会失败，即使提交的密码正确也不例外。账户是否启用只是登录判断的一项条件；实际登录还可能受到登录权利、账户限制和其他安全策略约束。

这些本地账户 SID 具有相同的前缀，末尾的相对标识符（Relative Identifier，RID）各不相同。共同前缀通常称为本机账户域 SID 或机器 SID；本地用户和本地组的 SID 由这一前缀与各自 RID 组合而成。Windows 在安装或系统准备过程中生成该 SID，但不应将“每台机器必然唯一”视为无条件保证：不正确地克隆或复制系统映像可能造成 SID 冲突。可以使用 `Get-NtSid` 并指定本机名称查询该 SID，如代码清单 10-2 所示。


```
PS> Get-NtSid -Name $env:COMPUTERNAME
Name      Sid
----      ---
GRAPHITE\ S-1-5-21-2318445812-3516008893-216915059
```


*代码清单 10-2：查询机器SID*

Windows 不提供用于读取本地用户明文密码的常规 API。对于传统 NT 密码验证，SAM 中保存的是密码派生的验证材料，其中包括通常所说的 *NT 哈希*。NT 哈希由密码的 UTF-16LE 表示经过 MD4 运算得到；它不是加密后的明文密码，也不能通过反向计算直接还原原始密码。

本地交互式登录时，LSA 的相应身份验证包会使用用户提交的凭据执行验证，并与 SAM 中保存的验证材料进行比较。验证成功后，身份验证包返回建立登录会话所需的身份信息。这里不应简化为“LSA 直接读取哈希并进行一次比较”，因为实际过程由 LSA 与身份验证包协作完成。

NT 哈希采用的 MD4 算法已不符合现代密码存储的安全要求。NT 哈希一旦泄露，攻击者可以尝试离线猜测密码，也可能在支持 NTLM 的网络认证场景中将其作为认证材料使用，这类攻击通常称为*传递哈希（Pass-the-Hash）*。因此，NT 哈希本身应视为敏感凭据，而不是普通的账户标识信息。

> 注意
>
> *早期 Windows 版本还可能保存 LAN Manager（LM）哈希。LM 哈希采用的算法和密码处理方式存在严重缺陷，例如密码长度受限，并且会先转换为大写形式再分段处理。Windows Vista 及更新版本默认不再生成 LM 哈希，但升级系统或旧环境中仍可能存在历史配置。LM 哈希比 NT 哈希更容易受到离线破解攻击。*

您可以使用New-LocalUser命令创建新的本地用户，如代码清单 10-3所示。您需要为用户提供用户名和密码。您还需要以管理员身份运行此命令；否则，很容易在本地系统上获得额外特权。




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

要创建新的本地用户，首先我们必须获取用户的密码❶。此密码必须是安全字符串，因此我们将AsSecureString参数传递给Read-Host命令。然后我们使用New-LocalUser命令创建用户，向其传递用户名和安全密码❷。如果未返回错误，则创建成功。

创建用户后，我们可以查询LSA为新用户分配的SID。为此，我们使用`Get-NtSid`命令，并传入用户的完整名称，包括本地计算机名❸。您会注意到，该SID由机器SID和递增的最终RID组成。在此例中，下一个RID是1003，但根据本地创建的其他用户或组，它可能是任何值。

安全字符串

PowerShell 的 `Read-Host -AsSecureString` 返回 .NET 的 `System.Security.SecureString` 对象，而不是普通字符串。它的设计目标是减少敏感文本在托管内存中以明文形式长期存在的机会。在 Windows 上，SecureString 会对其内部内容进行保护，并在调用者需要使用明文时通过受控接口访问内容。

但 SecureString 不能保证密码在整个处理过程中始终安全。调用代码仍可能将其转换为普通字符串或复制到其他缓冲区；一旦解密或转换，明文就可能出现在托管或非托管内存中。它也无法防止进程内恶意代码、调试器或具有足够权限的攻击者读取进程内存。因此，应将 SecureString 理解为降低意外暴露风险的辅助类型，而不是可靠的密码保险箱。实际使用时，应尽量缩短明文凭据的生命周期，并在不再需要时释放相关对象和缓冲区。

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
Awesome Users           S-1-5-21-2318445812-3516008893-216915059-1004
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

要向组中添加新成员，我们使用`Add-LocalGroupMember`命令，指定组和要添加的成员❸。查询组成员身份显示用户已成功添加❹。请注意，将用户加入本地组不会修改该用户已经创建的访问令牌。现有进程和登录会话仍使用创建时的组成员信息；用户需要重新登录并建立新的登录会话，新的令牌才会反映更新后的组成员关系。

要删除在代码清单 10-6中添加的本地组，请使用`Remove-LocalGroup`命令：


```
PS> Remove-LocalGroup -Name $name
```


关于用户数据库，我们就说到这里。接下来，让我们转向LSA维护的另一个数据库：策略数据库。

#### LSA 策略数据库

本地安全机构（Local Security Authority，LSA）还维护与本地安全策略相关的数据库，其中包括账户权利分配、系统审计策略以及供系统服务和凭据管理使用的机密对象（LSA Secret）。本节先讨论账户权利，后文介绍 LSA 策略数据库的访问机制。

Windows 的用户权利分配（User Rights Assignment）包含两类不同的配置。**登录权利（Logon Right）**用于控制账户能否采用某种登录类型，例如交互式登录、网络登录或作为服务登录；**系统特权（Privilege）**则授予主体执行特定系统操作的资格，例如备份文件或更改系统时间。两者都由本地安全策略管理，并通过用户或组的 SID 分配，但它们并不是同一种权限，也不会以相同方式参与登录和访问检查。代码清单 10-7 使用 `Get-NtAccountRight` 查询特权分配。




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

本例通过 `-Type Privilege` 只枚举系统特权的分配情况。输出列出特权名称，以及获分配该特权的用户或组 SID。这里显示的是本地安全策略中的分配关系，不是当前系统中每个进程令牌实际包含的特权列表。调用者能够查询的策略信息还取决于其对本地安全策略的访问权限。

输出中有些特权没有列出账户或组 SID。这不一定表示系统中不存在拥有该特权的主体；部分特权可能由系统在创建特定类型的令牌时直接赋予。例如，*SYSTEM* 令牌包含若干系统级特权，其来源不一定是本机用户权利分配列表中的显式条目。

> 注意
>
> *向普通账户分配高权限特权可能使其获得远超普通用户的系统能力。例如，`SeTcbPrivilege`（Act as part of the operating system）允许主体代表操作系统执行特定安全操作，具有极高的信任级别。拥有某项特权并不意味着该账户在所有方面都与 Administrators 组等价；具体影响取决于特权本身以及系统如何使用它。第 12 章讨论令牌创建时，将进一步说明这类特权的安全影响。*

使用相同的 `Get-NtAccountRight` 命令，并将 `-Type` 设置为 `Logon`，即可查看登录权利的分配情况。代码清单 10-8 展示了本机当前配置的登录权利。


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

这些名称与系统特权一样以 `Se` 开头，但它们表示的是登录权利，而不是访问令牌中的 `TokenPrivileges`。登录权利决定主体能否建立特定类型的登录会话。常见登录类型具有对应的允许和拒绝权利，见表 10-1。

| 允许权限                     | 拒绝权限                          | 描述                                                         |
| :--------------------------- | :-------------------------------- | :----------------------------------------------------------- |
| SeInteractiveLogonRight      | SeDenyInteractiveLogonRight       | 进行交互式会话的身份验证。                                   |
| SeNetworkLogonRight          | SeDenyNetworkLogonRight           | 从网络进行身份验证。                                         |
| SeBatchLogonRight            | SeDenyBatchLogonRight             | 在没有交互式控制台会话的情况下对本地系统进行身份验证。       |
| SeServiceLogonRight          | SeDenyServiceLogonRight           | 对服务进程进行身份验证。                                     |
| SeRemoteInteractiveLogonRight | SeDenyRemoteInteractiveLogonRight | 进行身份验证以与远程桌面交互。                               |

对于受登录权利约束的登录类型，系统会综合检查账户 SID 及其组成员关系对应的允许和拒绝分配。凭据正确并不保证登录成功：如果主体不具备相应的允许权利，或命中对应的拒绝权利，登录仍可能失败。例如，交互式登录受 `SeInteractiveLogonRight` 及其拒绝项约束；网络登录则使用 `SeNetworkLogonRight` 及其拒绝项。拒绝登录权利优先于相应的允许权利。即使网络登录成功，访问文件共享仍需通过共享权限和文件系统 DACL 等资源授权检查。

NtObjectManager 还提供了修改用户权利分配的命令。可以使用 `Add-NtAccountRight` 将用户或组 SID 添加到指定权利的分配列表中，并使用 `Remove-NtAccountRight` 删除相应 SID。修改这些设置会影响后续适用的登录或令牌创建过程；它不会自动重写已经存在的访问令牌。第 12 章将进一步展示这些命令的使用方式。

##### 补充原理：账户信息、登录权利与资源权限的来源

Windows 并不存在一张能够完整列出用户所有有效权限的“账户权限表”。账户数据库维护主体身份和组成员关系；本机安全策略保存登录权利和特权分配；登录过程据此构造访问令牌；资源安全描述符则在实际访问时参与授权检查。这些信息由不同组件维护，并在不同阶段发挥作用。

![账户信息、安全策略与令牌构造的关系](./image/diagrams/account-policy-token-authorization.svg)

*补充示意图：身份数据与本机安全策略在登录及令牌构造过程中汇合；资源的安全描述符和访问掩码在实际访问时另行参与授权。图为逻辑关系，不代表固定的内部调用顺序。*

| 层次 | 主要内容 | 解决的问题 |
| --- | --- | --- |
| 本机 SAM 或 AD DS | 账户身份、SID、组关系、认证所需的验证材料 | 主体身份从何处确认 |
| 本机 LSA Policy | 登录权利、系统特权分配及其他本地安全策略 | 主体可采用何种登录类型、可获得哪些系统能力 |
| Access Token | 当前安全上下文的用户、组、特权及其他属性 | 此次访问由谁代表、使用哪些有效安全属性 |
| Security Descriptor | 所有者、DACL、SACL 及相关控制信息 | 资源自身采用哪些保护规则 |
| Desired Access | 本次请求所需的访问掩码 | 本次访问具体需要哪些操作权限 |

以域用户 Alice 为例，她的账户 SID 和域组成员关系由 Active Directory 维护。当 Alice 登录 FILE01 时，FILE01 仍需应用本机的登录权利和安全策略，并根据认证结果及本地组关系构造相应的访问令牌。即使 Alice 的域账户和组成员关系没有变化，FILE01 与 FILE02 仍可能配置不同的登录限制、本地特权分配和资源 ACL，因此她在两台计算机上的有效权限也可能不同。

登录权利、特权及访问权限虽然都与“权限”有关，却具有不同的判断对象：

- 登录权利用于判断是否允许相应登录操作。例如允许网络登录，不表示自动允许读取某个共享文件。
- 系统特权用于规定特定系统操作的资格。策略中已分配某项特权，不表示当前每个令牌都包含并启用了该特权。
- 对象访问权限描述对某个对象的具体操作，例如读取文件数据或修改注册表值。通常由访问令牌、资源的保护规则及本次访问要求共同决定。

组策略更新用户权利分配后，新的策略会在相应的策略刷新和后续登录、令牌创建过程中体现。已经创建的访问令牌不会因为策略数据库发生变化就自动更新。排查用户无法执行某项操作的原因时，应分别检查策略中的权利分配、当前令牌的实际用户和组属性，以及目标对象的安全描述符，不能只根据账户所属组推断其当前权限。

参考：[Account Rights Constants](https://learn.microsoft.com/en-us/windows/win32/secauthz/account-rights-constants)、[Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges)、[Assigning Privileges to an Account](https://learn.microsoft.com/en-us/windows/win32/secbp/assigning-privileges-to-an-account)、[Access Rights and Access Masks](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-rights-and-access-masks)。

### 远程 LSA 服务

前面使用 `Get-LocalUser` 和 `Get-NtAccountRight` 等 PowerShell 命令查看本地账户和安全策略。这些命令通过 Windows 提供的管理接口访问相应服务，并不是直接解析 SAM 或 SECURITY 数据库文件。图 10-6 展示了应用程序如何通过系统接口访问 SAM 与 LSA 策略对象。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure10-6.webp)

图 10-6：LSA 的远程服务和对象

以 `Get-LocalUser` 为例，该命令通过 Windows 账户管理接口枚举本地用户。账户记录由安全账户管理器（Security Account Manager，SAM）维护；SAM 也提供基于远程协议的管理接口，允许经过授权的客户端连接服务器，并访问域、用户、组和别名等对象。客户端必须先取得服务器和相应对象的句柄，再根据句柄授予的访问权限执行具体操作。

另一方面，本地 LSA 策略数据由系统的 SECURITY 注册表配置单元及相关安全机制维护。应用程序通过 LSA 策略 API 查询或修改获准访问的策略对象；远程管理则可以使用 Windows 定义的 LSA 远程协议访问受支持的策略信息。LSA 策略对象与 SAM 用户、组对象属于不同的管理模型。

SAM 远程协议（SAMR）与 LSA 远程协议（LSARPC）管理不同类别的安全信息，但都采用基于句柄和访问权限的对象管理方式。一般过程包括：

- 客户端先连接目标服务，并打开服务器或策略对象。
- 在取得所需访问权限后，再打开域、用户、组或策略等具体对象。
- 服务根据对象的安全描述符、句柄授予的访问权限及操作要求，判断客户端能否执行相应操作。

因此，能够连接服务并不意味着可以执行所有管理操作；后续每个对象和操作仍受到各自访问权限的约束。

高级 PowerShell 命令可以在本机调用相关接口，而支持远程访问的协议也可用于经过授权的远程管理。为了理解其对象模型和权限检查行为，后续章节将通过底层 API 解释如何访问相应的账户及策略对象。

#### SAM 远程服务

Microsoft 在 *[MS-SAMR] SAM Remote Protocol* 规范中描述了 SAM 的远程管理协议。应用程序通常不需要自行实现该协议，而是可以使用 Windows 提供的 `SamConnect` API 连接到 SAM 服务。调用成功后会返回服务器连接句柄，后续打开域、用户、组或别名对象的操作都通过相应句柄完成。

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

可以通过 `-ServerName` 指定提供 SAM 服务的计算机。本例使用 *localhost* 连接本机；由于本机是该命令的默认目标，因此显式指定它只是为了让示例更清楚。连接对象本身也具有安全描述符，可以使用第 5 章介绍的 `Format-NtSecurityDescriptor` 查看其访问控制规则。

> 注意
>
> *在 第 6 章 中，我们讨论了使用 `Set-NtSecurityDescriptor` 命令修改安全描述符。您可以使用它来授予其他用户对 SAM 的访问权限，但不建议这样做；如果操作不当，可能会授予低权限用户 SAM 访问权限，从而导致权限提升，甚至远程入侵 Windows 系统。*

可以使用 `-Access` 指定连接 SAM 服务器时请求的访问权限。如果未指定，示例命令会请求由安全描述符允许的最大访问权限（`MAXIMUM_ALLOWED`）。SAM 服务器连接对象定义了以下访问权：

Connect  允许连接到 SAM 服务器

Shutdown  允许关闭 SAM 服务器

Initialize  允许初始化 SAM 数据库

CreateDomain  允许在 SAM 数据库中创建新域

EnumerateDomains  允许枚举 SAM 数据库中的域

LookupDomain  允许从 SAM 数据库中查找域信息

建立 SAM 服务器连接至少需要获得 `Connect` 访问权。`Shutdown`、`Initialize` 和 `CreateDomain` 虽然仍出现在访问权定义中，但对应操作在现代 Windows SAM 服务中并非可供普通客户端使用的常规管理功能。不能仅因为这些访问权名称仍存在，就认为调用者可以实际执行相应操作。

> 注意
>
> *Windows 对远程 SAM 管理实施了额外限制。即使 SAM 服务器对象的安全描述符授予了相应权限，远程调用者仍可能受到系统版本、安全策略和远程 SAM 限制机制的约束。因而，不能仅凭安全描述符就断定远程客户端一定能够枚举本地账户。域控制器上的 SAMR 行为与成员计算机的本地 SAM 管理也有所不同。*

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

首先枚举 SAM 服务公开的域对象。指定 `-InfoOnly` 时，命令只返回域名称和 SID 等基本信息，不会为每个域打开可供后续操作的对象句柄。本例连接的是工作站，因此列出两个域：本地账户域 *GRAPHITE*，其 SID 为本机账户域 SID；以及内置域 *Builtin*，其中包含 *BUILTIN\Administrators* 等内置别名。

如果连接的是域控制器，情况则不同。域控制器不维护成员计算机那样的本地用户账户数据库；SAMR 服务会将域账户管理请求映射到 Active Directory 中的域对象。因此，在域控制器上不能像在成员计算机上那样查询一套独立的本地用户账户。第 11 章将介绍如何通过 Active Directory 的原生目录协议访问域目录信息。

也可以使用域名称或 SID 打开相应的 SAM 域对象。本例通过名称打开本地账户域。域对象本身是可安全保护的对象，打开时需要请求相应的访问权。常见访问权包括：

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

获得 `ListAccounts` 访问权后，还可以通过域对象枚举该域中的三类 SAMR 对象：用户（User）、组（Group）和别名（Alias）。它们分别代表不同的账户和成员关系模型，下面逐一介绍。

##### 用户对象

SAMR 的*用户对象（User Object）*代表一个账户记录。在本例中，域对象是本机 SAM 的本地账户域，因此这些用户对象对应本地用户账户。可以使用 `SamOpenUser` API 或 NtObjectManager 的 `Get-SamUser` 命令打开用户对象。代码清单 10-11 展示如何枚举并查询本地账户。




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

这里返回的用户名和 SID 应与代码清单 10-1 中 `Get-LocalUser` 的结果对应。若要读取账户控制标志或安全描述符等详细信息，需要进一步打开具体的用户对象❶。

打开用户对象后，可以查询其 `UserAccountControl` 标志。该字段包含多个描述账户状态和属性的标志，并非只表示账户是否启用。本例中的 *WDAGUtilityAccount* 带有 `AccountDisabled` 标志❷，与代码清单 10-1 中 `Enabled` 为 `False` 的结果一致。

与 SAM 服务器连接和域对象一样，用户对象也具有自己的安全描述符。其 DACL 可以向不同主体授予以下用户对象访问权：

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

这里值得关注的是 `ChangePassword` 与 `ForcePasswordChange`。前者用于允许用户在提供当前密码的情况下更改自己的密码，例如通过 `SamChangePassword` API 提交旧密码和新密码；如果旧密码验证失败，服务器就会拒绝更改请求。代码清单 10-11 中，*Everyone*❸ 和 *WDAGUtilityAccount* 自身都获得了 `ChangePassword` 访问权。

管理员处理忘记密码等情况时，可能需要在不知道旧密码的前提下重设账户密码。具有 `ForcePasswordChange` 访问权的主体可以通过相应的 SAM 操作设置新密码，而不要求提供旧密码。代码清单 10-11 中，*Administrators* 组通过完全访问权获得了这一能力❹。这里的两种访问权用途不同：前者支持用户验证旧密码后自行更改，后者允许受信任的管理主体重设密码。

##### 组对象

SAMR 的*组对象（Group Object）*表示本地账户域中的域组（Domain Group），与稍后介绍的别名对象不同。组成员关系会参与用户登录时的身份和组信息构造。可以使用 `Get-SamGroup` 枚举域组，并使用 `Get-SamGroupMember` 查看其成员，如代码清单 10-12 所示。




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

这里的输出可能会让人疑惑：为什么没有出现代码清单 10-4 中 `Get-LocalGroup` 列出的那些组？反而出现了此前没有看到的 *None* 组？原因在于，`Get-LocalGroup` 主要列出本地账户域和 *BUILTIN* 域中的别名对象，而本例查询的是本地账户域中的 SAMR 组对象。两类对象的用途和成员关系表示方式不同。

首先，`Get-LocalGroup` 会将本地账户域和 *BUILTIN* 域中的别名对象统一呈现为本地组。代码清单 10-12 只枚举本地账户域中的 SAMR Group，因此不会显示 *BUILTIN\Administrators* 等属于 *BUILTIN* 域的别名对象。

其次，*None* 是本地账户域中的特殊组对象，RID 为 513。它用于表示本地用户账户的默认主组关系，不是供管理员像普通本地别名那样管理的常规安全组，因此高层的 `Get-LocalGroup` 不会将它作为普通本地组列出。新建本地用户时，SAM 会为账户设置相应的默认主组 RID。

打开 *None* 组❶，并使用 `Get-SamGroupMember` 枚举成员❷，可以看到成员以相对标识符（RID）表示，并附带相应的组属性。由于组成员记录使用当前域中的 RID，而不是任意完整 SID，这种 SAMR Group 的成员关系局限于同一账户域中的主体。它与可以包含跨域 SID 的 Alias 对象不同。

本例中的域对象默认安全描述符没有向普通主体授予 `CreateGroup` 访问权。该权限用于创建新的 SAMR Group 对象。对于一般本地账户管理，Windows 更常通过 Alias 对象表示可管理的本地组；因此，不应将这里的 Group 对象与 `Get-LocalGroup` 显示的本地组简单等同。

##### 别名对象

第三类对象是*别名（Alias）对象*。这类对象对应通常所说的本地组，也是 `Get-LocalGroup` 等高层账户管理命令主要呈现的对象类型。例如，*BUILTIN* 域中包含 *BUILTIN\Administrators* 等内置别名，这些别名用于定义本机资源访问时常见的本地组成员关系。

如代码清单 10-13所示，我们可以使用`Get-SamAlias`命令枚举域中的别名，并使用`Get-SamAliasMember`查询其成员。




```
PS> Get-SamAlias -Domain $domain -InfoOnly
Name          Sid
----          ---
❶ Awesome Users S-1-5-21-2318445812-3516008893-216915059-1004

❷ PS> $alias = Get-SamAlias -Domain $domain -Name "Awesome Users"
❸ PS> Get-SamAliasMember -Alias $alias
Name                     Sid
----                     ---
NT AUTHORITY\INTERACTIVE S-1-5-4
GRAPHITE\admin           S-1-5-21-2318445812-3516008893-216915059-1001
```


*代码清单 10-13：列出域别名对象并枚举成员*

本例中，本地账户域包含一个名为 *Awesome Users* 的别名❶。按名称打开该对象❷，再使用 `Get-SamAliasMember` 查询其成员❸。与 SAMR Group 仅使用本域 RID 表示成员不同，Alias 成员记录保存完整 SID，因此可以包含来自其他域或本机内置主体的成员。这使 Alias 更适合表达 Windows 管理员熟悉的本地组成员关系。

Group 与 Alias 对象都支持成员管理、信息读取和信息写入等访问操作，但各自定义的访问掩码值并不相同。常见操作包括：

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

打开策略对象并获得相应访问权限后，客户端便可以查询或管理 LSA 所维护的策略信息。LSA 策略接口还提供三类可安全保护的对象：账户（Account）、机密（Secret）和受信任域（Trusted Domain）。它们与 SAMR 中的用户、组和别名对象不同，分别用于管理账户权利分配、保存系统机密，以及维护域间信任信息。以下各节将分别介绍这些对象。

##### 账户对象

LSA 的*账户对象（Account Object）*不同于前面通过 SAMR 打开的用户对象。它并不代表一条本地用户账户记录，而是用于保存分配给某个 SID 的特权和登录权利等信息。若要为某个用户或组分配特定权利，LSA 策略数据库中需要存在与该 SID 对应的账户对象；随后，管理员才能在该对象上设置相应的权利。

如果策略句柄具有 `CreateAccount` 访问权，可以使用 `LsaCreateAccount` 创建账户对象。不过，常见的账户权利管理工具通常会在需要时处理账户对象的创建和打开，管理员一般不必直接调用该 API。代码清单 10-15 展示了如何枚举和打开现有账户对象。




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

首先以 `ViewLocalInformation` 权限打开 LSA 策略对象❶，再使用 `Get-LsaAccount` 枚举可见的账户对象❷。输出中包含服务 SID、内置组和其他系统主体，而不是前面通过 SAMR 枚举的本地用户账户。这是因为 LSA 账户对象按 SID 保存权利分配信息，其集合与 SAM 用户数据库并不相同。

可以通过 SID 打开具体账户对象。本例打开 *BUILTIN\Users* 对应的账户对象❸。账户对象具有自己的安全描述符，因此能否读取或修改其中的权利信息，还取决于该对象的 DACL。示例中，*Administrators* 获得完全访问权❹，而 *Everyone* 仅获得 `ReadControl`，这并不包含读取账户权利数据所需的 `View` 权限。账户对象定义的主要访问权包括：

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

这里可以看到，特权与登录权利在账户对象中采用不同的数据表示方式。特权以 LUID（Locally Unique Identifier）列表保存，这与访问令牌中用于标识特权的方式相同；登录权利则通过 `SystemAccess` 属性中的位标志表示。

这是 LSA 内部账户对象数据模型的差异。更高层的账户权利 API 将这些不同表示统一为名称与 SID 的形式，因此 `Get-NtAccountRight` 等命令更适合日常查询和修改。直接操作 LSA 账户对象时，则需要理解底层字段及其权限要求。

##### 秘密对象

LSA 可以为 Windows 组件和服务保存需要保护的敏感数据，并通过 *Secret 对象* 提供相应的管理接口。Secret 对象通常保存服务凭据、密钥材料或其他安全配置数据。创建 Secret 需要策略句柄具有 `CreateSecret` 权限。代码清单 10-17 展示如何打开并查询一个现有的 LSA Secret。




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

我们首先打开策略，然后使用 `Get-LsaSecret` 命令按名称打开一个秘密 ❶。没有 API 可以枚举存储的秘密；您必须知道它们的名称才能打开它们。本例打开名为 *DPAPI_SYSTEM* 的系统 Secret。它保存 DPAPI 用于机器范围数据保护操作的系统级密钥材料。DPAPI（Data Protection API）用于保护应用程序和系统保存的敏感数据；用户范围的 DPAPI 主密钥通常与用户凭据及登录上下文相关联，而机器范围的 DPAPI 操作则使用系统级密钥材料。`DPAPI_SYSTEM` 并不是所有用户 DPAPI 主密钥的统称，也不应简单描述为“用来加密用户密码的系统主密钥”。

Secret 对象也具有安全描述符，可以通过 DACL 控制哪些主体能够设置或查询其值❷。主要访问权包括：

SetValue  启用设置秘密的值

QueryValue  启用查询秘密的值

拥有 `QueryValue` 权限后，可以调用对象的 `Query` 方法读取 Secret 内容❸。返回结果包含当前值、上一次保存的值，以及对应的更新时间。代码清单 10-17 将当前值以十六进制形式显示❹。Secret 的具体数据格式由使用它的 Windows 组件定义；本例只展示如何通过 LSA 接口读取，不进一步解析 DPAPI_SYSTEM 的内部结构。

##### 受信任域对象

第三类对象是受信任域对象（Trusted Domain Object，TDO）。它保存本域与其他 Windows 域或受支持 Kerberos Realm 之间的信任信息。对于 AD DS 域，相关信任状态也以目录中的 `trustedDomain` 对象形式保存；LSA 策略接口提供了访问这些信任信息的另一种对象模型。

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

可以使用 AD 管理工具查看域信任，也可以通过 LSA 策略接口查询受信任域对象。下面的补充内容将目录中的 `trustedDomain` 对象与 LSA 信任模型联系起来；第 11 章还会介绍如何使用 Active Directory PowerShell 模块查看信任配置。

> 注意
>
> *TDO 虽然通过 LSA 策略接口呈现为可安全保护的对象，但 LSA 远程策略接口并不提供用于修改其安全描述符的常规操作。对于 AD DS 中的 TDO，相关目录对象安全描述符由 Active Directory 管理，需要通过适用的目录管理接口进行配置；不能将 LSA 策略句柄与 AD 目录对象句柄混为一谈。*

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
S-1-5-21-2318445812-3516008893-216915059-501
```


*代码清单 10-19：从策略中查找SID或名称*

在较早的 Windows 配置中，匿名用户可能获得 LSA 策略对象的 `LookupNames` 权限，从而利用名称查找接口探测本机或域中的账户信息。攻击者可以结合 SID 的 RID 范围进行枚举，这类方法通常称为 *RID 枚举（RID Cycling）*。现代 Windows 默认会限制匿名主体对名称查找接口的访问，但具体行为仍取决于系统版本和安全策略。经过身份验证的普通域用户在某些环境中仍可能通过其他目录或 SAMR 接口枚举账户，因此不能将 LSA 的匿名访问限制理解为完全消除了 RID 枚举风险。

Windows 还允许为某些未注册在 SAM 或 AD 中的 SID 建立名称映射，使系统能够将 SID 解析为可读名称。Win32 API `LsaManageSidNameMapping` 用于管理这类映射；服务控制管理器（SCM）会利用它注册服务 SID，以便通过安全描述符控制服务资源的访问。应用程序也可以调用该 API，但必须满足以下限制：

- 调用者必须启用 `SeTcbPrivilege`，并且只能管理本机 LSA 中的名称映射。
- 要注册的 SID 必须属于 NT 安全机构（`S-1-5`）。
- 域 SID 的首个相对标识符必须位于 80 至 111 的允许范围内。
- 必须先注册域 SID，之后才能在该域 SID 下注册子 SID。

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

首先创建一个满足 LSA 名称映射规则的域 SID（本例使用 RID 99）❶，再以该 SID 为基础构造一个子 SID❷。随后在 *SYSTEM* 安全上下文中执行注册操作，因为该操作要求启用 `SeTcbPrivilege`。使用 `Add-NtSidName -Register` 时，必须先注册域 SID，再注册其下属名称映射❸。接着通过 LSA 策略查询接口确认映射结果❹，最后按相反顺序注销子 SID 和域 SID，清理本例添加的映射❺。

至此，我们已经介绍了 LSA 策略对象及其管理接口。接下来转向本地存储层，了解 SAM 与 SECURITY 配置单元如何保存账户和安全策略数据，以及这些数据与前面介绍的远程服务接口之间的关系。

### SAM 和 SECURITY 数据库

前面介绍了如何通过 SAMR 和 LSA 策略接口访问账户与安全策略信息。这些服务接口只公开经过授权的管理操作；底层数据则由 Windows 保存在受保护的注册表配置单元中。了解其本地存储结构，有助于理解账户记录、策略数据和凭据验证材料之间的关系。不过，直接读取注册表配置单元属于低层系统管理与取证操作，可能接触到高度敏感的凭据材料，不能将其视为常规账户管理方式。

警告

*SAM 和 SECURITY 配置单元的注册表结构属于 Windows 内部实现细节，并非供应用程序直接访问的稳定接口。其内部格式可能随 Windows 版本和安全更新而变化，因此本节的结构说明只适用于相应的实验环境。直接访问这些位置可能暴露密码验证材料和其他敏感数据；应仅在隔离的实验或经授权的取证环境中进行，并遵循组织的凭据保护要求。安全产品也可能将此类访问行为视为高风险操作。*

#### 通过注册表访问 SAM 数据库

SAM 数据库存储在注册表的 `HKEY_LOCAL_MACHINE\SAM` 配置单元中（内核对象路径为 `\REGISTRY\MACHINE\SAM`）。该配置单元受到严格保护，常规访问通常仅允许系统级主体读取或修改。虽然可以在授权实验中使用 *SYSTEM* 身份访问这些注册表项，但本节示例将展示 Windows 备份特权如何影响注册表读取访问检查。

在受控实验环境中，管理员可以启用 `SeBackupPrivilege`，并通过支持备份语义的访问方式读取受保护的注册表数据。该特权并不是普通的 DACL 授权，也不意味着对注册表的所有操作都不受限制；它允许调用者在满足备份访问规则时绕过相应的读取访问检查。代码清单 10-21 使用 NtObjectManager 的注册表驱动器提供程序演示这一机制。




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

SAM 将每个本地用户的账户记录保存在对应的注册表子键中，子键名称是该用户 RID 的十六进制表示。例如，内置 *Administrator* 账户的 RID 固定为十进制 500，转换为十六进制就是 `0x1F4`，因此对应的子键名称为 `000001F4`❶。其他用户则使用各自的 RID。

该子键包含若干二进制值❷。示例中主要展示了三个字段：`F` 保存固定长度的账户数据；`V` 保存用户名、安全描述符等可变长度属性；`SupplementalCredentials` 用于保存额外的凭据材料。它们是 SAM 内部账户记录的不同组成部分，不能将 `SupplementalCredentials` 简单理解为某一种特定登录方式或单一凭据格式。

`V` 值采用带有索引信息的可变长度数据布局。索引表中的条目描述各属性在数据缓冲区中的位置和长度，后续解析器据此定位相应字段。以下列出本例涉及的几个属性索引：

**索引 0**：用户对象的安全描述符❸。

**索引 1**：用户名❹。

**索引 13**：LM 密码验证材料❺。

**索引 14**：NT 密码验证材料❻。

这些字段并不是直接以可读的明文形式保存。SAM 会使用由系统启动密钥和密码加密密钥等材料构成的保护机制，保护账户密码验证数据。不同 Windows 版本及数据格式可能采用不同的加密封装，例如旧格式使用 RC4，较新的格式则使用 AES。这里需要区分：NT 哈希是由密码派生的验证值；注册表中保存的则是经过额外保护的哈希数据。下面原书通过代码示例说明这些保护层次之间的关系。

##### 提取SysKey

早期 Windows NT 版本对 SAM 中密码验证材料的保护方式较为简单。自 Windows 2000 起，系统引入了额外的系统级密钥材料，通常称为 *Boot Key* 或 *System Key*。它由 `SYSTEM` 注册表配置单元中的数据派生，用于保护 SAM 数据库中的密码加密密钥，也参与保护 SECURITY 配置单元中的部分 LSA Secret 数据。这里的 Boot Key 不是用户密码，也不是用于登录认证的会话密钥。

要理解 SAM 中密码验证材料的保护结构，首先需要认识 Boot Key 的来源。代码清单 10-23 展示了原书如何从 `SYSTEM` 配置单元中的相关数据重建该密钥。这里关注的是系统密钥在不同存储区域之间的保护关系，而不是把这段脚本当作日常账户管理工具。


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

Boot Key 的组成数据分散保存在 `SYSTEM\CurrentControlSet\Control\Lsa` 下的多个注册表子键中❶。相关字节并不直接存放在普通注册表值里，而是编码在这些键的类信息中。示例通过读取键的 `ClassName` 并将十六进制文本转换为字节，取得各部分数据❷。

取得各部分字节后，还需要按照 Windows 使用的固定置换顺序重新排列，才能得到最终的 Boot Key❸。代码清单 10-23 的输出展示了当前实验系统上的结果❹。Boot Key 是每台系统各自的保护材料，因此不同计算机上的值通常不同。

值得注意的是，读取 `SYSTEM` 配置单元中的部分 Boot Key 组成数据，与读取受保护的 SAM 或 SECURITY 配置单元并不是同一权限问题。若攻击者能够在没有足够授权的情况下取得相关注册表配置单元文件，就可能削弱这些数据之间原本预期的隔离效果。因此，保护系统备份、注册表配置单元文件及其副本，与保护在线注册表访问同样重要。

##### 解密密码加密密钥

Boot Key 本身并不直接用于逐个加密每个用户的密码哈希。SAM 数据库还保存一个密码加密密钥（Password Encryption Key，PEK）；Boot Key 用于保护该密钥，而 PEK 再用于保护账户记录中的密码验证材料。代码清单 10-24 展示原书如何识别 `F` 值中的 PEK 相关数据，并根据记录的格式选择相应处理路径。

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

首先读取 SAM 账户域对象的 `F` 值❶。示例随后从特定偏移位置解析 PEK 保护数据❷，其中包含格式标识、数据长度及加密内容。该布局属于 SAM 的内部数据格式，偏移量和字段解释可能随 Windows 版本或格式变化；不能把 `0x68` 当作稳定的公开 API 偏移。解析出格式后，代码再选择对应的解密分支❸。

让我们来看一下解密函数。代码清单 10-25 展示了如何使用 RC4 解密密码。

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

本例首先定义若干辅助函数，其中 `Get-MD5Hash` 用于计算 MD5 摘要❶。随后进入旧格式的 RC4 处理分支❷。传入的 `$Data` 是从 SAM 账户域对象的固定属性数据中解析出的 PEK 保护结构。这里的 MD5 和 RC4 属于历史数据格式的组成部分，不应被理解为现代密码存储建议。

该分支将数据中的固定字段、系统密钥及格式定义的常量组合起来，生成 RC4 所需的密钥材料❸。需要注意，示例中的常量是旧版 SAM 数据格式的一部分；它们不是用户密码，也不是可以单独用于登录的密钥。

组合后的数据经过 MD5 运算，生成 RC4 分支使用的密钥材料；随后示例解密相应的数据区❹。解密结果包含 PEK 以及用于检查结果一致性的摘要值。代码将计算出的摘要与记录中的值比较❺，以判断解析和解密是否成功。该校验只用于验证这一步数据处理是否一致，不代表对用户身份进行了认证。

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

接下来定义 AES 格式的处理函数。该格式使用 Boot Key 作为保护密钥❷，并从数据头部解析初始化向量（IV）❸；加密数据及其长度信息随后用于确定需要处理的缓冲区范围。这里展示的是特定 SAM 数据格式的解析方式，而不是通用 AES 文件解密流程。

与旧格式分支一样，数据中还包含用于验证解密结果的校验材料。示例先处理这部分数据❹，再计算 PEK 的 SHA-256 摘要并进行比较❺。校验通过说明读取到的数据符合预期格式并且解密结果一致；它并不说明 PEK 可用于验证某个特定用户。

在代码清单 10-27中，我们使用 `Unprotect-PasswordEncryptionKey` 函数来解密密码密钥。

```
PS> Unprotect-PasswordEncryptionKey | Out-HexDump
E1 59 B0 6A 50 D9 CA BE C7 EA 6D C5 76 C3 7A C5
```

*代码清单 10-27：测试密码加密密钥解密*

不同系统上的 PEK 值各不相同。此处示例中的 PEK 长度为 16 字节；应将其理解为所讨论数据格式的特征，而不是所有 Windows 版本和未来格式都必须遵循的公开接口承诺。

##### 解密密码哈希

取得 PEK 后，才具备继续处理用户记录中受保护密码验证材料所需的密钥。代码清单 10-22 中的 `V` 值索引指向相应用户记录的数据，而代码清单 10-28 则根据该记录中的格式标识选择处理方式。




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

`Unprotect-PasswordHash` 接收 PEK、用户记录中的受保护数据、账户 RID 和数据类型。类型字段用于区分不同的密码验证材料，例如 LM 与 NT 密码哈希。RID 参与旧格式的保护过程，因此解析账户记录时必须使用该账户自身的 RID，不能将其他账户的 RID 代入。

用户记录中的数据头部包含其保护格式标识。示例涵盖 RC4 和 AES 两种历史格式；PEK 的保护格式与单个用户哈希字段的保护格式并不一定相同。因此，不能根据 PEK 使用的算法推断所有用户记录都采用同一种算法。Windows 可以在更新账户数据时逐步使用较新的保护格式，而旧记录可能仍保留原有格式。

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

首先检查记录长度❶。如果数据不足以包含相应的旧格式结构，示例就将其视为没有可处理的哈希材料。现代 Windows 默认通常不再保存 LM 哈希，因此示例中对应字段为空。这里的空结果表示该记录没有提供可用的 LM 哈希数据，并不是解密失败后得到的“空密码”。

假设存在要解密的哈希，我们随后需要根据要解密的哈希类型构造一个 IV 字符串 ❷。除了 LM 和 NT 哈希之外，LSA 还可以解密其他几种哈希类型，例如密码历史记录，它存储以前的密码哈希，以防止用户改回旧密码。

该分支将 PEK、账户 RID 的字节表示及与数据类型对应的固定常量组合起来，再通过 MD5 派生 RC4 密钥❸。随后使用该密钥处理相应的加密数据区❹。这里 RID 的作用是将保护材料与具体账户记录关联起来；它本身不是密码，也不能单独用于身份验证。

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

AES 格式的数据头部包含加密内容长度❶。若长度为零，示例将该字段视为没有可用的哈希数据；否则，便从记录中解析 IV❷，并使用 PEK 处理后续加密内容❸。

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

本例中的账户没有可用的 LM 哈希材料，因此对应处理结果为空❶。NT 哈希字段则得到一个 16 字节的验证值❷。这里展示的是数据结构解析后的中间结果；在继续理解后续保护层之前，不应把它误认为已经可以直接使用的明文密码。

##### 去混淆密码哈希

即使 PEK 保护层已经处理完成，得到的数据仍不是最终的 NT 哈希。该格式还保留了一层基于 RID 派生 DES 密钥的保护。这一层源自早期 Windows NT 的哈希保护设计；后续版本在其外部增加了 Boot Key 和 PEK 等保护层。因此，RC4 或 AES 处理只是移除外层保护，不能直接将中间数据当作最终的密码哈希。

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

这一步根据账户 RID 派生两把 DES 密钥。每把 DES 密钥实际包含 56 位有效密钥材料，另有 8 个奇偶校验位组成 64 位密钥表示。代码将 RID 的字节按指定顺序拆分为两组，再为每组补入奇数校验位。这里的 RID 不是随机数，而是账户 SID 的最后一个组成部分；不同账户使用不同 RID，因此派生出的 DES 密钥也不同。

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

这里定义的 DES 解密函数采用电子密码本（ECB）模式，并关闭填充处理。随后，哈希数据的两个 8 字节块分别使用前面派生的两把 DES 密钥处理，再拼接为 16 字节结果。DES 已不适合现代密码保护；本节讨论它只是为了说明历史 SAM 数据格式如何沿用早期 NT 哈希保护结构。

最后，我们可以解密密码哈希并将其与真实值进行比较，如代码清单 10-34所示。



```
PS> Unprotect-PasswordHashDES -Hash $nt_dec -Rid 500 | Out-HexDump
51 1A 3B 26 2C B6 D9 32 0E 9E B8 43 15 8D 85 22

PS> Get-MD4Hash -String "adminpwd" | Out-HexDump
51 1A 3B 26 2C B6 D9 32 0E 9E B8 43 15 8D 85 22
```


*代码清单 10-34：验证NT哈希*

如果前面的解析和解密过程正确，最终得到的 NT 哈希应与示例密码按 NT 哈希算法计算出的结果一致。本例使用了一个仅供演示的弱密码，因此两者能够匹配。这个比较验证的是示例数据处理链是否得到预期结果；它不表示 NT 哈希是一种安全的现代密码存储方案。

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

这里不必逐项分析所有内部键，先关注与本章内容直接相关的几类数据。*Cache* 键❶保存缓存域登录所需的验证数据。当计算机暂时无法联系域控制器时，系统可以在满足条件的情况下使用这些缓存数据验证此前登录过的域用户。它们不是用户明文密码，也不是可直接用于访问网络服务的 Kerberos 票据；第 12 章将进一步介绍缓存域登录。

*SAM* 键❷是指向 SAM 配置单元相关位置的注册表链接，方便从 SECURITY 配置单元的视图中访问 SAM 数据。*Policy\\Accounts* 键❸保存 LSA 策略账户对象相关信息。*Policy* 下还有多种本地安全策略数据；例如，*PolAdtEv*❹和 *PolAdtLg*❺与系统审计配置有关，第 9 章已经介绍过这些内容。

策略对象的安全描述符保存在 *Policy\\SecDesc* 键❻中。LSA 需要持久化这些安全描述符，以便在系统重启后继续执行相应的对象访问控制。

最后，*Policy\\Secrets* 键❼保存 LSA Secret 对象的持久化数据。代码清单 10-36 将进一步查看其中的子项。这里展示的是内部存储结构，实际访问仍受系统安全边界和相应特权控制。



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

[代码清单 10-36 列出了 *Secrets* 下的 Secret 对象名称❶。这些名称与通过 LSA 策略接口打开 Secret 时使用的名称相对应。例如，列表中包含前面介绍过的 *DPAPI_SYSTEM*。

每个 Secret 子键又包含若干字段❷，用于保存当前值、旧值、更新时间以及安全描述符等信息。示例读取 `CurrVal` 下的数据，并以十六进制形式显示❸。这里看到的是注册表中的持久化表示，并不是 LSA 策略接口返回的明文 Secret 值。LSA 会对 Secret 数据进行额外保护；因此，两种接口呈现出的字节内容并不相同。其具体保护格式属于内部实现细节，可能随 Windows 版本变化。

### 实际示例

下面通过几个场景，将本章介绍的账户管理和 LSA 接口联系起来。示例用于理解权限边界与系统行为；执行前应确认目标是自己管理或明确获准测试的计算机。

#### RID 循环枚举

前面“名称查找与映射”一节介绍了 RID 枚举。它利用 LSA 名称查找接口，将一组候选 SID 映射为账户名称，从而识别目标域中存在的用户或组；这一过程不要求调用者拥有 SAMR 中用于枚举账户的权限。代码清单 10-37 展示了原书中的实现思路。该示例应仅在授权实验环境中使用，同时要注意目标系统的匿名访问限制、远程策略权限和审计配置都会影响结果。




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

函数接收目标服务器、域名称以及 RID 检查范围等参数❶。示例将范围默认设为 500 至 1499；这只是实验中选取的范围，并不能保证覆盖目标环境中的所有账户或组。

随后，脚本打开目标系统的 LSA 策略对象，并请求 `LookupNames` 访问权❷。它先将域名称解析为域 SID❸，再根据给定 RID 范围构造候选 SID，并批量查询对应名称❹。返回结果中的 `NameUse` 用于说明 SID 对应的对象类别；值为 `Unknown` 表示此次查找未能将该 SID 映射到已知名称❺。过滤这些结果后，就能看到成功解析的账户或组。

最后，示例连接到另一台实验计算机执行查询❻。是否能够成功取决于调用者是否能够建立远程连接、通过身份验证，并获得目标 LSA 策略对象所需的访问权。RID 枚举并不是绕过认证的方式，也不意味着任何经过身份验证的普通用户都能在所有 Windows 配置中执行此查询。

#### 强制更改用户密码

前面介绍 SAM 用户对象时，已经区分了 `ChangePassword` 和 `ForcePasswordChange`。后者允许获授权的管理主体在不知道旧密码的情况下重设账户密码。代码清单 10-38 展示了如何通过 SAMR 用户对象执行这一管理操作。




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

首先定义辅助函数，在指定服务器上连接 SAM、打开相应域，再以 `ForcePasswordChange` 访问权请求目标用户对象。如果用户对象的 DACL 没有向调用者授予该权限，打开操作就会失败。

随后，设置密码的函数通过控制台读取新密码，并以 `SecureString` 形式传递给用户对象的 `SetPassword` 方法。`Expired` 参数用于控制是否要求用户在后续登录时更改密码。这里演示的是管理员重设密码的管理路径，与要求用户提供旧密码的自助式密码更改不同。

我们可以通过以管理员身份运行代码清单 10-39中的脚本来测试密码设置函数。




```
PS> Set-UserPassword -Server $env:COMPUTERNAME "user"
New Password: *********
```


*代码清单 10-39：在当前计算机上设置用户密码*

本例中的调用者通过目标计算机上的本地管理员权限获得 `ForcePasswordChange`。对远程计算机执行相同操作时，必须使用远程服务器认可的身份进行连接，并且该身份需要在目标用户对象的安全描述符上获得相应权限。是否属于本地管理员只是常见的授权途径之一，真正决定操作能否执行的是目标对象授予的访问权及服务器端策略。

#### 提取所有本地用户哈希

前面已经介绍了 SAM 账户记录中密码验证材料的存储结构及其保护层次。代码清单 10-40 将前述解析逻辑组合起来，对本地账户记录进行汇总。需要强调，输出是密码验证哈希，不是用户明文密码；取得这些材料会显著增加账户遭受离线猜测或凭据重用攻击的风险。此类检查只应在隔离实验或经授权的取证环境中进行，并应妥善保护输出数据。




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

第一个函数负责从单条用户记录中定位相应的密码验证字段❶。根据是否指定 `LmHash`，它选择 LM 或 NT 对应的数据索引和类型标识，再将数据交给前面介绍的格式处理函数。第二个函数则负责读取账户 RID、用户名及对应的验证材料，并整理成便于查看的结果对象❷。

示例先取得用于处理账户记录的 PEK❸，再枚举本地用户记录并逐条传入汇总函数❹。输出中的 LM 和 NT 字段分别代表不同类型的密码验证材料；空字段表示该账户记录没有提供相应数据，并不表示账户没有密码。请勿将这些哈希导出到普通日志、共享目录或未经保护的文件中。

### 总结

本章先回答「账户由谁管理」：本地账户由计算机自己的账户数据库管理，域账户由 AD 域管理；域林则组织一个或多个域及其共享的目录基础。随后用示例查看本地用户、组和 SID，并区分创建账户、加入组和改变账户状态这几种操作。能在管理工具里看到一个账户，并不代表它已通过身份验证或取得资源权限。

接着，本章转向 LSA 策略数据库，区分登录权利与系统特权，并介绍 LSA 账户对象、Secret 对象和受信任域对象。通过 SAMR 与 LSA 远程策略接口，可以在授权范围内查询或管理本地账户、账户权利、秘密和信任信息。这里还说明了 SAMR Group 与 Alias 的区别：Windows 管理工具中常见的本地组，通常对应 SAMR 的 Alias 对象。

本章最后介绍 SAM 与 SECURITY 配置单元的本地存储结构，解释账户记录、Boot Key、PEK、密码验证材料和 LSA Secrets 之间的关系，并通过示例说明这些内部数据如何受到额外保护。注册表结构属于 Windows 内部实现细节；理解其组织方式有助于理解安全体系，但直接访问其中的凭据材料不应成为常规管理方式。

下一章将从本地账户与策略转向 Active Directory，介绍域目录如何保存用户、组、计算机和信任关系，以及目录对象如何通过 LDAP 等协议提供访问。

## 第 11 章 Active Directory

上一章介绍了本地域中的身份验证配置。本章将转向企业网络域，说明 Active Directory 如何存储域中的用户和组配置。我们会先使用 PowerShell 检查域配置，并枚举其中的信任关系、用户和组；随后再分析 Active Directory 的内部结构，以及如何通过网络访问目录中的原始信息。

了解 Active Directory 的结构后，我们还会进一步考察 Windows 如何控制对这些信息的读取和修改。与 Windows 的许多其他组件一样，Active Directory 使用安全描述符定义访问权限，并据此允许或拒绝访问。

### Active Directory 简史

在 Windows 2000 之前，Windows NT 企业网络域使用域控制器上的 SAM 数据库维护域用户和组。域成员通过 Netlogon 相关机制与域控制器协作完成域身份验证，传统 NTLM 认证依赖基于 MD4 的 NT 密码哈希。管理员可以通过上一章介绍的 SAM 远程管理接口维护域账户。

Windows 2000 引入 Active Directory 目录服务，并将 Kerberos 纳入 Windows 域身份验证体系，改变了域账户的存储、查询和认证方式。Netlogon 并没有因此被淘汰：它仍负责域控制器定位、机器安全通道及适用的传递认证等任务。Kerberos 与 Netlogon 在现代域环境中承担不同职责，不能简单理解为新旧协议之间的替代关系。

与传统 SAM 账户数据库相比，Active Directory 是通用目录服务，能够存储多种类型的目录对象及其属性。除了用户、组和计算机账户，目录还可以保存组织单位、站点、服务连接点及其他应用程序对象。管理员可以扩展目录架构，为对象增加适用的属性和类定义；也可以通过对象的安全描述符，将特定目录对象或属性的管理职责委派给不同主体。目录中保存的信息可以参与应用程序的授权决策，但目录属性本身并不会自动转化为 Windows 访问令牌中的权限。

Active Directory 数据库保存在域控制器本地，客户端和管理工具通常通过轻量级目录访问协议（Lightweight Directory Access Protocol，LDAP）查询和修改目录对象。LDAP 通常使用 TCP 389；启用 LDAP over TLS（LDAPS）时通常使用 TCP 636。域控制器之间的目录复制则使用其他专门协议和机制，不能把 LDAP 查询与 AD 复制视为同一操作。

LDAP 的设计受到 X.500 目录服务模型的影响。X.500 定义了目录信息树、对象名称及目录访问等概念；LDAP 提供了更轻量的网络访问协议。X.509 证书格式也与 X.500 命名和目录概念有历史联系，但证书编码与 LDAP 目录查询是不同的技术。


### 探索 Active Directory 域与 PowerShell

让我们从域配置的高层概览开始探索 Active Directory。图 11-1 展示了一个示例林（当然，你的配置可能有所不同）。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-1.webp)

图 11-1：一个 Windows 林示例

为了探索这个林，我们将运行各种 PowerShell 命令来枚举其域、用户、组和设备。如果你想跟着操作，可以在附录 A 中找到类似域配置的设置说明。

#### 远程服务器管理工具

Windows 提供的 Active Directory PowerShell 模块封装了常见的目录管理操作，例如查询林、域、用户、组和计算机对象。该模块包含在远程服务器管理工具（Remote Server Administration Tools，RSAT）的 AD DS 与 AD LDS 工具功能中。域控制器通常已安装相应管理工具；管理工作站则可以按需安装 RSAT，不必为了运行这些命令而将客户端提升为域控制器。

运行本章示例前，需要确认系统已安装 Active Directory PowerShell 模块。较新的 Windows 客户端版本可通过“可选功能”安装 RSAT；较旧版本的安装方式则可能不同。代码清单 11-1 使用 Windows Capability 接口查找并安装 AD DS 与 AD LDS 管理工具。实际可用的功能名称和安装方式取决于 Windows 版本及系统更新状态。




```
PS> $cap_name = Get-WindowsCapability -Online |
Where-Object Name -Match 'Rsat.ActiveDirectory.DS-LDS.Tools'
PS> Add-WindowsCapability -Name $cap_name.Name -Online
```


*代码清单 11-1：安装远程服务器管理工具*

本节示例需要能够连接到 Active Directory 域，并使用具备相应目录读取权限的账户执行。可以在附录 A 所述的实验域中运行；如果计算机未加入域，也可以在已配置 DNS、网络连通性和适当凭据的情况下显式指定目标域控制器。

#### 基本林和域信息

首先收集当前连接环境中的林和域信息。代码清单 11-2 假定命令在示例林的根域 *mineral.local* 中执行，并使用当前登录凭据查询 Active Directory。若在多域或多林环境中操作，应留意命令实际连接的域控制器和查询范围。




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

首先，使用 `Get-ADForest` 获取当前林的信息❶。返回对象包含多个林级属性，其中 `Domains` 列出林中的域 DNS 名称❷；`GlobalCatalogs` 则列出承担全局编录（Global Catalog，GC）角色的域控制器❸。GC 保存本域的完整目录数据，以及林中其他域对象的部分属性集合，可用于林范围的目录搜索。

随后使用 `Get-ADDomain` 查询当前域的信息❹。示例选择了四个属性。`PDCEmulator` 表示当前域中承担 PDC 模拟器操作主机角色的域控制器。传统 Windows NT 域曾采用主域控制器和备份域控制器模型；Active Directory 则允许多个域控制器共同处理目录读写和身份验证请求，不再依赖单一 PDC 作为唯一权威数据库。

不过，PDC 模拟器仍承担若干重要职责。例如，域控制器在处理密码验证失败时，可以联系 PDC 模拟器检查密码是否刚刚发生更改；密码更改也会触发向 PDC 模拟器的优先复制通知。因此，PDC 模拟器对密码相关操作具有特殊地位，但不能简单说所有密码更改都必须先在 PDC 模拟器上完成。它还承担时间同步、账户锁定处理和部分旧版客户端兼容等职责。

`DomainSID` 是该域中用户、组和计算机等安全主体 SID 的共同前缀，后面再附加各对象的 RID。它与第 10 章介绍的本地账户域 SID 具有相同的 SID 结构，但作用范围是整个 AD 域。`DNSRoot` 和 `NetBIOSName` 分别表示域的 DNS 名称和 NetBIOS 名称；后者用于兼容传统 Windows 命名方式。

用户账户可以通过不同名称形式表示。用户主体名称（User Principal Name，UPN）通常采用 `alice@mineral.local` 的格式；传统的下级登录名（Down-Level Logon Name）则采用 `MINERAL\\alice` 的格式。两者是同一账户的不同登录名称表示方式，并不意味着账户在目录中有两份独立记录。实际登录时可使用哪种名称，取决于登录界面、认证协议及域配置。

随后使用 `Get-ADDomainController` 列出当前域中的域控制器❺。本例只返回 `PRIMARYDC`。域控制器为域目录和身份验证服务提供支持；一个域可以部署多台域控制器，以提高可用性并分担请求。

`Get-ADTrust` 可用于查询当前域对象所记录的信任关系❻。本例显示两个双向信任。`Uplevel` 表示对端是基于 Active Directory 的 Windows 域；`Downlevel` 则表示传统 Windows NT 域类型。`Direction` 是从当前查询域的角度解释的信任方向，`TrustType` 表示信任类别。单凭这两个字段不能完整判断父子域、快捷、外部或林信任的所有属性；查询当前域的信任对象，也不等于已经枚举整个林中的全部认证路径。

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

[`Get-ADUser`](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduser) 查询的是目录中的用户对象，而 `Get-LocalUser` 查询的是本机账户。已知账户的标识时，可用 `-Identity` 查一个对象；需要找一批对象时，才用 `-Filter` 或 `-LDAPFilter`。代码清单 11-3 使用 `-Filter *` 请求当前范围内的所有用户；实际管理中，通常把查询基点限定到相关容器或 OU，再按条件筛选。

输出显示 `SamAccountName`、账户启用状态和 SID。域用户 SID 通常以当前域的 `DomainSID` 为前缀，最后的 RID 用于区分域内对象。需要注意，默认的 `Get-ADUser` 输出属性有限；如需其他属性，应显式使用 `-Properties` 请求。

Active Directory 不会以可供 LDAP 客户端直接读取的明文属性保存用户密码。域账户的密码验证材料由目录服务以受保护的形式维护，并通过受限的认证与复制机制处理。拥有普通目录读取权限，并不意味着可以读取这些密码验证材料；但具有足够目录复制权限或能够访问域控制器备份的主体，可能获得高度敏感的凭据数据。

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

输出同时包含 *BUILTIN* 域中的组（例如 *BUILTIN\\Administrators*）和当前 AD 域中的组（例如 *Enterprise Admins*）。可以通过 SID 前缀区分它们：本例的域 SID 前缀为 `S-1-5-21-1195776225-522706947-2538775957`；而 BUILTIN 组使用固定的 `S-1-5-32` 前缀。

域目录的 `Builtin` 容器保存[内置本地组（Builtin Local）](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups)。它们是目录对象，成员关系由该域的目录维护，在同一域的域控制器之间复制。成员计算机各自的本地内置组则由本机管理。即使两边的组都叫 `Administrators`，也使用相同的内置组 SID，仍不能据此断定它们有相同成员。某个组是否出现在令牌中，还取决于登录使用的账户、组作用域及目标计算机。

AD 安全组具有三种常见作用域：全局、通用和域本地。它们主要规定组成员可以来自哪些账户范围，以及组可以在哪些资源域中用于授权；作用域并不决定 LDAP 客户端能否查询该组对象。

- **全局组（Global）**：通常包含同一域中的用户、计算机和全局组，可用于对其他受信任域中的资源进行授权。
- **通用组（Universal）**：可以包含林中不同域的账户、全局组和通用组，适用于林内及满足信任条件的跨林授权。其成员关系信息会参与全局编录相关处理。
- **域本地组（Domain Local）**：可以包含适用信任范围内的账户及其他组，主要用于授权本域中的资源。

这些规则决定成员关系和授权范围，但不应将组作用域理解为资源访问权限本身。最终访问仍由目标资源的 ACL、访问令牌和请求权限共同决定。SAMR 的 Group 与 Alias 对象是另一套管理接口中的对象类型，不应与 AD 的三种组作用域直接一一对应。

以默认的 *Enterprise Admins* 和 *Domain Admins* 为例。*Enterprise Admins* 定义在林根域中，默认采用通用作用域，主要用于林级管理。其成员关系受通用组规则约束；它在默认安全配置下拥有广泛的林级管理权限，但具体操作仍受目录对象 ACL、委派设置和安全保护机制约束。

*Domain Admins* 则是每个域各自维护的全局安全组。其成员必须符合全局组的成员规则，默认情况下在所属域内拥有重要的管理能力。其他域可以在适用的信任与授权场景中引用该组，但不能因此认为它在其他域自动具有同等的管理员权限。需要区分组成员资格、默认权限分配和目标资源上的实际有效权限。

在 SAMR 接口中，域本地组通常以 Alias 对象表示，而全局组和通用组则以 Group 对象表示。这种划分与前一章本地 SAM 中 Group 和 Alias 的区别有关，但 AD 目录本身的组作用域语义更丰富。SAMR Group 的成员操作使用域内 RID 表示成员，因此不能简单通过这组接口完成所有跨域通用组成员管理。管理 Active Directory 组时，应优先使用 AD 管理接口，例如 Active Directory PowerShell 模块或 LDAP，而不是把 SAMR 当作完整的 AD 组管理接口。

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

参考：[MS-NRPC：Pass-Through Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/70697480-f285-4836-9ca7-7bb52f18c6af)、[Active Directory domain join permissions](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/active-directory-domain-join-permissions)、[KB5008383：Active Directory permissions updates](https://support.microsoft.com/help/5008383)、[KB5020276：Netjoin domain join hardening changes](https://support.microsoft.com/en-us/servicing/os/windows/2022/10/kb5020276-netjoin-domain-join-hardening-changes)、[计算机账户重用相关错误](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/failure-when-you-use-an-existing-computer-account-to-join-a-domain)、[机器账户密码更新策略](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/domain-member-disable-machine-account-password-changes)。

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

**搜索范围、过滤条件与返回属性是三个不同的维度。** 搜索基点（Search Base）确定从目录树中的哪个对象开始，搜索范围（Search Scope）确定检查该对象本身、直接子对象还是整个子树，过滤器（Filter）则决定哪些候选对象符合查询条件。请求属性列表只决定匹配对象返回哪些属性，并不会扩大搜索范围，也不会授予读取这些属性的权限。

LDAP 搜索通常使用三种范围：

| 范围 | 检查的对象 | 典型用途 |
| --- | --- | --- |
| Base | 仅搜索基点对象本身 | 读取 RootDSE、命名上下文根或已知 DN 对象 |
| One-Level | 仅搜索基点的直接子对象 | 枚举某个 OU 或容器的直接成员 |
| Subtree | 搜索基点及其所有后代对象 | 在一个域或 OU 子树中查找用户、计算机或组 |

例如，以 `OU=IT,DC=mineral,DC=local` 为搜索基点时，One-Level 可以列出 IT OU 的直接子对象；Subtree 则还会搜索其下级 OU 中的对象。若把搜索基点改为域根，Subtree 的范围就可能覆盖整个域的目录分支。搜索范围是查询语义，不是安全边界：即使某个对象位于搜索范围内，服务器仍会根据请求者的安全上下文和目录访问规则决定对象是否可见、属性是否可读。

LDAP 过滤器表达的是匹配条件。例如，`(&(objectCategory=person)(objectClass=user)(sAMAccountName=alice))` 表示查找同时满足这些条件的对象。但在 AD DS 中，过滤器并不能绕过属性访问控制：服务器通常要求调用者对候选对象的父对象具有 `List Contents` 权限，并要求调用者对参与过滤的属性具有相应的 `Read Property` 权限。若调用者无权读取某个属性，该属性在搜索过滤器求值和结果返回时通常都按“不存在”处理。因此，即使过滤器引用了某个属性，也不能借此读取其受保护的值，或可靠判断该属性是否设置了特定内容。

默认情况下，AD DS 只依据父对象上的 `List Contents` 权限决定其子对象是否可见。如果启用 `List Object` 模式，则在调用者没有父对象 `List Contents` 权限时，只有同时对目标对象及其父对象拥有 `List Object` 权限，目标对象才可见。该模式由 `dSHeuristics` 的相应字符控制，默认关闭。参见 [MS-ADTS：Checking Object Visibility](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/4a7705f7-c61e-4020-86a7-41a44fb233e5)。

请求返回属性与过滤条件中的属性都受属性级访问检查约束，但二者仍是不同的请求用途。特殊属性还可能要求额外权限，例如读取 `nTSecurityDescriptor` 的 DACL 信息需要 `READ_CONTROL`，读取 SACL 则需要 `ACCESS_SYSTEM_SECURITY`。因此，知道对象 DN、把属性写进过滤器或把属性列入返回列表，都不会自动获得读取权限。详细规则见 [MS-ADTS：Access Checks](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8271b44d-a755-4872-a762-1ac57152099d) 和 [MS-ADTS：Extended Access Checks](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e6685d31-5d87-42d0-8a5f-e55d337f47cd)。

因此，分析一次 LDAP 查询时，应分别记录：搜索基点、搜索范围、过滤器、请求返回的属性，以及实际返回的对象和属性。查询结果是服务器在当前连接身份、目录副本和请求条件下返回的数据，不是目录中全部数据的清单，也不能单独证明请求者拥有修改对象或执行其他目录操作的权限。

![LDAP 搜索范围、对象可见性与属性访问检查](./image/diagrams/ad-ldap-search-access-check.svg)

*补充示意图：AD DS 在确定候选对象后，还会检查对象可见性和属性读取权限；不可读取的属性值在过滤器求值和结果返回中通常按不存在处理。*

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

这里需要区分三个层次：`classSchema` 对象定义一种对象类，`attributeSchema` 对象定义一种属性；目录中的实际用户、组或计算机对象则是这些类定义的实例。对象的 `objectClass` 是多值属性，记录其类层次中的类；这些类共同决定对象允许具有哪些属性。属性值保存在对象实例上，而不是保存在 `classSchema` 定义中。换言之，架构描述“对象可以是什么、可以有哪些属性”，对象实例才保存具体的目录数据。

对象类可通过 `subClassOf` 形成继承关系，并可通过辅助类扩展属性集合。因此，判断某个实例是否允许包含某属性，不能只查看最具体类的 `mayContain` 或 `mustContain`：还要考虑父类继承、辅助类，以及系统维护的属性列表。`mustContain` 表示创建或维护对象时必须满足的架构要求；它并不意味着该属性对所有用户可读，也不意味着该属性只能由系统写入。属性能否读取或修改，还要结合属性自身定义、对象安全描述符和目录服务的额外规则判断。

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

目录对象的安全描述符存储于 `nTSecurityDescriptor`，可包含所有者、主组、DACL 和 SACL。DACL 中的 ACE 参与访问判定；SACL 可以包含用于审核的 ACE。能够读取对象的普通属性，并不等于能读取完整的安全描述符：读取所有者、主组或 DACL 通常需要 `READ_CONTROL`；读取 SACL 需要相应的系统安全访问权和特权。LDAP 的 Security Descriptor Flags 控制只指定要返回哪些部分，不会授予读取这些部分的权限。

安全描述符保护的是目录对象及其访问操作，但目录服务还支持更细粒度的授权。一个对象的 DACL 可以包含普通 ACE，也可以包含对象特定 ACE；后者通过 GUID 将访问权限定到特定属性、属性集、子对象类或控制访问权。因而，“能读取对象”与“能读取对象的每个属性”不是同一结论，“能读取属性”也不意味着可以写入该属性。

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

**目录对象的 ACE 继承需要同时考虑父对象、目标对象类型和继承标志。** 父对象上的 ACE 可以通过 `OBJECT_INHERIT_ACE`、`CONTAINER_INHERIT_ACE` 等标志传递到适用的子对象；目录服务还会根据对象类和对象特定 ACE 中的 `InheritedObjectType` 判断该规则是否适用于当前子对象类型。`ObjectType` 则限定 ACE 所授予或拒绝的访问权对象，例如某个属性或子对象类。两种 GUID 作用不同：前者限定访问权针对什么，后者限定继承到哪类对象。

继承标志还决定 ACE 在当前对象上是否立即生效，或仅作为后代对象的继承模板。`INHERIT_ONLY_ACE` 表示该 ACE 不作用于当前对象；`NO_PROPAGATE_INHERIT_ACE` 限制继承继续向更深层级传播。对象的 DACL 保护标志（`SE_DACL_PROTECTED`，在管理界面中常显示为“禁用继承”）则阻止父对象的可继承 ACE 自动合并到该对象。保护 DACL 不会删除对象上已有的显式 ACE，也不意味着对象不再执行访问检查。

因此，检查某个 OU 或用户对象的权限时，不能只看该对象当前显示的 ACE 列表。还应区分显式 ACE 与继承 ACE，确认 ACE 的继承来源、适用对象类、访问权 GUID、是否为 inherit-only，以及目标对象是否启用了 DACL 保护。父 OU 上一条允许写入属性的 ACE，只有在继承范围和对象类型均匹配时，才会对下级对象产生相应效果。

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

本节建立在第 2 卷第 4、5、7 章介绍的访问令牌、安全描述符和访问检查算法之上。AD DS 沿用 Windows 的 SID、DACL、ACE 与访问掩码模型，同时增加目录服务专用的访问权类别，以及由架构 GUID 标识的属性、属性集和子对象类范围。理解普通访问检查的输入和 ACE 匹配过程后，再看 AD 的对象类型树与扩展权利，就不会把目录服务权限误认为一套与 Windows 安全模型无关的独立机制。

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

例如，人事 OU 中有一条允许 HR Readers 读取用户对象 telephoneNumber 属性的规则。其语义可以描述为：受托主体是 HR Readers，访问权类别是 Read Property，ObjectType 对应 telephoneNumber 属性的 schemaIDGUID，InheritedObjectType 对应 user 类的 schemaIDGUID，并具有适当的继承范围。此例仅用于解释字段含义，不是可以直接应用的配置；实际继承结果与其他 ACE 仍需检查。

**属性集与服务器约束**

属性集将若干属性组织成共同的授权范围。相关属性定义可以关联属性集 GUID；服务器可以依据适用的属性和属性集规则检查具体属性操作。授予某一属性的访问权与授予整个属性集的访问权并不等价。

DACL 检查通过也不意味着 LDAP 操作一定成功。目录服务器还要处理对象架构、必需属性、语法、值约束和具体操作的额外安全规则。验证写入与普通属性写入的区别，正体现在服务器对操作语义的额外要求上。

阅读目录对象权限时，先确认操作、目标对象及其类，再识别 ACE 的访问掩码、GUID 类型、受托主体与继承状态。不要仅依据工具显示的友好名称推断最终权限。

还要区分**查询可见性、属性读取权和目录修改权**。LDAP 搜索返回某个对象，说明该对象在本次搜索中对调用者可见；返回某个属性值，说明服务器允许本次读取该属性。两者都不能证明调用者拥有 `WriteProperty`、`CreateChild`、`DeleteChild`、`WriteDacl` 或控制访问权。反过来，调用者可能知道对象的 DN，却因缺少 List 或 ListObject 等权限而无法通过父对象枚举发现它；这也不代表对象不存在。

目录服务器对一次操作的处理不仅包括 DACL 访问检查，还可能包括架构约束、属性语法和值检查、对象状态限制，以及针对特定操作的附加安全规则。例如，读取 `unicodePwd` 不会因为普通 `ReadProperty` ACE 而变得可行；密码修改使用专门的控制访问权和密码操作规则。由此可见，LDAP 查询结果反映的是一次具体请求的结果，而不是对目录对象全部有效权限的完整报告。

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

当我们运行访问检查时，可以看到拒绝 ACE 已从 `pwdLastSet` 属性中移除了 `ReadProp` 访问权限 ❸。集合中的其他属性仍保留其 `ReadProp` 访问权限。对象类型树中的属性集节点代表对该组属性的整体检查；由于其中有一个成员属性不可读，该节点不会被报告为整体具有 `ReadProp` 权限。这不表示属性集中的所有属性都被拒绝，实际读取其他未受拒绝 ACE 影响的属性仍可成功。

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

使用 `IsControl` 属性，我们过滤输出，使其仅包含名称中包含 password 的控制访问权限。如果扩展权限上的 `validAccesses` 属性设置为 `ControlAccess`，则 `IsControl` 属性为 true。结果包括两个常用的控制访问权限：`User-Change-Password` 和 `User-Force-Change-Password`。它们分别控制密码更改与密码重置操作；这两种操作都通过目录服务专门处理的密码属性更新完成，不能用普通的 `WriteProp` 权限替代。相关定义见 [User-Change-Password](https://learn.microsoft.com/en-us/windows/win32/adschema/r-user-change-password) 和 [User-Force-Change-Password](https://learn.microsoft.com/en-us/windows/win32/adschema/r-user-force-change-password)。

这两个权限对应不同的密码操作。`User-Change-Password` 用于密码更改：被修改账户的调用者必须拥有该对象上的此控制访问权，并在操作中提供当前密码。`User-Force-Change-Password` 用于密码重置：调用者必须在目标账户对象上拥有此控制访问权，操作不要求提供目标账户的旧密码。两者不能互相替代，也不能仅凭拥有其中一个权限就认定密码操作必然成功；目录服务器还会检查密码编码、密码策略及其他适用约束。它们与第 10 章介绍的 SAM 用户访问权限 `ChangePassword` 和 `ForcePasswordChange` 在用途上相对应。

为了举例说明目录服务器如何检查控制访问权限，假设管理员需要重置另一个用户的密码。代码清单 11-35 将展示服务器所需的控制访问权检查。




```
❶ PS> $sd = New-NtSecurityDescriptor -Type DirectoryService -Owner "SY" 
-Group "SY"
PS> $right = Get-DsExtendedRight -Name 'User-Force-Change-Password'
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Type AllowedObject
-Access ControlAccess -ObjectType $right.RightsId
❷ PS> $user = Get-DsSchemaClass user
PS> $obj_tree = New-ObjectTypeTree -SchemaObject $user
PS> Add-ObjectTypeTree -Tree $obj_tree -SchemaObject $right
❸ PS> $change = Get-DsExtendedRight -Name 'User-Change-Password'
PS> Add-ObjectTypeTree -Tree $obj_tree -SchemaObject $change
❹ PS> Get-NtGrantedAccess $sd -ObjectType $obj_tree -ResultList -PassResult |
Format-Table Status, SpecificGrantedAccess, Name
              Status SpecificGrantedAccess Name
              ------ --------------------- ----
STATUS_ACCESS_DENIED                  None user
      STATUS_SUCCESS         ControlAccess User-Force-Change-Password
STATUS_ACCESS_DENIED                  None User-Change-Password
```


*代码清单 11-35：检查 User-Force-Change-Password 控制访问权限*

首先，我们创建一个新的安全描述符，获取 `User-Force-Change-Password` 控制访问权，并向安全描述符中添加一个 ACE，授予该权限❶。接下来，我们查询用户架构类，并使用它构建对象类型树❷。为了对比，我们还将 `User-Change-Password` 控制访问权加入树中❸。

执行访问检查后❹，可以看到该安全描述符授予了 `User-Force-Change-Password`，但没有授予 `User-Change-Password`。这符合管理员重置其他用户密码的授权模型。此处展示的是访问权匹配，不是完整的密码重置过程；实际操作仍须满足 LDAP 密码修改格式、连接保护要求和域密码策略等条件。

与其他类型的访问一样，安全描述符可以通过非对象ACE或在对象类上授予ControlAccess权限。从访问检查的角度来看，ControlAccess获得控制访问权限；目录服务器不一定知道其中的区别。管理员也可以扩展控制访问权限列表，尽管这通常需要第三方应用程序来检查该权限，因为目录服务器不会知道它。

#### 分析写入验证访问权限

最后讨论验证写入（Validated Write）。它与扩展权利、属性集一样可以通过 controlAccessRight 对象表达相关定义，但验证写入使用 SELF 类别的访问掩码。该操作还要求目录服务器实施额外的语义验证；创建自定义权利定义并不会让服务器自动实现新的验证逻辑。代码清单 11-36 通过 IsValidatedWrite 属性列出相应定义。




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

验证写入（Validated Write）允许调用者在没有普通 `WriteProperty` 权限的情况下，执行目录服务明确支持的特定属性更新；服务器会在写入前执行该权利对应的语义验证。它不是对任意属性开放的通用写入权限，也不能通过自行创建一个 `controlAccessRight` 对象来增加新的验证写入行为。

例如，组对象的 `member` 属性保存组成员的 DN。拥有该属性 `WriteProperty` 权限的主体可以在其他约束允许的范围内修改成员列表；而仅拥有组对象 `Self-Membership` 验证写入权的调用者，只能将代表自己的用户对象 DN 添加到组中，或从组中移除自己的 DN，不能借此添加或删除其他成员。服务器会将提交的值与当前调用者对应的用户对象进行匹配，并拒绝不符合该规则的修改。

这里的 `Self` 是访问掩码中的验证写入权限类别（`RIGHT_DS_WRITE_PROPERTY_EXTENDED`），与 ACE 中可能出现的 `SELF` 安全主体 SID 是两个不同概念。前者表示请求执行某种受验证约束的写入操作；后者用于在适用的目录对象安全描述符中代表对象自身对应的安全主体。分析 ACE 时必须分别识别访问掩码和 Trustee SID，不能因名称相似而混淆。

验证写入的可用范围由 AD DS 预定义的权利及对应服务器逻辑决定。`Self-Membership` 是其中一个例子；其他验证写入还可以约束计算机对象的 DNS 主机名或 SPN 等属性。具体可写属性、允许值及验证条件由 MS-ADTS 定义，而不是由架构中的普通属性语法单独决定。参见 [MS-ADTS：Validated Writes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/20504d60-43ec-458f-bc7a-754eb64446df) 和 [MS-ADTS：Member](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1dea6a2c-a692-427f-8571-68a8a5c7b735)。

我们不会为写入验证访问权限执行示例访问检查，因为它与代码清单 11-35中针对控制访问权限的检查相同；只需更改查询的扩展权限，并检查是否授予了Self访问权限。与ControlAccess一样，非对象ACE也可能授予Self访问权限，而无需针对写入验证访问权限的特定ACE。

请注意，管理员无法修改写入验证访问权限列表；这是因为目录服务器不知道如何强制执行该限制。第三方应用程序也无法实现此行为，因为其目的是限制可以对目录进行的更改。

#### 访问 SELF SID

ACE 中的 `SELF`（S-1-5-10）是一个占位 Trustee SID，表示安全主体对象自身所代表的安全主体。它不是请求者当前登录身份的别名，也不是安全描述符的 Owner SID。对 AD DS 安全主体对象 O 执行访问检查时，目录服务器在评估 O 的 `nTSecurityDescriptor` 之前，将其中 Trustee SID 为 `S-1-5-10` 的 ACE 替换为 O 的 `objectSid`。随后，替换后的 SID 才与请求者安全上下文中的用户 SID 和组 SID 进行匹配，以确定该 ACE 是否适用于请求者。这个替换以被访问对象为基准，不是把请求者 SID 填入 ACE。

`SELF` 只用于代表具有 `objectSid` 的安全主体对象自身，例如用户、组和计算机账户；它不是所有目录对象的通用占位符。`objectSid` 属性保存的是该安全主体的 SID，而不是当前请求者的 SID，也不等于该对象的 Owner SID。

代码清单 11-37 展示了如何提取计算机账户的 `objectSid`。

```
PS> $computer = Get-ADComputer -Identity $env:COMPUTERNAME
PS> $computer.SID.ToString()
S-1-5-21-1195776225-522706947-2538775957-1104

PS> Get-DsObjectSid -DistinguishedName $computer.DistinguishedName
Name              Sid
----              ---
MINERAL\GRAPHITE$ S-1-5-21-1195776225-522706947-2538775957-1104
```

*代码清单 11-37：获取计算机账户的 objectSid*

访问该属性有多种方式。最简单的方法是使用 `Get-ADComputer`、`Get-ADUser` 或 `Get-ADGroup` 命令，这些命令会自动提取 SID。在代码清单 11-37 中，我们获取了当前计算机账户的 SID。或者，使用 `Get-ADObject` 时也可以请求 `objectSid` 属性。

NtObjectManager 模块提供的 `Get-DsObjectSid` 命令也能完成此操作。该命令需要对象的完整可分辨名称，并返回可直接用于访问检查的 SID 对象。将目标对象的 SID 传递给 `Get-NtGrantedAccess` 的 `Principal` 参数，可以在本地访问检查示例中模拟 AD DS 对 `SELF` 的替换。`Principal` 是调用者显式提供的替换值；访问检查辅助函数不会自动查询目录对象。模拟 AD DS 对象访问时，应传入被访问对象的 `objectSid`，而不是默认传入当前调用者的用户 SID。

#### 执行额外的安全检查

在大多数情况下，访问检查过程基于分配给对象的安全描述符授予对目录的访问权限，但也有几个例外。例如，目录支持`SeRestorePrivilege`和`SeTakeOwnershipPrivilege`等特权，用于更改安全描述符的组件。让我们讨论一些额外的非标准检查。

##### 将工作站添加到域

`SeMachineAccountPrivilege`（Add workstations to domain）是用户权利，不是 DACL 中的 ACE，也不等同于 OU 上的 `CreateChild` 权限。在传统默认配置中，经过身份验证的用户可以使用这项权利创建数量受限的计算机账户。域加入时，如果目标计算机对象不存在，客户端会使用加入凭据执行 LDAP Add；调用者必须具有 `SeMachineAccountPrivilege`，或在目标 OU/容器上具有针对 `computer` 类的 `CreateChild` 权限。这是两条不同的授权路径：前者受域对象上的 `ms-DS-MachineAccountQuota` 配额限制，后者属于委派的目录对象创建权限，不受该配额限制。

`ms-DS-MachineAccountQuota` 属性位于域对象上，默认值为 10。通过用户权利路径创建计算机账户时，目录服务使用 `mS-DS-CreatorSID` 记录创建者 SID，并根据该属性统计由该安全主体创建的计算机对象数量。`mS-DS-CreatorSID` 是创建者标识，不是安全描述符中的 Owner SID；两者可以指向不同的安全主体。

SAMR 的 `SamrCreateUser2InDomain` 方法定义了更具体的计算机账户创建路径：当客户端没有目标容器的 `ACTRL_DS_CREATE_CHILD` 权限、请求创建工作站信任账户且令牌具有 `SE_MACHINE_ACCOUNT_NAME` 特权时，域控制器会检查配额。配额未超限时，服务器将调用者 SID 写入 `mS-DS-CreatorSID`，并将新对象默认安全描述符的 Owner 和 Group 设置为该域的 *Domain Admins* SID。因此，在这条 SAMR 特权路径中，创建者 SID 与对象所有者 SID 并不相同。配额检查只发生在缺少 `CreateChild` 权限的特权回退路径中；通过 `CreateChild` 委派权限创建对象时，不进入这条配额检查路径。

代码清单 11-38 查询域对象的配额值，以及计算机对象上的创建者 SID。输出中的 SID 来自 `mS-DS-CreatorSID`，不能将它解释为对象所有者。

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

*代码清单 11-38：查询用于强制执行计算机账户创建配额的 SID*

可以使用 `New-ADComputer` 命令创建计算机对象，并指定所需属性。例如，代码清单 11-39 创建了具有已知密码的计算机账户 *DEMOCOMP*。

```
PS> $pwd = ConvertTo-SecureString -String "Passw0rd1!!!" -AsPlainText -Force
PS> $name = "DEMOCOMP"
PS> $dnsname = "$name.$((Get-ADDomain).DNSRoot)"
PS> New-ADComputer -Name $name -SAMAccountName ($name + '$') -DNSHostName $dnsname
-ServicePrincipalNames "HOST/$name" -AccountPassword $pwd -Enabled $true
```

*代码清单 11-39：在域中创建新的计算机账户*

也可以通过 SAM 远程服务创建工作站信任账户，如代码清单 11-40 所示。

```
PS> $sam = Connect-SamServer -ServerName PRIMARYDC
PS> $domain = Get-SamDomain -Server $sam -User
PS> $user = New-SamUser -Domain $domain -Name 'DEMOCOMP$' -AccountType 
Workstation
PS> $pwd = ConvertTo-SecureString -String "Passw0rd1!!!" -AsPlainText -Force
PS> $user.SetPassword($pwd, $false)
```

*代码清单 11-40：通过 SAM 远程服务创建工作站信任账户*

`New-ADComputer` 和 SAM 远程服务展示的是不同的目录访问接口。SAMR 的配额检查和默认 Owner/Group 行为不能直接推广为所有 LDAP Add 操作的完整处理流程；域加入客户端使用的协议路径取决于具体操作接口。

计算机账户的创建权限与配额规则见 [MS-SAMR：SamrCreateUser2InDomain](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-samr/a98d7fbb-1735-4fbf-b41a-ef363c899002)、[MS-ADA2：mS-DS-CreatorSID](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/50194611-d0ba-45d4-ba52-108945342c44) 和 [Microsoft：Default limit to number of workstations a user can join to the domain](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/default-workstation-numbers-join-domain)。

##### 复用已有计算机对象加入域

如果目录中已经存在同名计算机对象，域加入操作不会再创建一个新对象，而是使用加入凭据对已有对象执行 LDAP Modify。加入者需要在该计算机对象上获得相应的修改权限，至少包括：

- 读取所有属性和列出对象内容。
- `Allowed to Authenticate` 控制访问权。
- `Change Password` 和 `Reset Password` 控制访问权。
- 对 `dNSHostName` 的验证写入权限。
- 对 `servicePrincipalName` 的验证写入权限。
- 对账户限制属性的写入权限，以便更新 `userAccountControl`。

如果域加入过程还需要重命名计算机账户，加入者还需要写入 `sAMAccountName`（用于 Pre-Windows 2000 兼容的账户名称）、`displayName` 和 `description` 的权限。预先创建对象的管理员需要在目标 OU/容器上具有 `CreateChild` 权限；执行域加入的另一个用户则需要上述已有对象修改权限。创建对象的权限不能代替对已有对象执行修改所需的权限。

自 2022 年 10 月 11 日起发布的 Windows 更新进一步加固了已有计算机账户的重用。即使加入者已经拥有对象上的修改权限，域加入客户端仍会检查账户创建者或所有者是否满足信任条件。允许重用的信任条件包括：执行域加入的用户就是该计算机账户的创建者（由 `mS-DS-CreatorSID` 匹配）；执行域加入的用户本身就是该对象的 Owner；对象 Owner 属于 Administrators 组；或者对象 Owner（或包含该 Owner 的组）被列入 `Domain controller: Allow computer account re-use during domain join` 策略的可信所有者列表。常见的受信任 Owner 包括 *Domain Admins*、*Enterprise Admins* 和内置 *Administrators*。使用可信所有者列表策略需要所有成员计算机和域控制器安装 2023 年 3 月 14 日或之后发布的更新。详细条件见 [Microsoft：Failure when you use an existing computer account to join a domain](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/failure-when-you-use-an-existing-computer-account-to-join-a-domain) 和 [Microsoft：Active Directory domain join permissions](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/active-directory-domain-join-permissions)。

这里必须区分两个身份字段：`mS-DS-CreatorSID` 记录通过相应创建路径写入的创建者 SID；安全描述符的 Owner 字段记录对象所有者。通过 `SeMachineAccountPrivilege` 的 SAMR 路径创建对象时，Owner 和 Group 默认可以是 *Domain Admins*，而 `mS-DS-CreatorSID` 仍记录实际创建者。因此，账户重用加固中的“创建者匹配”和“可信所有者”是两种不同的信任条件，不能仅凭 Owner SID 或 `mS-DS-CreatorSID` 中的一个字段推断全部结果。最终重用必须同时满足账户重用信任检查和已有计算机对象上的 ACL 权限要求。

离线域加入（`djoin /requestODJ`）属于不同流程：应用离线域加入数据时，不要求执行加入的计算机账户对目录中的计算机对象具有上述修改权限；这不改变生成离线加入数据时所需的预配置权限。

##### 用户委派权限

`SeEnableDelegationPrivilege`（`SE_ENABLE_DELEGATION_PRIVILEGE`）是用户权利，不是目录对象 DACL 中的访问控制项。在域控制器上，该用户权利的有效默认分配对象是 *Administrators* 组。它决定哪些用户可以将用户或计算机账户设置为受信任的委派主体；执行配置的主体还必须对目标账户的账户控制标志具有写入权限。仅具有该用户权利，并不会自动获得目标对象的 `WriteProperty` 权限，也不会绕过对象 DACL。

Kerberos 委派配置涉及不同的账户控制标志和属性。`TRUSTED_FOR_DELEGATION` 表示账户允许不受约束的 Kerberos 委派；`TRUSTED_TO_AUTH_FOR_DELEGATION` 是用于协议转换的独立标志。在 Active Directory PowerShell 中，该标志对应 `TrustedToAuthForDelegation` 属性；MS-SFU 的抽象数据模型将其称为 `TrustedToAuthenticationForDelegation`。它控制 KDC 是否在 S4U2Self 服务票据中设置 `FORWARDABLE`，不授予服务本机的 `SeTcbPrivilege`。`msDS-AllowedToDelegateTo` 保存经典约束委派所允许访问的后端服务 SPN。对于 `msDS-AllowedToDelegateTo` 的 LDAP Add 或 Modify，MS-ADTS 明确要求请求者具有 `SE_ENABLE_DELEGATION_PRIVILEGE`；普通的属性写入权限本身不足以满足这项检查。相关规则见 [MS-ADTS：Security Considerations for Add](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/af608d52-1427-4dbc-aa74-dd51b33ae46b)、[MS-ADTS：Security Considerations](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7afacb02-548b-4e74-bf96-04b0bf0c71b6) 和 [MS-ADTS：Security Privilege Flags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/0a1ecc7f-1e7b-4f2c-9fdd-232c3c029338)。

基于资源的约束委派（RBCD）使用另一种配置模型。目标账户上的 `msDS-AllowedToActOnBehalfOfOtherIdentity` 属性保存安全描述符，供访问检查判断某个请求者是否可以代表其他身份访问以该账户运行的服务。它不是 `msDS-AllowedToDelegateTo` 的别名，不能将经典约束委派的属性和权限检查直接套用到 RBCD。第14章将进一步讨论这些委派类型及其 Kerberos 处理过程。

##### 受保护对象

架构命名上下文（Schema NC）和配置命名上下文（Configuration NC）是林范围的目录分区，其内容会复制到林中的域控制器。对这些分区中对象执行某些操作时，Active Directory 会应用额外的安全约束。相关对象的安全描述符可以包含 `SECURITY_PRIVATE_OBJECT` 位（`0x01`），该位位于 `SECURITY_DESCRIPTOR` 结构的 Resource Manager Control 字段，也就是 `Sbz1` 字节中。它不是普通对象属性，也不是 DACL 中的一条拒绝 ACE。

是否触发这类保护应检查安全描述符的 RM Control 字段，而不能只检查对象属性或 DACL。

该标志对不同目录操作施加不同的附加条件：

| 操作 | 附加条件 |
| --- | --- |
| 对 Schema NC 或 Configuration NC 中带有该标志的对象执行 `Modify DN`（重命名或移动） | 请求者必须是该对象的所有者；操作本身仍须满足名称写入、目标父对象 `CreateChild` 以及源对象删除等常规权限要求。 |
| 修改这类对象的安全描述符 Owner 或 Group 字段 | 处理请求的域控制器必须属于林根域，或属于该对象当前 Owner 所在的域；请求者仍须满足安全描述符所有者/组字段的常规写入授权。 |

修改 Active Directory 安全描述符的各部分还有独立授权要求。写入 DACL 时，请求者必须在对象上获得显式 `RIGHT_WRITE_DAC`，或者作为对象所有者获得且未被阻止的隐式 Owner 权限。写入 Owner 或 Group 字段时，请求者必须获得 `RIGHT_WRITE_OWNER`、具有 `SE_TAKE_OWNERSHIP_PRIVILEGE`，或在该对象所属命名上下文的根对象上获得 `DS-Set-Owner` 控制访问权。即使满足其中一项，Owner SID 仍受限制：通常只能设置为请求者自己的 SID，或请求者所属的默认管理员组（DAG）SID；具有 `SE_RESTORE_PRIVILEGE` 时才可以指定其他 SID。写入 SACL 则要求 `SE_SECURITY_PRIVILEGE`。

这与第2卷介绍的所有者检查保持一致：对象所有者默认获得的是 `READ_CONTROL` 和 `WRITE_DAC`，并不会仅因 Owner SID 匹配而自动获得 `WRITE_OWNER`。`OWNER RIGHTS` ACE 可以限制所有者默认获得的这两项权限；AD DS 的 `BlockOwnerImplicitRights` 启发式还可以在规定的计算机对象和请求者条件下阻止隐式 Owner 权限。`SeTakeOwnershipPrivilege`、`SeRestorePrivilege` 和 `DS-Set-Owner` 分别参与不同的安全描述符修改检查，不能统称为“所有者可以修改安全描述符”。

代码清单 11-41 同时扫描 Schema NC 和 Configuration NC，查找 RM Control 字段中包含 `SECURITY_PRIVATE_OBJECT` 位的对象。

```
PS> $rootdse = Get-ADRootDSE
PS> $ncs = @(
    @{ Name = 'Schema'; DistinguishedName = $rootdse.schemaNamingContext },
    @{ Name = 'Configuration'; DistinguishedName = $rootdse.configurationNamingContext }
)
PS> foreach ($nc in $ncs) {
    Get-ADObject -SearchBase $nc.DistinguishedName -SearchScope Subtree -Filter * |
    ForEach-Object {
        $sd = Get-Win32SecurityDescriptor -Name $_.DistinguishedName -Type Ds
        if (($sd.RmControl -band 0x01) -ne 0) {
            [pscustomobject]@{
                NamingContext = $nc.Name
                DistinguishedName = $_.DistinguishedName
            }
        }
    }
}
```

*代码清单 11-41：查找受保护的架构和配置对象*

扫描结果由当前目录中保存的安全描述符决定。空结果表示这两个命名上下文中没有读取到该位；它不是协议规定的固定结果。发现匹配对象后，还需要结合对象所属的命名上下文、Owner SID 和正在执行的目录操作，判断适用的附加约束。相关规则见 [MS-ADTS：Processing Specifics](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e42f988c-72a0-4f8d-a705-7235eac175d9)、[MS-ADTS：Security Considerations](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7afacb02-548b-4e74-bf96-04b0bf0c71b6)、[MS-ADTS：Blocking Implicit Owner Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/fb7c101d-ec8b-4fbf-bca8-7d7c2d747d0c) 和 [MS-ADTS：Modify DN Security Considerations](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8b33677d-490f-4f6d-864f-d9677a8f3cff)。

### 声明与中央访问策略

在前面的章节中，我们讨论了用户和设备声明、令牌如何将它们存储为安全属性，以及访问检查如何使用它们。声明对于实现中央访问策略尤为重要，正如我们在第7章中所讨论的那样。

Active Directory 在目录中保存声明类型、资源属性以及中央访问策略和中央访问规则的定义。这些定义的存储位置并不意味着它们在目录查询时就自动生效：域控制器在适用的身份验证过程中，根据声明配置和账户属性等信息生成用户或设备声明，并将相关安全属性提供给后续授权过程；中央访问策略则由组策略部署到需要执行集中式访问控制的资源服务器，由资源服务器在访问检查时结合资源条件、用户或设备声明及资源 DACL 进行评估。

需要区分架构定义与配置实例：`msDS-ClaimType` 是在架构命名上下文中定义的对象类，而实际声明类型对象保存在配置命名上下文的 Claims Configuration 容器中，通常位于 `CN=Claim Types,CN=Claims Configuration,CN=Services` 下。`Get-ADClaimType` 查询的是这些配置分区中的声明类型实例，而不是直接枚举架构对象。代码清单 11-42 展示如何使用该命令查询声明类型。相关目录位置见 [Dynamic Access Control objects in Active Directory](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/dacx/dynamic-access-control-containers-in-active-directory)；类定义见 [MS-ADSC：msDS-ClaimType](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adsc/21975fac-3e8d-43e3-ad2d-ec17eea22487)。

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

`SourceAttribute` 指向声明值的来源属性定义。这里需要注意：架构中存在某个属性，并不意味着该属性会自动进入用户令牌。管理员必须在声明类型配置中定义声明 ID、值类型、来源属性以及适用的对象类，并在域控制器支持动态访问控制的条件下，由 KDC 在适用的 Kerberos 身份验证过程中将相应声明放入票据。用户声明来自用户对象的属性；设备声明来自计算机对象的属性。某些声明也可以由系统根据登录条件动态生成，例如与智能卡登录相关的声明。

`AppliesToClasses` 指定该声明类型适用于哪些架构类。在本例中，只有用户类，因此它用于生成用户声明；若适用类包含计算机对象类，则可用于生成设备声明。用户声明和设备声明会在适用的 Kerberos 身份验证过程中由 KDC 提供，并通过 Kerberos 复合身份验证（Compound Authentication）将用户身份与设备身份关联到资源访问上下文。设备声明并不是简单地把计算机账户的所有属性复制到用户令牌；它受声明配置、设备身份验证和 KDC 支持条件约束。

要让这套机制正常工作，域控制器需要启用支持动态访问控制的 KDC 策略配置，并保持林中域控制器的配置一致；资源服务器也必须运行支持动态访问控制的 Windows 版本并正确配置相关策略。仅在 AD 中创建声明类型对象，并不会自动使声明进入票据或使文件服务器开始执行声明式授权。Microsoft 将相关 KDC 设置列在“Support Dynamic Access Control and Kerberos armoring”策略中，见 [Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)。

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

管理员通过组策略将中央访问策略部署到选定的文件服务器或其他支持该机制的资源服务器，使这些系统能够执行相应的集中式访问检查。中央访问策略及其规则定义存储在 Active Directory 中，而策略的部署状态由目标计算机上的组策略处理过程决定。访问资源时，资源服务器会将适用的中央访问策略与资源 DACL 共同纳入授权判断；中央访问策略不是对 DACL 的替代品。

中央访问策略（Central Access Policy，CAP）由一个策略对象及其引用的一个或多个中央访问规则（Central Access Rule，CAR）组成。它们分别由 `msAuthz-CentralAccessPolicy` 和 `msAuthz-CentralAccessRule` 类定义，并存储在 Active Directory 的配置命名上下文中。策略对象维护策略标识和成员规则引用；规则对象则包含资源条件（Resource Condition）以及访问表达式（例如允许或拒绝哪些主体访问）。

CAP 不是在每次访问时由资源服务器临时查询 AD 中的全部规则。管理员通过组策略将 CAP 部署到文件服务器，服务器据此获得可用的策略定义；随后，管理员将相应 CAP 关联到需要保护的文件或文件夹。资源安全描述符中的 CAPID 用于引用应用于该资源的中央访问策略。也就是说，策略定义、策略部署和资源上的策略关联是三个不同环节，缺少其中任何一环，都不能仅凭目录中存在 CAP 对象就认为资源已经受到该策略保护。

每条中央访问规则还可能包含有效策略描述符（Effective Policy）和暂存策略描述符（Staging Policy）。有效策略描述符参与实际授权；暂存策略描述符只用于比较和审核，不会改变当前访问结果。如果资源指定的 CAPID 无法匹配本机已部署的策略，Windows 还具有 Recovery Central Access Policy 的处理机制。CAP 的访问检查阶段、有效与暂存规则以及恢复策略的差异，已在第 7 章“中央访问策略”一节详细说明；这里重点关注 AD 中策略和规则对象的存储及部署关系。

在代码清单 11-43 中，我们首先使用 `Get-ADCentralAccessPolicy` 查询名为 Secure Room Policy 的策略。从策略中可以看到其标识符以及成员规则的 DN 列表。随后读取每个 CAR，查看其资源条件和访问表达式。这里显示的是策略定义，不是某个文件当前的完整有效访问结果。

> 注意
>
> *`Get-ADCentralAccessPolicy`命令与我在第7章中演示的`Get-CentralAccessPolicy`命令不同。前者从Active Directory服务器读取所有策略，而后者仅显示配置为在本地系统上启用的策略。*

然后，我们使用 `Get-ADCentralAccessRule` 获取策略中的规则。本例只有一个规则。`ResourceCondition` 用于判断资源是否满足规则的适用条件；`CurrentAcl` 则包含规则的条件访问控制表达式，表达式可以引用用户声明、设备声明、资源属性以及组成员关系。资源属性通常通过分类规则或管理员手动分类写入文件的元数据，例如文件的敏感级别或所属项目。

访问检查时，资源服务器将普通 DACL 与适用的中央访问策略共同考虑。DACL 仍然是基础授权条件：如果 DACL 已拒绝访问，CAP 不能把它改成允许；如果 DACL 允许访问，CAP 还可以依据声明和资源属性施加额外限制。因此，CAP 是附加的集中式约束，不是替代 DACL 的第二套独立授权系统。若规则表达式不适用或条件不满足，具体结果还要按该规则的允许/拒绝语义和资源服务器的策略配置判断。有关动态访问控制的完整组成，参见 [Dynamic Access Control Overview](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/dynamic-access-control-overview)、[Scenario: Central Access Policy](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/scenario--central-access-policy) 和 [Dynamic Access Control Glossary](https://learn.microsoft.com/en-us/windows-server/identity/solution-guides/appendix-a--dynamic-access-control-glossary)。关于 Windows 如何把用户/设备声明、资源属性、DACL 与 CAPR 组合成最终访问掩码，请同时参阅第 2 卷第 7 章“访问检查过程”中的“中央访问策略检查”。

![动态访问控制中的声明与中央访问策略](./image/diagrams/ad-dynamic-access-control.svg)

*补充示意图：KDC 提供用户和设备声明，资源服务器读取资源属性，并结合资源 DACL 与已部署、已关联的中央访问策略执行授权检查。*

### 组策略

在独立系统上，本地策略结合了LSA策略配置中的信息与定义应用程序可执行操作的多种注册表设置。在域网络中，管理员可以使用*组策略*为整个网络配置策略。加入域的计算机会在启动、用户登录以及后台刷新时处理组策略。客户端计算机的默认后台刷新间隔通常为 90 分钟，并带有随机延迟；域控制器的默认后台刷新间隔通常为 5 分钟。刷新时，客户端会检查策略版本并获取需要更新的策略内容，而不是每次都无条件重新下载全部文件。随后，计算机将适用的域组策略与本地策略设置结合，形成当前生效的策略配置。

图11-6展示了域网络如何配置组策略。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure11-6.webp)

图11-6：组策略的配置

站点、域和组织单位（OU）对象都可以包含 `gpLink` 属性，用于记录链接到该位置的组策略对象。*组织单位*是域目录中的管理容器，管理员可以按照组织结构、地理位置或管理职责划分 OU，并将用户或计算机对象放入相应的 OU，以确定它们可能接收的组策略范围。

`gpLink` 并不是域名列表，而是一个包含一个或多个组策略容器（Group Policy Container，GPC）可分辨名称及链接选项的字符串。链接选项记录该链接是否启用、是否强制执行等状态。GPO 本身由两部分组成：存储在 Active Directory 域分区中的 GPC，以及存储在 SYSVOL 文件共享中的组策略模板（Group Policy Template，GPT）。GPC 保存版本、路径等目录侧信息；其 `gPCFileSysPath` 属性指向 GPT 所在的网络路径，GPT 才保存具体的策略文件和设置。

组策略的适用范围需要区分用户配置与计算机配置。计算机配置依据计算机所在的站点，以及计算机账户所在域和 OU 的 GPO 链接处理；用户配置通常依据用户登录时所处的站点，以及用户账户所在域和 OU 的链接处理。启用用户组策略环回处理（Loopback Processing）时，用户配置的范围和处理方式会受到计算机所在位置影响。图 11-6 以计算机配置为例：管理员创建 *Servers* OU，将 *CINNABAR* 计算机账户放入其中，并将相应 GPO 链接到该 OU。

客户端处理组策略时，默认按本地、站点、域、父 OU 到子 OU 的顺序处理，通常称为 LSDOU。后续处理的设置在发生冲突时通常覆盖先前设置，但不能简单概括为“最具体的策略永远优先”。同一站点、域或 OU 上可以链接多个 GPO，其链接顺序决定同一层级内的优先级；此外，强制（Enforced）链接可以阻止下级容器覆盖相冲突的设置，阻止继承（Block Inheritance）则会阻止继承非强制的上级链接。GPO 的安全筛选、WMI 筛选、用户与计算机配置部分是否启用，以及环回处理等设置，也会影响最终应用结果。因此，判断一台计算机实际接收哪些策略，必须检查完整的链接层次和筛选条件，而不能只看它所在 OU 的直接链接。有关 GPO 的处理顺序、链接优先级和继承例外，可参阅 [Group Policy processing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing) 与 [Group Policy scope](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope)。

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

在代码清单 11-44 中，我们检索默认域控制器策略 ❹，以检查其中对这两项用户权利的配置。域控制器通常还会继承域级别及站点级别的其他 GPO；这里检查的是指定策略文件中的设置，并不代表它是该域控制器实际处理的唯一 GPO。要确定最终生效的用户权利分配，还必须结合 LSDOU 顺序、链接顺序、强制链接、继承阻止及安全筛选等因素。然后，我们使用简单的字符串选择从该策略文件中提取所声明的 SID。在此示例中，我们找到默认配置：*Authenticated Users* 获得 `SeMachineAccountPrivilege`，而 *BUILTIN\Administrators* 获得 `SeEnableDelegationPrivilege` ❺。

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
        $group = Get-ADGroup $name -Properties MemberOf, GroupCategory
        if ($group.GroupCategory -ne "Security") {
            continue
        }
        if ($Set.Add($group.DistinguishedName)) {
            Add-Member $Set $group.MemberOf
        }
    }
}

❷ PS> function Get-UserGroupMembership($User) {
    $groups = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::OrdinalIgnoreCase
    )

  ❸ $domain_sid = $User.SID.AccountDomainSid.Value
    $primary_group_sid = "$domain_sid-$($User.primaryGroupID)"
    $primary_group = Get-ADGroup -Identity $primary_group_sid
    Add-Member $groups $primary_group.DistinguishedName
    Add-Member $groups $User.MemberOf

  ❹ $auth_users = Get-ADObject -Filter {
        ObjectClass -eq "foreignSecurityPrincipal" -and Name -eq "S-1-5-11"
    } -Properties memberOf
    Add-Member $groups $auth_users.MemberOf
  ❺ $groups | ForEach-Object {Get-DsObjectSid $_}
}

PS> function Get-AuthContext($username, $rm) {
  ❻ $user = Get-ADUser -Identity $username -Properties memberOf, primaryGroupID -ErrorAction SilentlyContinue
    if ($null -eq $user) {
        $user = Get-ADComputer -Identity $username -Properties memberOf, primaryGroupID
    }
    $sids = Get-UserGroupMembership $user

  ❼ $ctx = New-AuthZContext -ResourceManager $rm -Sid $user.SID.Value -Flags SkipTokenGroups
  ❽ Add-AuthZSid $ctx -KnownSid World
    Add-AuthZSid $ctx -KnownSid AuthenticatedUsers
    Add-AuthZSid $ctx -Sid $sids
    $ctx
}

❾ PS> $rm = New-AuthZResourceManager
❿ PS> $ctx = Get-AuthContext "alice" $rm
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

在目录中，用户和组对象具有一个 `memberOf` 属性，该属性列出对象直接所属的组的可分辨名称。我们可以利用此列表递归查询组对象的 `memberOf`，以展开嵌套组关系。这就是 `Add-Member` 函数正在执行的操作 ❶。函数还会检查 `GroupCategory`，只把安全组加入授权上下文；通讯组（Distribution Group）用于邮件分发，不应作为 DACL 访问检查中的授权组 SID。这里的递归查询只是根据当前查询到的链接关系收集组，并不自动等同于 Windows 为特定登录类型、资源域和信任路径计算出的完整访问令牌组集合。

接下来，函数从用户或计算机对象取得本例需要的组 SID ❷。这里有一个重要细节：主组不包含在 `memberOf` 中，而由 `primaryGroupID` 属性单独表示。该属性保存的是主组 RID，不是组 DN，也不是完整 SID。因此，代码先取账户 SID 中的域 SID，再将 `primaryGroupID` 拼接为主组 SID，通过该 SID 查询主组对象，并把主组 DN 加入递归收集过程 ❸。`memberOf` 与 `primaryGroupID` 必须同时考虑，否则默认的 Domain Users 等主组关系可能遗漏。Microsoft 对这一差异有明确说明：[memberOf](https://learn.microsoft.com/en-us/windows/win32/ad/security-properties) 与 [primaryGroupID](https://learn.microsoft.com/en-us/windows/win32/adschema/a-primarygroupid)。

然后，示例再考虑通过外部安全主体（Foreign Security Principal，FSP）表达的适用成员关系。FSP 是资源域中对外部安全主体 SID 的目录引用，不是被复制到本域的新账户或新组。示例还纳入 Authenticated Users 所代表的认证主体成员关系 ❹；它不是普通用户对象的 `memberOf` 属性值。最后将收集到的组 DN 转为 SID，加入本例授权上下文 ❺。

**这一段代码仍然是教学用的近似组关系收集器，不是完整的 Windows Token 生成器。** `memberOf` 是反向链接，其结果会受到查询域控制器和目录分区的影响；它不包含主组，也不能单独完整表达跨域域本地组、通用组及信任边界下的所有成员关系。尤其是资源域的域本地组、跨域嵌套和信任处理，不能只从账户所在域的 `memberOf` 反向链接推导。需要取得目录计算的传递组 SID 时，可研究 `tokenGroups` 或 `tokenGroupsGlobalAndUniversal`；后者也是 AuthZ 从 SID 初始化上下文时会使用的组信息来源之一。实际登录令牌还可能包含登录类型相关 SID、资源域本地组、SID History、受限或拒绝仅组、特权和声明等信息。不要把本示例输出直接当作某个用户真实登录令牌的完整组列表。

接下来，我们构建授权上下文本身。首先查询用户对象 ❻；如果未找到，则尝试查询计算机对象，并取得该账户的 SID 与组关系。随后，创建 AuthZ 资源管理器 ❼。资源管理器负责管理 AuthZ 访问检查所需的资源，并可用于在上下文之间缓存访问检查结果。

使用 `New-AuthZContext` 命令创建授权上下文时，指定 `SkipTokenGroups`，避免自动从本机环境取得组列表；本例随后手动加入前面收集的组 SID。这里将 AuthZ 资源管理器作为参数传入函数，而不是在函数内部创建后立即释放。**资源管理器必须保持有效，直到使用它创建的授权上下文完成访问检查；释放顺序应是先释放上下文，再释放资源管理器。**

然后，我们使用 `Add-AuthZSid` 命令将组 SID 添加到上下文中 ❽，并确保包含 *World* 和 *Authenticated Users* 这两个适用的众所周知 SID。最后创建资源管理器并构造用户 *alice* 的上下文 ❾❿，查看示例收集到的组 SID。

AuthZ API 也提供从 SID 初始化上下文的机制。`AuthzInitializeContextFromSid` 会尝试通过 S4U 登录取得组信息；在不支持该路径时，它会查询 AD 中的 `tokenGroupsGlobalAndUniversal` 属性。该属性包含适用的全局组和通用组 SID，但不等同于某次登录生成的完整访问令牌；调用者还必须拥有读取该属性的权限，否则初始化可能因 `ACCESS_DENIED` 失败。Microsoft 建议在条件允许时优先使用基于现有登录令牌的 `AuthzInitializeContextFromToken`，因为它创建的上下文更完整、准确。参见 [AuthzInitializeContextFromSid](https://learn.microsoft.com/en-us/windows/win32/api/authz/nf-authz-authzinitializecontextfromsid)。本例选择手动构造上下文，是为了展示组 SID 如何参与访问检查，而不是声称它比 Windows 自身的组计算更完整。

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

这是一种替代本地构造组列表的方法，但它并不意味着可以无条件使用。要使用远程访问检查协议，需要通过 `New-AuthZResourceManager` 命令的 `Server` 参数指定域控制器的 DNS 名称，并且调用者必须具有使用该远程服务的权限。然后，使用用户 SID 创建 AuthZ 上下文；服务根据域控制器上的身份和组信息构造上下文。我们可以检查返回的用户和组，以确认服务提供的授权上下文。

这段代码是独立的替代示例。若在同一个 PowerShell 会话中先运行代码清单 11-45，再运行此远程示例，应先释放先前的 `$ctx` 和 `$rm`，或改用不同变量名；不要覆盖仍被上下文引用的资源管理器。远程访问检查上下文同样需要在完成后释放。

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
    Get-AuthZGrantedAccess -Context $ctx -ObjectType $ObjTree `
        -SecurityDescriptor $Obj.SecurityDescriptor -Principal $Obj.Principal `
        -Access $Access | Where-Object IsSuccess
}

PS> function Get-PropertyObjTree($Obj) {
    $obj_tree = New-ObjectTypeTree $obj.SchemaClass
  ❷ foreach($prop_set in $Obj.PropertySets) {
        Add-ObjectTypeTree $obj_tree $prop_set
    }

  ❸ $fake_set = Add-ObjectTypeTree $obj_tree -PassThru `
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

      ❻ $obj_tree = New-ObjectTypeTree `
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

我们首先定义几个辅助函数。第一个是 `Test-Access`，它基于授权上下文、安全描述符、对象类型树和所需访问掩码 ❶ 来运行 AuthZ 访问检查。访问检查会为每个被检查的对象类型返回一个结果列表。我们只对成功授予某些访问权限的结果感兴趣。这里得到的是给定授权上下文与安全描述符下的访问检查结果；它不是对真实登录令牌的自动重建，也不是目录服务器对 LDAP 操作的完整执行模拟。

下一个辅助函数是 `Get-PropertyObjTree`，它构建用于检查属性集和属性的对象类型树。树的根是对象的架构类标识符。从那里，我们首先填充所有可用的属性集 ❷。然后，我们将所有尚未包含在属性集中的剩余属性添加到一个单独的虚拟集中 ❸。

现在我们可以继续讨论多个访问检查函数。首先，我们根据对象的可分辨名称获取其信息❹。然后，我们请求对象类对应的 `MaximumAllowed`，以取得该授权上下文针对该对象类和当前安全描述符所能获得的最大访问掩码。这可以帮助识别对象级权限，例如删除对象或修改 DACL 的能力，但它只回答这次访问检查所询问的对象类型，并不等于对对象所有属性、所有子对象类和所有扩展权利的完整枚举。

接下来，我们为属性集和属性构建树❺，并使用Test-Access函数运行访问检查。我们只对授予WriteProp访问权限的结果感兴趣（大多数对象允许任何用户读取其属性，因此这些信息不太有趣）。我们将访问检查结果分为可写的属性集和可写的单个属性。

现在，我们通过从模式类标识符构建对象类型树来关注子类❻。即使目录服务器一次只检查一个类，我们也会一次性执行所有检查。我们运行两个访问检查，一个用于CreateChild访问，一个用于DeleteChild访问。

需要注意的一点是，我们使用虚拟标识符作为根对象类型。如果我们改用对象的模式类标识符，授予该类的访问权限将传播到所有子对象，可能导致错误的结果。使用一个不是真实模式类的标识符应该能避免这种情况。

我们对控制访问权限❼和写验证访问权限❽运行类似的访问检查，分别请求ControlAccess和Self。最后，我们将所有结果打包到一个自定义对象中返回给调用者❾。

代码清单 11-49演示了如何为Active Directory对象调用Get-AccessCheckResult函数。




```
PS> $dn = "CN=GRAPHITE,CN=Computers,DC=mineral,DC=local"
PS> $ctx = Get-AuthContext 'alice' $rm ❶
PS> Get-AccessCheckResult $ctx $dn ❷
Name              : CN=GRAPHITE,CN=Computers,DC=mineral,DC=local
Access            : List, ReadProp, ListObject, ControlAccess, ReadControl
WriteAttributes   : {displayName, sAMAccountName, description, accountExpires...}
WritePropertySets : {User-Account-Restrictions, User-Logon}
CreateChild       :
DeleteChild       :
Control           : {Allowed-To-Authenticate, Receive-As, Send-As,...}
WriteValidated    : Validated-SPN

PS> $ctx = Get-AuthContext $dn $rm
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

接下来，我们运行访问检查并将结果显示到控制台❷。`Access` 属性中出现 `ControlAccess`，表示在对象类这一层级，当前安全描述符向 *alice* 授予了未限定具体扩展权利 GUID 的控制访问权限。因此，在后续针对该对象的扩展权利检查中，这条宽泛 ACE 可能覆盖多个控制访问权；但这只是 DACL 访问检查的结果，不代表每一种目录操作都必然成功。目录服务仍会执行对应操作的额外验证和限制。例如，用户对象上的“用户无法更改密码”配置会通过专门的拒绝 ACE 阻止相应的密码更改权，即使其他宽泛 ACE 看起来授予了 `ControlAccess`。

我们可以看到该用户拥有一些可写的属性和属性集，但不能创建或删除任何子对象。此外，我们还看到了授予的控制和写验证访问权限列表。控制访问权限基于顶级授予的访问权限授予，但Validated-SPN访问权限必须被明确授予。

接下来，我们释放上一个上下文，再使用计算机账户重复检查❸。资源管理器 `$rm` 继续复用，但上下文 `$ctx` 不再复用；在覆盖变量前必须先释放旧上下文：

```
$ctx.Dispose()
$ctx = Get-AuthContext $dn $rm
```

如果你将输出与*alice*的输出进行比较，会发现几个差异。首先，用户可以写入的属性和属性集发生了变化。更重要的是，计算机账户在该对象上获得了针对输出所列若干子对象类的创建和删除权限；这不代表它可以创建或删除任意类型的子对象。计算机账户还拥有较少的控制访问权限，但获得了更多写入验证权限。

你可以使用 `Get-ADObject` 枚举当前命名上下文中可见的对象，再将每个可分辨名称传递给 `Get-AccessCheckResult`，以汇总当前授权上下文下由对象安全描述符授予的部分写入能力。扫描范围仍受 LDAP 搜索可见性、搜索基点和搜索范围限制；结果也不是服务器对每项目录操作的最终裁决。

特别注意：该脚本枚举的是 DACL 访问检查可表达的权限类别。它不会完整模拟 AD DS 对每种 LDAP 修改操作执行的架构验证、属性值约束、密码策略、Validated Write 语义、对象保护规则、调用者特权以及跨域信任处理。`ControlAccess` 或 `WriteValidated` 列表表示对应访问权在当前对象安全描述符和授权上下文下通过了访问检查，并不意味着任何应用程序都能不受其他条件限制地完成该操作。类似地，`ListObject` 即使出现在访问检查结果中，也要考虑 AD DS 是否启用了该检查机制。应把输出理解为**权限审计线索**，而不是“这个用户一定可以成功执行这些操作”的结论。

完成所有访问检查后，应先释放本例创建的 AuthZ 上下文，再释放资源管理器，例如：

```
$ctx.Dispose()
$rm.Dispose()
```

如果创建了多个上下文，应逐一释放所有上下文后，再释放它们共用的资源管理器。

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

表格输出概括了当前身份对各个可见对象的部分访问检查结果：`Modifiable` 表示工具判断该对象是否具有可识别的修改能力，`Controllable` 表示是否检测到相应的控制访问权。它们是工具归纳后的审计指标，不等于对每种 LDAP 操作的实际执行测试；对象可见性、属性级权限、特殊操作规则和目录服务附加约束仍需分别核对。

### 总结

我们以高层视角开启了这漫长的一章，概述了存储在 Active Directory 中的信息，例如域中的用户和组，并通过 PowerShell 使用远程服务器管理工具检查了目录的配置。

随后，我们深入探讨了 Active Directory 服务器，从定义目录结构的架构开始。Active Directory 以分层目录对象保存信息，对象通过属性保存命名值。架构中的对象类定义目录对象的类型及其允许包含的属性，属性架构则定义属性的名称、语法和其他约束；目录中的用户、组和计算机对象是这些架构定义的实例，而不是各自独立的架构对象。

接下来，我们讨论了 Active Directory 服务器如何通过强制性的安全描述符属性来保护对象。我们查看了查询现有对象安全描述符的示例，以及如何为新对象创建安全描述符。我们还了解了如何将安全描述符分配给现有对象。

一旦我们理解了对象的安全描述符如何配置，我们便探索了目录服务器如何确定用户对对象及其属性的访问权限。此访问检查过程使用架构表示中的唯一标识符来构建对象类型树。这些树使访问检查变得精细，能够仅授予用户对特定属性的访问权限，而无需数千个硬编码检查。

还需要将 LDAP 搜索与授权判断区分开来：搜索基点和搜索范围决定查询从哪里开始、覆盖哪些目录对象；过滤器决定候选对象是否匹配；请求属性决定客户端希望读取哪些值。对象可见性、属性读取、属性写入、子对象创建与删除，以及控制访问和验证写入，分别对应不同的访问权与目录服务检查。一次 LDAP 搜索返回结果，并不代表调用者拥有修改这些对象或执行其他目录操作的权限。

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

LsaLogonUser 是 LSA 提供的登录入口，不是具体的密码验证算法，也不直接实现 Kerberos、NTLM 等协议。调用者指定身份验证包及其所需的认证数据；LSA 将请求分派给相应身份验证包，由身份验证包按照自身协议检查凭据、执行账户验证，并在成功时建立登录会话、返回验证信息。LSA 再结合本机策略及验证信息构造访问令牌，并将令牌句柄等结果返回给调用者。不能把“调用 LsaLogonUser”“身份验证包验证凭据”和“LSA 构造令牌”写成同一个组件完成的单一步骤。

LsaLogonUser 接收的数据格式由身份验证包决定，并非只支持用户名和密码。Windows 还支持智能卡、PIN 和生物特征等登录方式。凭据提供程序负责用户交互和认证数据准备；例如 PIN 或生物特征可以用于解锁受保护的密钥，并不意味着系统必须将 PIN 或生物特征转换为用户的域密码。

#### 安全注意序列

Windows NT 最初引入了一项称为安全注意序列（Secure Attention Sequence，SAS）的安全功能。用户可以通过按下 Ctrl-Alt-Delete 触发 SAS。该组合键由操作系统处理，普通应用程序无法拦截或阻止。

当用户按下 Ctrl-Alt-Delete 时，系统会通知 Winlogon。Winlogon 随后切换桌面，显示身份验证提示或可用选项。由于应用程序无法阻止 SAS，Windows 可以确保用户始终能够在受系统控制的界面中输入凭据。

在现代 Windows 中，LogonUI 通常会在登录界面需要显示时由系统启动，用户不必先按 Ctrl-Alt-Delete 才能看到登录界面。Ctrl-Alt-Delete 仍然是由 Winlogon 注册和识别的标准 SAS：按下后，Winlogon 切换到受保护的 Winlogon 桌面，并显示登录界面或安全选项。是否要求用户在登录前必须按下该组合键，是另一项可配置的交互式登录安全策略；不能将“LogonUI 自动显示”理解为 Windows 已经取消 SAS。Windows Vista 起，旧式 GINA 扩展机制被凭据提供程序（Credential Provider）架构取代，但 Winlogon 与 SAS 的安全边界仍然存在。参见 [Initializing Winlogon](https://learn.microsoft.com/en-us/windows/win32/secauthn/initializing-winlogon)、[Responsibilities of Winlogon](https://learn.microsoft.com/en-us/windows/win32/secauthn/responsibilities-of-winlogon) 和 [Credential Providers](https://learn.microsoft.com/en-us/windows/win32/secauthn/credential-providers-in-windows)。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/pg399.webp)

### LsaLogonUser API

前面介绍了 Windows 创建用户桌面的基本过程。现在进一步分析 `LsaLogonUser` API，了解它如何为 Winlogon 以及本地系统中的其他应用程序提供交互式身份验证服务。

这个 API 看起来比较复杂。调用者除了指定登录类型，还必须提供 LSA 连接句柄、登录来源名称、身份验证包标识符，以及由该身份验证包定义的认证数据缓冲区和长度。身份验证包标识符通常通过 `LsaLookupAuthenticationPackage` 查询；认证数据并不固定为用户名和密码，例如 MSV1_0 与 Kerberos 使用不同的输入结构。调用者还可以提供可选的 `LocalGroups` 和 `TOKEN_SOURCE`。`LocalGroups` 用于向新令牌额外加入组 SID，不是读取用户原有组成员关系的参数；只要该参数非空，调用者就必须具有 `SeTcbPrivilege`。`TOKEN_SOURCE` 则记录发起登录请求的来源模块及其上下文信息，随后可通过 `GetTokenInformation(TokenSource)` 从令牌中查询；它不是身份验证包名称，也不决定用户身份。

API 还会返回多个彼此独立的结果：身份验证包定义的 `ProfileBuffer` 及其长度、唯一标识登录会话的 `LogonId`、新建的用户令牌句柄、主令牌对应的进程配额，以及用于解释账户限制失败原因的 `SubStatus`。例如，外层返回 `STATUS_ACCOUNT_RESTRICTION` 时，`SubStatus` 可能进一步指出登录时间受限、工作站限制、密码过期或账户已禁用。不能把 `NTSTATUS` 与 `SubStatus` 当成同一个错误码：前者说明 API 调用是否成功，后者在特定账户限制失败时提供更具体的原因。返回的 `ProfileBuffer` 内容由身份验证包决定，并通过 LSA 返回给调用者；调用者使用完毕后必须调用 `LsaFreeReturnBuffer` 释放；令牌句柄则使用 `CloseHandle` 关闭。参见 [Microsoft：LsaLogonUser](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsalogonuser)。

![LsaLogonUser：身份验证包与 LSA 的职责边界](./image/diagrams/lsalogonuser-boundary.svg)

*补充示意图：身份验证包负责按自身协议验证凭据、建立登录会话并返回令牌所需信息；LSA 负责分派请求、结合本机策略构造访问令牌并返回调用结果。*

API 使用*登录类型（Logon Type）*区分不同的身份验证场景。表 12-1 列出了应用程序最常使用的登录类型。

| 登录类型 | 描述 |
| --- | --- |
| 交互式（Interactive，2） | 用户以交互方式登录，例如本地控制台登录。 |
| 网络（Network，3） | 用户通过网络向目标计算机进行身份验证，例如访问 SMB 或其他网络服务。 |
| 批处理（Batch，4） | 用于计划任务等非交互式批处理登录。 |
| 服务（Service，5） | 用于以服务账户身份启动服务进程。 |
| 解锁（Unlock，7） | 验证用户凭据，以解除已锁定的工作站。 |
| 网络明文（NetworkCleartext，8） | 本机身份验证包接收未经哈希处理的密码，并可将其保留供后续网络认证使用。这个类型名称不表示密码在网络上传输时未受保护。 |
| 新凭据（NewCredentials，9） | 复制调用者当前的本地身份上下文，为出站网络连接指定另一组凭据；本机访问检查不会因此改用另一个用户的身份。 |
| 远程交互式（RemoteInteractive，10） | 通过终端服务或远程桌面建立远程交互式会话。 |
| 缓存交互式（CachedInteractive，11） | 使用本机缓存的域登录信息进行交互式登录，不需要当次联系域控制器。 |
| 缓存解锁（CachedUnlock，13） | 使用缓存登录信息完成工作站解锁。 |

上述数值来自 `SECURITY_LOGON_TYPE` 枚举。枚举还定义了 `UndefinedLogonType`（0）、`Proxy`（6）和 `CachedRemoteInteractive`（12）：`UndefinedLogonType` 常用于没有通过常规用户登录建立的系统会话；`Proxy` 在当前文档中标记为不支持；`CachedRemoteInteractive` 与 `RemoteInteractive` 语义相同，但用于内部审计。`CachedUnlock` 是缓存凭据参与的解锁类型，不应与每次解锁都创建新用户登录会话混为一谈。阅读[事件 4624 的登录类型](https://learn.microsoft.com/windows/security/threat-protection/auditing/event-4624)时，也要分清枚举值、实际登录流程和审计事件对登录类型的呈现；这些编号不代表每一种类型都适合由普通应用直接传给 `LsaLogonUser`。参见 [Microsoft：SECURITY_LOGON_TYPE](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ne-ntsecapi-security_logon_type)。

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

本例列出了 Negotiate❶ 和与 NTLM 相关的安全包❷。MSV1_0（Microsoft Authentication Package V1.0）是 Windows 的身份验证包名称，负责处理本地账户密码登录，也支持通过 Netlogon 向域控制器执行传递身份验证；NTLM 则是相关的网络质询—响应协议。对域密码登录而言，MSV1_0 并不会因为账户属于域就自动变成 Kerberos：它可以把请求转交给域控制器上的 MSV1_0 实例验证。应区分软件组件名称、API 接口和实际在线路上使用的协议。

Negotiate 则是面向 SSPI 的安全支持提供程序（SSP）。当应用使用 SSPI 请求 Negotiate 时，它根据目标名称信息和系统策略在 Kerberos 与 NTLM 之间选择：通常优先 Kerberos；如果无法使用 Kerberos，或调用者没有提供足够的目标身份信息，则使用 NTLM。选择依据不是简单的“本地账户用 NTLM、域账户用 Kerberos”。这也与 `LsaLogonUser` 的调用契约不同：该 API 接收明确的身份验证包标识符及与该包匹配的认证数据，不能把它概括为每次登录都由 Negotiate 自动选择协议。参见 [Microsoft：Negotiate SSP](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-negotiate) 和 [MSV1_0 Authentication Package](https://learn.microsoft.com/en-us/windows/win32/secauthn/msv1-0-authentication-package)。

不同身份验证包支持的认证数据类型及登录方式并不相同。NTLM 的质询—响应证明依赖适用的密码派生凭据；Kerberos 的初始认证除密码方式外，还可以使用 PKINIT 等公钥机制。在网络认证中，应用也可使用既有安全上下文或系统管理的凭据，而不必每次重新收集用户密码。

#### 本地身份验证

下面详细分析 `LsaLogonUser` 如何验证用户身份。图 12-2 展示了针对本地 SAM 数据库中用户的身份验证过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure12-2.webp)

图 12-2：使用 LsaLogonUser 的本地身份验证过程

由于 `LsaLogonUser` API 的参数较多，应用程序有时会改用 Win32 `LogonUserW`。后者接收用户名、域名或账户数据库名称、密码、登录类型和登录提供程序，并尝试在调用它的本地计算机上建立登录上下文。域名参数指定账户数据库，不表示 `LogonUserW` 会把用户登录到远程计算机；若要使用本地 SAM 验证，域名可指定为 `.`。密码参数以明文形式提供给 API，不代表密码必然以明文在网络上传输。两种 API 的选择机制不同：`LsaLogonUser` 要求调用者传入已经查询到的身份验证包标识符和该包专用的认证数据；`LogonUserW` 则由 `dwLogonProvider` 指定登录提供程序。

`LogonUserW` 根据登录提供程序和账户类型进入相应的系统登录路径，再由 LSA 将认证请求交给身份验证包❶。本例使用由 MSV1_0.DLL 实现的 MSV1_0 身份验证包。这是本地账户登录流程，不需要因此假设一定发生了 NTLM 网络质询—响应交换。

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

本节所示的传统用户名/密码 Winlogon 域交互式登录路径中，Winlogon 将认证数据交给 LSA 的 `LsaLogonUser`，并指定 MSV1_0 身份验证包及其 `MSV1_0_INTERACTIVE_LOGON` 输入结构❶。智能卡、Windows Hello 等其他登录凭据可以进入不同的身份验证路径，不能据此推断所有交互式登录都使用 MSV1_0。`LsaLogonUser` 本身不会自动挑选 Negotiate；调用者必须明确指定身份验证包标识符。

这里讨论的是 MSV1_0 的域传递身份验证路径：本机 MSV1_0 通过 Netlogon 安全通道联系域控制器上的 MSV1_0，由域控制器验证域账户。它不是 NTLM 网络登录时在客户端与目标服务器之间执行的质询—响应流程。若应用程序改用 Win32 `LogonUserW`，则由 `dwLogonProvider` 决定提供程序：`LOGON32_PROVIDER_DEFAULT` 通常使用 Negotiate；`LOGON32_PROVIDER_WINNT50` 使用 Negotiate；`LOGON32_PROVIDER_WINNT40` 使用 NTLM。`DEFAULT` 在域名为 NULL 且用户名不是 UPN 格式时会回退到 NTLM。这里的登录提供程序选择与 `LsaLogonUser` 的 `AuthenticationPackage` 参数不是同一概念。

![LogonUserW 与 LsaLogonUser 的选择边界](./image/diagrams/logonuser-provider-vs-package.svg)

*补充示意图：`LsaLogonUser` 要求调用者明确指定身份验证包；`LogonUserW` 则接收登录提供程序，由系统按提供程序和账户信息选择相应认证路径。*

Kerberos 交互式登录则可以直接指定 Kerberos 身份验证包，并提供 `KERB_INTERACTIVE_LOGON` 等对应输入结构。它与 MSV1_0 通过 Netlogon 执行的域传递身份验证是不同的路径。Kerberos 的完整交互过程将在第 14 章介绍。

Windows 还支持云身份验证，例如 Microsoft 账户和 Microsoft Entra ID（原 Azure Active Directory）账户。Windows 在相应的云账户登录流程中使用 *CloudAP*（Cloud Authentication Provider）处理云身份验证，并可与 Microsoft Entra ID 交互以取得 Primary Refresh Token（PRT）。CloudAP 是独立的云身份验证组件，不是 Negotiate 在 Kerberos 与 NTLM 之间选择时的第三个候选协议；登录界面、凭据提供程序和 LSA 会根据账户类型及登录配置进入相应的 CloudAP 流程。参见 [Microsoft：Understanding the Primary Refresh Token](https://learn.microsoft.com/en-us/entra/identity/devices/concept-primary-refresh-token) 和 [Microsoft：Windows Hello for Business authentication](https://learn.microsoft.com/en-us/windows/security/identity-protection/hello-for-business/how-it-works-authentication)。

本例使用 MSV1_0 处理域交互式登录。成员计算机不能将本机 SAM 作为域账户的权威身份来源，因此需要定位相应域控制器，并通过 Netlogon 安全通道提交适用的交互式登录验证信息。MS-NRPC 定义了不同登录信息结构及相应保护规则。这里讨论的是域交互式登录，不应与第 13 章中向成员服务器传递 NTLM 网络质询—响应数据的场景混为一谈。

虽然 Kerberos 是现代域环境中常见的网络身份验证协议，但 Netlogon 并未从系统中移除；它仍承担成员计算机与域控制器之间的安全通道及 MSV1_0 传递身份验证等职责。协议长期兼容并不代表其实现没有安全风险。例如，CVE-2020-1472（又称 *Zerologon*）就是 Netlogon 安全通道认证机制中的严重漏洞。关于 MSV1_0 如何通过 Netlogon 将域身份验证请求传递给域控制器，可参阅 [MSV1_0 Authentication Package](https://learn.microsoft.com/en-us/windows/win32/secauthn/msv1-0-authentication-package) 和 [Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication)。

域控制器会在域用户数据库中验证用户凭据❷。域账户的权威目录数据存储在 Active Directory Domain Services（AD DS）中；在 MSV1_0 的传递身份验证路径中，成员计算机通过 Netlogon 与域控制器上的认证组件交互，域控制器端的 SAM 接口访问由 AD DS 承载的域账户数据，而不是成员计算机自己的本地 SAM。用户账户还必须处于启用状态，并满足适用的账户限制，身份验证才能成功。如果凭据匹配，域控制器会返回相应的验证信息，供成员计算机上的 LSA 继续完成登录会话和令牌创建。

用户凭据验证成功后，客户端系统还会检查本地策略❸，以确定是否允许该用户使用所请求的登录类型，以及是否满足时间等其他限制。如果所有检查都通过，LSA 就会创建令牌并将其返回给应用程序❹。

#### 缓存域凭据

当加入域的 Windows 计算机与企业网络断开连接，或者域控制器暂时不可用时，用户如何登录计算机？如果每次身份验证都必须通过网络联系域控制器，那么用户可能连登录系统并修改网络配置的机会都没有。虽然可以为每个用户额外创建一个本地账户，但这并不是理想的解决方案。

为支持离线登录，Windows 可以根据本机安全策略保存此前成功域交互式登录的缓存验证信息。域控制器不可达且满足缓存登录条件时，本机 MSV1_0 可以使用 LSA 中保存的缓存登录数据验证用户，而不必联系域控制器。缓存是否启用、保存哪些用户的信息以及保留数量取决于配置和实现；并非每次任意形式的域网络身份验证都会更新这一缓存。

缓存域登录不是一次在线 KDC 认证，也不会因为本地缓存验证成功就签发新的 TGT。缓存数据是用于验证离线登录的本机验证材料，不能将其当作用户的明文密码、Kerberos TGT 或可直接用于远程网络认证的凭据。用户进入桌面后，如果要访问要求域身份验证的远程资源，仍需要适用的在线认证机制；域控制器恢复可达后，系统才可以按相应路径执行新的网络身份验证。缓存登录的数量由本机安全策略控制，对应 `HKLM\Software\Microsoft\Windows NT\CurrentVersion\Winlogon\CachedLogonsCount`。Microsoft 文档列出的有效范围为 0–50；大多数 Windows 版本默认缓存最近 10 次成功登录（Windows Server 2008 是例外）。将其设为 0 会关闭缓存登录。域控制器不可用时，缓存登录的用户不能访问要求域控制器验证身份的网络资源，但仍可访问不要求域验证的资源。参见 Microsoft 的 [Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information)。

上一章提到，这些缓存凭据保存在 SECURITY 注册表配置单元中。本书不再深入讨论其内部存储方式，因为该实现可能会随着 Windows 版本变化。

#### 登录会话与控制台会话

`LsaLogonUser` 请求本地安全机构执行登录操作。身份验证成功后，相关身份验证包和 LSA 建立登录会话（Logon Session），并构造与该会话相关的安全上下文及访问令牌。本节讨论这一过程所涉及的会话信息，而不是某一种认证协议的所有实现细节。

第 4 章介绍过访问令牌的 Authentication ID。它是一个局部唯一标识符（Locally Unique Identifier，LUID），用于标识令牌所代表的登录会话。Token ID 则标识具体的令牌对象；因此，同一登录会话可以被多个不同 Token ID 的令牌引用。复制令牌、创建主令牌或模拟令牌时，不能仅凭 Token ID 的变化就断定发生了新的身份验证。反过来，若 Authentication ID 不同，则表示令牌引用的是不同的登录会话。Windows Session ID 又是另一项信息，用于标识终端服务/交互会话，不能与 Authentication ID 混为一谈。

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

本例中同一个用户对应两个登录会话，与示例所展示的 UAC 登录及令牌拆分行为有关。第 4 章已介绍过 UAC；后面的令牌创建部分将结合此处输出进一步解释相关登录会话与令牌之间的关系。

输出中的 `LogonId` 是标识 LSA 登录会话的 LUID；`SessionId` 则是与该登录会话记录关联的 Terminal Services 会话编号。它们描述不同层次：一个 Windows 交互会话可以包含用户、DWM、UMFD 等多个 LSA 登录会话。`Session` 字段为 0 是有效值，常见于服务和非交互式系统上下文，并不表示没有登录会话。访问令牌也有独立的 `TokenSessionId` 信息；通常它与创建该令牌时的终端会话一致，但具有 `SeTcbPrivilege` 且满足系统检查的调用者可以通过 `SetTokenInformation(TokenSessionId)` 修改令牌的会话编号。因此，不能把 `AuthenticationId` 与 `SessionId` 当成同一个标识，也不能认为它们之间存在不可改变的一一映射。参见 [Microsoft：SECURITY_LOGON_SESSION_DATA](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ns-ntsecapi-security_logon_session_data) 和 [TOKEN_INFORMATION_CLASS](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ne-winnt-token_information_class)。

![Logon ID、Token ID 与 Session ID](./image/diagrams/logon-id-session-id.svg)

*补充示意图：示意同一交互会话中多个登录安全上下文，以及多个令牌可引用同一登录会话。编号仅用于区分关系。*

`Get-NtLogonSession` 显示的是 LSA 登录会话记录中的 `Session` 字段；`Get-NtConsoleSession` 则查询 Windows Terminal Services 会话本身。前者回答“这个登录上下文关联哪个 Windows 会话”，后者回答“系统有哪些控制台或远程交互会话，以及它们当前处于什么状态”。代码清单 12-3 使用 `Get-NtConsoleSession` 查看 Windows 会话信息。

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

可以看到，控制台会话 0 包含服务登录会话，例如 Local System、Network Service 和 Local Service。Local System 登录会话也用于在控制台会话 2 中运行的 LogonUI 进程。右下方的控制台会话 1 则包含同一用户的两个登录会话：一个对应 UAC 管理员完整令牌，另一个对应经过筛选的令牌。两个登录会话各有自己的 LUID；这不意味着创建了两个 Windows Terminal Services 会话。

##### 登录会话的引用生命周期

登录会话不是简单地与某个进程或桌面窗口同生共死。身份验证成功后，身份验证包建立登录会话，并向 LSA 返回创建访问令牌所需的信息；令牌中的 `AuthenticationId` 保存该登录会话的 LUID。创建令牌时，登录会话的引用计数增加；复制令牌、为进程创建主令牌、生成模拟令牌等操作也会增加相应引用。令牌及其副本不再使用并被释放后，引用计数才会递减；当计数归零时，LSA 才删除该登录会话。

因此，关闭某个进程或关闭一个令牌句柄，并不必然意味着登录会话立即消失：只要另一个进程、线程或令牌副本仍然引用该登录上下文，登录会话就可能继续存在。反过来，身份验证失败时，身份验证包不应留下一个未清理的登录会话；若它必须先建立会话才能完成后续验证，则验证失败时必须删除该会话。参见 [Microsoft：LSA Logon Sessions](https://learn.microsoft.com/en-us/windows/win32/secauthn/lsa-logon-sessions)。

#### 网络凭据

安全包可以管理与登录会话相关联的网络认证凭据，使应用访问其他服务时不必重复要求用户输入信息。可用凭据的种类与保留条件取决于登录类型、认证包、登录方式及系统保护策略。普通 Network 登录通常不会为服务端提供可任意用于后续网络认证的用户凭据；NetworkCleartext 则是具有不同凭据处理语义的登录类型。其名称描述本地登录接口如何处理凭据，不应直接理解为某个网络协议必然以明文传输密码。

新凭据（NewCredentials）登录类型的行为有所不同：它不会对另一个用户执行新的本地身份验证。相反，系统会复制调用者当前的本地身份上下文，建立新的登录会话，并将调用者提供的凭据仅用于后续出站网络身份验证。

这种方式允许用户在本地继续使用原来的身份，同时在访问远程资源时使用另一组凭据。新凭据不会在创建登录会话时立即向域控制器验证；只有在后续实际使用这些凭据进行网络身份验证时，系统才会验证它们。因此，即使提供了错误的凭据，`LogonUserW` 的 `NewCredentials` 登录也可能成功返回，而错误会在凭据真正用于访问网络资源时才显现。该登录类型在 Win32 `LogonUserW` 中仅支持 `LOGON32_PROVIDER_WINNT50`，不能使用 `LOGON32_PROVIDER_DEFAULT`。

后续章节会进一步介绍网络身份验证，以及它如何使用登录会话中保存的网络凭据。

##### 补充原理：身份上下文与凭据缓存

用户账户是一种身份记录，可以由 SID 唯一标识。登录会话是某次认证或相应登录操作建立的本机安全上下文记录，使用 Logon ID（LUID）区分。访问令牌则是内核管理的安全对象，用来表达某个进程或线程进行访问时所代表的身份及授权属性。

这三者不能互相替代。同一用户可能通过桌面、远程桌面、计划任务等方式形成不同登录会话；同一登录会话也可能关联多个令牌实例。令牌的 Authentication ID 关联登录会话，而 Token ID 区分令牌对象。Windows Session ID 则描述会话环境，不是账户 SID 或登录会话的唯一身份标识。

**容易混淆的三类缓存或记录**

| 数据 | 管理目的 | 与登录状态的关系 |
| --- | --- | --- |
| 缓存域登录信息 | 支持域控制器不可达时的适用本地交互式登录 | 可在后续登录中使用，不表示当前存在在线域会话 |
| 安全包管理的登录会话凭据 | 支持该安全上下文的后续身份验证 | 受登录类型、凭据形式及保护策略影响 |
| Kerberos 票据缓存 | 保存特定登录上下文中的票据及相应凭据 | 受票据有效期、续订、登录会话及安全包管理规则约束 |

同一台计算机可能同时存在上述不同数据。缓存域登录成功不等于已经取得 TGT；存在 TGT 也不等于当前所有应用会话都已经完成远程认证。

资源访问时，系统关注的是请求对应的有效访问令牌及资源安全描述符，而不是重新让用户输入密码，也不是通过查询缓存中是否存在 TGT 来直接决定是否允许文件访问。阅读第 4 章的访问令牌、第 12 章的登录会话和第 14 章的 Kerberos 时，应将这三部分知识连贯起来。

参考：[LSA Logon Sessions](https://learn.microsoft.com/en-us/windows/win32/secauthn/lsa-logon-sessions)、[LSA Authentication Functions](https://learn.microsoft.com/en-us/windows/win32/secauthn/authentication-functions)、[Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information)、[Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication)、[MS-NRPC：NETLOGON_INTERACTIVE_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/af76351f-ef69-46bc-a451-e4c4b99bac4a)。

#### 令牌创建

登录会话建立后，LSA 根据认证结果和本机安全策略收集创建访问令牌所需的信息，例如用户 SID、组 SID、特权、Authentication ID 以及其他安全属性。这些数据随后通过相应内核接口构造令牌对象。本书以 `NtCreateToken` 说明底层令牌创建机制；具体系统路径还取决于登录类型、认证包及安全配置。

令牌中的组身份并非只来自一种目录查询。以域用户的 Winlogon 交互登录为例，域认证可以提供账户及组相关授权信息，本机还会依据本地组关系、登录类型和本地安全策略构造最终的组及特权集合。本地账户登录则主要使用本机账户及安全策略信息。表 12-3 展示了示例用户 *alice* 的组分配结果。

| 组名 | 组来源 |
| --- | --- |
| `MINERAL\alice` | 域用户账户 |
| `MINERAL\Domain Users` | 域组成员资格 |
| `Authentication authority asserted identity` | 认证机构基于凭据持有证明断言身份时加入 |
| `NT AUTHORITY\Claims Valid` | 账户域中的声明被查询等适用条件满足时加入 |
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

接下来是域组成员资格。这些组来自前一章讨论过的通用组和全局组范围。在本例中，*alice* 属于 *Domain Users* 组。另外两项不是每次登录都会无条件加入的普通组，而是取决于身份验证和声明处理结果的上下文 SID。*Authentication authority asserted identity*（`S-1-18-1`）表示认证机构基于客户端持有凭据的证明断言了客户端身份；Kerberos KDC 可以在适用的认证流程中提供这一 SID。与之不同，*Claims Valid*（`S-1-5-21-0-0-0-497`）表示账户域中的声明已被查询；如果跨越林边界，还可能涉及声明转换。它们描述认证机构的身份断言和声明处理上下文，不应当作授予一般资源访问权的业务组。相关定义见 [MS-DTYP：Well-Known SID Structures](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/81d92bba-d22b-4a8c-908a-554ab29148ab)。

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

对于属于 Administrators 等管理组、且适用管理员批准模式的账户，交互式登录在启用 UAC 的情况下通常会产生一对关联的令牌：完整管理员令牌和经过筛选的标准用户令牌。筛选令牌会移除或禁用部分管理组与特权；完整令牌保留相应的管理能力。两者通过 LinkedToken 关系关联，但并不因此共享同一个 Authentication ID：这对令牌可分别引用不同的登录会话 LUID。初始桌面通常使用筛选令牌，用户同意提升后，获准启动的进程才使用完整令牌。这也解释了为什么代码清单 12-2 中同一个账户可能出现两个关联的登录会话。事件 4624 版本 2 的 `Linked Logon ID` 字段记录配对登录会话的 LUID；它关联的是登录会话，不是 `LinkedToken` 句柄本身。UAC 的完整令牌与筛选令牌具有不同的 `AuthenticationId`，但通常处于同一个 Windows `SessionId`。是否拆分取决于账户类型、登录路径和 UAC 策略，不能仅凭账户名称判断。参见 [Microsoft：事件 4624](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4624) 和 [Google Project Zero：Windows Administrator Protection](https://projectzero.google/2026/26/windows-administrator-protection.html)。

可以通过调整系统的 UAC 设置禁用令牌拆分。内置 *Administrator* 账户的 SID 最后一个 RID 固定为 500；在默认策略下，该账户不启用 Admin Approval Mode，因此使用完整管理员令牌，不创建 UAC 受限令牌与完整令牌的关联对。此行为由策略“User Account Control: Admin Approval Mode for the built-in Administrator account”控制，对应注册表值 `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\FilterAdministratorToken`：默认值 `0` 表示禁用，设为 `1` 后，内置 Administrator 也进入 Admin Approval Mode，按 UAC 规则使用受限令牌并在获准提升时使用完整令牌。因此，RID 500 只标识内置账户，不能单独作为“必定跳过令牌拆分”的判断条件。参考：[Microsoft：User Account Control settings and configuration](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/settings-and-configuration)、[MS-GPSB：FilterAdministratorToken](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpsb/7c705718-f58e-4886-8057-37c8fd9aede1)。

### 使用 NtObjectManager 获取登录令牌

前面介绍的是原生 `LsaLogonUser` 的调用契约。下面的 PowerShell 示例则演示如何通过 NtObjectManager 的 `Get-NtToken -Logon` 获取登录令牌；需要注意，它并不是对原生 `LsaLogonUser` 的直接调用。

原生 `LsaLogonUser` 的 `SeTcbPrivilege` 要求取决于调用参数：普通登录请求在不使用子身份验证包、不以需要模拟令牌的方式调用 `KERB_S4U_LOGON`，且 `LocalGroups` 为空时，可以通过 `LsaConnectUntrusted` 取得不受信任的 LSA 连接句柄执行登录。只有使用子身份验证包、以特定方式使用 `KERB_S4U_LOGON` 请求模拟令牌，或传入非空 `LocalGroups` 时，调用者才需要 `SeTcbPrivilege`。需要受信任 LSA 连接的登录进程可以使用 `LsaRegisterLogonProcess`；这与普通应用建立不受信任连接是两种不同的权限路径。因而，知道用户名和密码通常足以发起普通登录，但不意味着调用者可以任意向目标令牌添加组 SID。参见 [Microsoft：LsaLogonUser](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsalogonuser)、[LsaConnectUntrusted](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsaconnectuntrusted) 和 [LsaRegisterLogonProcess](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsaregisterlogonprocess)。

**本例的实际调用路径：** 当前仓库使用的 NtObjectManager 版本中，`Get-NtToken -Logon` 先进入 `GetNtTokenCmdlet.GetLogonToken`，再调用库内部的 `Win32Security.LsaLogonUser` 辅助方法；该辅助方法实际调用 `Advapi32!LogonUserW`，而不是 `Secur32!LsaLogonUser`。如果指定 `-AdditionalGroup`，实现则改用 `LogonUserExExW`。这里的辅助方法名称是 NtObjectManager 的内部命名，不代表底层调用了同名原生 API。参见该版本的 [`GetNtTokenCmdlet`](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/852b1586b8c4527f8be3f486801e4830220c76d0/NtObjectManager/Cmdlets/Object/GetNtTokenCmdlet.cs#L589-L623)、[`Win32Security`](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/852b1586b8c4527f8be3f486801e4830220c76d0/NtCoreLib/Win32/Security/Win32Security.cs#L604-L655) 和 [`SecurityNativeMethods`](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/852b1586b8c4527f8be3f486801e4830220c76d0/NtCoreLib/Win32/Security/Interop/SecurityNativeMethods.cs#L751-L768)。原生 `LsaLogonUser` 则由 `LsaLogonHandle.LsaLogonUser` 直接封装，调用时显式提供身份验证包、来源名称、`TOKEN_SOURCE` 和包专用认证数据。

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

然后调用 `Get-NtToken`，指定用户名、域名和密码。本例将域设置为本地计算机名，表示使用本机 SAM 中的账户进行身份验证。未指定 `-LogonProvider` 时，cmdlet 使用 `LOGON32_PROVIDER_DEFAULT`；这通常表示 Negotiate，但若域名为 NULL 且用户名不是 UPN 格式，则会使用 NTLM。可以指定不同的登录类型；这里选择 `Network`，因为 Win32 `LogonUserW` 对该登录类型返回模拟令牌，适合演示身份验证与令牌检查，而不要求创建交互式桌面进程。`LogonUserW` 对其他常见登录类型通常返回主令牌；`Network` 是明确的例外。是否允许这次登录，取决于被验证的账户在本机是否获授 `SeNetworkLogonRight`（从网络访问此计算机）。如果同一账户也适用 `SeDenyNetworkLogonRight`，拒绝优先。这里检查的是被验证账户的登录权利，不是调用者令牌中的特权。其他登录类型适用各自的登录权利及策略。参见 Microsoft 的 [LogonUserW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-logonuserw) 和[网络登录拒绝策略](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/deny-access-to-this-computer-from-the-network)。

> **注意**
>
> 如果目标计算机启用了[使用空密码的本地账户只允许进行控制台登录](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/accounts-limit-local-account-use-of-blank-passwords-to-console-logon-only)策略，本例中的本地账户不能用空密码完成 `Network` 登录。这是对本地账户的策略限制，不是 `LsaLogonUser` 对所有账户一概施加的限制；这项策略不影响物理控制台登录，也不适用于域账户。

登录类型会影响登录会话的建立方式、令牌类型以及后续凭据处理，但不能把它理解为只负责选择主令牌或模拟令牌。Microsoft 对原生 `LsaLogonUser` 明确说明：`Interactive` 和 `Batch` 会生成主令牌，`Network` 会生成模拟令牌；Win32 `LogonUserW` 对 `Network` 登录也返回模拟令牌。其他类型的具体行为还应结合相应登录路径理解。表 12-5 总结常见行为，不应被当作所有 Windows 版本和所有身份验证包都必须遵守的无例外映射。主令牌与模拟令牌也可在满足访问权限和模拟级别要求时通过复制或转换得到。

表 12-5. 常见登录类型与令牌行为

| 登录类型 | 常见令牌行为 | 关键区别 |
| --- | --- | --- |
| Interactive | 主令牌 | 用于本地交互式登录；可建立桌面登录上下文。 |
| Batch | 主令牌 | 用于计划任务等批处理登录；通常由任务计划程序管理所需凭据。 |
| Service | 主令牌 | 由服务控制管理器（SCM）用于启动服务进程；受服务登录权利和服务配置约束。 |
| Network | 模拟令牌 | 用于访问本机网络服务；通常不向目标计算机提供可供再次向外认证的可重用用户凭据。 |
| NetworkCleartext | 主令牌（Win32 `LogonUserW`） | 认证包保留可用于后续认证的用户名和密码；“Cleartext”描述凭据交给认证包的形式，不表示密码必然以明文在网络上传输。 |
| NewCredentials | 主令牌 | 复制当前本地身份上下文，但为后续出站网络连接指定另一组凭据；`LogonUserW` 仅允许与 `LOGON32_PROVIDER_WINNT50` 配合使用，且不支持 gMSA。 |
| RemoteInteractive | 主令牌 | 用于远程桌面等远程交互式登录；建立独立的登录/桌面上下文。 |
| Unlock | 使用现有登录上下文 | 用于解锁已存在的工作站会话，不应理解为每次解锁都创建一个全新的用户登录会话。 |
| CachedInteractive | 主令牌 | 使用本机缓存的域登录信息完成适用的交互式登录，不代表完成在线域控制器或 KDC 认证。 |

**注意：** 上表描述的是典型登录语义，而不是仅由登录类型决定的全部安全结果。令牌中的组、特权、完整性级别和会话信息还取决于账户、认证包、本机策略及登录流程。

还要区分“登录类型”和“登录会话中是否保留可重用凭据”。例如，Network 登录通常不会在目标计算机的 LSA 登录会话中保留可供再次向其他网络资源认证的用户凭据；NetworkCleartext、Batch、Service 和 RemoteInteractive 等场景则可能保留可重用凭据，具体形式可能是密码、密码哈希或 Kerberos 票据。NewCredentials 会为出站连接使用另一组凭据，而不改变本地令牌所代表的用户身份。缓存交互式登录则是使用本机缓存完成登录，并不表示本次登录已经联系域控制器。此处的“保留”描述 LSASS 中登录会话的凭据暴露面，不等于应用程序可以直接读取明文密码。可参阅 Microsoft 的[登录类型与凭据暴露参考](https://learn.microsoft.com/en-us/windows-server/identity/securing-privileged-access/reference-tools-logon-types)。

代码清单 12-4 中的命令通过 `LogonUserW` 返回了一个模拟令牌。`LOGON32_LOGON_NETWORK` 是该 API 的高性能登录类型，不会为该登录缓存凭据。如果将这个模拟令牌复制为主令牌并用它启动进程，该进程通常不能再通过 Windows 网络重定向器访问其他受访问控制的网络资源；这与普通交互式登录令牌的网络访问能力不同。你可能会疑惑：如果令牌属于另一个用户，而调用者没有启用 `SeImpersonatePrivilege`，为什么仍然允许模拟它？

这里涉及令牌的 Origin（起源登录会话）信息。Windows 的 `ImpersonateLoggedOnUser` 等模拟函数允许在若干条件下执行模拟：调用者具有 `SeImpersonatePrivilege`；或者目标令牌是由调用者（或其登录会话中的进程）通过 `LogonUser` / `LsaLogonUser` 使用显式凭据创建的；或者目标身份与调用者相同。因而，示例并不是“因为 Origin ID 与 Authentication ID 相同，所以任何令牌都可模拟”，而是显式凭据创建令牌这一情形适用系统规定的例外。该例外仍受令牌句柄访问权限和模拟级别约束：传给 `ImpersonateLoggedOnUser` 的令牌必须达到 `SecurityImpersonation` 或 `SecurityDelegation` 级别；`SecurityIdentification` 只能用于读取客户端身份并执行访问验证，不能让线程以客户端身份访问本机资源；`SecurityAnonymous` 则连客户端身份信息也不向服务器公开。即使调用者拥有 `SeImpersonatePrivilege`，也不能把 Identification 级别的令牌提升为可模拟令牌。

`TOKEN_ORIGIN` 中的 `OriginatingLogonSession` 记录令牌来源登录会话的 LUID；对于网络身份验证产生的令牌，该字段可能为零。因此，不应把 Origin ID 当作每个令牌都必然等于其 Authentication ID 的字段。代码清单 12-5 展示的是本例显式凭据登录路径下的具体结果，而不是所有登录类型的普遍规律。参见 Microsoft 的 [ImpersonateLoggedOnUser](https://learn.microsoft.com/zh-cn/windows/desktop/api/securitybaseapi/nf-securitybaseapi-impersonateloggedonuser) 和 [TOKEN_ORIGIN](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-token_origin)。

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

不过，模拟该令牌仍有一个限制：如果被验证的账户属于 *Administrators* 等需要 UAC 管理员批准模式处理的强权限主体，而身份验证使用的登录类型不是 `Interactive`，该调用路径可能不会像交互式登录那样创建一对完整与筛选令牌，而是返回具有高完整性级别的完整令牌。具有高完整性级别的令牌不能由中等完整性级别的进程直接模拟。需要注意，这里讨论的是本地 `LsaLogonUser` 调用所采用的登录类型与 UAC 令牌拆分行为；远程网络登录还可能受到本地账户远程 UAC 限制等其他策略影响，不能把两种机制混为一谈。

由于返回的令牌句柄具有写访问权限，可以先将令牌的完整性级别降低为中等，再尝试模拟。代码清单 12-6 展示了这一过程。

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

你会发现创建新进程会失败。这不是因为目标令牌不是有效令牌，而是因为“持有令牌句柄”和“有权把该令牌指定为新进程的主令牌”是两件不同的事。`CreateProcessAsUserW` 的调用者通常需要 `SeIncreaseQuotaPrivilege`；如果目标令牌不是调用者可直接分配的令牌，还可能需要 `SeAssignPrimaryTokenPrivilege`。如果目标令牌只是调用者自身主令牌的受限版本，则不需要 `SeAssignPrimaryTokenPrivilege`。因此，普通用户即使通过凭据成功取得一个主令牌，也不代表可以任意用它创建另一安全主体的进程。目标令牌必须是主令牌，句柄还必须具有 `TOKEN_QUERY`、`TOKEN_DUPLICATE` 和 `TOKEN_ASSIGN_PRIMARY` 等 API 要求的访问权限。

如果以管理员身份重新运行该命令，`New-Win32Process` 可能改用另一条创建路径。它首先尝试调用 `CreateProcessAsUserW`；失败后，模块可以回退到 `CreateProcessWithTokenW`。后者明确要求调用进程具有 `SeImpersonatePrivilege`，但不以 `SeAssignPrimaryTokenPrivilege` 或 `SeIncreaseQuotaPrivilege` 作为该 API 的调用前提。传入的令牌仍必须是主令牌，且句柄必须具有 `TOKEN_QUERY`、`TOKEN_DUPLICATE` 和 `TOKEN_ASSIGN_PRIMARY` 访问权限。管理员令牌通常包含 `SeImpersonatePrivilege`，但这不是“管理员组成员身份自动等于任意令牌模拟权”；特权必须实际存在于调用令牌中，并处于可用状态。`SeImpersonatePrivilege` 允许在满足认证和模拟规则时代表客户端执行操作，它本身既不创建令牌，也不自动授予目标令牌的所有权或任意进程访问权。

`CreateProcessWithTokenW` 也有自身限制。例如，在终端服务环境中，它会在调用者所在的会话中创建进程，而不是自动切换到目标令牌的 Session ID；需要指定目标会话时，应使用适当的 `CreateProcessAsUserW` 路径。它也不支持 `CreateProcessAsUserW` 的所有功能。参见 [CreateProcessAsUserW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw) 和 [CreateProcessWithTokenW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithtokenw)。

此外，非管理员用户也可以使用另一条路径创建以其他用户身份运行的进程：`CreateProcessWithLogonW`。该 API 接收用户名、域名和密码，而不是现成的令牌句柄；调用者不需要特殊特权；在默认登录模式下，目标账户必须获准在本机执行交互式登录（`SeInteractiveLogonRight`），并且调用仍可能受账户限制和安全策略影响。默认模式会通过系统登录机制验证凭据并创建目标进程；若使用 `LOGON_NETCREDENTIALS_ONLY`，新进程沿用调用者的本地令牌，只为出站网络连接指定凭据，系统不会在创建进程时验证这些凭据。该 API 不能由运行在 `LocalSystem` 身份下的进程调用，因为调用进程必须具有登录 SID；以 SYSTEM 身份运行的服务应改用 `CreateProcessAsUserW` 或 `CreateProcessWithTokenW`，并提供适用的用户令牌。三种 API 的边界可概括为：`CreateProcessAsUserW` 使用现成主令牌，通常检查 `SeIncreaseQuotaPrivilege`，并可能需要 `SeAssignPrimaryTokenPrivilege`；`CreateProcessWithTokenW` 使用现成主令牌并要求 `SeImpersonatePrivilege`；`CreateProcessWithLogonW` 使用凭据建立登录上下文，不要求调用者拥有特殊特权，但要求目标账户允许本地交互式登录。`SeTcbPrivilege` 不是这三种进程创建 API 的通用前置条件。参见 [Microsoft：CreateProcessAsUserW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw)、[CreateProcessWithTokenW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithtokenw) 和 [CreateProcessWithLogonW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithlogonw)。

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

这里我们读取*alice*用户的凭据，并使用`New-Win32Process`创建新进程，通过`Credential`参数指定凭据。这将调用`CreateProcessWithLogonW` API。

该API会返回进程和线程句柄以供使用。例如，我们可以查询进程用户，结果显示它是使用*alice*用户的认证令牌创建的。

该 API 不允许你任意指定用户的登录类型（默认使用交互式登录），但可以在 `LogonFlags` 参数中指定 `NetCredentialsOnly` 标志，以改用 `NewCredentials` 登录类型。对直接调用 `LogonUserW` 的代码而言，`LOGON32_LOGON_NEW_CREDENTIALS` 仅支持 `LOGON32_PROVIDER_WINNT50`；Microsoft 还明确说明该登录类型不支持 gMSA。

### 服务登录类型

服务控制管理器（Service Control Manager，SCM）负责读取服务配置，并在启动服务时使用配置的账户执行服务登录。登录成功后，系统取得相应访问令牌，并将其用于服务进程；该令牌决定服务访问文件、注册表、命名管道等受保护对象时所代表的主体。服务可以独占一个进程，也可以与其他服务托管在共享进程中，因此“一个服务”与“一个进程”并不总是一一对应。普通本地或域账户要以服务身份登录，必须具有 `SeServiceLogonRight`（作为服务登录）；如果该账户也适用 `SeDenyServiceLogonRight`，拒绝优先。这两项决定账户能否完成服务登录，不决定服务进程启动后能访问哪些资源。服务还必须获得资源 ACL、组成员资格及令牌特权所需的授权。参见 Microsoft 的[服务用户账户](https://learn.microsoft.com/en-us/windows/win32/services/service-user-accounts)和[作为服务登录](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/log-on-as-a-service)。

然而，LSA 还支持若干预定义的服务或服务相关安全主体。其中，LocalSystem、LocalService 和 NetworkService 是 Windows 内置服务账户；IUSR 则是 IIS 匿名身份验证使用的内置安全主体。它们具有固定的众所周知 SID，不应将它们都视为普通 SAM 用户账户。表 12-6 列出本节要讨论的四个主体。通过指定域名为 `NT AUTHORITY`、选择服务登录类型及相应用户名，可以在具备所需权限的条件下请求创建相应令牌。

| 用户名                           | 用户 SID |
| :------------------------------- | :------- |
| IUSR                             | S-1-5-17 |
| SYSTEM                           | S-1-5-18 |
| LOCAL SERVICE 或 LocalService    | S-1-5-19 |
| NETWORK SERVICE 或 NetworkService | S-1-5-20 |

*LocalSystem*（`NT AUTHORITY\SYSTEM`）具有极高的本地权限，通常能够访问本机的大多数系统资源，并以计算机账户身份访问网络。LocalService 和 NetworkService 则是为服务设计的低权限身份：它们在本机通常只有接近普通用户的权限，区别在于访问网络时使用的身份不同——LocalService 通常使用匿名凭据，NetworkService 使用计算机账户凭据。

`SeImpersonatePrivilege` 不是 LocalService 或 NetworkService 独有的特权。默认用户权利分配还包括 `Administrators` 和 `NT AUTHORITY\SERVICE`；由 SCM 启动的服务进程会在令牌中包含内置 Service 组（`S-1-5-6`），因此通常也会取得这项用户权利。不过，服务的 `RequiredPrivileges` 配置可以让 SCM 在启动时从进程令牌中移除未列出的特权，所以不能仅凭账户名称或“由 SCM 启动”就断言运行中的令牌一定保留 `SeImpersonatePrivilege`。IUSR 用于 IIS 匿名访问，不应与 Service 组或 LocalService、NetworkService 的默认权利分配混为一谈。参见 [LocalSystem Account](https://learn.microsoft.com/en-us/windows/win32/services/localsystem-account)、[LocalService Account](https://learn.microsoft.com/en-us/windows/win32/services/localservice-account)、[NetworkService Account](https://learn.microsoft.com/en-us/windows/win32/services/networkservice-account)、[Impersonate a client after authentication](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/impersonate-a-client-after-authentication) 和 [IUSR](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups)。

*IUSR* 是 IIS 匿名身份验证默认使用的内置安全主体之一。当请求没有提供用户凭据且站点启用了匿名身份验证时，IIS 会使用配置的匿名身份（默认通常为 *IUSR*）代表该请求进行身份验证和授权。实际访问文件或其他资源时使用的安全上下文，还取决于 IIS 的匿名身份验证设置、应用程序池身份及应用程序是否启用了模拟；不能笼统认为所有请求都会在整个处理过程中始终以 IUSR 令牌运行。使用受限的匿名身份，可以避免把匿名请求直接赋予应用程序池或其他高权限账户的全部访问能力。

#### 虚拟服务账户与服务 SID

Windows 还支持虚拟服务账户（Virtual Service Account），名称通常为 `NT SERVICE\<ServiceName>`。它是系统自动管理的本地登录身份，与 `LocalService`、`NetworkService` 这类可由多个服务共用的预定义账户不同。管理员无须为虚拟账户分配或维护密码。

虚拟服务账户的主要安全价值是为服务提供独立的本地登录身份。管理员可以在文件、注册表、命名对象等资源的 ACL 中授予 `NT SERVICE\<ServiceName>` 对应 SID 所需的最小权限，而不必把多个服务都加入同一个宽泛的本地用户组。若服务以虚拟服务账户登录，该 SID 就是令牌所代表的用户身份；如果服务改用 LocalSystem、NetworkService 或域账户登录，SCM 仍可以把该服务的 SID 作为附加组加入服务进程令牌。`SERVICE_SID_TYPE` 配置控制的是这项附加服务 SID 的加入方式，而不是服务实际使用哪个账户登录。

虚拟服务账户回答的是「以哪个账户身份登录」；服务 SID 类型回答的是「SCM 是否把该服务 SID 作为附加组放入进程令牌，以及是否把它列为受限 SID」。这里的 `UNRESTRICTED` 和 `RESTRICTED` 描述的是服务 SID 在令牌中的状态，不是说整个进程令牌因此变成了“无限制”或“受限”令牌。`SERVICE_SID_TYPE_NONE` 不添加附加服务 SID；`SERVICE_SID_TYPE_UNRESTRICTED` 将服务 SID 作为启用的组 SID 加入进程令牌，使资源 ACL 可以单独授权该服务；`SERVICE_SID_TYPE_RESTRICTED` 则包含 Unrestricted 的行为，并把该服务 SID 额外加入令牌的 Restricted SID 列表。若服务本身以 `NT SERVICE\<ServiceName>` 虚拟账户登录，该 SID 仍然作为令牌的用户 SID 存在；`NONE` 只表示 SCM 不再额外注入服务组 SID。

| 服务 SID 类型 | 令牌中的处理方式 | 安全效果 |
| --- | --- | --- |
| `SERVICE_SID_TYPE_NONE` | 不添加服务 SID | 兼容性模式；无法仅凭该服务 SID 对服务资源进行独立授权。 |
| `SERVICE_SID_TYPE_UNRESTRICTED` | 将服务 SID 作为启用的组 SID 加入进程令牌 | 资源 DACL 可以允许或拒绝该服务 SID；但不会因此对服务进程实施 Restricted SID 双重检查。 |
| `SERVICE_SID_TYPE_RESTRICTED` | 添加普通服务 SID，并将其加入 Restricted SID 列表 | 在普通 SID 检查之外，还必须通过受限 SID 检查；适合进一步限制服务可访问的资源。 |

![服务登录账户与服务 SID 的关系](./image/diagrams/service-account-and-service-sid.svg)

*补充示意图：登录账户决定令牌代表的用户身份和网络凭据；服务 SID 类型独立控制每服务 SID 如何进入进程令牌；服务登录 SID 则标识登录会话。*

SCM 还会把服务登录 SID 和 Local SID（`S-1-2-0`）加入服务进程令牌。启用 Restricted 模式时，Restricted SID 列表另外包含 World SID（`S-1-1-0`）、服务登录 SID 和写入受限 SID（`S-1-5-33`）；其中写入受限 SID 用于写入受限访问检查，不能把它与整个 Restricted SID 列表的第二次访问检查混为一谈。SCM 还会在服务进程令牌对象的安全描述符中加入允许服务登录 SID 完全访问该令牌对象的 ACE。服务登录 SID（通常形如 `S-1-5-5-X-Y`）是登录会话相关的 SID，不是服务 SID（`S-1-5-80-...`）。若多个服务托管在同一进程中，只要其中一个服务配置为 `SERVICE_SID_TYPE_RESTRICTED`，同一进程中的其他服务也必须采用该类型；这是因为 Restricted SID 限制施加在共享的进程令牌上，而不是为每个服务自动创建独立的线程令牌。该配置变更要到系统下一次启动时才生效。参见 [Microsoft：SERVICE_SID_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winsvc/ns-winsvc-service_sid_info) 和 [Raymond Chen：Windows service SID types](https://devblogs.microsoft.com/oldnewthing/20231004-00/?p=108849)。

虚拟服务账户在本机仍以服务自身的身份访问资源；在加入域的计算机上，它访问网络资源时使用计算机账户的凭据，远端看到的通常是 `DOMAIN\COMPUTER$`。因此，给某个虚拟账户授予本地文件权限，并不会让它在远端也以这个虚拟账户出现。若服务需要独立的域身份访问远程资源，可评估组托管服务账户（gMSA）。

，密码字段留空，由系统在服务登录过程中取得托管密码材料。密码轮换默认间隔为 30 天；如果需要自定义间隔，必须在创建 gMSA 时指定，创建后不能直接修改该间隔。检索密码的主机授权与 `SeServiceLogonRight`（作为服务登录）是两种不同的检查：主机即使获准取得密码，服务账户仍须满足服务登录权利和拒绝登录策略。由于服务启动时需要从域控制器取得当前密码材料，服务启动路径还依赖域控制器及必要的目录服务通信可用。

服务成功登录后，LSA 为服务建立以 gMSA 为用户身份的登录会话和访问令牌。服务访问本机资源时，仍按该令牌中的 gMSA SID、组成员资格、特权和资源 DACL 执行访问检查；访问远程资源时，则可使用 gMSA 身份执行出站身份验证。获准检索 gMSA 密码的每台主机都是该账户的信任边界：如果其中一台主机被完全控制，攻击者可能滥用该主机取得或使用的 gMSA 凭据，因此不应把不需要运行该服务的计算机加入允许检索密码的主体范围。

Kerberos 还需要区分入站和出站两个方向。对于客户端连接到该服务的入站认证，服务所使用的 SPN 必须注册在正确的 gMSA 对象上；客户端向 KDC 请求该 SPN 的服务票据，KDC 才能把服务名称映射到正确账户。对于服务访问其他系统的出站认证，服务则以 gMSA 的域身份请求目标服务的票据。SPN 解决“客户端要找哪个服务主体”，`msDS-GroupMSAMembership` 解决“哪台主机能取得 gMSA 密码”，二者不能互相替代。如果创建 gMSA 时指定 `-RestrictToOutboundAuthenticationOnly`，该账户只用于出站身份验证，不能把它当作需要接受入站 Kerberos 服务票据的普通服务账户。Kerberos 正常工作还要求 SPN 注册正确、DNS 名称解析正常、系统时间同步，并且参与系统支持所需的 Kerberos 加密类型。参见 [Microsoft：Manage group Managed Service Accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts)。

![gMSA 密码检索、服务登录与 Kerberos 身份验证](./image/diagrams/gmsa-logon-and-kerberos.svg)

*补充示意图：密码检索授权、服务登录、出站身份验证和入站 SPN 解析是相互关联但彼此独立的阶段。*

虚拟服务账户则是本机管理的服务身份，通常借用计算机账户进行网络身份验证。虚拟账户不能像 gMSA 一样作为同一个域主体在多台服务器之间共享；若服务需要在多台主机上使用统一的 Kerberos 服务主体和自动密码管理，gMSA 通常更合适。参见 [Microsoft：Service accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts)、[Manage group Managed Service Accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts) 和 [MS-ADTS：msDS-ManagedPassword](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/9cd2fc5e-7305-4fb8-b233-2a60bc3eec68)。

##### 服务 SID 与共享进程：隔离边界

服务 SID 是加入进程令牌的组 SID，不会自动改变服务的 `TokenUser`，也不会自动把服务创建的文件或注册表对象的所有者改成服务 SID。若两个服务都以 `LocalService` 运行，服务 A 创建的对象通常仍以 `LocalService` 作为所有者；服务 B 也以同一账户运行时，仍可能凭该账户原有的权限访问这些对象。服务 SID 只是给令牌增加一项额外身份：它可以让 DACL 向特定服务授予额外访问权，但不会撤销该服务登录账户本来拥有的权限。

当多个服务共享同一个 `svchost.exe` 或其他宿主进程时，SCM 必须在创建进程时构造一个共享进程令牌。该令牌可能包含宿主组中多个服务的服务 SID；宿主内的服务代码共享同一个进程令牌，因此不能把“DACL 允许 Service A SID”理解为“只有 Service A 的代码能访问”。只要 Service B 也在同一进程中运行，并且该 SID 已存在于共享令牌中，B 的代码同样可以利用这项组成员资格。服务 SID 适合在独立进程之间细化授权，但它本身不是同一进程内部的代码隔离机制。另一个容易忽略的区别是，Unrestricted 服务 SID 不会自动成为新建对象的 Owner；若要改变新对象的所有者，必须显式调整令牌的 `TokenOwner` 或对象安全描述符。参见 [Raymond Chen：On the confusing names for the Windows service SID types](https://devblogs.microsoft.com/oldnewthing/20231004-00/?p=108849)。

`svchost.exe` 是承载 DLL 服务的共享宿主。Windows 会按服务的安全要求把服务组织到不同宿主组中；这意味着共享关系取决于服务配置和系统版本，并非所有服务都进入同一个 `svchost.exe`。Microsoft 对 Windows 10 的说明指出，从 Windows 10 1703 开始，Client Desktop SKU 在内存超过 3.5 GB 时会把许多原先分组的服务拆分到独立宿主进程，但仍有必须保持分组的例外；内存较低的系统继续使用共享宿主。这个规则是特定 Windows 10 客户端版本的行为，不应推广成所有 Windows 版本或 Windows Server 的通用保证。参见 [Microsoft：Service host grouping in Windows 10](https://learn.microsoft.com/en-us/windows/application-management/svchost-service-refactoring)。

![共享服务宿主中的服务 SID 与 RequiredPrivileges](./image/diagrams/service-host-shared-token.svg)

*补充示意图：共享宿主进程只持有一个进程令牌；宿主内服务需要的服务 SID 和特权会共同影响这个令牌。*

##### RequiredPrivileges：SCM 对服务进程特权的筛选

服务 SID 控制令牌中的身份标识，`RequiredPrivileges` 控制进程令牌保留哪些特权，两者是不同的安全配置。服务可以通过 `ChangeServiceConfig2` 的 `SERVICE_CONFIG_REQUIRED_PRIVILEGES_INFO` 配置 `SERVICE_REQUIRED_PRIVILEGES_INFO` 结构；其中 `pmszRequiredPrivileges` 是以双 NUL 结尾的多字符串，列出该服务运行所需的特权。

如果没有设置 `RequiredPrivileges`，SCM 会保留默认分配给进程令牌的全部特权。如果设置了该列表，SCM 在服务启动时会从进程令牌中移除未列出的特权；配置变更在下一次服务启动时生效。`SeChangeNotifyPrivilege` 是兼容性例外，即使没有服务显式请求，SCM 也不会将其移除。若多个服务共享同一进程，SCM 会计算这些服务所需特权的并集，再据此构造共享进程令牌。因此，共享宿主中的服务不能各自拥有一份独立的进程特权列表：只要其中一个服务需要某项特权，该特权就可能保留在整个宿主进程的令牌中。参见 [Microsoft：SERVICE_REQUIRED_PRIVILEGES_INFOW](https://learn.microsoft.com/en-us/windows/win32/api/winsvc/ns-winsvc-service_required_privileges_infow) 和 [ChangeServiceConfig2W](https://learn.microsoft.com/en-us/windows/win32/api/winsvc/nf-winsvc-changeserviceconfig2w)。

##### 服务模拟客户端：SeImpersonatePrivilege 不是万能通行证

SCM 启动的服务通常通过令牌中的 Service 组取得 `SeImpersonatePrivilege`，但能否真正模拟客户端还取决于调用路径和客户端允许的模拟级别。命名管道服务器可以调用 `ImpersonateNamedPipeClient`，RPC 服务器可以调用 `RpcImpersonateClient`；客户端可通过安全服务质量（SQOS）设置限制服务获得的模拟级别。`SecurityIdentification` 允许服务器读取客户端身份并进行访问检查，但不能让线程以客户端身份访问本机对象；`SecurityImpersonation` 允许在本机模拟；`SecurityDelegation` 才可能在认证协议和委派策略也允许时代表客户端访问远程系统。

`SeImpersonatePrivilege` 只满足一类模拟检查，并不凭空生成客户端令牌，也不保证每个连接都提供可用的模拟令牌。系统还存在受限例外，例如客户端与服务身份相同、令牌由当前登录会话使用显式凭据创建，或请求的模拟级别低于 `SecurityImpersonation`。服务应检查模拟 API 的返回值；完成客户端操作后必须调用 `RevertToSelf` 恢复服务自身的线程安全上下文。若模拟失败，不应继续使用服务进程本身可能更高权限的令牌处理该客户端请求。参见 [Microsoft：Impersonate a client after authentication](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/impersonate-a-client-after-authentication)、[Impersonating a Named Pipe Client](https://learn.microsoft.com/en-us/windows/win32/ipc/impersonating-a-named-pipe-client) 和 [Impersonation Levels](https://learn.microsoft.com/en-us/windows/win32/secauthz/impersonation-levels)。

最后，服务身份只是授权决策的一部分。服务仍受 `SeServiceLogonRight`、`SeDenyServiceLogonRight`、服务对象 DACL、服务配置权限、进程令牌中的组和特权，以及服务自身对客户端的模拟行为影响。即使某个服务进程具有 `SeImpersonatePrivilege`，也不意味着攻击者仅凭该特权就能直接获得 SYSTEM；还必须存在可被利用的客户端模拟路径、可访问的服务接口及满足系统模拟检查的条件。

参考：[Windows 服务账户与虚拟账户](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts)、[服务 SID 类型](https://learn.microsoft.com/en-us/windows/win32/api/winsvc/ns-winsvc-service_sid_info)、[组托管服务账户概述](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts)。

对于这些内置服务身份，调用者无需提供普通用户密码，但这不意味着任何进程只要知道账户名称或 SID 就能取得相应令牌。服务控制管理器通过受保护的服务配置和系统登录路径启动服务；直接通过 LSA 请求这些特殊身份则涉及受信任的 LSA 调用路径及相应权限检查。`SeTcbPrivilege`（Act as part of the operating system）是高度敏感的系统特权，可用于建立受信任的 LSA 登录进程及执行特定受信任登录操作；它不是普通的“服务登录权限”，也不是进程创建 API 的通用要求。`LsaLogonUser` 并非所有调用都要求该特权：Microsoft 文档列出的特定情况包括使用子身份验证包、以特定方式使用 `KERB_S4U_LOGON`，以及传入非空 `LocalGroups` 参数。是否能请求某个内置服务身份，还必须结合调用所使用的 LSA 句柄、认证包及系统对该身份的专门处理判断，不能把 `SeTcbPrivilege` 简化为“防止服务账户在服务之外使用”的唯一安全边界。

代码清单 12-9 展示了 NtObjectManager 模块在受信任调用路径下创建 *SYSTEM* 令牌的示例。请以具备相应权限的上下文运行这些命令；本例是研究系统登录机制的演示，不应作为绕过服务配置或授予普通程序 SYSTEM 身份的通用方法。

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

即使以管理员身份运行，当前进程令牌也不一定包含 `SeTcbPrivilege`。`-WithTcb` 是 NtObjectManager 提供的辅助选项，不是 Windows 自动授予特权的机制。在该模块的公开实现中，它先尝试在当前有效令牌上启用 `SeTcbPrivilege`；如果失败，则尝试通过 `SeDebugPrivilege` 和进程/令牌访问权限，查找一个未筛选、完整性级别为 System、且令牌中包含 `SeTcbPrivilege` 的 `LocalSystem` 进程令牌，再复制并模拟该令牌。若无法打开这样的现有令牌，辅助流程就会失败。因此，`-WithTcb` 依赖调用者已经具备取得合适 SYSTEM 令牌的权限，不能从普通管理员令牌中凭空制造 `SeTcbPrivilege`。实现细节见 NtObjectManager 的 [`GetNtTokenCmdlet`](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/852b1586b8c4527f8be3f486801e4830220c76d0/NtObjectManager/Cmdlets/Object/GetNtTokenCmdlet.cs) 和 [`PSUtils.ImpersonateSystem`](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/852b1586b8c4527f8be3f486801e4830220c76d0/NtObjectManager/Utils/PSUtils.cs)。您还可以通过使用 `Service` 参数并指定要创建的服务用户名称来简化服务账户的创建。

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

先创建一个本地用户❶，再验证它能否进行交互式登录❷。在本例的设置中，该账户通过 `BUILTIN\Users` 组获得 `SeInteractiveLogonRight`（允许本地登录）。返回令牌的 `ElevationType` 为 `Default`。按 [Microsoft 的定义](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ne-winnt-token_elevation_type)，这只表示令牌没有关联的配对令牌；它本身不说明账户是否有管理权限。

接下来，我们为用户分配`SeDebugPrivilege`特权❸。这是一个可赋予进程强大调试能力的管理特权。UAC 的令牌筛选并不只看账户是否属于 *Administrators* 组；某些被视为管理等效的特权也会触发交互式登录的令牌筛选。因此，即使本例中的 *Test* 用户属于普通 *BUILTIN\\Users* 组，加入`SeDebugPrivilege`后，交互式登录仍可能产生完整与筛选两种令牌。当我们再次进行交互式身份验证时，发现`SeDebugPrivilege`已从当前筛选令牌中移除❹，且`ElevationType`显示为`Limited`。

然而，我们可以改用网络身份验证❺。本例展示的 `Network` 登录不会走相同的交互式 UAC 令牌拆分路径，因此该特权会保留在返回的令牌中❻，`ElevationType`显示为`Default`。这不表示网络登录绕过所有安全检查：它仍受网络登录权利、拒绝登录权利及其他适用策略约束；此外，远程网络登录还可能受到本地账户远程 UAC 限制。`LogonUserW` 本身通常不要求调用者拥有 `SeTcbPrivilege`；Microsoft 文档列出的例外是 Passport 账户登录。

接下来观察允许和拒绝同时适用的情况。该用户仍通过 `BUILTIN\Users` 组获得 `SeInteractiveLogonRight`。本例不修改组成员或其允许设置，而是给这个用户的 SID 单独分配 `SeDenyInteractiveLogonRight`❼。按 [Microsoft 的本地登录策略](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/deny-log-on-locally)，拒绝优先，所以再次尝试本地交互式登录时返回错误❽。这并不表示密码错误。

随后，示例向用户的 SID 分配 `SeBatchLogonRight`，再进行批处理登录❾。是否具有这项登录权利取决于有效策略，并不要求账户属于 `Administrators` 组。返回令牌中的 `NT AUTHORITY\BATCH` 是系统在这次登录时加入的标识，并非管理员手动添加的常驻组成员关系。参见 Microsoft 的[作为批处理作业登录](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/log-on-as-a-batch-job)。

最后，我们使用`Remove-NtAccountRight`命令清理账户权限分配❿。这并非严格必要，因为当本地用户被删除时，LSA会清理这些分配，但我在此包含这些操作是为了演示该命令的使用。

#### 在不同控制台会话中创建进程

在某些场景下，您可能希望在不同的控制台会话中启动进程。例如，如果您在会话0中作为系统服务运行代码，您可能希望在当前已认证用户的桌面上显示消息。

要在另一个 Windows 会话中创建进程，首先需要 `SeTcbPrivilege` 才能更改令牌的 Session ID。进程创建则取决于所调用的 API：`CreateProcessAsUserW` 通常要求调用者具有 `SeIncreaseQuotaPrivilege`，并且当目标令牌不可分配时可能还需要 `SeAssignPrimaryTokenPrivilege`。默认情况下，普通管理员令牌不一定具备这些特权，因此本例使用具有相应权限的 *SYSTEM* 上下文运行。

首先，以管理员身份运行以下命令，在您的桌面上创建一个具有所需特权的shell进程：

```
PS> Start-Win32ChildProcess ((Get-NtProcess -Current).Win32ImagePath)
-RequiredPrivilege SeTcbPrivilege,SeIncreaseQuotaPrivilege,SeAssignPrimaryTokenPrivilege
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

#### 验证虚拟账户

在第10章中，我提到过可以使用`Add-NtSidName`命令在LSA中创建自己的SID到名称的映射。一旦设置了映射，你还可以通过`LsaLogonUser`为该SID创建新令牌。代码清单 12-12演示了此过程；请以管理员身份运行这些命令。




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


*代码清单 12-12：创建虚拟账户令牌*

我们首先设置一些参数，供后续命令使用❶。我们创建三个SID：域、组和用户。这些值不需要反映真实的SID或名称。然后，我们需要添加这些SID并创建令牌，所有这些操作都需要`SeTcbPrivilege`，因此我们模拟一个*SYSTEM*令牌❷。

我们使用`Add-NtSidName`命令注册这三个SID❸。请注意，必须指定`Register`参数；否则，你只是将SID添加到PowerShell模块的名称缓存中，而不会在LSASS中注册它。添加SID后，我们需要授予用户`SeInteractiveLogonRight`权限，以便能够对其进行身份验证并接收令牌❹。如果你愿意，也可以选择其他登录权限，例如`SeServiceLogonRight`。

现在，我们可以通过`Get-NtToken`使用`LsaLogonUser`对用户进行身份验证❺。请确保指定`Virtual`登录提供程序和`Interactive`登录类型。你无需指定密码，但如果没有`SeTcbPrivilege`，则无法执行此操作。

在完成模拟之前，我们移除登录权限，然后删除域SID❻。删除域SID将自动删除组和用户SID。

最后，我们格式化令牌。现在我们可以看到用户SID是我们创建的虚拟SID❼，并且令牌自动获得组SID❽。请注意，如果我们没有为组SID添加SID到名称的映射，我们仍然会获得该SID，但该SID将无法解析为名称。我们现在可以模拟该令牌，或使用它创建以该用户身份运行的新进程。

### 总结

如你所见，交互式身份验证——即用于访问Windows桌面的过程——是一个极其复杂的主题。该身份验证过程需要结合用户界面（用于收集凭据）和Winlogon进程（用于调用LSA的`LsaLogonUser` API）。身份验证成功后，身份验证包会建立登录会话，并向 LSA 提供创建令牌所需的信息；LSA 随后返回用户令牌，Winlogon 可以使用它启动用户的初始进程。登录会话还可能关联供后续网络身份验证使用的凭据，但是否保留、保留何种凭据，取决于登录类型和身份验证包；不能认为每种登录都会缓存可重复使用的明文密码或哈希。

接下来，本章区分了本地身份验证与域身份验证，并简要介绍了 Netlogon；Kerberos 留到第 14 章详细讨论。凭据验证通过后，LSA 还要根据账户信息和本机策略构建访问令牌。令牌里的组和特权决定后续如何授权；在适用的交互式登录场景下，UAC 还会生成彼此关联的完整令牌和筛选令牌。

示例用 `Get-NtToken` 调用 `LsaLogonUser` 来观察返回的令牌。能否使用该令牌模拟用户，由系统的模拟规则决定；显式凭据创建的令牌是[文档列明的一种情形](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-impersonateloggedonuser)，不能只比较 Origin ID 和 Authentication ID 来判断。章中也通过 `New-Win32Process` 说明了 `CreateProcessWithLogonW` 如何使用指定账户启动进程。登录、模拟和启动进程是不同的操作，各自有相应的检查。

最后，本章讨论了服务登录、内置服务账户和 IIS 匿名身份，也区分了本机的服务身份与远端看到的网络身份。下一章转向网络身份验证：当用户访问另一台 Windows 计算机时，由哪些组件验证身份、目标系统据此如何建立访问所需的安全上下文。

## 13. 网络身份验证

上一章介绍了用户如何通过交互式登录进入 Windows 桌面。现在换一个场景：用户在自己的电脑上打开远程服务器的共享文件夹。客户端已经知道用户是谁，但远程服务器不会直接相信客户端报出的用户名；它需要根据双方交换的认证信息确认来访者的身份。这就是本章所说的*网络身份验证*。

一种直观的设想是把用户名和密码直接交给远程服务，由服务向本机的本地安全机构（LSA）请求一次网络登录。前一章介绍的 [`LsaLogonUser`](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsalogonuser) 接收的登录数据由所选身份验证包决定，并不总是明文密码。这里的问题在于这种设想本身：服务拿到了可重复使用的密码；传输若没受到保护，网络上的第三方也可能截获它。

NTLM 和 Kerberos 可以在不把用户明文密码交给远程服务的情况下完成身份验证。认证成功也不等于可以读取共享文件：前者确认访问者的身份，后者仍要按服务器上的资源权限进行[访问检查](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object)。

应用程序通常通过[安全支持提供程序接口（Security Support Provider Interface，SSPI）](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture) 使用安全包。客户端和服务器交换安全包生成的认证消息，应用程序不需要自行解析消息或实现协议。若应用选择 [Negotiate](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-negotiate)，Windows 会根据双方能力、目标信息和策略选择合适的安全包。

本章首先介绍 *NT LAN Manager（NTLM）* 身份验证协议。NTLM 是 Windows 仍在使用的历史最悠久的网络身份验证协议之一。我们将分析它如何使用用户凭据完成身份验证，同时避免在网络上传输用户密码。随后，本章将介绍一种常见攻击——*NTLM 中继*，以及 Microsoft 为缓解这类攻击采取的措施。

### NTLM 网络身份验证

NTLM 源自 *LAN Manager（LM）* 身份验证协议。LM 最初作为 LAN Manager 操作系统的一部分，为服务器消息块（Server Message Block，SMB）文件共享协议提供身份验证支持。Microsoft 在 Windows 3.11（即 Windows for Workgroups）中重新实现了该协议，并在推出 Windows NT 时进一步扩展，将其称为 NTLM。

阅读旧系统的文档或历史示例时，下面三个名称容易混淆：

**NTLMv1**：最初的 NTLM 版本，随 Windows NT 3.1 引入。

**NTLMv2**：在 NT 4 Service Pack 4 中引入的 NTLM 版本，增加了额外的安全特性。

**NTLM2 Session（NTLMv1 Extended Session Security）**：在 NTLMv1 基础上使用扩展会话安全机制，不应与使用 NTLMv2 响应算法的 NTLMv2 身份验证混淆。

本章以 NTLMv2 为例。能使用哪些认证模式取决于系统版本和安全策略：[Windows 11 24H2 与 Windows Server 2025 已移除 NTLMv1](https://learn.microsoft.com/windows/whats-new/deprecated-features-resources)，这不等于移除了整个 NTLM。现代环境应优先使用 Kerberos，并限制不再需要的 NTLM 使用。还要区分版本选择和能力协商：[NegotiateFlags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/10691036-e7f7-46d6-8aad-cab283993bd8) 协商的是协议能力，不是在 NTLMv1 和 NTLMv2 之间商定一个版本。

图 13-1 概述了 Windows 客户端应用程序与 Windows 服务器之间的 NTLM 身份验证过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure13-1.webp)

图 13-1：NTLM 身份验证协议概览

以面向连接的 NTLM 为例，客户端与服务器通过应用协议交换三类认证消息。这里的“令牌”指安全包生成、供双方传递的协议数据，不是 Windows 用来判断本地访问权限的访问令牌。

- **NEGOTIATE（Type 1）**：客户端发送支持或请求的协议能力标志❶。
- **CHALLENGE（Type 2）**：服务器返回相关能力标志和服务器质询值，并可包含目标信息等数据❷。
- **AUTHENTICATE（Type 3）**：客户端基于账户凭据及质询等协议输入形成响应，并提交相关身份信息及适用的其他字段。服务器或权威认证机构根据协议规则验证该响应❸；密码本身并不作为该消息的明文凭据传输。

客户端和目标服务器是图中直接交换消息的双方，但目标服务器不一定是最终验证者：本地账户由目标计算机依据本机 SAM 验证；对域账户，域成员服务器通常通过 Netlogon 请求域控制器验证。后文的“传递认证”会展开这一区别。消息格式见 [MS-NLMP](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/907f519d-6217-45b1-b421-dca10fc8af0d)。

#### 补充原理：NTLM 与 Kerberos 的认证信任模型

NTLM 和 Kerberos 都可以避免向目标服务直接提交用户明文密码，但二者建立信任的方式不同。不能因为某个 Windows 应用支持这两种协议，就认为它们在网络中交换的凭据或依赖的验证者相同。

| 比较维度 | NTLM（域账户场景） | Kerberos（普通域服务场景） |
| --- | --- | --- |
| 基本模型 | 质询—响应 | 由可信 KDC 分发票据与会话密钥 |
| 用户如何证明身份 | 根据账户凭据及本次质询构造响应 | 初始认证取得凭据，后续通过认证器证明持有会话密钥 |
| 域控制器的作用 | 成员服务器通常经 Netlogon 请求域控制器验证响应 | KDC 签发 TGT 与服务票据 |
| 目标服务如何建立上下文 | 成员服务器接收域控制器的验证结果，由服务器一侧建立安全上下文 | 目标服务使用自身密钥处理服务票据，再检查客户端的认证器，并按适用规则处理授权数据 |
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

请注意，我们未指定密码；这是因为 LSA 已在我们的登录会话中缓存了密码。我们无需指定密码这一事实是 *集成 Windows 认证（IWA）* 的关键部分，它允许用户使用其凭据自动进行网络认证，而无需提示输入密码。

使用凭据句柄，我们通过调用 `New-LsaClientContext` 命令并指定该句柄来创建客户端认证上下文。在底层，此命令会调用 `InitializeSecurityContext` API。如果 API 调用成功，客户端上下文现在将包含 NEGOTIATE 令牌。我们保存一份令牌副本以备后用，然后将其传递给 `Format-LsaAuthToken` 命令以解析其内容并打印到 shell 中。

令牌的主要组成部分是一系列标志，这些标志反映了客户端请求的功能、客户端支持的功能以及令牌的哪些部分是有效的。在此例中，令牌设置了九个标志，尽管这些标志可能因系统配置而异。表 13-1 展示了这些标志在此上下文中的含义。

| 标志名称               | 描述                                                         |
| :---------------------- | :----------------------------------------------------------- |
| Unicode                 | 客户端支持 Unicode 字符串。                                  |
| Oem                     | 客户端支持字节字符串（例如，ASCII）。                        |
| RequestTarget           | 客户端要求服务器在响应中发送目标名称。                       |
| NTLM                    | 客户端请求使用 NTLM 哈希。                                   |
| AlwaysSign              | 客户端请求对认证进行签名以确保完整性。                       |
| ExtendedSessionSecurity | 客户端请求 NTLMv2 会话安全性。                               |
| Version                 | 客户端已发送操作系统和 NTLM 协议版本。                       |
| Key128Bit               | 客户端请求 128 位签名密钥。                                  |
| Key56Bit                | 客户端请求 56 位签名密钥。                                   |

您可能想知道为什么设置了 `ExtendedSessionSecurity` 标志。此标志将 NTLMv1 更改为 NTLMv2 会话安全性，但我之前提到过 NTLMv1 默认是禁用的。LSA 仍然设置该标志，以防服务器响应请求 NTLMv1。除了 `Version` 之外，这些标志都表示客户端所需的功能。`Version` 标志指示操作系统版本的主要、次要和构建值，以及 NTLM 协议版本，自 Windows Server 2003 以来该版本已固定为 15。

为确保认证协议的完整性，NTLM 根据交换中的值生成加密密钥，然后使用该密钥对整个交换应用*消息完整性代码（MIC）*。MIC 是当前交换中发送和接收的认证令牌的加密哈希。它用于检测认证令牌是否在网络传输过程中被篡改。

由于加密出口限制，NTLM 支持 40 位密钥以及 56 位和 128 位密钥，具体取决于 `Key56Bit` 和 `Key128Bit` 标志的存在。如果两个标志均未设置，NTLM 将使用 40 位密钥。`Format-LsaAuthToken` 命令隐藏了认证令牌的底层二进制值，但为了以十六进制查看令牌，我们可以向此命令传递 `AsBytes` 参数，如 代码清单 13-2 所示。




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

NTLM过程绝不会在网络中以明文形式泄露用户的密码。即便如此，NTLM仍使用密码的值来派生最终的NT响应和MIC。让我们使用PowerShell来逐步演示这一加密派生过程，并生成NT响应和MIC。要执行派生，我们需要用户的密码，以及CHALLENGE和AUTHENTICATE认证令牌。

我们还需要一个函数来计算一组字节的MD5 HMAC。MD5 HMAC是一种带密钥的加密哈希算法，常用于对数据进行签名，以便验证其完整性。我们将在派生过程中多次使用此函数，该函数定义在代码清单 13-6中。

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

该函数很简单：它创建.NET类HMACMD5，向其传递一个密钥❶，然后对数据调用ComputeHash ❷。如果数据是字符串，则首先将其转换为Unicode编码的字节数组。

我们定义的下一个函数计算*NT单向函数版本2（NTOWFv2）*，如代码清单 13-7所示。此函数将用户名、域和密码转换为16字节的密钥以供进一步使用。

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

首先，请注意系统使用MD4算法对密码进行哈希处理❶。如前所述，SAM数据库存储这些MD4哈希，以便LSA无需存储其明文版本。

我们将密码的MD4哈希作为密钥提供给Get-Md5Hmac函数，然后使用此函数对转换为大写字母的用户名与域名的连接进行哈希处理❷。在本例中，这些值为user和GRAPHITE，因此我们哈希字符串USERGRAPHITE。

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

我们使用NTOWFv2密钥以及CHALLENGE和AUTHENTICATE令牌来执行NT响应的计算。首先，我们将CHALLENGE令牌中的8字节服务器质询与AUTHENTICATE令牌中的NtChallengeResponse（减去提供的16字节NT响应）连接起来❶。然后，我们使用Get-Md5Hmac函数计算NT值，以NTOWFv2作为密钥❷。结果❸应与代码清单 13-4中的NT响应值匹配（如果您使用了实际密码而不是清单中使用的pwd占位符）。

服务器现在可以通过检查两个NT响应值是否匹配来验证客户端是否拥有用户的正确密码。然而，我们仍然需要验证消息是否以某种方式被篡改，因此我们需要计算MIC。我们在代码清单 13-9中定义执行此操作的函数。

```
PS> function Get-Mic {
    Param(
        $Key,
        $Proof,
        $NegToken,
        $ChallengeToken,
        $AuthToken
    )

  ❶ $session_key = Get-Md5Hmac -Key $Key -Data $Proof

    $auth_data = $AuthToken.ToArray()
  ❷ [array]::Clear($auth_data, $AuthToken.MessageIntegrityCodeOffset, 16)
  ❸ $data = $NegToken.ToArray() + $ChallengeToken.ToArray() + $auth_data
  ❹ Get-Md5Hmac -Key $session_key -Data $data
}
PS> $mic = Get-Mic -Key $key -Proof $proof -NegToken $NegToken
-ChallengeToken $ChallengeToken -AuthToken $AuthToken
PS> $mic | Out-HexDump
❺ F0 E9 5D BE B5 3C 88 5C 06 19 FB 61 C5 AF 59 56
```

*代码清单 13-9：计算消息完整性代码*

Get-Mic 函数接受五个参数：NTOWFv2 密钥、NT 响应以及客户端与服务器之间传输的所有三个令牌。首要任务是再次使用 Get-Md5Hmac 计算会话密钥 ❶。我们使用 NTOWFv2 密钥进行此 HMAC 操作，并将 NT 响应作为数据提供。接下来，我们将 AUTHENTICATE 令牌中的 MIC 字段清零 ❷，然后拼接这些令牌 ❸。我们将会话密钥和拼接后的令牌传递给 Get-Md5Hmac 以生成 MIC ❹。MIC 的值 ❺ 应与 代码清单 13-4 中生成的值匹配。

#### 传递认证

NTLM 采用质询—响应模型。客户端需要具备能够生成相应响应的账户凭据信息，而验证方需要掌握该账户的验证信息或能够请求权威认证机构执行验证。对于独立计算机的本地账户，目标计算机通常依据本机 SAM 中的账户信息完成验证。

以同一域内的成员服务器为例：域用户的账户信息由域控制器掌握，成员服务器并不因为加入了域就能直接查询到用户的密码验证信息。因此，它通过 [Netlogon 安全通道](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/70697480-f285-4836-9ca7-7bb52f18c6af) 把验证请求交给域控制器，这就是传递认证（Pass-through Authentication）。图 13-2 中，客户端访问的仍是目标服务器；去联系域控制器的是目标服务器，而不是客户端。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure13-2.webp)

图 13-2：NTLM 传递认证概述

NTLM 身份验证过程正常开始：客户端向服务器发送 NEGOTIATE 令牌 ❶，服务器生成质询并通过 CHALLENGE 令牌将其返回给客户端 ❷。然后，客户端使用用户的 NT 哈希生成 AUTHENTICATE 令牌，并将其发送给服务器 ❸。

域控制器依据目录中的账户信息验证请求，并把验证结果及适用的会话安全信息返回给成员服务器。成功验证用户身份之后，仍由成员服务器按本机的登录策略和目标资源的权限决定能做什么。服务端与域控制器之间的接口见 [MS-NRPC 规范](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nrpc/)。

域控制器处理传递认证请求，而目标服务器仍负责其自身协议上下文中的完整性检查等操作。双方应分别依据相应的认证结果及会话密钥执行后续处理，不能认为域控制器一定持有客户端和服务器交换的全部原始协议消息。

正常的 NTLM 网络认证不会把用户的密码或 NT 哈希交给目标成员服务器。以“用户 → 应用服务器 → 文件服务器”为例：第一跳认证成功后，如果安全上下文允许[本地模拟（Impersonation）](https://learn.microsoft.com/en-us/windows/win32/secauthz/impersonation-levels)，应用服务器可以在本机按用户身份访问资源；但这不会自动给它可用于第二跳的用户凭据。应用服务器若再去访问另一台机器上的共享文件，就不能凭第一跳的成功结果继续以该用户身份登录。这就是双跳问题（Double-hop Problem）。

如果后端只需信任应用本身，应用可按其服务身份访问后端，后端看到的是应用的身份，不是最终用户。只有业务确实要求后端按最终用户的身份授权时，才需要设计适当的委派机制，并限定委派范围。第 14 章会介绍 Kerberos 如何处理这种需求。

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
-LogonProvider WinNT50 -User "Administrator" -Domain "GRAPHITE" -SecurePassword $password
PS> $credout = Invoke-NtToken $new_token {
    New-LsaCredentialHandle -Package "NTLM" -UseFlag Outbound
}
```


*代码清单 13-13：使用 NewCredentials 令牌创建凭据句柄*

在这里，我们通过使用 `Get-NtToken` 命令生成一个 `NewCredentials` 类型的令牌来创建凭据句柄，然后在调用 `New-LsaCredentialHandle` 时模拟该令牌。命令显式指定 `-LogonProvider WinNT50`，因为底层 Win32 `LogonUserW` 只允许 `LOGON32_LOGON_NEW_CREDENTIALS` 与 `LOGON32_PROVIDER_WINNT50` 配合；若省略此参数，cmdlet 默认使用 `LOGON32_PROVIDER_DEFAULT`，这不符合该登录类型的 API 要求。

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

#### 活动服务器质询

最简单的一种 NTLM 中继方式，是将身份验证中继回受害者自己的计算机。例如在图 13-3 中，HTTP 客户端和 SMB 服务器可能运行在同一台 Windows 计算机上。如果该计算机同时充当客户端和服务器，那么被中继的凭据就可能在本机上被接受。

为缓解这种攻击，Windows 会维护一张当前活动服务器质询表。如果 CHALLENGE 令牌中的质询值是由同一台计算机发出的，系统就会拒绝生成相应的 AUTHENTICATE 令牌。

两台不同计算机生成相同质询值的概率很低。由于服务器质询是随机生成的 8 字节值，这种情况通常很少发生。

#### 签名与密封

另一种防御 NTLM 中继攻击的方式，是让承载 NTLM 身份验证的外层协议（例如 SMB）与 NTLM 身份验证过程建立密码学关联。这样，攻击者就无法只转发身份验证令牌，而不掌握用户凭据所保护的密钥材料。

SSPI API 和 NTLM 支持在 AUTHENTICATE 令牌中包含一个随机生成的会话密钥，该密钥由用户密码派生的密钥加密。随后，可以使用该会话密钥生成消息完整性代码（Message Integrity Code，MIC），这种操作称为*签名（Signing）*。外层协议可以通过 SSPI 的 `MakeSignature` API 生成签名，并使用 `VerifySignature` API 验证签名。

同一个会话密钥还可以用于加密和解密任意数据，这种操作称为*密封（Sealing）*。相应的 SSPI API 是 `EncryptMessage` 和 `DecryptMessage`。由于攻击者无法在不知道用户密码的情况下解密会话密钥，因此无法为中继连接生成有效的签名或加密数据。

创建客户端或服务器上下文时，可以通过 `RequestAttribute` 参数请求会话密钥，并指定 `Confidentiality` 或 `Integrity` 标志。例如，下面的命令在创建客户端上下文时请求完整性保护：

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

输出显示，启用签名或密封会使 NTLM 流程发生两个重要变化。首先，AUTHENTICATE 令牌中会设置 NTLM 的 `KeyExchange` 标志❶，表示客户端已经生成会话密钥。令牌中还会设置 `Signing` 标志，向服务器表明客户端希望使用会话密钥保护消息完整性。如果请求的是 `Confidentiality`，则 AUTHENTICATE 令牌会同时设置 `Signing` 和 `Sealing` 标志。

当其中任一标志被设置时，NTLMv2 质询响应中都会包含一个由客户端生成、经过加密的会话密钥❷。该密钥用于后续的签名和加密操作。它使用 RC4 加密算法加密，密钥则由用户哈希和 NT 响应派生。

如果此时再验证 MIC，会发现计算结果不再与 AUTHENTICATE 令牌中的 MIC 匹配。这是因为在加密会话密钥可用时，系统会使用它，而不是基础会话密钥。要修正第 13-9 代码清单中的 `Get-Mic` 函数，需要加入以下代码：

~~~
$session_key = Get-Md5Hmac -Key $Key -Data $Proof
if ($authToken.EncryptedSessionKey.Count -gt 0) {
    $session_key = Unprotect-RC4 -Key $session_key
-Data $AuthToken.EncryptedSessionKey
}
~~~

*代码清单 13-15：修改 Get-Mic 函数，在计算 MIC 前解密会话密钥*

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

用于签名和密封的 RC4 算法存在多项弱点，本书不在此展开。不过，这种机制仍能在一定程度上缓解 NTLM 中继攻击，并在没有其他密钥交换机制的情况下，为外层网络协议提供基本的完整性和机密性保护。

SMB 支持基于身份验证过程生成的签名和加密密钥。不过，由于 RC4 存在弱点，SMB 并不使用 `MakeSignature` 或 `EncryptMessage` API，而是通过 SSPI 的 `QueryContextAttribute` API 提取解密后的会话密钥，再使用自己的加密和完整性检查算法。可以通过客户端或服务器身份验证上下文的 `SessionKey` 属性查询会话密钥，如代码清单 13-17 所示。

~~~
PS> $server.SessionKey | Out-HexDump
F3 FA 3A E0 8D F7 EE 34 75 C5 00 9F BF 77 0E E1
PS> $client.SessionKey | Out-HexDump
F3 FA 3A E0 8D F7 EE 34 75 C5 00 9F BF 77 0E E1
~~~

*代码清单 13-17：提取身份验证上下文的会话密钥*

#### 目标名称

缓解 NTLM 中继攻击的另一种方法，是在 AUTHENTICATE 令牌中加入目标名称，明确指出本次 NTLM 身份验证原本要连接的服务。由于 AUTHENTICATE 令牌受到 MIC 保护，而 MIC 的密钥材料源自用户凭据，因此攻击者很难篡改这个目标名称。

回到前面的中继场景。如果客户端启用了目标名称保护，它可能会将目标名称设置为 *HTTP/attacker.domain.local*。其中，*HTTP* 表示请求的服务类型，*attacker.domain.local* 则表示客户端正在连接的服务器地址。攻击者即使将 AUTHENTICATE 令牌转发给 SMB 服务器，服务器实际提供的服务类型是 *CIFS*，主机名又是 *fileserver.domain.local*，因此目标名称不匹配，身份验证就会失败。

创建客户端身份验证上下文时，可以通过 `Target` 参数指定目标名称：

~~~
PS> $client = New-LsaClientContext -CredHandle $credout -Target "HTTP/localhost"
~~~

目标名称本身可以是任意字符串，但其中的服务类型和网络地址必须符合实际目标。例如，单独使用 *BLAH* 不会被拒绝；但使用 *BLAH/microsoft.com* 时，如果当前服务器并不位于 *microsoft.com*，该名称就会被拒绝。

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

目标名称保护只有在客户端和服务器主动启用时才会生效。默认情况下，客户端不会设置目标名称，SMB 服务器也不会要求客户端提供该值。此外，攻击者还可能通过污染客户端 DNS 缓存或其他本地网络攻击，劫持服务器 IP 地址，从而使目标名称检查无法达到预期效果。

#### 通道绑定

针对 NTLM 中继的最后一种保护机制是*通道绑定（Channel Binding）*，Microsoft 也将其称为*扩展保护身份验证（Extended Protection for Authentication，EPA）*。通道绑定会在 NTLMv2 AUTHENTICATE 令牌中加入一个额外值，并通过 MIC 保护该值，防止其在传输过程中被篡改。

与目标名称不同，通道绑定使用的不是任意字符串，而是与外层网络协议属性相关的二进制数据。一个常见应用场景是传输层安全协议（Transport Layer Security，TLS）。TLS 可以为其他流式协议提供加密和身份验证保护，防止网络观察者读取通信内容，也能检测数据是否遭到篡改。例如，HTTPS 就是通过 TLS 保护 HTTP。

在 TLS 通信中，客户端和服务器可以将 TLS 服务器的 X.509 证书作为通道绑定数据。TLS 首先验证证书，确认连接的确指向预期服务器，然后将 NTLM 身份验证绑定到该 TLS 通道。如果攻击者将 TLS 连接重定向到自己控制的服务器，该服务器提供的证书就会不同，生成的通道绑定值也会随之不同。

要启用通道绑定，需要在客户端和服务器身份验证上下文中指定 `ChannelBinding` 参数：

~~~
PS> $client = New-LsaClientContext -CredHandle $credout -ChannelBinding @(1, 2, 3)
PS> $server = New-LsaServerContext -CredHandle $credin -ChannelBinding @(1, 2, 3)
~~~

再次运行 NTLM 身份验证后，通道绑定值就不再全为零，而会出现类似下面的值：

~~~
ChannelBinding - BAD4B8274DC394EDC375CA8ABF2D2AEE
~~~

`ChannelBinding` 值是 `SEC_CHANNEL_BINDINGS` 结构的 MD5 哈希。该结构包含传递给身份验证上下文的通道绑定数据。只要输入数据相同，计算得到的哈希值就应保持一致。对于 PowerShell 模块中使用的实现，可以运行代码清单 13-18 中的函数计算该哈希：

~~~
PS> function Get-BindingHash {
    Param(
         [byte[]]$ChannelBinding
    )
    $stm = [System.IO.MemoryStream]::new()
    $writer = [System.IO.BinaryWriter]::new($stm)
    $writer.Write(0) # dwInitiatorAddrType
    $writer.Write(0) # cbInitiatorLength
    $writer.Write(0) # dwAcceptorAddrType
    $writer.Write(0) # cbAcceptorLength
    $writer.Write($ChannelBinding.Count) # cbApplicationDataLength
    $writer.Write($ChannelBinding) # Application Data
    [System.Security.Cryptography.MD5Cng]::new().ComputeHash($stm.ToArray())
}
PS> Get-BindingHash -ChannelBinding @(1, 2, 3) | Out-HexDump
BA D4 B8 27 4D C3 94 ED C3 75 CA 8A BF 2D 2A EE
~~~

*代码清单 13-18：计算通道绑定哈希*

与目标名称保护一样，通道绑定也需要由系统主动启用。如果服务器没有指定通道绑定数据，AUTHENTICATE 令牌中的通道绑定哈希就不会被检查。只有在服务器指定了通道绑定数据，而客户端提供的哈希与之不匹配时，身份验证才会失败。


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

本章以 NTLM 为例，说明 Windows 如何在网络上确认来访者的身份。阅读示例时，先分清传输的认证消息与认证完成后建立的安全上下文：前者由客户端和服务端交换，后者留在参与通信的系统上。`Format-LsaAuthToken` 示例用于观察认证消息，不是查看 Windows 访问令牌。

判断一次登录由谁验证，要看账户归谁管理：本地账户由目标计算机验证，域成员服务器则通常请域控制器验证域账户。无论由谁验证，目标服务仍要判断用户是否有权访问资源。第一跳登录成功也不等于目标服务得到了代表用户访问另一台服务器的能力。

本章讨论了 NTLM 中继风险，以及 Windows 如何通过活动服务器质询检查、通道绑定等措施缓解风险。身份验证、消息完整性和消息保密是不同的目标：后两者分别由签名和加密提供，是否实际使用取决于协议和应用的配置。

下一章转向 Kerberos：先认识由谁签发票据、由谁验证票据，再看票据如何建立服务端的安全上下文。

## 14. Kerberos

Windows 2000 开始在 AD 域中使用 Kerberos 作为主要的域身份验证机制。Netlogon 继续承担机器安全通道、传递认证等职责，并未被 Kerberos 取代。第 12 章讨论交互式登录，第 13 章讨论网络身份验证；本章把两者接起来，说明用户如何获得域凭据，以及随后如何向网络服务证明身份。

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

认证服务根据请求中的用户名和领域，从密钥数据库中查找对应的共享密钥，再尝试解密预身份验证数据❸。KDC 验证密文、时间戳及适用账户策略，从而确认请求方掌握正确的长期密钥。普通场景中该密钥由客户端和 KDC 掌握。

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

TGS 还会检查认证器中的时间戳是否足够新。通常，如果时间戳早于五分钟，TGS 就会拒绝请求。因此，客户端和服务器之间保持时间同步对 Kerberos 身份验证至关重要。接收方还需按协议和实现进行重放检测。认证器的序列号是可选字段，并非每张票据必有的唯一编号，也不是重放检测的唯一依据。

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

随后，TGS 使用本域 krbtgt 长期密钥打开 TGT，从中恢复 TGT 会话密钥，再验证认证器及请求绑定信息。这个阶段不必使用用户账户长期密钥。验证该值后，TGS查找目标SPN的共享加密密钥。如果SPN不存在或用户无权使用该服务，它将返回错误，LSA将向调用者报告该错误。如果一切正常，TGS将生成包含新票据的TGS-REP消息，并将其返回给客户端的LSA❸。

与原始TGT一样，TGS使用客户端不应访问的密钥加密票据。但是，它使用TGT的会话密钥加密额外的加密值，LSA可以解密该值。此加密值包含与服务通信的会话密钥。LSA获取票据并生成一个使用服务会话密钥加密的验证器，然后将票据和验证器打包到*身份验证协议请求（AP-REQ）*消息中。此消息的结构与TGS-REQ消息基本相同，但请求发送给服务而非TGS。

LSA 将 AP-REQ 返回给用户 ❹。此时，客户端应用程序重新获得认证过程的控制权，可以将 AP-REQ 封装到网络协议中并传输给服务器 ❺。服务器提取 AP-REQ，并通过 `AcceptSecurityContext` API 将其传递给自己的 LSA ❻。

服务端 Kerberos 安全包需要能够取得目标 SPN 对应的服务账户长期密钥。使用计算机账户身份的 SMB 等服务通常由系统安全上下文管理对应密钥，不代表应用直接读取计算机明文密码。若服务使用专用域账户或托管服务账户，SPN 应与实际接受票据的服务身份一致。

服务端解密票据，验证认证器及适用的 PAC 完整性与签发验证要求后，LSA 可依据 PAC 和本地策略建立安全上下文。PAC 验证要求取决于版本、服务类型和协议规则，不能简单假定某类服务总是跳过验证。若安全上下文支持模拟，网络服务可利用生成的令牌模拟客户端 ❼。

图 14-5 中的最后一步是可选的。默认情况下，服务器无需向客户端返回任何内容即可完成认证；它已拥有解密票据并让服务访问用户身份所需的一切。然而，您可能希望确保正在通信的服务器知道票据的密钥，而非冒名顶替。服务器证明自己知道加密密钥的一种方式是使用票据的会话密钥加密或签名某些内容，并将其返回给客户端。我们将这种做法称为*相互认证*。

Kerberos 使用*认证协议应答（AP-REP）*消息将此加密值发送回客户端 ❽。AP-REP 加密部分包含与客户端认证器对应的时间戳及微秒字段，并可包含子会话密钥和序列号。该部分由票据会话密钥保护。客户端验证关联信息，确认对端掌握相应会话密钥，从而完成相互认证。

银票与 Kerberoasting

银票是一种比金票更受限的伪造票据类型，但可能更容易获取。此攻击使用服务的共享加密密钥（而非 krbtgt 密钥）来为服务伪造票据，而无需向域控制器请求。票据的内容（包括 PAC）可以模拟任何域用户，包括特权用户。请注意，这种 PAC 修改仅在服务器不通过 KDC 验证 PAC 时才有效。当服务器以特权用户（如 SYSTEM）身份运行时，通常不会启用此验证。

攻击者如何获取服务的共享加密密钥？他们可能先前已入侵服务器并从 LSA 中提取了服务密钥。如果密钥未更改，则可能导致服务的长期受损。另一种方法是暴力破解用于派生加密密钥的密码。如果攻击者能猜出密码，他们可以加密服务票据并检查服务是否接受它。

一种更高效的攻击称为 Kerberoasting，它利用了从 TGS 请求的服务票据已使用服务密钥加密这一事实。攻击者可以为其目标请求服务票据，然后使用返回的信息对密码发起离线暴力破解攻击。我们将在本章的实战示例中介绍 Kerberoasting 的一个案例。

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

**与 Active Directory 教材的分工**：本章从 Windows 身份验证实现角度解释 Kerberos 凭据如何进入登录会话、SSPI 如何处理网络认证，以及 PAC 如何参与 Windows 安全上下文建立。若重点是 AD DS 中 PAC 的目录数据来源、PAC 缓冲区语义、签名规则、跨域 SID Filtering、资源域组扩展和 KDC 委派策略，请参见《Active Directory》第 2 卷《DNS、域控与安全协议》第 10 章。两处内容互为补充：AD 卷解释域协议与目录行为，本卷解释 Windows 如何消费这些凭据和授权数据。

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

一种方法是指定一个 SPN，使得 TGS 使用我们自己的密码。然后，我们可以根据我们控制的账户密码派生加密密钥来解密票据。您可以使用 `setspn` 工具或 `Set-ADUser` PowerShell 命令为用户账户添加 SPN。这需要以域管理员身份执行；否则，您将没有必要的 Active Directory 访问权限来进行配置。以下命令创建专用服务账户 *svc_web*，并将 SPN `HTTP/graphite` 注册到该账户。客户端用户 *alice* 与承载 HTTP 服务 SPN 的服务账户由此分离：


```
PS> $svcPassword = ConvertTo-SecureString "SvcWebPassw0rd" -AsPlainText -Force
PS> New-ADUser -Name "svc_web" -SamAccountName "svc_web" -AccountPassword $svcPassword -Enabled $true
PS> Set-ADUser -Identity svc_web -ServicePrincipalNames @{Add="HTTP/graphite"}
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
PS> $key = Get-KerberosKey -Password "SvcWebPassw0rd" -KeyType ARCFOUR_HMAC_MD5
-NameType SRV_INST -Principal "HTTP/graphite@mineral.local"
PS> $key.Key | Out-HexDump
C0 12 36 B2 39 0B 9E 82 EE FD 6E 8E 57 E5 1C E1
```


*代码清单 14-7：为 SPN 生成 RC4 Kerberos 密钥*

请注意，必须使用 SPN 所属服务账户 *svc_web* 的有效密码生成票据解密密钥；本例使用 `SvcWebPassw0rd`。客户端身份仍由票据中的 Client Name 字段单独表示。

生成 AES 密钥

从密码生成 RC4 密钥很容易，因为最终密钥不依赖其他信息。然而，这种设计导致了一些有趣的问题：例如，如果两个账户共享相同的密码，它们可以解密彼此的票据。此外，PowerShell 模块中的解密实现可以在主体不正确或密钥编号不匹配的情况下暴力破解密钥。

然而，AES 密钥则是另一回事。AES 使用基于密码的密钥派生函数 2（PBKDFv2）算法，根据密码计算一个中间密钥，然后使用此密钥生成最终密钥。PBKDFv2 需要三个值来生成中间密钥：密码、一个使密钥更难暴力破解的盐值，以及生成算法应执行的迭代次数。

默认情况下，该算法使用 4,096 次迭代，并通过将领域的大写形式与客户端名称连接来从主体名称派生盐值。例如，`svc_web@mineral.local` 将创建盐值 `MINERAL.LOCALsvc_web`，而我们使用的 SPN `HOST/graphite@mineral.local` 将生成 `MINERAL.LOCALhostgraphite`。仅使用 SPN 来派生密钥将产生错误的结果，因此在调用 `Get-KerberosKey` 时，您应明确指定盐值，如下所示：


```
PS> $aes_key = Get-KerberosKey -Password "SvcWebPassw0rd"
-KeyType AES256_CTS_HMAC_SHA1_96 -NameType SRV_INST
-Principal "HTTP/graphite@mineral.local" -Salt "MINERAL.LOCALsvc_web"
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
| 校验与签名信息 | 用于按相应协议规则检查授权数据完整性及签发来源 |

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

下面分别介绍这些委派类型的工作方式和区别。修改传统委派设置时，请求者必须在处理 LDAP 请求的域控制器上具有 `SeEnableDelegationPrivilege`，并且对目标账户的相关属性具有写入权限。域管理员默认拥有这些权限；通过委派同时获得用户权利和对象写入权限的管理账户也可以执行。`SeEnableDelegationPrivilege` 不会代替对象 DACL。RBCD 则通过修改资源账户上的 `msDS-AllowedToActOnBehalfOfOtherIdentity` 安全描述符配置，所需权限应按该属性的目录访问控制规则判断。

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

由于委派 TGT 是通过 AP-REQ 发送的，因此可以使用 PowerShell 检查本地身份验证过程中是否发生了委派。首先，将 `HTTP/graphite` SPN 注册在前端服务账户 *svc_web* 上。下面的示例以 *Alice* 作为客户端用户，以 *svc_web* 作为 HTTP 服务身份；随后为服务账户启用不受约束的委派。可以通过图形界面完成，也可以在域控制器上使用具有 `SeEnableDelegationPrivilege` 和相应对象写入权限的账户运行以下命令：

~~~
PS> Set-ADAccountControl -Identity svc_web -TrustedForDelegation $true
~~~

可以使用 `Get-ADUser` 或 `Get-ADComputer`（具体取决于账户类型）验证委派是否已启用，如代码清单 14-17 所示。

~~~
PS> Get-ADUser -Identity svc_web -Properties TrustedForDelegation |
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
PS> $key = Get-KerberosKey -Password "SvcWebPassw0rd" -KeyType ARCFOUR_HMAC_MD5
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

TGS 会检查请求。如果用户的服务票据设置了 `Forwardable` 标志，并且目标数据库服务位于发起请求的账户所配置的允许服务列表中，TGS 就会使用用户面向 HTTP 服务的票据，生成面向数据库服务的新票据❹。HTTP 服务随后可以像平常一样，将新票据及相关信息打包到 AP-REQ 中，并发送给数据库服务❺。

客户端不会向 S4U2Proxy 单独发送“允许委派”的请求，但 KDC 仍会检查证据票据是否带有 `Forwardable` 标志，以及用户账户是否禁止委派。`AccountNotDelegated` 和 Protected Users 等限制会阻止用户身份进入委派流程。

账户允许委派到的 SPN 列表保存在 Active Directory 用户或计算机对象的 `msDS-AllowedToDelegateTo` 属性中。可以使用 PowerShell 的 `Set-ADUser` 或 `Set-ADComputer` 命令设置该属性。代码清单 14-21 展示了如何向前端服务账户 *svc_web* 添加一个允许委派的 SPN。

~~~
PS> $spns = @{'msDS-AllowedToDelegateTo'=@('CIFS/graphite')}
PS> Set-ADUser -Identity svc_web -Add $spns
~~~

*代码清单 14-21：为 svc_web 服务账户添加 msDS-AllowedToDelegateTo 条目*

可以使用 `Get-ADUser` 或 `Get-ADComputer` 查询该 SPN 列表，如代码清单 14-22 所示。

~~~
PS> Get-ADUser -Identity svc_web -Properties 'msDS-AllowedToDelegateTo' |
Select-Object -Property 'msDS-AllowedToDelegateTo'
msDS-AllowedToDelegateTo
------------------------
{CIFS/graphite}
~~~

*代码清单 14-22：查询 msDS-AllowedToDelegateTo 属性*

在本例中，输出确认前端服务账户 *svc_web* 可以委派到 `CIFS/graphite` 服务。

##### 协议转换委派

并非所有环境都能使用端到端的 Kerberos 身份验证。例如，用户可能从公共网络访问 HTTP 服务，无法直接向 KDC 请求服务票据。这种情况下，前端可以先使用表单登录、客户端证书或 NTLM 等方式验证用户，再通过 S4U2Self 取得一张面向自身、表达该用户身份的 Kerberos 服务票据。协议转换委派的完整后端访问还需要 S4U2Proxy 和相应委派策略；S4U2Self 本身不等于后端委派。

S4U2Self 是一次由前端服务发起、与 KDC 进行的 TGS 交换。服务使用自己的 TGT 证明服务身份，并在请求中指定已经通过第一跳身份验证的用户。KDC 返回面向该服务自身的服务票据，其中客户端主体和 PAC 对应被代表的用户。服务可以解密该票据并读取用户授权数据，以便在本机执行访问控制判断。S4U2Self 票据是 Kerberos 凭据，不是 Windows 访问令牌，也不会仅因票据签发而自动创建本机登录会话。

图 14-10 展示了协议转换委派的主要流程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-10.webp)

图 14-10：使用协议转换的受约束委派概览

首先，用户向 HTTP 服务发出请求并提供身份验证凭据❶。HTTP 服务必须先独立验证这些凭据，再将已验证的用户映射到域账户。随后，前端使用自己的 TGT 向 KDC 发起 S4U2Self 请求，取得面向自身、包含该用户授权数据的服务票据❷。该票据供前端本机使用，并可作为后续 S4U2Proxy 的证据票据。

如果应用还需要本机 Windows 访问令牌，可以通过 LSA 的 S4U 登录路径创建登录会话。调用 `LsaLogonUser` 时使用 Kerberos 身份验证包和 `KERB_S4U_LOGON` 结构；调用者必须是域账户（域成员计算机上的 `LOCAL_SYSTEM` 也符合这一条件），并且必须能够读取被代表用户的组成员信息。若调用者请求模拟令牌，还必须在本机启用 `SeTcbPrivilege`；没有该特权时，LSA 返回身份级别令牌。`SeTcbPrivilege` 控制的是本机 LSA 是否允许调用者取得模拟令牌，不控制 KDC 是否签发可转发的 S4U2Self 票据。对于约束委派，如果第一跳已经通过 Kerberos、NTLM、安全通道或 Digest 等 LSA 模式身份验证包建立了可用的用户上下文，服务不必为了执行 S4U2Proxy 再次调用 `LsaLogonUser`；只有需要单独创建 S4U 登录会话和令牌时，才使用这条路径。调用参数、令牌类型和权限要求见 [Microsoft：LsaLogonUser](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-lsalogonuser) 与 [Microsoft：KERB_S4U_LOGON](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ns-ntsecapi-kerb_s4u_logon)。

代码清单 14-24 展示了当前以服务账户 *svc_web* 运行时，如何通过 LSA 为用户 *bob* 请求 S4U 令牌。

~~~
PS> Show-NtTokenEffective
MINERAL\svc_web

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

*代码清单 14-24：以普通服务账户请求 S4U 登录令牌*

这里使用带有 `S4U` 参数的 `Get-NtToken` 命令为 *bob* 请求令牌❶。该调用不需要提供 *bob* 的密码。格式化令牌后，可以确认它代表的是 *bob*❷。示例中的模拟级别为 `Identification`❸，说明令牌可用于查询身份和执行相应的身份检查，但不能用于代表该用户访问受保护资源。

若服务需要使用该令牌模拟用户访问本机资源，调用 `LsaLogonUser` 的服务账户必须在本机拥有 `SeTcbPrivilege`，并请求模拟令牌。该权限属于本机安全策略；默认情况下通常授予 `LOCAL_SYSTEM`。这项本机特权与域账户的 `TrustedToAuthForDelegation` 标志是两个独立控制点。

`TrustedToAuthForDelegation` 对应 `userAccountControl` 中的 `TRUSTED_TO_AUTH_FOR_DELEGATION`（`0x01000000`）。它控制 KDC 是否在该服务的 S4U2Self 服务票据中设置 `FORWARDABLE` 标志。传统 KCD 使用 S4U2Self 进行协议转换时，需要可转发的证据票据，因此前端服务账户必须启用该标志。它不会授予服务本机的 `SeTcbPrivilege`，也不会单独创建模拟令牌。如果服务以 `LOCAL_SYSTEM` 运行，Kerberos 网络身份通常是域成员计算机账户；此时应在对应计算机账户上配置该 UAC 标志，而不是把它设置在无关的最终用户账户上。

可以使用 Active Directory PowerShell 为前端服务账户启用该标志。此操作需要在处理请求的域控制器上具有 `SeEnableDelegationPrivilege`，并且对服务账户的 `userAccountControl` 具有写入权限：

~~~
PS> Set-ADAccountControl -Identity svc_web -TrustedToAuthForDelegation $true
PS> Get-ADUser -Identity svc_web -Properties TrustedToAuthForDelegation |
    Select-Object TrustedToAuthForDelegation
TrustedToAuthForDelegation
--------------------------
                      True
~~~

如果服务账户运行在计算机账户上，应使用 `Set-ADComputer` 管理对应的计算机对象。

S4U2Self 的请求还包含用于声明目标用户身份的 padata。当前 MS-SFU 规范定义 `PA-S4U-X509-USER`（类型 130）和旧式 `PA-FOR-USER`（类型 129）。客户端的 `PhaseOutOldStyleS4U` 设置为 TRUE 时，必须只发送 `PA-S4U-X509-USER`；MS-SFU 26.0 的产品行为说明指出，尚未安装 CVE-2026-20849 更新的 Windows 10 及更高版本客户端和 Windows Server 2008 及更高版本客户端仍将该设置置为 FALSE。该设置决定客户端如何构造 S4U2Self 请求，不等同于 KDC 对请求的授权判断。padata 的编码、校验和及跨 Realm Referral 细节见《Active Directory》第2卷第10章；客户端对旧式请求的版本行为还可参见 [MS-WINPROTLP：S4U 请求行为更新](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-winprotlp/e168a474-7de2-421c-b460-91adf87692a3)。这些客户端编码选择不改变本节介绍的 `FORWARDABLE`、本机令牌和委派授权边界。请求类型的选择规则见 [MS-SFU：When to Use Each padata Type](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/def5e449-f5b1-44d1-acca-1abc83285533)；KDC 对 S4U2Self 票据标志和 PAC 身份断言 SID 的处理见 [MS-SFU：KDC Replies with Service Ticket](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/ad98268b-f75b-42c3-b09b-959282770642)。

###### S4U2Proxy 请求与 KDC 检查

S4U2Proxy 使用标准的 Kerberos TGS-REQ / TGS-REP 消息，但请求中还要携带能够证明用户身份的证据票据。前端服务使用自己的 TGT 证明服务身份，并在 TGS-REQ 中提供以下信息：

| 请求字段 | 作用 |
| --- | --- |
| `additional-tickets` | 携带用户面向前端服务自身的证据票据。 |
| `CNAME-IN-ADDL-TKT` | 指示 KDC 从附加票据中取得被代表用户的客户端身份。 |
| `sname` / Realm | 指定要访问的后端服务 SPN 及其领域。 |
| `PA-PAC-OPTIONS` | 使用 RBCD 时携带资源型委派标志，使 KDC 进入资源端授权路径。 |

KDC 验证前端服务 TGT 和证据票据后，依据适用委派策略检查前端主体是否可以代表该用户访问目标服务。传统 KCD 检查前端账户的 `msDS-AllowedToDelegateTo` 目标 SPN 列表；RBCD 则检查后端资源账户的 `msDS-AllowedToActOnBehalfOfOtherIdentity` 安全描述符。无论采用哪种策略，证据票据的可转发性和用户的禁止委派状态仍然有效。

请求成功时，KDC 返回面向后端服务的服务票据。票据中的客户端身份是被代表的用户，而不是前端服务账户；PAC 可以包含 `S4U_DELEGATION_INFO`，记录目标服务和经过的服务。前端将新票据放入 AP-REQ 后，后端服务便可以按用户身份完成 Kerberos 身份验证。后端是否允许该用户读取数据库、访问文件或执行管理操作，仍由后端自己的授权规则决定。S4U2Proxy 的请求和授权处理见 [MS-SFU：S4U2Proxy](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/bde93b0e-f3c9-4ddf-9f44-e1453be7af5a)。

##### 基于资源的委派

基于资源的约束委派（Resource-Based Constrained Delegation，RBCD）从 Windows Server 2012 开始引入。传统 KCD 将允许访问的后端 SPN 列表配置在前端服务账户上；RBCD 则把信任策略放到后端资源账户，由资源所有者决定哪些前端服务主体可以代表用户向该资源进行身份验证。两者使用的仍是 S4U2Proxy 票据交换，区别在于 KDC 从哪里读取委派策略。

RBCD 由后端服务账户上的 `msDS-AllowedToActOnBehalfOfOtherIdentity` 属性控制。该属性保存一个安全描述符，其中的 ACE 指定获准代表用户访问该资源的前端服务主体。目标账户必须是实际拥有后端 SPN 的账户：如果 SPN 注册在服务用户账户上，就配置该用户对象；如果服务以 `Local System` 或 `Network Service` 运行，网络身份通常是后端计算机账户，就应配置该计算机对象。

可以使用 Active Directory PowerShell 的 `PrincipalsAllowedToDelegateToAccount` 参数配置该安全描述符。下面的示例中，前端服务账户为 *svc_web*，后端 SQL 服务账户为 *sqlserver*；其 SPN `MSSQLSvc/topaz.mineral.local:1433` 注册在用户对象 *sqlserver* 上。

~~~
PS> Set-ADUser -Identity sqlserver `
    -PrincipalsAllowedToDelegateToAccount (Get-ADUser svc_web)

PS> Get-ADUser -Identity sqlserver -Properties PrincipalsAllowedToDelegateToAccount |
    Select-Object PrincipalsAllowedToDelegateToAccount
PrincipalsAllowedToDelegateToAccount
------------------------------------
{CN=svc_web,CN=Users,DC=mineral,DC=local}

PS> $name = "msDS-AllowedToActOnBehalfOfOtherIdentity"
PS> (Get-ADUser -Identity sqlserver -Properties $name)[$name] |
    ConvertTo-NtSecurityDescriptor | Format-NtSecurityDescriptor -Summary
<Owner> : BUILTIN\Administrators
<DACL>
MINERAL\svc_web: (Allowed)(None)(Full Access)
~~~

*代码清单 14-25：在后端服务账户上设置基于资源的委派*

这里的 *svc_web* 是被允许代表用户访问后端的前端服务主体，*sqlserver* 是提供 SQL 服务的资源用户账户。查询结果显示目标账户的 `PrincipalsAllowedToDelegateToAccount` 配置❶；进一步读取 `msDS-AllowedToActOnBehalfOfOtherIdentity` 并格式化后，可以看到 DACL 中针对 *MINERAL\svc_web* 的授权 ACE❷。该属性是安全描述符，不是 SPN 列表。配置者必须具有修改资源账户上该属性安全描述符的目录权限。

RBCD 的资源端授权不要求前端账户必须设置 `TRUSTED_TO_AUTH_FOR_DELEGATION`；但这不表示 S4U2Proxy 可以忽略证据票据的 `FORWARDABLE` 标志。RBCD 与传统 KCD 的区别在于 KDC 使用资源账户上的安全描述符判断前端主体是否获准，而不是在于绕过当前 KDC 对证据票据的可转发性检查。

###### 证据票据的 FORWARDABLE 条件

S4U2Proxy 请求必须附带一张代表用户、面向前端服务自身的证据票据。当前 Windows KDC 的处理还要求这张证据票据带有 `FORWARDABLE` 标志。证据票据可以来自两个来源：

- **第一跳使用 Kerberos**：客户端向前端服务提交 Kerberos 服务票据。该票据必须可转发；用户账户的禁止委派设置会影响 KDC 是否签发可转发票据。
- **第一跳使用其他身份验证协议**：前端通过 S4U2Self 向 KDC 获取用户证据票据。KDC 是否在该票据上设置 `FORWARDABLE`，由前端服务账户的 `TRUSTED_TO_AUTH_FOR_DELEGATION` 标志控制。

因此，RBCD 的资源端授权不以 `TRUSTED_TO_AUTH_FOR_DELEGATION` 为条件，但当 RBCD 使用 S4U2Self 进行协议转换时，现代 KDC 仍要求证据票据可转发。此时，前端服务账户需要该 UAC 标志才能取得可转发的 S4U2Self 票据。若前端直接使用客户端提供的可转发 Kerberos 服务票据，则不需要依靠该标志生成证据票据。

RBCD 的资源端安全描述符检查本身不定义证据票据的可转发性；在 `NonForwardableDelegation` 强制检查关闭的旧式兼容行为中，Windows KDC 可以继续处理某些非可转发的 S4U2Self 证据票据，但仍须检查用户的禁止委派状态和资源端安全描述符。CVE-2020-16996 更新为域控制器增加了 `NonForwardableDelegation` 强制检查；在更新后的 Windows Server 2012 及更高版本域控制器上，除非管理员显式禁用该检查，KDC 会拒绝非 `FORWARDABLE` 的 S4U2Proxy 证据票据，并返回 `KRB-ERR-BADOPTION` 与 `STATUS_ACCOUNT_RESTRICTION`。因此，不能把旧版 RBCD 的非可转发票据兼容行为当作当前通用规则。所有域控制器应保持一致更新和强制模式；具体版本与注册表兼容行为见《Active Directory》第2卷第10章、[Microsoft KB4577252：CVE-2020-16996 的 RBCD / Protected Users 保护部署](https://support.microsoft.com/en-us/servicing/os/windows-server/2020/12/kb4577252-managing-deployment-of-rbcd-protected-user-changes-for-cve-2020-16996) 及 [MS-SFU：Appendix A Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/a47e0084-d6c3-40ba-8c3c-f1eeb3d85ecf)。

`AccountNotDelegated`（`USER_NOT_DELEGATED`）和 Protected Users 组成员资格仍然限制用户身份被委派。RBCD 的资源端 ACE 不会覆盖用户的禁止委派状态；在当前强制检查下，如果用户只能获得非可转发证据票据，KDC 就不会签发后端服务票据。

###### PAC 中的身份断言与委派审计信息

S4U 票据中的 PAC 不仅携带用户授权数据，还可以标记用户身份由谁提出。Windows 使用两个特殊 SID 表达身份断言来源：

| SID | 名称 | 含义 |
| --- | --- | --- |
| `S-1-18-1` | `AUTHENTICATION_AUTHORITY_ASSERTED_IDENTITY` | 身份由认证机构根据用户凭据验证结果进行断言。 |
| `S-1-18-2` | `SERVICE_ASSERTED_IDENTITY` | 身份由服务主体通过 S4U 等机制代表用户进行断言。 |

在 S4U2Self 生成的用户服务票据中，KDC 不得在 PAC 的 `KERB_VALIDATION_INFO.ExtraSids` 中加入 `AUTHENTICATION_AUTHORITY_ASSERTED_IDENTITY`（`S-1-18-1`），并应加入 `SERVICE_ASSERTED_IDENTITY`（`S-1-18-2`）。这表示本次票据中的用户身份由服务主体提出，而不是用户在这次 Kerberos 请求中直接向 KDC 证明了自己的凭据。这两个 SID 表示身份断言来源，不是普通组成员关系，也不能单独用来判断是否已经执行 S4U2Proxy。

PAC 还可以包含 `S4U_DELEGATION_INFO` 结构，用于记录委派路径。它包含：

- `S4U2proxyTarget`：本次 S4U2Proxy 所指向的目标服务主体。
- `S4UTransitedServices`：本次客户端身份在委派过程中经过的服务列表。

这些信息有助于后端审计委派路径，也可以帮助服务判断当前票据是否由其他服务代表客户端取得。它们是 PAC 中的委派信息，不应被误认为用户的普通组成员关系。

###### 委派的安全边界

S4U2Self 和 S4U2Proxy 不是普通的服务登录功能。允许某个服务调用 S4U2Proxy，意味着该服务在 KDC 策略允许的范围内能够代表用户访问其他服务。Microsoft 的协议安全说明指出，允许调用 S4U2Proxy 的服务应当受到接近 KDC 级别的保护，并且只应授予行为经过充分验证、确实需要委派的服务。参见 [MS-SFU：Security Considerations for Implementers](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/e9a5f224-1c36-464b-b67e-dd4c8094b405)。

委派一旦配置不当，就可能造成严重安全问题。尤其是在 S4U2Self 与 S4U2Proxy 结合使用时，获得相应委派能力的前端服务可以代表用户请求后端服务票据。前端必须先可靠验证第一跳用户身份，并保护服务账户及其主机。用户账户上的 `AccountNotDelegated` UAC 标志（`USER_NOT_DELEGATED`）和 Protected Users 组成员资格用于阻止该用户身份被委派；它们设置在被代表的用户账户上，不是前端服务账户的委派配置。在图形界面中，`AccountNotDelegated` 对应“账户敏感，无法被委派”。

可以使用域管理员账户在域控制器上运行以下 PowerShell 命令设置该标志。此处 *alice* 是第一跳的客户端用户；前端 HTTP 服务身份为 *svc_web*。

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

首先确认被代表的用户 *alice* 的 `AccountNotDelegated` 已设为 `TRUE`❶，然后以 Alice 的身份请求面向 `HTTP/graphite` 的服务票据。解密票据后，可以看到 `Forwardable` 标志已经不再出现❷。传统 KCD 无法使用这张非可转发票据执行 S4U2Proxy；当前启用 `NonForwardableDelegation` 强制检查的域控制器也会拒绝将它用于 RBCD。只有历史上未启用该强制检查的旧式 RBCD 行为，才曾允许特定非可转发证据票据继续进入资源端检查。

如果刚刚修改了 `AccountNotDelegated` 标志，建议先注销，再重新以该用户身份登录，以确保用户没有继续使用缓存的旧票据。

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

S4U2self 和 S4U2proxy 是协议交换；传统 KCD 和 RBCD 是信任模型，不能将这些名词一一对应。协议转换涉及前端已通过其他方式确认的用户身份，前端必须正确完成该身份验证，后端不能替它核实第一次业务认证是否正确。

在传统约束委派与 RBCD 中，KDC 是委派策略的执行者，后端资源仍是自身授权的执行者。资源侧的信任配置也不是向前端账户直接授予后端文件或数据库访问权限。委派配置、被代表用户的有效授权和应用程序自身权限需要独立管理。

参考：[MS-SFU：Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/MS-SFU/36d103d2-61a6-42d5-a725-74de3205cdaf)、[Kerberos constrained delegation overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-constrained-delegation-overview)。

### 用户到用户的 Kerberos 认证

普通 Kerberos 服务认证通常依赖服务长期密钥：KDC 根据服务主体名称（SPN）找到服务账户，再用该账户的长期密钥保护发给服务的票据。运行在普通域用户账户下的点对点服务可能没有注册 SPN，也未必能读取计算机账户或其他服务账户的长期密钥。用户到用户（User-to-User，U2U）认证解决的是这个问题：KDC 不再用服务长期密钥加密服务票据，而是改用**验证方用户 TGT 中的会话密钥**保护票据。

假设 *alice* 要访问运行在 *bob* 用户身份下的服务。Alice 已经有自己的 TGT；Bob 的服务进程则持有 Bob 登录时取得的 TGT 及其会话密钥。U2U 不会把 Bob 的密码或 TGT 会话密钥交给 Alice。它只让 Alice 将 Bob 的 TGT 作为额外票据交给 KDC，由 KDC 使用其中的会话密钥加密新服务票据。图 14-11 展示了这个过程。

![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure14-11.webp)

图 14-11：使用 Kerberos 进行用户到用户认证

#### U2U 改变的是服务票据的加密密钥

U2U 不会改变客户端的身份，也不代表服务在替另一个用户请求票据。它改变的是服务票据由哪把密钥保护：

| 普通 Kerberos 服务认证 | U2U 认证 |
| --- | --- |
| KDC 根据 SPN 找到服务账户 | 请求目标可以是没有注册 SPN 的用户主体 |
| 服务票据使用服务账户的长期密钥加密 | 服务票据使用验证方 TGT 中的会话密钥加密 |
| 服务使用自己的长期密钥解密票据 | 服务使用自己 TGT 的会话密钥解密票据 |

票据内部还包含一把新生成的客户端—服务端会话密钥。客户端使用这把新会话密钥保护 AP-REQ 中的认证器；服务端解密票据后取得同一把会话密钥，再验证认证器。因此，不能把“票据由 Bob 的 TGT 会话密钥加密”误解成“AP-REQ 认证器也由 Bob 的 TGT 会话密钥加密”。

#### Windows 如何取得服务端的 TGT

RFC 4120 第 3.7 节把“客户端取得验证方 TGT”定义为 Kerberos 协议之外的应用层协商。Windows 使用的 GSS-API / SSPI 扩展提供了相应的令牌交换：

- `KERB-TGT-REQUEST`（`KRB_TGT_REQ`）：客户端向服务端请求其 TGT。
- `KERB-TGT-REPLY`（`KRB_TGT_REP`）：服务端返回 TGT 票据。

这两个令牌不是 RFC 4120 定义的 `KRB_TGS_REQ` / `KRB_TGS_REP` 消息。它们来自 Microsoft Windows 2000 U2U GSS-API 扩展草案；草案为它们定义了独立的令牌标识 `04 00` 和 `04 01`。草案已过期，不是 IETF 标准，但它记录了 Windows SSPI 使用的扩展机制。`KERB-TGT-REQUEST` 可以携带可选的服务名称和 Realm，供服务端选择对应凭据；如果服务端没有可用的 TGT，则应返回 `KRB_AP_ERR_NO_TGT`。

在本例中，客户端以 *alice* 身份运行，并将 UPN 格式的 `bob@mineral.local` 传给 `New-LsaClientContext`。输出直接显示 `KRB_TGT_REQ`，表示这个 SSPI 调用进入了 U2U 路径。这里展示的是本例采用的 Windows SSPI 行为；不能据此推断所有 Kerberos 客户端只要收到 UPN 格式目标，就一定会自动选择 U2U。

~~~
PS> $credout = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Outbound
❶ PS> $client = New-LsaClientContext -CredHandle $credout -Target
bob@mineral.local
PS> Format-LsaAuthToken -Token $client.Token
❷ <KerberosV5 KRB_TGT_REQ>
Principal: bob@mineral.local
~~~

*代码清单 14-27：初始化 U2U 认证客户端*

客户端认证上下文由 *alice* 的登录凭据创建。与普通服务认证不同，这里没有先向 KDC 请求一张使用服务长期密钥加密的常规服务票据；初始令牌就是 U2U 扩展的 TGT 请求❷。`Principal` 字段表明客户端希望联系的用户主体。

服务端需要使用 *bob* 的凭据建立入站认证上下文。代码清单 14-28 中，`-ReadCredential` 从控制台读取 *bob* 的凭据，以便服务端使用 Bob 的登录凭据及其 TGT：

~~~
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
~~~

*代码清单 14-28：创建服务器认证上下文并获取 TGT-REP*

TGT-REP 中的 `Server Name` 是 `krbtgt/MINERAL.LOCAL`，它表示这是一张由本域票据授予服务签发的 TGT，并不表示 TGT 的客户端就是 Bob。真正的客户端主体位于 TGT 的加密部分中；没有域控制器的 `krbtgt` 密钥，Alice 无法解密该部分。这个输出也没有向 Alice 暴露 Bob 的 TGT 会话密钥。

TGT 本身并不能让 Alice 冒充 Bob。TGT 的加密部分由 KDC 的 `krbtgt` 密钥保护，Alice 既不能读取其中的会话密钥，也不能用它作为自己的普通 TGT 来请求服务票据。U2U 的关键在于：KDC 能够解密这张额外 TGT，并使用其中的会话密钥保护新签发的服务票据。若服务端返回的 TGT 并不属于请求的 Bob 主体，KDC 会在处理额外票据时发现目标主体不匹配并拒绝请求。

#### KDC 如何签发 U2U 服务票据

收到 TGT-REP 后，客户端使用自己的 TGT 正常向 KDC 发起 TGS 请求，同时将 Bob 的 TGT 放入 `additional-tickets` 字段，并设置 `ENC-TKT-IN-SKEY`（KDC Options bit 28）。KDC 会：

1. 使用 `krbtgt` 密钥解密额外票据，确认它是一张有效 TGT。
2. 比较请求中的目标服务主体与额外 TGT 内的客户端主体；如果不匹配，则拒绝请求。
3. 生成一张客户端为 *alice*、目标服务主体为 *bob* 的服务票据。
4. 使用 Bob 的 TGT 会话密钥加密这张服务票据，而不是使用 Bob 的长期账户密钥。
5. 在 TGS-REP 的加密部分中向 Alice 返回新生成的客户端—服务端会话密钥；该响应部分由 Alice 的 TGT 会话密钥或认证器中的子会话密钥保护。

因此，U2U 服务票据仍然表达 Alice 的身份。Bob 的 TGT 只决定票据加密所使用的密钥，并不会把票据中的客户端身份改成 Bob。

#### 客户端使用 U2U 票据进行 AP 认证

代码清单 14-29 展示客户端收到 TGT-REP 后继续更新认证上下文的结果：

~~~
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
~~~

*代码清单 14-29：继续 U2U 认证*

客户端现在生成了 AP-REQ❶。`UseSessionKey`❷ 是 AP Options 中的标志，告诉服务端：这张票据使用服务端 TGT 的会话密钥加密，应当使用该会话密钥解密，而不是查找 Bob 的服务长期密钥。票据中的目标主体是 `bob@mineral.local`❸。

注意两把密钥的职责不同：

- Bob 的 TGT 会话密钥：用于解密 AP-REQ 中的服务票据。
- KDC 新生成的客户端—服务端会话密钥：用于保护 AP-REQ 的认证器，并供双方在认证完成后建立安全上下文。

服务端通过自己的 TGT 会话密钥解开服务票据，取得新会话密钥，再验证 Alice 的认证器。代码清单 14-30 展示认证完成后的服务端结果：

~~~
❶ PS> Update-LsaServerContext -Server $server -Client $client
PS> Use-NtObject($token = Get-LsaAccessToken $server) {
    Get-NtLogonSession $token | Format-Table
}
LogonId           UserName       LogonType SessionId
-------           --------       --------- ---------
❷ 00000000-005CD2EF MINERAL\alice  Network   0
~~~

*代码清单 14-30：完成 U2U 认证*

认证成功后，服务端获得代表 *alice* 的网络登录安全上下文❷。U2U 只解决服务票据如何加密，以及客户端如何向没有服务长期密钥的验证方证明身份；它不会自动赋予 Alice 访问 Bob 其他服务的能力，也不会让 Bob 代表 Alice 访问第三方服务。

#### U2U 的协商路径与实现差异

U2U 的核心票据机制由 RFC 4120 第 2.9.2 节和第 3.7 节定义，但取得验证方 TGT 的协商方式属于应用协议或具体实现的扩展。Windows 的 `KERB-TGT-REQUEST` / `KERB-TGT-REPLY` 是其中一种路径。其他协商路径还可能涉及 KDC 拒绝普通服务票据请求，或服务端返回 `KRB_AP_ERR_USER_TO_USER_REQUIRED`（`0x45`）后让客户端重试 U2U；这些错误不是同一层次的结果，不能与 `TGT-REQ` / `TGT-REP` 混为一谈。

Microsoft 当前的 [MS-KILE：TGS Exchange](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/2e5dcf34-4b51-44a0-b45a-277ed616ca39) 规定：如果应用服务器服务账户没有注册 SPN，KDC 必须返回 `KDC_ERR_MUST_USE_USER2USER`。不过，2026 年 6 月 9 日发布的一项 Windows U2U 实测研究报告了部分测试环境在以 UPN 请求无 SPN 用户时返回 `KDC_ERR_S_PRINCIPAL_UNKNOWN`，而没有触发该回退；该实测早于当前 MS-KILE 页面 2026 年 11 月 11 日的更新。因此，分析实际环境时必须记录客户端和域控制器版本、目标名称形式，以及是否由应用主动选择 U2U；不能把不同版本的规范说明和实测结果视为同一构建上的一致行为。当前代码清单展示的是客户端主动进入 SSPI U2U 路径，并不依赖上述 KDC 错误回退。

#### U2U 与 S4U 委派的区别

U2U 与第14章前面介绍的 S4U 解决的是不同问题：

| 机制 | 改变的内容 | 票据表达的客户端身份 |
| --- | --- | --- |
| U2U | 使用验证方 TGT 的会话密钥加密服务票据 | 原始客户端，例如 Alice |
| S4U2Self | 服务请求一张面向自身、代表指定用户的票据 | 被服务断言的用户，例如 Bob |
| S4U2Proxy | 服务依据委派策略请求代表用户访问后端的票据 | 被代表的用户，例如 Bob |

U2U 不会因为客户端拿到了 Bob 的 TGT，就获得 Bob 的身份；S4U2Self 则是明确让 KDC 签发一张客户端身份为被代表用户的服务票据。S4U2Proxy 进一步受 KCD 或 RBCD 策略约束。基础 U2U 交换不属于委派，也不依赖 `msDS-AllowedToDelegateTo` 或 `msDS-AllowedToActOnBehalfOfOtherIdentity`。

参考：[RFC 4120：ENC-TKT-IN-SKEY](https://www.rfc-editor.org/rfc/rfc4120.html#section-2.9.2)、[RFC 4120：User-to-User Authentication Exchanges](https://www.rfc-editor.org/rfc/rfc4120.html#section-3.7)、[RFC 4120：TGS-REP 中的 U2U 处理](https://www.rfc-editor.org/rfc/rfc4120.html#section-3.3.3)、[Microsoft：MS-KILE TGS Exchange](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/2e5dcf34-4b51-44a0-b45a-277ed616ca39)、[Microsoft Windows 2000 U2U GSS-API 扩展草案（已过期）](https://datatracker.ietf.org/doc/draft-swift-win2k-krb-user2user/)、[SpecterOps：User-to-User Authentication: Down the Rabbit Hole – Part 1（2026-06-09）](https://specterops.io/blog/2026/06/09/user-to-user-authentication-down-the-rabbit-hole-part-1/)。

### 实际示例

让我们通过一些实际示例来演示如何使用本章中的各种命令进行安全研究或系统分析。

#### 查询 Kerberos 票据缓存

Windows Kerberos 身份验证包按登录会话维护票据缓存。登录会话由本地唯一标识符（Locally Unique Identifier，LUID）区分；同一个用户可以同时拥有交互式登录、服务登录、批处理登录或网络登录等多个会话，因此不能只凭用户名推断缓存属于哪个登录上下文。

`Get-KerberosTicket` 默认查询调用者当前 LUID 的票据缓存。`-InfoOnly` 只查询缓存元数据；默认行为还会逐项取回缓存票据。Windows 自带的 `klist` 也可以查看票据元数据，并通过 `-lh`、`-li` 指定目标登录会话。代码清单 14-31 查询当前会话中的票据。

~~~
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
~~~

*代码清单 14-31：查询当前登录会话的 Kerberos 票据缓存*

查询结果显示缓存条目❶，包括票据的目标服务主体和到期时间。本例中包含一张面向 `krbtgt` 的 TGT❷，以及一张面向 LDAP 目录服务的票据。缓存顺序不是识别 TGT 的依据，应检查服务主体和领域。票据是否可以续订，还取决于 `Renewable` 标志、续订上限和适用策略。

`Format-KerberosTicket` 显示的是票据的外层元数据及加密数据❸；它不会因为格式化操作就解密受保护的票据内容。输出中的 `Encryption Type` 描述票据加密部分所用的算法，并不等同于客户端—服务端会话密钥的算法。`klist tickets` 将这两项分别显示为 `KerbTicket Encryption Type` 和 `Session Key Type`。

##### 查询其他登录会话及会话密钥边界

Kerberos 缓存查询接口使用 LUID 选择登录会话。查询当前调用者的会话可以将 LUID 设为零；如果请求中指定其他登录会话的非零 LUID，调用者必须具有已启用的 `SeTcbPrivilege`。这是 Kerberos 身份验证包对跨 LUID 查询的访问控制要求，不意味着只要拥有该特权就可以无条件导出所有票据密钥。

代码清单 14-32 以 `LOCAL_SYSTEM` 上下文查询本机登录会话中的票据，并只显示密钥是否可用及其算法类型，不输出密钥字节本身。

~~~
PS> $sess = Get-NtLogonSession
PS> $tickets = Invoke-NtToken -System {
    Get-KerberosTicket -LogonSession $sess
}
PS> $tickets | Select-Object ServiceName,
    @{Name='TicketEtype'; Expression={$_.Ticket.EncryptedData.EncryptionType}},
    @{Name='SessionKeyType'; Expression={
        if ($_.SessionKey -and $_.SessionKey.Key.Length -gt 0) { $_.SessionKey.KeyEncryption }
    }},
    @{Name='SessionKeyAvailable'; Expression={
        $_.SessionKey -and $_.SessionKey.Key.Length -gt 0
    }}
ServiceName                          TicketEtype                 SessionKeyType              SessionKeyAvailable
-----------                          -----------                 --------------              -------------------
SRV_INST - krbtgt/MINERAL.LOCAL      AES256_CTS_HMAC_SHA1_96     AES256_CTS_HMAC_SHA1_96     True
--snip--
~~~

*代码清单 14-32：查询票据加密类型与会话密钥可用状态*

`Get-NtLogonSession` 返回本机登录会话；`-LogonSession` 使 `Get-KerberosTicket` 按各会话的 LUID 查询缓存。访问其他 LUID 时需要 `SeTcbPrivilege`，因此示例在 `LOCAL_SYSTEM` 上下文中执行。`SeTcbPrivilege` 的作用是允许调用者执行受保护的跨登录会话操作，不是 Kerberos 会话密钥的通用导出开关。

会话密钥能否被返回还受具体查询路径和系统策略影响。尤其是 TGT 会话密钥，Windows 的 `AllowTgtSessionKey` 设置默认关闭；启用 Credential Guard 的 Windows 10 及更高版本也不允许通过该设置向应用程序共享 TGT 会话密钥。因此，输出中 `SessionKeyAvailable` 为 `False` 并不代表票据损坏，也不能据此推断用户无法使用该票据完成认证。教材实验应优先记录票据元数据和密钥类型，不应把明文会话密钥写入日志、终端记录或普通报告。

参考：[Microsoft：KERB_QUERY_TKT_CACHE_REQUEST](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ns-ntsecapi-kerb_query_tkt_cache_request)、[Microsoft：KERB_RETRIEVE_TKT_REQUEST](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ns-ntsecapi-kerb_retrieve_tkt_request)、[Microsoft：KERB_PROTOCOL_MESSAGE_TYPE](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ne-ntsecapi-kerb_protocol_message_type)、[Microsoft：Kerberos registry keys（AllowTgtSessionKey）](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-protocol-registry-kdc-configuration-keys)、[Microsoft：klist](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/klist)。

#### 服务票据加密与 Kerberoasting 风险

Kerberoasting 关注的不是 TGT，也不是客户端—服务端会话密钥，而是**服务票据中由目标服务账户长期密钥保护的加密部分**。客户端只要能够向 KDC 请求目标 SPN 的服务票据，通常就能取得返回给自己的票据；但客户端不能直接解密票据中由服务账户密钥保护的部分。若该账户的密码较弱，攻击者便可能针对已取得的票据离线验证密码猜测，而不需要对目标服务反复进行在线登录尝试。

因此，首先要确认 SPN 实际注册在哪个对象上。服务票据的加密类型取决于 SPN 所属账户可用的密钥、`msDS-SupportedEncryptionTypes`、客户端通告的加密类型，以及 KDC 的默认和强制策略。域支持 AES 并不意味着所有服务账户都已经拥有 AES 密钥；同样，查询到 `msDS-SupportedEncryptionTypes` 为空，也不能单凭该字段断言 KDC 一定会签发 RC4 票据。

代码清单 14-33 枚举注册了 SPN 的用户账户，并同时读取加密类型配置。这里的 SQL SPN 使用标准服务类 `MSSQLSvc`，并包含示例端口 `1433`。

~~~
PS> Get-ADUser -LDAPFilter "(servicePrincipalName=*)" `
    -Properties ServicePrincipalName, msDS-SupportedEncryptionTypes |
    Select-Object SamAccountName, ServicePrincipalName,
        msDS-SupportedEncryptionTypes

SamAccountName ServicePrincipalName                         msDS-SupportedEncryptionTypes
-------------- --------------------                         ------------------------------
--snip--
~~~

*代码清单 14-33：枚举用户服务账户及其 Kerberos 加密类型配置*

查询结果中，`svc_web` 是 HTTP 服务账户，`sqlserver` 是 SQL 服务账户。目录中还可能出现 `krbtgt` 的 `kadmin/changepw` SPN；它不应与普通应用服务账户混为一谈。`msDS-SupportedEncryptionTypes` 是账户支持的加密类型位字段；它记录的是目录中的显式配置，不一定等于 KDC 最终处理后的有效值。若该属性未设置，KDC 会使用域控制器的默认支持类型策略。

代码清单 14-34 请求 SQL 服务票据，并检查返回票据的加密类型。下面的 `AES256_CTS_HMAC_SHA1_96` 是假设目标服务账户已拥有 AES256 密钥、且客户端和 KDC 支持该类型时的示例输出；实际结果应以目标域和服务账户的配置为准。此处仅展示受控实验中如何识别票据属性，不执行密码猜测或导出服务账户密钥。

~~~
PS> $creds = New-LsaCredentialHandle -Package "Kerberos" -UseFlag Outbound
PS> $client = New-LsaClientContext -CredHandle $creds `
    -Target "MSSQLSvc/topaz.mineral.local:1433"
PS> Format-LsaAuthToken $client
<KerberosV5 KRB_AP_REQ>
Options         : None
<Ticket>
Ticket Version  : 5
Server Name     : SRV_INST - MSSQLSvc/topaz.mineral.local:1433
Realm           : MINERAL.LOCAL
Encryption Type : AES256_CTS_HMAC_SHA1_96
Key Version     : 2
Cipher Text     :
--snip--
~~~

*代码清单 14-34：请求 SQL 服务票据并检查票据加密类型*

输出中的 `Encryption Type` 表示服务票据加密部分所使用的算法。若显示 `ARCFOUR_HMAC_MD5`（etype 23，十六进制 `0x17`），表示票据由 RC4-HMAC 密钥保护；若显示 `AES128_CTS_HMAC_SHA1_96`（etype 17，`0x11`）或 `AES256_CTS_HMAC_SHA1_96`（etype 18，`0x12`），则表示票据使用相应的 AES 密钥保护。不要把这里的票据加密类型与 `Session Key Type` 混淆：Kerberoasting 针对的是服务账户密钥保护的票据加密部分，而不是票据内用于后续 AP 认证的会话密钥。

RC4-HMAC（etype 23）的 Windows 密钥与账户密码的 NT 哈希相关；AES 密钥则使用 Kerberos string-to-key 算法从密码、主体盐值和迭代参数派生。AES 增加了离线猜测的计算成本，但不会使弱密码变得安全。若服务账户密码较弱，即使使用 AES，仍然可能受到离线密码猜测。为服务账户启用 AES 支持后，还应重置密码以确保相应 AES 密钥材料已经生成；只修改加密类型属性而不更新旧密码，不能保证账户已经拥有所需的 AES 密钥。

##### 2026 年之后的 RC4 默认行为

本书早期实验输出中的 `ARCFOUR_HMAC_MD5` 是旧式兼容配置下的示例，不能再描述为当前 Windows 域控制器的普遍默认行为。针对 CVE-2026-20833，Microsoft 在 2026 年 1 月开始部署审计与保护；2026 年 4 月 14 日起，更新后的 KDC 对没有显式 `msDS-SupportedEncryptionTypes` 配置的账户，将默认支持类型调整为 AES-SHA1（`0x18`）；2026 年 7 月起进入强制阶段并移除回退开关。需要继续使用 RC4 的旧式服务必须经过兼容性评估，并在服务账户的 `msDS-SupportedEncryptionTypes` 中显式配置相应支持；不应为了让旧服务继续工作而将整个域恢复到不安全的默认配置。

防御侧应结合以下信息判断风险：

- **Security 事件 4769**：检查服务票据请求、目标账户、客户端通告的加密类型以及实际签发的 Ticket Encryption Type。RC4-HMAC 对应 `0x17`。
- **System 日志中的 KDCSVC 事件 201–209**：用于识别 RC4 默认行为变更可能影响的服务、客户端和域控制器配置；在强制模式下，部分原先依赖 RC4 默认值的请求会被拒绝。
- **账户密钥与属性**：检查 SPN 所属对象的 `msDS-SupportedEncryptionTypes`、可用密钥及密码更新时间。不要仅凭属性为空就判断账户只支持 RC4，也不要只凭 AES 标志就认为旧密码已经生成 AES 密钥。

还要注意，**没有出现 KDCSVC 201–209 审计事件，不代表所有非 Windows 服务或设备都已兼容 AES-SHA1**。例如，服务账户已拥有 AES 密钥，但非 Windows 服务仍只部署了 RC4 keytab 时，KDC 可能成功签发 AES 票据，而真正的失败发生在服务端解密阶段；此时域控制器未必会产生上述 KDC 兼容性警告。应重新导出包含 AES-SHA1 密钥的 keytab，并在目标服务上验证端到端认证，不能只依赖 KDC 事件判断兼容性。

缓解 Kerberoasting 的关键仍然是减少不必要的 SPN、优先使用 gMSA 或强随机服务账户密码、确保服务账户拥有并实际使用 AES 密钥，并监控异常的服务票据请求。AES 是必要的加固措施之一，但不能替代强密码和服务账户治理。

参考：[RFC 3962：AES Encryption for Kerberos](https://www.rfc-editor.org/rfc/rfc3962)、[RFC 4757：RC4-HMAC](https://www.rfc-editor.org/rfc/rfc4757)、[MS-KILE：Cryptographic Material](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/7a7b081d-c0c6-46f4-acbf-a439664270b8)、[Microsoft：Detect and remediate RC4 usage in Kerberos](https://learn.microsoft.com/en-us/windows-server/security/kerberos/detect-remediate-rc4-kerberos)、[Microsoft KB5073381：CVE-2026-20833 的 RC4 服务票据签发变更](https://support.microsoft.com/help/5073381)、[Microsoft：Kerberoasting 缓解指导](https://www.microsoft.com/en-us/security/blog/2024/10/11/microsofts-guidance-to-help-mitigate-kerberoasting/)。

### 总结

本章以 Windows 域为背景梳理了 Kerberos 的三个角色：客户端、目标服务和双方信任的[密钥分发中心（KDC）](https://learn.microsoft.com/en-us/windows/desktop/secauthn/key-distribution-center)。域控制器上的 KDC 使用本域 AD DS 作为账户数据库。客户端先从 KDC 取得票据授予票据（TGT），再用它申请目标服务的票据；服务验证来访者身份后，仍由资源一侧决定访问权限。

本章也介绍了约束委派和非约束委派，以及用于某些委派场景的服务用户（S4U）机制。前端服务能否代表用户访问后端，取决于委派类型和相应的信任、策略与主体条件；用户在前端通过身份验证，并不自动授权这个后续动作。最后介绍了用户到用户（User-to-User，U2U）认证：KDC 使用验证方 TGT 中的会话密钥保护服务票据，服务端仍使用自己的 TGT 会话密钥验证票据。U2U 改变的是票据加密密钥，不会替换票据中的客户端身份，也不等于 S4U 委派。

下一章（也是最后一章）将介绍一些额外的网络认证协议，并更深入地探讨SSPI API的使用方式。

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

Missing（`SECBUFFER_MISSING`）表示当前输入数据不足；安全包可以通过该类型报告还需要多少字节。

Extra（`SECBUFFER_EXTRA`）表示输入缓冲区中存在安全包尚未处理的额外字节，常用于流式协议中保留下一条记录的数据。

ChannelBindings（`SECBUFFER_CHANNEL_BINDINGS`）包含通道绑定数据，用于将安全上下文绑定到特定的底层通道或连接属性。

安全缓冲区既可以用来传入数据，也可以用来接收返回的数据，具体用途取决于所使用的 API 和安全包的要求。如果缓冲区仅用于接收输出，可以在创建时通过 `Size` 参数指定其大小：


```
PS> $buf = New-LsaSecurityBuffer -Type Data -Size 1000
```


有时，传入的缓冲区已经包含初始化数据，不应允许安全包修改其内容。为此，API 定义了两个可以与缓冲区类型组合使用的附加标志：

`SECBUFFER_READONLY` 表示缓冲区只读，安全包可以读取但不能修改；该标志本身不要求安全包把缓冲区内容纳入校验和。

`SECBUFFER_READONLY_WITH_CHECKSUM` 同样禁止安全包修改缓冲区，但要求将其内容纳入签名或校验和计算。两者都是与基础缓冲区类型按位组合的属性标志，不是独立的缓冲区类型。

您可以在创建缓冲区时使用ReadOnly或ReadOnlyWithChecksum参数指定这些附加标志，如下例所示：


```
PS> $buf = New-LsaSecurityBuffer -Type Data -Byte @(0, 1, 2, 3) -ReadOnly
```


不同安全包对只读缓冲区的处理方式并不完全相同。在本书所用 Windows NTLM 与 Kerberos 安全包的实验中，NTLM 对只读缓冲区的签名处理并不严格区分这两个标志；Kerberos 则使用 `SECBUFFER_READONLY_WITH_CHECKSUM` 明确指定需要纳入校验和的只读数据。这是安全包实现行为，不应将其推广为所有 SSP 或所有 Windows 版本的统一规则。实际编写应用时，应遵循所选安全包的文档和对应协议要求。缓冲区类型及属性标志的定义见 [Microsoft：SecBuffer structure](https://learn.microsoft.com/en-us/windows/win32/api/sspi/ns-sspi-secbuffer)。

#### 将缓冲区与身份验证上下文一起使用

Update-LsaClientContext和Update-LsaServerContext PowerShell命令使用的SSPI API接受两个安全缓冲区列表：一个用作API的输入，一个用作输出。您可以使用InputBuffer和OutputBuffer参数指定这些缓冲区的列表，如代码清单 15-1所示。




```
❶ PS> $in_buf = New-LsaSecurityBuffer -Type PkgParams -String "AuthParam"
❷ PS> $out_buf = New-LsaSecurityBuffer -Type Data -Size 100
❸ PS> Update-LsaClientContext -Client $client -Token $token -InputBuffer $in_buf `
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
PS> $header = New-LsaSecurityBuffer -Type Data -Byte @(0, 1, 3, 4) `
-ReadOnlyWithChecksum
PS> $data = New-LsaSecurityBuffer -Type Data -String "HELLO"
PS> $sig = Protect-LsaContextMessage -Context $client -Buffer $header, $data
PS> ConvertFrom-LsaSecurityBuffer -Buffer $header | Out-HexDump
00 01 03 04

PS> ConvertFrom-LsaSecurityBuffer -Buffer $data | Out-HexDump
D5 05 4F 40 22 5A 9F F9 49 66

PS> Unprotect-LsaContextMessage -Context $server -Buffer $header, $data `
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
1.3.6.1.4.1.311.2.2.30         - NEGOEX (SPNEGO Extended Negotiation)
❹ <SPNEGO Token>
<NTLM NEGOTIATE>
Flags: Unicode, Oem, RequestTarget, Signing, LMKey, NTLM,...
Domain: MINERAL
Workstation: GRAPHITE
Version: 10.0.18362.15
</SPNEGO Token>
```


*代码清单 15-3：初始化协商客户端认证*

我们指定使用协商安全包的凭据❶，然后创建客户端上下文。格式化后的令牌首先显示 `SPNEGO Init`，表示这是一个初始化令牌❷；其后是客户端提供的机制列表❸。RFC 4178 要求发起方按偏好从高到低排列机制，但这只是客户端的提议顺序，不是服务器最终选择的保证。本例调用 `New-LsaClientContext` 时没有提供 `Target`，因此没有向 Negotiate 提供足以选择 Kerberos 的目标名称；Windows Negotiate 在这种情况下选择 NTLM。不能仅凭这份列表就推断 Windows 普遍优先使用 NTLM，也不能仅凭计算机是否加入域判断 Kerberos 是否可用。

机制列表中包含两个 Kerberos OID。`1.2.840.113554.1.2.2` 是通用 Kerberos V5 机制 OID；`1.2.840.48018.1.2.2` 是历史上 Windows 使用的 Microsoft Kerberos OID。后者与 Windows 2000 时代对 OID 弧值编码的兼容问题有关，Windows 为兼容既有实现而继续识别它们。列表中的第四项 `1.3.6.1.4.1.311.2.2.30` 是 NEGOEX，即 SPNEGO Extended Negotiation 机制。它扩展了 SPNEGO 的机制协商能力，不等同于最外层的 Microsoft Negotiate SSP。

受支持的协议列表之后，是一个身份验证令牌❹。本例中，客户端发送的是初始的 NTLM NEGOTIATE 令牌。

服务器认证上下文根据本机策略和自身可用的凭据，从客户端提出的机制中选择可接受的机制。SPNEGO 的机制列表顺序表达发起方偏好；接受方的选择策略则由具体实现决定。若接受方选择的机制不是发起方首选项，且所选机制支持完整性保护，SPNEGO 可能还需要通过 `mechListMIC` 保护初始机制列表，避免协商过程被篡改。选定机制后，服务器在响应中通过 `supportedMech` 告知客户端选择结果，并继续交换该机制所需的认证令牌。协商状态和机制列表完整性保护见 [RFC 4178：The GSS-API Negotiation Mechanism](https://www.rfc-editor.org/rfc/rfc4178.html)；Windows 的协议选择策略见 [Microsoft：Negotiate SSP](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-negotiate)。代码清单 15-4 展示服务器如何响应客户端请求。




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

我们首先将客户端认证令牌传递给服务器上下文。响应中的 `Supported Mech` 表明服务器选择了 NTLM；`State: Incomplete` 表示该机制的认证交换尚未完成。后续令牌是 NTLM CHALLENGE。这里的选择与前面未提供 `Target`、Negotiate 因而选择 NTLM 的条件一致。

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
PS> $client = New-LsaClientContext -CredHandle $credout -Target $name `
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

在设置上下文时，你需要指定一个目标名称，通常是服务器的DNS名称。Schannel 默认使用目标名称验证服务器证书中的身份，并将其用于查找可恢复的 TLS 会话缓存。此例指定 `ManualCredValidation`，因此 Schannel 不再自动验证服务器证书链；这并不表示证书验证变得不重要，而是将验证责任交给应用程序。应用必须检查证书链、有效期、吊销状态、用途以及证书名称是否匹配目标名称。此例使用自签名证书并跳过自动验证，只适合隔离实验，不应作为生产连接配置。

然后，我们格式化身份验证令牌，它展示了TLS协议的简单记录结构（如图15-1所示）。



![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure15-1.webp)

图15-1：TLS记录结构

TLS 记录头固定为 5 字节，包含外层内容类型、记录层版本字段和后续片段长度。代码清单 15-6 中的外层类型是 `Handshake`，表示记录承载握手协议消息，用于协商参数、交换证书并建立会话密钥。输出中的版本值 `3.3` 是 TLS 记录层使用的版本字段；在 TLS 1.2 中它对应协议版本 1.2，但在 TLS 1.3 中该字段也使用兼容性的旧版本值 `0x0303`。因此，不能仅凭记录头的 `3.3` 判断最终协商的是 TLS 1.2 还是 TLS 1.3，应查看 Schannel 上下文的 `ConnectionInfo.Protocol` 或解析握手中的 `supported_versions` 扩展。

在代码清单 15-7中，我们生成一个X.509证书，并完成安全通道身份验证服务器端的设置。




```
PS> $store = "Cert:\CurrentUser\My"
❶ PS> $cert = Get-ChildItem $store | Where-Object Subject -Match $name
PS> if ($null -eq $cert) {
❷     $cert = New-SelfSignedCertificate -DnsName $name -CertStoreLocation $store
}
❸ PS> $server_cred = Get-LsaSchannelCredential -Certificate $cert
PS> $credin = New-LsaCredentialHandle -Package "Schannel" -UseFlag Inbound `
-Credential $server_cred
PS> $server = New-LsaServerContext -CredHandle $credin
❹ PS> while(!(Test-LsaContext $client) -or !(Test-LsaContext $server)) {
    if (!(Test-LsaContext $server)) {
        Update-LsaServerContext -Server $server -Client $client
    }
    if (!(Test-LsaContext $client)) {
        Update-LsaClientContext -Client $client -Server $server
    }
}
```


*代码清单 15-7：初始化安全通道服务器上下文并完成身份验证*

我们首先检查是否有一个证书，其主题名称与创建客户端身份验证上下文时指定的DNS名称匹配❶。PowerShell通过*Cert*驱动器提供程序公开系统的证书存储。在本例中，我们仅检查当前用户的个人证书存储中是否有匹配的证书。

如果证书不存在，我们使用 `New-SelfSignedCertificate` 命令创建一个新证书，以 DNS 名称作为主题，并将其存储在当前用户的个人存储中❷。该证书不会自动获得信任。隔离实验中可以使用专用测试 CA 签发证书，或仅在测试客户端的受控信任存储中信任该自签名证书；不要为了省去证书配置而在生产客户端关闭验证。若启用 `ManualCredValidation`，应用必须显式完成上述验证步骤，否则连接无法证明对端确实是目标服务器。

要使用该证书作为服务器，我们需要创建一组安全通道凭据，指定供服务器使用的证书❸。请注意，证书必须具有关联的私钥供服务器使用。如果你选择的证书没有私钥，这行代码将生成错误。我们可以使用这些凭据创建句柄，并从中创建服务器身份验证上下文。

最后，我们在服务器和客户端上下文之间交替传递令牌，直到两个上下文都报告完成❹。循环条件使用逻辑 OR：只要任一端仍未完成，就继续处理；每次只更新尚未完成的一端。实际应用中，令牌必须通过网络传输，接收方再将其作为下一次 SSPI 调用的输入。此例在同一进程中直接传递令牌，只是为了简化演示。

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

本例中 `ManualCredValidation` 禁用了 Schannel 的自动服务器证书链验证；示例随后读取证书信息，但没有执行链、吊销、用途和主机名验证。因此，不能将“握手完成”解释为“服务器身份已得到验证”。手动验证要求见 [Microsoft：Manually Validating Schannel Credentials](https://learn.microsoft.com/en-us/windows/win32/secauthn/manually-validating-schannel-credentials) 和 [Microsoft：Performing Authentication Using Schannel](https://learn.microsoft.com/en-us/windows/win32/secauthn/performing-authentication-using-schannel)。

此时，我们已经建立了连接，但尚未向服务器传输任何用户数据字节。代码清单 15-9展示了如何加密和解密通过网络连接发送的应用程序数据。




```
❶ PS> $header = New-LsaSecurityBuffer -Type StreamHeader `
-Size $client.StreamHeaderSize
PS> $data = New-LsaSecurityBuffer -Type Data -Byte 0, 1, 2, 3
PS> $trailer = New-LsaSecurityBuffer -Type StreamTrailer `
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

加密的结果是，头、数据和尾部缓冲区被填充了传输数据到服务器所需的 TLS 记录内容。我们使用 `ConvertFrom-LsaSecurityBuffer` 将缓冲区连接在一起❸。此例协商的是 TLS 1.2，因此外层记录类型变为 `ApplicationData`❹，表示记录承载受保护的数据。需要注意，TLS 1.3 会把加密后的握手消息也封装在外层类型为 `ApplicationData` 的记录中；在 TLS 1.3 中，必须解密记录并检查内部内容类型，不能仅凭外层类型判断其中一定是应用数据。这一点由 [RFC 8446 §5.1–5.2：Record Layer 与 Record Payload Protection](https://www.rfc-editor.org/rfc/rfc8446.html#section-5) 规定；版本协商应查看握手版本字段和 `supported_versions` 扩展，而不是记录层兼容字段。

现在我们需要在服务器上解密数据。为此，我们再次需要四个缓冲区；然而，它们的配置略有不同。对于解密，我们必须将整个TLS记录放在第一个缓冲区中，类型为`Data`❺。接下来的三个缓冲区可以为空；它们将在解密过程中被填充为消息的相应部分。

我们将缓冲区传递给`Unprotect-LsaContextMessage`命令，再次指定`NoSignature`参数，因为签名是协议的一部分❻。检查原本为空的数据缓冲区时，我们现在发现它已被填充为原始的未加密数据。

这些示例让 Schannel 看起来比较容易使用，但实际应用中的处理过程更加复杂。例如，应用程序还需要处理用于报告连接问题的带外警报。为应用程序添加 TLS 支持时，通常建议使用现有的封装类，例如 .NET 提供的 `SslStream`；只有在这些类未提供所需功能时，才需要考虑直接使用底层接口。

默认情况下，TLS 握手由服务器提供 X.509 证书，客户端据此验证服务器身份；客户端证书身份验证则是可选的，需要由服务器主动请求。服务器调用 `AcceptSecurityContext` 时设置 `ASC_REQ_MUTUAL_AUTH`（本书封装中的 `MutualAuth` 请求属性），Schannel 就会要求客户端在握手中提供证书。客户端 Schannel 默认尝试从证书存储中选择合适的证书并发送；应用也可以在创建客户端凭据时指定要使用的证书。

服务器可以使用服务器认证上下文上的 `RemoteCertificate` 属性查询客户端证书。服务器端 Schannel 不替应用完成客户端证书的信任验证；服务器应用仍须按其策略检查证书链、有效期、吊销状态和用途，并决定是否接受证书。若启用了 Windows 证书到账户映射，Schannel 会尝试将收到的客户端证书映射到用户账户。上下文建立后，服务器应用可通过 `QuerySecurityContextToken` 获取映射账户的访问令牌，也可调用 `ImpersonateSecurityContext` 模拟该用户；本书封装将可用令牌暴露为上下文的 `Token` 属性。证书映射只建立证书与账户的身份关联，不代替应用对具体资源执行授权检查。相关行为见 [Microsoft：Performing Authentication Using Schannel](https://learn.microsoft.com/en-us/windows/win32/secauthn/performing-authentication-using-schannel)、[AcceptSecurityContext](https://learn.microsoft.com/en-us/windows/win32/secauthn/acceptsecuritycontext--general) 和 [Mapping Certificates](https://learn.microsoft.com/en-us/windows/win32/secauthn/mapping-certificates)。

#### CredSSP

最后要介绍的安全包是*凭据安全支持提供程序（Credential Security Support Provider，CredSSP）*。它由 Microsoft 开发，最初旨在提高 Windows 远程桌面连接的安全性。图 15-2 展示了早期远程桌面的实现方式。



![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure15-2.webp)

图 15-2：早期远程桌面的实现方式

在早期实现中，用户通过远程桌面客户端连接服务器❶。RDP 服务器随后为用户创建 LogonUI，显示标准的 Windows 登录界面，并通过 RDP 将该界面呈现给客户端。用户在 LogonUI 中输入用户名和密码❷，服务器再按照第 12 章介绍的交互式身份验证流程验证用户凭据❸，并为用户创建桌面。

这种模式在建立完整远程交互会话之前，没有先完成用户身份验证。任何能够连接到 RDP 服务的客户端，都可以先触发服务器创建 LogonUI 并将其呈现给客户端，随后才提交用户凭据。这意味着服务器必须为尚未完成身份验证的连接创建界面和会话资源；攻击者可以通过大量连接消耗服务器资源。同时，用户需要在远程主机提供的登录界面中输入凭据，若连接到恶意服务器，可能将密码直接交给对方。

微软采用*网络级身份验证（Network Level Authentication，NLA）*解决上述问题。NLA 从 Windows Vista 开始提供支持，它将身份验证前置到完整远程交互会话的创建过程之前：客户端先通过 CredSSP 完成认证，服务器确认成功后才继续创建用户桌面。这样可以减少未认证连接触发 LogonUI、桌面和用户会话初始化所造成的资源消耗。NLA 本身不决定凭据如何委派：在普通 CredSSP 凭据委派模式下，客户端会把可重用的用户凭据交给目标服务器；Remote Credential Guard 则使用另一种凭据结构，并通过 RDP 身份验证重定向机制保留对关键 Kerberos 操作的客户端控制。

CredSSP 是 RDP 实现 NLA 时使用的安全协议。它先建立 TLS 通道，但 MS-CSSP 将 TLS 作为加密传输管道，并不依赖 TLS 握手本身完成 CredSSP 的客户端与服务器身份认证。随后，CredSSP 在 TLS 通道中使用 SPNEGO 建立 GSS 安全上下文。SPNEGO 规范支持 Kerberos 和 NTLM，但 Windows CredSSP 客户端在这一初始认证交换中不会发送 Kerberos，而是使用 NTLM；这与普通 Negotiate 安全包优先选择 Kerberos 的行为不同。双方再通过 `pubKeyAuth` 将 TLS 握手中服务器证书的公钥绑定到该 GSS 上下文；客户端验证服务器返回的绑定响应后，才发送包含 `TSCredentials` 的 `authInfo`。`TSCredentials` 的类型决定承载的是密码凭据、智能卡凭据，还是 Remote Credential Guard 使用的重定向凭据；这些数据由 GSS 机密性服务保护，并随 CredSSP 消息一起经 TLS 传输。Remote Credential Guard 后续使用的 Kerberos 票据操作属于另一条 RDPEAR 流程，不是 CredSSP 初始 SPNEGO 交换。普通凭据委派模式不是 Kerberos 约束委派。图 15-3 展示了使用 NLA 连接远程桌面服务器的概述。



![img](./image/03.PART%20III%20THE%20LOCAL%20SECURITY%20AUTHORITY%20AND%20AUTHENTICATION/Figure15-3.webp)

图 15-3：使用网络级身份验证的远程桌面连接

### 补充原理：CredSSP 的协议阶段

![CredSSP：TLS、SPNEGO 与凭据委派的协议顺序](./image/diagrams/credssp-protocol-sequence.svg)

*补充示意图：TLS 提供外层加密通道；SPNEGO 建立底层身份验证上下文；`pubKeyAuth` 将服务器 TLS 公钥绑定到该上下文；`authInfo` 传递受保护的用户凭据。*

CredSSP 的消息封装结构是 `TSRequest`。客户端与服务器先完成 TLS 握手；此时服务器不会请求客户端提供 X.509 证书，客户端在 CredSSP 身份验证阶段尚未证明自己的用户身份。MS-CSSP 将 TLS 作为加密管道，并不依赖 TLS 自身的客户端或服务器身份验证服务。此后交换的 CredSSP 消息都在 TLS 通道内传输。

TLS 通道建立后，双方在 `TSRequest.negoTokens` 中交换 SPNEGO 令牌。SPNEGO 选择 Kerberos 或 NTLM 等 GSS 机制，并在完成相互身份验证后建立双方共享的安全密钥。客户端随后使用该机制的 GSS 机密性服务保护服务器 TLS 证书中的公钥，并将结果放入 `TSRequest.pubKeyAuth`。服务器验证收到的公钥与 TLS 握手所用公钥一致，再返回受保护的绑定响应；客户端验证响应后，才会继续发送凭据。这个阶段把 TLS 通道与 SPNEGO 建立的身份验证上下文绑定起来，避免攻击者仅替换 TLS 连接而把认证过程转接到另一台服务器。

CredSSP 版本 5 及更高版本使用 32 字节随机 `clientNonce`，并通过 SHA-256 计算公钥绑定值；版本 2 至 4 使用较早的公钥保护方式。Microsoft 将版本 5 视为一次重要的安全改进，并建议协议实现仅支持版本 5 或更高版本。版本 5 随 CVE-2018-0886 的 CredSSP 安全更新引入，该更新修复了认证请求验证中的加密预言机漏洞。组策略“Encryption Oracle Remediation”控制与旧版本对端的兼容性：`Mitigated` 阻止客户端回退到不安全版本，但服务器仍接受未修补客户端；`Force Updated Clients` 同时阻止客户端回退并拒绝未修补客户端；`Vulnerable` 则允许回退到不安全版本。生产环境应更新客户端和服务器，并避免使用 `Vulnerable`。参见 [Microsoft：CredSSP updates for CVE-2018-0886](https://support.microsoft.com/en-us/servicing/os/windows-server/2019/09/credssp-updates-for-cve-2018-0886)。客户端完成服务器绑定验证后，将包含 `TSCredentials` 的 `TSRequest.authInfo` 发送给服务器。该字段由协商出的 GSS 机制加密，整个消息同时受到 TLS 通道保护。这里的双层保护针对凭据委派数据；不能据此推断后续所有 RDP 应用数据都再次经过 Kerberos 或 NTLM 加密。

在普通凭据委派模式下，用户在 RDP 客户端提供凭据❶，通常是用于登录远程服务器的用户名和密码，也可以是受支持的智能卡凭据。CredSSP 不会在 TLS 握手一开始就发送这些凭据；它先完成 SPNEGO 身份验证和 TLS 公钥绑定，客户端确认对端身份后才将相应的 `TSCredentials` 放入 `authInfo`。Remote Credential Guard 使用的 `TSRemoteGuardCreds` 则采用不同的数据结构，后文单独说明。

客户端随后使用 CredSSP 安全支持提供程序与远程服务器执行上述消息交换❷。服务器端 CredSSP 组件处理收到的令牌；在 Windows CredSSP 客户端的实现中，初始 SPNEGO 认证使用 NTLM❸。如果认证或公钥绑定失败，客户端不会继续委派用户凭据，服务器也可以在创建远程桌面会话之前终止连接。在 Windows 的安全包枚举和 4622 审计事件中，还可能看到 `tspkg.dll : TSSSP`。它是 Terminal Services 相关的安全包，参与 Windows 终端服务的登录集成；它与 CredSSP 在线消息层及初始 SPNEGO 使用的 NTLM 机制处于不同层次。

网络身份验证完成后，远程桌面还需要解决后续访问其他网络资源的问题。普通 NTLM 或 Kerberos 网络登录会在服务器上建立代表用户的登录会话，但认证本身不会自动把用户的可重用凭据交给该服务器用于下一次出站认证。服务器可以依据本地访问令牌访问自身资源；当会话中的应用再以用户身份访问第三台计算机时，如果没有配置适用的凭据委派机制，第二跳就会失败。这就是第 13 章讨论的“双跳问题（Double-Hop Problem）”。Kerberos 委派是解决这一问题的另一种机制，其票据委派规则与 CredSSP 的完整凭据委派不同。

在普通凭据委派模式下，CredSSP 通过 `authInfo` 将用户凭据委派给目标服务器❹，使服务器能够使用这些凭据建立后续网络身份验证。`TSPasswordCreds` 携带用户密码，`TSSmartCardCreds` 携带智能卡凭据；这里委派的不是一个受限的 Kerberos 服务票据，而是可用于用户身份验证的完整凭据材料。Remote Credential Guard 使用的 `TSRemoteGuardCreds` 不属于这两种普通凭据结构。

这里必须明确一个安全边界：**目标服务器就是凭据的预期接收方，能够解密并取得客户端委派的凭据材料**。TLS 和 GSS 保护数据在传输途中不被第三方读取或篡改，但不会阻止目标服务器本身读取凭据。服务器获得密码或智能卡 PIN 等凭据后，可以代表用户访问其他网络资源；如果目标服务器已被攻陷，攻击者也可能窃取这些凭据并在其他位置重用。因此，CredSSP 不是“服务器看不到密码”的机制，而是将凭据委托给指定服务器的机制。Microsoft 明确指出，CredSSP 会将用户的完整凭据传递给目标服务器，且不具备约束委派的范围限制。

CredSSP 虽然最初是为远程桌面连接设计的，但也可用于其他需要凭据委派的场景。例如，Windows 远程管理（WinRM）支持 CredSSP 身份验证，使远程 PowerShell 会话能够使用客户端委派的凭据访问其他网络系统。

CredSSP 的凭据委派默认关闭。管理员必须通过组策略明确指定允许接收凭据的服务器，相关设置位于“计算机配置 → 管理模板 → 系统 → 凭据委派”，并通过目标服务器的 SPN 限定委派范围。策略可以分别控制默认凭据、提示输入的新凭据和凭据管理器中保存的凭据。即使启用了这些策略，CredSSP 仍然是完整凭据委派，而不是 Kerberos 约束委派；只有在目标服务器可信且经过管理时，才应允许它接收用户凭据。若任务只需要远程管理而不需要将可重用凭据交给目标主机，应优先评估 Remote Credential Guard 或 Restricted Admin 等模式；它们的能力和兼容性并不相同，不能视为 CredSSP 的简单别名。

相关资料：[MS-CSSP：Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cssp/e59164fc-93c5-4c01-b43f-47fcaa7de4c7)、[MS-CSSP：Processing Events and Sequencing Rules](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cssp/385a7489-d46b-464c-b224-f7340e308a5c)、[MS-CSSP：TSRequest](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cssp/6aac4dea-08ef-47a6-8747-22ea7f6d8685)、[MS-CSSP：Security Considerations for Implementors](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cssp/57c0f867-a053-4c11-b47f-dff91c647405)、[MS-CSSP：Appendix A Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cssp/0b458a93-de59-44af-82f1-ebedb585f5c6)、[Microsoft：CredSSP Group Policy Settings](https://learn.microsoft.com/en-us/windows/win32/secauthn/credssp-group-policy-settings)、[Microsoft：Credential Security Support Provider](https://learn.microsoft.com/en-us/windows/win32/secauthn/credential-security-support-provider)、[Microsoft：4622 安全包加载事件](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4622)。接下来，我们讨论其他尚未涉及的身份验证机制。

### 远程凭据保护与受限管理模式

标准远程桌面连接通常通过 CredSSP 完成网络级身份验证，并可能将可重用凭据委派给远程主机。这样，用户可以在远程桌面会话中继续访问其他网络资源，但也意味着目标主机必须被视为凭据的信任边界：如果目标主机被攻陷，攻击者可能在凭据交付后窃取或重用这些凭据。

Windows 提供两种不同的 RDP 安全模式，以减少远程主机上用户凭据的暴露。它们都避免把用户的可重用凭据直接交给远程主机，但其后续网络身份并不相同。

#### Remote Credential Guard

Remote Credential Guard 是 RDP 的凭据保护模式，并不替代 Kerberos。RDP 在建立 NLA 时仍使用 CredSSP；Windows CredSSP 的初始 SPNEGO 认证使用 NTLM，而后续用于访问网络资源的 Kerberos 操作由 Remote Credential Guard 和 RDPEAR 处理。`TSRequest.authInfo` 中的 `TSCredentials.credType` 为 `6` 时，携带的是 `TSRemoteGuardCreds`，而不是普通模式下的 `TSPasswordCreds` 或 `TSSmartCardCreds`。`TSRemoteGuardCreds` 包含登录凭据和可选的安全包补充凭据，具体格式由相应的认证包定义。该结构从 Windows 10 版本 1607 客户端和 Windows Server 2016 服务器开始受支持。在 Windows 实现中，登录凭据采用 `KERB_TICKET_LOGON`：其中 `TicketGrantingTicket` 是 ASN.1 编码的 `KRB_CRED`，`KrbCredInfo.EncryptionKey` 使用 `KERB_RPC_ENCRYPTION_KEY` 结构；此外还包含发给计算机账户的 `ServiceTicket`，其会话密钥用于加密 `KRB_CRED` 的 `EncryptedData`。因此，不能笼统地说远程主机完全收不到 TGT 票据数据；它会收到受保护的票据材料，但不会得到可独立使用该 TGT 的明文会话密钥，也不会收到用户的明文密码。

会话期间，远程桌面中的应用程序需要访问其他网络服务时，目标主机通过 RDP 身份验证重定向虚拟通道（Remote Desktop Protocol: Authentication Redirection，RDPEAR）向客户端转发 Kerberos 操作。客户端负责计算 TGS 请求所需的 HMAC 和认证器，并处理 KDC 返回的、需要相应密钥解密的响应；解密结果中的服务会话密钥材料随后返回目标主机。服务票据本身由 KDC 在 TGS-REP 中返回给目标主机。目标主机因此能够在会话期间以用户身份访问其他网络资源，但不能脱离客户端独立使用用户的 TGT 持续请求新票据。Remote Credential Guard 的保护边界是让关键 Kerberos 操作依赖客户端持有的密钥，而不是让远程主机完全不知道用户的票据身份或任何凭据相关数据。

##### 补充原理：RDPEAR 如何请求服务票据

![Remote Credential Guard：RDPEAR 服务票据请求流程](./image/diagrams/remote-credential-guard-rdpear.svg)

*补充示意图：RDP 服务器收到包含 `KRB_CRED`/TGT 与 `KERB_RPC_ENCRYPTION_KEY` 的登录材料；`KRB_CRED` 的 `EncryptedData` 由发给计算机账户的 `ServiceTicket` 会话密钥加密。后续 TGS 请求中的 HMAC、认证器生成以及 TGS-REP 解密由客户端参与，服务器再使用取得的服务票据访问目标服务。*

这与普通 CredSSP 委派不同：远程主机没有获得可独立使用用户 TGT 的会话密钥，也不能绕过客户端自行完成后续 TGS 请求。客户端断开连接后，RDPEAR 通道关闭，远程主机不能再向客户端请求新的认证计算。不过，此前取得的服务票据仍受各自有效期和目标服务授权规则约束，已经建立的资源连接与登录会话也有自己的生命周期；断开 RDP 连接不会立即清除远程服务器上的所有访问状态。

Remote Credential Guard 有严格的适用条件：

- 客户端必须使用 Kerberos 连接目标主机；如果无法联系域控制器，RDP 可能尝试回退到 NTLM，但 Remote Credential Guard 不允许这种回退，因此连接会失败，而不是降级为 NTLM。
- 目标主机必须允许 RDP 访问，并启用“Remote host allows delegation of nonexportable credentials”策略。
- 该功能只适用于 RDP 直连，不支持通过 Remote Desktop Gateway 或 Remote Desktop Connection Broker 建立的连接；目标服务及其 SPN 必须能够正常使用 Kerberos。

可以使用以下命令为单次远程桌面连接启用 Remote Credential Guard。若目标服务器承载 Remote Desktop Session Host（RDS Host）角色，Microsoft 还要求连接用户是该远程主机的管理员；普通远程桌面主机则按常规 RDP 用户权限控制：

~~~
PS> mstsc.exe /remoteGuard
~~~

若要在组织中部署，还需要配置客户端和远程主机的凭据委派策略。远程主机的组策略路径为“计算机配置 → 管理模板 → 系统 → 凭据委派 → 远程主机允许委派不可导出的凭据”，应设为“已启用”。客户端可以在同一策略节点配置“限制向远程服务器委派凭据”，并选择“要求 Remote Credential Guard”“要求 Restricted Admin”或“限制凭据委派”；最后一种模式优先使用 Remote Credential Guard，在不可用且系统支持时才回退到 Restricted Admin。Remote Credential Guard 允许用户在会话期间以自己的身份访问其他网络资源，但不会把可重用凭据交给远程主机。

#### Restricted Admin 模式

Restricted Admin 模式同样不向远程主机提供用户的可重用凭据，但它与 Remote Credential Guard 的后续身份行为不同。远程主机创建受限的远程登录会话；用户在该会话中访问网络资源时，使用的是远程主机自身的计算机账户身份，而不是原始客户端用户的网络凭据。因此，用户可以执行远程主机上的本地管理任务，但不能依靠该会话以自己的身份对其他服务器执行常规单点登录。

Restricted Admin 模式要求用户在目标主机上具有本地 Administrators 权限。目标主机还必须允许该模式。可以在目标主机的 `HKLM\System\CurrentControlSet\Control\Lsa` 下将 `DisableRestrictedAdmin`（REG_DWORD）设为 `0`，然后在客户端运行：

~~~
PS> mstsc.exe /RestrictedAdmin
~~~

如果需要限制客户端只能使用受保护的远程桌面方式连接，可以通过组策略强制 Remote Credential Guard 或 Restricted Admin，而不是允许客户端在凭据保护模式不可用时静默回退到普通凭据委派。

#### 两种模式的区别

| 特性 | Remote Credential Guard | Restricted Admin |
| --- | --- | --- |
| 用户可重用凭据是否发送到远程主机 | 否 | 否 |
| 身份验证机制 | 仅 Kerberos | 可使用可协商的身份验证机制 |
| 远程会话访问其他网络资源时的身份 | 原始用户身份，通过客户端转发 Kerberos 请求 | 远程主机的计算机账户身份 |
| 以用户身份进行多跳访问 | 支持，会话期间由客户端处理 Kerberos 请求 | 不支持 |
| 目标主机的本地权限要求 | 按正常 RDP 访问权限 | 用户必须是目标主机的本地管理员 |
| 连接限制 | 仅支持 RDP 直连 | 由目标系统和策略支持情况决定 |

因此，Remote Credential Guard 与 Restricted Admin 不能简单视为同一种功能的两种开关：前者保留用户身份的 Kerberos 单点登录能力，但把票据请求留在客户端；后者不保留用户身份的网络单点登录，而是让远程会话使用目标主机的计算机身份。

相关要求和限制见 [Microsoft：Remote Credential Guard](https://learn.microsoft.com/en-us/windows/security/identity-protection/remote-credential-guard)、[MS-CSSP：TSCredentials](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cssp/94a1ab00-5500-42fd-8d3d-7a84e6c2cf03)、[MS-CSSP：TSRemoteGuardCreds](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cssp/7ef8229c-44ea-4c1b-867f-00369b882b38)、[MS-CSSP：Appendix A Product Behavior](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cssp/0b458a93-de59-44af-82f1-ebedb585f5c6)、[MS-RDPEAR：Authentication Redirection Virtual Channel](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-rdpear/2379443a-7f62-4945-a5ff-8eff15d265ce)、[MS-RDPEAR：Requesting a Service Ticket](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-rdpear/47307202-a970-433a-b3f2-45e159ab8318)、[KERB_TICKET_LOGON](https://learn.microsoft.com/en-us/windows/desktop/api/ntsecapi/ns-ntsecapi-kerb_ticket_logon)、[Microsoft：Restricted Admin 模式与凭据保护](https://learn.microsoft.com/en-us/security-updates/SecurityAdvisories/2016/2871997) 和 [Microsoft：Remote Credential Guard 配置要求](https://learn.microsoft.com/en-us/windows/access-protection/remote-credential-guard)。

### 凭据管理器

使用远程桌面时，用户可能需要在每次连接时重新输入密码。之所以需要提供账户密码，是为了让用户在远程桌面会话中继续使用单点登录。不过，Windows 凭据管理器（Credential Manager）通过 Windows Vault 和凭据 API 保存用户选择记住的凭据，供支持该接口的应用程序及 Microsoft 身份验证包在后续连接时使用。远程桌面连接对话框中的“记住我”复选框就是这一功能的应用场景，如图 15-4 所示。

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

这里，我们格式化输出以仅显示用户名和密码。密码列为空，是因为该条目的类型为 `CRED_TYPE_DOMAIN_PASSWORD`。此类型的 `CredentialBlob` 保存明文 Unicode 密码，但 Microsoft 将该字段的读取权限限制给身份验证包；普通应用通过 `CredRead` 读取凭据时，可以获得目标名称、用户名等元数据，却不能读取该密码。NTLM、Kerberos 和 Negotiate 等 Microsoft 身份验证包会在连接相应目标时使用这类凭据。这个限制针对凭据类型和身份验证包的读取路径，并不意味着任意代码只要在 LSASS 进程中运行，就能通过普通 `CredRead` 读取密码。凭据文件存储在用户配置文件中，如代码清单 15-11 所示。参见 [Microsoft：CREDENTIAL 结构](https://learn.microsoft.com/en-us/windows/win32/api/wincred/ns-wincred-credentialw)。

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

这些文件由 Credential Manager 使用 DPAPI 保护，但磁盘上的文件是凭据容器格式，并非可以直接交给 `ProtectedData.Unprotect` 的裸 DPAPI blob。容器中还包含 DPAPI 结构及其元数据；某些由 LSA 保护的凭据还使用了限制普通用户态调用者解密的保护标志。因此，不能仅凭“文件位于当前用户配置文件中”就推断普通进程能够直接解密其中的密码。代码清单 15-12 仍可用于演示：把整个凭据文件直接当作 DPAPI blob 解密会失败。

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

不幸的是，直接调用 `ProtectedData.Unprotect` 会返回“数据无效”。原因不只是 DPAPI 密钥不匹配：首先，输入文件包含 Credential Manager 自身的容器头和元数据，并不是裸 DPAPI blob；其次，域密码凭据可能带有 LSA 专用保护标志，普通应用程序不能按普通用户 DPAPI 数据的方式解密。需要区分“解析凭据文件容器”“解密其中的 DPAPI 数据”和“读取仅供身份验证包使用的域密码 CredentialBlob”这三个步骤。

处理这类凭据文件时，必须区分凭据容器、DPAPI 主密钥和 Credential Manager 的 LSA 保护标志。对用户配置文件中的凭据文件进行离线解密，首先需要取得对应用户的 DPAPI 主密钥：本地用户的主密钥由该用户密码派生的密钥保护；域用户的主密钥还可以通过 Active Directory 域控制器保存的 DPAPI 备份密钥恢复。`SECURITY` hive 中的 `DPAPI_SYSTEM` LSA secret 用于系统或服务身份的系统范围 DPAPI 主密钥，不能替代普通用户主密钥。即使取得用户主密钥，LSA 写入的系统保护标志仍会影响普通 `CryptUnprotectData` 路径；离线工具必须正确处理该标志和凭据容器格式。另一条路径是通过 LSASS 内部的凭据管理器接口读取或备份凭据。Mimikatz 等工具提供 DPAPI 相关解密功能，但仍需要与目标凭据匹配的主密钥或域备份密钥。相关机制见 [Microsoft：DPAPI 备份密钥](https://learn.microsoft.com/en-us/windows/win32/seccng/cng-dpapi-backup-keys-on-ad-domain-controllers)、[SpecterOps：Offensive DPAPI With Nemesis](https://specterops.io/blog/2026/03/04/offensive-dpapi-with-nemesis/) 和 [James Forshaw：Dumping Stored Credentials with SeTrustedCredmanAccessPrivilege](https://www.tiraniddo.dev/2021/05/)。

Windows Vista 起，Credential Manager 提供受信任调用者的凭据备份/恢复路径。`SeTrustedCredmanAccessPrivilege` 是访问该路径所需的用户权利，不是普通 `CredRead` 的通用读取权限。Microsoft 的安全策略文档指出，该特权默认只分配给 Winlogon 服务，不应授予其他账户或进程，因为保存的用户凭据可能因此暴露。参见 [Microsoft：Access Credential Manager as a trusted caller](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/access-credential-manager-as-a-trusted-caller)。`CredBackupCredentials` 是 Windows 提供的凭据备份接口，但它没有列入公开的 WinCred API 文档集合；其实现会检查 `SeTrustedCredmanAccessPrivilege`，并可将指定登录会话中的凭据备份到文件。备份数据可能包含受保护的域密码凭据。该接口的行为和调用要求见 [James Forshaw：Dumping Stored Credentials with SeTrustedCredmanAccessPrivilege](https://www.tiraniddo.dev/2021/05/)。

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

我们首先打开 Winlogon 进程，并复制其主令牌 ❶。接下来，获取需要备份的用户令牌副本；本例使用当前进程的令牌 ❷。随后，线程模拟从 Winlogon 复制的令牌 ❸，启用 `SeTrustedCredmanAccessPrivilege`，再调用 `Backup-Win32Credential`。该命令是 NtObjectManager 对 `CredBackupCredentials` 内部接口的封装，不是普通应用可依赖的公开 `CredRead` 替代接口。

该命令返回包含备份的字节数组。该字节数组采用专有格式，因此我们选择其所有 Unicode 字符串，并查找以字符串 `Domain:` 开头的字符串 ❹。我们可以看到存储的远程桌面服务凭据，包括名称和密码。

凭据管理器是存储供 LSA 安全包（如 NTLM、Kerberos 和 CredSSP）使用的凭据的更好位置，而不是用户可访问的文件。然而，这并不意味着您应该使用它。虽然披露凭据需要一些工作，但像任何保护机制一样，它必须在某个时刻提供未加密的值，攻击者随后可以提取这些值。

### 附加请求属性标志

在创建客户端或服务器身份验证上下文时，您可以指定一组请求属性标志来改变身份验证的行为。在前面的章节中，我们已经看到了对签名和密封、以及委派和相互身份验证的支持。尽管如此，还是值得强调一下Kerberos和NTLM支持的其他几个标志。

#### 匿名会话

如果客户端不需要以某个具体用户身份访问目标服务，可以在支持该功能的安全包中请求*匿名会话*（NULL session）。本节的示例针对 Windows NTLM 安全包：客户端不提供用户密码或 NTLM 响应，服务器在允许匿名访问的前提下，为 `ANONYMOUS LOGON` 创建网络登录令牌。该令牌不代表某个已验证用户，也不提供可用于常规签名和加密的用户会话密钥；目标服务是否允许匿名访问，仍由服务器端策略和资源 ACL 决定。可以在创建客户端上下文时指定 `NullSession` 请求属性，如代码清单 15-14 所示。




```
PS> $client = New-LsaClientContext -CredHandle $credout `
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

下面的 Kerberos 输出需要特别谨慎地解释。它是本实验中 SSPI 封装返回的格式化结果，并不构成一个符合 RFC 4120 的有效 Kerberos AP-REQ。标准 `KRB_AP_REQ` 必须包含服务票据和认证器；空的 Ticket 与 Authenticator 不能完成 Kerberos 客户端/服务器认证。不要将该输出理解为 Windows 已经通过普通 Kerberos 票据交换建立了一个匿名用户会话。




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


*代码清单 15-16：匿名状态下 SSPI 封装的 Kerberos 格式化占位输出（非有效线上 AP-REQ）*

代码清单 15-16 展示的是封装层对该状态的表示，不应将其当作线上可验证的 Kerberos `KRB_AP_REQ`。RFC 4120 的 AP-REQ 必须包含票据和认证器；若网络捕获中出现空票据/空认证器的占位数据，应先确认它是否真的被发送，以及具体 SSP 如何处理，不能仅凭格式化输出断言 Kerberos 匿名认证已经成功。Windows 常见的 NULL 会话示例是 NTLM 匿名会话，而不是将空 AP-REQ 当作标准 Kerberos 认证。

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

*企业认证能力*（`enterpriseAuthentication`，SID `S-1-15-3-8`）是 AppContainer 的受限能力。具备该能力的低盒进程可以在受支持的企业身份验证场景中，通过 SSPI 使用用户登录会话中的 Windows 域凭据，例如建立 Kerberos 或 NTLM 安全上下文。它授予的是企业身份验证能力，不会取消 AppContainer 的网络能力限制，也不会绕过目标服务器的身份验证和资源授权。

企业认证能力主要用于企业内部的业务应用程序。它属于受限能力，Microsoft Store 应用必须经过相应审核，不能像普通网络能力一样随意声明。代码清单 15-20 是研究实验：脚本直接创建一个带有该 Capability SID 的 LowBox 令牌，用于观察 LSA 的行为；这不代表普通商店应用可以绕过能力声明和审核要求。相关资料见 [Microsoft：Networking basics](https://learn.microsoft.com/en-us/windows/uwp/networking/networking-basics)、[Microsoft：App capability declarations](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/app-capability-declarations) 和 [Microsoft：AllowUnprivilegedProxyAuth 注册表值](https://support.microsoft.com/en-us/servicing/os/windows-10/2020/09/description-of-the-allowunprivilegedproxyauth-registry-value)。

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

低盒进程在特定条件下可以使用登录会话凭据向系统配置的 HTTP 代理进行身份验证。此例外针对由系统代理配置或自动代理发现注册的代理端点，并不是允许低盒进程把任意服务器伪装成代理。Microsoft 还记录了 Windows 10 1709 至 2004 的特定企业版、教育版和 IoT Enterprise 版本中的 `AllowUnprivilegedProxyAuth` 注册表值：该值为非零时，未声明 `enterpriseAuthentication` 的 UWP 和 Application Guard 应用也可以自动向 HTTP 代理进行身份验证；未创建该值时默认按 `1` 处理。Microsoft 特别警告，启用此行为会让应用接触到 NTLM 身份验证流量，增加中间人、字典和暴力破解风险；设置为 `0` 则禁止这些应用自动使用默认凭据向代理进行身份验证。该值是特定 Windows 版本的系统级兼容设置，不是 `enterpriseAuthentication` 能力的等价替代。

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

此代理例外的设计意图是将默认凭据限制在已批准的 HTTP 代理目标上；目标名称检查是 LSA 的安全边界之一。但它不是可以脱离实现版本而单独依赖的协议保证。历史上的 LSA 目标名称验证缺陷曾使低盒进程绕过代理检查，后文介绍的两个案例均已报告并修复。Kerberos 的 SPN 和服务密钥匹配可以提供额外检查，但不能弥补调用方或 LSA 对目标名称解析不正确的问题。

#### 使用显式凭据进行认证

最后一个选项，如代码清单 15-22所示，是在创建提供给客户端认证上下文的凭据句柄时指定显式凭据。

```
PS> $cred = New-LsaCredentialHandle -Package "Negotiate" -UseFlag Outbound `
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

##### 历史上的代理检查绕过与修复

以下是研究者在旧版 Windows AppContainer / LSA 实现中发现的历史缺陷，用于说明为什么目标名称检查必须经过严格验证。它们不是当前系统中受支持的使用方式；在评估实际环境时，应以已安装安全更新的系统行为为准。

最初的 AppContainer 企业身份验证能力绕过来自 LSA 对客户端身份验证请求的目标名称检查。对于不具备 `enterpriseAuthentication` 能力的 AppContainer，LSA 原本只应允许其使用登录会话凭据向系统配置的 HTTP 代理进行身份验证。Project Zero 对旧版实现的分析显示：当调用者提供 `InitializeSecurityContext` 的 `TargetName` 时，LSA 会调用 `LsapIsTargetProxy` 检查目标是否为已注册代理；但检查返回 false 时，代码只是设置 `FLAG_INVALID_PROXY`，仍继续处理请求，没有拒绝建立身份验证上下文。因此，AppContainer 可以提供一个目标名称，在缺少相应能力的情况下仍使用用户登录会话凭据向网络服务进行身份验证。该问题对应 [CVE-2020-1509](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2020-1509)，相关分析见 Project Zero 的 [AppContainer Enterprise Authentication Capability Bypass](https://project-zero.issues.chromium.org/issues/42451141)。

CVE-2020-1509 的修复之后，代理目标检查仍存在 SPN 解析缺陷。SPN 的形式为 `ServiceClass/ServiceInstance:port/ServiceName`，其中 `ServiceName` 是可选组件。LSA 使用 `DsCrackSpn2` 拆解 SPN，却把可选的 `Service Name` 组件当作代理主机名，而实际服务主机位于 `Service Instance` 组件。攻击者可以构造 `CIFS/fileserver.domain.com/proxy.domain.com`：LSA 检查最后的 `proxy.domain.com` 并将其识别为已注册代理，而 SMB 根据 `CIFS/fileserver.domain.com` 选择实际服务。额外的 `Service Name` 不会改变 SMB 使用的服务实例，因此认证请求仍可到达文件服务器。该残余绕过后来对应 [CVE-2020-17162](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2020-17162)。Microsoft 对 `AllowUnprivilegedProxyAuth` 的后续说明也覆盖了关闭这类自动代理凭据认证的系统级设置。

2021 年又发现一个独立的 Kerberos 绕过，它不依赖上述 `Service Name` 解析错误。Kerberos 安全包支持 `SECBUFFER_NEGOTIATION_INFO` 和 `SECBUFFER_TARGET_HOST` 等输入缓冲区，这些缓冲区可以影响最终用于 Kerberos 票据请求的 SPN。LSA 的代理检查可能根据一个目标名称判断请求是否指向代理，而 Kerberos 安全包随后使用另一个 SPN 请求票据。这样，调用者可以让 LSA 检查通过代理条件，却取得面向其他服务的 Kerberos 票据。Project Zero 在 [Kerberos AppContainer Enterprise Authentication Capability Bypass](https://project-zero.issues.chromium.org/issues/42451287) 中记录了该问题；该问题对应 [CVE-2021-31962](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2021-31962)，已由后续 Windows 安全更新修复。

##### 相关但独立的 NTLM loopback 行为

另有一项 NTLM loopback 行为与上述代理检查绕过不同。在 Windows 10 1803/1809 的研究案例中，调用者向 `AcquireCredentialsHandle` 提供 `SEC_WINNT_AUTH_IDENTITY_EX`，其中设置用户名和域、但不提供密码时，本机 NTLM loopback 身份验证可能返回一个网络登录令牌，而不是通常的调用者令牌副本。该行为对应 [CVE-2019-0543](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2019-0543)。原始研究只提出它在授予 `enterpriseAuthentication` 能力的 AppContainer 中也许可用，并未确认这一点；因此不能把它描述成 CVE-2020-1509 的成因，也不能将其等同于代理目标检查绕过。

如果环境不需要低盒应用自动使用登录会话凭据向 HTTP 代理进行身份验证，可以评估将 `HKLM\System\CurrentControlSet\Control\Lsa\AllowUnprivilegedProxyAuth`（REG_DWORD）设为 `0`。Microsoft 对该值的说明指出：未创建该值时默认行为为启用；设为 `0` 后，未声明 `enterpriseAuthentication` 能力的 UWP 和 Application Guard 应用不再自动使用默认凭据向 HTTP 代理认证；依赖该功能的应用可能因此无法通过代理完成单点登录。该文档明确列出的适用范围是 Windows 10 1709 及后续若干 Enterprise、Education 和 IoT Enterprise 版本；部署时应核对目标系统版本，而不要假设此注册表值在所有 Windows SKU 上的行为完全相同。该值也是 Microsoft 针对残余的非特权代理自动认证绕过所记录的缓解设置之一。参见 [Microsoft：AllowUnprivilegedProxyAuth](https://support.microsoft.com/en-us/topic/description-of-the-allowunprivilegedproxyauth-registry-value)。

### 身份验证审计事件日志

本章最后介绍交互式身份验证与网络身份验证过程中生成的审计数据。在监控企业网络时，管理员可能需要了解哪些用户曾尝试向 Windows 系统进行身份验证。通过分析审计日志，可以识别用户在特定计算机上的身份验证尝试，并区分成功与失败的记录。

身份验证审计记录与第 9 章介绍的对象访问审计事件一样，都保存在 Windows 安全事件日志中。可以使用相同的日志查询方式，根据事件 ID 筛选需要分析的记录。下面列出几种重要的身份验证审计事件：

这些事件来自不同的系统组件，不能把它们当作同一条认证流程的重复记录。4624/4625 在创建或尝试创建登录会话的目标计算机上记录结果；4768/4771/4772 记录域控制器处理 Kerberos AS/TGT 请求的结果，4769/4770/4773 记录域控制器处理 TGS 服务票据请求或续订的结果；4776 则记录负责验证凭据的权威计算机处理 NTLM 凭据验证的结果。Kerberos 服务票据签发成功（4769）并不表示目标服务已经接受 AP-REQ，更不表示用户通过了该服务的资源授权检查。相关事件还取决于目标系统和域控制器上是否启用了对应的高级审核策略；没有事件记录不等于没有发生认证。

| 事件 ID | 含义 | 主要位置 / 说明 |
| --- | --- | --- |
| 4624 | 账户成功登录。 | 登录发生的目标计算机；包含登录类型、身份验证包和 Logon ID。 |
| 4625 | 账户登录失败。 | 登录发生的目标计算机；包含失败状态和子状态。 |
| 4634 | 登录会话结束。 | 登录发生的目标计算机；可用 Logon ID 与 4624 关联。 |
| 4647 | 用户发起注销。 | 记录用户请求注销，不等同于 4634 的会话终止事件。 |
| 4648 | 使用显式凭据尝试登录。 | 记录调用者、目标账户和目标服务器等信息；不代表身份验证一定成功。 |
| 4768 | 请求 Kerberos TGT。 | 仅域控制器；记录 AS 交换与 TGT 签发。 |
| 4769 | 请求 Kerberos 服务票据。 | 仅域控制器；记录 TGS 请求、目标服务和票据加密信息。 |
| 4770 | 续订 Kerberos 服务票据。 | 仅域控制器；记录服务票据续订。 |
| 4771 | Kerberos 预身份验证失败。 | 仅域控制器；记录 AS 预身份验证阶段的失败。 |
| 4772 | Kerberos TGT 请求失败。 | 仅域控制器；记录未能签发 TGT 的请求。 |
| 4773 | Kerberos 服务票据请求失败。 | 仅域控制器；记录未能签发服务票据的请求。 |
| 4776 | NTLM 凭据验证。 | 对域账户由权威域控制器记录；对本地账户由权威本机记录，不说明最终访问的目标服务器。 |
| 4778 | 终端服务会话重新连接。 | 记录 RDP / Terminal Services 会话重新连接。 |
| 4779 | 终端服务会话断开。 | 记录 RDP / Terminal Services 会话断开，不等同于注销。 |

4769 事件的 XML 结构还会随 Windows 更新而演进：Windows Server 2016 及更高版本在安装 2025 年 1 月 14 日或之后的安全累积更新后，会记录更新版本的 4769 事件，增加账户/服务加密类型和可用密钥等字段。分析工具应按 XML 中的 `Data Name` 读取字段，不要假定 `EventRecord.Properties` 的位置在不同事件版本中固定不变。

这些事件由不同的高级审核子类别控制：4624/4625/4648 主要与 **Audit Logon** 有关；4768/4771/4772 与 **Audit Kerberos Authentication Service** 有关；4769/4770/4773 与 **Audit Kerberos Service Ticket Operations** 有关；4776 与 **Audit Credential Validation** 有关。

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

事件记录包含多种信息，但并非每个字段都适用于所有登录类型。记录首先列出发起身份验证请求的账户信息。在交互式身份验证场景中，发起请求的主体可能是 SYSTEM 等特权账户。接下来的登录信息（Logon Information）包含常见登录类型包括：0（System）、2（Interactive，交互式）、3（Network，网络）、4（Batch，批处理）、5（Service，服务）、7（Unlock，解锁）、8（NetworkCleartext，网络明文身份验证类型：密码以未哈希形式交给本机身份验证包，但不表示密码在网络上传输为明文）、9（NewCredentials，为出站连接指定新凭据）、10（RemoteInteractive，远程交互式/RDP）、11（CachedInteractive，使用缓存域凭据的交互式登录）、12（CachedRemoteInteractive，远程交互式登录的缓存审计类型）和 13（CachedUnlock，缓存解锁审计类型）。12 和 13 主要用于内部审计；这些类型描述登录会话的创建或恢复方式，不代表该会话已经访问了某项资源。该部分还会指出是否使用了受限管理模式（Restricted Admin Mode），以及对应的令牌是否已提升权限。随后，记录会列出 `Impersonation Level`。它描述服务进程能够以何种级别代表客户端身份执行操作：`SecurityAnonymous`（事件中通常显示为空）不允许服务器取得客户端身份信息；`SecurityIdentification` 允许读取身份信息但不能模拟客户端；`SecurityImpersonation` 允许在本机模拟；`SecurityDelegation` 才可能将该身份用于远程系统。该字段不等同于令牌的 `TokenType`，也不表示某个线程此刻一定正在模拟客户端。

下一部分记录身份验证成功后创建的登录会话信息，包括用户的 SID、账户名称及所属域。本例的 `Logon ID` 标识新建的登录会话；`Linked Logon ID` 标识与之配对的另一个登录会话。在启用 UAC 的管理员交互式登录中，这通常对应同一用户的提升与未提升登录会话。`Elevated Token: Yes` 描述的是当前事件所记录的这个登录令牌；若要确认配对会话的具体状态，应再按 `Linked Logon ID` 查询对应事件或令牌，不能只从该字段推断另一会话一定处于未提升状态。`Logon ID` 是本机登录会话的 LUID，对应访问令牌中的 `AuthenticationId`；它不是 Terminal Services 的 `SessionId`，也不是跨计算机通用的标识。可用它关联同一台计算机上的 4624、4634、4672 等事件。若没有配对登录会话，`Linked Logon ID` 通常为 `0x0`。`Logon GUID` 则可在被记录且非全零时，用于将目标计算机上的 4624 与域控制器上的 4769 等事件关联起来。若 `Logon GUID` 为全零或未记录，就不能依赖它完成跨主机关联。

接下来是与此次登录请求关联的进程信息。本例记录的是 `winlogon.exe`；它是事件所记录的登录请求进程，不应仅凭事件字段就断言它是应用层直接调用 `LsaLogonUser` 的唯一代码路径。最后两个部分分别记录网络信息和其他身份验证细节。`Logon Process` 是向 LSA 发起登录请求的受信任登录进程名称；`Authentication Package` 则是实际执行凭据验证的身份验证包，两者不是同一个概念。本例的登录进程为 `User32`，身份验证包为 `Negotiate`，由 Negotiate 根据目标信息、可用凭据和策略选择合适的认证协议。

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

第一部分记录身份验证失败时提供的目标账户信息。`TargetUserSid` 在账户尚未解析或登录失败的某些路径中可能显示 `S-1-0-0`（NULL SID）；这不是 `alice` 的实际 SID，也不能仅凭这个值判断账户不存在。应结合 `TargetUserName`、`TargetDomainName`、`Status` 和 `SubStatus` 一起分析。接下来的失败信息（Failure Information）包含 `Status` 和 `SubStatus` 两个 NTSTATUS 值。`Status` 通常表示较宽泛的失败类别；`SubStatus` 在可用时进一步说明具体原因。本例的 `Status` 是 `STATUS_LOGON_FAILURE`（`0xC000006D`），`SubStatus` 是 `STATUS_WRONG_PASSWORD`（`0xC000006A`）。在 4625 事件中，常见值包括：

| NTSTATUS | 含义 |
| --- | --- |
| `0xC000006D` `STATUS_LOGON_FAILURE` | 登录失败的通用状态，可能是用户名或认证信息错误。 |
| `0xC000006A` `STATUS_WRONG_PASSWORD` | 密码错误。 |
| `0xC0000064` `STATUS_NO_SUCH_USER` | 账户不存在。 |
| `0xC0000072` `STATUS_ACCOUNT_DISABLED` | 账户已禁用。 |
| `0xC0000234` `STATUS_ACCOUNT_LOCKED_OUT` | 账户已锁定。 |
| `0xC0000071` `STATUS_PASSWORD_EXPIRED` | 用户密码已过期。 |
| `0xC000006F` `STATUS_INVALID_LOGON_HOURS` | 不在允许的登录时间内。 |
| `0xC0000070` `STATUS_INVALID_WORKSTATION` | 来源工作站不允许该账户登录。 |
| `0xC000015B` `STATUS_LOGON_TYPE_NOT_GRANTED` | 未授予所请求的登录类型。 |
| `0xC0000193` `STATUS_ACCOUNT_EXPIRED` | 账户已过期。 |
| `0xC000005E` `STATUS_NO_LOGON_SERVERS` | 当前没有可处理登录请求的登录服务器。 |

这些值可能出现在 `Status` 或 `SubStatus`；应以实际事件字段为准。`SubStatus = 0x0` 表示事件没有提供更具体的子状态，并不意味着 4625 登录成功。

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

参考：[Microsoft：4624 成功登录事件](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4624)、[4625 登录失败事件](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625)、[4634 注销事件](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4634)、[4647 用户发起注销](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4647)、[4648 显式凭据登录尝试](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4648)、[4768 Kerberos TGT 请求](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4768)、[4769 Kerberos 服务票据请求](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4769)、[4770 Kerberos 服务票据续订](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4770)、[4771 Kerberos 预身份验证失败](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4771)、[4772 Kerberos TGT 请求失败](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4772)、[4773 Kerberos 服务票据请求失败](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4773)、[4776 NTLM 凭据验证](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4776)、[4778 终端服务会话重新连接](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4778)、[4779 终端服务会话断开](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4779)、[MS-ERREF：NTSTATUS Values](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-erref/596a1078-e883-4972-9bbc-49e60bebca55)。

### 工作示例

最后，让我们通过一些使用本章所学命令的工作示例来结束。

#### 识别身份验证失败的原因

我在前一节中提到，当身份验证过程失败时，事件日志中会显示两个状态代码：主状态，通常是STATUS_LOGON_FAILURE，以及子状态，如STATUS_WRONG_PASSWORD。事件 4625 同时记录 `Status` 和 `SubStatus`。`Status` 通常给出较宽泛的失败类别，`SubStatus` 在可用时进一步指出原因；事件查看器中的 `Failure Reason` 是面向用户的资源字符串，不能代替原始数值。常见情况是 `Status = 0xC000006D`（`STATUS_LOGON_FAILURE`），而 `SubStatus` 进一步指出密码错误或账户不存在。让我们编写一个快速脚本来分析事件日志记录，并自动将子状态代码转换为消息。

我们必须解决的第一个直接问题是如何从事件日志记录中获取子状态代码。你可以尝试手动从文本消息中解析它。然而，不同语言的消息会有所不同，你可能无法依赖诸如SubStatus这样的文本字符串的存在。不过，事件日志记录确实将其所有重要信息作为单独的属性存储，你可以通过事件日志记录对象上的Properties属性查询这些属性。代码清单 15-27显示了此类查询生成的输出。




```
PS> $record = Get-WinEvent -FilterHashtable @{logname='Security';id=@(4625)} | Select-Object -First 1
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
❶ PS> function ConvertTo-NtStatusName {
    param(
        [AllowNull()]
        [AllowEmptyString()]
        [string]$HexValue
    )

    if ([string]::IsNullOrWhiteSpace($HexValue) -or $HexValue -eq "-") {
        return $null
    }

    $digits = $HexValue -replace '^0[xX]', ''
    $unsigned = [Convert]::ToUInt32($digits, 16)
    if ([long]$unsigned -gt 2147483647) {
        $status = [int]([long]$unsigned - 4294967296)
    } else {
        $status = [int]$unsigned
    }

    (Get-NtStatus -Status $status).StatusName
}

PS> function Get-AuthFailureStatus {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory, Position = 0, ValueFromPipeline)]
        $Record
    )

    PROCESS {
        [PSCustomObject]@{
            TimeCreated    = $Record.TimeCreated
            UserName       = $Record.TargetUserName
            DomainName     = $Record.TargetDomainName
            StatusCode     = $Record.Status
            StatusName     = ConvertTo-NtStatusName $Record.Status
            SubStatusCode  = $Record.SubStatus
          ❷ SubStatusName  = ConvertTo-NtStatusName $Record.SubStatus
        }
    }
}

❸ PS> Get-NtToken -Logon -User $env:USERNAME -Domain $env:USERDOMAIN -Password "InvalidPassword"
PS> Get-NtToken -Logon -User "NotARealUser" -Domain $env:USERDOMAIN -Password "pwd"
❹ PS> Get-WinEvent -FilterHashtable @{logname='Security';id=@(4625)} |
Sort-Object TimeCreated -Descending | Select-Object -First 2 |
Get-EventLogProperty | Get-AuthFailureStatus
TimeCreated           UserName      DomainName  StatusName              SubStatusName
-----------           --------      ----------  ----------              -------------
2/24      1:15:06 PM  alice         MINERAL     STATUS_LOGON_FAILURE    STATUS_WRONG_PASSWORD
2/24/     1:14:45 PM  NotARealUser  MINERAL     STATUS_LOGON_FAILURE    STATUS_NO_SUCH_USER
```


*代码清单 15-29：解析身份验证失败属性并转换其子状态代码*

我们首先定义一个函数，将记录属性转换为更容易分析的对象❶。除了时间戳、用户名和域名，还保留原始 `Status` / `SubStatus` 十六进制值，并分别将它们转换为 NTSTATUS 名称❷。`ConvertTo-NtStatusName` 先把无符号十六进制值转换为 32 位有符号整数，因为 `Get-NtStatus -Status` 接收的是 `Int32`；这样可以正确处理最高位为 1 的 NTSTATUS 值，而不会发生有符号整数溢出。保留原始代码也很重要，便于在名称未知或版本差异时回查。

然后，我们执行两次失败的身份验证以在事件日志中生成一些条目❸。`Get-WinEvent` 默认按最新时间优先返回记录；示例显式按时间降序排序并选取最新两条，使输出顺序稳定❹。在生成的输出中，我们可以看到两个条目。第一个的子状态为STATUS_WRONG_PASSWORD，表明用户有效但密码错误。第二个的子状态为STATUS_NO_SUCH_USER，表明用户不存在。

#### 使用安全通道提取服务器的TLS证书

接下来，通过一个简单示例了解如何使用 Schannel 与 Web 服务器建立 TLS 连接，并提取服务器证书供后续检查。请注意，本例使用 `ManualCredValidation`，因此 Schannel 不会自动验证证书链和目标主机名；脚本只负责取得证书，不能据此判断服务器身份可信或证书有效。

请注意，获取服务器证书的方法可能比此示例中采用的方法更好。例如，大多数Web浏览器允许你通过浏览到服务器来显示和导出证书。然而，这不会帮助你了解安全通道的工作原理。首先，将代码清单 15-30的内容复制到脚本文件*get_server_cert.ps1*中。




```
❶ param(
    [Parameter(Mandatory, Position = 0)]
    [string]$Hostname,
    [int]$Port = 443,
    [int]$TimeoutMilliseconds = 10000
)

$ErrorActionPreference = "Stop"

❷ function Get-SocketClient {
    param(
        [Parameter(Mandatory)]
        $Socket,
        [int]$Timeout = 10000
    )

    $Socket.ReceiveTimeout = $Timeout
    $Socket.SendTimeout = $Timeout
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
    if ($header.Length -ne 5) {
        throw "Incomplete TLS record header."
    }

    $length = ([int]$header[3] -shl 8) -bor [int]$header[4]
    if ($length -gt 18432) {
        throw "TLS record exceeds the permitted record size."
    }

    $data = @()
  ❹ while($length -gt 0) {
        $next = $reader.ReadBytes($length)
        if ($next.Length -eq 0) {
            throw "Unexpected end of TLS stream."
        }
        $data += $next
        $length -= $next.Length
    }

    Get-LsaAuthToken -Token ($header + $data)
}

❺ Use-NtObject($socket = [System.Net.Sockets.TcpClient]::new($Hostname, $Port)) {
    $tcp_client = Get-SocketClient -Socket $socket -Timeout $TimeoutMilliseconds

  ❻ $credout = New-LsaCredentialHandle -Package "Schannel" -UseFlag Outbound
    $client = New-LsaClientContext -CredHandle $credout -Target $Hostname `
-RequestAttribute ManualCredValidation

  ❼ while($true) {
      ❽ if ($client.Token.Length -gt 0) {
            $tcp_client.Writer.Write($client.Token.ToArray())
            $tcp_client.Writer.Flush()
        }

        if (Test-LsaContext -Context $client) {
            break
        }

      ❾ $record = Read-TlsRecordToken -Client $tcp_client
        Update-LsaClientContext -Client $client -Token $record
    }

  ❿ $client.RemoteCertificate
}
```

*代码清单 15-30：用于读取 TLS 服务器证书的脚本*

我们首先定义服务器主机名、TCP 端口和读取/写入超时❶。HTTPS 通常使用 443 端口，但 TLS 并不局限于此端口；脚本现在会实际使用传入的 `$Port`，而不是把连接端口写死为 443。

接着，我们定义了几个函数。第一个函数 `Get-SocketClient` 将 TCP 客户端对象转换为 `BinaryReader` 和 `BinaryWriter`❷。TLS 协议具有相对简单的二进制记录结构，因此使用这些类可以更轻松地解析网络流量。

第二个函数 `Read-TlsRecordToken` 从服务器读取单个 TLS 记录，并将其作为身份验证令牌返回❸。TLS 记录头固定为 5 字节，因此代码先检查头部是否完整，再读取记录长度并拒绝超出记录上限的输入。由于 TCP 是字节流，记录负载可能分多次到达；读取循环会持续读取，直到收齐该记录的负载❹。

现在进入脚本的主体部分。我们首先通过脚本参数提供的主机名和 TCP 端口建立 TCP 连接❺。然后，将套接字转换为读取器和写入器对象。接下来，我们创建 Schannel 凭据和客户端上下文❻，将客户端上下文的目标设置为主机名，并启用手动凭据验证，因为在此示例中我们并不关心服务器证书是否有效。

现在，我们循环处理客户端上下文❼：如果 Schannel 生成了输出令牌，就先将其写入并刷新 TCP 流❽；若上下文仍未完成，再读取服务器返回的 TLS 记录并交给 Schannel 处理❾。即使某次更新后上下文已报告完成，也要先发送该次调用生成的最终输出令牌（如果存在），因此循环在发送令牌后再检查完成状态。

循环会继续读取和处理服务器记录，直到客户端安全上下文完成或发生异常。最后，脚本返回 Schannel 观察到的服务器证书❿。由于使用了 `ManualCredValidation`，返回证书只表示已取得证书对象，不代表证书链、有效期、吊销状态或主机名匹配已经通过验证。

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

本章首先介绍 SSPI 如何通过安全缓冲区在应用与安全包之间传递数据，以及这些缓冲区在身份验证、签名和加密中的用法。随后介绍 Negotiate：应用可以让双方在可用机制和策略允许的范围内协商，而不是预先写死一种认证协议。协商本身也不等于建立了安全上下文；应用仍要检查最终返回状态。

本章还介绍了用于 TLS 的 [Schannel](https://learn.microsoft.com/en-us/windows/win32/secauthn/secure-channel) 和面向凭据委派场景的 CredSSP。选择哪一个安全包取决于应用需要的安全服务，而不是它是否比 NTLM 或 Kerberos 更复杂。匿名上下文、只允许识别的上下文，以及 AppContainer 的网络身份验证限制，也分别说明了服务知道来访者是谁，与服务能代表对方做什么，是两个问题。

最后，本章介绍了用于追踪身份验证的安全审计事件。读日志时，先看事件记录在哪台计算机，以及它记录的是哪一步。例如，[4768](https://learn.microsoft.com/windows/security/threat-protection/auditing/event-4768) 只在域控制器上记录 Kerberos TGT 请求；[4624](https://learn.microsoft.com/windows/security/threat-protection/auditing/event-4624) 则在建立登录会话的目标计算机上记录成功登录。看到票据事件，不等于目标服务上已经建立会话，更不等于访问了某项具体资源。

### 结语

本卷从安全参考监视器（Security Reference Monitor，SRM）和访问令牌，延伸到访问检查、身份验证及相关安全包，并通过实验示例展示了其中的关键机制。

本卷的脚本无法覆盖所有功能组合。进一步实验时，可以查阅 NtObjectManager 模块中各命令的帮助信息，并在隔离的 Windows 虚拟机中观察不同参数和调用路径的行为。若实验导致系统崩溃，应保留转储并结合调试信息分析触发条件和根因；蓝屏本身并不能证明存在安全漏洞。

本章之后附有一些参考资料：附录A 包含设置域网络进行测试的指南，附录B 包含SDDL别名列表。

## A. 构建用于测试的Windows域网络

本书多个章节提及了一个可用于测试目的的Windows域网络。虽然您无需搭建这样的网络即可跟随章节内容，但您可以使用它来运行示例，然后修改提供的命令以观察不同的结果。如果您手头没有合适的Windows域网络用于测试，本附录将指导您通过虚拟机搭建一个。

建议在虚拟机里运行这些实验，并在关键步骤前保存快照，便于回到已知状态。虚拟机本身并不会自动隔离网络：开始前仍应确认虚拟交换机和网络连通范围，避免把实验域接入日常办公或生产网络。快照用于回滚实验环境，不替代正式备份。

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


下一步是为虚拟机配置一个新网络，如 Listing A-1 所示。这将使您能够完全控制域网络配置的各个方面，并将其与您的真实网络隔离。




```
PS> New-VMSwitch -Name "Domain Network" -SwitchType Internal
PS> $index = (Get-NetAdapter |
Where-Object Name -Match "Domain Network").ifIndex
PS> New-NetIPAddress -IPAddress 192.168.99.1 -PrefixLength 24 `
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
  ❶ New-VM -Name $VmName -MemoryStartupBytes 2GB -Generation 2 `
-NewVHDPath "$VmDirectory\$VmName\$VmName.vhdx" -NewVHDSizeBytes 80GB `
-Path "$VmDirectory" -SwitchName "Domain Network"
  ❷ Set-VM -Name $VmName -ProcessorCount 2 -DynamicMemory
  ❸ Add-VMScsiController -VMName $VmName
    Add-VMDvdDrive -VMName $VmName -ControllerNumber 1 -ControllerLocation 0 `
-Path $InstallerImage
    $dvd = Get-VMDvdDrive -VMName $VmName
    Set-VMFirmware -VMName $VmName -FirstBootDevice $dvd
}
```


*清单 A-2：定义 New-TestVM 函数*

New-TestVM 函数接收虚拟机名称，以便创建 DVD 映像的安装路径和虚拟机资产的基目录。我们首先调用 New-VM 命令来创建虚拟机 ❶。代码将启动内存设置为 2GB，并创建一个 80GB 的虚拟硬盘。（如果你愿意，可以增加这些大小。）我们还将默认网络适配器分配给我们之前在清单 A-1中创建的“域网络”交换机。

接下来，我们使用 Set-VM 命令配置一些 New-VM 未公开的虚拟机选项 ❷。我们为虚拟机分配两个 CPU，因为我发现现代版本的 Windows 在只有一个 CPU 的情况下运行会比较吃力。如果你的宿主机有多个 CPU 核心，可以增加 CPU 数量。

我们还启用了动态内存。这允许 Windows 根据需要调整虚拟机的内存使用量。我发现通常服务器安装运行时仅使用约 2GB 内存，但可能会更多，尤其是客户端。动态内存可以根据需要增加或减少分配的内存。

最后，我们在虚拟 SCSI 控制器上设置一个 DVD 驱动器，并将 DVD 映像分配给它 ❸。我们将把它作为主启动驱动器，以便从 DVD 映像安装操作系统。

现在，我们需要使用我们定义的函数创建每台虚拟机，并开始安装过程。

### PRIMARYDC 服务器

*PRIMARYDC* 机器是一台 Windows 服务器，将作为我们林中的根域控制器。在 Listing A-3 中，我们首先以管理员身份创建虚拟机。




```
PS> New-TestVM -VmName "PRIMARYDC" -InstallerImage "C:\iso\server.iso" `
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
PS> New-NetIPAddress -InterfaceIndex $index -IPAddress 192.168.99.10 `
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
PS> Install-ADDSForest -DomainName mineral.local -DomainNetbiosName MINERAL `
-InstallDns -Force
SafeModeAdministratorPassword: ********
Confirm SafeModeAdministratorPassword: ********
```


*Listing A-6: 安装并配置 Active Directory 域服务*

首先，我们安装 AD-Domain-Services 功能。此功能会安装 Active Directory 服务器及相关服务，使服务器能够作为域控制器运行。接下来，我们运行 `Install-ADDSForest` 命令来设置林并创建根域。我们指定域的 DNS 名称，此处为 *mineral.local*。同时，我们指定域的简单名称为 *MINERAL*，并请求安装本地 DNS 服务器。Active Directory 在没有 DNS 服务器的情况下无法工作，而由于这是一个隔离网络，因此在域控制器服务器上运行 DNS 服务器是合理的。

在设置林时，系统会要求您指定一个安全模式管理员密码。此密码允许您恢复 Active Directory 数据库。在如此小规模的非生产域中，您不太可能需要此功能，但仍应指定一个您能记住的密码。安装过程中可能会出现一些警告；您可以安全地忽略这些警告。命令完成后，服务器将自动重启。

重启完成后，您应重新对服务器进行身份验证，但请确保使用用户名 *MINERAL\Administrator*，以便使用域管理员账户。域管理员的密码应与您最初安装服务器时配置的密码相同。然后，启动 PowerShell 实例并运行 Listing A-7 中的命令，以进行一些基本用户设置。




```
❶ PS> Set-ADDefaultDomainPasswordPolicy -Identity mineral.local `
-MaxPasswordAge 0
❷ PS> $pwd = ConvertTo-SecureString -String "Passw0rd1" -AsPlainText -Force
PS> New-ADUser -Name alice -Country USA -AccountPassword $pwd `
-GivenName "Alice Bombas" -Enabled $true
PS> $pwd = ConvertTo-SecureString -String "Passw0rd2" -AsPlainText -Force
PS> New-ADUser -Name bob -Country JP -AccountPassword $pwd `
-GivenName "Bob Cordite" -Enabled $true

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

| 用户名 | 给定名称     | 国家 | 密码      |
| :----- | :----------- | :--- | :-------- |
| alice  | Alice Bombas | USA  | Passw0rd1 |
| bob    | Bob Cordite  | JP   | Passw0rd2 |

Listing A-7 中的最后一项任务是创建三个 Active Directory 组 ❸，每个组对应一种组作用域。我们还将两个用户分配到这些组的组合中。

### GRAPHITE 工作站

配置好域控制器后，我们现在可以设置一台工作站。运行 Listing A-8 中的脚本来创建虚拟机，就像我们处理 *PRIMARYDC* 时那样。




```
PS> New-TestVM -VmName "GRAPHITE" -InstallerImage "C:\iso\client.iso" `
-VmDirectory "C:\vms"
PS> vmconnect localhost GRAPHITE
PS> Start-VM -VmName "GRAPHITE"
```


*Listing A-8: 创建并启动 GRAPHITE 虚拟机*

在这种情况下，您将使用 Windows 专业版或企业版的磁盘映像，而不是服务器安装版本。任何当前受支持的 Windows 10 或更高版本都足够。像平常一样继续进行安装，创建机器的用户名和密码。本书假设您使用用户名 *admin* 和密码 Passw0rd，但您可以选择任何您喜欢的用户名和密码。

Listing A-9 设置了网络，如 Listing A-4 所示。




```
PS> $index = (Get-NetAdapter).ifIndex
PS> New-NetIPAddress -InterfaceIndex $index -IPAddress 192.168.99.50 `
-PrefixLength 24 -DefaultGateway 192.168.99.1
PS> Set-DnsClientServerAddress -InterfaceIndex $index `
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
PS> Add-Computer -DomainName MINERAL -Credential $creds
WARNING: The changes will take effect after you restart the computer GRAPHITE.

PS> Add-LocalGroupMember -Group 'Administrators' -Member 'MINERAL\alice'
PS> Restart-Computer
```


*Listing A-10: 将 GRAPHITE 工作站加入域*

首先我们需要域中用户的凭据。正如我在 第11章 中解释的，该用户不需要是域管理员；可以是普通用户。例如，当 Get-Credential 命令的 GUI 提示时，您可以输入 *alice* 用户的凭据。

接下来，我们调用 Add-Computer 命令，使用用户的凭据将工作站加入 *MINERAL* 域。如果成功，它会打印一条警告，提示您重启计算机。但是，请先不要重启；您首先需要使用 Add-LocalGroupMember 命令将域用户（如 *alice*）添加到本地 *Administrators* 组。如果您不执行此步骤，之后您将不得不使用域管理员或原始本地管理员帐户来认证工作站。将用户添加到该组允许您以该用户身份认证并成为本地管理员。完成后，您可以重启。

这就是设置工作站的全部内容。您可以通过域控制器上的组策略配置工作站的其余设置。一旦工作站重启，您应该能够以任何域用户的身份进行认证。

### SALESDC 服务器

*SALESDC* 虚拟机是一台Windows服务器，作为林内*sales.mineral.local*域的域控制器。设置此机器（或其兄弟机器*ENGDC*）是可选的：运行本书中的大多数示例并不需要多个域林。然而，它将允许您测试不同的行为。

Listing A-11 包含了与*PRIMARYDC*虚拟机相同的命令，但使用了不同的值。

```
PS> New-TestVM -VmName "SALESDC" -InstallerImage "C:\iso\server.iso" `
-VmDirectory "C:\vms"
PS> vmconnect localhost SALESDC
PS> Start-VM -VmName "SALESDC"
```

*Listing A-11: 创建并启动* SALESDC *虚拟机*

按照常规安装过程进行，当提示输入*Administrator*用户的密码时，请设置为您喜欢的任何密码。在本书中，我假设将其设置为Passw0rd。

Listing A-12 使用*PRIMARYDC*上的DNS服务器配置虚拟机的网络。

```
PS> $index = (Get-NetAdapter).ifIndex
PS> New-NetIPAddress -InterfaceIndex $index -IPAddress 192.168.99.110 `
-PrefixLength 24 -DefaultGateway 192.168.99.1
PS> Set-DnsClientServerAddress -InterfaceIndex $index `
-ServerAddresses 192.168.99.10
PS> Rename-Computer -NewName "SALESDC" -Restart
```

*Listing A-12: 设置* SALESDC *虚拟机网络*

在林中创建新域时，DNS客户端必须指向根域控制器，以便解析根域信息，这一点至关重要。重命名计算机后，您需要将服务器配置为*sales.mineral.local*域的域控制器。以管理员身份登录服务器，并运行Listing A-13中的命令。

```
PS> Install-WindowsFeature AD-Domain-Services
PS> Install-ADDSDomain -NewDomainName sales -ParentDomainName mineral.local `
-NewDomainNetbiosName SALES -InstallDns -Credential (Get-Credential) -Force
SafeModeAdministratorPassword: ********
Confirm SafeModeAdministratorPassword: ********
```

*Listing A-13: 为子域安装和配置Active Directory域服务*

在这里，您首先像之前一样安装AD-Domain-Services功能，然后运行Install-ADDSDomain命令在现有林中创建新域。与根域一样，系统会提示您输入安全模式密码。您还必须指定根域中的管理员账户以建立信任关系。您可以使用现有的*MINERAL\Administrator*账户。

如果成功，服务器应重新启动。当您能够以*SALES\Administrator*用户身份重新认证时，可以使用Get-ADTrust命令验证您已建立受信任的连接，如Listing A-14所示。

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

第 5 章介绍了安全描述符定义语言（SDDL）。在安全描述符字符串中，所有者、主组和 ACE 的受托者都可以用完整 SID 或 Windows 支持的双字符别名表示。常见别名见 [Microsoft 的 SID Strings 文档](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-strings)，具体 SDK 版本所定义的常量还可对照其 `sddl.h`。

表 B-1 以 Windows 11 SDK（构建版本 22621）为基准。对于名称中的 `<域>`，显示时应替换为相应的域名称；对于 `S-1-5-21-<域>-RID` 列中的 `<域>`，只替换 `S-1-5-21-` 之后的三个域标识数字，不要再把完整域 SID（包括 `S-1-5-21-`）插入其中。例如，域 SID 为 `S-1-5-21-111-222-333` 时，表中的受保护用户组 SID 为 `S-1-5-21-111-222-333-525`。内置组别名（如 `BA`）则不需要填域 SID。

| SID 别名 | 名称                                                   | SDDL SID              |
| :-------- | :----------------------------------------------------- | :-------------------- |
| AA        | BUILTIN\访问控制协助操作员                            | S-1-5-32-579          |
| AC        | 应用程序包授权\所有应用程序包                          | S-1-15-2-1            |
| AN        | NT AUTHORITY\匿名登录                                  | S-1-5-7               |
| AO        | BUILTIN\账户操作员                                     | S-1-5-32-548          |
| AP        | <域>\受保护用户                                       | S-1-5-21-<域>-525     |
| AS        | 认证机构断言的身份                                     | S-1-18-1              |
| AU        | NT AUTHORITY\已认证用户                               | S-1-5-11              |
| BA        | BUILTIN\管理员                                         | S-1-5-32-544          |
| BG        | BUILTIN\来宾                                           | S-1-5-32-546          |
| BO        | BUILTIN\备份操作员                                     | S-1-5-32-551          |
| BU        | BUILTIN\用户                                           | S-1-5-32-545          |
| CA        | <域>\证书发布者                                       | S-1-5-21-<域>-517     |
| CD        | BUILTIN\证书服务 DCOM 访问                            | S-1-5-32-574          |
| CG        | 创建者组                                               | S-1-3-1               |
| CN        | <域>\可克隆域控制器                                   | S-1-5-21-<域>-522     |
| CO        | 创建者所有者                                           | S-1-3-0               |
| CY        | BUILTIN\加密操作员                                     | S-1-5-32-569          |
| DA        | <域>\域管理员                                         | S-1-5-21-<域>-512     |
| DC        | <域>\域计算机                                         | S-1-5-21-<域>-515     |
| DD        | <域>\域控制器                                         | S-1-5-21-<域>-516     |
| DG        | <域>\域来宾                                           | S-1-5-21-<域>-514     |
| DU        | <域>\域用户                                           | S-1-5-21-<域>-513     |
| EA        | <域>\企业管理员                                       | S-1-5-21-<域>-519     |
| ED        | NT AUTHORITY\企业域控制器                             | S-1-5-9               |
| EK        | <域>\企业密钥管理员                                   | S-1-5-21-<域>-527     |
| ER        | BUILTIN\事件日志读取器                                | S-1-5-32-573          |
| ES        | BUILTIN\RDS 端点服务器                                | S-1-5-32-576          |
| HA        | BUILTIN\Hyper-V 管理员                                | S-1-5-32-578          |
| HI        | 强制标签\高强制级别                                   | S-1-16-12288          |
| IS        | BUILTIN\IIS_IUSRS                                      | S-1-5-32-568          |
| IU        | NT AUTHORITY\交互式                                   | S-1-5-4               |
| KA        | <域>\密钥管理员                                       | S-1-5-21-<域>-526     |
| LA        | <域>\管理员                                           | S-1-5-21-<域>-500     |
| LG        | <域>\来宾                                             | S-1-5-21-<域>-501     |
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
| PA        | <域>\组策略创建者所有者                               | S-1-5-21-<域>-520     |
| PO        | BUILTIN\打印操作员                                    | S-1-5-32-550          |
| PS        | NT AUTHORITY\自身                                     | S-1-5-10              |
| PU        | BUILTIN\超级用户                                      | S-1-5-32-547          |
| RA        | BUILTIN\RDS 远程访问服务器                            | S-1-5-32-575          |
| RC        | NT AUTHORITY\受限                                     | S-1-5-12              |
| RD        | BUILTIN\远程桌面用户                                  | S-1-5-32-555          |
| RE        | BUILTIN\复制器                                        | S-1-5-32-552          |
| RM        | BUILTIN\远程管理用户                                  | S-1-5-32-580          |
| RO        | <域>\企业只读域控制器                                 | S-1-5-21-<域>-498     |
| RS        | <域>\RAS 和 IAS 服务器                                | S-1-5-21-<域>-553     |
| RU        | BUILTIN\预 Windows 2000 兼容访问                      | S-1-5-32-554          |
| SA        | <域>\架构管理员                                       | S-1-5-21-<域>-518     |
| SI        | 强制标签\系统强制级别                                 | S-1-16-16384          |
| SO        | BUILTIN\服务器操作员                                  | S-1-5-32-549          |
| SS        | 服务断言的身份                                         | S-1-18-2              |
| SU        | NT AUTHORITY\服务                                     | S-1-5-6               |
| SY        | NT AUTHORITY\系统                                     | S-1-5-18              |
| UD        | NT AUTHORITY\用户模式驱动程序                         | S-1-5-84-0-0-0-0-0    |
| WD        | 所有人                                                 | S-1-1-0               |
| WR        | NT AUTHORITY\写受限                                   | S-1-5-33              |