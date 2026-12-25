---
summary: 《Windows Security Internals》第2卷介绍 Windows 安全参考监视器（Security Reference Monitor，SRM）及其访问控制机制，涵盖访问令牌、安全描述符、SID、ACL/ACE、继承与分配、访问检查、沙箱、中央访问策略和安全审计。
---

## 4. 安全访问令牌

安全访问令牌（Access Token，通常简称 Token 或令牌）是 Windows 安全模型的核心组成部分。安全参考监视器（Security Reference Monitor，SRM）使用令牌表示安全主体（例如用户账户）的身份，并据此判断该主体是否可以访问某项资源。Windows 将令牌实现为内核中的 Token 对象。令牌至少包含它所代表的身份、该身份所属的安全组，以及该身份持有的特权。

与其他内核对象一样，Token 对象支持查询和设置操作。调用者可以通过相应的系统调用读取令牌属性，并在权限允许的情况下修改部分属性。Win32 API 也提供了相应的查询和设置接口，例如 `GetTokenInformation` 和 `SetTokenInformation`。

本章先介绍 Windows 安全分析中最常见的两种令牌：主令牌和模拟令牌，然后逐项说明令牌包含的重要属性。在学习第 7 章的访问检查机制之前，需要先理解这些内容。

### 主令牌

每个进程都具有关联的主令牌（Primary Token），用于表示进程的默认安全身份。对于通常的资源访问，如果请求线程没有使用模拟令牌，系统会依据进程的主令牌进行访问检查；如果线程正在执行适用的身份模拟，则应结合其模拟令牌及模拟级别判断实际使用的安全上下文。因此，进程所有者与某次访问请求所代表的身份不一定相同。

可以通过调用 `NtOpenProcessToken` 系统调用打开进程的令牌。该调用会返回一个句柄，之后可以通过这个句柄查询令牌信息。令牌对象受到访问控制保护，因此调用者必须先通过访问检查，才能获得所需的句柄。此外，调用者还需要拥有一个具备 `QueryLimitedInformation` 访问权限的进程句柄，才能查询该进程的令牌。

打开令牌对象时，可以请求以下访问权限：

- **AssignPrimary**：将令牌对象分配为进程的主令牌。
- **Duplicate**：复制令牌对象。
- **Impersonate**：使用该令牌模拟相应的安全主体。
- **Query**：查询令牌属性，例如组和特权。
- **QuerySource**：查询令牌的来源。
- **AdjustPrivileges**：调整令牌的特权列表。
- **AdjustGroups**：调整令牌的组列表。
- **AdjustDefault**：调整不由其他访问权限控制的默认属性。
- **AdjustSessionId**：调整令牌的会话 ID。

运行 PowerShell 命令 `Show-NtToken -All`，可以查看当前可访问的进程及其令牌。该命令会打开令牌查看器（Token Viewer），如图 4-1 所示。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure4-1.webp)

图 4-1：令牌查看器列出了所有可访问的进程及其令牌。

列表视图只提供可用令牌的概览。要查看某个令牌的详细信息，可以双击相应的进程条目，打开令牌详细视图，如图 4-2 所示。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure4-2.webp)

图 4-2：进程令牌对象的详细视图

先看视图顶部的用户名和 SID。Token 对象只存储 SID；如果系统能够解析对应的账户名称，令牌查看器就会显示该名称。接下来的字段表示令牌类型。当前检查的是主令牌，因此类型显示为“Primary（主令牌）”。其下方的模拟级别只适用于模拟令牌；主令牌不涉及模拟级别，所以该字段显示为“不适用”。

对话框中间列出了四个以 64 位整数表示的标识符：

**令牌 ID（Token ID）**：创建令牌对象时分配的唯一值。

**身份验证 ID（Authentication ID）**：用于标识令牌所属的登录会话。

**来源登录 ID（Origin ID）**：记录创建该登录会话时相关调用者的身份验证标识符。

**修改 ID（Modified ID）**：令牌的某些属性发生变化时更新的唯一值。

常规登录操作中，LSA 与身份验证包协作建立登录会话（Logon Session），以 LUID 标识相应的安全上下文，并管理适用的认证状态和凭据。令牌的 Authentication ID 引用其所属的登录会话。同一登录会话可以对应多个令牌；同一账户也可以拥有多个登录会话。Authentication ID 是本机的登录上下文标识，不是用户的 SID，也不是令牌自身的 Token ID。

来源登录 ID 用于标识创建当前登录会话的主体。如果你在桌面上使用另一个用户的凭据进行身份验证（例如，调用 `LogonUser` API 并提供用户名和密码），那么来源登录 ID 就是调用者令牌的认证 ID。请注意，图 4-2 中该字段显示的值为 `00000000-000003E7`。这是 SRM 定义的四个固定认证 ID 之一，在此表示 *SYSTEM* 登录会话。表 4-1 列出了这四个固定值，以及与每个会话关联的用户账户 SID。

| 认证标识符 | 用户 SID | 登录会话用户名 |
| :------------------------ | :------- | :--------------------------- |
| 00000000-000003E4         | S-1-5-20 | NT AUTHORITY\NETWORK SERVICE |
| 00000000-000003E5         | S-1-5-19 | NT AUTHORITY\LOCAL SERVICE   |
| 00000000-000003E6         | S-1-5-7  | NT AUTHORITY\ANONYMOUS LOGON |
| 00000000-000003E7         | S-1-5-18 | NT AUTHORITY\SYSTEM          |

详细视图中的标识符之后，是表示令牌*完整性级别*的字段。Windows Vista 首次引入完整性级别，用于实现一种简单的*强制访问控制*机制。在这种机制下，系统范围的策略会强制约束资源访问，而不是完全依赖每个资源自行定义访问权限。我们将在本章后面的“令牌组”一节中进一步讨论完整性级别。

接下来是会话 ID，它表示进程所连接的控制台会话编号。控制台会话本身是进程的属性，但该编号保存在进程的令牌中。

#### 本地唯一标识符（LUID）

前面提到的令牌标识符都是 64 位整数。从技术上说，它们使用的是本地唯一标识符（Locally Unique Identifier，LUID）结构，该结构由两个 32 位值组成。LUID 是 Windows 中常见的数据类型；当 SRM 需要生成唯一值时，就会使用它。例如，系统会使用 LUID 唯一标识特权。

你可以通过调用 `NtAllocateLocallyUniqueId` 系统调用，或运行 PowerShell 命令 `Get-NtLocallyUniqueId`，为自己分配一个 LUID。使用系统调用时，Windows 会通过统一的机制分配下一个唯一 ID。这一点非常重要，因为重复使用 LUID 可能造成严重后果。例如，如果某个 LUID 被重复用作令牌的认证 ID，就可能与表 4-1 中的固定标识符冲突。系统可能因此误以为访问资源的是权限更高的用户，进而造成权限提升。

如果要手动检查令牌信息，Token Viewer 图形界面非常方便。若要通过 PowerShell 访问令牌对象，可以使用 `Get-NtToken` 命令。以下命令获取当前进程的令牌：

```
PS> $token = Get-NtToken
```

如果要打开指定进程的令牌，可以使用以下命令，并将 `<PID>` 替换为目标进程的进程 ID：

```
PS> $token = Get-NtToken -ProcessId <PID>
```

`Get-NtToken` 返回一个 Token 对象，可以通过查询其属性来获取令牌信息。例如，下面的命令显示令牌对应的用户：

```
PS> $token.User
Name                  Attributes
----                  ----------
GRAPHITE\user         None
```

*代码清单 4-1：通过 Token 对象的属性显示用户*

还可以使用 `Format-NtToken` 命令，将令牌的基本信息输出到控制台，如代码清单 4-2 所示。

```
PS> Format-NtToken $token -All
USER INFORMATION
----------------
Name                  Attributes
----                  ----------
GRAPHITE\user         None

GROUP SID INFORMATION
---------------------
Name                  Attributes
----                  ----------
GRAPHITE\None         Mandatory, EnabledByDefault
Everyone              Mandatory, EnabledByDefault
--snip--
```

*代码清单 4-2：使用 Format-NtToken 显示令牌属性*

也可以将已经打开的 Token 对象传递给 `Show-NtToken`，以显示与图 4-2 相同的图形界面。


### 模拟令牌

你将会遇到的另一种令牌类型是*模拟令牌*。模拟令牌对于系统服务最为重要，因为它们允许一个具有某种身份的进程为了访问检查的目的，临时模拟另一个身份。例如，某个服务在执行某些操作时，可能需要打开属于另一个用户的文件。通过适当的身份模拟，服务可以代表调用用户提出文件访问请求。系统仍需检查用户对应的有效安全上下文是否满足该文件的访问要求；模拟本身不是对文件权限的直接授予。

模拟令牌分配给线程，而非进程。这意味着只有在该线程中运行的代码才会采用被模拟的身份。有三种方式可以将模拟令牌分配给线程：

- 通过显式授予Token对象Impersonate访问权限和Thread对象SetThreadToken访问权限
- 通过显式授予Thread对象DirectImpersonation访问权限
- 隐式地，通过模拟RPC请求

你很可能遇到隐式令牌分配，因为这是系统服务最常见的情况，它们暴露RPC机制。例如，如果服务创建了一个命名管道服务器，它可以使用`ImpersonateNamedPipe` API模拟连接到管道的客户端。当在命名管道上进行调用时，内核会基于调用线程和进程捕获一个*模拟上下文*。这个模拟上下文用于为调用`ImpersonateNamedPipe*`的线程分配一个模拟令牌。模拟上下文可以基于线程上现有的模拟令牌，也可以是进程主令牌的副本。

#### 安全服务质量

如果你不想赋予服务模拟你身份的能力怎么办？SRM支持一个名为*安全服务质量（SQoS）*的功能，使你可以控制这一点。当你使用文件系统API打开命名管道时，可以在`OBJECT_ATTRIBUTES`结构的`SecurityQualityOfService`字段中传递一个`SECURITY_QUALITY_OF_SERVICE`结构。SQoS结构包含三个配置值：模拟级别、上下文跟踪模式和有效令牌模式。

SQoS中的*模拟级别*是控制服务能对你的身份做什么的最重要字段。它定义了服务在隐式模拟调用者时获得的访问级别。该级别可以是四个值之一，按权限升序排列：

1.  **匿名：** 阻止服务打开Token对象并查询用户身份。这是最低级别；如果调用者指定此级别，只有有限的一组服务能够正常工作。
   2.  **标识：** 允许服务打开Token对象并查询用户的身份、组和特权。但是，线程在模拟用户时不能打开任何受保护的资源。
   3.  **模拟：** 允许服务在本地系统上完全行使用户的身份。服务可以打开由用户保护的本地资源并对其进行操作。如果用户已在本地认证到系统，它还可以为用户访问远程资源。但是，如果用户通过网络连接（如通过服务器消息块（SMB）协议）进行认证，则服务不能使用Token对象访问远程资源。
   4.  **委派：** 允许服务以用户本人的身份访问本地和远程资源，是最高级别的模拟级别。不过，对于通过网络身份验证的用户，要访问远程资源，仅仅拥有这种模拟级别还不够。Windows 域还必须配置为允许这种委派。关于这一模拟级别，我们将在第 14 章“Kerberos 身份验证”中进一步讨论。

可以在 SQOS 中指定模拟级别（impersonation level）。既可以在调用服务时指定，也可以在基于现有 Token 创建副本时指定。模拟级别决定了**服务能够在多大程度上代表调用者执行操作**。如果希望限制服务使用调用者身份的能力，可以将模拟级别设置为 Anonymous 或 Identification。在 Anonymous 级别下，服务无法获得调用者的身份信息，也不能代表调用者访问资源。在 Identification 级别下，服务可以获取并查询调用者的身份信息，例如确定调用者是谁，但**不能以该调用者的身份访问受保护资源**。因此，服务可以根据调用者的身份决定是否执行某项操作，但不能仅凭这个模拟上下文获得调用者本人的资源访问权限。相比之下，Impersonation 级别允许服务在本机以调用者的身份访问资源，而 Delegation 级别则进一步允许将该身份用于远程资源访问，但远程委派还需要相应的 Windows 域和 Kerberos 配置。

让我们使用`Invoke-NtToken` PowerShell命令运行一个测试。在代码清单 4-3中，我们在两个不同级别模拟一个令牌，并尝试执行一个打开受保护资源的脚本。我们使用`ImpersonationLevel`属性指定模拟级别。

```
PS> $token = Get-NtToken
PS> Invoke-NtToken $token {
    Get-NtDirectory -Path "\"
} -ImpersonationLevel Impersonation
Name NtTypeName
---- ----------
     Directory

PS> Invoke-NtToken $token {
    Get-NtDirectory -Path "\"
} -ImpersonationLevel Identification
Get-NtDirectory : (0xC00000A5) - A specified impersonation level is invalid.
--snip--
```

*代码清单 4-3：在不同级别模拟令牌并打开受保护资源*

我们执行的第一条命令获取当前进程主令牌的句柄。接着调用 `Invoke-NtToken` 在模拟级别（Impersonation level）模拟该令牌，并运行一个脚本，该脚本调用 `Get-NtDirectory` 打开根 OMNS 目录。打开操作成功，我们将目录对象打印到控制台。

然后我们尝试在标识级别（Identification level）重复该操作，但这次收到 `STATUS_BAD_IMPERSONATION_LEVEL` 错误。（如果在开发应用程序或使用系统时看到此错误，现在你就知道原因了！）请注意，打开操作并未返回“访问拒绝”错误，因为SRM尚未进行到检查模拟用户是否有权访问资源的阶段。

Anonymous模拟级别 VS  ANONYMOUS LOGON 

指定匿名模拟级别与以 表 4-1 中引用的 ANONYMOUS LOGON 用户身份运行不同。以匿名用户身份运行并可能通过访问检查获得资源访问权限是可能的，但匿名级别的令牌无法通过任何访问检查，无论资源的安全配置如何。

内核实现了 `NtImpersonateAnonymousToken` 系统调用，它会在指定线程上模拟匿名用户。你也可以使用 `Get-NtToken` 访问匿名用户令牌：

```
PS> Get-NtToken -Anonymous | Format-NtToken
NT AUTHORITY\ANONYMOUS LOGON
```

SQoS 中的另外两个字段使用频率较低，但同样重要。*上下文跟踪模式* 决定在建立到服务的连接时是否静态捕获用户身份。如果未静态捕获身份，且调用者在调用服务前模拟了其他用户，则新的模拟身份将对服务可用，而非进程身份。请注意，模拟身份只有在模拟级别或委派级别（Delegation level）时才能传递给服务。如果模拟令牌处于标识级别或匿名级别，SRM 会生成安全错误并拒绝模拟操作。

*有效令牌模式* 以不同方式更改传递给服务器的令牌。可以在调用前禁用组和特权，如果有效令牌模式被禁用，服务器可以重新启用这些组和特权并使用它们。然而，如果有效令牌模式被启用，SRM 将剥离这些组和特权，使服务器无法重新启用或使用它们。

默认情况下，如果在打开进程间通信（IPC）通道时未指定 SQoS 结构，调用者的级别为模拟级别，采用静态跟踪和非有效令牌。如果捕获了模拟上下文且调用者已在模拟，则线程令牌的模拟级别必须大于或等于模拟级别；否则捕获将失败。即使 SQoS 请求标识级别，此规则也强制执行。这是一个重要的安全特性；它防止标识级别或更低级别的调用者通过 RPC 通道调用并冒充其他用户。

> 注意*我描述了 SQoS 如何在原生系统调用级别指定，因为 `SECURITY_QUALITY_OF_SERVICE` 结构未通过 Win32 API 直接暴露。相反，它通常通过附加标志指定；例如，`CreateFile` 通过指定 `SECURITY_SQOS_PRESENT` 标志来暴露 SQoS。*
>

#### 显式令牌模拟

有两种显式模拟令牌的方式。如果你拥有具有模拟访问权限的模拟令牌对象句柄，可以使用 `NtSetInformationThread` 系统调用和 `ThreadImpersonationToken` 信息类将其分配给线程。

如果你有一个线程想要使用直接模拟访问权限进行模拟，可以使用另一种机制。通过源线程的句柄，可以调用 `NtImpersonateThread` 系统调用，将模拟令牌分配给另一个线程。使用 `NtImpersonateThread` 是显式和隐式模拟的混合。内核会像源线程通过命名管道调用一样捕获模拟上下文。你甚至可以向系统调用指定 SQoS 结构。

你可能认为模拟会打开一个巨大的安全后门。如果我设置自己的命名管道，并说服特权进程连接到它，而调用者未设置 SQoS 来限制访问，难道我不能获得提升的特权吗？我们将在本章稍后的“令牌分配”一节中探讨如何防范此类风险。

### 在令牌类型之间转换

您可以通过复制在两种令牌类型之间进行转换。当您复制一个令牌时，内核会创建一个新的令牌对象，并深度复制该对象的所有属性。在令牌复制过程中，您可以更改其类型。

此复制操作不同于我们在第3章中讨论的句柄复制，因为复制令牌的句柄仅会创建一个指向同一令牌对象的新句柄。要复制实际的令牌对象，您需要对句柄拥有复制访问权限。

然后，您可以使用`NtDuplicateToken`系统调用或`Copy-NtToken` PowerShell命令来复制令牌。例如，要基于现有令牌创建委派级别的模拟令牌，请使用代码清单 4-4中的脚本。


```
PS> $imp_token = Copy-NtToken -Token $token -ImpersonationLevel Delegation
PS> $imp_token.ImpersonationLevel
Delegation

PS> $imp_token.TokenType
Impersonation
```


*代码清单 4-4：复制令牌以创建模拟令牌*

您可以通过再次使用`Copy-NtToken`将模拟令牌转换回主令牌，如代码清单 4-5所示。


```
PS> $pri_token = Copy-NtToken -Token $imp_token -Primary
PS> $pri_token.TokenType
Primary

PS> $pri_token.ImpersonationLevel
Delegation
```


*代码清单 4-5：将模拟令牌转换为主令牌*

请注意输出中的一个有趣现象：新的主令牌具有与原始令牌相同的模拟级别。这是因为SRM仅考虑令牌类型属性；如果令牌是主令牌，则模拟级别会被忽略。

既然我们可以将模拟令牌转换回主令牌，您可能会想：我们能否将标识级别或匿名级别的令牌转换回主令牌，创建新进程，并绕过SQoS设置？让我们在代码清单 4-6中尝试一下。


```
PS> $imp_token = Copy-NtToken -Token $token -ImpersonationLevel Identification
PS> $pri_token = Copy-NtToken -Token $imp_token -Primary
Exception: "(0xC00000A5) - A specified impersonation level is invalid."
```


*代码清单 4-6：将标识级别令牌复制回主令牌*

此清单显示，我们无法将标识级别的令牌复制回主令牌。第二行会导致异常，因为该操作会破坏SRM的安全保证（具体来说，即SQoS允许调用者控制其身份的使用方式）。

最后一点：如果您使用`Get-NtToken`打开令牌，可以通过指定`Duplicate`参数一步完成复制操作。

### 伪令牌句柄

要访问令牌，您必须打开令牌对象的句柄，并在使用后记得关闭句柄。Windows 10引入了三个*伪句柄*，允许您查询令牌信息而无需打开内核对象的完整句柄。以下是这三个句柄及其句柄值（括号内）：

- **主令牌 (-4)**    当前进程的主令牌
- **模拟令牌 (-5)**    当前线程的模拟令牌；如果线程未进行模拟，则失败
- **有效令牌 (-6)**    当前线程的模拟令牌（如果正在模拟）；否则，为主令牌


与当前进程和当前线程的伪句柄不同，您不能复制这些令牌句柄；它们仅可用于某些有限用途，如查询信息或执行访问检查。如果您指定`Pseudo`参数，`Get-NtToken`命令可以返回这些句柄，如代码清单 4-7所示。


```
PS> Invoke-NtToken -Anonymous {Get-NtToken -Pseudo -Primary | Get-NtTokenSid}
Name                         Sid
----                         ---
GRAPHITE\user                S-1-4-21-2318445812-3516008893-216915059-1002 ❶

PS> Invoke-NtToken -Anonymous {Get-NtToken -Pseudo -Impersonation | Get-NtTokenSid}
Name                         Sid
----                         ---
NT AUTHORITY\ANONYMOUS LOGON S-1-4-7 ❷

PS> Invoke-NtToken -Anonymous {Get-NtToken -Pseudo -Effective | Get-NtTokenSid}
Name                         Sid
----                         ---
NT AUTHORITY\ANONYMOUS LOGON S-1-4-7 ❸

PS> Invoke-NtToken -Anonymous {Get-NtToken -Pseudo -Effective} | Get-NtTokenSid
Name                         Sid
----                         ---
GRAPHITE\user                S-1-4-21-2318445812-3516008893-216915059-1002 ❹
```


*代码清单 4-7：查询伪令牌*

在这里，我们在模拟匿名用户时查询三种类型的伪令牌。第一个命令查询主令牌并提取其用户SID ❶。下一个命令查询模拟令牌，返回匿名用户的SID ❷。然后我们查询有效令牌，由于我们正在模拟匿名用户，它也返回匿名用户的SID ❸。最后，我们再次查询有效令牌，这次等待脚本块执行完毕后再提取用户SID。此操作返回主令牌的用户SID ❹，表明伪令牌是上下文敏感的。

### 令牌中的组（Token Groups）

如果每项资源的访问权限都必须由管理员针对所有可能的用户逐一配置，权限管理的成本就会非常高。*组（Group）*机制允许多个用户通过共同的组成员资格参与访问控制。Windows 中的大量访问权限实际上是授予组，而不是分别授予每个用户。

从安全参考监视器（Security Reference Monitor，SRM）的角度来看，组在访问令牌中主要表现为一个 SID 及其关联属性。访问检查可以根据这些 SID 和属性判断组成员资格是否应参与权限判定。代码清单 4-8 使用 PowerShell 命令 `Get-NtTokenGroup` 查看令牌中的组。


```
PS> Get-NtTokenGroup $token
Name                                     Attributes
----                                     ----------
GRAPHITE\None                            Mandatory, EnabledByDefault, Enabled
Everyone                                 Mandatory, EnabledByDefault, Enabled
BUILTIN\Users                            Mandatory, EnabledByDefault, Enabled
BUILTIN\Performance Log Users            Mandatory, EnabledByDefault, Enabled
NT AUTHORITY\INTERACTIVE                 Mandatory, EnabledByDefault, Enabled
--snip--
```


*代码清单 4-8：查询当前令牌的组*

也可以通过 `Get-NtTokenGroup` 的 `Attributes` 参数，根据特定属性标志筛选令牌中的组。表 4-2 列出了该命令支持的属性标志。

| SDK 属性名称                | PowerShell 属性名称      |
| :-------------------------- | :----------------------- |
| SE_GROUP_ENABLED            | Enabled                  |
| SE_GROUP_ENABLED_BY_DEFAULT | EnabledByDefault         |
| SE_GROUP_MANDATORY          | Mandatory                |
| SE_GROUP_LOGON_ID           | LogonId                  |
| SE_GROUP_OWNER              | Owner                    |
| SE_GROUP_USE_FOR_DENY_ONLY  | UseForDenyOnly           |
| SE_GROUP_INTEGRITY          | Integrity                |
| SE_GROUP_INTEGRITY_ENABLED  | IntegrityEnabled         |
| SE_GROUP_RESOURCE           | Resource                 |

下面各节分别介绍这些组属性标志的含义，以及它们在访问控制中的作用。

#### Enabled、EnabledByDefault 与 Mandatory 标志

`Enabled` 是组属性中的重要标志，表示该组处于启用状态，可以参与访问检查。未启用的普通组不会参与权限判定；对于带有 `UseForDenyOnly` 等特殊属性的组，系统另有处理规则。带有 `EnabledByDefault` 标志的组在创建令牌时默认处于启用状态。

对于允许调整的普通组属性，调用者需要具备 TOKEN_ADJUST_GROUPS 访问权限，可通过 NtAdjustGroupsToken 等相应接口调整组状态。PowerShell 的 Set-NtTokenGroup 封装了这一操作。带 SE_GROUP_MANDATORY 属性的组不能通过普通组调整接口禁用；带 SE_GROUP_USE_FOR_DENY_ONLY 属性的 SID 也不能重新启用为普通允许组。组属性由令牌中的各个标志共同决定。当 RPC 通过安全服务质量结构（SQoS）的 `EffectiveOnly` 标志传递模拟令牌时，服务端生成的模拟令牌只保留源令牌中已启用的组；源令牌中处于禁用状态的组会从模拟令牌中剔除。

#### LogonId 标志

LogonId 组属性用于标记登录 SID（Logon SID）。登录 SID 可用于保护与特定登录环境相关的资源，例如交互式会话中的私有对象。其常见形式为 S-1-5-5-X-Y（原书此处的 SID 格式存在误印）。其中 X 和 Y 来源于构造该 SID 时使用的 LUID，但这个 LUID 不保证等于令牌 Authentication ID 所引用的登录会话标识。是否共享登录 SID 取决于具体登录及令牌创建方式，不能仅凭位于同一桌面或使用 runas 就推断所有令牌具有相同值。第 12 章将进一步讨论登录 SID 的构造与使用。

#### Owner 标志

系统中的所有安全对象（Securable Objects），其所有权（Ownership）最终都必须归属于某个用户 SID 或组 SID。访问令牌包含一个 `Owner` 属性，该属性指定了当前主体在创建新资源时默认赋给对象的拥有者 SID。为防止冒充假冒所有权，SRM 严格限制了哪些 SID 可以作为令牌的 `Owner` 属性：只能是当前令牌的主体用户 SID 本身，或者是令牌组列表中明确打上了 `Owner` 标志的组 SID（例如 Administrators 组）。

你可以使用 `Get-NtTokenSid` 或 `Set-NtTokenSid` 命令来查询或修改令牌当前的 `Owner` 属性。例如在代码清单 4-9中，我们先从当前令牌获取所有者 SID，然后尝试设置一个新的所有者：




```
PS> Get-NtTokenSid $token -Owner
Name          Sid
----          ---
GRAPHITE\user S-1-4-21-818064984-378290696-2985406761-1002

PS> Set-NtTokenSid -Owner -Sid "S-1-2-3-4"
Exception setting "Owner": "(0xC000005A) - Indicates a particular
Security ID may not be assigned as the owner of an object."
```


*代码清单 4-9：获取和设置令牌的所有者 SID*

在此测试中，我们将 `Owner` 属性修改为任意 SID `S-1-2-3-4` 时触发异常失败，因为该 SID 既不是当前令牌的用户 SID，也不属于标记有 Owner 属性的组。

#### UseForDenyOnly 标志

在 SRM 执行访问检查时，针对某个 SID 的访问控制项（ACE）要么是允许访问，要么是拒绝访问。但当某个 SID 被禁用时，它将完全不再参与允许或拒绝的判定——这会导致安全访问判定失真，甚至引发越权漏洞。

我们来看一个具体的例子：假设系统中有两个组——*Employee*（员工）和 *Remote Access*（远程访问）。某用户创建了一份敏感情报文档，希望所有员工都能阅读，但必须排除远程登录系统的员工以防数据泄露。因此，该文档的安全配置为：向 *Employee* 组的所有成员授予允许访问权限，但对 *Remote Access* 组的所有成员显式配置拒绝访问权限。

此时假设如果允许同时属于这两个组的用户在访问资源时自行禁用某个组，该用户便可以在发起访问时直接禁用 *Remote Access* 组。这样一来，系统便只会依据其 *Employee* 组的成员身份放行访问，轻而易举地绕过了拒绝远程访问的安全限制。

正因如此，系统极少允许普通用户随意禁用其名下的组。然而在某些场景下（例如沙箱化隔离运行不可信代码时），我们确实需要降权并“剥夺”某个组，防止代码借由该组的高权限去访问敏感资源。`UseForDenyOnly` 标志正是为了化解这一两难而设计的：当某个组 SID 被标记为 `UseForDenyOnly` 时，SRM 在匹配**允许访问（Access Allowed）**时会完全忽略该组；但在匹配**拒绝访问（Access Denied）**时，该组依然有效并参与检查。用户可以通过对自身令牌执行过滤（Token Filtering）操作，将某些高权组降格标记为 `UseForDenyOnly`，并使用过滤后的降权令牌启动新进程。我们将在本章稍后的“沙箱令牌”一节讨论受限令牌时，详细探讨令牌过滤机制。

#### Integrity 与 IntegrityEnabled 标志（完整性级别）

`Integrity` 和 `IntegrityEnabled` 是令牌组 SID 的属性标志，用于标识与强制完整性控制有关的 SID 及其启用状态。完整性级别（Integrity Level，IL）保存在完整性 SID 最后一个相对标识符（RID）中，以 32 位无符号整数表示。Windows SDK 定义了表 4-3 中的七个标准级别。完整性 SID 使用专门的标识符颁发机构 `SECURITY_MANDATORY_LABEL_AUTHORITY`，其编号为 16，因此 SID 形式为 `S-1-16-XXXX`。表中的级别是预定义值，并不表示任何普通进程都可以任意为自身设置这些级别。

| 完整性级别 | SDK名称                                 | PowerShell名称  |
| :--------- | :-------------------------------------- | :-------------- |
| 0          | SECURITY_MANDATORY_UNTRUSTED_RID        | Untrusted       |
| 4096       | SECURITY_MANDATORY_LOW_RID              | Low             |
| 8192       | SECURITY_MANDATORY_MEDIUM_RID           | Medium          |
| 8448       | SECURITY_MANDATORY_MEDIUM_PLUS_RID      | MediumPlus      |
| 12288      | SECURITY_MANDATORY_HIGH_RID             | High            |
| 16384      | SECURITY_MANDATORY_SYSTEM_RID           | System          |
| 20480      | SECURITY_MANDATORY_PROTECTED_PROCESS_RID| ProtectedProcess|

普通用户的交互式进程通常使用 Medium（8192）完整性级别；经过 UAC 提升的管理员进程通常使用 High（12288），许多系统服务使用 System（16384）。管理员身份本身并不意味着所有进程均以 High 级别运行。代码清单 4-10 使用 `Get-NtTokenSid` 查询令牌的完整性 SID。

```
PS> Get-NtTokenSid $token -Integrity
Name                                   Sid
----                                   ---
Mandatory Label\Medium Mandatory Level S-1-16-8192
```

*代码清单 4-10：获取令牌的完整性级别SID*

我们还可以设置新的令牌完整性级别，前提是它小于或等于当前值。也可以提高级别，但这需要特殊特权并启用`SeTcbPrivilege`。

虽然您可以设置整个SID，但通常更方便的是仅设置值。例如，代码清单 4-11中的脚本会将令牌的完整性级别设置为Low。

```
PS> Set-NtTokenIntegrityLevel Low -Token $token
PS> Get-NtTokenSid $token -Integrity
Name                                   Sid
----                                   ---
Mandatory Label\Low Mandatory Level    S-1-16-4096
```

*代码清单 4-11：将令牌完整性级别设置为Low*

如果运行此脚本，您可能会发现PowerShell控制台开始出现因文件访问被阻止而产生的错误。我们将在第7章讨论强制完整性控制时，解释为何文件访问会被阻止。

#### Resource 标志

最后是 `Resource` 标志，用于标识令牌中的*域本地组 SID（Domain Local SID）*。第 10 章将进一步讨论这一类型的 SID。

#### 设备组（Device Groups）

令牌还可以有单独的*设备组*列表。当用户在企业环境中通过网络向服务器进行身份验证时，会添加这些组 SID，如代码清单 4-12所示。

```
PS> Get-NtTokenGroup -Device -Token $token
Name                                 Attributes
----                                 ----------
BUILTIN\Users                        Mandatory, EnabledByDefault, Enabled
AD\CLIENT1$                          Mandatory, EnabledByDefault, Enabled
AD\Domain Computers                  Mandatory, EnabledByDefault, Enabled
NT AUTHORITY\Claims Value            Mandatory, EnabledByDefault, Enabled
--snip--
```

*代码清单 4-12：使用Get-NtTokenGroup显示设备组*

您可以使用`Get-NtTokenGroup`并传递`Device`参数来查询令牌上的组。

### 特权

组成员身份通常用于决定用户能否依据资源的访问控制规则获得权限。特权（Privilege）则表示令牌持有者执行特定系统操作的资格。例如，有些特权可以在规定条件下影响访问检查，有些则用于执行调整系统时钟等系统级操作。特权并不是可以无条件绕过所有资源访问控制的通用权限。代码清单 4-13 使用 `Get-NtTokenPrivilege` 显示令牌中的特权。

```
PS> Get-NtTokenPrivilege $token
Name                           Luid                 Enabled
----                           ----                 -------
SeShutdownPrivilege            00000000-00000013    False
SeChangeNotifyPrivilege        00000000-00000017    True
SeUndockPrivilege              00000000-00000019    False
SeIncreaseWorkingSetPrivilege  00000000-00000021    False
SeTimeZonePrivilege            00000000-00000022    False
```

*代码清单 4-13：列出令牌特权*

输出分为三列：特权名称、局部唯一标识符（LUID）及启用状态。与用户或组 SID 不同，SRM 使用 LUID 标识特权，而不是直接使用便于阅读的名称。令牌中的特权可以处于启用或禁用状态。

在需要某项已启用特权的检查中，应区分特权已经由策略分配给账户、该特权实际存在于当前令牌，以及该特权处于启用状态这三个条件。UAC、受限令牌等机制可能进一步影响最终令牌包含的特权及其可用性。`Enabled` 是特权属性标志之一。代码清单 4-14 通过列表格式显示特权的详细属性。

```
PS> Get-NtTokenPrivilege $token -Privileges SeChangeNotifyPrivilege | Format-List
Name        : SeChangeNotifyPrivilege
Luid        : 00000000-00000017
Attributes  : EnabledByDefault, Enabled
Enabled     : True
DisplayName : Bypass traverse checking
```

*代码清单 4-14：显示 SeChangeNotifyPrivilege 特权的所有属性*

在输出中，我们现在可以看到属性，包括 `Enabled` 和 `EnabledByDefault`。`EnabledByDefault` 属性指定特权的默认状态是否为启用。我们还看到了一个额外的 `DisplayName` 属性，用于向用户提供附加信息。

调整令牌中的特权状态要求令牌句柄具有 TOKEN_ADJUST_PRIVILEGES 等适用访问权限。相关接口可以启用、禁用或移除令牌已经包含的特权，却不能为现有令牌增加原本不存在的特权。账户层面的特权分配与现有令牌的状态调整属于不同操作。`Enable-NtTokenPrivilege` 和 `Disable-NtTokenPrivilege` PowerShell 命令封装了此系统调用，如 代码清单 4-15 所示。

```
PS> Enable-NtTokenPrivilege SeTimeZonePrivilege -Token $token -PassThru
Name                           Luid                 Enabled
----                           ----                 -------
SeTimeZonePrivilege            00000000-00000022    True

PS> Disable-NtTokenPrivilege SeTimeZonePrivilege -Token $token -PassThru
Name                           Luid                 Enabled
----                           ----                 -------
SeTimeZonePrivilege            00000000-00000022    False
```

*代码清单 4-15：启用和禁用 SeTimeZonePrivilege 特权*

使用 `NtAdjustPrivilegesToken` API，还可以通过指定 `Remove` 属性来完全移除特权，这可以通过 `Remove-NtTokenPrivilege` PowerShell 命令完成。移除特权确保令牌永远无法再使用它。如果仅禁用特权，则可能会被意外重新启用。代码清单 4-16 展示了如何移除特权。

```
PS> Get-NtTokenPrivilege $token -Privileges SeTimeZonePrivilege
Name                           Luid                 Enabled
----                           ----                 -------
SeTimeZonePrivilege            00000000-00000022    False

PS> Remove-NtTokenPrivilege SeTimeZonePrivilege -Token $token
PS> Get-NtTokenPrivilege $token -Privileges SeTimeZonePrivilege
WARNING: Couldn't get privilege SeTimeZonePrivilege
```

*代码清单 4-16：从令牌中移除特权*

要检查特权，用户应用程序可以调用 `NtPrivilegeCheck` 系统调用，而内核代码可以调用 `SePrivilegeCheck` API。你可能想知道是否可以手动测试特权是否已启用，而不是使用专用的系统调用。在这种情况下，可以；然而，尽可能使用系统设施总是值得的，以防在实现中出错或未考虑到某些边缘情况。`Test-NtTokenPrivilege` PowerShell 命令封装了该系统调用，如 代码清单 4-17 所示。

```
PS> Enable-NtTokenPrivilege SeChangeNotifyPrivilege
PS> Disable-NtTokenPrivilege SeTimeZonePrivilege
PS> Test-NtTokenPrivilege SeChangeNotifyPrivilege
True

PS> Test-NtTokenPrivilege SeTimeZonePrivilege, SeChangeNotifyPrivilege -All
False

PS> Test-NtTokenPrivilege SeTimeZonePrivilege, SeChangeNotifyPrivilege
-All -PassResult
EnabledPrivileges           AllPrivilegesHeld
-----------------           -----------------
{SeChangeNotifyPrivilege}   False
```

*代码清单 4-17：执行特权检查*

此清单演示了使用 `Test-NtTokenPrivilege` 进行的一些示例特权检查。我们首先启用 `SeChangeNotifyPrivilege` 并禁用 `SeTimeZonePrivilege`。这些是所有用户通常都拥有的特权，但如果你的令牌没有这些特权，你可能需要更改示例。然后我们仅测试 `SeChangeNotifyPrivilege`；它已启用，因此此测试返回 `True`。接下来，我们检查 `SeTimeZonePrivilege` 和 `SeChangeNotifyPrivilege`；我们可以看到并非所有特权都具备，因此 `Test-NtTokenPrivilege` 返回 `False`。最后，我们运行相同的命令，但指定 `-PassResult` 选项以返回完整的检查结果。在 `EnabledPrivileges` 列中，我们可以看到只有 `SeChangeNotifyPrivilege` 已启用。

以下是系统上可用的一些特权：

SeChangeNotifyPrivilege  此特权的名称具有误导性。它允许用户接收文件系统或注册表更改的通知，但也用于绕过遍历检查。我们将在第 8 章中讨论遍历检查。

SeAssignPrimaryTokenPrivilege 和 SeImpersonatePrivilege  这些特权分别允许用户绕过分配主令牌和模拟检查。与本列表中的大多数特权不同，这些特权必须在当前进程的主令牌上启用，而不是在模拟令牌上启用。

SeBackupPrivilege 和 SeRestorePrivilege  这些特权允许用户在打开特定资源（如文件或注册表键）时绕过访问检查。这使得用户无需被显式授予访问权限即可备份和恢复资源。这些特权也被重新用于其他用途：例如，恢复特权允许用户加载任意的注册表配置单元。

SeSecurityPrivilege 和 SeAuditPrivilege  这两个特权中的第一个允许用户获得对资源的 AccessSystemSecurity 访问权限。这允许用户修改资源的审计配置。SeAuditPrivilege 特权允许用户从用户应用程序生成任意的对象审计消息。我们将在第5章、第6章和第9章中讨论审计。

SeCreateTokenPrivilege  此特权应仅授予非常有限的用户群体，因为它授予使用 NtCreateToken 系统调用制作任意令牌的能力。

SeDebugPrivilege  此特权的名称暗示它是调试进程所必需的。然而，事实并非如此，因为没有它也可以调试进程。该特权确实允许用户在打开进程或线程对象时绕过任何访问检查。

SeTcbPrivilege  此特权的名称来源于*可信计算基（TCB）*，这是一个用于指代 Windows 操作系统特权核心（包括内核）的术语。这是一个包罗万象的特权，用于涵盖没有更具体特权覆盖的特权操作。例如，它允许用户绕过提升令牌完整性级别（最高至系统级别）的检查，但也允许为进程指定回退异常处理器，这两个操作几乎没有共同之处。

SeLoadDriverPrivilege  我们可以通过 NtLoadDriver 系统调用加载新的内核驱动程序，尽管更常见的是使用 SCM。此特权是成功执行该系统调用所必需的。请注意，拥有此特权并不能让你绕过内核驱动程序检查，如代码签名。

SeTakeOwnershipPrivilege 和 SeRelabelPrivilege  这两项特权分别支持对象所有权变更和强制完整性标签调整。`SeTakeOwnershipPrivilege` 在访问检查的特权处理阶段满足 `WRITE_OWNER` 请求，使调用者能够取得对象所有权。通过该特权取得所有权时，调用者可以将对象所有者设置为自己的用户 SID，或设置为其令牌中带有 `SE_GROUP_OWNER` 属性的组 SID；`SeRestorePrivilege` 则允许将对象所有者设置为任意有效的用户或组 SID。`SeRelabelPrivilege` 用于修改对象的强制完整性标签。执行标签修改时，Mandatory Integrity Check（MIC）会将 `WRITE_OWNER` 纳入该特权对应的允许访问掩码，使请求通过强制完整性检查；随后，安全描述符设置操作完成 Mandatory Label 的更新。两项特权的授权目标和处理阶段不同，我们将在第 6 章进一步看到强制标签的设置过程。

我们将在后续章节讨论安全描述符(Security Descriptor)和访问检查时，查看这些特权使用的具体示例。现在，让我们转向通过沙箱限制访问的方法。

### 沙盒令牌

在我们互联互通的世界中，必须处理大量不可信的数据。攻击者可能出于恶意目的构造数据，例如利用网页浏览器或文档阅读器中的安全漏洞。为了应对这一威胁，Windows 提供了一种方法，通过将处理不可信数据的进程放入沙盒中，来限制用户可访问的资源。如果进程被攻破，攻击者将只能看到系统的有限视图，无法访问用户的敏感信息。Windows 通过三种特殊的令牌类型实现沙盒：受限令牌、写受限令牌和lowbox令牌。

#### 受限令牌

受限令牌（Restricted Token）是 Windows 早期提供的一种权限限制机制，自 Windows 2000 起即可使用。它后来成为 Chrome 等应用程序构建沙盒的重要基础，其他浏览器和文档阅读器也采用过类似的设计。

可以使用 `NtFilterToken` 系统调用或 Win32 API `CreateRestrictedToken` 创建受限令牌。其中一种限制方式是为令牌添加限制 SID（Restricting SID），这些 SID 不必预先存在于原令牌的普通组列表中。原书举出的 Chrome 沙盒示例使用 NULL SID（S-1-0-0）作为限制 SID，以展示如何构造访问能力极为有限的令牌。

对于具有适用限制 SID 列表的令牌，普通自主访问检查之外还需要执行限制 SID 检查；两次检查均满足要求才能获得对应权限。创建受限令牌时，可以把现有 SID 标记为仅拒绝、删除特权，或加入限制 SID。这三项分别改变现有身份参与检查的方式、令牌持有的特权，以及用于额外检查的身份列表，可以组合使用。 仅删除特权或将普通 SID 标记为仅拒绝，并不因此产生一份 Restricting SID 列表；额外的限制 SID 检查取决于令牌是否具有适用于本次请求的限制 SID，而不是仅凭令牌曾经过过滤来判断。第 7 章会进一步区分未启用的普通组和仅拒绝 SID。

如果将令牌限制得过于严格，进程启动过程中所需的资源也可能无法访问。因此，沙盒设计需要在隔离能力与应用程序正常运行所需的权限之间取得平衡。代码清单 4-18 演示了受限令牌的创建及相关属性。

```
PS> $token = Get-NtToken -Filtered -RestrictedSids RC -SidsToDisable WD
-Flags DisableMaxPrivileges
PS> Get-NtTokenGroup $token -Attributes UseForDenyOnly
Name                           Attributes
----                           ----------
Everyone                       UseForDenyOnly

PS> Get-NtTokenGroup $token -Restricted
Name                           Attributes
----                           ----------
NT AUTHORITY\RESTRICTED        Mandatory, EnabledByDefault, Enabled

PS> Get-NtTokenPrivilege $token
Name                           Luid                 Enabled
----                           ----                 -------
SeChangeNotifyPrivilege        00000000-00000017    True

PS> $token.Restricted
True
```

*代码清单 4-18：创建受限令牌并显示组和特权*

首先使用 `Get-NtToken` 创建受限令牌。示例将 `RC`（对应 `NT AUTHORITY\RESTRICTED` SID）加入限制 SID 列表，再将 Everyone 组（`WD`）标记为仅拒绝，最后通过相应标志尽可能减少可用特权。

接下来查看令牌中的普通组属性。输出显示 Everyone 组具有 `UseForDenyOnly` 标志。随后查看限制 SID 列表，可以看到 `NT AUTHORITY\RESTRICTED`。

随后查看令牌特权。即使指定了禁用大部分特权的标志，`SeChangeNotifyPrivilege` 仍然保留，这是相关过滤行为的特殊规则。该特权与遍历目录时的检查有关；如确有必要，可以在过滤时显式删除该特权。

最后，我们查询令牌属性，以指示它是否为受限令牌。

INTERNET EXPLORER 保护模式

Windows上第一个沙盒化的网页浏览器是Internet Explorer 7，随Windows Vista引入。Internet Explorer 7利用降低进程令牌完整性级别的方法，来限制浏览器可写入的资源。Windows 8最终用新型令牌——lowbox令牌（我们将在本章稍后的“AppContainer 与 LowBox 令牌”一节中讨论）取代了这种简单的沙盒（称为保护模式）。lowbox令牌提供了更强的隔离性（称为增强保护模式）。有趣的是，尽管受限令牌自Windows 2000起就已可用，但微软并未使用它们。

#### 写受限令牌

写受限令牌（Write-restricted Token）将额外的限制 SID 检查应用于写访问相关请求，而不是对所有读取和执行请求一律执行这一额外检查。其他访问控制规则仍然适用。可以通过向 `NtFilterToken` 传入 `WRITE_RESTRICTED` 标志构造此类令牌。

Windows XP SP2 引入了这种令牌类型以强化系统服务。与受限令牌相比，将其用作沙箱要容易得多，因为您无需担心令牌无法读取关键资源（如DLL）。然而，它创建的沙箱功能较弱。例如，如果您能读取某个用户的文件，您可能无需逃逸沙箱就能窃取其私人信息，如网页浏览器存储的密码。

为了完整性，让我们创建一个写受限令牌并查看其属性（代码清单 4-19）。




```
PS> $token = Get-NtToken -Filtered -RestrictedSids WR -Flags WriteRestricted
PS> Get-NtTokenGroup $token -Restricted
Name                           Attributes
----                           ----------
NT AUTHORITY\WRITE RESTRICTED  Mandatory, EnabledByDefault, Enabled

PS> $token.Restricted
True

PS> $token.WriteRestricted
True
```


*代码清单 4-19：创建写受限令牌*

我们首先使用 `Get-NtToken` 命令创建令牌。我们指定一个受限SID，即WR，它映射到一个特殊的 `NT AUTHORITY\WRITE RESTRICTED` SID，该SID等同于 `NT AUTHORITY\RESTRICTED`，但被分配用于对特定系统资源的写访问。我们还指定了 `WriteRestricted` 标志，以使其成为写受限令牌而非普通受限令牌。

接下来，我们显示令牌的属性。在受限SID列表中，我们看到 `NT AUTHORITY\WRITE RESTRICTED`。显示 `Restricted` 属性表明该令牌被视为受限；然而，我们也可以看到它被标记为 `WriteRestricted`。

#### AppContainer 与 LowBox 令牌

Windows 8 引入 AppContainer 隔离机制，以限制新应用模型中进程对系统资源及其他应用的访问。AppContainer 使用 LowBox 令牌表示其安全上下文。`NtCreateLowBoxToken` 可以基于现有令牌构造 LowBox 令牌；Win32 应用也可以通过进程创建接口指定 AppContainer 安全属性来创建相应进程。本节重点讨论令牌本身。

LowBox 令牌包含应用容器的包 SID（Package SID）及一组能力 SID（Capability SID）。两者均使用应用程序包标识符颁发机构（Identifier Authority 15）：包 SID 通常以 `S-1-15-2` 开头，能力 SID 则以 `S-1-15-3` 开头。包 SID 标识应用容器的身份，能力 SID 表示其被授予的特定能力。它们与令牌原有的用户、组 SID 共同参与资源访问控制，第 7 章将进一步介绍这一机制。

能力 SID 不仅用于资源 DACL 的访问检查，还可能由相应的系统组件用于特定功能授权。例如，网络访问能力会由 Windows 的网络隔离机制处理。原书将能力 SID 分为以下两类：

**预定义能力（Legacy Capability）**：Windows 8 引入的一组预定义能力 SID。

**命名能力（Named Capability）**：根据能力名称派生的 SID。

附录 B 列出了更多命名能力 SID；表 4-4 则列出原书讨论的预定义能力。

| 能力名称                                                     | SID           |
| :----------------------------------------------------------- | :------------ |
| 您的互联网连接                                               | S-1-15-3-1    |
| 您的互联网连接，包括来自互联网的传入连接                     | S-1-15-3-2    |
| 您的家庭或工作网络                                           | S-1-15-3-3    |
| 您的图片库                                                   | S-1-15-3-4    |
| 您的视频库                                                   | S-1-15-3-5    |
| 您的音乐库                                                   | S-1-15-3-6    |
| 您的文档库                                                   | S-1-15-3-7    |
| 您的Windows凭据                                              | S-1-15-3-8    |
| 软件和硬件证书或智能卡                                       | S-1-15-3-9    |
| 可移动存储                                                   | S-1-15-3-10   |
| 您的约会                                                     | S-1-15-3-11   |
| 您的联系人                                                   | S-1-15-3-12   |
| Internet Explorer                                            | S-1-15-3-4096 |

我们可以使用 `Get-NtSid` 查询包和能力SID，如代码清单 4-20所示。




```
PS> Get-NtSid -PackageName 'my_package' -ToSddl
❶ S-1-15-2-4047469452-4024960472-3786564613-914846661-3775852572-3870680127
-2256146868

❷ PS> Get-NtSid -PackageName 'my_package' -RestrictedPackageName "CHILD" -ToSddl
S-1-15-2-4047469452-4024960472-3786564613-914846661-3775852572-3870680127 -2256146868-951732652-158068026-753518596-3921317197

❸ PS> Get-NtSid -KnownSid CapabilityInternetClient -ToSddl
S-1-15-3-1

❹ PS> Get-NtSid -CapabilityName registryRead -ToSddl
S-1-15-3-1024-1065365936-1281604716-3511738428-1654721687-432734479 -3232135806-4053264122-3456934681

❺ PS> Get-NtSid -CapabilityName registryRead -CapabilityGroup  -ToSddl
S-1-5-32-1065365936-1281604716-3511738428-1654721687-432734479-3232135806 -4053264122-3456934681
```


*代码清单 4-20：创建包和能力SID*

在这里，我们创建两个包SID和两个能力SID。我们通过向`Get-NtSid`指定其名称来生成第一个包SID，并接收生成的SID ❶。该包SID来源于名称的小写形式，并使用SHA256摘要算法进行哈希处理。256位摘要被分割成七个32位块，这些块充当RID。摘要的最后32位值被丢弃。

Windows还支持受限包SID，其设计目的是允许包创建新的安全子包，这些子包之间无法相互交互。经典的Edge浏览器使用此功能来隔离面向互联网和内网的子包，这样如果其中一个被攻破，就无法访问另一个中的数据。要创建子包，我们使用原始包族名称加上子标识符 ❷。生成的SID在原始包SID的基础上扩展了四个RID，如输出所示。

第一个能力SID ❸是用于互联网访问的旧式能力。请注意，生成的SDDL SID多了一个RID值（1）。第二个SID来源于名称，在此例中为`registryRead` ❹，用于允许对一组系统注册表键进行读取访问。与包SID一样，命名能力RID是通过对名称小写形式进行SHA256哈希生成的。为了区分旧式能力SID和命名能力SID，第二个RID设置为1024，后跟SHA256哈希。您可以使用此方法生成自己的能力SID，尽管除非某些资源配置为使用该能力，否则您无法对其执行太多操作。

Windows还支持*能力组*，这是一种组SID，可以添加到正常的组列表中 ❺。能力组将第一个RID设置为32，其余RID设置为从能力名称派生的相同SHA256哈希。

既然我们已经获得了SID，就可以创建一个lowbox令牌，如代码清单 4-21所示。




```
❶ PS> $token = Get-NtToken -LowBox -PackageSid 'my_package'
-CapabilitySid "registryRead", "S-1-15-3-1"
❷ PS> Get-NtTokenGroup $token -Capabilities | Select-Object Name
Name
----
NAMED CAPABILITIES\Registry Read
APPLICATION PACKAGE AUTHORITY\Your Internet connection

❸ PS> $package_sid = Get-NtTokenSid $token -Package -ToSddl
PS> $package_sid
S-1-15-2-4047469452-4024960472-3786564613-914846661-3775852572-3870680127 -2256146868

PS> Get-NtTokenIntegrityLevel $token
❹ Low

PS> $token.Close()
```


*代码清单 4-21：创建lowbox令牌并列出其属性*

首先，我们调用`Get-NtToken`，传入包名称（SID的SDDL形式也可以）以及要分配给lowbox令牌的能力列表 ❶。然后我们可以查询能力列表 ❷。请注意，两个能力SID的名称不同：从名称派生的SID带有`NAMED CAPABILITIES`前缀。无法将命名能力SID转换回其派生的名称；PowerShell模块必须基于大量已知能力列表生成名称。第二个SID是旧式SID，因此LSASS可以将其解析回名称。

接下来，我们查询包SID ❸。由于包SID是通过SHA256从名称派生的，因此无法将其解析回包名称。同样，PowerShell模块有一个名称列表，可以用来推断原始名称。

lowbox令牌始终设置为低完整性级别 ❹。实际上，如果特权用户将完整性级别更改为中或更高，所有lowbox属性（如包SID和能力SID）都会被移除，令牌将恢复为非沙盒令牌。

我们已经介绍了如何通过将用户的令牌转换为沙盒令牌来降低其权限。现在我们将转向另一方面，探讨是什么让用户拥有足够权限来管理Windows系统。

### 什么是管理员用户？

如果你有Unix背景，你会知道用户ID 0是管理员账户，即*root*。作为root，你可以访问任何资源，并按需配置系统。当你安装Windows时，配置的第一个账户也是管理员。然而，与root不同，该账户没有系统特殊对待的SID。那么，Windows上是什么让一个账户成为管理员呢？

基本答案是，Windows被配置为赋予某些组和特权特殊访问权限。管理员访问本质上是自主决定的，这意味着可能是管理员但仍被锁定在资源之外；没有真正的root账户等价物（尽管*SYSTEM*用户很接近）。

管理员通常具有三个特征。首先，当你将用户配置为管理员时，通常会将他们添加到*BUILTIN\Administrators*组，然后配置Windows在执行访问检查时允许该组访问。例如，系统文件夹（如*C:\Windows*）被配置为允许该组创建新文件和目录。

其次，管理员获得额外的特权，这实际上绕过了系统的安全控制。例如，SeDebugPrivilege允许用户完全访问系统上的任何其他进程或线程，无论其被分配了什么安全设置。通过完全访问进程，可以向其中注入代码以获取不同用户的特权。

第三，管理员通常以高完整性级别运行，而系统服务以系统级别运行。通过提高管理员的完整性级别，我们更难意外地将管理员资源（尤其是进程和线程）暴露给非管理员。对资源的弱访问控制是常见的错误配置；然而，如果资源也被标记为高于中等的完整性级别，那么非管理员用户将无法写入该资源。

快速验证令牌是否为管理员的方法是检查Token对象上的Elevated属性。此属性指示令牌是否具有内核中固定列表中发现的某些组和可用特权。代码清单 4-22显示了一个非管理员的示例。


```
PS> $token = Get-NtToken
PS> $token.Elevated
False
```


*代码清单 4-22：非管理员的Elevated属性*

如果令牌具有以下特权之一，则自动被视为提升：

- SeCreateTokenPrivilege
- SeTcbPrivilege
- SeTakeOwnershipPrivilege
- SeLoadDriverPrivilege
- SeBackupPrivilege
- SeRestorePrivilege
- SeDebugPrivilege
- SeImpersonatePrivilege
- SeRelabelPrivilege
- SeDelegateSessionUserImpersonatePrivilege

特权不必启用，只需在令牌中可用即可。

对于提升的组，内核没有固定的SID列表；相反，它只检查SID的最后一个RID。如果RID设置为以下值之一，则该SID被视为提升：114、498、512、516、517、518、519、520、521、544、547、548、549、550、551、553、554、556或569。例如，*BUILTIN\Administrators*组的SID是S-1-4-32-544。由于544在此列表中，该SID被视为提升。（注意，SID S-1-1-2-3-4-544也会被视为提升，即使它没有什么特别之处。）

高完整性级别不等于管理员

一个常见的误解是，如果令牌具有高完整性级别，它就是管理员令牌。然而，Elevated属性不检查令牌的完整性级别，只检查其特权和组。BUILTIN\Administrators组在较低的完整性级别下仍能正常工作，允许访问诸如Windows文件系统目录等资源。唯一的限制是，某些高级特权（如SeDebugPrivilege）在完整性级别低于高时无法启用。

非管理员也可以以高完整性级别运行，例如UI访问进程，有时以该完整性级别运行，但未获得任何特殊特权或组来使其成为管理员。

### 用户账户控制

我之前提到过，当你全新安装Windows时，创建的第一个用户总是管理员。这样配置用户至关重要；否则，将无法修改系统或安装新软件。

然而，在Windows Vista之前，这种默认行为是一个巨大的安全漏洞，因为普通消费者会安装默认账户，并且很可能永远不会更改它。这意味着大多数人使用完全管理员账户进行日常活动，如浏览网页。如果恶意攻击者能够利用用户浏览器中的安全漏洞，攻击者将获得对Windows机器的完全控制。在沙箱技术普及之前，这种威胁被证明是严重的。

在Vista中，微软通过引入*用户账户控制（UAC）*和拆分管理员令牌改变了这种默认行为。在这种模型中，默认用户仍然是管理员；然而，默认情况下，所有程序都使用一个移除了管理员组和特权的令牌运行。当用户需要执行管理任务时，系统会将进程提升为完全管理员，并显示一个提示，如图4-3所示，请求用户确认后再继续。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure4-3.webp)

图4-3：UAC权限提升的同意对话框

为了让用户更容易使用Windows，你可以配置程序在启动时强制提升。程序的提升属性存储在执行映像中嵌入的清单XML文件中。运行代码清单 4-23中的示例，获取*System32*目录中所有可执行文件的清单信息。


```
PS> ls C:\Windows\System32\*.exe | Get-Win32ModuleManifest
Name                           UiAccess   AutoElevate     ExecutionLevel
----                           --------   -----------     --------------
aitstatic.exe                  False      False           asInvoker
alg.exe                        False      False           asInvoker
appidcertstorecheck.exe        False      False           asInvoker
appidpolicyconverter.exe       False      False           asInvoker
ApplicationFrameHost.exe       False      False           asInvoker
appverif.exe                   False      False           highestAvailable
--snip--
```


*代码清单 4-23：查询可执行文件清单信息*

如果是特殊的、微软批准的程序，清单可以指定程序是否应自动且静默提升（在AutoElevate列中以True值表示）。清单还指示进程是否可以以UI访问权限运行，我们将在本章稍后的“UIAccess 应用程序”一节讨论这个主题。ExecutionLevel列有三个可能的值：

asInvoker  以创建进程的用户身份运行进程。这是默认设置。

highestAvailable  如果用户是拆分令牌管理员，则强制提升到管理员令牌。如果不是，则以创建进程的用户身份运行。

requireAdministrator  无论用户是否为拆分令牌管理员，都强制提升。如果用户不是管理员，系统将提示输入管理员账户的密码。

当某个程序以提升的执行级别被创建时，shell会调用RPC方法RAiLaunchAdminProcess。此方法检查清单并启动提升过程，包括显示同意对话框。也可以使用ShellExecute API（在第 3 章“Shell API”一节中介绍）手动提升任何应用程序，并请求runas操作。PowerShell通过Start-Process命令暴露此行为，如下所示：


```
PS> Start-Process notepad -Verb runas
```


运行此命令时，你应该会看到UAC提示。如果在同意对话框中点击“是”，*notepad.exe*应以管理员身份在桌面上运行。

#### 链接令牌与提升类型

在启用了用户账户控制（User Account Control，UAC）管理员批准模式的典型交互式管理员登录中，Windows 会为同一管理员身份建立两个相互关联的访问令牌：

**筛选后的令牌（Filtered Token）**：通常用于启动桌面和普通用户应用。管理员组 SID 与特权受到过滤，例如某些组被标记为仅拒绝，部分管理特权不再存在；普通交互应用通常使用 Medium 完整性级别。

**完整令牌（Full Token）**：保留相应的管理员组和可用特权，通常用于经过批准的提升进程，具有 High 完整性级别。令牌包含某项特权并不意味着该特权始终处于启用状态。

“拆分令牌管理员”（Split-token Administrator）指同一管理员身份具有一对关联的筛选后令牌和完整令牌。两者并不是两个不同的用户账户，也不是把全部权限拆成互不重叠的两半。普通应用通常在筛选后的上下文中运行，提升操作则依据 UAC 策略选择相应的管理上下文。标准用户通过输入另一管理员账户凭据进行提升时，可能使用不同账户的身份，而不属于此处同一管理员令牌对的情形。

![UAC：关联令牌与进程上下文](./image/diagrams/uac-linked-token-pair.svg)

*补充示意图：以管理员批准模式下的同一管理员交互式登录为例，不涵盖所有 UAC 策略、账户类型或登录方式。*

可以通过 `NtQueryInformationToken` 的 `TokenLinkedToken` 信息类查询关联令牌，并结合 `TokenElevationType` 区分 `Default`、`Full` 和 `Limited` 等状态。能够查询关联令牌的信息不等于可以任意使用该令牌创建高权限进程，相关操作仍需满足访问权限和特权要求。代码清单 4-24 使用 PowerShell 检查关联令牌的部分属性。


```
❶ PS> Use-NtObject($token = Get-NtToken -Linked) {
    Format-NtToken $token -Group -Privilege -Integrity -Information
}
GROUP SID INFORMATION
-----------------
Name                          Attributes
----                          ----------
❷ BUILTIN\Administrators        Mandatory, EnabledByDefault, Enabled, Owner
--snip--

PRIVILEGE INFORMATION
---------------------
Name                          Luid              Enabled
----                          ----              -------
SeIncreaseQuotaPrivilege      00000000-00000005 False
❸ SeSecurityPrivilege           00000000-00000008 False
SeTakeOwnershipPrivilege      00000000-00000009 False
--snip--

INTEGRITY LEVEL
---------------
❹ High

TOKEN INFORMATION
-----------------
❺ Type          : Impersonation
Imp Level     : Identification
Auth ID       : 00000000-0009361F
❻ Elevated      : True
❼ Elevation Type: Full
Flags         : NotLow
```

*代码清单 4-24：显示链接令牌的属性*

本例通过 `Get-NtToken` 的 `Linked` 参数取得关联令牌，并查看组 SID、特权、完整性级别和令牌信息❶。输出中 `BUILTIN\Administrators` 组处于启用状态❷，同时包含 `SeSecurityPrivilege` 等管理特权❸。这些信息与示例所查询的完整管理员令牌相符。仍需区分某项特权存在于令牌中与该特权当前已启用。

示例中的完整性级别为 High❹，与典型的提升管理员上下文一致。强制完整性控制对不同完整性级别的主体与对象之间的访问施加限制，但不能代替 DACL 等其他授权机制。返回令牌的类型为 Identification 级别的模拟令牌❺，说明查询关联信息不必然得到可直接用于进程创建的主令牌。输出还显示令牌已提升❻，提升类型为 Full❼。代码清单 4-25 将其与筛选后的令牌进行比较。

```
❶ PS> Use-NtObject($token = Get-NtToken) {
    Format-NtToken $token -Group -Privilege -Integrity -Information
}
GROUP SID INFORMATION
-----------------
Name                          Attributes
----                          ----------
❷ BUILTIN\Administrators        UseForDenyOnly
--snip--

PRIVILEGE INFORMATION
---------------------
Name                          Luid              Enabled
----                          ----              -------
❸ SeShutdownPrivilege           00000000-00000013 False
SeChangeNotifyPrivilege       00000000-00000017 True
SeUndockPrivilege             00000000-00000019 False
SeIncreaseWorkingSetPrivilege 00000000-00000021 False
SeTimeZonePrivilege           00000000-00000022 False

INTEGRITY LEVEL
---------------
❹ Medium

TOKEN INFORMATION
-----------------
Type          : Primary
Auth ID       : 00000000-0009369B
❺ Elevated      : False
❻ Elevation Type: Limited
❼ Flags         : VirtualizeAllowed, IsFiltered, NotLow
```

*代码清单 4-25：显示受限令牌的属性*

我们首先获取当前令牌的句柄，并使用与代码清单 4-24 中相同的格式对其进行格式化 ❶。在组列表中，我们可以看到 *BUILTIN\Administrators* 已被转换为 UseForDenyOnly 组 ❷。任何其他符合提升 RID 检查的组也会以相同方式转换。

这台机器上的筛选令牌保留了示例列出的五项特权❸。这是本例的输出，不是所有受限令牌的固定特权清单。令牌的完整性级别从完整令牌的 High 降为 Medium❹；它未被提升❺，提升类型为 `TokenElevationTypeLimited`❻，表示这是 UAC 关联令牌中的筛选一侧。

`IsFiltered`❼表示此令牌经过筛选。对照两份输出还可以看到，两枚令牌的 Authentication ID 不同，说明它们关联到不同的登录会话；是否为一对，则应看令牌之间的链接，而不能凭 Authentication ID 的差异推断。筛选组与特权、降低完整性级别、链接两枚令牌是不同步骤。关于普通应用为何默认使用筛选令牌，参见 [Microsoft 的 UAC 机制说明](https://learn.microsoft.com/windows/security/identity-protection/user-account-control/how-user-account-control-works)。

第三种提升类型是 `TokenElevationTypeDefault`，表示当前令牌没有关联令牌。这个值本身不说明令牌是否拥有管理员权限：仍须查看组、特权和相关的访问策略。

```
PS> Use-NtObject($token = Get-NtToken -Anonymous) {$token.ElevationType}
Default
```

在此示例中，匿名用户不是拆分令牌管理员，因此令牌具有默认的提升类型。

#### UI 访问

Windows Vista 中引入的另一项安全功能是 *用户界面特权隔离 (UIPI)*，它防止较低特权进程以编程方式与较高特权进程的用户界面进行交互。这是通过完整性级别强制实施的，这也是 UAC 管理员以高完整性级别运行的另一个原因。

但 UIPI 给设计用于与用户界面交互的应用程序（如屏幕阅读器和触摸键盘）带来了问题。为了绕过此限制而不授予进程过多特权，令牌可以设置 UI 访问标志。进程是否获得 UI 访问权限取决于可执行文件清单文件中的 UiAccess 设置。

此 UI 访问标志向桌面环境发出信号，表明应禁用 UIPI 检查。在代码清单 4-26 中，我们在合适的进程（屏幕键盘 (OSK)）中查询此标志。

```
PS> $process = Start-Process "osk.exe" -PassThru
PS> $token = Get-NtToken -ProcessId $process.Id
PS> $token.UIAccess
True
```

*代码清单 4-26：查询屏幕键盘主令牌中的 UI 访问标志*

我们启动 OSK 并打开其 Token 对象以查询 UI 访问标志。要设置此标志，调用者需要拥有 `SeTcbPrivilege` 特权。普通用户创建 UI 访问进程的唯一方法是使用 UAC 服务。因此，任何 UI 访问进程都需要通过 `ShellExecute` 启动，这就是我们在代码清单 4-26 中使用 `Start-Process` 的原因。当您创建 UI 访问应用程序时，这一切都在后台发生。

#### 虚拟化

Vista 中因 UAC 引入的另一个问题是如何处理旧版应用程序，这些应用程序期望能够写入仅限管理员访问的位置，例如 *Windows* 目录或本地机器注册表配置单元。Vista 实现了一种特殊的解决方法：如果主令牌上启用了虚拟化标志，它将静默地将这些位置的写入重定向到每用户存储。这使得进程看起来好像已成功将资源添加到安全位置。

默认情况下，虚拟化标志会自动在旧版应用程序上启用。不过，你也可以通过在主令牌上设置属性来手动指定它。请在非管理员shell中运行代码清单 4-27中的命令。

```
❶ PS> $file = New-NtFile -Win32Path C:\Windows\hello.txt -Access GenericWrite
New-NtFile : (0xC0000022) - {Access Denied}
A process has requested access to an object, but has not been granted those access rights.

PS> $token = Get-NtToken
❷ PS> $token.VirtualizationEnabled = $true
❸ PS> $file = New-NtFile -Win32Path C:\Windows\hello.txt -Access GenericWrite
❹ PS> $file.Win32PathName
C:\Users\user\AppData\Local\VirtualStore\Windows\hello.txt
```

*代码清单 4-27：在Token对象上启用虚拟化并在C:\Windows中创建文件*

在此清单中，我们首先尝试创建一个可写文件*C:\Windows\hello.txt*❶。此操作因拒绝访问异常而失败。接着，我们获取当前主令牌并将VirtualizationEnabled属性设置为True❷。当我们重复文件创建操作时，现在成功了❸。如果我们查询文件的位置，会发现它位于用户目录下的虚拟存储中❹。只有普通的、无特权的令牌才能启用虚拟化；系统服务和管理员令牌的虚拟化是禁用的。你可以通过查询Token对象上的VirtualizationAllowed属性来了解是否允许虚拟化。

### 安全属性

令牌安全属性（Token Security Attribute）以名称和值集合的形式保存可用于安全决策的附加信息。Windows 可以在令牌中表示本地安全属性、用户声明（User Claim）和设备声明（Device Claim）。每个属性具有明确的值类型，可以包含一个或多个相同类型的值。 本地令牌安全属性、用户声明和设备声明具有不同的求值命名空间；名称相同并不意味着可以互相替代。资源属性则属于被访问对象的安全描述符，可由资源属性 ACE 表示，而不是请求主体令牌中的声明。AD DS 声明类型对象定义声明的来源与适用范围，并非令牌属性本身；目录配置及 Kerberos 传递过程参见《Active Directory》第 4 卷第 16 章。表 4-5 列出了本书所讨论的类型。

| 类型名称      | 描述                                                         |
| :------------ | :----------------------------------------------------------- |
| Int64         | 有符号64位整数                                               |
| UInt64        | 无符号64位整数                                               |
| String        | Unicode字符串                                                |
| Fqbn          | 完全限定的二进制名称；包含版本号和Unicode字符串              |
| Sid           | 一个SID                                                      |
| Boolean       | 真或假值，存储为Int64，其中0表示假，1表示真                  |
| OctetString   | 任意字节数组                                                 |

安全属性还包含控制其使用方式的标志。例如，标志可以影响属性是否参与访问检查、字符串比较是否区分大小写，或者属性是否能够随安全上下文传播。表 4-6 列出了相关标志。

| 标志名称           | 描述                                                         |
| :----------------- | :----------------------------------------------------------- |
| NonInheritable     | 安全属性不能被子进程令牌继承。                               |
| CaseSensitive      | 如果安全属性包含字符串值，比较时应区分大小写。               |
| UseForDenyOnly     | 安全属性仅在检查拒绝访问时使用。                             |
| DisabledByDefault  | 安全属性默认情况下被禁用。                                   |
| Disabled           | 安全属性被禁用。                                             |
| Mandatory          | 安全属性是强制性的。                                         |
| Unique             | 安全属性在本地系统上应是唯一的。                             |
| InheritOnce        | 安全属性只能被子进程继承一次，然后应设置为NonInheritable。   |

在本书讨论的 Windows 环境中，许多进程令牌具有 `TSA://ProcUnique` 安全属性。它包含与进程创建关联的唯一标识信息。代码清单 4-28 使用 `Show-NtTokenEffective` 查看当前有效令牌的安全属性。

```
PS> Show-NtTokenEffective -SecurityAttributes
SECURITY ATTRIBUTES
-------------------
Name             Flags                  ValueType Values
----             -----                  --------- ------
TSA://ProcUnique NonInheritable, Unique UInt64    {133, 1592482}
```

*代码清单 4-28：查询当前进程的安全属性*

输出显示该属性名为 `TSA://ProcUnique`，值类型为 `UInt64`，包含两个数值。本书将其解释为与局部唯一标识符（LUID）相关的表示。`NonInheritable` 表示该属性不按通常方式传递给新的进程令牌；`Unique` 则用于约束同名属性的合并行为。这些标志属于属性元数据，并不等同于访问权限。

修改令牌的本地安全属性需要满足内核规定的权限和特权检查。例如，通过 `NtSetInformationToken` 执行相关操作时会涉及 `SeTcbPrivilege`。用户及设备声明通常来自令牌创建和身份验证过程，下一节将进一步讨论令牌的构造机制。

### 创建令牌

通常，当用户向计算机进行身份验证时，LSASS 会创建令牌。然而，它也可以为不存在的用户创建令牌，例如用于服务的虚拟账户。这些令牌可能是交互式的，用于控制台会话，也可能是网络令牌，用于本地网络。本地认证的用户可以通过调用 Win32 API（如 `LogonUser`）来创建另一个用户的令牌，该 API 会调用 LSASS 来执行令牌创建。

我们不会在第10章之前详细讨论 LSASS。然而，了解 LSASS 如何创建令牌是值得的。为此，LSASS 调用 `NtCreateToken` 系统调用。如前所述，此系统调用需要 `SeCreateTokenPrivilege` 特权，该特权仅授予有限数量的进程。此特权几乎是最高的，因为您可以使用它创建带有任何组或用户 SID 的任意令牌，并访问本地机器上的任何资源。

虽然您通常不需要从 PowerShell 调用 `NtCreateToken`，但如果您启用了 `SeCreateTokenPrivilege`，可以通过 `New-NtToken` 命令来实现。`NtCreateToken` 系统调用接受以下参数：

**令牌类型**    主令牌或模拟令牌

**认证 ID**    LUID 认证 ID；可以设置为任意值

**过期时间**    允许令牌在设定时间后过期

**用户**    用户 SID

**组**    组 SID 列表

**特权**    特权列表

**所有者**    所有者 SID

**主组**    主组 SID

**来源**    来源信息名称

此外，Windows 8 为系统调用引入了以下新功能，您可以通过 `NtCreateTokenEx` 系统调用访问：

**设备组**    设备的附加 SID 列表

**设备声明属性**    定义设备声明的安全属性列表

**用户声明属性**    定义用户声明的安全属性列表

**强制策略**    指示令牌强制完整性策略的标志集

这两个列表之外的任何内容只能在创建新令牌后通过调用 `NtSetInformationToken` 进行配置。根据要设置的令牌属性，您可能需要不同的特权，例如 `SeTcbPrivilege`。让我们演示如何使用代码清单 4-29中的脚本创建新令牌，该脚本必须以管理员身份运行。




```
PS> Enable-NtTokenPrivilege SeDebugPrivilege
❶ PS> $imp = Use-NtObject($p = Get-NtProcess -Name lsass.exe) {
    Get-NtToken -Process $p -Duplicate
}
❷ PS> Enable-NtTokenPrivilege SeCreateTokenPrivilege -Token $imp
❸ PS> $token = Invoke-NtToken $imp {
    New-NtToken -User "S-1-0-0" -Group "S-1-1-0"
}
PS> Format-NtToken $token -User -Group
USER INFORMATION
----------------
Name     Sid
----     ---
❹ NULL SID S-1-0-0

GROUP SID INFORMATION
-----------------
Name                                   Attributes
----                                   ----------
❺ Everyone                               Mandatory, EnabledByDefault, Enabled
Mandatory Label\System Mandatory Level Integrity, IntegrityEnabled
```


*代码清单 4-29：创建新令牌*

普通管理员默认没有 `SeCreateTokenPrivilege` 特权。因此，我们需要从另一个拥有该特权的进程中借用令牌。在大多数情况下，最容易借用的进程是 LSASS。我们打开 LSASS 进程及其令牌，将其复制为模拟令牌 ❶。接下来，我们确保在令牌上启用 `SeCreateTokenPrivilege` ❷。然后，我们可以模拟该令牌并调用 `New-NtToken`，为其传递用户 SID 和单个组 ❸。最后，我们可以打印新令牌的详细信息，包括其用户 SID 集 ❹ 和组集 ❺。`New-NtToken` 命令还会添加一个默认的系统完整性级别 SID，您可以在组列表中看到。

### 令牌分配

如果一个普通用户可以随意把任意的 Primary Token（主令牌） 或 Impersonation Token（模拟令牌） 分配给进程或线程，那么他就可能直接让自己的程序使用其他用户的安全身份，从而访问原本没有权限访问的资源。

这在模拟场景下尤其成问题，因为另一个用户账户只需打开一个命名管道，就可能无意中让服务器获得模拟令牌。

因此，SRM对普通用户在没有 `SeAssignPrimaryTokenPrivilege` 和 `SeImpersonationPrivilege` 特权的情况下能做什么施加了限制。让我们看看普通用户分配令牌必须满足的标准。

#### 分配主令牌

新进程可以通过以下三种方式之一获得主令牌：

- 它可以从父进程继承令牌。
- 令牌可以在进程创建期间分配（例如，使用 `CreateProcessAsUser` API）。
- 令牌可以在进程创建后、进程启动前，通过 `NtSetInformationProcess` 设置。

从父进程继承令牌是迄今为止最常见的令牌分配方式。例如，当你从 Windows 开始菜单启动应用程序时，新进程将继承 Explorer 进程的令牌。

如果进程没有从父进程继承令牌，进程将接收一个令牌句柄，该句柄必须具有 `AssignPrimary` 访问权限。如果对令牌对象的访问获得，SRM 会对令牌施加进一步的标准，以防止分配更高权限的令牌（除非调用者的主令牌启用了 `SeAssignPrimaryTokenPrivilege`）。

内核函数 `SeIsTokenAssignableToProcess` 强制执行令牌标准。首先，它检查分配的令牌的完整性级别是否小于或等于当前进程主令牌的完整性级别。如果满足该标准，它接着检查令牌是否满足 图 4-4 中显示的任一标准：即令牌要么是调用者主令牌的子令牌，要么是其兄弟令牌。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure4-4.webp)

图 4-4：SeIsTokenAssignableToProcess 主令牌分配标准

我们先介绍子令牌的情况。用户进程可以基于现有令牌创建新令牌。发生这种情况时，新令牌内核对象中的 `ParentTokenId` 属性会被设置为父令牌的 ID。如果新令牌的 `ParentTokenId` 与当前主令牌的 ID 值匹配，则分配被允许。受限令牌就是子令牌的例子；当你使用 `NtFilterToken` 创建受限令牌时，新令牌的父令牌 ID 会被设置为原始令牌的 ID。

*兄弟令牌* 是与现有令牌在同一身份验证会话中创建的令牌。为了测试此标准，该函数会比较两个令牌的父令牌 ID 和身份验证 ID。如果它们相同，则可以分配该令牌。此检查还会测试身份验证会话是否是由内核设置的特殊兄弟会话（一种罕见的配置）。兄弟令牌的常见示例包括从当前进程令牌复制的令牌和lowbox令牌。

请注意，该函数不检查令牌所代表的用户，如果令牌符合任一标准，则有可能将其分配给新进程。如果不符合标准，则在令牌分配期间将返回 `STATUS_PRIVILEGE_NOT_HELD` 错误。

`runas` 实用程序如何在普通用户身份下，在这些限制条件下创建新进程？它使用 `CreateProcessWithLogon` API，该 API 对用户进行身份验证，并从具有绕过这些检查所需特权的系统服务启动进程。

如果我们尝试分配进程令牌，即使是为同一用户分配令牌，也会看到操作多么容易失败。以非管理员用户身份运行 代码清单 4-30 中的代码。




```
PS> $token = Get-NtToken -Filtered -Flags DisableMaxPrivileges
❶ PS> Use-NtObject($proc = New-Win32Process notepad -Token $token) {
    $proc | Out-Host
}
Process            : notepad.exe
Thread             : thread:11236 - process:9572
Pid                : 9572
Tid                : 11236
TerminateOnDispose : False
ExitStatus         : 259
ExitNtStatus       : STATUS_PENDING

❷ PS> $token = Get-NtToken -Filtered -Flags DisableMaxPrivileges -Token $token
PS> $proc = New-Win32Process notepad -Token $token
❸ Exception calling "CreateProcess" with "1" argument(s): "A required privilege
is not held by the client"
```


*代码清单 4-30：使用受限令牌创建进程*

在这里，我们创建两个受限令牌，并使用它们创建记事本实例。在第一次尝试中，我们基于当前主令牌创建令牌 ❶。新令牌中的父令牌 ID 字段被设置为主令牌的 ID，当我们在进程创建期间使用该令牌时，操作成功。

在第二次尝试中，我们创建另一个令牌，但基于之前创建的令牌 ❷。使用此令牌创建进程会因特权错误而失败 ❸。这是因为第二个令牌的父令牌 ID 被设置为已构造令牌的 ID，而不是主令牌的 ID。由于该令牌既不符合子令牌也不符合兄弟令牌的标准，此操作在分配期间将失败。

你可以通过使用 `NtSetInformationProcess` 系统调用或 `ProcessAccessToken` 在进程创建后设置令牌，PowerShell 通过 `Set-NtToken` 命令公开了此功能（如 代码清单 4-31 所示）。




```
PS> $proc = Get-NtProcess -Current
PS> $token = Get-NtToken -Duplicate -TokenType Primary
PS> Set-NtToken -Process $proc -Token $token
Set-NtToken : (0xC00000BB) - The request is not supported.
```


*代码清单 4-31：在进程启动后设置访问令牌*

此赋值操作不会绕过我们讨论过的任何赋值检查。一旦进程的初始线程开始执行，设置主令牌的选项就会被禁用，因此当我们尝试在已启动的进程上设置令牌时，会收到 `STATUS_UNSUPPORTED` 错误。

#### 分配模拟令牌

与主令牌一样，SRM 要求分配的模拟令牌满足一组特定标准；否则，它将拒绝将令牌分配给线程。有趣的是，这些标准与主令牌的分配标准并不相同。这可能导致某些情况下可以分配模拟令牌但不能分配主令牌，反之亦然。

如果显式指定令牌，则句柄必须具有模拟访问权限。如果模拟是隐式发生的，则内核已经在维护该令牌，并且不需要特定的访问权限。

内核中的 `SeTokenCanImpersonate` 函数负责检查模拟标准。如 图 4-5 所示，此检查比主令牌的分配检查复杂得多。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure4-5.webp)

图 4-5：`SeTokenCanImpersonate` 模拟令牌检查

模拟令牌既可以分配给当前进程中的线程，也可以分配给其他进程中的线程。因此，内核在进行检查时，作为比较基准的主令牌并不是调用者自己的主令牌，而是**目标线程所属进程的主令牌**。该函数执行以下验证步骤：

  1.  检查标识或匿名模拟级别。如果模拟令牌具有这些级别之一，将其分配给线程不会构成安全风险，SRM 会立即允许该分配。如果模拟令牌基于其身份验证 ID 表示匿名用户，此检查也允许分配。

  2.  检查模拟特权。如果启用了 `SeImpersonatePrivilege`，SRM 会再次立即允许该分配。

  3.  比较主令牌和模拟令牌的完整性级别。如果主令牌的完整性级别低于模拟令牌，则拒绝分配。如果相同或更高，则继续检查。

  4.  检查身份验证 ID 是否等于来源 ID。如果模拟令牌的来源登录标识符等于主令牌的身份验证标识符，SRM 允许该分配。否则，它继续进行检查。

请注意，此检查有一个有趣的后果。如本章前面所述，普通用户令牌的来源登录标识符设置为 *SYSTEM* 用户的身份验证标识符。这是因为身份验证进程以 *SYSTEM* 用户身份运行。因此，*SYSTEM* 用户可以模拟系统上的任何其他令牌，只要满足完整性级别要求，即使未启用 `SeImpersonatePrivilege` 特权也是如此。

  5.  检查用户 SID 是否相等。如果主令牌的用户 SID 不等于模拟令牌的用户 SID，SRM 拒绝分配。否则，它继续进行检查。此标准允许用户模拟自己的用户账户，但阻止他们模拟其他用户，除非他们拥有其他用户的凭据。当验证其他用户时，LSASS 返回一个模拟令牌，其来源登录标识符设置为调用者的身份验证标识符，因此令牌将通过前一个检查，用户 SID 将永远不会被比较。

  6.  检查提升标志。此检查确保调用者不能为同一用户模拟更高级别的令牌。如果模拟令牌设置了提升标志，但主令牌没有，则模拟将失败。Windows 10 之前的版本不执行此检查，因此以前可以通过先降低完整性级别来模拟 UAC 管理员令牌。

7. 检查沙箱化。此检查确保调用者无法模拟一个沙箱化程度较低的令牌。要模拟一个低沙箱令牌，新令牌必须与包SID匹配，或者是主令牌的受限包SID；否则，模拟将失败。对能力列表不进行检查。对于受限令牌，只要新令牌也是受限令牌即可，即使受限SID列表不同。这同样适用于写受限令牌。SRM具有多种加固机制，使得获取更高权限的沙箱令牌变得困难。

8. 检查控制台会话。最后一步检查控制台会话是否为会话0。这可以防止用户模拟会话0中的令牌，从而获得提升的权限（例如能够创建全局Section对象）。

你可能会认为，如果函数拒绝分配，它会返回STATUS_PRIVILEGE_NOT_HELD错误，但事实并非如此。相反，SRM会将模拟令牌复制为标识级别令牌并分配它。这意味着即使模拟分配失败，线程仍然可以检查令牌的属性。

你可以使用Test-NtTokenImpersonation PowerShell命令来检查你是否能模拟令牌。此命令模拟令牌并从线程重新打开它。然后比较原始令牌和重新打开令牌的模拟级别，并返回布尔结果。在代码清单 4-32中，我们运行一个简单的示例，该示例将因完整性级别检查而失败。请注意，最好不要在你关心的PowerShell进程中运行此脚本，因为你将无法恢复原始完整性级别。

```
PS> $token = Get-NtToken -Duplicate
PS> Test-NtTokenImpersonation $token
True

PS> Set-NtTokenIntegrityLevel -IntegrityLevel Low
PS> Test-NtTokenImpersonation $token
False

PS> Test-NtTokenImpersonation $token -ImpersonationLevel Identification
True
```

*代码清单 4-32：检查令牌模拟*

这些检查相当简单。首先，我们获取当前进程令牌的副本，并将其传递给Test-NtTokenImpersonation。结果为True，表示我们可以在模拟级别模拟该令牌。对于下一次检查，我们将当前进程主令牌的完整性级别降低到低，并再次运行测试。这次返回False，因为不再可能在模拟级别模拟该令牌。最后，我们检查是否可以在标识级别模拟该令牌，这也返回True。

### 实际示例

让我们通过一些实际示例来了解如何在本章中使用各种命令进行安全研究或系统分析。

#### 查找具有UI访问权限的进程

有时，枚举所有你可以访问的进程并检查其主令牌的属性是很有用的。这可以帮助你找到以特定用户身份运行或具有特定属性的进程。例如，你可以识别设置了UI访问标志的进程。在本章前面，我们讨论了如何单独检查UI访问标志。在代码清单 4-33中，我们将对所有可访问的进程执行此检查。




```
PS> $ps = Get-NtProcess -Access QueryLimitedInformation -FilterScript {
    Use-NtObject($token = Get-NtToken -Process $_ -Access Query) {
        $token.UIAccess
    }
}
PS> $ps
Handle Name       NtTypeName Inherit ProtectFromClose
------ ----       ---------- ------- ----------------
3120   ctfmon.exe Process    False   False
3740   TabTip.exe Process    False   False

PS> $ps.Close()
```


*代码清单 4-33：查找具有UI访问权限的进程*

我们首先调用`Get-NtProcess`命令，以`QueryLimitedInformation`访问权限打开所有进程。我们还提供了一个筛选脚本。如果脚本返回`True`，命令将返回该进程；否则，它将关闭该进程的句柄。

在脚本中，我们以`Query`访问权限打开进程的令牌，并返回`UIAccess`属性。结果将进程列表筛选为仅包含使用UI访问令牌运行的进程。我们显示找到的进程。

#### 查找可模拟的令牌句柄

有几种官方方法可以获取要模拟的令牌，例如使用远程过程调用(Remote Procedure Call, RPC)或打开进程的主令牌。另一种方法是查找现有的`Token`对象句柄，你可以复制这些句柄并用于模拟。

如果你以非管理员用户身份运行并拥有`SeImpersonatePrivilege`特权（例如`LOCAL SERVICE`等服务帐户），或者为了评估沙箱的安全性以确保沙箱无法打开并模拟更高特权的令牌，此技术可能很有用。你还可以通过等待用户连接到Windows机器（例如通过网络）来访问另一个用户的资源。如果你获取了用户的令牌，就可以重用其身份，而无需知道其密码。代码清单 4-34展示了此想法的简单实现。




```
PS> function Get-ImpersonationTokens {
  ❶ $hs = Get-NtHandle -ObjectType Token
    foreach($h in $hs) {
        try {
          ❷ Use-NtObject($token = Copy-NtObject -Handle $h) {
              ❸ if (Test-NtTokenImpersonation -Token $token) {
                    Copy-NtObject -Object $token
                }
            }
        } catch {
        }
    }
}
❹ PS> $tokens = Get-ImpersonationTokens
❺ PS> $tokens | Where-Object Elevated
```


*代码清单 4-34：查找可模拟的提升令牌句柄*

在`Get-ImpersonationTokens`函数中，我们使用`Get-NtHandle`命令获取所有`Token`类型的句柄列表❶。然后，对于每个句柄，我们尝试使用`Copy-NtObject`命令将句柄复制到当前进程❷。如果成功，我们测试是否可以成功模拟该令牌；如果可以，我们再次复制令牌，以便它不会被关闭❸。

运行`Get-ImpersonationTokens`函数将返回所有可访问且可模拟的令牌句柄❹。利用这些`Token`对象，我们可以查询感兴趣的属性。例如，我们可以检查令牌是否已提升❺，这可能表明我们可以使用该令牌通过模拟获得额外的特权组。

#### 移除管理员特权

在以管理员身份运行程序时，你可能希望暂时降低特权，以便执行某些操作而不会损坏计算机，例如意外删除系统文件。要执行此操作，你可以使用UAC创建筛选后的低特权令牌所用的相同方法。以管理员身份运行代码清单 4-35中的代码。




```
PS> $token = Get-NtToken -Filtered -Flags LuaToken
PS> Set-NtTokenIntegrityLevel Medium -Token $token
PS> $token.Elevated
False

PS> "Admin" > "$env:windir\admin.txt"
PS> Invoke-NtToken $token {"User" > "$env:windir\user.txt"}
out-file : Access to the path 'C:\WINDOWS\user.txt' is denied.

PS> $token.Close()
```


*代码清单 4-35：移除管理员特权*

我们首先筛选当前令牌并指定`LuaToken`标志。此标志会移除所有管理员组以及受限令牌不允许拥有的额外特权。`LuaToken`标志不会降低令牌的完整性级别，因此我们必须手动将其设置为`Medium`。我们可以通过检查`Elevated`属性是否为`False`来验证该令牌不再被视为管理员令牌。

为了查看实际效果，我们现在可以尝试向仅管理员可访问的位置（例如`Windows`目录）写入文件。当我们使用当前进程令牌尝试此操作时，操作会成功。然而，当我们模拟该令牌尝试执行操作时，操作会因拒绝访问错误而失败。你还可以使用`New-Win32Process` PowerShell命令配合该令牌启动一个使用较低特权令牌的新进程。

### 总结

本章介绍了两种主要类型的令牌：主令牌，它与进程相关联；以及模拟令牌，它与线程相关联，允许进程临时模拟另一个用户。我们探讨了这两种令牌的重要属性，如组、特权和完整性级别，以及这些属性如何影响令牌所暴露的安全身份。随后，我们讨论了两种沙箱令牌（受限令牌和lowbox令牌），浏览器和文档阅读器等应用程序使用它们来限制潜在远程代码执行漏洞造成的损害。

接下来，我们考虑了令牌如何用于表示管理员特权，包括Windows如何为普通桌面用户实现用户账户控制（UAC）和拆分令牌管理员。在此讨论中，我们详细探讨了操作系统认为管理员或提升令牌的具体标准。

最后，我们讨论了将令牌分配给进程和线程的步骤。我们定义了普通用户分配令牌所需满足的具体条件，以及主令牌和模拟令牌检查之间的差异。

在下一章中，我们将讨论安全描述符。这些描述符根据调用者访问令牌中的身份和组来定义对资源的访问权限。

## 5. 安全描述符

上一章介绍了安全访问令牌，它向安全参考监视器（SRM）描述用户的身份。本章将介绍另一项核心机制：安全描述符（Security Descriptor）。安全描述符定义资源的安全属性，包含多个重要组成部分。

首先，安全描述符记录资源的所有者，使 SRM 能够向所有者授予访问其资源所需的特定权限。其次，它可以包含自主访问控制（Discretionary Access Control，DAC）和强制访问控制（Mandatory Access Control，MAC）信息，用于授予或拒绝用户及组的访问。最后，安全描述符还可以包含用于生成审计事件的规则。

几乎所有内核资源都具有安全描述符。用户模式应用程序也可以使用安全描述符实现自己的访问控制，而不必创建内核资源。

理解安全描述符的结构，是理解 Windows 安全模型的重要基础。安全描述符用于保护内核对象，也用于保护服务等许多用户模式组件；在某些场景中，它还会跨越网络边界，用于保护远程资源。无论是开发 Windows 应用程序，还是研究 Windows 安全机制，都很可能需要读取或创建安全描述符。熟悉其内部结构，可以让这些工作更容易开展。下面先从安全描述符的组成结构开始。

### 安全描述符的结构

Windows 使用二进制结构表示安全描述符（Security Descriptor，SD）。根据表示形式，其内部可以通过指针或相对偏移定位 SID 与 ACL。安全描述符不是访问控制列表的别名：ACL 只是其中的一类组成部分。安全描述符包含以下七个部分：

- 版本号；
- 可选的资源管理器控制标志；
- 控制标志；
- 可选的所有者 SID；
- 可选的组 SID；
- 可选的自主访问控制列表（Discretionary Access Control List，DACL）；
- 可选的系统访问控制列表（System Access Control List，SACL）。

下面逐一介绍这些组成部分。

安全描述符的第一个字段是*版本号*，用于标识二进制格式的版本。目前只定义了一个版本，因此该字段始终为 `1`。

版本号之后是可选的资源管理器控制标志。实际分析中很少会遇到这些标志被设置的情况，不过 Active Directory 会使用它们，我们将在第 11 章进一步讨论。

接下来是一组*控制标志*。这些标志主要用于说明三件事：安全描述符中的哪些可选组件有效；安全描述符及其组件是如何创建的；以及将安全描述符应用到对象时应如何处理。表 5-1 列出了已定义的控制标志。表中的继承等概念会在下一章进一步解释。

| 名称 | 值 | 描述 |
| --- | --- | --- |
| OwnerDefaulted | 0x0001 | 所有者 SID 通过默认方式分配。 |
| GroupDefaulted | 0x0002 | 组 SID 通过默认方式分配。 |
| DaclPresent | 0x0004 | 安全描述符中存在 DACL。 |
| DaclDefaulted | 0x0008 | DACL 通过默认方式分配。 |
| SaclPresent | 0x0010 | 安全描述符中存在 SACL。 |
| SaclDefaulted | 0x0020 | SACL 通过默认方式分配。 |
| DaclUntrusted | 0x0040 | 与 ServerSecurity 一起使用时，表示 DACL 不受信任。 |
| ServerSecurity | 0x0080 | DACL 被替换为服务器 ACL。有关其用途，请参阅第 6 章。 |
| DaclAutoInheritReq | 0x0100 | 请求子对象自动继承 DACL。 |
| SaclAutoInheritReq | 0x0200 | 请求子对象自动继承 SACL。 |
| DaclAutoInherited | 0x0400 | DACL 支持自动继承。 |
| SaclAutoInherited | 0x0800 | SACL 支持自动继承。 |
| DaclProtected | 0x1000 | DACL 受到保护，不进行继承。 |
| SaclProtected | 0x2000 | SACL 受到保护，不进行继承。 |
| RmControlValid | 0x4000 | 资源管理器控制标志有效。 |
| SelfRelative | 0x8000 | 安全描述符采用自相对格式。 |

所有者 SID（Owner SID）标识资源的所有者，通常对应某个用户，也可以对应一个符合条件的组，例如 Administrators。所有者通常隐含拥有读取安全描述符中访问控制信息和修改 DACL 的权限，因此即使当前 DACL 没有授予这些权限，也往往可以重新配置 DACL。不过，这并不意味着所有者自动拥有资源的全部访问权限；在支持 OWNER RIGHTS SID 的系统中，这些隐含权限也可能受到显式 ACE 的限制。

主要组 SID（Primary Group SID）与所有者 SID 一样是安全描述符中的身份字段，但现代 Windows 的常规访问控制很少使用它。该字段主要源于对 POSIX 安全模型的兼容需求。

在常规 Windows DACL 访问检查中，安全描述符的主要组 SID 不会像 POSIX 文件的所属组一样自动获得专门的权限。主体令牌中的组 SID 则是用于匹配 ACE 的重要依据，两者不应混淆。

自主访问控制列表（DACL）由一组访问控制项（Access Control Entry，ACE）组成，描述哪些安全主体可以获得或被拒绝哪些权限。之所以称为“自主”访问控制，是因为具有相应权限的主体可以设置资源的 DACL。ACE 的具体结构将在后面的“ACL 头部与 ACE”一节介绍。

- ACE 适用的用户或组的 SID；
- ACE 的类型；
- 允许或拒绝该 SID 访问的访问掩码。

系统访问控制列表（SACL）同样由 ACE 组成，但其用途不同于 DACL。传统 SACL 审计 ACE 用于描述哪些访问行为应被审计，实际是否产生审计事件还取决于系统的审计策略。Windows Vista 及后续版本也利用 SACL 保存强制标签等非审计 ACE，其中部分 ACE 会影响访问检查。

`DaclPresent` 和 `SaclPresent` 控制标志分别表示安全描述符中的 DACL 和 SACL 是否被指定。当存在标志已设置，而对应的 ACL 指针为空时，称为 NULL ACL。NULL DACL 不施加自主访问控制限制，而 NULL SACL 不包含相应的审计或其他系统访问控制项。这两种情况应分别理解。

NULL ACL 不同于空 ACL（Empty ACL）。空 ACL 具有有效的 ACL 头部，但 ACE 数量为零。空 DACL 不通过 ACE 授予权利，而 NULL DACL 不施加自主访问控制限制；其他适用检查仍可能影响结果。未指定 DACL 与显式指定 NULL DACL 在对象创建、继承和默认安全设置处理中也可能具有不同含义，不能将它们视为完全相同的结构。

### SID 的结构

到目前为止，我们一直将 SID 视为不透明的二进制值或数字字符串。本节将进一步分析 SID 的内部组成。图 5-1 展示了 SID 在内存中的存储方式。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure5-1.webp)

图 5-1：内存中的 SID 结构

二进制 SID 由四个部分组成：

**修订版本（Revision）**：始终为 1，因为目前没有定义其他版本号。

**子授权数量（SubAuthority Count）**：SID 中 32 位子授权值（SubAuthority）的数量。

**标识机构（Identifier Authority）**：用于标识颁发该 SID 的机构。

**子授权值（SubAuthority）**：零个或多个 32 位值。对于常见的本地账户与 AD 域账户 SID，末尾子授权值通常作为相对标识符（Relative Identifier，RID），前面的部分标识账户所属的安全主体命名空间。不能将所有 SID 的每个子授权值都称为账户 RID。

标识机构可以使用任意值，但 Windows 预定义了一些常见机构。所有知名机构的 SID 都以五个零字节开头，后面再跟表 5-2 中列出的最终值。

| 名称 | 最终值 | 示例名称 |
| --- | --- | --- |
| Null | 0 | NULL SID |
| World | 1 | Everyone |
| Local | 2 | CONSOLE LOGON |
| Creator | 3 | CREATOR OWNER |
| Nt | 5 | BUILTIN\Users |
| Package | 15 | APPLICATION PACKAGE AUTHORITY\Your Internet connection |
| MandatoryLabel | 16 | Mandatory Label\Medium Mandatory Level |
| ScopedPolicyId | 17 | N/A |
| ProcessTrust | 19 | TRUST LEVEL\ProtectedLight-Windows |

标识机构之后是相对标识符。一个 SID 可以包含一个或多个 RID，其中域 RID 后面还可以跟随用户或组的 RID。

下面以知名组 *BUILTIN\Users* 为例，逐步构建它的 SID。请注意，域组件与组名之间使用反斜杠分隔。本例中的域是 *BUILTIN*，它是一个预定义域，由单个 RID（32）表示。代码清单 5-1 使用 PowerShell 的 `Get-NtSid` 命令构建 BUILTIN 域的域 SID，然后使用 `Get-NtSidName` 查询系统为该 SID 定义的名称。

~~~
PS> $domain_sid = Get-NtSid -SecurityAuthority Nt -RelativeIdentifier 32
PS> Get-NtSidName $domain_sid
Domain  Name    Source  NameUse Sddl
------  ----    ------  ------- ----
BUILTIN BUILTIN Account Domain  S-1-5-32
~~~

*代码清单 5-1：查询 BUILTIN 域的 SID*

BUILTIN 域的 SID 属于 Nt 标识机构。这里通过 `SecurityAuthority` 参数指定标识机构，并使用 `RelativeIdentifier` 参数指定 RID。

随后，将得到的 SID 传递给 `Get-NtSidName`。输出的前两列分别显示域名称和 SID 名称。本例中两者相同，这是 BUILTIN 域本身的特性。

下一列表示名称的来源。本例显示为 Account，说明名称是从 LSASS 查询得到的。如果来源显示为 WellKnown，则表示 PowerShell 已经预先知道该名称，无需向 LSASS 查询。第四列 `NameUse` 表示 SID 的类型，本例为 Domain，符合预期。最后一列显示 SID 的 SDDL 格式。

域 SID 后面还可以附加 RID，以标识具体用户或组。对于 *Users* 组，Windows 预定义的 RID 为 545。代码清单 5-2 将 RID 545 添加到基础域 SID，构造出该组的 SID。

~~~
PS> $user_sid = Get-NtSid -BaseSid $domain_sid -RelativeIdentifier 545
PS> Get-NtSidName $user_sid
Domain  Name  Source  NameUse Sddl
------  ----  ------  ------- ----
BUILTIN Users Account Alias   S-1-5-32-545

PS> $user_sid.Name
BUILTIN\Users
~~~

*代码清单 5-2：从标识机构和 RID 构建 SID*

现在，输出中的 SID 名称为 *Users*。还要注意，`NameUse` 的值为 Alias，表示该 SID 对应的是本地内置组，而不是用户定义的组（Group）。打印 SID 的 `Name` 属性时，会得到完整限定名称，域和名称之间以反斜杠分隔。

你可以在 Microsoft 技术文档和其他网站上找到已知 SID 列表。不过，Microsoft 有时也会添加未公开记录的 SID。因此，可以尝试不同的标识机构和 RID，观察系统还能识别出哪些用户和组。仅仅查询不同的 SID 不会对系统造成影响。例如，将代码清单 5-2 中的 RID 545 替换为 544，就可以得到 *BUILTIN\Administrators* 组的 SID，如代码清单 5-3 所示。

~~~
PS> Get-NtSid -BaseSid $domain_sid -RelativeIdentifier 544
Name                   Sid
----                   ---
BUILTIN\Administrators S-1-5-32-544
~~~

*代码清单 5-3：查询 Administrators 组的 SID*

记住每个 SID 的标识机构和 RID 可能并不容易，而且未必总能准确回忆出查询名称时应使用的参数。正如第 2 章所述，`Get-NtSid` 提供了通过已知 SID 集合进行查询的方式。例如，要查询 *Administrators* 组的 SID，可以运行代码清单 5-4 中的命令。

~~~
PS> Get-NtSid -KnownSid BuiltinAdministrators
Name                   Sid
----                   ---
BUILTIN\Administrators S-1-5-32-544
~~~

*代码清单 5-4：查询已知的 Administrators 组 SID*

Windows 操作系统中存在各种各样的 SID。理解 SID 的结构非常重要，因为这能帮助你快速判断一个 SID 可能代表什么。例如，如果发现一个使用 Nt 标识机构、且第一个 RID 为 32 的 SID，就可以判断它属于内置用户或组。掌握 SID 结构还可以帮助你在缺少专用工具时，从崩溃转储或内存中识别并提取 SID。

### 绝对与相对安全描述符

内核支持两种安全描述符的二进制表示形式：绝对格式和相对格式。本节将分别介绍这两种格式，并比较它们各自的优缺点。

两种格式都以相同的三个值开头：修订版本号、资源管理器控制标志和控制标志。控制标志中的 `SelfRelative` 标志决定安全描述符采用哪种格式，如图 5-2 所示。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure5-2.webp)

图 5-2：选择安全描述符格式

安全描述符头部总计 32 位，由两个 8 位字段（修订版本号和 `Sbz1`）以及一个 16 位控制标志组成。资源管理器控制标志存储在 `Sbz1` 中；只有设置了 `RmControlValid` 控制标志时，这些标志才有效，但无论该标志是否设置，`Sbz1` 字段都会存在。安全描述符的其他部分紧随头部之后。

最简单的形式是绝对安全描述符。当 `SelfRelative` 标志未设置时，安全描述符采用绝对格式。公共头部之后依次是四个指针，分别指向内存中的所有者 SID、组 SID、DACL 和 SACL，如图 5-3 所示。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure5-3.webp)

图 5-3：绝对安全描述符的结构

每个指针都保存一个绝对内存地址，实际数据存储在该地址处。因此，指针大小取决于应用程序是 32 位还是 64 位。指针也可以设置为 NULL，以表示相应的值不存在。所有者 SID 和组 SID 则按照前面介绍的二进制 SID 格式存储。

当设置了 `SelfRelative` 标志时，安全描述符采用相对格式。相对格式不使用绝对内存地址，而是将各组成部分的位置保存为相对于安全描述符起始地址的正偏移量。图 5-4 展示了相对安全描述符的结构。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure5-4.webp)

图 5-4：相对安全描述符的结构

相对安全描述符的所有数据都存储在一个连续的内存块中。ACL 本身已经采用相对格式（下一节会进一步介绍），因此嵌入相对安全描述符时不需要特殊处理。每个偏移量始终为 32 位，与系统位数无关。如果偏移量为 0，则表示相应的值不存在，这与绝对格式中的 NULL 指针作用相同。

绝对安全描述符的主要优势是便于单独更新其中的组成部分。例如，要替换所有者 SID，只需在内存中分配一个新的 SID，再将其地址赋给所有者指针即可。相对安全描述符则不同：如果新的所有者 SID 比旧 SID 占用更多空间，可能需要重新调整整个安全描述符的内存布局。

相对安全描述符的优势在于可以放在一个连续的内存块中，因此容易序列化为文件或注册表项等持久化格式。分析资源安全性时，往往需要从内存或持久化存储中提取安全描述符。理解这两种格式，有助于判断如何读取并查看或修改安全描述符。

大多数 API 和系统调用都接受这两种格式，并通过检查 `SelfRelative` 标志自动判断如何处理。不过也存在例外：某些 API 只接受其中一种格式。如果传入了不符合要求的格式，通常会收到 `STATUS_INVALID_SECURITY_DESCR` 等错误。API 返回的安全描述符几乎总是相对格式，因为这种格式更容易管理内存。需要在两种格式之间转换时，可以使用 `RtlAbsoluteToSelfRelativeSD` 和 `RtlSelfRelativeToAbsoluteSD` API。

PowerShell 模块使用统一的 `SecurityDescriptor` 对象来处理安全描述符，无论其原始格式是绝对格式还是相对格式。该对象基于 .NET 实现，只有在需要与原生代码交互时，才会转换为相应的绝对或相对格式。可以检查 `SelfRelative` 属性，判断该对象是否由相对安全描述符生成。


### ACL 头部与 ACE

DACL 和 SACL 虽然承担不同的安全控制职责，却采用相同的基本二进制结构。本节介绍 ACL 及其条目在内存中的布局，第 7 章将进一步讨论它们如何参与访问检查。

#### ACL 头部结构

ACL 由固定格式的头部和随后排列的零个或多个 ACE 组成，保存在一段连续的内存中，如图 5-5 所示。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure5-5.webp)

图5-5：ACL结构的顶层概览

ACL 头部包含修订版本号、ACL 的总大小（字节数），以及 ACL 中包含的 ACE 数量，如图 5-6 所示。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure5-6.webp)

图5-6：ACL头结构

头部中的 `Sbz1` 和 `Sbz2` 是保留字段，应设置为零。`Revision` 字段表示 ACL 格式的修订版本，并决定其中允许使用的 ACE 类型。如果包含该修订版本不支持的 ACE，则 ACL 可能被判定为无效。本节介绍以下修订版本：

**默认**    默认的ACL修订版本。支持所有基本ACE类型，如允许和拒绝。指定为修订值2。

**复合**    在默认ACL修订版本基础上增加了对复合ACE的支持。指定为修订值3。

**对象**    在复合修订版本基础上增加了对对象ACE的支持。指定为修订值4。

#### ACE 结构

ACL 头部之后是 ACE 序列。ACE 的长度可变，但每个 ACE 都以公共头部开始，其中包含 ACE 类型、标志及该 ACE 的总大小。头部之后的字段布局由 ACE 类型决定，如图 5-7 所示。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure5-7.webp)

图5-7：ACE结构

由于各类 ACE 共享同一种头部格式，应用程序解析 ACL 时可以先读取并验证 ACE 头部，再依据类型解析其余字段。如果不识别某个 ACE 类型，也可以根据其长度跳过该条目进行结构遍历。这不代表访问检查程序可以忽略未知 ACE 后自行授予访问权限。

表 5-3 列出了不同 ACE 类型、支持该类型所需的最低 ACL 修订版本，以及它们适用的 ACL 类别。

| ACE 类型                | 值     | 最低修订版本 | ACL  | 描述                                                         |
| :---------------------- | :----- | :----------- | :--- | :----------------------------------------------------------- |
| 允许（Allowed）         | 0x0    | 默认         | DACL | 授予对资源的访问权限                                         |
| 拒绝（Denied）          | 0x1    | 默认         | DACL | 拒绝对资源的访问权限                                         |
| 审计（Audit）           | 0x2    | 默认         | SACL | 审计对资源的访问                                             |
| 警报（Alarm）           | 0x3    | 默认         | SACL | 访问资源时触发警报；未使用                                   |
| 允许复合（AllowedCompound） | 0x4 | 复合         | DACL | 在模拟期间授予对资源的访问权限                               |
| 允许对象（AllowedObject） | 0x5  | 对象         | DACL | 授予对具有对象类型的资源的访问权限                           |
| 拒绝对象（DeniedObject） | 0x6   | 对象         | DACL | 拒绝对具有对象类型的资源的访问权限                           |
| 审计对象（AuditObject） | 0x7   | 对象         | SACL | 审计对具有对象类型的资源的访问                               |
| 警报对象（AlarmObject） | 0x8   | 对象         | SACL | 访问具有对象类型的资源时触发警报；未使用                     |
| 允许回调（AllowedCallback） | 0x9 | 默认         | DACL | 通过回调授予对资源的访问权限                                 |
| 拒绝回调（DeniedCallback） | 0xA | 默认         | DACL | 通过回调拒绝对资源的访问权限                                 |
| 允许回调对象（AllowedCallbackObject） | 0xB | 对象 | DACL | 通过回调和对象类型授予访问权限                               |
| 拒绝回调对象（DeniedCallbackObject） | 0xC | 对象 | DACL | 通过回调和对象类型拒绝访问权限                               |
| 审计回调（AuditCallback） | 0xD  | 默认         | SACL | 通过回调审计访问                                             |
| 警报回调（AlarmCallback） | 0xE  | 默认         | SACL | 通过回调访问时触发警报；未使用                               |
| 审计回调对象（AuditCallbackObject） | 0xF | 对象 | SACL | 通过回调和对象类型审计访问                                   |
| 警报回调对象（AlarmCallbackObject） | 0x10 | 对象 | SACL | 通过回调和对象类型访问时触发警报；未使用                     |
| 强制标签（MandatoryLabel） | 0x11 | 默认         | SACL | 指定强制标签                                               |
| 资源属性（ResourceAttribute） | 0x12 | 默认       | SACL | 指定资源的属性                                               |
| 作用域策略ID（ScopedPolicyId） | 0x13 | 默认     | SACL | 指定资源的中央访问策略ID                                     |
| 进程信任标签（ProcessTrustLabel） | 0x14 | 默认 | SACL | 指定进程信任标签以限制资源访问                               |
| 访问过滤器（AccessFilter） | 0x15 | 默认       | SACL | 指定资源的访问过滤器                                         |

虽然Windows官方支持所有这些ACE类型，但内核不使用警报类型。用户应用程序可以指定自己的ACE类型，但用户模式和内核模式中的各种API会检查有效类型，如果ACE类型未知，将生成错误。

ACE 头部之后的数据布局主要包括普通 ACE、复合 ACE 和对象 ACE 三种形式。普通 ACE（例如基本允许 ACE 和拒绝 ACE）在头部之后包含以下字段，括号中注明字段大小：

**访问掩码（32位）**    根据ACE类型授予或拒绝的访问掩码

**SID（可变大小）**    SID，采用本章前面描述的二进制格式

*复合ACE*用于模拟期间。这些ACE可以同时授予模拟调用者和进程用户的访问权限。它们的唯一有效类型是允许复合。尽管最新版本的Windows仍然支持复合ACE，但它们实际上未记录在案，可能已被弃用。我将其包含在本书中是为了完整性。它们的格式如下：

**访问掩码（32位）**    要授予的访问掩码

**复合ACE类型（16位）**    设置为1，表示该ACE用于模拟

**保留（16位）**    始终为0

**服务器SID（可变大小）**    二进制格式的服务器SID；与服务用户匹配

**SID（可变大小）**    二进制格式的SID；与模拟用户匹配

对象特定 ACE（Object-specific ACE，简称 Object ACE）支持 Active Directory 等目录服务的细粒度访问控制。AD 使用 128 位 GUID 标识架构类、属性、属性集及特定权利。对象 ACE 不仅包含访问掩码，还可以限定该访问权所针对的类型或属性。例如，创建子对象的访问权可以限定到某一子对象类。访问掩码与 GUID 必须结合解释。对象 ACE 的主要字段如下：

**访问掩码（32位）**    根据ACE类型授予或拒绝的访问掩码

**标志（32位）**    用于指示以下哪些GUID存在

**对象类型（16 字节）**：ObjectType GUID；只有在相应存在标志（第 0 位）设置时才包含该字段，其含义取决于访问掩码。

**继承对象类型（16 字节）**：InheritedObjectType GUID；仅当相应存在标志（第 1 位）设置时包含该字段。它限定适用继承的对象类，而不是访问权本身所针对的属性或扩展权利。继承仍受 ACE 继承标志和子对象的保护状态约束。

**SID（可变大小）**    二进制格式的SID

部分 ACE 类型在固定字段之外还可以携带附加数据。例如，回调 ACE（Callback ACE）可以包含条件表达式的二进制表示。在访问检查中，除了判断 SID 和访问掩码，还需要按照相应规则计算条件表达式是否满足。代码清单 5-5 使用 `ConvertFrom-NtAceCondition` 展示条件表达式的编码结果。

```
PS> ConvertFrom-NtAceCondition 'WIN://TokenId == "XYZ"' | Out-HexDump -ShowAll
          00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 61 72 74 78 F8 1A 00 00 00 57 00 49 00 4E 00 3A  - artx.....W.I.N.:
00000010: 00 2F 00 2F 00 54 00 6F 00 6B 00 65 00 6E 00 49  - ././.T.o.k.e.n.I
00000020: 00 64 00 10 06 00 00 00 58 00 59 00 5A 00 80 00  - .d......X.Y.Z...
```

*代码清单 5-5：解析条件表达式并显示二进制数据*

我们将这些ACE称为*回调ACE*，因为在Windows 8之前，应用程序需要调用`AuthzAccessCheck` API来处理它们。该API接受一个回调函数，该函数会被调用来确定是否在访问检查中包含回调ACE。自Windows 8起，内核访问检查已内置支持代码清单 5-5所示格式的条件ACE，尽管用户应用程序可以自由指定自己的格式并手动处理这些ACE。

ACE 头部中的标志主要用于描述该 ACE 的继承方式，以及部分 ACE 类型的特有行为。表 5-4 列出了已定义的标志。

| ACE标志             | 值    | 描述                                                         |
| :----------------- | :---- | :----------------------------------------------------------- |
| ObjectInherit      | 0x1   | ACE可以被对象继承。                                          |
| ContainerInherit   | 0x2   | ACE可以被容器继承。                                          |
| NoPropagateInherit | 0x4   | ACE的继承标志不会传播到子对象。                              |
| InheritOnly        | 0x8   | ACE仅用于继承，不用于访问检查。                              |
| Inherited          | 0x10  | ACE是从父容器继承的。                                        |
| Critical           | 0x20  | ACE是关键的，不能被移除。仅适用于允许类型的ACE。             |
| SuccessfulAccess   | 0x40  | 应对成功访问生成审计事件。                                   |
| FailedAccess       | 0x80  | 应对失败访问生成审计事件。                                   |
| TrustProtected     | 0x40  | 当与AccessFilter ACE一起使用时，此标志防止修改。             |

继承标志仅占用低5位，将高3位留给ACE特定标志。

### 构建与操作安全描述符

既然你已经熟悉了安全描述符的结构，接下来我们看看如何使用PowerShell来构建和操作它们。最常见的需求是查看安全描述符的内容，以了解应用于资源的访问权限。另一个重要的场景是，当你需要构建一个安全描述符来锁定资源时。本书中使用的PowerShell模块旨在让构建和查看安全描述符尽可能简单。

#### 创建新的安全描述符

要创建新的安全描述符，可以使用 `New-NtSecurityDescriptor` 命令。默认情况下，它会创建一个没有所有者、组、DACL或SACL的新 `SecurityDescriptor` 对象。你可以使用命令的参数来添加这些安全描述符的部分，如 代码清单 5-6 所示。




```
PS> $world = Get-NtSid -KnownSid World
PS> $sd = New-NtSecurityDescriptor -Owner $world -Group $world -Type File
PS> $sd | Format-Table
Owner    DACL ACE Count SACL ACE Count Integrity Level
-----    -------------- -------------- ---------------
Everyone NONE           NONE           NONE
```


*代码清单 5-6：创建具有指定所有者的新安全描述符*

我们首先获取 *World* 组的SID。在调用 `New-NtSecurityDescriptor` 创建新安全描述符时，我们使用这个SID来指定其所有者和组。我们还指定了此安全描述符关联的内核对象类型名称；这一步使得后续的一些命令更易于使用。在此例中，我们假设它是一个文件对象的安全描述符。

然后我们显示安全描述符，并将输出格式化为表格。如你所见，所有者字段设置为 Everyone。组值默认不打印，因为它不是那么重要。目前安全描述符中既没有DACL也没有SACL，也没有指定完整性级别。

要添加一些ACE，我们可以使用 `Add-NtSecurityDescriptorAce` 命令。对于普通的ACE，我们需要指定ACE类型、SID和访问掩码。可选地，我们还可以指定ACE标志。代码清单 5-7 中的脚本向我们的新安全描述符添加了一些ACE。




```
❶ PS> $user = Get-NtSid
❷ PS> Add-NtSecurityDescriptorAce $sd -Sid $user -Access WriteData, ReadData
PS> Add-NtSecurityDescriptorAce $sd -KnownSid Anonymous -Access GenericAll
-Type Denied
PS> Add-NtSecurityDescriptorAce $sd -Name "Everyone" -Access ReadData
❸ PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Access Delete
-Type Audit -Flags FailedAccess
❹ PS> Set-NtSecurityDescriptorIntegrityLevel $sd Low
❺ PS> Set-NtSecurityDescriptorControl $sd DaclAutoInherited, SaclProtected
❻ PS> $sd | Format-Table
Owner    DACL ACE Count SACL ACE Count Integrity Level
-----    -------------- -------------- ---------------
Everyone 3              2              Low

❼ PS> Get-NtSecurityDescriptorControl $sd
DaclPresent, SaclPresent, DaclAutoInherited, SaclProtected

❽ PS> Get-NtSecurityDescriptorDacl $sd | Format-Table
Type    User                         Flags Mask
----    ----                         ----- ----
Allowed GRAPHITE\user                None  00000003
Denied  NT AUTHORITY\ANONYMOUS LOGON None  10000000
Allowed Everyone                     None  00000001

❾ PS> Get-NtSecurityDescriptorSacl $sd | Format-Table
Type           User                                Flags        Mask
----           ----                                -----        ----
Audit          Everyone                            FailedAccess 00010000
MandatoryLabel Mandatory Label\Low Mandatory Level None         00000001
```


*代码清单 5-7：向新安全描述符添加ACE*

我们首先使用 `Get-NtSid` 获取当前用户的SID ❶。我们使用这个SID向DACL添加一个新的允许ACE ❷。我们还通过指定 `Type` 参数为匿名用户添加一个拒绝ACE，然后为 *Everyone* 组添加另一个允许ACE。接着我们修改SACL以添加一个审计ACE ❸，并将强制标签设置为低完整性级别 ❹。为了完成安全描述符的创建，我们设置了 `DaclAutoInherited` 和 `SaclProtected` 控制标志 ❺。

现在我们可以打印刚刚创建的安全描述符的详细信息。显示安全描述符 ❻ 显示DACL现在包含三个ACE和两个SACL，完整性级别为低。我们还显示控制标志 ❼ 以及DACL ❽ 和SACL ❾ 中的ACE列表。

#### ACE 的规范顺序

DACL 中 ACE 的排列顺序会影响访问检查结果，因此 Windows 定义了推荐的规范顺序（Canonical Order）。通常应首先排列显式 ACE，再排列继承 ACE；在同一相关层级的显式 ACE 中，拒绝 ACE 位于允许 ACE 之前。SRM 在执行访问检查时按实际 ACE 顺序处理，而不会自动将任意 DACL 重新排序。下面是本书对相关 ACE 类别排序规则的说明：

  1.  在显式 ACE 中，拒绝类型排在允许类型之前。

  2.  在本例的规范化规则中，普通允许 ACE 排在对象允许 ACE 之前。

  3.  在本例的规范化规则中，普通拒绝 ACE 排在对象拒绝 ACE 之前。

  4.  显式 ACE 排在继承 ACE 之前。继承 ACE 还需要考虑继承来源及层级，而不是将所有拒绝 ACE 一律移到列表最前面。

在代码清单 5-7 中，我们先向 DACL 添加允许 ACE，再添加拒绝 ACE，形成了非规范顺序。可以使用带 `CanonicalizeDacl` 参数的 `Edit-NtSecurity` 命令重新排列 DACL，并通过 `Test-NtSecurityDescriptor` 的 `DaclCanonical` 参数检查其是否符合规范顺序。代码清单 5-8 展示了这两项操作。




```
PS> Test-NtSecurityDescriptor $sd -DaclCanonical
False

PS> Edit-NtSecurityDescriptor $sd -CanonicalizeDacl
PS> Test-NtSecurityDescriptor $sd -DaclCanonical
True

PS> Get-NtSecurityDescriptorDacl $sd | Format-Table
Type    User                         Flags Mask
----    ----                         ----- ----
Denied  NT AUTHORITY\ANONYMOUS LOGON None  10000000
Allowed GRAPHITE\user                None  00000003
Allowed Everyone                     None  00000001
```


*代码清单 5-8：规范化DACL*

比较代码清单 5-8 与代码清单 5-7 中的 ACE 列表，可以看到本例的显式拒绝 ACE 已移至显式允许 ACE 之前，因此访问检查会优先处理这项拒绝规则。

#### 格式化安全描述符

你可以通过 `Format-Table` 命令手动打印安全描述符中的值，但这非常耗时。手动格式化的另一个问题是访问掩码不会被解码，例如，你看到的将是 `00000001` 而不是 `ReadData`。如果能有一种简单的方法来打印安全描述符的详细信息，并根据对象类型进行格式化，那就太好了。这正是 `Format-NtSecurityDescriptor` 的用途。你可以将安全描述符传递给它，该命令会将其打印到控制台。代码清单 5-9 提供了一个示例。




```
PS> Format-NtSecurityDescriptor $sd -ShowAll
Type: File
Control: DaclPresent, SaclPresent

<Owner>
 - Name  : Everyone
 - Sid   : S-1-1-0

<Group>
 - Name  : Everyone
 - Sid   : S-1-1-0

<DACL> (Auto Inherited)
 - Type  : Denied
 - Name  : NT AUTHORITY\ANONYMOUS LOGON
 - SID   : S-1-5-7
 - Mask  : 0x10000000
 - Access: GenericAll
 - Flags : None

 - Type  : Allowed
 - Name  : GRAPHITE\user
 - SID   : S-1-5-21-2318445812-3516008893-216915059-1002
 - Mask  : 0x00000003
 - Access: ReadData|WriteData
 - Flags : None

 - Type  : Allowed
 - Name  : Everyone
 - SID   : S-1-1-0
 - Mask  : 0x00000001
 - Access: ReadData
 - Flags : None

<SACL> (Protected)
 - Type  : Audit
 - Name  : Everyone
 - SID   : S-1-1-0
 - Mask  : 0x00010000
 - Access: Delete
 - Flags : FailedAccess

<Mandatory Label>
 - Type  : MandatoryLabel
 - Name  : Mandatory Label\Low Mandatory Level
 - SID   : S-1-16-4096
 - Mask  : 0x00000001
 - Policy: NoWriteUp
 - Flags : None
```


*代码清单 5-9：显示安全描述符*

我们向 `Format-NtSecurityDescriptor` 传递 `ShowAll` 参数，以确保它显示安全描述符的全部内容；默认情况下，它不会输出 SACL 或较不常见的 ACE（如 `ResourceAttribute`）。请注意，输出的内核对象类型与我们在 代码清单 5-6 中创建安全描述符时指定的 `File` 类型相匹配。指定内核对象类型允许格式化程序打印该类型的解码访问掩码，而不是通用的十六进制值。

输出的下一行显示当前的控制标志。这些标志是根据安全描述符的当前状态动态计算的；稍后，我们将讨论如何更改这些控制标志以改变安全描述符的行为。控制标志之后是所有者 SID、组 SID 和 DACL，它们占据了输出的大部分内容。任何特定于 DACL 的标志都会出现在标题旁边；在这种情况下，这些标志表示我们设置了 `DaclAutoInherited` 标志。接下来，输出按顺序列出 ACL 中的每个 ACE，从 ACE 的类型开始。由于命令知道对象类型，它会打印该类型的解码访问掩码以及十六进制的原始访问掩码。

接下来是 SACL，它显示了我们的单个审计 ACE 以及 `SaclProtected` 标志。最后显示的组件是强制标签。强制标签的访问掩码是强制策略，其解码方式与使用类型特定访问权限的其他 ACE 不同。强制策略可以设置为 表 5-5 中显示的一个或多个位标志。

| 名称        | 值          | 描述                                                         |
| :---------- | :---------- | :----------------------------------------------------------- |
| NoWriteUp   | 0x00000001  | 较低完整性级别的调用者无法写入此资源。                       |
| NoReadUp    | 0x00000002  | 较低完整性级别的调用者无法读取此资源。                       |
| NoExecuteUp | 0x00000004  | 较低完整性级别的调用者无法执行此资源。                       |

默认情况下，`Format-NtSecurityDescriptor` 的输出可能有些冗长。要缩短输出，请指定 `Summary` 参数，它会在保留重要信息的同时尽可能减少数据量。代码清单 5-10 演示了这一点。




```
PS> Format-NtSecurityDescriptor $sd -ShowAll -Summary
<Owner> : Everyone
<Group> : Everyone
<DACL>
<DACL> (Auto Inherited)
NT AUTHORITY\ANONYMOUS LOGON: (Denied)(None)(GenericAll)
GRAPHITE\user: (Allowed)(None)(ReadData|WriteData)
Everyone: (Allowed)(None)(ReadData)
<SACL> (Protected)
Everyone: (Audit)(FailedAccess)(Delete)
<Mandatory Label>
Mandatory Label\Low Mandatory Level: (MandatoryLabel)(None)(NoWriteUp)
```


*代码清单 5-10：以摘要格式显示安全描述符*

我在 第 2 章 中提到，为了便于使用，本书使用的 PowerShell 模块对大多数常见标志使用简单名称，但如果你愿意，也可以显示完整的 SDK 名称（例如，为了与原生代码进行比较）。在使用 `Format-NtSecurityDescriptor` 查看安全描述符内容时，要显示 SDK 名称，请使用 `SDKName` 属性，如 代码清单 5-11 所示。




```
PS> Format-NtSecurityDescriptor $sd -SDKName -SecurityInformation Dacl
Type: File
Control: SE_DACL_PRESENT|SE_SACL_PRESENT|SE_DACL_AUTO_INHERITED|SE_SACL_PROTECTED
<DACL> (Auto Inherited)
 - Type  : ACCESS_DENIED_ACE_TYPE
 - Name  : NT AUTHORITY\ANONYMOUS LOGON
 - SID   : S-1-5-7
 - Mask  : 0x10000000
 - Access: GENERIC_ALL
 - Flags : NONE

 - Type  : ACCESS_ALLOWED_ACE_TYPE
 - Name  : GRAPHITE\user
 - SID   : S-1-5-21-2318445812-3516008893-216915059-1002
 - Mask  : 0x00000003
 - Access: FILE_READ_DATA|FILE_WRITE_DATA
 - Flags : NONE

 - Type  : ACCESS_ALLOWED_ACE_TYPE
 - Name  : Everyone
 - SID   : S-1-1-0
 - Mask  : 0x00000001
 - Access: FILE_READ_DATA
 - Flags : NONE
```


*代码清单 5-11：使用 SDK 名称格式化安全描述符*

File 对象的一个特殊之处在于，它们的访问掩码有两种命名约定，一种用于文件，一种用于目录。你可以通过使用 `Container` 参数请求 `Format-NtSecurityDescriptor` 打印目录版本的访问掩码，或者更一般地，通过将安全描述符对象的 `Container` 属性设置为 `True` 来实现。代码清单 5-12 显示了设置 `Container` 参数对输出的影响。




```
PS> Format-NtSecurityDescriptor $sd -ShowAll -Summary -Container
<Owner> : Everyone
<Group> : Everyone
<DACL>
NT AUTHORITY\ANONYMOUS LOGON: (Denied)(None)(GenericAll)
❶ GRAPHITE\user: (Allowed)(None)(ListDirectory|AddFile)
Everyone: (Allowed)(None)(ListDirectory)
--snip--
```


*代码清单 5-12：将安全描述符格式化为容器*

注意输出行如何从 `ReadData|WriteData` 变为 `ListDirectory|AddFile` ❶，当我们将其格式化为容器时。`File` 类型是 Windows 中唯一具有此行为的对象类型。这对安全性至关重要，因为如果你将目录的安全描述符格式化为文件，或反之，很容易误解文件访问权限。

如果你更喜欢图形界面，可以使用以下 `Show-NtSecurityDescriptor` 命令启动查看器：


```
PS> Show-NtSecurityDescriptor $sd
```


运行该命令应会打开 图 5-8 中所示的对话框。



![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure5-8.webp)

图 5-8：显示安全描述符的图形界面

该对话框汇总了安全描述符的重要数据。顶部是解析为名称的所有者和组 SID，以及安全描述符的完整性级别和强制策略。这些与我们创建安全描述符时指定的值一致。中间是根据所选选项卡显示的 DACL（左侧）或 SACL（右侧）中的 ACE 列表，顶部是 ACL 标志。列表中的每个条目包括 ACE 类型、SID、通用形式的访问掩码以及 ACE 标志。底部是解码后的访问权限。当你在 ACL 列表中选择一个 ACE 时，该列表会填充。

#### 转换相对安全描述符

我们可以使用 `ConvertFrom-NtSecurityDescriptor` 命令将安全描述符对象转换为相对格式的字节数组。然后，我们可以打印其内容以查看底层结构的真实情况，如 代码清单 5-13 所示。




```
PS> $ba = ConvertFrom-NtSecurityDescriptor $sd
PS> $ba | Out-HexDump -ShowAll
          00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 01 00 14 A4 98 00 00 00 A4 00 00 00 14 00 00 00  - ................
00000010: 44 00 00 00 02 00 30 00 02 00 00 00 02 80 14 00  - D.....0.........
00000020: 00 00 01 00 01 01 00 00 00 00 00 01 00 00 00 00  - ................
00000030: 11 00 14 00 01 00 00 00 01 01 00 00 00 00 00 10  - ................
00000040: 00 10 00 00 02 00 54 00 03 00 00 00 01 00 14 00  - ......T.........
00000050: 00 00 00 10 01 01 00 00 00 00 00 05 07 00 00 00  - ................
00000060: 00 00 24 00 03 00 00 00 01 05 00 00 00 00 00 05  - ..$.............
00000070: 15 00 00 00 F4 AC 30 8A BD 09 92 D1 73 DC ED 0C  - ......0.....s...
00000080: EA 03 00 00 00 00 14 00 01 00 00 00 01 01 00 00  - ................
00000090: 00 00 00 01 00 00 00 00 01 01 00 00 00 00 00 01  - ................
000000A0: 00 00 00 00 01 01 00 00 00 00 00 01 00 00 00 00  - ................
```


*代码清单 5-13：将绝对安全描述符转换为相对格式并显示其字节*

我们可以使用 `New-NtSecurityDescriptor` 和 `Byte` 参数将字节数组转换回安全描述符对象：


```
PS> New-NtSecurityDescriptor -Byte $ba
```


作为练习，我将留给你根据本章提供的描述，从十六进制输出中解析出安全描述符的各种结构。为了帮助你入门，图 5-9 标出了主要结构。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure5-9.webp)

图 5-9：相对安全描述符十六进制输出中主要结构的轮廓

你需要参考 ACL 和 SID 结构的布局，手动解码其余部分。

### 安全描述符定义语言

第 2 章介绍了 SID 的字符串表示。安全描述符定义语言（Security Descriptor Definition Language，SDDL）进一步提供安全描述符的文本表示方式，便于阅读、复制、传输及比较配置。SDDL 不是另一套访问控制机制；它表示的仍然是 SID、ACL、ACE 及部分安全描述符控制标志。文本转换不一定保留原始二进制结构的全部信息。下面介绍如何表示和阅读 SDDL。

#### 补充原理：逐字段阅读 SDDL

阅读安全描述符时，先确定各组成部分，再逐条解释 ACE。不能将整个 SDDL 当成一个权限名称，也不能只根据其中出现的 SID 判断实际权限。

以用于说明文件目录授权的虚构描述符为例：

`O:SYG:BAD:P(A;OICI;GR;;;AU)`

| 字段或片段 | 含义 |
| --- | --- |
| O:SY | 所有者为 Local System |
| G:BA | 主要组为内置 Administrators |
| D:P | 存在 DACL；P 表示 DACL 受到继承保护 |
| A | 允许 ACE |
| OICI | Object Inherit 与 Container Inherit 继承标志 |
| GR | Generic Read，需要按对象类型映射 |
| 两个空 GUID 字段 | 此例不限定对象特定 GUID |
| AU | Authenticated Users，ACE 的受托安全主体 |

![安全描述符及 SDDL 的结构对应](./image/diagrams/security-descriptor-sddl.svg)

*补充示意图：DACL 和 SACL 是安全描述符中两个独立的 ACL。普通 ACE 文本使用分号划分字段，部分 ACE 类型具有附加数据。*

这条 ACE 描述带继承标志的读取允许规则，而不是“所有认证用户可以访问整个系统”。规则的作用范围取决于描述符所分配的对象、对象类型、继承条件、实际有效令牌及其他规则。

普通 ACE 字符串的六个核心字段依次为类型、ACE 标志、访问权、ObjectType GUID、InheritedObjectType GUID、受托主体 SID。即使字段为空，仍要保留其位置。条件 ACE 等扩展形式还可以携带附加内容。SDDL 中 DACL 的 P、AR、AI 是安全描述符级控制信息；ACE 内部的 CI、OI、NP、IO、ID 是条目级标志，不应混为一谈。

底层结构中未指定 DACL、NULL DACL 和空 DACL 是不同状态。SDDL 中单独的 D: 表示空 DACL；省略 D: 不表示目标对象实际保存的 DACL 为空，也可能只是此次读取或转换未包含 DACL。不同版本和转换接口对 NULL ACL 的文本支持有所不同，分析时应结合底层存在标志与 ACL 状态。

参考：[Security Descriptor String Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format)、[ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings)、[Null DACLs and Empty DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls)。

您可以通过指定`ToSddl`参数给`Format-NtSecurityDescriptor`来将安全描述符转换为SDDL格式。这在代码清单 5-14中得到了演示，我们传递了上一节中构建的安全描述符。您也可以使用`New-NtSecurityDescriptor`并指定`ToSddl`参数从SDDL字符串创建安全描述符。




```
PS> $sddl = Format-NtSecurityDescriptor $sd -ToSddl -ShowAll
PS> $sddl
O:WDG:WDD:AI(D;;GA;;;AN)(A;;CCDC;;;S-1-5-21-2318445812-3516008893-216915059-
1002)(A;;CC;;;WD)S:P(AU;FA;SD;;;WD)(ML;;NW;;;LW)
```


*代码清单 5-14：将安全描述符转换为SDDL*

安全描述符的SDDL版本包含四个可选组件。您可以通过查找以下前缀来识别每个组件的开始：

O:  所有者SID

G:  组SID

D:  DACL

S:  SACL

在代码清单 5-15中，我们将代码清单 5-14的输出拆分为其组件，以便更容易阅读。




```
PS> $sddl -split "(?=O:)|(?=G:)|(?=D:)|(?=S:)|(?=\()"
O:WD
G:WD
D:AI
  (D;;GA;;;AN)
  (A;;CCDC;;;S-1-5-21-2318445812-3516008893-216915059-1002)
  (A;;CC;;;WD)
S:P
  (AU;FA;SD;;;WD)
  (ML;;NW;;;LW)
```


*代码清单 5-15：拆分SDDL组件*

前两行表示SDDL格式的所有者和组SID。您可能会注意到，这些看起来不像我们通常看到的SDDL SID，因为它们不以`S-1-`开头。这是因为这些字符串是Windows为众所周知的SID使用的两个字符别名，以减少SDDL字符串的大小。例如，所有者字符串是`WD`，我们可以使用`Get-NtSid`将其转换回完整的SID（代码清单 5-16）。




```
PS> Get-NtSid -Sddl "WD"
Name     Sid
----     ---
Everyone S-1-1-0
```


*代码清单 5-16：将别名转换为名称和SID*

如您所见，`WD`别名代表*Everyone*组。表5-6显示了一些众所周知的SID的别名。您可以在附录B中找到所有支持的SDDL别名的更全面列表。

| SID别名 | 名称                             | SDDL SID     |
| :------ | :------------------------------- | :----------- |
| AU      | NT AUTHORITY\Authenticated Users | S-1-5-11     |
| BA      | BUILTIN\Administrators           | S-1-5-32-544 |
| IU      | NT AUTHORITY\INTERACTIVE         | S-1-5-4      |
| SY      | NT AUTHORITY\SYSTEM              | S-1-5-18     |
| WD      | Everyone                         | S-1-1-0      |

如果SID没有别名，`Format-NtSecurityDescriptor`将以SDDL格式输出SID，如代码清单 5-15所示。即使没有别名的SID也可以由LSASS定义名称。例如，代码清单 5-15中的SID属于当前用户，如代码清单 5-17所示。


```
PS> Get-NtSid -Sddl "S-1-5-21-2318445812-3516008893-216915059-1002" -ToName
GRAPHITE\user
```


*代码清单 5-17：查找SID的名称*

接下来在代码清单 5-15中是对DACL的表示。在`D:`前缀之后，SDDL格式的ACL如下所示：


```
ACLFlags(ACE0)(ACE1)...(ACEn)
```


ACL标志是可选的；DACL设置为`AI`，SACL设置为`P`。这些值映射到安全描述符控制标志，可以是表5-7中的一个或多个字符串。

| ACL标志字符串 | DACL控制标志      | SACL控制标志      |
| :------------ | :----------------- | :----------------- |
| P             | DaclProtected      | SaclProtected      |
| AI            | DaclAutoInherited  | SaclAutoInherited  |
| AR            | DaclAutoInheritReq | SaclAutoInheritReq |

我将在第6章中描述这三个控制标志的用途。每个ACE都括在括号内，由多个以分号分隔的字符串组成，遵循以下通用格式：

```
(Type;Flags;Access;ObjectType;InheritedObjectType;SID[;ExtraData])
```

Type是一个短字符串，映射到一种ACE类型。表5-8显示了这些映射。请注意，SDDL格式不支持某些ACE类型，因此它们未包含在表中。

| ACE类型字符串 | ACE类型              |
| :------------ | :-------------------- |
| A             | 允许                 |
| D             | 拒绝                 |
| AU            | 审核                 |
| AL            | 警报                 |
| OA            | 允许对象             |
| OD            | 拒绝对象             |
| OU            | 审核对象             |
| OL            | 警报对象             |
| XA            | 允许回调             |
| XD            | 拒绝回调             |
| ZA            | 允许回调对象         |
| XU            | 审核回调             |
| ML            | 强制标签             |
| RA            | 资源属性             |
| SP            | 作用域策略ID         |
| TL            | 进程信任标签         |
| FL            | 访问过滤器           |

下一个组件是Flags，它表示ACE标志。代码清单 5-15中SACL的审核条目显示了标志字符串FA，它代表FailedAccess。表5-9显示了其他映射。

| ACE标志字符串 | ACE标志           |
| :------------ | :---------------- |
| OI            | 对象继承          |
| CI            | 容器继承          |
| NP            | 不传播继承        |
| IO            | 仅继承            |
| ID            | 已继承            |
| CR            | 关键              |
| SA            | 成功访问          |
| FA            | 失败访问          |
| TP            | 受信任保护        |

接下来是Access，它表示ACE中的访问掩码。这可以是十六进制（0x1234）、八进制（011064）或十进制（4660）格式的数字，也可以是短访问字符串的列表。如果未指定字符串，则使用空的访问掩码。表5-10显示了访问字符串。

| 访问字符串 | 访问名称       | 访问掩码   |
| :--------- | :------------- | :--------- |
| GR         | 通用读取       | 0x80000000 |
| GW         | 通用写入       | 0x40000000 |
| GX         | 通用执行       | 0x20000000 |
| GA         | 通用所有       | 0x10000000 |
| WO         | 写入所有者     | 0x00080000 |
| WD         | 写入DAC        | 0x00040000 |
| RC         | 读取控制       | 0x00020000 |
| SD         | 删除           | 0x00010000 |
| CR         | 控制访问       | 0x00000100 |
| LO         | 列出对象       | 0x00000080 |
| DT         | 删除树         | 0x00000040 |
| WP         | 写入属性       | 0x00000020 |
| RP         | 读取属性       | 0x00000010 |
| SW         | 自写           | 0x00000008 |
| LC         | 列出子项       | 0x00000004 |
| DC         | 删除子项       | 0x00000002 |
| CC         | 创建子项       | 0x00000001 |

请注意，可用的访问字符串并未覆盖整个访问掩码范围。这是因为SDDL被设计用于表示目录服务对象的掩码，而目录服务对象未定义超出有限范围的访问掩码值。这也是为什么权限名称略显令人困惑的原因；例如，删除子项并不一定映射到任意对象类型对删除子项的概念，您可以在代码清单 5-15中看到，文件类型的特定访问映射到目录服务对象访问，尽管它与Active Directory毫无关系。

为了更好地支持其他类型，SDDL格式为常见的文件和注册表键访问掩码提供了访问字符串，如表5-11所示。如果可用的访问字符串无法表示整个掩码，唯一的选择是将其表示为数字字符串，通常采用十六进制格式。

| 访问字符串 | 访问名称         | 访问掩码    |
| :---------- | :--------------- | :---------- |
| FA          | 文件完全访问     | 0x001F01FF  |
| FX          | 文件执行         | 0x001200A0  |
| FW          | 文件写入         | 0x00120116  |
| FR          | 文件读取         | 0x00120089  |
| KA          | 键完全访问       | 0x000F003F  |
| KR          | 键读取           | 0x00020019  |
| KX          | 键执行           | 0x00020019  |
| KW          | 键写入           | 0x00020006  |

对于与对象ACE一起使用的ObjectType和InheritedObjectType组件，SDDL使用字符串格式来表示GUID。这些GUID可以是任意值。例如，表5-12列出了Active Directory中使用的一些常见GUID。

| GUID                                 | 目录对象 |
| :----------------------------------- | :------- |
| 19195a5a-6da0-11d0-afd3-00c04fd930c9 | 域       |
| bf967a86-0de6-11d0-a285-00aa003049e2 | 计算机   |
| bf967aba-0de6-11d0-a285-00aa003049e2 | 用户     |
| bf967a9c-0de6-11d0-a285-00aa003049e2 | 组       |

以下是一个设置了ObjectType的AllowedObject ACE的示例ACE字符串：

```
(OA;;CC;2f097591-a34f-4975-990f-00f0906b07e0;;WD)
```

在 ACE 的 `InheritedObjectType` 字段之后是受托人 SID。对于具有预定义 SDDL 别名的 SID，可以使用相应的短名称；其他 SID 则可以使用完整的字符串表示。

ACE 的最后一个组成部分取决于 ACE 类型。对于条件回调 ACE，可以在该位置附加条件表达式；对于 Resource Attribute ACE，则可以定义资源安全属性。条件表达式可以引用本地属性、用户声明、设备声明或资源属性，并按照访问检查规则求值。结果除了 TRUE 和 FALSE，还可能是 UNKNOWN，例如所引用的属性不存在或类型无法正确比较。对于允许型条件 ACE，UNKNOWN 不产生授权；对于拒绝型条件 ACE，UNKNOWN 按保守规则处理，具体适用行为见 [MS-DTYP 的条件 ACE 规范](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/a7a7c600-5a5f-4391-b6fe-d073ce8e8a77)。代码清单 5-5 的 `WIN://TokenId == "XYZ"` 是简单的属性比较示例。SDDL 中可通过以下四种属性名称格式指定引用对象：

**本地属性（Local）**：例如 `WIN://TokenId`。

**设备声明（Device）**：例如 `@Device.ABC`。

**用户声明（User）**：例如 `@User.XYZ`。

**资源属性（Resource）**：例如 `@Resource.QRS`。

比较操作数支持多种数据类型。将 SDDL 转换为安全描述符时，解析器可以验证表达式语法和常量格式，但不一定知道运行时引用属性的实际类型。真正的类型匹配及表达式求值发生在相应的访问检查过程中。表 5-13 展示了不同类型的字面量示例。

| 类型                        | 示例                                                         |
| :-------------------------- | :----------------------------------------------------------- |
| 数字                        | 十进制：100, -100；八进制：0100；十六进制：0x100             |
| 字符串                      | "ThisIsAString"                                              |
| 完全限定二进制名称          | {"O=MICROSOFT CORPORATION, L=REDMOND, S=WASHINGTON",1004}    |
| SID                         | SID(BA), SID(S-1-0-0)                                        |
| 八位字节字符串              | #0011223344                                                  |

除了属性引用和常量，条件表达式还包含运算符。表 5-14 首先列出检查属性存在性、组成员关系以及逻辑非等一元运算符。

| 运算符                           | 描述                                                         |
| :------------------------------- | :----------------------------------------------------------- |
| Exists ATTR                      | 检查安全属性ATTR是否存在                                     |
| Not_Exists ATTR                  | Exists的反向操作                                             |
| Member_of {SIDLIST}              | 检查令牌组是否包含SIDLIST中的所有SID                         |
| Not_Member_of {SIDLIST}          | Member_of的反向操作                                          |
| Device_Member_of {SIDLIST}       | 检查令牌设备组是否包含SIDLIST中的所有SID                     |
| Not_Device_Member_of {SIDLIST}   | Device_Member_of的反向操作                                   |
| Member_of_Any {SIDLIST}          | 检查令牌组是否包含SIDLIST中的任意SID                         |
| Not_Member_of_Any {SIDLIST} | Member_of_Any 的反向操作 |
| Device_Member_of_Any {SIDLIST}   | 检查令牌设备组是否包含SIDLIST中的任意SID                     |
| Not_Device_Member_of_Any {SIDLIST} | Device_Member_of_Any的反向操作                               |
| !(EXPR)                          | 表达式的逻辑非运算                                           |

表 5-14 中，`ATTR` 表示待检查的属性，`SIDLIST` 表示由花括号括起的 SID 集合，`EXPR` 表示另一个条件表达式。表 5-15 则列出了属性值比较及逻辑组合使用的中缀运算符。

| 运算符                        | 描述                                                         |
| :---------------------------- | :----------------------------------------------------------- |
| ATTR Contains VALUE           | 检查安全属性是否包含该值                                     |
| ATTR Not_Contains VALUE       | Contains的反向操作                                           |
| ATTR Any_of {VALUELIST}       | 检查安全属性是否包含值列表中的任意值                         |
| ATTR Not_Any_of {VALUELIST}   | Any_of的反向操作                                             |
| ATTR == VALUE                 | 检查安全属性是否等于该值                                     |
| ATTR != VALUE                 | 检查安全属性是否不等于该值                                   |
| ATTR < VALUE                  | 检查安全属性是否小于该值                                     |
| ATTR <= VALUE                 | 检查安全属性是否小于或等于该值                               |
| ATTR > VALUE                  | 检查安全属性是否大于该值                                     |
| ATTR >= VALUE                 | 检查安全属性是否大于或等于该值                               |
| EXPR && EXPR                  | 两个表达式之间的逻辑与运算                                   |
| EXPR \|\| EXPR                | 两个表达式之间的逻辑或运算                                   |

表 5-15 中的 `VALUE` 可以是表 5-13 所示的值；接受集合参数的运算符使用花括号括起的值列表。条件表达式在 SDDL ACE 中需要置于括号内。下面的示例沿用代码清单 5-5 中的比较条件，以允许回调 ACE 的形式表示：


```
(ZA;;GA;;;WD;(WIN://TokenId == "XYZ"))
```


最后一个组件表示ResourceAttribute ACE的安全属性。其一般格式如下：


```
"AttrName",AttrType,AttrFlags,AttrValue(,AttrValue...)
```


AttrName值是安全属性的名称，AttrFlags是表示安全属性标志的十六进制数，AttrValue是一个或多个特定于AttrType的值，用逗号分隔。AttrType是一个短字符串，指示安全属性中包含的数据类型。表5-16显示了定义的字符串及示例。

| 属性类型 | 类型名称   | 示例值                                               |
| :------------- | :---------- | :-------------------------------------------------- |
| TI             | Int64       | 十进制：100, -100；八进制：0100；十六进制：0x100 |
| TU             | UInt64      | 十进制：100；八进制：0100；十六进制：0x100       |
| TS             | String      | "XYZ"                                               |
| TD             | SID         | BA, S-1-0-0                                         |
| TB             | Boolean     | 0, 1                                                |
| RX             | OctetString | #0011223344                                         |

例如，以下SDDL字符串表示一个名为Classification的ResourceAttribute ACE。它包含两个字符串值TopSecret和MostSecret，并设置了CaseSensitive和NonInheritable标志：


```
S:(RA;;;;;WD;("Classification",TS,0x3,"TopSecret","MostSecret"))
```


代码清单 5-15中最后一个需要定义的是SACL。其结构与DACL相同，但支持的ACE类型有所不同。如果尝试在特定ACL中使用不允许的类型，解析字符串将失败。在代码清单 5-15的SACL示例中，唯一的ACE是强制标签。强制标签ACE有其自己的访问字符串来表示强制策略，如表5-17所示。

| 访问字符串 | 访问名称   | 访问掩码 |
| :------------ | :------------ | :---------- |
| NX            | 禁止执行提升 | 0x00000004  |
| NR            | 禁止读取提升 | 0x00000002  |
| NW            | 禁止写入提升 | 0x00000001  |

SID表示强制标签的完整性级别；同样，定义了特殊的SID别名。表5-18中列出的内容之外的任何内容都需要表示为完整的SID。

| SID别名 | 名称                       | SDDL SID     |
| :-------- | :------------------------- | :----------- |
| LW        | 低完整性级别               | S-1-16-4096  |
| ME        | 中完整性级别               | S-1-16-8192  |
| MP        | 中高完整性级别             | S-1-16-8448  |
| HI        | 高完整性级别               | S-1-16-12288 |
| SI        | 系统完整性级别             | S-1-16-16384 |

SDDL格式并不能保留安全描述符中可存储的所有信息。例如，SDDL格式无法表示OwnerDefaulted或GroupDefaulted控制标志，因此这些信息会被丢弃。SDDL也不支持某些ACE类型，因此我在表5-8中省略了这些类型。

如前所述，如果在将安全描述符转换为SDDL时遇到不支持的ACE类型，转换过程将失败。为解决此问题，ConvertFrom-NtSecurityDescriptor PowerShell命令可以将相对格式的安全描述符转换为base64，如代码清单 5-18所示。使用base64可以保留完整的安全描述符，并便于复制。




```
PS> ConvertFrom-NtSecurityDescriptor $sd -AsBase64 -InsertLineBreaks
AQAUpJgAAACkAAAAFAAAAEQAAAACADAAAgAAAAKAFAAAAAEAAQEAAAAAAAEAAAAAEQAUAAEAAAAB
AQAAAAAAEAAQAAACAFQAAwAAAAEAFAAAAAAQAQEAAAAAAAUHAAAAAAAkAAMAAAABBQAAAAAABRUA
AAD0rDCKvQmS0XPc7QzqAwAAAAAUAAEAAAABAQAAAAAAAQAAAAABAQAAAAAAAQAAAAABAQAAAAAA
AQAAAAA=
```


*代码清单 5-18：将安全描述符转换为base64表示*

要检索安全描述符，可以向New-NtSecurityDescriptor传递Base64参数。

### 实际示例

让我们用一些实际示例来结束本章，这些示例会用到你在这里学到的命令。

#### 手动解析二进制SID

PowerShell模块附带了一些命令，可用于解析以各种形式结构化的SID。其中一种形式是原始字节数组。你可以使用 `ConvertFrom-NtSid` 命令将现有SID转换为字节数组：

```
PS> $ba = ConvertFrom-NtSid -Sid "S-1-1-0"
```

你也可以使用 `Get-NtSid` 命令的 `Byte` 参数将字节数组转换回SID，如下所示。模块将解析字节数组并返回SID：

```
PS> Get-NtSid -Byte $ba
```

尽管PowerShell可以为你执行这些转换，但你会发现理解数据在底层是如何结构化的很有价值。例如，你可能会识别出解析SID不正确的代码，这可能导致内存损坏；通过这一发现，你可能会找到安全漏洞。

学习解析二进制结构的最佳方法是编写一个解析器，正如我们在代码清单 5-19中所做的那样。

```
❶ PS> $sid = Get-NtSid -SecurityAuthority Nt -RelativeIdentifier 100, 200, 300
PS> $ba = ConvertFrom-NtSid -Sid $sid
PS> $ba | Out-HexDump -ShowAll
          00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-----------------------------------------------------------------------------
00000000: 01 03 00 00 00 00 00 05 64 00 00 00 C8 00 00 00  -........d.......
00000010: 2C 01 00 00                                      - ,...

PS> $stm = [System.IO.MemoryStream]::new($ba)
❷ PS> $reader = [System.IO.BinaryReader]::new($stm)

PS> $revision = $reader.ReadByte()
❸ PS> if ($revision -ne 1) {
    throw "Invalid SID revision"
}

❹ PS> $rid_count = $reader.ReadByte()
❺ PS> $auth = $reader.ReadBytes(6)
PS> if ($auth.Length -ne 6) {
    throw "Invalid security authority length"
}

PS> $rids = @()
❻ PS> while($rid_count -gt 0) {
    $rids += $reader.ReadUInt32()
    $rid_count--
}

❼ PS> $new_sid = Get-NtSid -SecurityAuthorityByte $auth -RelativeIdentifier $rids
PS> $new_sid -eq $sid
True
```

*代码清单 5-19：手动解析二进制SID*

为了演示目的，我们首先创建一个任意的SID并将其转换为字节数组❶。但通常情况下，你会通过其他方式接收要解析的SID，例如从进程的内存中。我们还将SID打印为十六进制。（如果你参考图5-1中显示的SID结构，你可能已经能够识别出它的各个组成部分。）

接下来，我们创建一个 `BinaryReader` 来以结构化形式解析字节数组❷。使用读取器，我们首先检查修订值是否设置为1❸；如果不是，则抛出错误。结构中的下一个是RID计数（一个字节）❹，然后是6字节的安全机构❺。`ReadBytes` 方法可能返回较短的读取结果，因此你需要检查是否读取了全部六个字节。

我们现在进入一个循环，从二进制结构中读取RID并将它们追加到数组中❻。接下来，使用安全机构和RID，我们可以运行 `Get-NtSid` 来构造一个新的SID对象❼，并验证新SID与我们开始时的一致。

此清单为你提供了一个如何使用PowerShell手动解析SID（实际上，任何二进制结构）的示例。如果你有冒险精神，你可以为二进制安全描述符格式实现自己的解析器，但这超出了本书的范围。使用 `New-NtSecurityDescriptor` 命令来为你执行解析会更简单。

#### 枚举SID

LSASS服务没有提供公开的方法来查询它所知道的每个SID到名称的映射。虽然微软官方文档提供了已知SID的列表，但这些列表并不总是最新的，并且不会包括特定于计算机或企业网络的SID。然而，我们可以尝试使用暴力枚举来枚举映射。代码清单 5-20定义了一个函数 `Get-AccountSids`，用于暴力枚举LSASS具有名称的SID列表。

```
PS> function Get-AccountSids {
    param(
        [parameter(Mandatory)]
      ❶ $BaseSid,
        [int]$MinRid = 0,
        [int]$MaxRid = 256
    )

    $i = $MinRid

    while($i -lt $MaxRid) {
        $sid = Get-NtSid -BaseSid $BaseSid -RelativeIdentifier $i
        $name = Get-NtSidName $sid
        ❷ if ($name.Source -eq "Account") {
            [PSCustomObject]@{
                Sid = $sid;
                Name = $name.QualifiedName;
                Use = $name.NameUse
            }
        }
        $i++
    }
}

❸ PS> $sid = Get-NtSid -SecurityAuthority Nt
PS> Get-AccountSids -BaseSid $sid
Sid          Name                   Use
----         ----                   ---
S-1-5-1      NT AUTHORITY\DIALUP    WellKnownGroup
S-1-5-2      NT AUTHORITY\NETWORK   WellKnownGroup
S-1-5-3      NT AUTHORITY\BATCH     WellKnownGroup
--snip--

❹ PS> $sid = Get-NtSid -BaseSid $sid -RelativeIdentifier 32
PS> Get-AccountSids -BaseSid $sid -MinRid 512 -MaxRid 1024
Sid          Name                   Use
----         ----                   ---
S-1-5-32-544 BUILTIN\Administrators Alias
S-1-5-32-545 BUILTIN\Users          Alias
S-1-5-32-546 BUILTIN\Guests         Alias
--snip--
```

*代码清单 5-20：暴力枚举已知SID*

该函数接受一个基础SID和要测试的RID值范围❶。然后，它创建列表中的每个SID并查询其名称。如果名称的来源是 `Account`，这表示名称是从LSASS检索的，我们输出SID的详细信息❷。

为了测试该函数，我们使用包含Nt机构但没有RID的基础SID调用它❸。我们获取从LSASS检索的名称和SID列表。请注意，输出中的SID不是你可能期望的域SID，而是 `WellKnownGroup` SID。就我们的目的而言，`WellKnownGroup`、`Group` 和 `Alias` 之间的区别并不重要；它们都是组。

接下来，我们尝试暴力枚举 *BUILTIN* 域SID❹。在这种情况下，我们根据对有效范围的已有知识更改了RID范围，但你可以随意尝试任何其他范围。请注意，你可以通过检查返回对象中的 `NameUse` 属性并在其值为 `Domain` 时调用 `Get-AccountSids` 来自动化搜索。我把这留作读者的练习。

### 本章小结

本章开篇深入探讨了安全描述符的结构。我们详细介绍了其二进制结构，如SID，并考察了ACL以及构成DACL和SACL的访问控制项(Access Control Entry, ACE)。随后，我们讨论了绝对安全描述符与相对安全描述符之间的差异，以及这两种格式存在的原因。

接下来，我们探索了如何使用 `New-NtSecurityDescriptor` 和 `Add-NtSecurityDescriptorAce` 命令来创建和修改安全描述符，使其包含我们所需的任意条目。我们还了解了如何通过 `Format-NtSecurityDescriptor` 命令以便捷的形式显示安全描述符。

最后，我们涵盖了用于表示安全描述符的 SDDL 格式。我们讨论了如何表示各种类型的安全描述符值（如 ACE），以及如何自行编写这些值。本章尚未涉及的一些任务包括如何从内核对象查询安全描述符以及如何分配新的安全描述符。我们将在下一章中讨论这些主题。

## 6. 读取与分配安全描述符

在上一章中，我们讨论了构成安全描述符的各种结构。你还学习了如何在PowerShell中操作安全描述符，以及如何使用SDDL格式表示它们。在本章中，我们将讨论如何从内核对象读取安全描述符，以及向这些对象分配安全描述符这一更为复杂的过程。

我们将重点讨论分配给内核对象的安全描述符。然而，如第 5 章“绝对与自相对安全描述符”中所述，也可以将安全描述符存储在持久性存储中，例如文件或注册表键值中。在这种情况下，安全描述符必须以相对格式存储，并在我们将其转换为可检查的格式之前，作为字节流读取。

### 读取安全描述符

要访问内核对象的安全描述符，可以调用 `NtQuerySecurityObject` 系统调用。该系统调用接受一个指向内核对象的句柄，以及一组描述您希望访问的安全描述符组件的标志。`SecurityInformation` 枚举代表了这些标志。

表 6-1 列出了最新版本 Windows 中可用的标志，以及这些信息在安全描述符中的位置和查询所需的句柄访问权限。

| 标志名称           | 描述                                                         | 位置    | 所需的句柄访问权限               |
| :----------------- | :----------------------------------------------------------- | :------ | :------------------------------- |
| Owner              | 查询所有者 SID。                                             | Owner   | ReadControl                      |
| Group              | 查询组 SID。                                                 | Group   | ReadControl                      |
| Dacl               | 查询 DACL。                                                  | DACL    | ReadControl                      |
| Sacl               | 查询 SACL（仅审计 ACE）。                                    | SACL    | AccessSystemSecurity             |
| Label              | 查询强制标签。                                               | SACL    | ReadControl                      |
| Attribute          | 查询系统资源属性。                                           | SACL    | ReadControl                      |
| Scope              | 查询作用域策略 ID。                                          | SACL    | ReadControl                      |
| ProcessTrustLabel  | 查询进程信任标签。                                           | SACL    | ReadControl                      |
| AccessFilter       | 查询访问过滤器。                                             | SACL    | ReadControl                      |
| Backup             | 查询除进程信任标签和访问过滤器之外的所有内容。               | 全部    | ReadControl 和 AccessSystemSecurity |

读取大部分此类信息仅需 `ReadControl` 访问权限，但 SACL 中的审计 ACE 除外，它们需要 `AccessSystemSecurity` 访问权限。（对于存储在 SACL 中的其他 ACE，`ReadControl` 访问权限已足够。）

获取 `AccessSystemSecurity` 访问权限的唯一方法是先启用 `SeSecurityPrivilege` 特权，然后在打开内核对象时显式请求该访问权限。代码清单 6-1 展示了这一行为。您必须以管理员身份运行这些命令。




```
PS> $dir = Get-NtDirectory "\BaseNamedObjects" -Access AccessSystemSecurity
Get-NtDirectory : (0xC0000061) - A required privilege is not held by
the client.
--snip--

PS> Enable-NtTokenPrivilege SeSecurityPrivilege
PS> $dir = Get-NtDirectory "\BaseNamedObjects" -Access AccessSystemSecurity
PS> $dir.GrantedAccess
AccessSystemSecurity
```


*代码清单 6-1：请求 AccessSystemSecurity 访问权限并启用 SeSecurityPrivilege*

我们首次尝试以 `AccessSystemSecurity` 访问权限打开 BNO 目录时失败，因为我们没有所需的 `SeSecurityPrivilege` 特权。接下来，我们启用该特权并再次尝试。这次我们成功打开了目录，打印其 `GrantedAccess` 参数确认我们已获得 `AccessSystemSecurity` 访问权限。

Windows 的设计者为何决定用 `SeSecurityPrivilege` 来保护审计信息的读取，这一点并不完全清楚。虽然我们应当将修改和删除审计信息视为特权操作，但读取这些信息没有明显的理由需要特权。不幸的是，我们只能接受这种设计。

您可以使用 `Get-NtSecurityDescriptor` PowerShell 命令查询对象的安全描述符，该命令调用 `NtQuerySecurityObject`。系统调用以相对格式返回安全描述符作为字节数组，PowerShell 命令将其解析为 `SecurityDescriptor` 对象并返回给调用者。该命令接受一个对象或您要查询的资源的路径，如代码清单 6-2所示，该清单显示了 BNO 目录的安全描述符。




```
PS> Use-NtObject($d = Get-NtDirectory "\BaseNamedObjects" -Access 
ReadControl) {
    Get-NtSecurityDescriptor -Object $d
}
Owner                  DACL ACE Count SACL ACE Count Integrity Level
-----                  -------------- -------------- ---------------
BUILTIN\Administrators 4              1              Low
```


*代码清单 6-2：查询 BNO 目录的安全描述符*

在此，我们以 `ReadControl` 访问权限打开 BNO 目录，然后使用 `Get-NtSecurityDescriptor` 从打开的 `Directory` 对象中查询安全描述符。

默认情况下，`Get-NtSecurityDescriptor` 命令查询的是所有者、组、DACL、强制标签和进程信任标签。如果你想查询其他任何字段（或省略返回的部分信息），需要通过 `SecurityInformation` 参数来指定，该参数接受 表6-1 中的值。例如，代码清单 6-3 使用路径而非对象，并且仅请求所有者字段。




```
PS> Get-NtSecurityDescriptor "\BaseNamedObjects" -SecurityInformation Owner
Owner                  DACL ACE Count SACL ACE Count Integrity Level
-----                  -------------- -------------- ---------------
BUILTIN\Administrators NONE           NONE           NONE
```


*代码清单 6-3：查询BNO目录的所有者*

在输出中，你可以看到只有“所有者”列包含有效信息；其他所有列现在都显示为 `NONE`，这表示没有值存在，因为我们没有请求这些信息。

### 分配安全描述符

读取安全描述符主要涉及取得适当的资源访问权限，并解析 `NtQuerySecurityObject` 返回的自相对安全描述符。为资源分配安全描述符则更复杂，因为最终结果受到创建过程、资源层级、调用者身份及继承配置等因素影响：

- 资源是否正在被创建？
- 创建者是否在创建时指定了安全描述符？
- 新资源是否存储在容器中，例如目录或注册表键？
- 新资源是能够包含其他对象的容器，还是普通的非容器对象？
- 父对象或当前安全描述符设置了哪些控制标志？
- 执行分配操作的主体具有什么身份与默认安全信息？
- 现有安全描述符包含哪些 ACE？
- 资源属于哪一种内核对象类型？

这些因素共同决定最终安全描述符的组成，也是 Windows 对象访问控制需要分别考虑创建、继承与后续修改的重要原因。

安全描述符可以在创建资源时由系统计算并分配，也可以在资源创建后通过已经打开的句柄进行修改。下面先讨论创建时的分配过程。

#### 在资源创建期间分配安全描述符

创建新资源时，内核需要为其建立安全描述符。不同资源的存储机制并不相同：对象管理器中的临时对象通常在内存中维护安全描述符，而文件系统资源的安全描述符需要持久保存，以便在系统重启后仍然生效。

虽然各类资源保存安全描述符的方式不同，创建安全描述符时仍需要遵循共同的访问控制及继承规则。内核提供 `SeAssignSecurityEx` 等接口，用于根据创建者、父对象、对象类型和继承设置计算新的安全描述符。以下七项是本书示例所关注的输入信息；实际内核函数签名还包含输出参数与其他参数。

**创建者安全描述符**    一个可选的安全描述符，作为新分配安全描述符的基础

**父级安全描述符**    新资源父对象的可选安全描述符

**对象类型**：可选 GUID，标识新对象的类型，用于对象特定的继承判断。

**容器**    一个布尔值，指示新资源是否为容器

**自动继承**：一组标志，控制 ACL 自动继承以及相关安全描述符分配行为。

**主体上下文**：包含创建主体的安全上下文，用于取得令牌中的默认所有者、主要组及默认 DACL 等信息。在本书的用户模式示例中，通过令牌参数提供相关身份信息。

**通用映射**：定义通用访问权与特定对象类型访问权之间的对应关系。

系统综合这些输入，构造并返回新对象的自相对安全描述符。理解各个输入之间的关系，有助于理解对象初次创建时的权限来自何处。

下面使用 Mutant 对象演示分配过程。这类对象是内核中的同步对象；实验结束、相关句柄和引用释放后，临时对象即可被清理，无需额外留下文件或注册表项。表 6-2 展示了本例中创建 Mutant 对象时使用的参数。

| 参数                     | 设置值                                                       |
| :----------------------- | :----------------------------------------------------------- |
| 创建者安全描述符         | 对象属性结构中 `SecurityDescriptor` 字段的值。               |
| 父级安全描述符           | 父目录的安全描述符；对于未命名的 Mutant，不设置。            |
| 对象类型                 | 不设置。                                                     |
| 容器                     | 设置为 False，因为 Mutant 不是容器。                         |
| 自动继承                | 如果父级安全描述符的控制标志包含 `DaclAutoInherited` 标志，且创建者 DACL 缺失或没有创建者安全描述符，则设置为 `AutoInheritDacl`；如果父级安全描述符的控制标志包含 `SaclAutoInherited` 标志，且创建者 SACL 缺失或没有创建者安全描述符，则设置为 `AutoInheritSacl`。 |
| 令牌                     | 如果调用者正在模拟，则设置为模拟令牌；否则，设置为调用者进程的主令牌。 |
| 通用映射                 | 设置为 Mutant 类型的通用映射。                               |

表 6-2 中没有设置对象类型 GUID，因为常规对象管理器资源的创建通常不依赖这种对象特定的继承方式。该参数主要适用于需要按照对象类型区分继承规则的场景，例如 Active Directory。相关机制将在本章后面的“对象特定的继承”一节讨论。

表 6-2 仅展示了两种自动继承标志。表 6-3 列出更多可用标志，后面的示例将介绍其中一部分的行为。

| 标志名称                  | 描述                                                         |
| :------------------------ | :----------------------------------------------------------- |
| DaclAutoInherit            | 自动继承DACL。                                               |
| SaclAutoInherit            | 自动继承SACL。                                               |
| DefaultDescriptorForObject | 为新安全描述符使用默认安全描述符。                           |
| AvoidPrivilegeCheck        | 设置强制标签或SACL时不检查特权。                             |
| AvoidOwnerCheck            | 避免检查所有者对当前令牌是否有效。                           |
| DefaultOwnerFromParent     | 从父安全描述符复制所有者SID。                                |
| DefaultGroupFromParent     | 从父安全描述符复制组SID。                                    |
| MaclNoWriteUp              | 使用NoWriteUp策略自动继承强制标签。                          |
| MaclNoReadUp               | 使用NoReadUp策略自动继承强制标签。                           |
| MaclNoExecuteUp            | 使用NoExecuteUp策略自动继承强制标签。                        |
| AvoidOwnerRestriction      | 忽略父安全描述符对新DACL施加的限制。                         |
| ForceUserMode              | 强制执行所有检查，如同从用户模式调用（仅适用于内核调用者）。 |

接下来分别考察创建者安全描述符和父安全描述符的不同组合，以观察这些输入如何影响分配结果。

##### 仅设置创建者安全描述符

在我们将考虑的第一种配置中，我们调用NtCreateMutant，并将对象属性的SecurityDescriptor字段设置为有效的安全描述符。如果新的Mutant对象未命名，它将在没有父目录的情况下创建，相应的父安全描述符也不会被设置。如果没有父安全描述符，自动继承标志也不会被设置。

让我们测试此行为，以查看创建新Mutant对象时生成的安全描述符。我们不直接创建对象，而是使用SeAssignSecurityEx的用户模式实现，*NTDLL*将其导出为RtlNewSecurityObjectEx。我们可以使用New-NtSecurityDescriptor PowerShell命令访问RtlNewSecurityObjectEx，如代码清单 6-4所示。




```
PS> $creator = New-NtSecurityDescriptor -Type Mutant
❶ PS> Add-NtSecurityDescriptorAce $creator -Name "Everyone" -Access GenericRead 
❷ PS> Format-NtSecurityDescriptor $creator 
Type: Mutant
Control: DaclPresent
<DACL>
 - Type  : Allowed
 - Name  : Everyone
 - SID   : S-1-1-0
 - Mask  : 0x80000000
 - Access: GenericRead
 - Flags : None

PS> $token = Get-NtToken -Effective -Pseudo
❸ PS> $sd = New-NtSecurityDescriptor -Token $token -Creator $creator 
-Type Mutant 
PS> Format-NtSecurityDescriptor $sd
Type: Mutant
Control: DaclPresent
❹ <Owner>
 - Name  : GRAPHITE\user
 - Sid   : S-1-5-21-2318445812-3516008893-216915059-1002

❺ <Group>
 - Name  : GRAPHITE\None
 - Sid   : S-1-5-21-2318445812-3516008893-216915059-513

<DACL>
- Type  : Allowed
- Name  : Everyone
- SID   : S-1-1-0
- Mask  : 0x00020001
❻ - Access: ModifyState|ReadControl
- Flags : None
```


*代码清单 6-4：从创建者安全描述符创建新安全描述符*

我们首先构建一个仅包含单个ACE的创建者安全描述符，授予*Everyone*组GenericRead访问权限❶。通过格式化安全描述符❷，我们可以确认格式化输出中仅存在DACL。接下来，使用创建者安全描述符，我们调用New-NtSecurityDescriptor命令❸，传递当前有效令牌，并将最终对象类型指定为Mutant。此对象类型决定了通用映射。最后，我们格式化新的安全描述符。

您可能会注意到，在创建过程中安全描述符发生了变化：它获得了Owner❹和Group❺值，并且指定的访问掩码从GenericRead更改为ModifyState|ReadControl❻。

让我们首先考虑这些新的所有者和组值来自何处。当我们未指定Owner或Group值时，创建过程会从提供的令牌的Owner和PrimaryGroup SID中复制这些值。我们可以通过使用Format-NtToken PowerShell命令检查Token对象的属性来确认这一点，如代码清单 6-5所示。




```
PS> Format-NtToken $token -Owner -PrimaryGroup
OWNER INFORMATION
----------------
Name          Sid
----          ---
GRAPHITE\user S-1-5-21-2318445812-3516008893-216915059-1002

PRIMARY GROUP INFORMATION
-------------------------
Name          Sid
----          ---
GRAPHITE\None S-1-5-21-2318445812-3516008893-216915059-513
```


*代码清单 6-5：显示当前有效令牌的Owner和PrimaryGroup SID*

如果你将代码清单 6-5中的输出与代码清单 6-4中的安全描述符值进行比较，你会发现所有者和组SID是匹配的。

在第4章中，你了解到无法在令牌上设置任意的所有者SID；该值必须是用户的SID或标记有Owner标志的SID。你可能会想：既然令牌的SID被用来设置安全描述符的默认所有者，我们能否利用这种行为在安全描述符中指定任意的所有者SID呢？让我们来检查一下。在代码清单 6-6中，我们首先将安全描述符设置为*SYSTEM*用户的SID，然后尝试再次创建安全描述符。




```
PS> Set-NtSecurityDescriptorOwner $creator -KnownSid LocalSystem
PS> New-NtSecurityDescriptor -Token $token -Creator $creator -Type Mutant
New-NtSecurityDescriptor : (0xC000005A) - Indicates a particular Security ID
may not be assigned as the owner of an object.
```


*代码清单 6-6：将* SYSTEM *用户设置为Mutant对象的安全描述符所有者*

这次，创建操作以异常失败，状态码为STATUS_INVALID_OWNER。这是因为API会检查所分配的所有者SID是否对提供的令牌有效。它不必是Token对象的所有者SID，但必须是用户的SID或设置了Owner标志的组SID。

只有当用于创建安全描述符的令牌启用了SeRestorePrivilege特权时，你才能设置任意的所有者SID。请注意，该令牌不一定属于SeAssignSecurityEx API的调用者。你还可以通过指定AvoidOwnerCheck自动继承标志来禁用所有者检查；然而，内核在创建新对象时绝不会指定此标志，因此它总是会强制执行所有者检查。

这并不是说普通用户就没有办法设置不同的所有者。然而，你发现的任何设置任意所有者的方法都是安全漏洞，微软很可能会修复它。此类漏洞的一个例子是CVE-2018-0748，它允许用户在创建文件时设置任意的所有者。用户必须通过本地文件系统共享来创建文件，从而导致所有者检查被绕过。

组SID的值没有限制，因为组不参与访问检查。然而，对SACL有相关限制。如果你在创建者安全描述符的SACL中指定了任何审计ACE，内核将要求SeSecurityPrivilege。

还记得我们创建安全描述符时，访问掩码发生了变化吗？这是因为安全描述符分配过程使用对象类型的通用映射信息，将访问掩码中的所有通用访问权限映射为类型特定的访问权限。在这种情况下，Mutant类型的GenericRead映射将访问掩码转换为ModifyState|ReadControl。此规则有一个例外：如果ACE设置了InheritOnly标志，则通用访问权限不会被映射。稍后当我们讨论继承时，你会理解这个例外存在的原因。

我们可以通过使用New-NtSecurityDescriptor创建一个未命名的Mutant对象来确认这种映射行为，如代码清单 6-7所示。




```
PS> $creator = New-NtSecurityDescriptor -Type Mutant
PS> Add-NtSecurityDescriptorAce $creator -Name "Everyone" -Access GenericRead
PS> Use-NtObject($m = New-NtMutant -SecurityDescriptor $creator) {
    Format-NtSecurityDescriptor $m
}
Type: Mutant
Control: DaclPresent
<Owner>
 - Name  : GRAPHITE\user
 - Sid   : S-1-5-21-2318445812-3516008893-216915059-1002

<Group>
 - Name  : GRAPHITE\None
 - Sid   : S-1-5-21-2318445812-3516008893-216915059-513

<DACL>
 - Type  : Allowed
 - Name  : Everyone
 - SID   : S-1-1-0
 - Mask  : 0x00020001
 - Access: ModifyState|ReadControl
 - Flags : None
```


*代码清单 6-7：通过创建Mutant对象验证安全描述符分配规则*

如你所见，输出的安全描述符与代码清单 6-4中创建的相同。

##### 设置既无创建者也无父级安全描述符

让我们探讨另一个简单的情况。在此场景中，创建者和父级安全描述符均未设置。这种情况对应于调用NtCreateMutant时不带名称或未指定SecurityDescriptor字段。测试脚本比之前的更简单，如代码清单 6-8所示。




```
PS> $token = Get-NtToken -Effective -Pseudo
❶ PS> $sd = New-NtSecurityDescriptor -Token $token -Type Mutant
PS> Format-NtSecurityDescriptor $sd -HideHeader
❷ <Owner>
 - Name  : GRAPHITE\user
 - Sid   : S-1-5-21-2318445812-3516008893-216915059-1002

<Group>
 - Name  : GRAPHITE\None
 - Sid   : S-1-5-21-2318445812-3516008893-216915059-513

❸ <DACL>
 - Type  : Allowed
 - Name  : GRAPHITE\user
 - SID   : S-1-5-21-2318445812-3516008893-216915059-1002
 - Mask  : 0x001F0001
 - Access: Full Access
 - Flags : None

 - Type  : Allowed
 - Name  : NT AUTHORITY\SYSTEM
 - SID   : S-1-5-18
 - Mask  : 0x001F0001
 - Access: Full Access
 - Flags : None

 - Type  : Allowed
 - Name  : NT AUTHORITY\LogonSessionId_0_137918
 - SID   : S-1-5-5-0-137918
 - Mask  : 0x00120001
 - Access: ModifyState|ReadControl|Synchronize
 - Flags : None
```


*代码清单 6-8：在无创建者或父级安全描述符的情况下创建新的安全描述符*

这次对New-NtSecurityDescriptor的调用只需要令牌和内核对象类型❶。最终安全描述符中的Owner和Group字段根据令牌的Owner和PrimaryGroup属性设置为默认值❷。

但DACL ❸ 是从哪里来的呢？我们既没有指定父安全描述符，也没有指定创建者安全描述符，所以它不可能来自这两者。相反，它基于Token对象的*默认DACL*——存储在令牌中的一个ACL，当没有指定其他DACL时，它作为回退方案。你可以通过将令牌传递给带有`DefaultDacl`参数的`Format-NtToken`来显示令牌的默认DACL，如代码清单 6-9所示。




```
PS> Format-NtToken $token -DefaultDacl
DEFAULT DACL
------------
GRAPHITE\user: (Allowed)(None)(GenericAll)
NT AUTHORITY\SYSTEM: (Allowed)(None)(GenericAll)
NT AUTHORITY\LogonSessionId_0_137918: (Allowed)(None)(GenericExecute|GenericRead)
```


*代码清单 6-9：显示令牌的默认DACL*

除了Mutant特有的访问权限外，代码清单 6-9中的DACL与代码清单 6-8中的DACL匹配。我们可以得出结论：如果在创建期间既不指定父安全描述符也不指定创建者安全描述符，我们将基于令牌的所有者、主组和默认DACL创建一个新的安全描述符。然而，为了确保这一点，让我们通过创建一个不带安全描述符的未命名Mutant来验证此行为（代码清单 6-10）。




```
PS> Use-NtObject($m = New-NtMutant) {
    Format-NtSecurityDescriptor $m
}
Type: Mutant
Control: None
<NO SECURITY INFORMATION>
```


*代码清单 6-10：创建未命名Mutant以验证默认安全描述符的创建行为*

等等——新的Mutant对象根本没有安全信息！这出乎我们的意料。

问题在于，当对象没有名称时，内核允许某些对象类型不设置安全信息。你可以通过查询其`SecurityRequired`属性来了解对象是否需要安全信息，如代码清单 6-11所示。




```
PS> Get-NtType "Mutant" | Select-Object SecurityRequired
SecurityRequired
----------------
           False
```


*代码清单 6-11：查询Mutant类型的SecurityRequired属性*

如你所见，Mutant类型不要求安全信息。因此，如果在创建未命名Mutant对象时既不指定创建者安全描述符也不指定父安全描述符，内核将不会生成默认安全描述符。

为什么内核要支持创建不带安全描述符的对象呢？嗯，如果应用程序之间不会共享该对象，安全描述符就没有任何用途；它只会占用额外的内核内存。只有当你创建了一个带名称的对象以便共享时，内核才会要求安全信息。

**复制未命名对象的句柄**

你可以复制未命名资源的句柄，并在不赋予该资源名称的情况下与其他进程共享。然而，这需要谨慎操作。虽然句柄复制允许你在对象没有安全描述符时从句柄中移除访问权限，但接收进程可以轻松地重新复制句柄以恢复被移除的访问权限。

在Windows 8之前，无法为`SecurityRequired`设置为False的未命名对象分配安全信息。这一情况已经改变，如果你在创建期间指定了安全描述符，它将分配给生成的对象。Windows 8还引入了一个新的、未记录的`NtDuplicateObject`标志来单独处理此问题。在复制句柄时指定`NoRightsUpgrade`标志，会告诉内核拒绝任何请求额外访问权限的进一步复制操作。

为了验证默认安全描述符的生成，现在让我们创建一个需要安全信息的对象，例如Directory对象（代码清单 6-12）。




```
PS> Get-NtType Directory | Select-Object SecurityRequired
SecurityRequired
----------------
            True

PS> Use-NtObject($dir = New-NtDirectory) {
    Format-NtSecurityDescriptor $dir -Summary
}
GRAPHITE\user: (Allowed)(None)(Full Access)
NT AUTHORITY\SYSTEM: (Allowed)(None)(Full Access)
NT AUTHORITY\LogonSessionId_0_137918: (Allowed)(None)(Query|Traverse|ReadControl)
```


*代码清单 6-12：创建未命名Directory以验证默认安全描述符*

代码清单 6-12显示默认安全描述符与我们的假设相符。

##### 仅设置父安全描述符

我们接下来要考虑的情况要复杂得多。假设我们调用`NtCreateMutant`并指定名称，但不指定`SecurityDescriptor`字段。由于命名Mutant必须在Directory对象内创建（正如我们刚才所见，Directory对象需要安全信息），父安全描述符将被设置。

然而，当我们指定父安全描述符时，我们还引入了另一个因素：*继承*，即新安全描述符复制父安全描述符的一部分的过程。继承规则决定了父安全描述符的哪些部分传递给新安全描述符，如果父安全描述符的各个部分可以被继承，我们称其为*可继承的*。

继承的目的是为资源树定义层次化的安全配置。如果没有继承，我们就必须为层次结构中的每个新对象显式分配安全描述符，这很快就会变得难以管理。同时，这也会使资源树无法管理，因为每个应用程序可能会选择不同的行为方式。

让我们测试在创建新的内核资源时适用的继承规则。我们将重点关注DACL，但这些概念同样适用于SACL。为了减少代码重复，代码清单 6-13定义了一些函数，用于运行带有父安全描述符的测试并实现各种选项。




```
PS> function New-ParentSD($AceFlags = 0, $Control = 0) {
    $owner = Get-NtSid -KnownSid BuiltinAdministrators
  ❶ $parent = New-NtSecurityDescriptor -Type Directory -Owner $owner -Group $owner
  ❷ Add-NtSecurityDescriptorAce $parent -Name "Everyone" -Access GenericAll
    Add-NtSecurityDescriptorAce $parent -Name "Users" -Access GenericAll -Flags $AceFlags
  ❸ Add-NtSecurityDescriptorControl $parent -Control $Control
  ❹ Edit-NtSecurityDescriptor $parent -MapGeneric
    return $parent
}

PS> function Test-NewSD($AceFlags = 0,
                        $Control = 0,
                        $Creator = $null,
                        [switch]$Container) {
  ❺ $parent = New-ParentSD -AceFlags $AceFlags -Control $Control
    Write-Output "-= Parent SD =-"
    Format-NtSecurityDescriptor $parent -Summary

    if ($Creator -ne $null) {
        Write-Output "`r`n-= Creator SD =-"
        Format-NtSecurityDescriptor $creator -Summary
    }

  ❻ $auto_inherit_flags = @()
    if (Test-NtSecurityDescriptor $parent -DaclAutoInherited) {
        $auto_inherit_flags += "DaclAutoInherit"
    }
    if (Test-NtSecurityDescriptor $parent -SaclAutoInherited) {
        $auto_inherit_flags += "SaclAutoInherit"
    }
    if ($auto_inherit_flags.Count -eq 0) {
        $auto_inherit_flags += "None"
    }

    $token = Get-NtToken -Effective -Pseudo
  ❼ $sd = New-NtSecurityDescriptor -Token $token -Parent $parent -Creator $creator -Type Mutant -Container:$Container -AutoInherit $auto_inherit_flags
    Write-Output "`r`n-= New SD =-"
  ❽ Format-NtSecurityDescriptor $sd -Summary
}
```


*代码清单 6-13：New-ParentSD和Test-NewSD的测试函数定义*

New-ParentSD函数创建一个新的安全描述符，其中Owner和Group字段设置为*Administrators*组❶。这将允许我们检查从该父描述符创建的任何新安全描述符中Owner或Group字段的继承情况。我们还按照对象管理器的预期将Type设置为Directory。接下来，我们添加两个允许的ACE，一个用于*Everyone*组，一个用于*Users*组❷，通过它们的SID进行区分。我们为两个ACE分配GenericAll访问权限，并为*Users* ACE添加一些额外的标志。

然后，该函数设置一些可选的安全描述符控制标志❸。通常，当我们为父对象分配安全描述符时，通用访问权限会被映射为类型特定的访问权限。在这里，我们使用带有MapGeneric参数的Edit-NtSecurityDescriptor来为我们执行此映射❹。

在Test-NewSD函数中，我们创建父安全描述符❺并计算任何自动继承标志❻。然后，我们创建一个新的安全描述符，根据需要设置Container属性以及我们计算出的自动继承标志❼。您可以为该函数指定一个创建者安全描述符，用于创建新的安全描述符。目前，我们将此值保留为$null，但将在下一节中回到这一点。最后，我们将父描述符、创建者描述符（如果指定）以及新的安全描述符打印到控制台，以验证输入和输出❽。

让我们从测试默认情况开始：运行不带任何额外参数的Test-NewSD命令。该命令将创建一个没有设置控制标志的父安全描述符，因此在调用SeAssignSecurityEx时不应存在自动继承标志（代码清单 6-14）。




```
PS> Test-NewSD
-= Parent SD =-
<DACL>
Everyone: (Allowed)(None)(Full Access)
BUILTIN\Users: (Allowed)(None)(Full Access)

-= New SD =-
<Owner> : GRAPHITE\user ❶
<Group> : GRAPHITE\None
<DACL>
GRAPHITE\user: (Allowed)(None)(Full Access) ❷
NT AUTHORITY\SYSTEM: (Allowed)(None)(Full Access)
NT AUTHORITY\LogonSessionId_0_137918: (Allowed)(None)(ModifyState|ReadControl|...)
```


*代码清单 6-14：使用父安全描述符且无创建者安全描述符创建新安全描述符*

在输出中，我们可以看到Owner和Group并未从父安全描述符中继承❶；相反，它们是本章前面观察到的默认值。这是合理的：调用者，而不是创建父对象的用户，应该拥有新资源。

然而，新的DACL看起来并不像我们预期的那样❷。它被设置为之前看到的默认DACL，并且与我们在父安全描述符中构建的DACL无关。我们没有从父DACL中获得任何ACE的原因是，我们没有将ACE指定为可继承的。为此，我们需要设置ObjectInherit和ContainerInherit ACE标志中的一个或两个。前者仅适用于非容器对象，如Mutant对象，而后者适用于容器对象，如Directory对象。这两种类型之间的区别很重要，因为它们影响继承的ACE如何传播到子对象。

Mutant对象是非容器对象，所以让我们在父安全描述符中为ACE添加ObjectInherit标志（代码清单 6-15）。




```
PS> Test-NewSD -AceFlags "ObjectInherit" ❶
-= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL>
Everyone: (Allowed)(None)(Full Access)
BUILTIN\Users: (Allowed)(ObjectInherit)(Full Access)

-= New SD =-
<Owner> : GRAPHITE\user ❷
<Group> : GRAPHITE\None
<DACL> ❸
BUILTIN\Users: (Allowed)(None)(ModifyState|Delete|ReadControl|WriteDac|WriteOwner)
```


*代码清单 6-15：向父安全描述符添加ObjectInherit ACE*

在此清单中，我们为测试函数指定了ObjectInherit ACE标志❶。注意，Owner和Group字段没有变化❷，但DACL不再是默认值❸。相反，它包含一个ACE，授予*Users*组ModifyState|Delete|ReadControl|WriteDac|WriteOwner访问权限。这就是我们设置为继承的ACE。

然而，您可能会注意到一个问题：父安全描述符中的ACE获得了完全访问权限，而新安全描述符中的ACE却没有。为什么访问掩码发生了变化？事实上，它并没有改变；继承过程只是将父安全描述符中ACE的原始Directory访问掩码（值0x000F000F）复制到了继承的ACE中。Mutant对象的有效访问位是0x001F0001。因此，继承过程使用了最接近的映射，即0x000F0001，如代码清单 6-16所示。




```
PS> Get-NtAccessMask (0x0001F0001 -band 0x0000F000F) -ToSpecificAccess Mutant
ModifyState, Delete, ReadControl, WriteDac, WriteOwner
```


*代码清单 6-16：检查继承的访问掩码*

这是一个相当严重的问题。例如，请注意Mutant类型缺少Synchronize访问权限，而调用者需要该权限才能等待锁。没有此权限，Mutant对象对应用程序将毫无用处。

我们可以通过在ACE中指定通用访问掩码来解决此访问掩码问题。当创建新的安全描述符时，这将映射到类型特定的访问掩码。但有一个复杂之处：我们从现有对象中获取了父安全描述符，因此在分配安全描述符时，通用访问已经被映射。我们在测试函数中通过Edit-NtSecurityDescriptor调用模拟了此行为。

要解决此问题，ACE可以设置InheritOnly标志。这样，任何通用访问在初始分配期间都将保持不变。InheritOnly标志将ACE标记为仅用于继承，从而防止通用访问对访问检查造成问题。在代码清单 6-17中，我们通过修改对测试函数的调用来检查此行为。




```
❶ PS> Test-NewSD -AceFlags "ObjectInherit, InheritOnly"
-= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL>
Everyone: (Allowed)(None)(Full Access)
❷ BUILTIN\Users: (Allowed)(ObjectInherit, InheritOnly)(GenericAll)

-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
❸ BUILTIN\Users: (Allowed)(None)(Full Access)
```


*代码清单 6-17：添加InheritOnly ACE*

在此清单中，我们将ACE标志更改为ObjectInherit和InheritOnly ❶。在父安全描述符的输出中，我们可以看到访问掩码不再从GenericAll映射 ❷。因此，继承的ACE现在获得完全访问权限，正如我们所要求的 ❸。

可以推测，ContainerInherit标志的工作方式与ObjectInherit相同，对吗？并非如此。我们在代码清单 6-18中测试其行为。




```
❶ PS> Test-NewSD -AceFlags "ContainerInherit, InheritOnly" -Container
-= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL>
Everyone: (Allowed)(None)(Full Access)
BUILTIN\Users: (Allowed)(ContainerInherit, InheritOnly)(GenericAll)

-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
❷ BUILTIN\Users: (Allowed)(None)(Full Access)
❸ BUILTIN\Users: (Allowed)(ContainerInherit, InheritOnly)(GenericAll)
```


*代码清单 6-18：使用ContainerInherit标志创建新的安全描述符*

在这里，我们向ACE添加ContainerInherit和InheritOnly标志，然后将Container参数传递给函数 ❶。与ObjectInherit的情况不同，我们现在在DACL中得到了两个ACE。第一个ACE ❷ 基于可继承的ACE授予新资源访问权限。第二个 ❸ 是可继承ACE的副本，具有GenericAll访问权限。

> 注意
>
> *您可能想知道，当我们使用Mutant类型时，如何为容器类型创建安全描述符。答案是API并不关心最终类型，因为它只使用通用映射；然而，在创建真正的Mutant对象时，内核永远不会指定Container标志。*

ACE的自动传播非常有用，因为它允许您构建容器层次结构，而无需手动授予它们访问权限。然而，有时您可能希望通过指定NoPropagateInherit ACE标志来禁用此自动传播，如代码清单 6-19所示。




```
PS> $ace_flags = "ContainerInherit, InheritOnly, NoPropagateInherit"
PS> Test-NewSD -AceFlags $ace_flags -Container
--snip--
-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
❶ BUILTIN\Users: (Allowed)(None)(Full Access)
```


*代码清单 6-19：使用NoPropagateInherit防止ACE的自动继承*

当我们指定此标志时，授予资源访问权限的ACE仍然存在，但可继承的ACE消失了 ❶。

让我们尝试另一种ACE标志配置，看看ObjectInherit ACE在被容器继承时会发生什么（代码清单 6-20）。




```
PS> Test-NewSD -AceFlags "ObjectInherit" -Container
--snip--
-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
❶ BUILTIN\Users: (Allowed)(ObjectInherit, InheritOnly)(ModifyState|...)
```


*代码清单 6-20：在容器上测试ObjectInherit标志*

您可能不会期望容器继承ACE，但事实上，它接收到的ACE会自动设置InheritOnly标志 ❶。这允许容器将ACE传递给非容器子对象。

表6-4总结了基于父ACE标志的容器和非容器对象的继承规则。在不发生继承的情况下，对象以粗体显示。

| 父ACE标志 | 非容器对象 | 容器对象 |
| :---------------------------------------------- | :------------------- | :---------------------------- |
| 无 | 不继承 | 不继承 |
| ObjectInherit | 无 | InheritOnlyObjectInherit |
| ContainerInherit | 不继承 | ContainerInherit |
| ObjectInheritNoPropagateInherit | 无 | 不继承 |
| ContainerInheritNoPropagateInherit | 不继承 | 无 |
| ContainerInheritObjectInherit | 无 | ContainerInheritObjectInherit |
| ContainerInheritObjectInheritNoPropagateInherit | 无 | 无 |

最后，考虑*自动继承标志*。如果你回到表6-3，可以看到如果DACL设置了`DaclAutoInherited`控制标志，内核会将`DaclAutoInherit`标志传递给`SeAssignSecurityEx`，因为没有创建者安全描述符。（SACL有对应的`SaclAutoInherit`标志，但这里我们专注于DACL。）`DaclAutoInherit`标志的作用是什么？在代码清单 6-21中，我们进行了一个测试来找出答案。

```
PS> $ace_flags = "ObjectInherit, InheritOnly"
❶ PS> Test-NewSD -AceFlags $ace_flags -Control "DaclAutoInherited"
-= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
❷ <DACL> (Auto Inherited)
Everyone: (Allowed)(None)(Full Access)
BUILTIN\Users: (Allowed)(ObjectInherit, InheritOnly)(GenericAll)

-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
❸ <DACL> (Auto Inherited)
❹ BUILTIN\Users: (Allowed)(Inherited)(Full Access)
```

*代码清单 6-21：在父安全描述符中设置DaclAutoInherited控制标志*

我们设置父安全描述符的控制标志以包含`DaclAutoInherited`标志❶，并通过查看格式化的DACL确认其已设置❷。我们可以看到新的安全描述符也包含该标志❸；此外，继承的ACE具有`Inherited`标志❹。

自动继承标志与我们之前讨论的继承标志有何不同？微软出于兼容性原因保留了两种继承类型（因为直到Windows 2000才引入`Inherited`标志）。从内核的角度来看，这两种继承类型除了决定新安全描述符是否设置`DaclAutoInherited`标志以及任何继承的ACE是否获得`Inherited`标志外，并没有太大区别。但从用户模式的角度来看，这种继承模型指示了DACL的哪些部分是从父安全描述符继承的。这是重要信息，各种Win32 API会使用它，我们将在本章末尾的“Win32 安全 API”一节中讨论。

##### 同时设置创建者和父安全描述符

在最后一种情况下，我们使用名称调用`NtCreateMutant`并指定`SecurityDescriptor`字段，同时设置创建者和父安全描述符参数。为了观察结果行为，让我们定义一些测试代码。代码清单 6-22编写了一个函数来生成创建者安全描述符。我们将重用之前编写的`Test-NewSD`函数来运行测试。

```
PS> function New-CreatorSD($AceFlags = 0, $Control = 0, [switch]$NoDacl) {
  ❶ $creator = New-NtSecurityDescriptor -Type Mutant
  ❷ if (!$NoDacl) {
      ❸ Add-NtSecurityDescriptorAce $creator -Name "Network" -Access GenericAll
        Add-NtSecurityDescriptorAce $creator -Name "Interactive"
-Access GenericAll -Flags $AceFlags
    }
    Add-NtSecurityDescriptorControl $creator -Control $Control
    Edit-NtSecurityDescriptor $creator -MapGeneric
    return $creator
}
```

*代码清单 6-22：New-CreatorSD测试函数*

此函数与代码清单 6-13中创建的`New-ParentSD`函数在以下方面不同：我们在创建安全描述符时使用`Mutant`类型❶，允许调用者不指定DACL❷，并且如果使用DACL则设置不同的SID❸。这些更改将使我们能够区分新安全描述符中来自父级和创建者的部分。

在一些简单情况下，父安全描述符没有可继承的DACL，API遵循与仅设置创建者安全描述符时相同的规则。换句话说，如果创建者指定了DACL，新安全描述符将使用它。否则，它将使用默认DACL。

如果父安全描述符包含可继承的DACL，新安全描述符将继承它，除非创建者安全描述符也有DACL。即使是空或NULL DACL也会覆盖来自父级的继承。在代码清单 6-23中，我们验证了这种行为。

```
❶ PS> $creator = New-CreatorSD -NoDacl
❷ PS> Test-NewSD -Creator $creator -AceFlags "ObjectInherit, InheritOnly"
-= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL>
Everyone: (Allowed)(None)(Full Access)
❸ BUILTIN\Users: (Allowed)(ObjectInherit, InheritOnly)(GenericAll)

-= Creator SD =-
❹ <NO SECURITY INFORMATION>

-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
❺ BUILTIN\Users: (Allowed)(None)(Full Access)
```

*代码清单 6-23：测试无创建者DACL时的父DACL继承*

我们首先构建一个没有DACL的创建者安全描述符❶，然后使用可继承的父安全描述符运行测试❷。在输出中，我们确认了*Users*组的可继承ACE❸，并且创建者没有设置DACL❹。当我们创建新安全描述符时，它接收了可继承的ACE❺。

让我们也检查一下，当我们设置创建者DACL时会发生什么（代码清单 6-24）。

```
❶ PS> $creator = New-CreatorSD
❷ PS> Test-NewSD -Creator $creator -AceFlags "ObjectInherit, InheritOnly"
-= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL>
Everyone: (Allowed)(None)(Full Access)
BUILTIN\Users: (Allowed)(ObjectInherit, InheritOnly)(GenericAll)

-= Creator SD =-
<DACL>
NT AUTHORITY\NETWORK: (Allowed)(None)(Full Access)
NT AUTHORITY\INTERACTIVE: (Allowed)(None)(Full Access)

-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
❸ NT AUTHORITY\NETWORK: (Allowed)(None)(Full Access)
NT AUTHORITY\INTERACTIVE: (Allowed)(None)(Full Access)
```

*代码清单 6-24：测试创建者DACL覆盖父DACL继承的情况*

在这里，我们构建了一个带有DACL的创建者安全描述符❶，并保持与代码清单 6-23中相同的可继承父安全描述符❷。在输出中，我们看到创建者DACL中的ACE已被复制到新的安全描述符中❸。

前两个测试没有指定任何自动继承标志。如果我们在父安全描述符上指定了`DaclAutoInherited`控制标志，但不包含创建者DACL，那么继承过程与代码清单 6-24中的方式相同，只是它会设置继承的ACE标志。

然而，如果我们同时指定了创建者DACL和控制标志，就会发生一些有趣的事情（代码清单 6-25）。

```
❶ PS> $creator = New-CreatorSD -AceFlags "Inherited"
❷ PS> Test-NewSD -Creator $creator -AceFlags "ObjectInherit, InheritOnly"
-Control "DaclAutoInherited"
-= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL> (Auto Inherited)
Everyone: (Allowed)(None)(Full Access)
BUILTIN\Users: (Allowed)(ObjectInherit, InheritOnly)(GenericAll)

-= Creator SD =-
<DACL>
NT AUTHORITY\NETWORK: (Allowed)(None)(Full Access)
NT AUTHORITY\INTERACTIVE: (Allowed)(Inherited)(Full Access)

-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL> (Auto Inherited)
❸ NT AUTHORITY\NETWORK: (Allowed)(None)(Full Access)
❹ BUILTIN\Users: (Allowed)(Inherited)(Full Access)
```

*代码清单 6-25：测试同时设置创建者DACL和`DaclAutoInherited`控制标志时的父DACL继承情况*

在此清单中，我们构建了一个创建者安全描述符，并将`INTERACTIVE` SID ACE设置为包含`Inherited`标志❶。接下来，我们在父安全描述符上使用`DaclAutoInherited`控制标志运行测试❷。在输出中，请注意有两个ACE。第一个ACE是从创建者复制过来的❸，而第二个是从父级继承的ACE❹。图6-1展示了这种自动继承行为。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure6-1.webp)

图6-1：当父和创建者安全描述符都设置时的自动继承行为

当设置了`DaclAutoInherit`时，新安全描述符的DACL会将创建者安全描述符中的非继承ACE与父级中的可继承ACE合并。这种自动继承行为允许你基于父级重建子级的安全描述符，而不会丢失用户显式添加到DACL中的任何ACE。此外，自动设置`Inherited` ACE标志使我们能够区分这些显式ACE和继承的ACE。

请注意，内核中的正常操作不会设置`DaclAutoInherit`标志，只有在父安全描述符设置了`DaclAutoInherited`控制标志且DACL不存在时，该标志才会启用。在我们的测试中，我们指定了DACL，因此自动继承标志未被设置。Win32 API会使用这种行为，我们将在本章后面讨论。

如果你想抑制显式ACE与父级可继承ACE的合并，可以设置`DaclProtected`和/或`SaclProtected`安全描述符控制标志。如果设置了受保护的控制标志，继承规则会保持相应的ACL不变，除了为ACL设置`AutoInherited`控制标志并清除任何继承的ACE标志。在代码清单 6-26中，我们测试了DACL的这种行为。

```
❶ PS> $creator = New-CreatorSD -AceFlags "Inherited" -Control "DaclProtected"
❷ PS> Test-NewSD -Creator $creator -AceFlags "ObjectInherit, InheritOnly"
-Control "DaclAutoInherited"
-= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL> (Auto Inherited)
Everyone: (Allowed)(None)(Full Access)
BUILTIN\Users: (Allowed)(ObjectInherit, InheritOnly)(GenericAll)

-= Creator SD =-
<DACL> (Protected)
NT AUTHORITY\NETWORK: (Allowed)(None)(Full Access)
NT AUTHORITY\INTERACTIVE: (Allowed)(Inherited)(Full Access)

-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL> (Protected, Auto Inherited)
NT AUTHORITY\NETWORK: (Allowed)(None)(Full Access)
❸ NT AUTHORITY\INTERACTIVE: (Allowed)(None)(Full Access)
```

*代码清单 6-26：测试`DaclProtected`控制标志*

我们首先生成一个带有`DaclProtected`标志的创建者安全描述符，并将其中一个ACE的标志设置为`Inherited`❶。然后，我们使用自动继承的父级创建一个新的安全描述符❷。如果没有`DaclProtected`标志，新安全描述符的DACL将是创建者DACL和父级可继承ACE的合并版本。相反，我们只看到创建者DACL的ACE。此外，第二个ACE上的`Inherited`标志已被清除❸。

如果我们不知道父安全描述符是否会有可继承的ACE，并且不希望最终得到默认的DACL，该怎么办？这对于永久对象（如文件或键）可能很重要，因为默认DACL包含临时登录SID，该SID不应真正持久化到磁盘。毕竟，重用登录SID可能会最终授予不相关用户访问权限。

在这种情况下，我们不能在创建者安全描述符中设置DACL；根据继承规则，这会覆盖任何继承的ACE。相反，我们可以使用`DaclDefaulted`安全描述符控制标志来处理这种情况，该标志表示提供的DACL是默认的。代码清单 6-27演示了其用法。

```
PS> $creator = New-CreatorSD -Control "DaclDefaulted"
PS> Test-NewSD -Creator $creator -AceFlags "ObjectInherit, InheritOnly"
= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL>
Everyone: (Allowed)(None)(Full Access)
BUILTIN\Users: (Allowed)(ObjectInherit, InheritOnly)(GenericAll)

-= Creator SD =-
<DACL> (Defaulted)
NT AUTHORITY\NETWORK: (Allowed)(None)(Full Access)
NT AUTHORITY\INTERACTIVE: (Allowed)(None)(Full Access)

-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
BUILTIN\Users: (Allowed)(None)(Full Access)

PS> Test-NewSD -Creator $creator
-= Parent SD =-
<Owner> : BUILTIN\Administrators
<Group> : BUILTIN\Administrators
<DACL>
Everyone: (Allowed)(None)(Full Access)
BUILTIN\Users: (Allowed)(None)(Full Access)

-= Creator SD =-
<DACL> (Defaulted)
NT AUTHORITY\NETWORK: (Allowed)(None)(Full Access)
NT AUTHORITY\INTERACTIVE: (Allowed)(None)(Full Access)

-= New SD =-
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
NT AUTHORITY\NETWORK: (Allowed)(None)(Full Access)
NT AUTHORITY\INTERACTIVE: (Allowed)(None)(Full Access)
```

*代码清单 6-27：测试`DaclDefaulted`标志*

如果父对象不包含任何可继承的DACL ACE，新的安全描述符将使用创建者的DACL，而不是默认DACL。如果父对象确实包含可继承的ACE，继承过程将按照先前概述的规则覆盖DACL。

要为SACL实现类似的行为，可以使用`SaclDefaulted`控制标志。然而，令牌不包含默认SACL，因此此标志的重要性相对较低。

##### 替换CREATOR OWNER和CREATOR GROUP SID

我们已经看到，在继承过程中，继承的ACE保留与原始ACE相同的SID。在某些场景下，这并不理想。例如，您可能有一个共享目录，允许任何用户创建子目录。您应该在此共享目录上设置什么样的安全描述符，以便只有子目录的创建者才能访问它？

一种解决方案是移除所有可继承的ACE。结果，新目录将使用默认DACL。这几乎肯定能保护目录，防止其他用户访问。然而，如前所述，默认DACL是为临时资源（如对象管理器中的资源）设计的；持久性安全描述符不应使用它。

为了支持共享目录等功能，继承实现支持四个特殊的创建者SID。当安全描述符继承包含这些SID之一的ACE时，继承实现将用创建者令牌中的特定SID替换创建者SID：

***CREATOR OWNER\*** (S-1-3-0)  替换为令牌的所有者

***CREATOR GROUP\*** (S-1-3-1)  替换为令牌的主组

***CREATOR OWNER SERVER\*** (S-1-3-2)  替换为服务器的所有者

***CREATOR GROUP SERVER\*** (S-1-3-3)  替换为服务器的主组

我们仅在创建服务器安全描述符时使用服务器SID，这将在本章末尾的“服务器安全描述符与复合 ACE”一节中讨论。从创建者SID到特定SID的转换是单向过程：一旦SID被替换，您无法将其与显式设置的SID区分开来。但是，如果容器继承了ACE，它将在InheritOnly ACE中保留创建者SID。代码清单 6-28提供了一个示例。




```
PS> $parent = New-NtSecurityDescriptor -Type Directory
PS> Add-NtSecurityDescriptorAce $parent -KnownSid CreatorOwner
-Flags ContainerInherit, InheritOnly -Access GenericWrite
PS> Add-NtSecurityDescriptorAce $parent -KnownSid CreatorGroup
-Flags ContainerInherit, InheritOnly -Access GenericRead
PS> Format-NtSecurityDescriptor $parent -Summary -SecurityInformation Dacl
<DACL>
❶ CREATOR OWNER: (Allowed)(ContainerInherit, InheritOnly)(GenericWrite)
CREATOR GROUP: (Allowed)(ContainerInherit, InheritOnly)(GenericRead)

PS> $token = Get-NtToken -Effective -Pseudo
❷ PS> $sd = New-NtSecurityDescriptor -Token $token -Parent $parent
-Type Directory -Container
PS> Format-NtSecurityDescriptor $sd -Summary -SecurityInformation Dacl
<DACL>
❸ GRAPHITE\user: (Allowed)(None)(CreateObject|CreateSubDirectory|ReadControl)
CREATOR OWNER: (Allowed)(ContainerInherit, InheritOnly)(GenericWrite)
❹ GRAPHITE\None: (Allowed)(None)(Query|Traverse|ReadControl)
CREATOR GROUP: (Allowed)(ContainerInherit, InheritOnly)(GenericRead)
```


*代码清单 6-28：测试继承期间的创建者SID*

我们首先在父安全描述符中添加两个带有*CREATOR OWNER*和*CREATOR GROUP* SID的ACE，赋予这些ACE不同的访问级别以便区分❶。然后，我们基于父安全描述符创建一个新的安全描述符，指定将其用于容器❷。在格式化输出中，我们看到用户的SID已替换了*CREATOR OWNER* SID。此SID基于令牌中的所有者SID❸。我们还可以看到*CREATOR GROUP* SID已被替换为令牌中的组SID❹。

由于我们为容器创建了安全描述符，我们还看到有两个InheritOnly ACE，其创建者SID未被更改。此行为允许创建者SID传播到任何未来的子对象。

##### 分配强制标签

强制标签ACE包含资源的完整性级别。但是，当我们使用完整性级别大于或等于Medium的令牌创建新的安全描述符时，新的安全描述符默认不会接收强制标签。此行为解释了为什么到目前为止我们在测试中没有看到任何强制标签ACE。

另一方面，如果令牌的完整性级别低于Medium，则此标签会自动分配给新的安全描述符，如代码清单 6-29所示。




```
PS> $token = Get-NtToken -Duplicate -IntegrityLevel Low
PS> $sd = New-NtSecurityDescriptor -Token $token -Type Mutant
PS> Format-NtSecurityDescriptor $sd -SecurityInformation Label -Summary
<Mandatory Label>
Mandatory Label\Low Mandatory Level: (MandatoryLabel)(None)(NoWriteUp)
PS> $token.Close()
```


*代码清单 6-29：分配创建者令牌的强制标签*

在此列表中，我们复制当前令牌并为其分配Low完整性级别。当我们基于该令牌创建新的安全描述符时，我们看到它带有相同完整性级别的强制标签。

应用程序可以在通过创建者安全描述符创建新资源时显式设置强制标签ACE。但是，强制标签ACE中的完整性级别必须小于或等于令牌的完整性级别；否则，创建将失败，如代码清单 6-30所示。




```
PS> $creator = New-NtSecurityDescriptor -Type Mutant
PS> Set-NtSecurityDescriptorIntegrityLevel $creator System
PS> $token = Get-NtToken -Duplicate -IntegrityLevel Medium
PS> New-NtSecurityDescriptor -Token $token -Creator $creator -Type Mutant
❶ New-NtSecurityDescriptor : (0xC0000061) - A required privilege is not held
by the client.

❷ PS> $sd = New-NtSecurityDescriptor -Token $token -Creator $creator 
-Type Mutant -AutoInherit AvoidPrivilegeCheck
PS> Format-NtSecurityDescriptor $sd -SecurityInformation Label -Summary
<Mandatory Label>
❸ Mandatory Label\System Mandatory Level: (MandatoryLabel)(None)(NoWriteUp)

PS> $token.Close()
```


*代码清单 6-30：基于创建者安全描述符分配强制标签*

首先，我们创建一个新的创建者安全描述符，并为其添加一个带有系统完整性级别的强制标签。然后，我们获取调用者的令牌，并将其完整性级别设置为中等。由于系统完整性级别高于中等，如果我们尝试使用创建者安全描述符来创建新的安全描述符，操作将失败并返回 `STATUS_PRIVILEGE_NOT_HELD` 错误❶。

要设置更高的完整性级别，必须在创建者令牌上启用 `SeRelabelPrivilege` 特权，或者指定 `AvoidPrivilegeCheck` 自动继承标志。在本示例中，我们在创建新的安全描述符时设置了自动继承标志❷。添加此标志后，创建成功，我们可以在格式化输出中看到强制标签❸。

我们可以通过设置强制标签 ACE 的 `ObjectInherit` 或 `ContainerInherit` 标志，使其可继承。还可以指定其 `InheritOnly` 标志，这会阻止完整性级别参与访问检查，仅保留用于继承。

但请注意，完整性级别限制同样适用于继承的强制标签 ACE。继承的 ACE 必须具有小于或等于令牌的完整性级别；否则，安全描述符的分配将失败。同样，我们可以通过 `SeRelabelPrivilege` 特权或 `AvoidPrivilegeCheck` 自动继承标志来绕过此限制。代码清单 6-31 展示了一个安全描述符通过继承获取强制标签 ACE 的示例。

```
PS> $parent = New-NtSecurityDescriptor -Type Mutant
❶ PS> Set-NtSecurityDescriptorIntegrityLevel $parent Low -Flags ObjectInherit
PS> $token = Get-NtToken -Effective -Pseudo
PS> $sd = New-NtSecurityDescriptor -Token $token -Parent $parent -Type Mutant
PS> Format-NtSecurityDescriptor $sd -SecurityInformation Label -Summary
<Mandatory Label>
❷ Mandatory Label\Low Mandatory Level: (MandatoryLabel)(Inherited)(NoWriteUp)
```

*代码清单 6-31：通过继承从父安全描述符分配强制标签*

首先，我们创建一个父安全描述符，并为其分配一个带有低完整性级别和 `ObjectInherit` 标志的强制标签 ACE❶。然后，我们使用父描述符创建一个新的安全描述符。新描述符继承了强制标签，如 `Inherited` 标志所示❷。

某些内核对象类型可能会自动接收强制标签，即使调用者的令牌具有中等或更高的完整性级别。通过指定某些自动继承标志，您可以在为资源创建新的安全描述符时，始终分配调用者的完整性级别。这些标志包括 `MaclNoWriteUp`、`MaclNoReadUp` 和 `MaclNoExecuteUp`，它们分别自动继承令牌的完整性级别，并将强制策略设置为 `NoWriteUp`、`NoReadUp` 和 `NoExecuteUp`。通过组合这些标志，您可以获得所需的强制策略。

在最新版本的 Windows 中，只有四种类型注册使用这些自动继承标志，如表 6-5 所示。

| 类型名称 | 自动继承标志 |
| :-------- | :-------------------------- |
| 进程 | MaclNoWriteUp, MaclNoReadUp |
| 线程 | MaclNoWriteUp, MaclNoReadUp |
| 作业 | MaclNoWriteUp |
| 令牌 | MaclNoWriteUp |

我们可以通过在创建安全描述符时指定这些自动继承标志来测试其行为。在代码清单 6-32中，我们指定了 `MaclNoReadUp` 和 `MaclNoWriteUp` 自动继承标志。

```
PS> $token = Get-NtToken -Effective -Pseudo
PS> $sd = New-NtSecurityDescriptor -Token $token -Type Mutant
-AutoInherit MaclNoReadUp, MaclNoWriteUp
PS> Format-NtSecurityDescriptor $sd -SecurityInformation Label -Summary
<Mandatory Label>
Mandatory Label\Medium Mandatory Level: (MandatoryLabel)(None)(NoWriteUp|
NoReadUp)
```

*代码清单 6-32：通过指定自动继承标志分配强制标签*

在输出中，我们可以看到带有中等完整性级别的强制标签 ACE，尽管我在本节开头提到，中等级别通常不会被分配。我们还可以看到，强制策略已设置为 `NoWriteUp|NoReadUp`，这与我们指定的自动继承标志相匹配。

##### 对象特定的继承

父对象的 ACL 中如果包含对象 ACE（例如 `AllowedObject`），继承时还需要考虑其 GUID 字段。`ObjectType` 用于描述访问权所针对的对象、属性或其他类型，`InheritedObjectType` 则用于限制继承该 ACE 的对象类型。这两个字段的用途不同。

`SeAssignSecurityEx` 可以依据 ACE 中的 `InheritedObjectType` 与正在创建的对象类型 GUID 判断对象特定的继承条件是否满足。在指定类型限制的情况下，只有匹配相应对象类型并满足其他继承条件的 ACE 才会按相应规则处理。表 6-6 列出了本书所讨论的参数组合和继承结果。

| 指定了 ObjectType 参数？ | ACE 中的 InheritedObjectType？ | 是否继承 |
| :------------------------------ | :------------------------------- | :-------- |
| 否                              | 否                               | 是       |
| 否                              | 是                               | 否       |
| 是                              | 否                               | 是       |
| 是                              | 是（且值匹配）                   | 是       |
| 是                              | 是（且值不匹配）                 | 否       |

表 6-6 中加粗的项目表示不发生继承的情形。对象类型 GUID 的匹配并不会替代普通的 ACE 继承标志检查：ACE 仍必须具备适用的 `ObjectInherit` 或 `ContainerInherit` 等标志。

代码清单 6-33 通过构造包含多个对象 ACE 的父安全描述符，演示对象类型 GUID 对继承结果的影响。

```
PS> $owner = Get-NtSid -KnownSid BuiltinAdministrators
PS> $parent = New-NtSecurityDescriptor -Type Directory -Owner $owner -Group $owner
❶ PS> $type_1 = New-Guid
PS> $type_2 = New-Guid
❷ PS> Add-NtSecurityDescriptorAce $parent -Name "SYSTEM" -Access GenericAll
-Flags ObjectInherit -Type AllowedObject -ObjectType $type_1
❸ PS> Add-NtSecurityDescriptorAce $parent -Name "Everyone" -Access GenericAll
-Flags ObjectInherit -Type AllowedObject -InheritedObjectType $type_1
❹ PS> Add-NtSecurityDescriptorAce $parent -Name "Users" -Access GenericAll
-Flags ObjectInherit -InheritedObjectType $type_2 -Type AllowedObject
PS> Format-NtSecurityDescriptor $parent -Summary -SecurityInformation Dacl
<DACL>
NT AUTHORITY\SYSTEM: (AllowedObject)(ObjectInherit)(GenericAll) (OBJ:f5ee1953...)
Everyone: (AllowedObject)(ObjectInherit)(GenericAll)(IOBJ:f5ee1953...)
BUILTIN\Users: (AllowedObject)(ObjectInherit)(GenericAll)(IOBJ:0b9ed996...)

PS> $token = Get-NtToken -Effective -Pseudo
❺ PS> $sd = New-NtSecurityDescriptor -Token $token -Parent $parent
-Type Directory -ObjectType $type_2
PS> Format-NtSecurityDescriptor $sd -Summary -SecurityInformation Dacl
<DACL>
❻ NT AUTHORITY\SYSTEM: (AllowedObject)(None)(Full Access)(OBJ:f5ee1953...)
❼ BUILTIN\Users: (Allowed)(None)(Full Access)
```

*代码清单 6-33：验证 InheritedObjectType GUID 的行为*

首先生成两个 GUID，作为示例中的对象类型标识❶。随后在父安全描述符中加入三个允许对象 ACE。第一个 ACE 设置 `ObjectType` 为第一个 GUID❷，用来说明用于访问权限定的 `ObjectType` 不等同于继承类型限制。第二个 ACE 的 `InheritedObjectType` 为第一个 GUID❸，第三个 ACE 则使用第二个 GUID❹。

创建新安全描述符时，将第二个 GUID 作为新对象的类型传入❺。结果包含未设置 `InheritedObjectType` 限制的 ACE❻，以及继承类型与新对象匹配的 ACE❼。本例输出还显示，后者不再需要保留用于后续继承的 `InheritedObjectType` 字段。

单一对象类型 GUID 无法涵盖所有需要进行多类型匹配的场景，因此 Windows 还提供接收 GUID 列表的接口，例如内核中的 `SeAssignSecurityEx2` 与用户模式的 `RtlNewSecurityObjectWithMultipleInheritance`。使用这类接口时，可根据列表中的类型标识判断 `InheritedObjectType` 限制，同时仍需满足其他继承规则。

以上示例讨论了新对象创建时如何综合创建者、父对象及对象类型等信息分配安全描述符。接下来讨论已经存在的资源如何修改安全描述符。

#### 向现有资源分配安全描述符

如果资源已经存在，则无法通过调用创建系统调用（如 `NtCreateMutant`）并在对象属性中指定 `SecurityDescriptor` 字段来设置安全描述符。相反，您需要根据要修改的安全描述符的哪个部分，使用三种访问权限之一打开资源的句柄。一旦拥有此句柄，就可以调用 `NtSetSecurityObject` 系统调用来设置特定的安全描述符信息。表 6-7 显示了根据 `SecurityInformation` 枚举设置每个安全描述符字段所需的访问权限。

| 标志名称             | 描述                                                         | 位置    | 所需的句柄访问权限                         |
| :------------------- | :----------------------------------------------------------- | :------ | :----------------------------------------- |
| Owner                | 设置所有者SID。                                              | Owner   | WriteOwner                                 |
| Group                | 设置组SID。                                                  | Group   | WriteOwner                                 |
| Dacl                 | 设置DACL。                                                   | DACL    | WriteDac                                   |
| Sacl                 | 设置SACL（仅用于审计ACE）。                                  | SACL    | AccessSystemSecurity                       |
| Label                | 设置强制标签。                                               | SACL    | WriteOwner                                 |
| Attribute            | 设置系统资源属性。                                           | SACL    | WriteDac                                   |
| Scope                | 设置作用域策略ID。                                           | SACL    | AccessSystemSecurity                       |
| ProcessTrustLabel    | 设置进程信任标签。                                           | SACL    | WriteDac                                   |
| AccessFilter         | 设置访问过滤器。                                             | SACL    | WriteDac                                   |
| Backup               | 设置除进程信任标签和访问过滤器之外的所有内容。               | 全部    | WriteDac、WriteOwner和AccessSystemSecurity |

您可能会注意到，设置此信息所需的句柄访问权限比仅查询它所需的访问权限更复杂（如表6-1所述），因为它分布在三个访问权限中，而不是两个。与其尝试记住这些访问权限，您可以使用Get-NtAccessMask PowerShell命令来检索它们，并通过SecurityInformation参数指定要设置的安全描述符部分，如代码清单 6-34所示。

```
PS> Get-NtAccessMask -SecurityInformation AllBasic -ToGenericAccess
ReadControl

PS> Get-NtAccessMask -SecurityInformation AllBasic -ToGenericAccess
-SetSecurity
WriteDac, WriteOwner
```

*代码清单 6-34：发现查询或设置特定安全描述符信息所需的访问掩码*

要设置安全描述符，NtSetSecurityObject系统调用会调用类型特定的安全函数。此类型特定函数允许内核支持安全描述符的不同存储需求；例如，文件必须将其安全描述符持久化到磁盘，而对象管理器可以将安全描述符存储在内存中。

这些类型特定函数最终会调用SeSetSecurityDescriptorInfoEx内核API来构建更新后的安全描述符。用户模式将此内核API导出为RtlSetSecurityObjectEx。一旦安全描述符更新完成，类型特定函数可以使用其首选机制存储它。

SeSetSecurityDescriptorInfoEx API接受以下五个参数，并返回一个新的安全描述符：

**修改安全描述符**    传递给NtSetSecurityObject的新安全描述符

**对象安全描述符**    正在更新的对象的当前安全描述符

**安全信息**    指定要更新安全描述符哪些部分的标志，如表6-7所述

**自动继承**    定义自动继承行为的一组位标志

**通用映射**    正在创建的类型的通用映射

没有内核代码使用自动继承标志；因此，此API的行为很简单。它仅将安全信息参数中指定的安全描述符部分复制到新的安全描述符中。它还使用通用映射将任何通用访问映射到类型特定访问，不包括InheritOnly ACE。

某些安全描述符控制标志引入了特殊行为。例如，无法显式设置DaclAutoInherited，但您可以将其与DaclAutoInheritReq一起指定，以在新安全描述符上设置它。

我们可以使用Edit-NtSecurityDescriptor命令测试RtlSetSecurityObjectEx API，如代码清单 6-35所示。

```
PS> $owner = Get-NtSid -KnownSid BuiltinAdministrators
PS> $obj_sd = New-NtSecurityDescriptor -Type Mutant -Owner $owner
-Group $owner
PS> Add-NtSecurityDescriptorAce $obj_sd -KnownSid World -Access GenericAll
PS> Format-NtSecurityDescriptor $obj_sd -Summary -SecurityInformation Dacl
<DACL>
Everyone: (Allowed)(None)(Full Access)

PS> Edit-NtSecurityDescriptor $obj_sd -MapGeneric
PS> $mod_sd = New-NtSecurityDescriptor -Type Mutant
PS> Add-NtSecurityDescriptorAce $mod_sd -KnownSid Anonymous
-Access GenericRead
PS> Set-NtSecurityDescriptorControl $mod_sd DaclAutoInherited,
DaclAutoInheritReq
PS> Edit-NtSecurityDescriptor $obj_sd $mod_sd -SecurityInformation Dacl
PS> Format-NtSecurityDescriptor $obj_sd -Summary -SecurityInformation Dacl
<DACL> (Auto Inherited)
NT AUTHORITY\ANONYMOUS LOGON: (Allowed)(None)(ModifyState|ReadControl)
```

*代码清单 6-35：使用Edit-NtSecurityDescriptor修改现有安全描述符*

你可以使用 `Set-NtSecurityDescriptor` 命令为内核对象设置安全性。该命令可以接受具有所需访问权限的对象句柄，或指向资源的 OMNS 路径。例如，你可以使用以下命令尝试通过设置新的 DACL 来修改对象 *\BaseNamedObjects\ABC*：


```
PS> $new_sd = New-NtSecurityDescriptor -Sddl "D:(A;;GA;;;WD)"
PS> Set-NtSecurityDescriptor -Path "\BaseNamedObjects\ABC"
-SecurityDescriptor $new_sd -SecurityInformation Dacl
```


请注意“尝试”一词：即使你能够以设置安全描述符组件所需的访问权限（如 WriteOwner 访问权限）打开资源，这也不意味着内核会允许你这样做。关于所有者 SID 和强制标签的规则，与在创建时分配安全描述符时相同。

`SeSetSecurityDescriptorInfoEx` API 强制执行这些规则。如果未指定对象安全描述符，则该 API 返回 `STATUS_NO_SECURITY _ON_OBJECT` 状态代码。因此，你不能为 `SecurityRequired` 设置为 False 的类型设置安全描述符；该对象不会有安全描述符，因此任何修改它的尝试都会导致错误。

> 注意
>
> *我尚未提及的一个 ACE 标志是 Critical。Windows 内核包含检查 Critical 标志并阻止删除已设置该标志的 ACE 的代码。然而，哪些 ACE 应被视为 Critical 取决于分配新安全描述符的代码，而诸如 `SeSetSecurityInformationEx` 之类的 API 并不强制执行此规则。因此，不要依赖 Critical 标志来执行任何特定操作。如果你在用户模式下使用安全描述符，你可以按任何你喜欢的方式处理该标志。*

如果更改容器上的可继承 ACE，会发生什么？安全描述符中的更改会传播到所有现有子对象吗？简而言之，不会。从技术上讲，类型可以实现这种自动传播行为，但没有任何类型这样做。相反，这取决于用户模式组件来处理。接下来，我们将研究实现这种传播的用户模式 Win32 API。

### Win32 安全 API

大多数应用程序不会直接调用内核系统调用来读取或设置安全描述符。相反，它们使用一系列 Win32 API。虽然我们不会在此讨论每一个可用的 API，但我们将涵盖 API 在底层系统调用之上添加的一些额外功能。

Win32 实现了 `GetKernelObjectSecurity` 和 `SetKernelObjectSecurity` API，它们分别封装了 `NtQuerySecurityObject` 和 `NtSetSecurityObject`。同样，Win32 API `CreatePrivateObjectSecurityEx` 和 `SetPrivateObjectSecurityEx` 分别封装了 `RtlNewSecurityObjectEx` 和 `RtlSetSecurityObjectEx`。本章讨论的原生 API 的每个属性同样适用于这些 Win32 API。

然而，Win32 还提供了一些更高级的 API：最著名的是 `GetNamedSecurityInfo` 和 `SetNamedSecurityInfo`。这些 API 允许应用程序通过提供路径以及该路径引用的资源类型（而不是句柄）来查询或设置安全描述符。使用路径和类型使这些函数更具通用性；例如，这些 API 不仅支持获取和设置文件和注册表项的安全性，还支持服务、打印机以及 Active Directory 域服务（DS）条目。

要查询或设置安全描述符，API 必须打开指定的资源，然后调用适当的 API 来执行操作。例如，要查询文件的安全描述符，API 将使用 Win32 API `CreateFile` 打开文件，然后调用系统调用 `NtQuerySecurityObject`。然而，要查询打印机的安全描述符，Win32 API 需要使用打印后台处理程序 API `OpenPrinter` 打开打印机，然后在打开的打印机句柄上调用 `GetPrinter` API（因为打印机不是内核对象）。

PowerShell 已经通过 `Get-Acl` 命令使用 `GetNamedSecurityInfo` API；然而，内置命令不支持读取某些安全描述符 ACE，例如强制标签。因此，`NtObjectManager` 模块实现了 `Get-Win32SecurityDescriptor`，它调用 `GetNamedSecurityInfo` 并返回一个 `SecurityDescriptor` 对象。

如果你只想显示安全描述符，可以使用 `Format-Win32SecurityDescriptor` 命令，它接受相同的参数但不返回 `SecurityDescriptor` 对象。代码清单 6-36 提供了几个利用底层 Win32 安全 API 的命令示例。




```
PS> Get-Win32SecurityDescriptor "$env:WinDir"
Owner                       DACL ACE Count SACL ACE Count Integrity Level
-----                       -------------- -------------- ---------------
NT SERVICE\TrustedInstaller 13             NONE           NONE

PS> Format-Win32SecurityDescriptor "MACHINE\SOFTWARE" -Type RegistryKey
-Summary
<Owner> : NT AUTHORITY\SYSTEM
<Group> : NT AUTHORITY\SYSTEM
<DACL> (Protected, Auto Inherited)
BUILTIN\Users: (Allowed)(ContainerInherit)(QueryValue|...)
--snip--
```


*代码清单 6-36：`Get-Win32SecurityDescriptor` 和 `Format-Win32SecurityDescriptor` 的用法示例*

我们首先使用 `Get-Win32SecurityDescriptor` 查询 *Windows* 目录的安全描述符，此处为 `$env:WinDir`。请注意，我们未指定要查询的资源类型，因为它默认为文件。在第二个示例中，我们使用 `Format-Win32SecurityDescriptor` 显示 *MACHINE\SOFTWARE* 项的安全描述符。此键路径对应于 Win32 *HKEY_LOCAL_MACHINE\SOFTWARE* 键路径。我们需要通过指定 `Type` 参数来指示我们正在查询注册表项；否则，命令将尝试将路径作为文件打开，这很可能无法工作。

> 注意
>
> *要查找每种受支持对象类型的路径格式，请参阅 `SE_OBJECT_TYPE` 枚举的 API 文档，该枚举用于在 `GetNamedSecurityInfo` 和 `SetNamedSecurityInfo` API 中指定资源类型。*

`SetNamedSecurityInfo` API 更为复杂，因为它实现了跨层次结构（例如，跨文件目录树）的自动继承。正如我们之前讨论的，如果使用 `NtSetSecurityObject` 系统调用设置文件的安全描述符，任何新的可继承 ACE 都不会传播到现有的子对象。如果使用 `SetNamedSecurityInfo` 在文件目录上设置安全描述符，API 将枚举所有子文件和目录，并尝试更新每个子对象的安全描述符。

`SetNamedSecurityInfo` API 通过查询子对象的安全描述符并调用 `RtlNewSecurityObjectEx` 将其用作创建者安全描述符，同时从父目录获取父安全描述符，从而生成新的安全描述符。`DaclAutoInherit` 和 `SaclAutoInherit` 标志始终被设置，以将创建者安全描述符中的任何显式 ACE 合并到新的安全描述符中。

PowerShell 通过 `Set-Win32SecurityDescriptor` 命令公开 `SetNamedSecurityInfo` API，如 代码清单 6-37 所示。




```
PS> $path = Join-Path "$env:TEMP" "TestFolder"
❶ PS> Use-NtObject($f = New-NtFile $path -Win32Path -Options DirectoryFile
-Disposition OpenIf) {
    Set-NtSecurityDescriptor $f "D:AIARP(A;OICI;GA;;;WD)" Dacl
}

PS> $item = Join-Path $path test.txt
PS> "Hello World!" | Set-Content -Path $item
PS> Format-Win32SecurityDescriptor $item -Summary -SecurityInformation Dacl
<DACL> (Auto Inherited)
❷ Everyone: (Allowed)(Inherited)(Full Access)

PS> $sd = Get-Win32SecurityDescriptor $path
PS> Add-NtSecurityDescriptorAce $sd -KnownSid Anonymous -Access GenericAll
-Flags ObjectInherit,ContainerInherit,InheritOnly
❸ PS> Set-Win32SecurityDescriptor $path $sd Dacl
PS> Format-Win32SecurityDescriptor $item -Summary -SecurityInformation Dacl
<DACL> (Auto Inherited)
Everyone: (Allowed)(Inherited)(Full Access)
❹ NT AUTHORITY\ANONYMOUS LOGON: (Allowed)(Inherited)(Full Access)
```


*代码清单 6-37：使用 `Set-Win32SecurityDescriptor` 测试自动继承*

代码清单 6-37 演示了 `SetNamedSecurityInfo` 对文件的自动继承行为。我们首先在系统驱动器根目录下创建 *TestFolder* 目录，然后设置其安全描述符，使其包含一个针对 *Everyone* 组的可继承 ACE，并设置 `DaclAutoInherited` 和 `DaclProtected` 标志 ❶。接下来，我们在该目录内创建一个文本文件并打印其安全描述符。该 DACL 包含文本文件从父目录继承的单个 ACE ❷。

然后，我们从目录获取安全描述符，并为匿名用户添加一个新的可继承 ACE。我们使用此安全描述符通过 `Set-Win32SecurityDescriptor` 设置父目录的 DACL ❸。再次打印文本文件的安全描述符，我们现在看到它有两个 ACE，因为匿名用户的 ACE 已被添加 ❹。如果我们使用 `Set-NtSecurityDescriptor` 设置父目录的安全描述符，则不会发生这种继承。

由于 `SetNamedSecurityInfo` 始终使用自动继承，应用受保护的安全描述符控制标志（如 `DaclProtected` 或 `SaclProtected`）成为阻止 ACE 自动传播的重要方式。

奇怪的是，该 API 不允许您直接在安全描述符中指定 `DaclProtected` 和 `SaclProtected` 控制标志。相反，它引入了一些额外的 `SecurityInformation` 标志来处理控制标志的设置和取消设置。要设置受保护的安全描述符控制标志，您可以使用 `ProtectedDacl` 和 `ProtectedSacl` 标志作为 `SecurityInformation`。要取消设置标志，请使用 `UnprotectedDacl` 和 `UnprotectedSacl`。代码清单 6-38 提供了设置和取消设置 DACL 受保护控制标志的示例。




```
PS> $path = Join-Path "$env:TEMP\TestFolder" "test.txt"
❶ PS> $sd = New-NtSecurityDescriptor "D:(A;;GA;;;AU)"
PS> Set-Win32SecurityDescriptor $path $sd Dacl,ProtectedDacl
PS> Format-Win32SecurityDescriptor $path -Summary -SecurityInformation Dacl
❷ <DACL> (Protected, Auto Inherited)
NT AUTHORITY\Authenticated Users: (Allowed)(None)(Full Access)

❸ PS> Set-Win32SecurityDescriptor $path $sd Dacl,UnprotectedDacl
PS> Format-Win32SecurityDescriptor $path -Summary -SecurityInformation Dacl
❹ <DACL> (Auto Inherited)
NT AUTHORITY\Authenticated Users: (Allowed)(None)(Full Access)
Everyone: (Allowed)(Inherited)(Full Access)
NT AUTHORITY\ANONYMOUS LOGON: (Allowed)(Inherited)(Full Access)
```


*代码清单 6-38：测试 ProtectedDacl 和 UnprotectedDacl SecurityInformation 标志*

此脚本假定您已运行 代码清单 6-37，因为它复用了那里创建的文件。我们创建一个新的安全描述符，其中包含一个针对 *Authenticated Users* 组的单个 ACE，并使用 `ProtectedDacl` 和 `Dacl` 标志将其分配给文件 ❶。结果，DACL 的受保护控制标志现在已在文件上设置 ❷。请注意，代码清单 6-37 中继承的 ACE 已被移除；只剩下新的显式 ACE。

然后，我们使用 `UnprotectedDacl` 标志再次分配安全描述符 ❸。这次，当我们打印安全描述符时，可以看到它不再设置受保护的控制标志 ❹。此外，API 会从父目录恢复继承的 ACE，并将它们与 *Authenticated Users* 组的显式 ACE 合并。

当我们指定 `UnprotectedDacl` 标志时命令的行为向您展示了如何恢复任何文件的继承 ACE。如果您指定一个空的 DACL，以便不会合并显式 ACE，并额外指定 `UnprotectedDacl` 标志，您将把安全描述符重置为基于其父目录的版本。为简化此操作，PowerShell 模块包含 `Reset-Win32SecurityDescriptor` 命令（代码清单 6-39）。




```
PS> $path = Join-Path "$env:TEMP\TestFolder" "test.txt"
PS> Reset-Win32SecurityDescriptor $path Dacl
PS> Format-Win32SecurityDescriptor $path -Summary -SecurityInformation Dacl
<DACL> (Auto Inherited)
Everyone: (Allowed)(Inherited)(Full Access)
NT AUTHORITY\ANONYMOUS LOGON: (Allowed)(Inherited)(Full Access)
```


*代码清单 6-39：使用 Reset-Win32SecurityDescriptor 重置目录的安全性*

在此清单中，我们调用 `Reset-Win32SecurityDescriptor`，传入文件路径并请求重置 DACL。当我们显示文件的安全描述符时，现在发现它与父目录的安全描述符匹配，如 代码清单 6-37 所示。

自动继承的危险

Win32 安全 API 的自动继承功能对应用程序来说很方便，它们只需设置一个可继承的安全描述符即可将其应用于任何子资源。然而，自动继承引入了安全风险，尤其是在特权应用程序或服务使用它时。

风险在于，如果特权应用程序在恶意用户控制父安全描述符的情况下，被诱骗重置继承的安全设置。例如，CVE-2018-0983 是特权存储服务中的一个安全漏洞：它调用 `SetNamedSecurityInfo` 来重置用户指定路径文件的安全设置。通过利用一些文件系统技巧，攻击者可以将被重置的文件链接到仅管理员可写的系统文件。然而，`SetNamedSecurityInfo` API 误以为该文件位于用户控制的目录中，因此基于该目录的安全描述符重置了安全描述符，从而授予恶意用户对系统文件的完全访问权限。

微软已修复此问题，Windows 不再支持利用该漏洞所需的文件系统技巧。然而，仍存在其他可能诱骗特权服务的方式。因此，如果你编写代码来设置或重置资源的安全描述符，请特别注意路径的来源。如果路径来自非特权用户，请确保在调用任何 Win32 安全 API 之前模拟调用者。

最后一个要介绍的 API 是 `GetInheritanceSource`，它允许你识别资源继承 ACE 的来源。ACE 被标记为 `Inherited` 标志的原因之一是为了便于分析继承的 ACE。如果没有该标志，API 将无法区分继承和非继承的 ACE。

对于每个设置了 `Inherited` 标志的 ACE，API 会沿父级层次结构向上查找，直到找到一个未设置该标志但包含相同 SID 和访问掩码的可继承 ACE。当然，无法保证找到的 ACE 就是继承 ACE 的实际来源，它可能位于层次结构的更上层。因此，请将 `GetInheritanceSource` 的输出视为纯信息性内容，不要用于安全关键决策。

与其他 Win32 API 一样，`GetInheritanceSource` 支持不同类型。然而，它仅限于具有子-父关系的资源，如文件、注册表键和 DS 对象。你可以通过 `Search-Win32SecurityDescriptor` 命令访问该 API，如 代码清单 6-40 所示。

```
PS> $path = Join-Path "$env:TEMP" "TestFolder"
PS> Search-Win32SecurityDescriptor $path | Format-Table
Name                Depth User                         Access
----                ----- ----                         ------
                    0     Everyone                     GenericAll
                    0     NT AUTHORITY\ANONYMOUS LOGON GenericAll

PS> $path = Join-Path $path "new.txt"
PS> "Hello" | Set-Content $path
PS> Search-Win32SecurityDescriptor $path | Format-Table
Name                Depth User                         Access
----                ----- ----                         ------
C:\Temp\TestFolder\ 1     Everyone                     GenericAll
C:\Temp\TestFolder\ 1     NT AUTHORITY\ANONYMOUS LOGON GenericAll
```

*代码清单 6-40：使用 Search-Win32SecurityDescriptor 枚举继承的 ACE*

我们首先使用在 代码清单 6-38 中创建的目录路径调用 `Search-Win32SecurityDescriptor`。输出是资源 DACL 中 ACE 的列表，包括每个 ACE 继承自的资源名称和层次结构的深度。我们在目录上设置了两个显式 ACE。输出反映为 `Depth` 值为 0，表示该 ACE 未被继承。你还可以看到 `Name` 列为空。

然后我们在目录中创建一个新文件并重新运行命令。在这种情况下，正如你可能预期的，ACE 显示它们都是从父文件夹继承的，`Depth` 为 1。

本节涵盖了 Win32 API 的基础知识。请记住，这些 API 与底层系统调用在行为上存在明显差异，尤其是在继承方面。当你通过 GUI 与资源的安全设置交互时，几乎可以肯定它调用的是某个 Win32 API。

### 服务器安全描述符与复合ACE

让我们以之前讨论创建者SID时简要提及的一个主题来结束本章：服务器安全描述符。内核支持两个文档记录很少的安全描述符控制标志，用于服务器场景：`ServerSecurity` 和 `DaclUntrusted`。我们仅在生成新的安全描述符时使用这些标志，无论是在对象创建时还是显式分配安全描述符时。主要控制标志 `ServerSecurity` 向安全描述符生成代码指示调用者预期要模拟另一个用户。

在模拟期间创建新的安全描述符时，所有者（Owner）和组（Group）SID将默认采用模拟令牌中的值。这可能不是所期望的，因为作为资源的所有者可能授予调用者对该资源的额外访问权限。然而，调用者不能将所有者设置为任意的SID，因为该SID必须能够通过基于模拟令牌的所有者检查。

这正是 `ServerSecurity` 控制标志发挥作用的地方。如果在创建新的安全描述符时，在创建者安全描述符上设置此标志，则所有者和组SID将默认采用调用者的主令牌（Primary Token）中的值，而非模拟令牌。此标志还会将DACL中的所有允许ACE（Allowed ACE）替换为允许复合ACE（AllowedCompound ACE），其结构我们已在第5章中定义。在复合ACE中，服务器SID被设置为主令牌中的所有者SID。代码清单 6-41展示了一个示例。




```
❶ PS> $token = Get-NtToken -Anonymous
PS> $creator = New-NtSecurityDescriptor -Type Mutant
PS> Add-NtSecurityDescriptorAce $creator -KnownSid World -Access GenericAll
PS> $sd = New-NtSecurityDescriptor -Token $token -Creator $creator
PS> Format-NtSecurityDescriptor $sd -Summary -SecurityInformation Owner,Group,Dacl
❷ <Owner> : NT AUTHORITY\ANONYMOUS LOGON
<Group> : NT AUTHORITY\ANONYMOUS LOGON
<DACL>
Everyone: (Allowed)(None)(Full Access)

❸ PS> Set-NtSecurityDescriptorControl $creator ServerSecurity
PS> $sd = New-NtSecurityDescriptor -Token $token -Creator $creator
PS> Format-NtSecurityDescriptor $sd -Summary -SecurityInformation Owner,Group,Dacl
❹ <Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
❺ Everyone: (AllowedCompound)(None)(Full Access)(Server:GRAPHITE\user)
```


*代码清单 6-41：测试ServerSecurity安全描述符控制标志*

我们首先使用匿名用户令牌创建一个新的安全描述符❶。此初始测试未设置 `ServerSecurity` 标志。如预期，所有者和组默认基于匿名用户令牌的值，我们添加的单个ACE保持不变❷。接下来，我们将 `ServerSecurity` 控制标志添加到创建者安全描述符中❸。再次调用 `New-NtSecurityDescriptor` 后，我们发现所有者和组现在被设置为主令牌的默认值，而非匿名用户令牌的值❹。此外，单个ACE已被替换为复合ACE，其服务器SID被设置为主令牌的所有者SID❺。我们将在第7章中讨论复合ACE的更改如何影响访问检查。

`DaclUntrusted` 控制标志与 `ServerSecurity` 配合使用。默认情况下，`ServerSecurity` 假定DACL中的任何复合ACE都是受信任的，并将其原样复制到输出中。当设置了 `DaclUntrusted` 控制标志时，所有复合ACE的服务器SID值都将被设置为主令牌的所有者SID。

如果在创建者安全描述符上设置了 `ServerSecurity` 控制标志，并且新的安全描述符从父级继承了ACE，我们可以将 *CREATOR OWNER SERVER* 和 *CREATOR GROUP SERVER* SID转换为其各自的主令牌值。此外，任何继承的允许ACE都将被转换为复合ACE，但默认DACL中的ACE除外。

### 继承行为总结

理解继承是一个非常重要的主题。表6-8总结了本章讨论的ACL继承规则，以帮助您理解这些规则。

| 父ACL        | 创建者ACL | 自动继承已设置   | 自动继承未设置 |
| :-------------- | :---------- | :----------------- | :------------------- |
| 无            | 无        | 默认            | 默认              |
| 无            | 存在     | 创建者            | 创建者              |
| 不可继承 | 无        | 默认            | 默认              |
| 可继承     | 无        | 父级             | 父级               |
| 不可继承 | 存在     | 创建者            | 创建者              |
| 可继承     | 存在     | 父级和创建者 | 创建者              |
| 不可继承 | 受保护   | 创建者            | 创建者              |
| 可继承     | 受保护   | 创建者            | 创建者              |
| 不可继承 | 默认   | 创建者            | 创建者              |
| 可继承     | 默认   | 父级             | 父级               |

此表的前两列描述了父ACL和创建者ACL的状态；后两列描述了根据是否设置了`DaclAutoInherit`和/或`SaclAutoInherit`标志而产生的最终ACL。需要考虑六种ACL类型：

**无**    安全描述符中不存在ACL。

**存在**    安全描述符中存在ACL（即使它是NULL或空ACL）。

**不可继承**    ACL没有可继承的ACE。

**可继承**    ACL有一个或多个可继承的ACE。

**受保护**    安全描述符设置了`DaclProtected`或`SaclProtected`控制标志。

**默认**    安全描述符设置了`DaclDefaulted`或`SaclDefaulted`控制标志。

此外，有四种可能的最终ACL：

**默认**    来自令牌的默认DACL，或对于SACL则为空

**创建者**    来自创建者ACL的所有ACE

**父级**    来自父ACL的可继承ACE

**父级和创建者**    来自父级的可继承ACE和来自创建者的显式ACE

在本表讨论的自动继承流程中，生成的安全描述符可能带有相应的 DaclAutoInherited 或 SaclAutoInherited 控制标志，继承得到的 ACE 使用 Inherited 标志表示其来源。应区分安全描述符级控制标志与单个 ACE 的标志。此表没有涵盖对象特定 ACE、强制标签、服务器安全性及 CREATOR OWNER 等情况，实际结果需要结合对象类型及具体继承算法判断。

#### 补充原理：ACE 的生效范围与传播范围

继承应分成两个问题：当前对象上的 ACE 是否参与访问检查，以及该 ACE 是否可以由子对象继承。仅供继承的 ACE 可以出现在父对象的 ACL 中，却不直接参与父对象的权限判断。

| ACE 标志 | 主要作用 |
| --- | --- |
| OI（Object Inherit） | 在常规文件系统模型中允许非容器子对象继承 |
| CI（Container Inherit） | 允许容器子对象继承 |
| IO（Inherit Only） | 此 ACE 不直接作用于当前对象 |
| NP（No Propagate） | 限制继承向后续层级继续传播 |
| ID（Inherited） | 表示 ACE 来自继承 |

![ACE 生效与传播范围](./image/diagrams/ace-inheritance-scope.svg)

*补充示意图：以容器对象的常见继承语义为例，三行表示独立配置，假设无对象类过滤及继承保护。*

CI 与 IO 同时存在时，规则不直接作用于当前容器，但可以在符合条件的子容器上成为有效规则。NP 限制继续传播；ID 本身不是决定未来传播的开关。

AD DS 的继承遵循目录服务语义，不能直接照搬 NTFS 对文件和文件夹的区分。目录服务可以通过 InheritedObjectType GUID 限定符合条件的架构类。某个中间对象可能只保留用于继续传播的 ACE，不能据此认定规则一定对该对象自身生效。

SE_DACL_PROTECTED 是安全描述符级 DACL 保护标志，用于阻止适用的父级继承。它不意味着对象不再需要 DACL，也不会自动删除既有显式 ACE。判断资源授权时，应先检查资源实际的安全描述符，再追溯继承来源。

参考：[ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules)、[Access Control Inheritance](https://learn.microsoft.com/en-us/windows/win32/ad/access-control-inheritance)、[Setting Rights to Specific Types of Objects](https://learn.microsoft.com/en-us/windows/win32/ad/setting-rights-to-specific-types-of-objects)。

### 实际示例

让我们通过一些实际示例来演练本章中学习的命令。

#### 查找对象管理器资源所有者

如本章所述，资源安全描述符的所有者通常是创建该资源的用户。然而，对于管理员来说，所有者通常是内置的 *Administrators* 组。要设置不同的所有者 SID，唯一的方法是使用另一个设置了 Owner 标志的令牌组 SID，或者启用 SeRestorePrivilege 特权。对于非管理员用户，这两种选项都不可用。

因此，了解资源的所有者可以表明该资源是否由更高权限的用户创建和使用。这可以帮助你识别特权应用程序中 Win32 安全 API 的潜在滥用，或者找到低权限用户可能写入的共享资源；特权用户可能会错误处理这些资源，从而引发安全问题。

代码清单 6-42 展示了一个简单示例：查找所有者 SID 与调用者不同的对象管理器资源。




```
PS> function Get-NameAndOwner {❶
     [CmdletBinding()]
     param(
         [parameter(Mandatory, ValueFromPipeline)]
         $Entry,
         [parameter(Mandatory)]
         $Root
      )

      begin {
         $curr_owner = Get-NtSid -Owner ❷
     }

     process {
        $sd = Get-NtSecurityDescriptor -Path $Entry.Name -Root $Root ❸
-TypeName $Entry.NtTypeName -ErrorAction SilentlyContinue
        if ($null -ne $sd -and $sd.Owner.Sid -ne $curr_owner) {
            [PSCustomObject] @{
                Name = $Entry.Name
                NtTypeName = $Entry.NtTypeName
                Owner = $sd.Owner.Sid.Name
                SecurityDescriptor = $sd
            }
        }
    }
}

PS> Use-NtObject($dir = Get-NtDirectory \BaseNamedObjects) {❹
     Get-NtDirectoryEntry $dir | Get-NameAndOwner -Root $dir
}
Name                       NtTypeName  Owner                   SecurityDescriptor
----                       ----------  -----                   ------------------
CLR_PerfMon_DoneEnumEvent  Event       NT AUTHORITY\SYSTEM     O:SYG:SYD:(A;;...
WAMACAPO;3_Read            Event       BUILTIN\Administrators  O:SYG:SYD:(A;;...
WAMACAPO;8_Mem             Section     BUILTIN\Administrators  O:SYG:SYD:(A;;...
--snip--
```


*代码清单 6-42：查找* BaseNamedObjects *中由不同用户拥有的对象*

我们首先定义一个函数来查询对象管理器目录条目的名称和所有者 ❶。该函数使用调用者令牌的所有者 SID 初始化 $curr_owner 变量 ❷。我们将此 SID 与资源的所有者进行比较，以仅返回由不同用户拥有的资源。

对于每个目录条目，我们使用 Get-NtSecurityDescriptor 命令查询其安全描述符 ❸。我们可以为该命令指定路径和根 Directory 对象，以避免手动打开资源。如果我们成功查询到安全描述符，并且所有者 SID 与当前用户的所有者 SID 不匹配，则返回资源的名称、对象类型和所有者 SID。

为了测试新函数，我们打开一个目录（本例中为全局 *BaseNamedObjects* 目录 ❹），并使用 Get-NtDirectoryEntry 查询所有条目，将其通过我们定义的函数进行管道处理。我们收到一个不属于当前用户的资源列表。

例如，输出中包含 WAMACAPO;8_Mem 对象，这是一个共享内存 Section 对象。如果普通用户可以写入此 Section 对象，我们应该进一步调查，因为可能诱骗特权应用程序执行操作，从而提升普通用户的权限。

我们可以使用 Get-NtGrantedAccess 命令配合对象的 SecurityDescriptor 属性来测试我们是否能够获得该 Section 对象的写入访问权限，如 代码清单 6-43 所示。




```
PS> $entry
Name            NtTypeName  Owner                   SecurityDescriptor
----            ----------  -----                   ------------------
WAMACAPO;8_Mem  Section     BUILTIN\Administrators  O:SYG:SYD:(A;;...

PS> Get-NtGrantedAccess -SecurityDescriptor $entry.SecurityDescriptor
Query, MapWrite, MapRead, ReadControl
```


*代码清单 6-43：获取 Section 对象的授予访问权限*

$entry 变量包含我们要检查的对象。我们将其安全描述符传递给 Get-NtGrantedAccess 命令，以返回该资源的最大授予访问权限。在本例中，我们可以看到 MapWrite 存在，这表明 Section 对象可以被映射为可写。

我在 代码清单 6-42 中展示的示例应该能让你了解如何查询任何资源。你可以将目录替换为文件或注册表项，然后调用 Get-NtSecurityDescriptor 并指定路径和根对象来查询每种资源类型的所有者。

然而，对于对象管理器和注册表，有一种更简单的方法来查找所有者 SID。对于注册表，我们可以使用 SecurityDescriptor 属性查找从 *NtObject* 驱动器提供程序返回的条目的安全描述符。例如，我们可以使用以下脚本选择根注册表项的名称和所有者 SID 字段：


```
PS> ls NtKey:\ | Select Name, {$_.SecurityDescriptor.Owner.Sid}
```


我们还可以指定 Recurse 参数来递归执行检查。

如果你想查询文件的所有者 SID，则不能使用此技术，因为文件提供程序不会在其条目中返回安全提供程序。相反，你需要使用内置的 Get-Acl 命令。例如，这里我们查询文件的 ACL：


```
PS> ls C:\ | Get-Acl | Select Path, Owner
```


Get-Acl 命令将所有者返回为用户名，而不是 SID。如果需要，你必须使用 Get-NtSid 命令和 Name 参数手动查找 SID。或者，你可以将 Get-Acl 命令的输出转换为 NtObjectManager 模块中使用的 SecurityDescriptor 对象，如 代码清单 6-44 所示。




```
PS> (Get-Acl C:\ | ConvertTo-NtSecurityDescriptor).Owner.Sid
Name                        Sid
----                        ---
NT SERVICE\TrustedInstaller S-1-5-80-956008885-3418522649-1831038044-...
```


*代码清单 6-44：将 Get-Acl 输出转换为 SecurityDescriptor 对象*

我们使用 ConvertTo-NtSecurityDescriptor PowerShell 命令执行转换。

#### 更改资源的所有权

管理员通常会取得资源的所有权。这使他们能够轻松修改资源的安全描述符并获得完全访问权限。Windows 提供了多种工具来实现此操作，例如 *takeown.exe*，它可以将文件的所有者设置为当前用户。然而，手动完成更改所有者的过程将有助于你深入理解其工作原理。请以管理员身份运行 代码清单 6-45 中的命令。




```
PS> $new_dir = New-NtDirectory "ABC" -Win32Path
PS> Get-NtSecurityDescriptor $new_dir | Select {$_.Owner.Sid.Name}
$_.Owner.Sid.Name
-----------------
BUILTIN\Administrators

PS> Enable-NtTokenPrivilege SeRestorePrivilege
PS> Use-NtObject($dir = Get-NtDirectory "ABC" -Win32Path -Access WriteOwner) {
    $sid = Get-NtSid -KnownSid World
    $sd = New-NtSecurityDescriptor -Owner $sid
    Set-NtSecurityDescriptor $dir $sd -SecurityInformation Owner
}

PS> Get-NtSecurityDescriptor $new_dir | Select {$_.Owner.Sid.Name}
$_.Owner.Sid.Name
-----------------
Everyone

PS> $new_dir.Close()
```


*代码清单 6-45：为目录对象设置任意所有者*

我们首先创建一个新的目录对象，以便在其上执行操作。（我们避免修改现有资源，因为这可能会破坏系统。）然后，我们查询该资源当前的所有者 SID。在此例中，由于我们以管理员身份运行此脚本，因此所有者设置为 *Administrators* 组。

接下来，我们启用 SeRestorePrivilege 特权。仅当我们希望设置任意所有者 SID 时，才需要执行此操作。如果我们希望设置允许的 SID，则可以跳过此行。然后，我们再次打开该目录，但仅请求 WriteOwner 访问权限。

现在，我们可以创建一个安全描述符，仅将所有者 SID 设置为 World SID。为此，我们调用 Set-NtSecurityDescriptor PowerShell 命令，仅指定 Owner 标志。如果你未启用 SeRestorePrivilege，此操作将失败，并返回 STATUS_INVALID_OWNER 状态代码。为了确认我们已更改所有者 SID，我们再次查询它，确认其现在设置为 Everyone（World SID 的名称）。

你可以将同一组操作应用于任何资源类型，包括注册表项和文件：只需更改用于打开资源的命令即可。是否授予你 WriteOwner 访问权限取决于访问检查过程的具体细节。在 第 7 章 中，你将了解访问检查根据某些条件自动授予 WriteOwner 访问权限的几种情况。

### 总结

本章首先概述了如何使用 `Get-NtObjectSecurity` 命令读取现有内核资源的安全描述符。我们介绍了定义该命令应读取安全描述符哪些部分的安全信息标志，并概述了访问存储在 SACL 中的审计信息所遵循的特殊规则。

随后，我们讨论了如何在资源创建过程中或通过修改现有资源来分配安全描述符。在此过程中，您了解了 ACL 继承和自动继承。我们还讨论了 Win32 API（特别是 `SetNamedSecurityInfo`）的行为，以及该 API 如何实现自动继承，尽管内核并未显式实现这一功能。最后，我们概述了文档记录较少的服务器安全描述符和复合 ACE。在下一章中，我们将（终于）讨论 Windows 如何结合令牌和安全描述符来检查用户是否有权访问资源。

## 7. 访问检查过程

前面两章分别介绍了访问令牌和安全描述符。本章讨论安全参考监视器（SRM）如何使用这些数据进行访问检查（Access Check）。访问令牌描述请求主体及相关安全属性，安全描述符描述资源的保护规则，请求访问掩码则表示本次操作需要的权利。系统结合这些输入及对象类型、访问模式和其他适用条件，决定是否授予访问及相应的访问掩码。

我们会先介绍执行访问检查时可以使用的 API，再深入分析 Windows 内核中的访问检查实现，说明系统如何结合安全描述符和令牌对象中的不同信息，计算出最终授予的访问权限。在此过程中，我们还会使用 PowerShell 编写一个基本的访问检查实现，以便观察整个过程。

### 补充原理：从访问请求到授予访问掩码

一次资源访问涉及至少三个独立的输入：主体的有效安全上下文、资源的安全描述符和本次操作请求的访问掩码。把访问检查理解为“查看用户是否是管理员”会忽略其中的大部分条件。

![有效令牌的选择与对象访问检查](./image/diagrams/effective-token-access-check.svg)

*补充示意图：通常根据请求线程是否进行适用的身份模拟确定有效安全上下文，再结合资源的安全规则与请求访问掩码进行访问检查。图中为常规用户态资源访问的逻辑模型，特殊 API、对象类型和内核路径可能具有其他约束。*

**有效令牌（Effective Token）**

在典型场景中，没有模拟上下文的线程以进程主令牌作为访问身份；正在进行适用模拟的线程则可以使用相应模拟令牌。服务进程的账户身份与某个请求线程所代表的客户端身份可能不同。模拟级别也会限制能够执行的操作，不能只判断线程是否存在一个令牌句柄。

令牌中的组 SID 还带有属性。某个组的 SID 出现在令牌中，不代表所有相关允许 ACE 都会生效。例如：

| SID 属性状态 | 对普通 DACL 检查的影响 |
| --- | --- |
| Enabled | 参与适用的允许与拒绝 ACE 匹配 |
| Disabled（普通禁用组） | 通常不参与普通组的 ACE 匹配 |
| Deny-only | 可以匹配拒绝 ACE，但不能用于匹配允许 ACE |

令牌还可能具有特权、完整性级别、限制 SID 或其他安全属性。组成员身份只是授权判断的一部分。

**访问掩码（Access Mask）**

访问掩码以位标志表示请求或授予的访问权。对象类型决定低位的具体含义，例如文件与注册表键支持的操作并不相同。标准访问权描述删除对象、读取部分安全描述符等通用操作；GENERIC_READ 等通用访问权则需要按照对象类型映射到实际访问权组合。

因此，“能读取文件”与“能读取文件的安全描述符”不是同一个权限。打开资源时所请求的操作范围，也是为什么同一个用户对同一个文件提出只读请求可能成功，而要求同时读取和写入的请求可能失败。

**一次普通 DACL 判断的例子**

假设某个文件的 DACL 依次包含以下 ACE，且不存在其他影响本次请求的访问限制、所有者授权或特权例外。Alice 的有效令牌包含已启用的 Readers 和 Interns 两个组。

| ACE 顺序 | 规则 |
| --- | --- |
| 1 | 拒绝 Interns 写入文件数据 |
| 2 | 允许 Readers 读取文件数据 |
| 3 | 允许 Editors 写入文件数据 |

当 Alice 仅请求读取文件数据时，第一条 ACE 所拒绝的权利不属于本次请求；第二条 ACE 可以满足读取请求。当 Alice 同时请求读取和写入时，第一条 ACE 涉及尚未授予的写入权限，因此此次普通访问检查失败。访问检查的结果取决于请求掩码以及 ACE 的顺序和适用性，而不是简单将所有组权限相加。

这也是为什么不能将“拒绝永远比允许优先”当成任意 DACL 排列都成立的规则。系统依照实际 ACE 顺序处理；规范排序的 DACL 会使适用的显式拒绝 ACE 优先于相应显式允许 ACE，而继承 ACE 也有自身的排序规则。

**句柄授权与后续操作**

对象打开时，适用的访问检查决定获授的访问掩码。随后使用该句柄执行操作时，系统通常检查句柄是否具备所需的已授权权利，并执行操作本身要求的其他检查。修改账户组或对象 DACL 不意味着所有既有句柄会自动按照新配置重新授权。实际对象实现可能施加额外检查，因此不能将这一概念性模型理解为所有资源都只有一次检查。

参考：[How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object)、[SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token)、[Access Mask](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask)、[Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control)、[Impersonation Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/impersonation-tokens)。

### 执行访问检查

当调用者尝试打开某项资源时，内核会根据调用者的身份执行访问检查。具体使用哪个 API，取决于访问检查是在内核模式还是用户模式下发起的。下面先介绍内核模式使用的 API。

#### 内核模式访问检查

内核通过 `SeAccessCheck` API 执行访问检查。该 API 接受以下参数：

**安全描述符**：用于检查的安全描述符，必须包含所有者 SID 和组 SID。

**安全主体上下文**：调用者的主令牌以及可能存在的模拟令牌。

**期望访问权限**：调用者请求的访问掩码。

**访问模式**：调用者的访问模式，可以是 `UserMode` 或 `KernelMode`。

**通用映射**：与资源类型对应的通用访问权限映射。

该 API 返回四项结果：

**授予的访问权限**：最终授予调用者的访问掩码。

**访问状态代码**：表示访问检查结果的 NT 状态代码。

**特权**：访问检查过程中使用的特权。

**成功标志**：一个布尔值，表示访问检查是否成功。

如果访问检查成功，API 会将授予的访问掩码设置为调用者请求的访问掩码，将成功标志设为 `TRUE`，并将访问状态代码设为 `STATUS_SUCCESS`。如果请求的访问掩码中有任何一位未被授予，则授予的访问掩码会被设为 0，成功标志设为 `FALSE`，访问状态代码设为 `STATUS_ACCESS_DENIED`。

你可能会疑惑：既然只有请求的所有访问权限都获得授予，访问检查才算成功，那么 API 为什么还要返回授予的访问掩码？这是因为该 API 还支持 `MaximumAllowed` 访问掩码位。调用者可以在期望访问参数中设置该位。如果设置了该位，并且访问检查至少授予了一项权限，API 就会返回 `STATUS_SUCCESS`，同时将授予的访问掩码设置为当前主体能够获得的最大访问权限。

安全主体上下文参数是指向 `SECURITY_SUBJECT_CONTEXT` 结构的指针。该结构包含调用者的主令牌，以及调用者线程可能使用的模拟令牌。通常，内核代码会调用 `SeCaptureSubjectContext` API 初始化该结构，并捕获当前调用者所需的令牌。如果捕获到模拟令牌，该令牌必须至少处于模拟（Impersonation）级别；否则，API 会失败，并将访问状态代码设置为 `STATUS_BAD_IMPERSONATION_LEVEL`。

请注意，调用 `SeAccessCheck` 的线程不一定就是最初请求打开资源的线程。例如，内核可能将检查工作委派给系统进程中的后台线程。为了确保访问检查使用正确的身份，内核可以先从原始线程捕获主体上下文，再将该上下文传递给实际调用 `SeAccessCheck` 的线程。

##### 访问模式

访问模式参数有两个可能值：`UserMode` 和 `KernelMode`。

如果该参数为 `UserMode`，内核会正常执行访问检查；如果参数为 `KernelMode`，内核则会禁用访问检查。为什么内核需要在不执行访问检查的情况下调用 `SeAccessCheck`？通常，内核代码并不会主动将该参数设置为 `KernelMode`。更常见的情况是，该参数直接取自调用线程的 `PreviousMode` 字段。这个字段保存在内核线程对象中。当用户模式应用程序调用系统调用时，`PreviousMode` 会被设置为 `UserMode`，并传递给需要访问模式参数的内核 API。

因此，在通常情况下，内核仍会执行访问检查。图 7-1 展示了用户模式应用程序调用 `NtCreateMutant` 系统调用时的过程。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure7-1.webp)

图 7-1：调用 `NtCreateMutant` 系统调用时线程的 `PreviousMode` 值

虽然图 7-1 中调用 `SeAccessCheck` 的线程正在执行内核代码，但它的 `PreviousMode` 仍然反映了最初的调用来自用户模式。因此，传递给 `SeAccessCheck` 的 `AccessMode` 参数仍然是 `UserMode`，内核也就会执行访问检查。

将线程的 `PreviousMode` 从 `UserMode` 切换为 `KernelMode`，最常见的方式是内核代码通过系统调用的 `Zw` 形式发起调用，例如 `ZwCreateMutant`。发生这种调用时，系统调用分发机制会识别出调用来自内核，并将 `PreviousMode` 设置为 `KernelMode`。图 7-2 展示了这一变化过程。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure7-2.webp)

图 7-2：调用 `ZwCreateMutant` 后，线程的 `PreviousMode` 被设置为 `KernelMode`

在图 7-2 中，用户模式应用程序调用一个假设的内核系统调用 `NtSomeOtherCall`，而该系统调用内部又调用 `ZwCreateMutant`。`NtSomeOtherCall` 中的代码最初是在 `PreviousMode` 为 `UserMode` 的情况下运行的。但当它调用 `ZwCreateMutant` 时，系统调用期间的模式会变为 `KernelMode`。

在这个例子中，`ZwCreateMutant` 会调用 `SeAccessCheck`，判断调用者是否有权访问 Mutant 对象。由于此时传入的 `AccessMode` 是 `KernelMode`，访问检查就会被禁用。

如果假设的 `NtSomeOtherCall` 允许用户模式应用程序控制 Mutant 对象的创建位置，这种行为就可能造成安全问题。访问检查一旦被禁用，用户就可能在自己通常无权访问的位置创建或修改 Mutant 对象。

##### 内存指针检查

访问模式参数还有另一项用途：当参数设置为 `UserMode` 时，内核会检查传递给内核 API 的指针，确保这些指针没有指向内核内存。这项检查十分重要，可以防止用户模式应用程序诱使内核 API 读取或写入其本来无权访问的内核内存。

当访问模式设置为 `KernelMode` 时，除了访问检查之外，这些指针检查也会被禁用。因此，内核代码可能只想绕过指针检查，却意外地同时关闭了访问检查，从而引入安全问题。

调用者如何分别控制这两类检查，取决于所使用的内核 API。有些 API 允许分别指定用于指针检查和访问检查的两个 `AccessMode` 值。更常见的方式是通过参数标志控制。例如，系统调用接收的 `OBJECT_ATTRIBUTES` 结构中包含一个名为 `ForceAccessCheck` 的标志。设置该标志可以在禁用指针检查的同时，继续执行访问检查。

分析内核驱动程序时，应特别留意没有设置 `ForceAccessCheck` 标志的 `Zw` API 调用。如果非管理员用户能够控制传入的对象管理器路径，就可能存在安全漏洞。

例如，CVE-2020-17136 影响了 Microsoft OneDrive 远程文件系统的内核驱动程序。问题在于，驱动程序向 Explorer shell 暴露的 API 在创建云文件时没有设置 `ForceAccessCheck` 标志。因此，调用该驱动程序 API 的用户可以在文件系统中的任意位置创建文件，进而获得管理员权限。

#### 用户模式访问检查

为了支持用户模式应用程序，内核通过 `NtAccessCheck` 系统调用公开访问检查功能。该系统调用使用与 `SeAccessCheck` 相同的访问检查算法，但会针对用户模式调用者的使用方式进行调整。

该系统调用接受以下参数：

**安全描述符**：用于检查的安全描述符，必须包含所有者 SID 和组 SID。

**客户端令牌**：调用者模拟令牌的句柄。

**所需访问权限**：调用者请求的访问掩码。

**通用映射**：与资源类型对应的通用访问权限映射。

该 API 返回四项结果：

**授予的访问权限**：最终授予调用者的访问掩码。

**访问状态代码**：表示访问检查结果的 NT 状态代码。

**特权**：访问检查过程中使用的特权。

**NT 成功状态码**：单独表示系统调用本身是否成功的 NT 状态代码。

与内核 API 相比，用户模式系统调用省略了部分参数。例如，调用者不需要指定访问模式，因为系统会自动将其设置为调用者当前的模式；对于用户模式调用者，这个值就是 `UserMode`。

此外，调用者的身份不再通过主体上下文传递，而是通过模拟令牌句柄传递。该句柄必须具有查询访问权限，才能用于访问检查。如果要针对主令牌执行访问检查，则需要先将主令牌复制为模拟令牌。

用户模式下使用的模拟令牌还可以处于较低的标识（Identification）级别。这是因为该系统调用也用于检查其他调用者的访问权限，而调用者可能只授予了标识级别的令牌访问权限。系统调用必须能够处理这种情况。

与内核 API 返回布尔成功标志不同，用户模式系统调用还会返回一个额外的 NT 状态码，用于表示传入参数是否存在问题。例如，如果安全描述符没有同时设置所有者 SID 和组 SID，系统调用就会返回 `STATUS_INVALID_SECURITY_DESCR`。

#### Get-NtGrantedAccess PowerShell 命令

可以使用 `NtAccessCheck` 系统调用，根据安全描述符和访问令牌计算调用者能够获得的访问权限。PowerShell 模块通过 `Get-NtGrantedAccess` 命令封装了对 `NtAccessCheck` 的调用，如代码清单 7-1 所示。

~~~
❶ PS> $sd = New-NtSecurityDescriptor -EffectiveToken -Type Mutant
PS> Format-NtSecurityDescriptor $sd -Summary
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL>
GRAPHITE\user: (Allowed)(None)(Full Access)
NT AUTHORITY\SYSTEM: (Allowed)(None)(Full Access)
NT AUTHORITY\LogonSessionId_0_795805: (Allowed)(None)(ModifyState|...)

❷ PS> Get-NtGrantedAccess $sd -AsString
Full Access

❸ PS> Get-NtGrantedAccess $sd -Access ModifyState -AsString
ModifyState

❹ PS> Clear-NtSecurityDescriptorDacl $sd
PS> Format-NtSecurityDescriptor $sd -Summary
<Owner> : GRAPHITE\user
<Group> : GRAPHITE\None
<DACL> - <EMPTY>

PS> Get-NtGrantedAccess $sd -AsString
❺ ReadControl|WriteDac
~~~

*代码清单 7-1：确定调用者获得的访问权限*

首先，使用 `EffectiveToken` 参数创建一个默认安全描述符❶，然后格式化该描述符，确认其内容符合预期。简单来说，系统调用会检查安全描述符的 DACL，查找其中是否存在适用于令牌中某个 SID 的允许 ACE。如果找到，就会根据该 ACE 授予相应的访问掩码。由于 DACL 中的第一个 ACE 已向当前用户 SID 授予完全访问权限，因此我们预期访问检查也会返回完全访问权限。

接着，将该安全描述符传递给 `Get-NtGrantedAccess`❷。这里没有指定显式令牌，所以命令会使用当前有效令牌。我们也没有指定具体的访问掩码，因此命令会检查 `MaximumAllowed`，并将结果转换为字符串。结果如预期一样，是完全访问权限。

然后，测试在提供明确访问掩码时，`Get-NtGrantedAccess` 如何使用 `Access` 参数❸。命令会根据安全描述符的类型计算对应的访问掩码枚举，因此可以指定该类型专用的访问权限。本例请求检查 `ModifyState`，所以结果只包含这一项权限。例如，如果要打开 Mutant 对象的句柄，返回的访问掩码就只会授予 `ModifyState`。

最后，为了测试访问被拒绝时的行为，我们从 DACL 中移除所有 ACE❹。按预期，没有允许 ACE 时，调用者不应获得任何由 DACL 授予的访问权限。然而，再次运行 `Get-NtGrantedAccess` 后，结果却包含 `ReadControl` 和 `WriteDac`，而不是空结果❺。

要理解为什么在 DACL 为空的情况下仍然获得这两项权限，就需要深入分析访问检查过程的内部机制。下一节将对此进行解释。

##### 补充原理：访问检查各阶段如何衔接

访问检查并不是只遍历 DACL。为了理解后续代码，先把本章所讨论的主要阶段放在同一张图中：

![Windows 资源访问检查的主要阶段](./image/diagrams/access-check-stage-order.svg)

*补充示意图：展示本章教学模型中的主要处理阶段与输入关系。具体系统调用、资源管理器和 MAXIMUM_ALLOWED 请求可能存在额外分支或实现差异。*

1. **强制访问检查**：先评估进程信任标签、访问过滤器和完整性级别等限制。这些检查只会缩小可授予的访问范围，不会因为 DACL 允许而放宽限制。
2. **令牌访问检查**：检查请求是否需要 SeSecurityPrivilege 或 SeTakeOwnershipPrivilege，并判断令牌是否满足所有者身份条件。若 DACL 中存在 OWNER RIGHTS ACE，则默认所有者隐含权限由该 ACE 的规则取代。
3. **自主访问检查**：遍历 DACL，根据 ACE 顺序、SID 匹配、拒绝/允许条件及对象类型信息，判断剩余请求权限是否得到满足。
4. **中央访问策略检查**：当资源安全描述符关联了中央访问策略时，再评估适用的 CAP 规则。每条适用规则都进一步限制资源本地 DACL 已授予的权限；暂存规则只用于审计比较。

这里的“阶段顺序”用于帮助理解本章的 Get-PSGrantedAccess 教学实现，不应误读为所有 Windows 资源管理器都调用同一段代码或采用完全相同的内部函数边界。Microsoft 的 MS-DTYP 访问检查伪代码同样区分特权、所有者、DACL、MIC 与 CAP 等判定，但具体系统组件还可能执行额外检查。


#### 定义访问检查函数

该模块导出一个用于执行访问检查的顶层函数 `Get-PSGrantedAccess`，如 代码清单 7-2 所示。


```
function Get-PSGrantedAccess {
    param(
        $Token = (Get-NtToken -Effective -Pseudo),
        $SecurityDescriptor,
        $GenericMapping,
        $DesiredAccess
    )

  ❶ $context = @{
        Token = $Token
        SecurityDescriptor = $SecurityDescriptor
        GenericMapping = $GenericMapping
        DesiredAccess = Get-NtAccessMask $DesiredAccess
        RemainingAccess = Get-NtAccessMask $DesiredAccess
        Privileges = @()
    }

    ## Test-MandatoryAccess defined below.
  ❷ if (!(Test-MandatoryAccess $context)) {
        return Get-AccessResult STATUS_ACCESS_DENIED
    }

    ## Resolve-TokenAccess is defined below.
    Resolve-TokenAccess $context
  ❸ if ((Test-NtAccessMask $context.RemainingAccess -Empty) -and
        !$context.Token.AppContainer) {
       ❹ return Get-AccessResult STATUS_SUCCESS $context.Privileges
$DesiredAccess
    }

  ❺ if (Test-NtAccessMask $context.RemainingAccess AccessSystemSecurity) {
        return Get-AccessResult STATUS_PRIVILEGE_NOT_HELD
    }

    Get-DiscretionaryAccess $context
  ❻ if (Test-NtAccessMask $context.RemainingAccess -Empty) {
        return Get-AccessResult STATUS_SUCCESS $context.Privileges
$DesiredAccess
    }

  ❼ return Get-AccessResult STATUS_ACCESS_DENIED
}
```


*代码清单 7-2：顶层访问检查函数*

该函数接受本章前面定义的四个参数：令牌、安全描述符、类型的通用映射以及所需访问权限。如果调用者未指定令牌，我们将使用其有效令牌进行后续的访问检查。

函数首先构建一个表示访问检查过程当前状态的上下文 ❶。此处最重要的属性是 `RemainingAccess`。我们最初将此属性设置为 `DesiredAccess` 参数，然后在访问检查过程中，随着权限获得，逐步从该属性中移除相应位。

函数的其余部分遵循 图 7-3 中的流程图。首先执行强制访问检查 ❷。我们将在下一节描述此检查的作用。如果检查失败，则函数以 `STATUS_ACCESS_DENIED` 结束。为简化代码，完整脚本定义了一个辅助函数 `Get-AccessResult` 来构建访问检查的结果。代码清单 7-3 展示了此函数的定义。

![访问检查过程的总体流程](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure7-3.webp)

图 7-3：访问检查过程的主要阶段。




```
function Get-AccessResult {
    param(
        $Status,
        $Privileges = @(),
        $GrantedAccess = 0
    )

    $props = @{
        Status = Get-NtStatus -Name $Status -PassStatus
        GrantedAccess = $GrantedAccess
        Privileges = $Privileges
    }
    return [PSCustomObject]$props
}
```


*代码清单 7-3：实现 Get-AccessResult 辅助函数*

接下来，令牌访问检查更新上下文中的 `RemainingAccess` 属性 ❸。如果 `RemainingAccess` 变为空，普通令牌可以直接返回 `STATUS_SUCCESS` ❹。**但如果令牌属于 AppContainer，不能在这里提前返回**：即使特权或所有者检查已经满足了普通身份一侧的请求，仍必须进入 DACL 阶段，验证包 SID 或能力 SID 是否也获得了相应授权。若此处提前返回，就会绕过 LowBox 的第二主体检查。如果剩余掩码非空，则继续检查：如果调用者请求了 `AccessSystemSecurity` 但令牌未授予该权限，则此检查失败 ❺。

最后，执行自主访问检查。与令牌访问检查一样，我们检查 `RemainingAccess` 属性：如果为空，则调用者已获得其请求的所有访问权限 ❻；否则，拒绝访问 ❼。有了上述概述，让我们逐一深入探讨每项检查的细节。

#### 执行强制访问检查

Windows Vista 引入了强制完整性控制（Mandatory Integrity Control，MIC），通过比较访问令牌的完整性级别与对象安全描述符中的 Mandatory Label ACE，实施基于完整性级别的访问限制。MIC 属于强制访问控制（Mandatory Access Control，MAC）：它依据系统策略限制访问请求，不负责授予 DACL 权限。若请求违反适用的强制策略，访问检查会以 `STATUS_ACCESS_DENIED` 结束，不再进入后续 DACL 授权阶段。

现代 Windows 的强制访问检查还包括进程信任级别检查和访问过滤器检查。它们与 MIC 一样，都会在自主访问检查之前限制请求的最大访问范围。代码清单 7-4 将这三项检查封装在 `Test-MandatoryAccess` 函数中，供代码清单 7-2 调用。




```
function Test-MandatoryAccess {
    param($Context)

    ## Test-ProcessTrustLevel is defined below.
    if (!(Test-ProcessTrustLevel $Context)) {
        return $false
    }

    ## Test-AccessFilter is defined below.
    if (!(Test-AccessFilter $Context)) {
        return $false
    }

    ## Test-MandatoryIntegrityLevel is defined below.
    if (!(Test-MandatoryIntegrityLevel $Context)) {
        return $false
    }

    return $true
}
```


*代码清单 7-4：实现Test-MandatoryAccess函数*

该函数依次执行 `Test-ProcessTrustLevel`、`Test-AccessFilter` 和 `Test-MandatoryIntegrityLevel`。任一检查未满足请求的访问掩码，函数便返回失败，整个访问检查以 `STATUS_ACCESS_DENIED` 结束。下面分别说明三项检查的判定依据。

##### 进程信任级别检查

Windows Vista 引入了受保护进程（Protected Process），用于限制对受保护进程及其资源的访问。该机制最初用于保护受数字版权管理的媒体内容，后来扩展为保护反恶意软件服务等安全关键组件。Windows 还引入不同的进程保护级别，以区分受保护进程及受保护反恶意软件进程等主体。

受保护进程的访问令牌包含进程信任级别 SID（Process Trust Level SID），该 SID 由进程的保护级别决定。访问检查将令牌中的信任级别 SID 与安全描述符 SACL 中的 Process Trust Label ACE 进行比较，以确定调用进程是否达到对象要求的信任级别。

当一个信任级别 SID 的保护级别不低于另一个 SID 时，前者支配（Dominate）后者。Windows 提供 `RtlSidDominatesForTrust` 执行比较；NtObjectManager 的 `Compare-NtSid -Dominates` 参数也可完成相同判断。代码清单 7-5 将进程信任标签 ACE 的检查过程转换为 PowerShell。




```
function Test-ProcessTrustLevel {
    param($Context)

  ❶ $trust_level = Get-NtTokenSid $Context.Token -TrustLevel
    if ($null -eq $trust_level) {
        $trust_level = Get-NtSid -TrustType None -TrustLevel None
    }

  ❷ $access = Get-NtAccessMask 0xFFFFFFFF
    $sacl = Get-NtSecurityDescriptorSacl $Context.SecurityDescriptor
    foreach($ace in $sacl) {
      ❸ if (!$ace.IsProcessTrustLabelAce -or $ace.IsInheritOnly) {
            continue
        }

      ❹ if (!(Compare-NtSid $trust_level $ace.Sid -Dominates)) {
            $access = Get-NtAccessMask $ace
        }
        break
    }

    $access = Grant-NtAccessMask $access AccessSystemSecurity
  ❺ return Test-NtAccessMask $access $Context.RemainingAccess -All
}
```


*代码清单 7-5：进程信任级别检查算法*

要检查进程信任级别，我们需要查询当前令牌的SID❶。如果令牌没有信任级别SID，则我们定义最低可能的SID。接下来，我们将访问掩码初始化为所有位均设置❷。

随后遍历 SACL，查找适用于当前对象的 Process Trust Label ACE，并跳过带有 `InheritOnly` 标志的 ACE❸。找到该 ACE 后，将令牌的信任级别 SID 与 ACE 中的信任级别 SID 比较❹。如果令牌 SID 不支配 ACE SID，表示调用进程的保护级别低于对象要求，函数便将允许访问掩码限制为 ACE 指定的掩码。

最后，将限制后的访问掩码与 `RemainingAccess` 比较❺。只有请求中的所有访问位都包含在允许掩码中，进程信任级别检查才会通过。该实现还会将 `AccessSystemSecurity` 加入允许掩码，以保留该访问权在此检查阶段的特殊处理。

让我们测试进程信任标签ACE的行为。我们不创建新的受保护进程，而是使用匿名用户令牌的进程信任级别SID进行访问检查。为了简化测试，我们将定义一个可重用的辅助函数。这个在代码清单 7-6中的函数将创建一个默认安全描述符，授予当前用户和匿名用户访问权限。每当我们需要测试的安全描述符时，我们可以调用此函数并使用返回的值。




```
PS> function New-BaseSD {
    $owner = Get-NtSid -KnownSid LocalSystem
    $sd = New-NtSecurityDescriptor -Owner $owner -Group $owner -Type Mutant
    Add-NtSecurityDescriptorAce $sd -KnownSid Anonymous -Access GenericAll
    $sid = Get-NtSid
    Add-NtSecurityDescriptorAce $sd -Sid $sid -Access GenericAll
    Set-NtSecurityDescriptorIntegrityLevel $sd Untrusted
    Edit-NtSecurityDescriptor $sd -MapGeneric
    return $sd
}
```


*代码清单 7-6：定义用于测试的辅助函数*

New-BaseSD函数创建一个基本安全描述符，其所有者和组设置为*SYSTEM*用户。然后它为匿名用户和当前用户SID添加一个允许ACE，授予他们完全访问权限。它还将强制标签设置为不可信完整性级别（您将在本章稍后的“强制完整性级别检查”一节中了解完整性级别的重要性）。最后，它将任何通用访问映射为Mutant类型特定访问。现在让我们测试进程信任标签，如代码清单 7-7所示。




```
❶ PS> $sd = New-BaseSD
PS> $trust_sid = Get-NtSid -TrustType ProtectedLight -TrustLevel Windows
PS> Add-NtSecurityDescriptorAce $sd -Type ProcessTrustLabel 
-Access ModifyState -Sid $trust_sid
PS> Get-NtGrantedAccess $sd -AsString
❷ ModifyState

❸ PS> $token = Get-NtToken -Anonymous
PS> $anon_trust_sid = Get-NtTokenSid -Token $token -TrustLevel
PS> Compare-NtSid $anon_trust_sid $trust_sid -Dominates
❹ True
PS> Get-NtGrantedAccess $sd -Token $token -AsString
❺ Full Access
```


*代码清单 7-7：测试进程信任标签ACE*

首先创建基础安全描述符，并添加 Process Trust Label ACE，将其访问掩码设置为 `ModifyState`❶。该标签限制未达到指定信任级别的令牌。使用当前有效令牌执行访问检查时，结果仅包含 `ModifyState`❷，说明进程信任标签已将最大授予权限限制为 ACE 指定的掩码。

接下来，获取匿名用户令牌并查询其进程信任级别 SID，再与安全描述符中的标签 SID 比较❸。`Compare-NtSid -Dominates` 返回 `True`❹，表示匿名令牌的信任级别 SID 支配该标签 SID。再次执行访问检查，匿名令牌获得完全访问权限❺，说明该令牌满足进程信任标签的信任级别要求。

进程信任标签检查还会考虑线程模拟令牌与进程主令牌之间的信任级别关系。用户模式的 `NtAccessCheck` 接收一个令牌句柄；内核中的 `SeAccessCheck` 则能够同时获得主令牌和模拟令牌，并在检查进程信任标签时采用两者中较低的信任级别。因此，线程模拟一个信任级别较高的令牌，并不会提升原进程的有效信任级别。

设置或修改 Process Trust Label ACE 时，Windows 还会执行额外的信任级别检查。调用者需要具备修改 DACL 所需的 `WriteDac` 权限，并且其有效进程信任级别必须满足该标签的信任要求。该机制限制低信任级别主体任意更改或移除进程信任标签。Windows 可利用这一保护验证特定文件是否由符合要求的受保护进程创建或修改。

##### 访问过滤器 ACE

第二项强制检查由 Access Filter ACE 实现。它使用条件表达式决定是否应用 ACE 中的限制性访问掩码：表达式求值为 `False` 时，将 ACE 的访问掩码与当前允许掩码进行按位 AND，进一步限制最大授予权限；表达式求值为 `True` 时，该 ACE 不对访问掩码施加限制。

SACL 可以包含多条 Access Filter ACE。每条条件表达式求值为 `False` 时，都会进一步收窄允许访问掩码；多条限制通过按位 AND 叠加。例如，一条过滤器不施加限制，另一条过滤器将允许掩码限制为 `GenericRead`，最终最大访问权限便受 `GenericRead` 约束。代码清单 7-8 展示了这一计算过程。

```
function Test-AccessFilter {
    param($Context)

    $access = Get-NtAccessMask 0xFFFFFFFF
    $sacl = Get-NtSecurityDescriptorSacl $Context.SecurityDescriptor
    foreach($ace in $sacl) {
        if (!$ace.IsAccessFilterAce -or $ace.IsInheritOnly) {
            continue
        }
      ❶ if (!(Test-NtAceCondition $ace -Token $Context.Token)) {
          ❷ $access = $access -band $ace.Mask
        }
    }

    $access = Grant-NtAccessMask $access AccessSystemSecurity
  ❸ return Test-NtAccessMask $access $Context.RemainingAccess -All
}
```

*代码清单 7-8：访问过滤器检查算法*

此算法类似于我们为检查进程信任级别而实现的算法。唯一的区别是我们检查的是条件表达式，而不是 SID ❶。该函数支持多个访问过滤器 ACE；对于每个匹配的 ACE，访问掩码与最终访问掩码进行按位 AND 运算，最终访问掩码初始时所有位均设置为 1 ❷。由于掩码进行 AND 运算，每个 ACE 只能移除访问权限，而不能添加访问权限。检查完所有 ACE 后，我们检查剩余的访问权限以确定检查是成功还是失败 ❸。

在 代码清单 7-9 中，我们测试访问过滤器算法的行为，以确保其按预期工作。

```
PS> $sd = New-BaseSD
❶ PS> Add-NtSecurityDescriptorAce $sd -Type AccessFilter -KnownSid World
-Access ModifyState -Condition "Exists TSA://ProcUnique" -MapGeneric
PS> Format-NtSecurityDescriptor $sd -Summary -SecurityInformation AccessFilter
<Access Filters>
Everyone: (AccessFilter)(None)(ModifyState)(Exists TSA://ProcUnique)

❷ PS> Show-NtTokenEffective -SecurityAttributes
SECURITY ATTRIBUTES
-------------------
Name             Flags                  ValueType Values
----             -----                  --------- ------
TSA://ProcUnique NonInheritable, Unique UInt64    {187, 365588953}

PS> Get-NtGrantedAccess $sd -AsString
❸ Full Access

PS> Use-NtObject($token = Get-NtToken -Anonymous) {
    Get-NtGrantedAccess $sd -Token $token -AsString
}
❹ ModifyState
```

*代码清单 7-9：测试访问过滤器 ACE*

我们向安全描述符添加访问过滤器 ACE，条件表达式为 `"Exists TSA://ProcUnique"` ❶。该表达式检查令牌中是否存在 `TSA://ProcUnique` 安全属性。对于普通用户，此检查应始终返回 `True`；但是，该属性在匿名用户的令牌中不存在。我们将掩码设置为 `ModifyState`，并将 SID 设置为 `Everyone` 组。请注意，SID 不会被验证，因此它可以具有任何值，但使用 `Everyone` 组是惯例。

我们可以使用 `Show-NtTokenEffective` 检查当前有效令牌的安全属性 ❷。获取有效令牌的最大访问权限结果为完全访问权限 ❸，这意味着访问过滤器检查通过且未限制访问。然而，当我们使用匿名用户的令牌重复此操作时，访问过滤器检查失败，访问权限被限制为仅 `ModifyState` ❹。

要设置访问过滤器，您只需要 `WriteDac` 访问权限。那么，如何防止用户移除过滤器呢？显然，访问过滤器本身不应授予 `WriteDac` 访问权限，但如果它确实授予了，您可以将任何更改限制在受保护的进程信任级别内。为此，将 ACE 的 SID 设置为进程信任级别 SID，并设置 `TrustProtected` ACE 标志。这样，具有较低进程信任级别的调用者将无法移除或修改访问过滤器 ACE。

##### 强制完整性控制检查

强制完整性控制（Mandatory Integrity Control，MIC）通过安全描述符 SACL 中的强制标签 ACE（Mandatory Label ACE）实施。ACE 的 SID 表示对象的完整性级别，访问掩码则记录 `NoReadUp`、`NoWriteUp` 和 `NoExecuteUp` 等策略。访问检查根据对象类型的 Generic Mapping，将这些策略转换为具体访问权，从而判断当前请求是否违反完整性策略。

MIC 将令牌的完整性级别与对象的完整性级别进行比较。当令牌级别等于或高于对象级别时，完整性级别比较不会施加向上访问限制，访问请求继续由其他授权阶段判定。当令牌级别低于对象级别时，系统根据 Mandatory Label ACE 中的策略限制相应访问权。例如，`NoWriteUp` 阻止低完整性主体向高完整性对象写入；`NoReadUp` 和 `NoExecuteUp` 分别限制向上读取和执行。请求包含被策略禁止的访问权时，检查返回 `STATUS_ACCESS_DENIED`。

完整性级别 SID 的比较依据其最后一个 RID。系统分别取得令牌 SID 和对象标签 SID 的完整性 RID，并比较数值大小。令牌的 RID 大于或等于对象的 RID 时，令牌完整性级别支配对象；低于对象时，则需要继续执行强制策略检查。

强制策略需要转换为对象类型对应的访问掩码。由于不同对象类型的 Generic Mapping 不同，同一个通用权限可能映射为不同的具体访问位。本例使用 `Get-NtAccessMask`，并传入对象类型的 `GenericMapping`，将 Mandatory Label ACE 中的策略转换为可与请求掩码比较的访问权。

在代码清单 7-10中，我们实现了强制完整性级别检查。




```
function Test-MandatoryIntegrityLevel {
    param($Context)

    $token = $Context.Token
    $sd = $Context.SecurityDescriptor
    $mapping = $Context.GenericMapping

  ❶ $policy = Get-NtTokenMandatoryPolicy -Token $token
    if (($policy -band "NoWriteUp") -eq 0) {
        return $true
    }

    if ($sd.HasMandatoryLabelAce) {
        $ace = $sd.GetMandatoryLabel()
        $sd_il_sid = $ace.Sid
      ❷ $access = Get-NtAccessMask $ace.Mask -GenericMapping $mapping
    } else {
      ❸ $sd_il_sid = Get-NtSid -IntegrityLevel Medium
        $access = Get-NtAccessMask -MandatoryLabelPolicy NoWriteUp
-GenericMapping $mapping
    }

  ❹ if (Test-NtTokenPrivilege -Token $token SeRelabelPrivilege) {
        $access = Grant-NtAccessMask $access WriteOwner
    }

  ❺ $il_sid = Get-NtTokenSid -Token $token -Integrity
    if (Compare-NtSid $il_sid $sd_il_sid -Dominates) {
        return $true
    }

    return Test-NtAccessMask $access $Context.RemainingAccess -All
}
```


*代码清单 7-10：强制完整性级别检查算法*

首先读取令牌的 Mandatory Policy❶，并检查其中是否启用了 `NoWriteUp`。如果令牌策略未启用该标志，本示例便不执行后续的完整性级别限制并返回 `True`。修改令牌的 Mandatory Policy 需要 `SeTcbPrivilege`，因此正常系统令牌通常保留 `NoWriteUp`。

随后读取对象的 Mandatory Label ACE。如果 ACE 存在，就取得其完整性级别 SID，并通过 `Get-NtAccessMask` 将 ACE 的策略掩码转换为对象类型对应的访问掩码❷。如果安全描述符没有 Mandatory Label ACE，Windows 按默认的 Medium 完整性级别和 `NoWriteUp` 策略处理❸。

如果令牌启用了 `SeRelabelPrivilege`，示例就会将 `WriteOwner` 加入 MIC 检查的允许访问掩码❹。这项处理专门支持对象强制完整性标签的修改：调用者据此通过完整性级别检查，随后由安全描述符设置操作验证并完成 Mandatory Label 的更新。

接着查询令牌的完整性级别 SID，并与对象标签 SID 比较❺。如果令牌 SID 支配对象 SID，MIC 阶段通过，剩余请求交由后续访问检查阶段处理。如果令牌完整性级别较低，则必须确认转换后的策略访问掩码包含 `RemainingAccess` 中的全部请求位，MIC 检查才会通过。与进程信任级别和访问过滤器检查不同，本例不会在此处单独向允许掩码加入 `AccessSystemSecurity`；`NoWriteUp` 对应的访问限制由对象类型的 Generic Mapping 决定。

让我们在真实访问检查过程中验证强制完整性级别检查的行为（代码清单 7-11）。




```
PS> $sd = New-BaseSD
PS> Format-NtSecurityDescriptor $sd -SecurityInformation Label -Summary
<Mandatory Label>
❶ Mandatory Label\Untrusted Mandatory Level: (MandatoryLabel)(None)(NoWriteUp)

PS> Use-NtObject($token = Get-NtToken -Anonymous) {
    Format-NtToken $token -Integrity
    Get-NtGrantedAccess $sd -Token $token -AsString
}
INTEGRITY LEVEL
---------------
❷ Untrusted
Full Access

❸ PS> Remove-NtSecurityDescriptorIntegrityLevel $sd
PS> Use-NtObject($token = Get-NtToken -Anonymous) {
    Get-NtGrantedAccess $sd -Token $token -AsString
}
❹ ModifyState|ReadControl|Synchronize
```


*代码清单 7-11：测试强制标签ACE*

首先创建安全描述符，并查看其 Mandatory Label❶。标签为 `Untrusted`，策略为 `NoWriteUp`。随后获取匿名令牌并检查其完整性级别❷；该令牌同样为 `Untrusted`。由于令牌与对象处于相同完整性级别，MIC 不会因 `NoWriteUp` 限制该请求，最终访问权限由 DACL 等其他检查决定，因此本例获得完全访问。

接下来移除安全描述符中的 Mandatory Label ACE❸。此时对象采用默认的 `Medium` 完整性级别，而匿名令牌仍为 `Untrusted`。重新执行访问检查后，结果为 `ModifyState|ReadControl|Synchronize`❹。对于 Mutant 对象，这些权限构成受 `NoWriteUp` 限制后保留的访问权；写入相关权限被 MIC 从最大允许掩码中排除。

至此，强制访问检查的三个组成部分已经介绍完毕：进程信任级别检查、访问过滤器检查和强制完整性级别检查。三者分别依据进程保护级别、条件表达式和完整性策略收窄请求的最大访问范围；最终是否授予访问，仍由后续授权检查共同决定。

#### 执行令牌访问检查

令牌访问检查（Token Access Check）是访问检查的第二个主要阶段。该阶段根据访问令牌中的特权和身份信息，处理可由令牌直接满足的访问请求。主要包括两项检查：令牌是否启用了能够满足特定访问权的特权，以及令牌中的启用 SID 是否与安全描述符的所有者 SID 匹配。

强制访问检查只会限制请求的最大访问范围；令牌访问检查则可以直接从 `RemainingAccess` 中移除已由特权或所有者规则满足的访问位。代码清单 7-12 展示了这一阶段的入口函数 `Resolve-TokenAccess`。

~~~
function Resolve-TokenAccess {
    param($Context)

    Resolve-TokenPrivilegeAccess $Context
    if (Test-NtAccessMask $Context.RemainingAccess -Empty) {
        return
    }
    return Resolve-TokenOwnerAccess $Context
}
~~~

*代码清单 7-12：令牌访问检查算法*

该阶段按顺序执行特权检查和所有者检查。首先调用 `Resolve-TokenPrivilegeAccess`，判断令牌是否启用了与请求访问权对应的特权，并从 `RemainingAccess` 中移除已满足的访问位。如果掩码已为空，表示请求中的所有访问权均已在此阶段得到满足，可以结束令牌访问检查。若仍有访问位待处理，则调用 `Resolve-TokenOwnerAccess`，根据令牌中的启用 SID 与安全描述符的所有者 SID 判断是否适用所有者隐含权限。

##### 特权检查

特权检查根据请求的访问掩码，判断令牌是否启用了能够满足该请求的特权。特权适用时，访问检查将对应访问位从 `RemainingAccess` 中移除，并记录本次使用的特权。代码清单 7-13 展示了本书用于说明这一过程的教学实现。按照 Windows 访问检查模型，`SeSecurityPrivilege` 用于满足 `ACCESS_SYSTEM_SECURITY` 请求，`SeTakeOwnershipPrivilege` 用于满足 `WRITE_OWNER` 请求；`SeRelabelPrivilege` 则在 MIC 阶段影响强制完整性检查的允许访问掩码。

~~~
function Resolve-TokenPrivilegeAccess {
    param($Context)

    $token = $Context.Token
    $access = $Context.RemainingAccess

  ❶ if ((Test-NtAccessMask $access AccessSystemSecurity) -and
        (Test-NtTokenPrivilege -Token $token SeSecurityPrivilege)) {
        $access = Revoke-NtAccessMask $access AccessSystemSecurity
        $Context.Privileges += "SeSecurityPrivilege"
    }

  ❷ if ((Test-NtAccessMask $access WriteOwner) -and
        (Test-NtTokenPrivilege -Token $token SeTakeOwnershipPrivilege)) {
        $access = Revoke-NtAccessMask $access WriteOwner
        $Context.Privileges += "SeTakeOwnershipPrivilege"
    }

  ❸ $Context.RemainingAccess = $access
}
~~~

*代码清单 7-13：令牌特权访问检查算法*

首先检查请求是否包含 `ACCESS_SYSTEM_SECURITY`。当令牌启用了 `SeSecurityPrivilege` 时，该特权满足此访问请求，算法便从 `RemainingAccess` 中移除 `ACCESS_SYSTEM_SECURITY`❶，并将使用的特权记录在上下文中，供最终访问检查结果返回。

接下来检查请求是否包含 `WRITE_OWNER`，以及令牌是否启用了 `SeTakeOwnershipPrivilege`❷。两项条件同时满足时，该特权便满足 `WRITE_OWNER` 请求，算法从 `RemainingAccess` 中移除该访问位。最后，将更新后的掩码写回上下文❸。

这两项特权在访问检查中的处理阶段不同。`SeTakeOwnershipPrivilege` 在令牌特权检查阶段满足 `WRITE_OWNER` 请求，并从 `RemainingAccess` 中移除该位。`SeRelabelPrivilege` 在强制完整性检查（MIC）阶段发挥作用：MIC 将 `WRITE_OWNER` 加入允许访问掩码，使对象强制完整性标签的修改请求通过完整性级别检查。

因此，`Get-NtGrantedAccess -Access WriteOwner` 展示的是普通 `WRITE_OWNER` 请求的访问检查结果；修改 Mandatory Label 则通过相应的安全描述符设置操作完成，该操作会按标签修改路径执行授权检查。

下面通过真实访问检查验证这一函数。请以管理员身份运行代码清单 7-14。

~~~
PS> $owner = Get-NtSid -KnownSid Null
❶ PS> $sd = New-NtSecurityDescriptor -Type Mutant -Owner $owner
-Group $owner -EmptyDacl
❷ PS> Enable-NtTokenPrivilege SeTakeOwnershipPrivilege
❸ PS> Get-NtGrantedAccess $sd -Access WriteOwner -PassResult
Status               Granted Access Privileges
------               -------------- ----------
❹ STATUS_SUCCESS       WriteOwner     SeTakeOwnershipPrivilege

❺ PS> Disable-NtTokenPrivilege SeTakeOwnershipPrivilege
PS> Get-NtGrantedAccess $sd -Access WriteOwner -PassResult
Status               Granted Access Privileges
------               -------------- ----------
❻ STATUS_ACCESS_DENIED None           NONE
~~~

*代码清单 7-14：测试令牌特权检查*

首先创建一个所有者为 Null SID、DACL 为空的 Mutant 安全描述符❶。该 DACL 不会授予当前令牌访问权限。随后启用 `SeTakeOwnershipPrivilege`❷，并请求 `WriteOwner`，通过 `PassResult` 显示完整检查结果❸。结果为 `STATUS_SUCCESS`，授予访问掩码包含 `WriteOwner`，`Privileges` 列记录了本次使用的 `SeTakeOwnershipPrivilege`❹。

为了确认这项权限确实来自特权检查，而不是其他访问控制规则，我们禁用 `SeTakeOwnershipPrivilege`❺，再次执行检查。这一次，访问检查返回 `STATUS_ACCESS_DENIED`，没有授予任何访问权限❻。

##### 所有者检查

所有者检查为对象所有者提供两项默认访问权：`READ_CONTROL` 和 `WRITE_DAC`。前者允许读取对象的安全描述符中受其控制的安全信息，后者允许修改 DACL。即使 DACL 没有显式授予这两项权限，符合所有者检查条件的令牌仍可通过所有者规则获得它们。

这项机制使对象所有者能够管理对象的自主访问控制列表。即使所有者误删了 DACL 中原有的允许 ACE，仍可凭借 `WRITE_DAC` 修改 DACL，恢复所需的访问权限。

所有者检查将安全描述符中的 Owner SID 与令牌中可用于允许匹配的启用 SID 进行比较。匹配范围包括用户 SID 和启用的组 SID，因此对象所有者既可以是用户，也可以是令牌中的某个启用组。代码清单 7-1 已经演示了这一行为；代码清单 7-15 给出 `Resolve-TokenOwnerAccess` 的实现。

~~~
function Resolve-TokenOwnerAccess {
    param($Context)

    $token = $Context.Token
    $sd = $Context.SecurityDescriptor
    $sd_owner = Get-NtSecurityDescriptorOwner $sd
  ❶ if (!(Test-NtTokenGroup -Token $token -Sid $sd_owner.Sid)) {
        return
    }

  ❷ $sids = Select-NtSecurityDescriptorAce $sd
-KnownSid OwnerRights -First -AclType Dacl
    if ($sids.Count -gt 0) {
        return
    }

    $access = $Context.RemainingAccess
  ❸ $Context.RemainingAccess = Revoke-NtAccessMask $access ReadControl,
WriteDac
}
~~~

*代码清单 7-15：令牌所有者访问检查算法*

首先，使用 `Test-NtTokenGroup` 检查安全描述符的所有者 SID 是否属于令牌中的已启用组❶。如果没有匹配项，就直接返回。如果找到匹配项，还需要检查 DACL 中是否存在包含 *OWNER RIGHTS* SID（S-1-3-4）的 ACE❷。

如果 DACL 中存在包含 *OWNER RIGHTS* SID（S-1-3-4）的 ACE，系统便以这些 ACE 中明确授予或拒绝的权限决定所有者的访问结果，不再自动添加默认的 `READ_CONTROL` 和 `WRITE_DAC`。只有所有者 SID 与令牌匹配，且 DACL 中不存在 *OWNER RIGHTS* ACE 时，函数才会从 `RemainingAccess` 中移除这两项访问位❸。

这里描述的是 Windows 通用安全描述符访问检查中的所有者隐含权限：Owner SID 与令牌中的用户或启用组 SID 匹配时，默认隐含授予 `READ_CONTROL` 和 `WRITE_DAC`；DACL 中出现适用的 `OWNER RIGHTS`（S-1-3-4）ACE 后，这两项隐含权限改由该 ACE 的显式授权规则决定。`OWNER RIGHTS` 不会自动授予 `WRITE_OWNER`，也不会授予对象数据访问权。

Active Directory 域服务在目录访问检查上还有协议定义的专用规则，不能把本章的通用 SRM 教学模型直接当成所有 LDAP 操作的完整授权模型。MS-ADTS 对目录对象的简单访问检查、目录安全描述符修改以及 Owner SID 合法性分别规定了额外行为。例如，AD DS 的 `BlockOwnerImplicitRights` 启发式可在特定计算机对象和请求者条件下阻止隐式 `WRITE_DAC`；修改 `nTSecurityDescriptor` 时，DACL、Owner/Group 与 SACL 字段分别具有独立授权要求。第3卷第11章将介绍这些目录服务专用规则。AD DS 的协议级简单访问检查还定义了目录对象 Owner SID 与请求者令牌匹配时的访问位处理；该目录服务算法与本章用于讲解通用 SRM 的简化所有者检查并非同一段实现。更重要的是，目录服务对 `nTSecurityDescriptor` 的 Owner、Group、DACL 和 SACL 字段另有操作级检查。因此，判断一次 LDAP 安全描述符修改是否成功，必须同时检查访问检查结果、LDAP Security Descriptor Flags、字段专属要求以及适用的目录保护条件，不能只根据通用 `SeAccessCheck` 的授予掩码下结论。

代码清单 7-16 使用真实访问检查验证这一行为。

~~~
❶ PS> $owner = Get-NtSid -KnownSid World
PS> $sd = New-NtSecurityDescriptor -Owner $owner -Group $owner
-Type Mutant -EmptyDacl
PS> Get-NtGrantedAccess $sd
❷ ReadControl, WriteDac

❸ PS> Add-NtSecurityDescriptorAce $sd -KnownSid OwnerRights -Access ModifyState
PS> Get-NtGrantedAccess $sd
❹ ModifyState
~~~

*代码清单 7-16：测试令牌所有者检查*

首先，创建一个安全描述符，并将所有者和组都设置为 *Everyone*❶。与此同时，DACL 为空，因此访问检查只会考虑所有者检查。运行访问检查后，结果授予了 `ReadControl` 和 `WriteDac`❷。

接下来，向 DACL 添加一条包含 *OWNER RIGHTS* SID 的 ACE❸。这会禁用系统默认授予所有者的权限，改为由 DACL 中的 ACE 决定所有者可以执行的操作。本例中 ACE 只授予 `ModifyState`，因此再次执行访问检查后，结果只包含 `ModifyState`，不再包含 `ReadControl` 或 `WriteDac`❹。

至此，令牌访问检查阶段结束。特权检查和所有者检查都可能在遍历 DACL 之前满足部分访问请求：特权用于执行特定的安全管理操作，所有者规则则确保对象所有者能够管理对象的 DACL。剩余访问位随后交由自主访问检查阶段处理。

#### 执行自主访问检查

前面已经介绍了 DACL 如何控制对象访问。本节进一步说明访问检查如何按 DACL 中的 ACE 顺序处理允许和拒绝条目，并通过 `RemainingAccess` 记录尚未满足的请求权限。代码清单 7-17 给出用于讲解这一过程的教学实现。

~~~
function Get-DiscretionaryAccess {
    param(
        $Context,
        [switch]$Restricted
    )

    $token = $Context.Token
    $sd = $Context.SecurityDescriptor
    $access = $Context.RemainingAccess
    $resource_attrs = $null
    if ($sd.ResourceAttributes.Count -gt 0) {
        $resource_attrs = $sd.ResourceAttributes.ResourceAttribute
    }

  ❶ if (!(Test-NtSecurityDescriptor $sd -DaclPresent)
-or (Test-NtSecurityDescriptor $sd -DaclNull)) {
        if ($token.AppContainer) {
            # NULL DACL 不包含 ACE，无法明确授权包 SID 或能力 SID。
            $Context.RemainingAccess = $Context.DesiredAccess
        } else {
            $Context.RemainingAccess = Get-NtAccessMask 0
        }
        return
    }

    $owner = Get-NtSecurityDescriptorOwner $sd
    $dacl = Get-NtSecurityDescriptorDacl $sd
  ❷ foreach($ace in $dacl) {
      ❸ if ($ace.IsInheritOnly) {
            continue
        }
      ❹ $sid = Get-AceSid $ace -Owner $owner -Principal $Context.Principal
        $continue_check = $true
        switch($ace.Type) {
            "Allowed" {
              ❺ if (Test-NtTokenGroup -Token $token -Sid $sid -Restricted:$Restricted) {
                    $access = Revoke-NtAccessMask $access $ace.Mask
                    if ($null -ne $Context.ObjectTypes) {
                        Revoke-ObjectTypeTreeAccess $Context.ObjectTypes $ace.Mask
                    }
                }
            }
            "Denied" {
              ❻ if (Test-NtTokenGroup -Token $token -Sid $sid
-DenyOnly -Restricted:$Restricted) {
                    if (Test-NtAccessMask $access $ace.Mask) {
                        $continue_check = $false
                    }
                }
            }
            "AllowedCompound" {
                $server_sid = Get-AceSid $ace -Owner $owner -Principal $Context.Principal -Server
              ❼ if ((Test-NtTokenGroup -Token $token -Sid $sid -Restricted:$Restricted)
-and (Test-NtTokenGroup -Token $token -Sid $server_sid -Restricted:$Restricted)) {
                    $access = Revoke-NtAccessMask $access $ace.Mask
                    if ($null -ne $Context.ObjectTypes) {
                        Revoke-ObjectTypeTreeAccess $Context.ObjectTypes $ace.Mask
                    }
                }
            }
            "AllowedCallback" {
              ❽ if ((Test-NtTokenGroup -Token $token -Sid $sid -Restricted:$Restricted)
-and (Test-NtAceCondition $ace -Token $token
-ResourceAttributes $resource_attrs)) {
                    $access = Revoke-NtAccessMask $access $ace.Mask
                    if ($null -ne $Context.ObjectTypes) {
                        Revoke-ObjectTypeTreeAccess $Context.ObjectTypes $ace.Mask
                    }
                }
            }
        }

      ❾ if (!$continue_check -or (Test-NtAccessMask $access -Empty)) {
            break
        }
    }

  ❿ $Context.RemainingAccess = $access
}
~~~

*代码清单 7-17：自主访问检查算法*

首先检查安全描述符是否包含 DACL，以及该 DACL 是否为 NULL DACL❶。两者的访问语义相同：对象没有自主访问控制列表限制，DACL 阶段不会拒绝请求。对于普通令牌，函数将 `RemainingAccess` 清零，表示本阶段已满足全部剩余请求；此前的强制访问检查和令牌访问检查仍然有效。AppContainer 还需要通过独立的包身份或能力身份检查，因此本例会保留原始请求掩码，要求应用容器身份另行获得授权。

对于存在且非 NULL 的 DACL，系统按照 ACE 在列表中的实际顺序逐项检查❷。带有 `INHERIT_ONLY_ACE` 标志的 ACE 只用于继承到子对象，不参与当前对象的访问判定，因此跳过该条目❸。

随后取得 ACE 中用于身份匹配的 SID❹。`Get-AceSid` 会处理两类需要替换的特殊 SID：将 *OWNER RIGHTS*（S-1-3-4）映射为安全描述符的 Owner SID；当访问检查接口提供 `Principal` 时，将 *SELF*（S-1-5-10）替换为该主体 SID。这样，普通 ACE、对象 ACE 以及复合 ACE 都能使用相同的主体解析规则。代码清单 7-18 展示基础替换逻辑，代码清单 7-25 再扩展对 Principal 的支持。

~~~
function Get-AceSid {
    param(
        $Ace,
        $Owner,
        [switch]$Server
    )

    $sid = $Ace.Sid
    if ($Server) {
        $sid = $Ace.ServerSid
    }

    if (Compare-NtSid $sid -KnownSid OwnerRights) {
        $sid = $Owner.Sid
    }

    return $sid
}
~~~

*代码清单 7-18：Get-AceSid 的实现*

取得 SID 后，算法根据 ACE 类型执行不同的处理。

对于允许 ACE，算法检查 ACE SID 是否与令牌中可用于允许匹配的身份相符。匹配成功后，从 `RemainingAccess` 中移除该 ACE 掩码所覆盖的请求位❺。DACL 按顺序处理，因此后续 ACE 只处理尚未满足的访问位；已经由前面的允许 ACE 满足的请求位，不再参与后续拒绝匹配。

对于拒绝 ACE，算法检查令牌中可参与拒绝匹配的 SID，包括启用 SID 和标记为 `Deny Only` 的 SID❻。进入限制 SID 检查轮次时，`Restricted` 参数将匹配范围切换为 Restricting SID 列表，并继续按拒绝匹配规则处理其中的 SID。若拒绝 ACE 的掩码与 `RemainingAccess` 中尚未满足的请求位相交，该请求即被拒绝。已由前序允许 ACE 满足的访问位已从剩余掩码移除，不会再被后续拒绝 ACE 拒绝。

接下来是允许复合（AllowedCompound）ACE。此类 ACE 分别保存客户端 SID（`Sid`）和服务器 SID（`ServerSid`）。算法通过 `Get-AceSid` 分别处理这两个 SID：若 SID 为 *OWNER RIGHTS*，则替换为安全描述符的所有者 SID；随后使用当前检查轮次对应的身份集合检查客户端和服务器两个 SID❼。只有两个 SID 都匹配，ACE 才能授予相应访问权限。授予结果还要同步更新对象类型树，使后续对象拒绝 ACE 使用一致的节点状态。

最后，算法处理允许回调（AllowedCallback）ACE。除检查 SID 是否匹配外，还调用 `Test-NtAceCondition` 对 ACE 中的条件表达式求值❽。只有 SID 匹配且条件表达式成立时，才从剩余访问掩码中移除该 ACE 的访问掩码。求值时还要传入安全描述符中的资源属性，以供表达式引用；后面的中央访问策略部分会进一步介绍资源属性。

本示例实现了普通允许/拒绝 ACE、允许复合 ACE 和允许回调 ACE，未实现拒绝回调 ACE及对象类型 ACE。需要区分 ACE 的数据格式与访问检查接口的处理能力：Windows 定义了允许和拒绝两类条件 ACE；用户模式的 `AuthzAccessCheck` 可在授权上下文中处理条件 ACE，并根据调用方提供的回调信息评估条件。本节代码只展示部分 ACE 类型的处理逻辑，不等同于内核访问检查或 Authz 的完整实现。

条件表达式的求值结果也不只有真和假：

| 求值结果 | 允许回调 ACE（Allowed Callback） | 拒绝回调 ACE（Denied Callback） |
| --- | --- | --- |
| `TRUE` | ACE 适用，授予其掩码中的权限 | ACE 适用，拒绝其掩码中的权限 |
| `FALSE` | ACE 不适用，不授予权限 | ACE 不适用，不拒绝权限 |
| `UNKNOWN` | 不通过该 ACE 授予权限 | 按条件 ACE 规则拒绝其掩码中的权限 |

因此，条件 ACE 的 `UNKNOWN` 不能简单当成 `FALSE`：对允许 ACE 来说，两者都不会产生授权；对拒绝 ACE 来说，`UNKNOWN` 则会按保守规则拒绝相应权限。实际实现还必须正确处理令牌声明、资源属性、表达式求值上下文及 ACE 类型。

参考：[Conditional ACEs](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/10dc22eb-788d-4343-b556-0b6969fe58ca)、[Conditional ACE Applicability](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/a7a7c600-5a5f-4391-b6fe-d073ce8e8a77)。

每处理完一条 ACE，算法都会检查是否还存在未满足的请求权限❾。对于显式请求访问权的检查，当 `RemainingAccess` 清零时，所有请求位均已得到处理，可以结束遍历；若仍有访问位，则继续检查后续 ACE。由于允许 ACE 会减少剩余掩码，拒绝 ACE 只针对尚未满足的请求位生效，因此 ACE 顺序会直接影响访问检查结果。DACL 的规范排序还需考虑显式与继承 ACE 的顺序规则，不能简单地将所有拒绝 ACE 一律移到最前面。

遍历结束后，将尚未满足的访问位写回上下文中的 `RemainingAccess`❿。若该掩码仍包含请求权限，表示 DACL 未能满足完整请求，访问检查返回拒绝。空 DACL 与 NULL DACL 不同：空 DACL 不包含任何 ACE，因此不会通过 DACL 授予访问；但在进入 DACL 阶段前，已由适用特权或所有者规则满足的访问位仍然有效。

![DACL 检查中的 Remaining Access](./image/diagrams/dacl-access-check.svg)

*补充示意图：普通显式权限请求的简化示意；前置强制检查、所有者与特权处理、对象 ACE、MAXIMUM_ALLOWED 等情况需结合正文。*

至此，访问检查过程中的三个主要阶段都已介绍完毕。不过，访问检查还有其他应用场景。下一节将讨论它如何支持 Windows 沙箱机制。


### 沙箱化

第 4 章介绍了受限令牌和 LowBox 令牌。这两类令牌通过额外的身份及权限检查限制进程的资源访问能力。下面先讨论受限令牌，再介绍 LowBox 令牌。

理解受限令牌时，先区分删除特权、改变现有 SID 的属性，以及添加限制 SID。这里尤其容易混淆两个“禁用”：普通组的启用标志被清除、且没有设为仅拒绝时，访问检查忽略该 SID；[CreateRestrictedToken 的 `SidsToDisable`](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createrestrictedtoken) 则会把指定 SID 标为仅拒绝，使它仍能匹配拒绝 ACE，但不能匹配允许 ACE。两种状态的区别见 [访问令牌中的 SID 属性](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token)。限制 SID 属于另一份列表，系统会用它执行额外检查。

| 令牌处理方式 | 对令牌的影响 | 访问检查中的作用 |
| --- | --- | --- |
| 删除特权 | 移除指定特权 | 不能再依赖该特权满足特殊访问要求 |
| 普通组 SID 未启用，且不是仅拒绝 | 保留 SID，但不设 `SE_GROUP_ENABLED` 或 `SE_GROUP_USE_FOR_DENY_ONLY` | 访问检查忽略此 SID |
| 仅拒绝 SID（Deny-only SID） | 保留 SID，并设 `SE_GROUP_USE_FOR_DENY_ONLY` | 可匹配拒绝 ACE，不能匹配允许 ACE |
| Restricting SID | 加入独立限制 SID 列表 | 在普通检查之外再检查一次；两次都必须满足 |

限制 SID 检查不是把两轮结果相加，也不是“只要其中一轮允许即可”。普通身份检查回答“这个用户及其组是否有权访问”，限制 SID 检查回答“这个受限执行上下文是否也被资源明确允许”。只有两道门都通过，访问才会成功。

![受限令牌的双重访问检查](./image/diagrams/restricted-token.svg)

*补充示意图：普通 SID 检查与 Restricting SID 检查是并列且必须同时通过的授权条件。*

#### 受限令牌

受限令牌除了使用普通用户和组 SID 执行访问检查，还会根据 Restricting SID 列表进行额外检查。只有普通身份检查和限制 SID 检查都满足请求，访问才会成功。所有者隐含权限也不能绕过这一限制，必须同时符合受限令牌的身份约束。代码清单 7-19 对 `Resolve-TokenOwnerAccess` 中的所有者 SID 检查进行了相应调整。




```
❶ if (!(Test-NtTokenGroup -Token $token -Sid $sd_owner.Sid)) {
    return
}

if ($token.Restricted -and
❷ !(Test-NtTokenGroup -Token $token -Sid $sd_owner.Sid -Restricted)) {
    return
}
```


*代码清单 7-19：针对受限令牌调整的 Resolve-TokenOwnerAccess 检查*

首先，检查令牌的普通身份是否与安全描述符中的 Owner SID 匹配❶。若不匹配，便不能通过所有者规则获得 `ReadControl` 或 `WriteDac`。对于受限令牌，还要检查该 Owner SID 是否同时满足 Restricting SID 列表的条件❷。只有两项检查都通过，所有者身份才能带来相应的隐含访问权。

自主访问检查也采用两阶段的处理方式。为了复用原有算法，本例为 `Get-DiscretionaryAccess` 增加布尔型 `Restricted` 开关，并将该参数传递给 `Test-NtTokenGroup`。普通身份检查使用令牌的常规启用 SID；限制 SID 检查则通过 `-Restricted` 将匹配范围切换到 Restricting SID 列表。允许 ACE 和拒绝 ACE 都必须使用同一轮对应的身份集合。代码清单 7-20 展示允许 ACE 的处理方式。




```
"Allowed" {
    if (Test-NtTokenGroup -Token $token -Sid $sid -Restricted:$Restricted) {
        $access = Revoke-NtAccessMask $access $ace.Mask
    }
}
```


*代码清单 7-20：针对受限令牌修改的允许ACE类型*

代码清单 7-20 展示了限制 SID 如何参与允许 ACE 的匹配。完成普通身份检查后，如果令牌包含限制 SID，还必须针对这组 SID 再执行一轮检查。代码清单 7-21 将这一过程接入前面的教学访问检查流程。




```
❶ $RemainingAccess = $Context.RemainingAccess
Get-DiscretionaryAccess $Context
❷ $success = Test-NtAccessMask $Context.RemainingAccess -Empty

❸ if ($success -and $Token.Restricted) {
  ❹ if (!$Token.WriteRestricted -or
(Test-NtAccessMask $RemainingAccess -WriteRestricted $GenericMapping)) {
        $Context.RemainingAccess = $RemainingAccess
      ❺ Get-DiscretionaryAccess $Context -Restricted
        $success = Test-NtAccessMask $Context.RemainingAccess -Empty
    }
}

❻ if ($success) {
    return Get-AccessResult STATUS_SUCCESS $Context.Privileges $DesiredAccess
}
return Get-AccessResult STATUS_ACCESS_DENIED
```


*代码清单 7-21：在访问检查中加入受限令牌的第二轮检查*

首先保存 `RemainingAccess` 的初始值❶，因为第一次自主访问检查会修改该掩码。随后执行普通身份的检查，并记录结果❷。如果第一次检查成功且令牌包含适用的限制 SID，则需要考虑第二次检查❸。对于写受限令牌，还应根据通用权限映射确定待检查的权限是否属于写访问❹。本例特别指出，所有者隐含权限的处理与此处对剩余掩码的判断是不同的阶段。

在需要执行第二轮检查时，将 `RemainingAccess` 恢复到普通身份检查开始前保存的请求掩码，并使用 `Restricted` 参数针对 Restricting SID 列表检查❺。只有两轮检查均满足请求，示例才返回访问成功❻。对于同时使用 LowBox 的令牌，代码清单 7-22 还分别维护普通身份访问掩码 `$access` 与应用容器身份访问掩码 `$ac_access`。普通身份轮和限制 SID 轮必须使用各自初始化的状态：第二轮开始时，`$access` 恢复为本轮待检查的请求掩码，`$ac_access` 置零，且对象类型树（若使用）也必须从本轮请求重新初始化。这样可避免第一轮已处理的节点状态影响第二轮 Restricting SID 的授权结果。

第二轮检查并不只是寻找能够授予权限的允许 ACE，也要处理适用的拒绝 ACE。某个 SID 即使不属于令牌的普通用户或组身份，只要它出现在 Restricting SID 列表中，并匹配到拒绝 ACE，仍可能使这轮检查失败。


##### Write-restricted Token：将限制 SID 检查应用于写访问

`WRITE_RESTRICTED` 是创建受限令牌时可指定的标志。普通受限令牌对访问请求执行两轮检查：第一轮使用令牌中的普通启用 SID，第二轮使用 Restricting SID 列表。Write-restricted Token 保留第一轮普通身份检查；只有请求包含对象类型映射后的写访问权时，才启动第二轮 Restricting SID 检查。这样，读取请求仍由普通身份检查决定，而包含写访问权的请求还必须满足限制 SID 的授权条件。

| 请求类型 | 普通身份检查 | Restricting SID 检查（Write-restricted） |
| --- | --- | --- |
| 纯读取 | 必须通过 | 不因该标志额外要求限制 SID 授权 |
| 纯写入 | 必须通过 | 必须通过 |
| 读写混合 | 必须通过 | 请求包含写访问权，因此会启动限制 SID 检查；是否授予整个请求，仍取决于该访问检查的完整判定结果 |

判断请求是否包含写访问权，必须先按对象类型的 Generic Mapping 将通用权限转换为具体访问位，再检查映射后的掩码。以文件对象为例，`FILE_WRITE_DATA`、`FILE_APPEND_DATA` 和 `FILE_WRITE_ATTRIBUTES` 都属于写入相关权限；`SYNCHRONIZE` 表示等待对象的权限，本身不属于写访问权。`GENERIC_READ` 与 `GENERIC_WRITE` 的映射都可能包含 `SYNCHRONIZE`，因此不能仅凭该位判断请求属于写访问。读写混合请求只要包含写入相关访问位，就会启动 Restricting SID 检查。 `Test-NtAccessMask -WriteRestricted` 并不是简单检查请求中是否出现 `GENERIC_WRITE` 位；它结合标准访问映射和对象类型的 Generic Mapping，排除同时属于读取或执行映射的访问位，再判断剩余掩码是否包含写专用访问权。代码清单 7-21 使用的是进入自主访问检查前保存的 `$RemainingAccess`，因此已经由特权或所有者规则满足的访问位不会再次参与触发判断。触发后，该示例将保存的整个待检查掩码交给 Restricting SID 轮次，而不是把读写混合请求拆成两个独立掩码。

![Write-restricted Token 的访问范围](./image/diagrams/write-restricted-token.svg)

*补充示意图：Write-restricted 的限制 SID 检查聚焦写访问；普通身份检查始终保留。*

#### LowBox 令牌

理解 LowBox 的授权过程，首先要区分 Package SID 和 Capability SID。**Package SID 标识具体的应用包**，使资源可以只向某个应用容器开放；**Capability SID 表示应用容器获准使用的能力**，使资源可以按能力类别授权，而不必向所有应用包开放。它们与传统用户和组 SID 一起参与访问检查，但代表的是不同维度的身份信息。

| 身份 | 回答的问题 | DACL 中的授权含义 |
| --- | --- | --- |
| 用户 / 组 SID | 谁在运行应用？ | 决定用户上下文原本能获得哪些权限 |
| Package SID | 哪个应用包在运行？ | 可只向特定应用包开放资源 |
| Capability SID | 应用获准使用哪类能力？ | 可按能力授予访问，不必向整个应用包开放 |
| ALL APPLICATION PACKAGES | 是否允许一般应用包主体？ | 向符合条件的应用容器主体提供较广范围的包身份授权 |

对于受 DACL 保护的资源，AppContainer 必须同时通过两组身份检查。系统分别计算传统用户/组 SID 和应用容器身份能够获得的访问权限，再取两者的交集。例如，用户身份获得完全访问，但 Package SID 只获得读取权限，最终结果仍然只有读取权限；反过来，即使 Package SID 获得完全访问，只要用户/组身份只获准读取，最终也只能读取。

![LowBox 的用户身份与应用容器身份交集](./image/diagrams/lowbox-dual-identity.svg)

*补充示意图：应用容器访问权限是传统用户/组授权与 AppContainer 身份授权的交集，而不是两组 ACE 的权限求和。*

Package SID 与 Capability SID 的授权范围也不同。向某个 Package SID 授权，是将资源开放给指定应用包；向 Capability SID 授权，则是将资源开放给具备相应能力的应用容器。

LowBox 令牌除了包含传统用户和组 SID，还包含 Package SID，并可能包含一个或多个 Capability SID。因此，访问受 DACL 保护的资源时，系统不仅要判断用户身份是否获准，还要判断应用容器身份是否获准。两组检查都通过的访问位，才会保留在 DACL 阶段的结果中。主要规则如下：

- 除了能力 SID，还考虑应用容器的包 SID。
- 只有处于启用状态的 Capability SID 才能作为有效能力参与授权检查。
- 应用容器身份通过适用的允许 ACE 获得权限；普通用户/组身份检查仍须按照 DACL 顺序处理允许和拒绝 ACE。
- 普通令牌遇到 NULL DACL 时，不受 DACL 限制。AppContainer 则还必须通过应用容器身份检查；NULL DACL 没有 ACE 可供 Package SID 或 Capability SID 匹配，因此不能据此获得应用容器身份授权。

包 SID 检查还涉及以下两个特殊的应用程序包组 SID：

- *ALL APPLICATION PACKAGES*（所有应用程序包，S-1-15-2-1）
- *ALL RESTRICTED APPLICATION PACKAGES*（所有受限应用程序包，S-1-15-2-2）

`WIN://NOALLAPPPKG` 安全属性控制 LowBox 令牌对两个特殊应用程序包 SID 的匹配方式。属性不存在或值为 0 时，令牌的包身份可以匹配 `ALL APPLICATION PACKAGES`（S-1-15-2-1）和 `ALL RESTRICTED APPLICATION PACKAGES`（S-1-15-2-2）。属性值为 1 时，令牌不再匹配 `ALL APPLICATION PACKAGES`，而使用 `ALL RESTRICTED APPLICATION PACKAGES` 进行相应匹配。该属性因此构成普通 AppContainer 与 LPAC 默认包身份授权范围的重要区别。具体资源能否访问，仍由目标 DACL 中适用的包 SID、能力 SID 及其他访问控制条件共同决定。

设置该令牌安全属性需要 `SeTcbPrivilege`。Windows 提供的进程创建接口可以在创建进程时将 `WIN://NOALLAPPPKG` 属性加入令牌，因此该属性由具备相应权限的创建方控制，而不是由应用程序单独修改清单即可决定。代码清单 7-22 展示了本书访问检查模型中允许 ACE 的 LowBox 处理方式，并标明了应将该处理逻辑加入代码清单 7-17 的位置。为使这些补丁片段能够与前面的函数衔接，需要在代码清单 7-2 的上下文中保存原始 `DesiredAccess`，并将 `Get-DiscretionaryAccess` 的参数扩展为 `$Context` 与可选的 `[switch]$Restricted`。后者用于区分普通身份检查和 Restricting SID 检查；前者用于初始化独立的 AppContainer 剩余访问掩码。




```
## 在 Get-DiscretionaryAccess 中初始化 $access 后加入以下代码。
$ac_access = $Context.DesiredAccess
if (!$token.AppContainer -or $Restricted) {
    $ac_access = Get-NtAccessMask 0
}
$effective_access = $access -bor $ac_access

## 将 ACE switch 语句中的 Allowed 分支替换为以下代码。
"Allowed" {
    if (Test-NtTokenGroup -Token $token -Sid $sid -Restricted:$Restricted) {
      ❶ $access = Revoke-NtAccessMask $access $ace.Mask
    } else {
      ❷ if ($Restricted) {
            break
        }

      ❸ if (Test-NtTokenGroup -Token $token -Sid $sid -Capability) {
          ❹ $ac_access = Revoke-NtAccessMask $ac_access $ace.Mask
        }
    }
}

## 在 ACE 循环末尾加入以下代码。
$effective_access = $access -bor $ac_access

## 将代码清单 7-17 中 ACE 循环的结束条件替换为以下代码。
if (!$continue_check -or (Test-NtAccessMask $effective_access -Empty)) {
    break
}

## 将 ACE 循环结束后的最终赋值语句替换为以下代码。
$Context.RemainingAccess = $effective_access
```


*代码清单 7-22：在自主访问检查中加入 LowBox 身份授权*

首先，使用 `Test-NtTokenGroup` 按当前轮次的身份集合检查 ACE SID。若普通身份或 Restricting SID 匹配，就从 `$access` 中移除该 ACE 已满足的访问位❶；如果普通身份未匹配，则在第一轮检查中继续判断 ACE SID 是否属于应用容器的包身份或能力身份❷。第二轮只针对 Restricting SID 列表执行检查，不再执行 LowBox 身份匹配，因此 `$Restricted` 为真时会跳过能力身份分支。

接下来，算法通过 `Test-NtTokenGroup -Capability` 检查包 SID、适用的通用应用程序包 SID以及令牌中的 Capability SID❸。匹配成功后，从应用容器身份的剩余访问掩码 `$ac_access` 中移除相应权限位❹。普通用户/组身份与应用容器身份必须分别维护剩余访问掩码：`$access` 记录普通身份（或第二轮中的 Restricting SID）尚未满足的请求，`$ac_access` 记录应用容器身份尚未满足的请求。`$ac_access` 以原始 `DesiredAccess` 初始化，只在 AppContainer 的第一轮普通身份检查中参与计算；第二轮 Restricting SID 检查以及普通令牌检查均将其置零。这样，普通身份一侧通过所有者隐含权限获得的权限，也必须同时得到应用容器身份一侧的 DACL 授权，才能进入最终结果。

本清单没有实现 LowBox 双身份检查与 `ObjectTypeList` 的联合计算，因此不能让普通身份和应用容器身份共用同一棵对象类型树。若要支持对象类型检查，必须分别维护两侧每个节点的剩余访问掩码，并在节点级合并两侧结果后再处理对象 ACE。本清单明确限定为未传入 `$Context.ObjectTypes` 的 LowBox 请求；后面的对象类型树示例不代表这一组合场景。

需要注意，这段代码演示的是 DACL 中包身份和能力身份的授权计算。网络、设备等能力还受相应系统隔离组件和资源访问接口控制；具体能力能否使用，应结合对应的系统策略和资源访问路径判断。

每次处理 ACE 后，都应计算 `$effective_access = $access -bor $ac_access`，并以此作为本轮的剩余访问掩码。进入 ACE 循环前也要先计算一次初始值，确保空 DACL 时结果仍然有效。循环的提前结束条件必须检查 `$effective_access` 是否为空❺；函数结束时，再将该掩码写回 `$Context.RemainingAccess`。这里使用按位 OR，是因为只要普通身份或应用容器身份中的任意一侧仍有请求位未满足，该访问位就尚未通过完整授权。

**NULL DACL 与空 DACL 的处理需要区分普通令牌和 AppContainer。** 对普通令牌，NULL DACL 表示 DACL 不限制访问；空 DACL 则不包含任何允许 ACE，无法通过 DACL 授予访问。AppContainer 还必须通过包 SID 或能力 SID 的独立授权检查。NULL DACL 没有 ACE 可供应用容器身份匹配，空 DACL 同样没有允许 ACE，因此两种情况下都无法满足 AppContainer 的身份授权要求。教学实现会保留原始请求掩码，使该阶段返回拒绝。

除了包身份和能力身份检查外，LowBox 还具有专门的完整性级别处理规则。这些规则使 AppContainer 与传统的低完整性级别沙箱（例如早期 Internet Explorer 的保护模式）有所区别。普通 Low IL 令牌通常会受到 MIC 的 `NoWriteUp` 限制；而对 LowBox 令牌，系统还会结合目标对象的完整性级别及应用容器身份授权判断访问结果。因此，不能仅凭 LowBox 令牌具有 Low 完整性级别，就断定它对所有 Medium 完整性对象都只能读取。

代码清单 7-23演示了此行为。




```
❶ PS> $sd = New-NtSecurityDescriptor -Owner "BA" -Group "BA" -Type Mutant
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Access GenericAll
PS> Add-NtSecurityDescriptorAce $sd -KnownSid AllApplicationPackages
-Access GenericAll
PS> Edit-NtSecurityDescriptor $sd -MapGeneric
❷ PS> Set-NtSecurityDescriptorIntegrityLevel $sd Medium

PS> Use-NtObject($token = Get-NtToken -Duplicate -IntegrityLevel Low) {
    Get-NtGrantedAccess $sd -Token $token -AsString
}
❸ ModifyState|ReadControl|Synchronize

PS> $sid = Get-NtSid -PackageName "mandatory_access_lowbox_check"
PS> Use-NtObject($token = Get-NtToken -LowBox -PackageSid $sid) {
    Get-NtGrantedAccess $sd -Token $token -AsString
}
❹ Full Access
```


*代码清单 7-23：针对lowbox令牌的强制访问检查行为*

首先，创建一个安全描述符，分别向 *Everyone* 和 *ALL APPLICATION PACKAGES* 授予 `GenericAll`❶。随后显式设置对象的完整性级别为 Medium❷。对于没有强制标签 ACE 的安全描述符，Medium 本来就是默认完整性级别，因此这一步主要是为了让实验条件更加明确。

接着，使用普通 Low IL 令牌执行访问检查。尽管 DACL 通过 *Everyone* 允许该令牌访问，MIC 仍会限制其向上写入，因此结果只保留不违反完整性策略的访问权❸。最后，改用带有 Package SID 的 LowBox 令牌进行检查。该令牌通过 *ALL APPLICATION PACKAGES* ACE 获得应用容器身份授权，LowBox 专用的完整性检查也会参与判定，因此本例得到完全访问结果❹。

这组结果要结合两道不同的检查理解。普通 Low IL 令牌只有传统用户/组身份：`Everyone` 的 DACL 允许并不能取消 MIC 的 `NoWriteUp` 限制，因此它只能获得不违反强制策略的权限。LowBox 令牌则还带有 Package SID；本例中的 `ALL APPLICATION PACKAGES` ACE 为应用容器身份提供了明确授权。Windows 对 LowBox 访问还有专门的完整性级别处理：当目标对象的完整性级别为 Medium 或更低时，不能简单地把普通低完整性令牌的 `NoWriteUp` 结果直接套用到 AppContainer。此处的 Full Access 是 DACL 双主体授权与 LowBox 专用检查共同作用的结果，并不表示 AppContainer 可以任意写入更高完整性级别的对象。

我们实施的第二个更改涉及包 SID 对象的隔离：当资源的 DACL 中包含 AppContainer 的包 SID 时，普通 Low IL 令牌不能仅凭自己的用户/组 SID 访问该资源。此限制独立于普通 MIC 的 `NoWriteUp` 判断；它防止不属于该应用容器的低完整性进程，借助 DACL 中同时存在的用户 SID 或其他普通组 SID，访问本来为该 AppContainer 创建的对象。默认 LowBox 安全描述符通常会包含相应包 SID，因此代码清单 7-24 用默认安全描述符展示这一行为。注意，这里讨论的是 LowBox 专用访问检查，不应泛化为“任何 DACL 只要出现任意 Package SID，就会拒绝所有低完整性令牌”。




```
PS> $sid = Get-NtSid -PackageName 'package_sid_low_il_test'
❶ PS> $token = Get-NtToken -LowBox -PackageSid $sid
❷ PS> $sd = New-NtSecurityDescriptor -Token $token -Type Mutant
PS> Format-NtSecurityDescriptor $sd -Summary -SecurityInformation Dacl, Label
<DACL>
❸ GRAPHITE\user: (Allowed)(None)(Full Access)
NT AUTHORITY\SYSTEM: (Allowed)(None)(Full Access)
NT AUTHORITY\LogonSessionId_0_109260: (Allowed)(None)(ModifyState|...)
❹ package_sid_low_il_test: (Allowed)(None)(Full Access)
<Mandatory Label>
❺ Mandatory Label\Low Mandatory Level: (MandatoryLabel)(None)(NoWriteUp)

PS> Get-NtGrantedAccess $sd -Token $token -AsString
❻ Full Access

PS> $token.Close()
PS> $low_token = Get-NtToken -Duplicate -IntegrityLevel Low
PS> Get-NtGrantedAccess $sd -Token $low_token -AsString
❼ None
```


*代码清单 7-24：验证包SID对Low完整性级别令牌的行为*

首先创建一个带有 Package SID 的 LowBox 令牌❶。本例没有为令牌添加其他 Capability SID。随后，使用该令牌创建默认安全描述符❷。检查其 DACL，可以看到当前用户 SID❸和对应的 Package SID❹都获得了完全访问权限。安全描述符还包含 Low 完整性级别的 Mandatory Label ACE❺，与该令牌的完整性级别相对应。

使用原来的 LowBox 令牌执行访问检查时，用户身份和 Package SID 两侧都能匹配 DACL 中的允许 ACE，因此获得完全访问权限❻。随后，创建一个只有普通用户身份、但同样处于 Low 完整性级别的令牌，再对同一安全描述符执行检查。该令牌虽然能够匹配用户 SID 的 ACE，却不具备对应的 Package SID，因而无法通过 LowBox 专用的包身份隔离检查，最终没有获得访问权限❼。

受限令牌与 LowBox 可以组合使用，因为两者限制的是不同的身份维度。一个令牌可以同时包含普通用户/组 SID、Restricting SID 和 Package SID，也可以带有 Capability SID。访问检查先评估普通用户/组身份，并执行 LowBox 应用容器身份检查；如果令牌还包含 Restricting SID，则必须再通过限制 SID 检查。第二轮使用 Restricting SID 列表，不会再次把 Package SID 或 Capability SID 当作普通授权主体。与此同时，MIC 仍根据令牌和对象的完整性级别执行强制限制。最终能够授予的权限，必须同时满足这些适用的检查条件。

代码清单 7-23 和 7-24 展示的是两个不同的现象。**代码清单 7-23** 对比普通 Low IL 令牌与 LowBox 令牌，说明应用容器身份授权及 LowBox 专用完整性检查会如何影响访问结果。**代码清单 7-24** 则说明资源安全描述符中的 Package SID 如何将资源与特定应用容器关联，防止不具备该包身份的普通低完整性令牌仅凭用户/组 SID 获得访问。两组结果不能简单归结为 `NoWriteUp` 的允许或拒绝。

#### AppContainer 的授权逻辑

AppContainer 将传统用户身份、应用包身份、能力身份、强制完整性级别和运行环境隔离组合起来，形成分层的安全模型。访问检查中的 DACL 授权只是其中一部分，完整模型可以分为以下几个层次：

1. **传统身份层**：检查进程所代表的用户及其组 SID 在资源 DACL 中能获得哪些权限。
2. **应用容器身份层**：检查 Package SID 或适用的 Capability SID 是否在 DACL 中获得相应权限。
3. **取交集**：用户/组层与 AppContainer 身份层均允许的权限，才可能成为最终授予权限。
4. **强制完整性层**：AppContainer 通常以 Low 完整性级别运行。MIC 根据令牌完整性级别、对象 Mandatory Label 和强制策略限制写入等访问。LowBox 具有专门的完整性检查处理，因此判断其访问结果时，还要结合目标对象的完整性标签以及包身份授权规则。
5. **运行环境隔离层**：窗口、进程、对象命名空间、设备、凭据及网络等还受到 AppContainer 运行环境和相关系统组件约束。DACL 访问检查只是整个隔离模型的一部分。

普通 AppContainer 与 Less-Privileged AppContainer（LPAC）的主要区别之一，是令牌参与包身份匹配的范围。普通 AppContainer 可以匹配 `ALL APPLICATION PACKAGES` 和 `ALL RESTRICTED APPLICATION PACKAGES`；LPAC 通过 `WIN://NOALLAPPPKG` 安全属性关闭对 `ALL APPLICATION PACKAGES` 的匹配，并保留对 `ALL RESTRICTED APPLICATION PACKAGES` 的匹配。资源仍可通过明确授予的 Package SID 或 Capability SID 向相应应用容器开放。

| 比较项 | 普通 AppContainer | LPAC |
| --- | --- | --- |
| 应用包身份 | 有 Package SID | 有 Package SID |
| 能力身份 | 可包含 Capability SID | 可包含 Capability SID，且更依赖显式能力授权 |
| 通用包 SID 匹配 | 可匹配 `ALL APPLICATION PACKAGES` | 不再匹配 `ALL APPLICATION PACKAGES`，改为匹配 `ALL RESTRICTED APPLICATION PACKAGES` |
| 默认可访问资源 | 包含部分系统预先开放的资源 | 默认访问进一步收紧 |
| 资源授权 | 用户/组与包/能力身份共同约束 | 同样需要身份授权，并对默认资源访问施加更严格限制 |

分析 AppContainer 的访问结果时，应依次检查用户/组 SID 的授权、Package SID 与 Capability SID 的授权、目标 DACL、Mandatory Label，以及资源所属的访问类别和应用容器运行环境策略。

![AppContainer 的分层授权模型](./image/diagrams/appcontainer-authorization.svg)

*补充示意图：DACL 授权交集、MIC 与运行环境隔离分别承担不同职责。*

把本节几种机制放在一起，可以看到它们限制的对象并不相同：

| 机制 | 主要限制对象 | 关键判断依据 | 作用层面 |
| --- | --- | --- | --- |
| Restricted Token | 令牌能够代表哪些身份获得访问 | 普通 SID 与 Restricting SID 两轮检查 | 传统 DACL 授权 |
| Write-restricted Token | 受限令牌的写访问能力 | 写访问请求是否同时满足限制 SID 检查 | 传统 DACL 授权，重点限制写入 |
| LowBox / AppContainer | 应用容器可访问哪些资源和能力 | 用户/组 SID 与包/能力 SID 的交集，以及 MIC 等限制 | 应用身份与运行环境隔离 |
| MIC | 低完整性主体对较高完整性对象的访问 | 令牌完整性级别、对象 Mandatory Label 与策略 | 强制访问控制 |

Low Integrity、Restricting SID 和 Package SID 分别描述完整性级别、受限身份集合和应用包身份。它们作用于不同的访问控制环节，并可同时出现在同一个进程的安全上下文中。

### 企业访问检查

在企业环境中，资源访问还可能受到对象类型授权和中央访问策略等机制的约束。这些机制在普通桌面场景中不一定经常出现，但在 Active Directory 和集中管理的文件服务器环境中十分重要。它们不会取代基本访问检查，而是在既有授权模型上增加更细致的控制。

#### 对象类型访问检查

前面介绍的自主访问检查主要说明普通 ACE 和条件 ACE 如何参与授权。Active Directory 还需要进一步区分对象本身、属性集和具体属性的访问权限。为此，Windows 提供了对象类型访问检查接口，例如内核模式的 `SeAccessCheckByType` 和用户模式系统调用 `NtAccessCheckByType`。与普通访问检查相比，这类检查还需要提供两个信息：主体替换 SID 和对象类型列表。

**Principal**：指定用于替换 ACE 中 `PRINCIPAL SELF`（S-1-5-10）的 SID。访问检查遇到该特殊 SID 时，使用 Principal 提供的 SID 进行匹配。

**ObjectTypes**：列出本次访问检查涉及的对象类型 GUID，并描述它们之间的层次关系。系统据此判断对象 ACE 适用于对象本身、属性集还是具体属性。

需要特别区分 ACE 中两个容易混淆的 GUID 字段：

| 字段 | 作用 | 在哪里发挥作用 |
| --- | --- | --- |
| ObjectType | 标识当前 ACE 所控制的对象类型、属性集、属性或扩展权限 | 参与当前访问检查，与 ObjectTypeList 中的 GUID 匹配 |
| InheritedObjectType | 限定该 ACE 可以继承到哪一类子对象 | 在 ACE 继承到子对象时决定是否适用，不是当前访问检查的属性 GUID |

`ObjectType` 的含义取决于 ACE 所控制的访问权。在 Active Directory 中，它可以标识对象类、属性集、具体属性或扩展权限；对于创建子对象等权限，它还可以标识允许创建的子对象类。判断 GUID 的含义时，应结合 ACE 的访问掩码一起分析。对象 ACE 未设置 `ObjectType` 时，其授权范围按该 ACE 对应的普通对象访问规则处理。

处理 DACL 时，如果 ACE 使用 SELF SID（S-1-5-10），访问检查接口可以按照调用者提供的 `Principal` SID 执行替换。在 Active Directory 中，目录服务器会在访问检查前将被访问安全主体对象的 `SELF` SID 替换为该对象的 `objectSid`；这不是将请求者当前用户 SID 自动填入 ACE。第3卷第11章将说明这一目录服务语义。代码清单 7-25 扩展 `Get-AceSid`，使其同时处理 `OWNER RIGHTS`、`SELF` 和复合 ACE 的服务器 SID；调用者通过 `Principal` 参数显式提供替换值。




```
function Get-AceSid {
    Param (
        $Ace,
        $Owner,
        $Principal,
        [switch]$Server
    )

    $sid = $Ace.Sid
    if ($Server) {
        $sid = $Ace.ServerSid
    }
    if (Compare-NtSid $sid -KnownSid OwnerRights) {
        $sid = $Owner.Sid
    }
    if ((Compare-NtSid $sid -KnownSid Self) -and ($null -ne $Principal)) {
        $sid = $Principal
    }
    return $sid
}
```


*代码清单 7-25：将主体 SID 添加到 Get-AceSid 函数中*

代码清单 7-26 测试了 Principal SID 的行为。




```
PS> $owner = Get-NtSid -KnownSid LocalSystem
❶ PS> $sd = New-NtSecurityDescriptor -Owner $owner -Group $owner -Type Mutant
PS> Add-NtSecurityDescriptorAce $sd -KnownSid Self -Access GenericAll 
-MapGeneric
❷ PS> Get-NtGrantedAccess $sd -AsString
None

PS> $principal = Get-NtSid
❸ PS> Get-NtGrantedAccess $sd -Principal $principal -AsString
Full Access
```


*代码清单 7-26：测试 Principal SID 替换*

首先创建一个安全描述符，将所有者和组设置为 *SYSTEM* 的 SID，再添加一条允许 ACE，向 *SELF* SID 授予 `GenericAll` 访问权❶。此时尚未提供 Principal SID，因此访问检查不会把 *SELF* 解析为当前用户，用户也就不会因这条 ACE 获得访问权限。调用 `Get-NtGrantedAccess` 可以验证这一结果❷。

接下来，获取有效令牌中的用户 SID，并将其作为 `Principal` 参数传给 `Get-NtGrantedAccess`❸。访问检查将 DACL 中的 *SELF* SID 替换为这个 Principal SID。由于本例是通用访问检查接口的独立演示，替换值由脚本显式选择为当前用户 SID，因此该允许 ACE 授予完全访问权限。这个示例不代表 AD DS 对目录对象的默认处理；在 AD DS 中，替换值应是被访问安全主体对象的 `objectSid`。Principal 替换只改变 ACE 的受托主体，不会改变安全描述符的 Owner 字段；所有者检查仍按独立规则执行。

另一个参数 `ObjectTypes` 用于描述本次检查涉及的对象类型。列表中的每个条目包含一个 GUID 和层级信息，用来表示对象本身、对象的属性集以及属性等授权节点。例如，访问 Active Directory 对象时，根节点可以表示用户或计算机对象，子节点则可以表示属性集及其包含的属性。

每个条目都带有层级值，由此构成一棵对象类型树：级别 0 表示被访问的对象，级别 1 表示属性集等直接子节点，级别 2 表示属性集中的具体属性。Active Directory 的属性访问通常使用这三个层级。Win32 的 `OBJECT_TYPE_LIST` 最多支持五个层级（0 至 4）；这是 API 允许的最大深度，并不意味着 Active Directory 必须使用全部层级。

`OBJECT_TYPE_LIST` 的第一个元素必须是唯一的 0 级根节点，其余元素按照层级关系排列。调用者只需列出本次请求涉及的对象类型，无须枚举对象的全部属性。Active Directory 借助这一层次结构，对对象、属性集和具体属性实施细粒度的访问控制，如图 7-4 所示。

![对象类型树与 Object ACE 的作用范围](./image/diagrams/object-type-access-tree.svg)

*补充示意图：允许 ACE 可从指定节点向下授予；拒绝 ACE 对指定节点及其后代生效，并会影响祖先节点对整个对象的整体授权结果。*



![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure7-4.webp)

图 7-4：Active Directory 风格的属性

图 7-4 中的每个节点都标出了名称、部分 ObjectType GUID，以及当前的 `RemainingAccess` 值。本例中，各节点最初都包含 `GenericAll`。级别 0 表示被访问的目录对象，且整棵树只能有一个根节点；级别 1 表示属性集（图中的属性集 1 和属性集 2）；级别 2 则表示各属性集包含的具体属性。

对象类型树使 ACE 能够针对特定节点及其层级范围授予或拒绝访问。允许对象 ACE 指定某个属性集时，相应权限会作用于该属性集及其后代属性。拒绝对象 ACE 命中某个属性时，拒绝结果则可能沿层级向祖先节点传播，进而影响针对属性集或整个对象的访问请求。

下面通过代码清单 7-27 说明 `AllowedObject` ACE 如何更新对象类型树。访问上下文中的 `ObjectTypes` 保存本次检查使用的层次结构；代码清单 7-29 将使用 `New-ObjectTypeTree` 和 `Add-ObjectTypeTree` 构造该参数。

代码清单 7-27 展示 `AllowedObject` ACE 的处理分支。将该分支加入代码清单 7-17 的 `switch($ace.Type)` 中，与普通 `Allowed`、`Denied` 和回调 ACE 分支处于同一层级。




```
"AllowedObject" {
  ❶ if (!(Test-NtTokenGroup -Token $token -Sid $sid -Restricted:$Restricted)) {
        break
    }

  ❷ if ($null -eq $ace.ObjectType) {
        $access = Revoke-NtAccessMask $access $ace.Mask
        if ($null -ne $Context.ObjectTypes) {
            Revoke-ObjectTypeTreeAccess $Context.ObjectTypes $ace.Mask
        }
        break
    }

    if ($null -eq $Context.ObjectTypes) {
        break
    }

  ❸ $object_type = Select-ObjectTypeTree $Context.ObjectTypes $ace.ObjectType
    if ($null -eq $object_type) {
       break
    }

  ❹ Revoke-ObjectTypeTreeAccess $object_type $ace.Mask
    $access = Revoke-NtAccessMask $access $ace.Mask
}
```


*代码清单 7-27：AllowedObject ACE 访问检查算法的实现*

首先检查 ACE 中的 SID 是否与当前检查轮次的令牌身份匹配❶。若不匹配，这条 ACE 不会授予访问。随后检查 ACE 是否包含 ObjectType GUID❷。如果没有指定 ObjectType，该 ACE 的授权范围不局限于某个属性节点，而是应用于本次对象类型列表所描述的请求。若指定了 ObjectType，则必须提供 ObjectTypes 列表，并在其中查找相应 GUID；如果列表中没有该 GUID，这条 ACE 就不适用于本次对象类型检查，因而跳过❸。

找到匹配节点后，算法便将这条 ACE 应用于该节点及其后代。`Revoke-ObjectTypeTreeAccess` 会从这些节点的 `RemainingAccess` 中移除已由 ACE 满足的访问位❹；同时，算法也更新用于跟踪整体请求的 `$access`。对象类型树还会根据子节点的授权状态更新父节点：只有父节点所代表的请求范围内，相关子节点都满足某项访问权时，该权限才会反映到父节点。因此，授予属性集会同时覆盖其下属属性，但某个属性集获得授权，并不意味着根对象的所有其他属性也自动获得相同权限。

让我们将此行为应用于 图 7-4 中所示的树。如果 AllowedObject ACE 授予属性集 1 GenericAll 访问权限，新的树将如 图 7-5 所示。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure7-5.webp)

图 7-5：向属性集 1 授予访问权限后的对象类型树

图 7-5 显示，属性集 1 的 `RemainingAccess` 已经清空，其子节点属性 X 和属性 Y 也得到相同的授权结果。需要区分两个层面的状态：`$access` 跟踪本次整体请求尚未满足的访问位；对象类型树则分别记录各节点的授权进度，供后续拒绝对象 ACE 判断拒绝范围及其传播。因此，某个属性节点仍有未满足的访问位，并不意味着整个根对象请求必然失败；是否失败，还要看本次请求涉及的节点及其层级关系。

接入对象类型树后，普通 `Allowed` ACE（没有 `ObjectType` GUID）也必须同步更新树状态。它对本次对象类型列表中的所有节点授予相应权限，因此代码清单 7-17 的普通 `Allowed` 分支除更新 `$access` 外，还应执行以下处理：

~~~
if (Test-NtTokenGroup -Token $token $sid) {
    $access = Revoke-NtAccessMask $access $ace.Mask
    if ($null -ne $Context.ObjectTypes) {
        Revoke-ObjectTypeTreeAccess $Context.ObjectTypes $ace.Mask
    }
}
~~~

同样，条件表达式求值为真的 `AllowedCallback` ACE 也需要更新对象类型树。只更新整体 `$access` 而不更新节点状态，会使后续的拒绝对象 ACE 错误地认为某些访问位仍未获得授权。对于受限令牌的两轮检查，普通身份检查和 Restricting SID 检查还必须分别使用各自初始化的对象类型树，不能沿用上一轮已经修改过的节点状态。

现在让我们处理 DeniedObject ACE。将 代码清单 7-28 中的代码添加到 代码清单 7-17 中现有的 ACE 枚举代码中。




```
"DeniedObject" {
  ❶ if (!(Test-NtTokenGroup -Token $token -Sid $sid -DenyOnly -Restricted:$Restricted)) {
        break
    }

  ❷ if ($null -eq $ace.ObjectType) {
        if (Test-NtAccessMask $access $ace.Mask) {
            $continue_check = $false
        }
        break
    }

    if ($null -eq $Context.ObjectTypes) {
        break
    }

    $object_type = Select-ObjectTypeTree $Context.ObjectTypes $ace.ObjectType
    if ($null -eq $object_type) {
        break
    }

  ❸ if (Test-NtAccessMask $object_type.RemainingAccess $ace.Mask) {
        $continue_check = $false
        break
    }
}
```


*代码清单 7-28：DeniedObject ACE 访问检查算法的实现*

代码清单 7-28 是针对单个显式 `DesiredAccess` 请求的教学简化。它在拒绝 ACE 命中尚未满足的请求位时，将整体请求标记为失败；没有完整实现 Windows 对象类型访问检查中逐节点维护授权与拒绝状态的算法，也不负责生成逐节点结果列表。需要查看每个对象类型节点的状态时，应使用 `AccessCheckByTypeResultList` 或 `Get-NtGrantedAccess -ResultList`。示例中的 `break` 表示退出当前教学算法的 ACE 处理循环，不代表原生 Windows 对所有对象类型检查都采用相同的终止方式。

与允许对象 ACE 一样，拒绝对象 ACE 首先需要匹配相应的 SID❶。若 ACE 没有指定 ObjectType GUID，则按普通拒绝 ACE 的方式检查整体请求：只要拒绝掩码与尚未满足的请求权限相交，本次请求就会被拒绝❷。

如果 ACE 指定了 ObjectType GUID，则必须在 ObjectTypes 列表中找到对应节点。没有提供对象类型列表，或列表中不存在该 GUID 时，本示例无法确定 ACE 对应的授权节点，因此不会将其当作普通拒绝 ACE 处理。找到节点后，再检查该节点是否仍有与拒绝掩码相交的待授权访问位❸。

在 Active Directory 的对象特定访问检查中，拒绝对象 ACE 会影响匹配节点及其后代，并可能将拒绝结果传播到祖先节点。因此，针对某个属性的拒绝，可能使包含该属性的属性集或整个对象请求失败；但这并不意味着同一层级中其他无关属性也必然被拒绝。

图 7-6 展示了这种差异。如果拒绝对象 ACE 指向属性 X，而该属性所请求的权限此前已经由允许 ACE 满足，那么该拒绝不会撤销已经完成的授权。相反，如果拒绝 ACE 指向属性 Z，且该节点仍有相应访问位未获授权，拒绝结果就会影响属性 Z 及其祖先节点，即属性集 2 和根对象。属性集 1 及其子属性 X、Y 仍可保留各自的成功结果。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure7-6.webp)

图 7-6：拒绝属性 Z 的访问权限后的对象类型树

`NtAccessCheckByType` 返回对象类型列表根节点对应的整体访问检查状态和授予掩码。根节点表示本次请求所描述的对象类型范围；当属性 Z 的拒绝状态传播到根节点时，图 7-6 所示的整体请求便返回访问失败。

如果需要知道具体哪些对象类型未通过检查，可以使用 `NtAccessCheckByTypeResultList`。该接口会针对 ObjectTypeList 中的每个条目分别返回状态和授予的访问掩码。结果列表的第一个条目对应级别 0 的根节点，后续条目对应属性集和具体属性节点。

需要注意，**根节点的结果只代表本次 ObjectTypeList 所描述的访问范围，并不自动代表该对象的全部属性和全部权限**。对象整体结果与单个属性节点的结果也不能混为一谈：某个属性访问被拒绝，不代表同一对象的所有其他属性都不可访问；但如果本次请求涵盖整个对象或多个属性，某个子节点的拒绝就可能使根节点所代表的整体请求失败。`Get-NtGrantedAccess -PassResult` 返回整体访问检查结果；添加 `-ResultList` 后，则会调用结果列表形式的访问检查，分别返回 ObjectTypeList 中各节点的结果。代码清单 7-29 将展示如何使用该参数。下面使用 `New-Guid` 创建的 GUID 和自定义节点名称构造一个**抽象对象类型树**，用于观察层次授权算法；这些 GUID 不是 Active Directory 架构中真实的类、属性集或属性 GUID。示例还使用 Mutant 对象类型的通用映射来演示通用访问掩码转换，因此它不是一个可直接照搬到域控制器上验证 AD 属性权限的实验。




```
❶ PS> $tree = New-ObjectTypeTree (New-Guid) -Name "Object" 
PS> $set_1 = Add-ObjectTypeTree $tree (New-Guid) -Name "Property Set 1" 
-PassThru
PS> $set_2 = Add-ObjectTypeTree $tree (New-Guid) -Name "Property Set 2" 
-PassThru
PS> Add-ObjectTypeTree $set_1 (New-Guid) -Name "Property X"
PS> Add-ObjectTypeTree $set_1 (New-Guid) -Name "Property Y"
PS> $prop_z = New-Guid
PS> Add-ObjectTypeTree $set_2 $prop_z -Name "Property Z"

PS> $owner = Get-NtSid -KnownSid LocalSystem
PS> $sd = New-NtSecurityDescriptor -Owner $owner -Group $owner -Type Mutant
❷ PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Access WriteOwner
-MapGeneric -Type DeniedObject -ObjectType $prop_z
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World
-Access ReadControl, WriteOwner -MapGeneric
PS> Edit-NtSecurityDescriptor $sd -CanonicalizeDacl
❸ PS> Get-NtGrantedAccess $sd -PassResult -ObjectType $tree
-Access ReadControl, WriteOwner | Format-Table Status, SpecificGrantedAccess, 
Name
              Status   SpecificGrantedAccess    Name
              ------   ---------------------    ----
❹ STATUS_ACCESS_DENIED                    None    Object

❺ PS> Get-NtGrantedAccess $sd -PassResult -ResultList -ObjectType $tree
-Access ReadControl, WriteOwner | Format-Table Status, SpecificGrantedAccess, 
Name
            ❻ Status   SpecificGrantedAccess    Name
              ------   ---------------------    ----
STATUS_ACCESS_DENIED                ReadControl Object
      STATUS_SUCCESS   ReadControl, WriteOwner  Property Set 1
      STATUS_SUCCESS   ReadControl, WriteOwner  Property X
      STATUS_SUCCESS   ReadControl, WriteOwner  Property Y
STATUS_ACCESS_DENIED               ReadControl  Property Set 2
STATUS_ACCESS_DENIED               ReadControl  Property Z
```


*代码清单 7-29：展示普通结果与列表结果之间差异的示例*

首先，使用 `New-ObjectTypeTree` 和 `Add-ObjectTypeTree` 构造与图 7-4 对应的对象类型树❶。由于本例的 `DeniedObject` ACE 只引用属性 Z 的 GUID，其他节点使用随机 GUID 即可。随后创建 Mutant 安全描述符，添加一条针对属性 Z、拒绝 `WriteOwner` 的 `DeniedObject` ACE❷，再添加普通允许 ACE，向 *Everyone* 授予 `ReadControl` 和 `WriteOwner`。

接下来，使用该对象类型树执行访问检查，请求 `ReadControl` 和 `WriteOwner`，但不指定 `ResultList`❸。DACL 中的 `DeniedObject` ACE 指向属性 Z 对应的 GUID，因此该属性节点及其祖先节点受到拒绝。由于根节点代表本次对象类型列表所描述的整体请求，最终结果为 `STATUS_ACCESS_DENIED`，整体授予访问掩码为 `None`❹。

随后，添加 `-ResultList` 再次执行检查❺。系统分别返回根对象、属性集和各属性节点的状态及授予掩码。结果显示，属性集 1 及其子属性 X、Y 成功获得请求的访问权；属性集 2 和属性 Z 则因拒绝对象 ACE 而失败❻，与图 7-6 所示的授权关系一致。

阅读结果列表时，应同时查看 `Status` 和 `SpecificGrantedAccess`。某个节点即使返回了部分授予的访问掩码，只要其状态为 `STATUS_ACCESS_DENIED`，就表示该节点对应的完整访问请求没有通过；部分授予掩码并不等于整个请求成功。

理解 CAP 最重要的是记住：**资源本地 DACL 与每一条适用的中央访问规则必须同时满足**。中央访问策略不是覆盖本地 DACL 的“更高优先级允许列表”，而是在本地授权之外增加企业级授权约束。每条适用规则的有效访问结果都进一步限制最终授予的权限。

例如，文件 DACL 允许用户读取和写入，中央规则只允许读取，那么最终只剩读取；如果中央规则允许完全访问，但文件 DACL 只允许读取，最终仍然只有读取。

![Central Access Policy 与资源 DACL 的联合授权](./image/diagrams/central-access-policy.svg)

*补充示意图：本地 DACL 与所有适用 CAP 规则的结果取交集；中央策略不能单独扩大本地 DACL 的授权。*



参考：[AccessCheckByType](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-accesscheckbytype)、[AccessCheckByTypeResultList](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-accesscheckbytyperesultlist)、[MS-ADTS：Checking Object-Specific Access](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/3da5080d-de25-4ac8-9f2b-982709253dfb)、[ACCESS_ALLOWED_OBJECT_ACE](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-access_allowed_object_ace)、[ACCESS_DENIED_OBJECT_ACE](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-access_denied_object_ace)、[MS-DTYP：Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9)、[MandatoryIntegrityCheck Algorithm](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/ae69a089-473d-4c23-bf3d-7a12a9d11123)、[Central Authorization Policy Rule](https://learn.microsoft.com/en-us/windows/win32/secauthz/central-authorization-policy-rule)、[GetCentralizedAccessPolicy](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/42b7ff23-b8be-44d2-80ed-ff1a1ef5f316)。

#### 中央访问策略

中央访问策略（Central Access Policy，CAP）是动态访问控制（Dynamic Access Control，DAC）的一部分，自 Windows Server 2012 和 Windows 8 起提供。它将企业级授权规则集中部署到资源服务器，并结合用户声明、设备声明和资源属性，对资源本地 DACL 已授予的访问权限施加进一步限制。

**用户声明（User Claim）**描述用户账户的属性，例如所属国家、部门或安全级别。Active Directory 可以将目录属性映射为声明，并在支持声明的身份验证过程中将其传递给资源服务器。声明会随身份验证结果进入安全上下文。目录属性发生变化后，已经建立的安全上下文不会因此自动更新；要取得新声明，通常需要重新进行身份验证或执行相应的凭据更新。

**设备声明（Device Claim）**描述发起访问的设备属性，例如设备类别、管理状态或合规状态。资源服务器根据域配置以及身份验证过程中提供的设备信息评估这些声明。图 7-7 展示了文件服务器如何结合用户声明、设备声明和资源属性执行中央访问策略。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure7-7.webp)

图7-7：文件服务器上的中央访问策略

中央访问策略由一条或多条中央访问规则（Central Access Policy Rule，CAPR）组成。资源安全描述符通过 SACL 中的 `SYSTEM_SCOPED_POLICY_ID_ACE` 关联 CAP。执行访问检查时，系统先依据资源本地安全描述符计算访问结果，再评估适用的 CAPR。每条规则包含用于授权的安全描述符及适用性条件；规则中的条件 ACE 可以引用用户声明、设备声明和资源属性。最终访问结果必须同时满足本地 DACL 和所有适用的中央访问规则。通过网络访问文件服务器时，用户声明和设备声明还依赖相应的 Kerberos、域控制器及资源服务器配置。

与逐个修改文件安全描述符中的条件 ACE 相比，CAP 将授权规则集中管理，并通过组策略部署到资源服务器。完成策略部署后，还必须在目标资源的安全描述符中配置相应的作用域策略 ID，才能将该资源关联到 CAP。

CAP 为资源本地 DACL 增加统一的企业级授权约束。例如，用户通过本地权限可以修改文件 DACL，但只要资源仍关联适用的 CAP，放宽本地 DACL 就不会消除中央规则施加的限制。

##### CAP 在访问检查中的实际判定

CAP 的评估可以分为三个环节：

- **判断规则是否适用（Applicability Expression）**：根据资源属性判断当前 CAPR 是否适用于目标资源。不满足适用性条件的规则不参与本次授权。
- **检查规则授权（CAPR Security Descriptor）**：对适用规则的安全描述符执行访问检查。规则 DACL 中的条件 ACE 可以引用用户声明、设备声明和资源属性。
- **合并规则结果**：资源本地 DACL 和每一条适用 CAPR 都必须满足访问请求。任何一条适用规则未授予的访问位，都会从最终结果中排除。

中央访问规则还可以定义例外表达式（Exception Expression）。当例外表达式对当前请求主体求值为真时，该主体不受这条 CAPR 的约束，这条规则也就不参与本次授权计算。例外只对定义它的 CAPR 生效；其他适用的 CAPR 和资源本地 DACL 仍然需要执行检查。代码清单 7-31 没有实现例外表达式，因此不能完整模拟包含此类表达式的原生访问检查。

CAPR 的管理工具和目录验证对拒绝 ACE 有兼容性限制：Windows 8 的 CAPR 创建界面不提供拒绝 ACE，LSA 从 Active Directory 读取 CAP 时也会验证规则 DACL 不包含拒绝 ACE。访问检查算法仍按安全描述符中的 ACE 规则处理实际读入的条目；因此，CAPR 的配置应遵循产品支持的规则格式，不能将管理工具的创建限制理解为访问检查阶段会忽略拒绝 ACE。

##### Effective Policy 与 Staging Policy

**有效策略（Effective Policy）**包含当前实际参与授权的 CAPR 安全描述符。**暂存策略（Staging Policy）**则用于在正式启用规则前评估候选策略。启用本机的 **Central Access Policy Staging** 高级审核子类别后，系统会额外检查暂存 DACL，并将检查结果与有效策略的结果进行比较；如果两者存在差异，系统便生成相应的审计事件。暂存策略只用于评估和审计，不会取代有效策略，也不会改变当前访问请求实际获得的权限。代码清单 7-31 没有实现暂存策略检查及差异审计。

本节不讨论中央访问策略的部署过程，而是聚焦于访问检查如何使用这些策略。组策略更新后，系统会将相关中央策略信息保存在注册表的 *HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Lsa\CentralizedAccessPolicies* 项下。

一个中央访问策略包含名称、描述、唯一的策略 SID（CAP ID），以及一条或多条中央访问策略规则。每条规则又包含名称、描述、适用性表达式、有效安全描述符和可选的暂存安全描述符。有效安全描述符参与实际授权；暂存安全描述符则用于评估候选规则，并将其结果与当前有效策略进行比较，以生成相应的审计信息。

您可以使用 `Get-CentralAccessPolicy` PowerShell 命令来显示策略和规则的列表。对于大多数 Windows 系统，该命令不会返回任何信息。要查看如 代码清单 7-30 所示的结果，您需要加入一个配置了中央访问策略的域。

```
PS> Get-CentralAccessPolicy
Name               CapId                            Description
----               -----                            -----------
Secure Room Policy S-1-17-3260955821-1180564752-... Only for Secure Computers
Main Policy        S-1-17-76010919-1187351633-...

PS> $rules = Get-CentralAccessPolicy | Select-Object -ExpandProperty Rules
PS> $rules | Format-Table
Name        Description AppliesTo
----        ----------- ---------
Secure Rule Secure!     @RESOURCE.EnableSecure == 1
Main Rule   NotSecure!

PS> $sd = $rules[0].SecurityDescriptor
PS> Format-NtSecurityDescriptor $sd -Type File -SecurityInformation Dacl
<DACL> (Auto Inherit Requested)
 - Type    : AllowedCallback
 - Name    : Everyone
 - SID     : S-1-1-0
 - Mask    : 0x001F01FF
 - Access  : Full Access
 - Flags   : None
- Condition: @USER.ad://ext/clearance == "TS/ST3" &&
              @DEVICE.ad://ext/location = "Secure"
```

*代码清单 7-30：显示中央访问策略*

输出显示两个 CAP：Secure Room Policy 和 Main Policy。每个策略都有一个 `CapId` 和 `Rules` 属性。展开 `Rules` 后，可以查看规则名称、描述及 `AppliesTo` 条件。`AppliesTo` 用于判断规则是否适用于当前资源；字段为空表示该规则不附加适用性条件。示例中的 Secure Rule 要求资源属性 `EnableSecure` 的值为 1，代码清单 7-32 将创建这一属性。

相关资料：[Central Authorization Policy Rule](https://learn.microsoft.com/en-us/windows/win32/secauthz/central-authorization-policy-rule)、[AppContainer 概述与授权模型](https://learn.microsoft.com/en-us/windows/win32/secauthz/implementing-an-appcontainer)、[CreateRestrictedToken](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createrestrictedtoken)、[NtObjectManager 中 Set-NtSecurityDescriptorDacl 的参数定义](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/main/NtObjectManager/NtSecurityFunctions.ps1)。


接下来查看 Secure Rule 的有效安全描述符。其 DACL 包含一条 `AllowedCallback` ACE。只有条件表达式成立时，这条 ACE 才会向 *Everyone* 授予完全访问权限。表达式要求用户声明 `clearance` 的值为 `TS/ST3`，同时要求设备声明 `location` 的值为 `Secure`。

下面通过代码清单 7-31 展示 CAP 规则如何参与访问检查。将这段代码放在代码清单 7-2 的本地 DACL 检查成功分支中，并置于最终成功返回之前。示例用于说明 CAP ID 查询、规则适用性判断，以及多个适用规则的授权结果如何共同限制最终访问。

这是一个教学实现，尚未覆盖 Exception Expression、Recovery CAP、Staging Policy 审计、`MAXIMUM_ALLOWED` 和对象类型结果列表。原生 MS-DTYP 算法会针对每条适用 CAPR，使用替换了 DACL 的安全描述符重新执行 `EvaluateTokenAgainstDescriptor`，其中包含特权处理、所有者隐含权限和 DACL 检查。代码清单 7-31 仅调用 `Get-DiscretionaryAccess`，所以它只演示 CAPR DACL 的授权交集。

```
❶ if (!(Test-NtAccessMask $Context.RemainingAccess -Empty)) {
    return Get-AccessResult STATUS_ACCESS_DENIED
}

❷ $capid = $SecurityDescriptor.ScopedPolicyId
if ($null -eq $capid) {
    return Get-AccessResult STATUS_SUCCESS $Context.Privileges $DesiredAccess
}

❸ $policy = Get-CentralAccessPolicy -CapId $capid.Sid
if ($null -eq $policy) {
    # 原生 Windows 会区分“未配置 CAP”和“CAP ID 未匹配”两种情况。
    # 已配置 CAP 但找不到该 ID 时，会使用 Recovery CAP。
    # 本示例无法区分这两种情况，因此采用失败关闭策略。
    return Get-AccessResult STATUS_ACCESS_DENIED
}

❹ $effective_access = $DesiredAccess
foreach($rule in $policy.Rules) {
    # 本示例未实现 Exception Expression。
    # 原生模型中，匹配的例外只豁免当前 CAPR，不豁免其他 CAPR 或资源 DACL。
    if ($rule.AppliesTo -ne "") {
        $resource_attrs = $null
        if ($SecurityDescriptor.ResourceAttributes.Count -gt 0) {
            $resource_attrs = $SecurityDescriptor.ResourceAttributes.ResourceAttribute
        }
      ❺ if (!(Test-NtAceCondition -Token $Token -Condition $rule.AppliesTo
-ResourceAttribute $resource_attrs)) {
            continue
        }
    }
    $new_sd = Copy-NtSecurityDescriptor $SecurityDescriptor
  ❻ Set-NtSecurityDescriptorDacl $new_sd $rule.Sd.Dacl

    $Context.SecurityDescriptor = $new_sd
    $Context.RemainingAccess = $DesiredAccess

  ❼ Get-DiscretionaryAccess $Context
  ❽ $effective_access = $effective_access -band (-bnot $Context.RemainingAccess)
}

❾ if (Test-NtAccessMask $effective_access -Empty) {
    return Get-AccessResult STATUS_ACCESS_DENIED
}
❿ return Get-AccessResult STATUS_SUCCESS $Context.Privileges $effective_access
```

*代码清单 7-31：中央访问策略检查*

首先确认资源本地 DACL 已满足全部请求权限。如果 `RemainingAccess` 仍包含未获授予的访问位，本次访问就已经失败，函数直接返回 `STATUS_ACCESS_DENIED`❶。随后，从安全描述符的 SACL 中读取 `ScopedPolicyId` ACE❷。该 ACE 保存资源关联的 CAP ID。如果安全描述符中没有这条 ACE，说明该资源没有通过作用域策略 ID 关联 CAP，本阶段便保留本地访问检查的结果。

接下来，使用 CAP ID 查询本机已部署的中央访问策略❸。原生访问检查会区分两种情况：系统没有配置 CAP 时，不执行中央策略检查；系统已配置 CAP，但资源指定的 CAP ID 无法匹配时，则使用 Recovery Central Access Policy 进行检查。本例的 `Get-CentralAccessPolicy -CapId` 只返回匹配的策略，无法区分“未配置 CAP”和“CAP ID 未匹配”，也未实现 Recovery CAP。因此，示例在查询不到策略时采用失败关闭处理并返回拒绝。这是教学实现的保守处理方式。

将 `$effective_access` 初始化为原始请求掩码 `DesiredAccess`❹，然后逐条检查策略中的规则。`AppliesTo` 为空时，表示规则没有附加资源适用性条件；如果存在表达式，函数便调用 `Test-NtAceCondition`，并传入资源安全描述符中的 Resource Attribute 信息进行求值❺。表达式不成立，说明当前规则不适用于该资源，循环便继续检查下一条规则。

对于每条适用的规则，先复制资源安全描述符，再将该规则安全描述符中的 DACL 替换到副本中❻。这样既保留了资源的所有者、组和 SACL 等信息，又能使用 CAPR 的 DACL 执行授权检查。`Set-NtSecurityDescriptorDacl` 的第一个参数是要修改的安全描述符，第二个参数是要写入的 DACL。随后，函数依据该规则执行访问检查❼，并从 `$effective_access` 中移除本轮未能获得的访问位❽。每条适用规则都会进一步限制最终访问掩码；某项权限一旦未通过适用规则的检查，后续规则就不能重新授予它。

处理完所有规则后，检查 `$effective_access` 是否为空❾。若为空，表示本地 DACL 虽然满足请求，但所有适用 CAPR 的交集没有留下任何可授予的访问位，因此返回 `STATUS_ACCESS_DENIED`。若掩码仍包含访问位，则返回 `STATUS_SUCCESS`，并将交集结果作为最终授予的访问权限❿。

中央访问策略通常用于文件服务器上的资源。下面的示例展示如何在安全描述符中构造资源属性 ACE 和作用域策略 ID ACE，以演示 CAP 所需的 SACL 信息。实际能否在其他对象类型上强制执行 CAP，取决于对应资源管理器是否支持动态访问控制及相关策略处理；不能仅凭安全描述符中存在这两类 ACE，就推断任意对象类型都会执行 CAP。代码清单 7-32 使用注册表键展示安全描述符的构造和设置过程。

```
PS> $sd = New-NtSecurityDescriptor
❶ PS> $attr = New-NtSecurityAttribute "EnableSecure" -LongValue 1
❷ PS> Add-NtSecurityDescriptorAce $sd -Type ResourceAttribute -Sid "WD"
-SecurityAttribute $attr -Flags ObjectInherit, ContainerInherit
PS> $capid = "S-1-17-3260955821-1180564752-1365479606-2616254494"
❸ PS> Add-NtSecurityDescriptorAce $sd -Type ScopedPolicyId -Sid $capid
-Flags ObjectInherit, ContainerInherit
PS> Format-NtSecurityDescriptor $sd -SecurityInformation Attribute, Scope
Type: Generic
Control: SaclPresent
<Resource Attributes>
 - Type  : ResourceAttribute
 - Name  : Everyone
 - SID   : S-1-1-0
 - Mask  : 0x00000000
 - Access: Full Access
 - Flags : ObjectInherit, ContainerInherit
 - Attribute: "EnableSecure",TI,0x0,1

<Scoped Policy ID>
 - Type  : ScopedPolicyId
 - Name  : S-1-17-3260955821-1180564752-1365479606-2616254494
 - SID   : S-1-17-3260955821-1180564752-1365479606-2616254494
 - Mask  : 0x00000000
 - Access: Full Access
 - Flags : ObjectInherit, ContainerInherit

❹ PS> Enable-NtTokenPrivilege  SeSecurityPrivilege
❺ PS> Set-Win32SecurityDescriptor $sd MACHINE\SOFTWARE\PROTECTED
-Type RegistryKey -SecurityInformation Scope, Attribute
```

*代码清单 7-32：为注册表项启用 Secure Room Policy*

首先，创建名为 `EnableSecure` 的资源安全属性，并将其值设为 Int64 类型的 `1`❶。随后将该属性写入安全描述符 SACL 中的 `SYSTEM_RESOURCE_ATTRIBUTE_ACE`❷，使规则的 `AppliesTo` 表达式能够读取该资源属性。接着，从 `Get-CentralAccessPolicy` 的输出中取得 CAP ID，并将其写入 `SYSTEM_SCOPED_POLICY_ID_ACE`❸。最后格式化安全描述符，检查资源属性和作用域策略 ID 是否正确。

接下来，将资源属性和作用域策略 ID 写入目标资源❺。本例使用注册表键，因此必须先创建 `MACHINE\SOFTWARE\PROTECTED`。`SecurityInformation` 参数指定 `Scope` 和 `Attribute`，分别对应作用域策略 ID 与资源属性信息。设置 SACL 中这些信息需要 `ACCESS_SYSTEM_SECURITY` 访问权，因此先启用 `SeSecurityPrivilege`❹。

此示例重点展示如何构造并设置资源属性及作用域策略 ID。CAP 的典型强制执行场景是受支持的文件服务器资源；注册表键示例不能单独证明注册表资源管理器会像文件系统一样执行 CAP。若要验证某类资源上的实际强制执行行为，必须结合对应资源管理器的动态访问控制支持和真实 Windows 环境进行测试。

最后，CAPR 可以同时配置有效安全描述符和暂存安全描述符。暂存描述符用于在正式实施规则前评估候选授权变更。启用 Central Access Policy Staging 高级审核后，系统会额外执行暂存 DACL 的访问检查，并将结果与有效策略的结果比较；两者存在差异时记录审计事件。该过程用于评估策略影响，不改变当前访问请求的实际授权结果。

### 实际示例

本节通过两个示例，说明如何观察 Windows 的访问检查结果。第一个示例使用前文介绍的教学实现，展示不同令牌和访问请求如何影响检查结果；第二个示例使用 NtObjectManager，查询当前令牌对系统对象能够获得的访问权限。

#### 使用 Get-PSGrantedAccess 命令

前文使用 `Get-PSGrantedAccess` 逐步展示了访问检查的主要阶段，并将教学实现封装在本书配套材料 *chapter_7_access_check_impl.psm1* 中。下面通过几个访问请求，观察安全描述符、访问令牌和已启用特权如何影响最终检查结果。

`Get-PSGrantedAccess` 是用于说明访问检查流程的教学实现，并不等同于 Windows 原生访问检查，也没有覆盖所有请求类型和对象类型检查结果。它的主要用途是帮助读者把前文介绍的概念联系起来：通过观察各阶段对 `RemainingAccess` 的处理，可以理解特权、所有者身份和 DACL 如何共同影响访问结果。

以下示例需要使用具有 UAC 拆分令牌的管理员账户。首先使用该账户的筛选令牌执行普通访问检查，再取得与之关联的链接令牌，并在链接令牌上启用 `SeTakeOwnershipPrivilege`。比较两次检查结果，可以看到该特权如何满足 `WRITE_OWNER` 请求。




```
❶ PS> Import-Module ".\chapter_7_access_check_impl.psm1"
❷ PS> $sd = New-NtSecurityDescriptor "O:SYG:SYD:(A;;GR;;;WD)"
-Type File -MapGeneric
PS> $type = Get-NtType File
PS> $desired_access = Get-NtAccessMask -FileAccess GenericRead 
-MapGenericRights
❸ PS> Get-PSGrantedAccess -SecurityDescriptor $sd
-GenericMapping $type.GenericMapping -DesiredAccess $desired_access
Status               Privileges                 GrantedAccess
------               ----------                 -------------
STATUS_SUCCESS       {}                         1179785

❹ PS> $desired_access = Get-NtAccessMask -FileAccess WriteOwner
PS> Get-PSGrantedAccess -SecurityDescriptor $sd
-GenericMapping $type.GenericMapping -DesiredAccess $desired_access
Status               Privileges                 GrantedAccess
------               ----------                 -------------
❺ STATUS_ACCESS_DENIED {}                         0

❻ PS> $token = Get-NtToken -Linked
❼ PS> Enable-NtTokenPrivilege -Token $token SeTakeOwnershipPrivilege
PS> Get-PSGrantedAccess -Token $token -SecurityDescriptor $sd
-GenericMapping $type.GenericMapping -DesiredAccess $desired_access
Status               Privileges                 GrantedAccess
------               ----------                 -------------
❽ STATUS_SUCCESS       {SeTakeOwnershipPrivilege} 524288
```


*代码清单 7-33：使用 Get-PSGrantedAccess 命令*

首先导入包含 `Get-PSGrantedAccess` 的模块❶。示例假定模块文件位于当前目录；如果文件位于其他位置，需要相应调整路径。随后创建一个文件对象的安全描述符，将所有者和主组设置为 `SYSTEM`，并在 DACL 中向 *Everyone* 授予 `GenericRead`❷。

接下来，使用文件对象对应的 `GenericMapping`，将 `GenericRead` 请求映射为文件对象的具体访问位，并执行访问检查❸。由于没有指定 `-Token`，函数使用当前有效令牌。该令牌属于 *Everyone*，因此能够匹配 DACL 中的读取允许 ACE，检查结果为 `STATUS_SUCCESS`。

随后将请求改为 `WriteOwner`❹。安全描述符的所有者是 `SYSTEM`，当前筛选令牌既不匹配该 Owner SID，DACL 中也没有授予 `WRITE_OWNER` 的 ACE。因此，令牌无法通过所有者规则或 DACL 获得该权限，检查返回 `STATUS_ACCESS_DENIED`，授予掩码为 0❺。

为了观察特权的作用，示例取得当前筛选令牌关联的链接令牌❻。UAC 拆分令牌机制会为管理员账户提供关联的完整令牌；普通标准用户通常没有可用的链接令牌。随后，在链接令牌上启用 `SeTakeOwnershipPrivilege`❼，再次请求 `WriteOwner`。访问检查的特权处理阶段识别到该特权已启用，便可用它满足 `WRITE_OWNER` 请求。因此，这次检查返回 `STATUS_SUCCESS`，授予掩码包含 `WriteOwner`❽。`Privileges` 列记录了本次检查实际使用的特权。

获得 `WRITE_OWNER` 表示调用者通过访问检查，具备请求修改对象所有者的权限。但这并不意味着可以不受限制地指定任意所有者 SID。实际修改可以通过 `SetSecurityInfo` 或 `SetNamedSecurityInfo` 完成，并在 `SECURITY_INFORMATION` 中指定 `OWNER_SECURITY_INFORMATION`。所有者 SID 的选择还受到令牌权限约束：未启用 `SeRestorePrivilege` 时，调用者通常只能指定自己的用户 SID，或令牌中具有 `SE_GROUP_OWNER` 属性的组 SID；启用 `SeRestorePrivilege` 后，才可以指定其他有效的用户或组 SID。

还要区分不同的安全描述符修改权限：`WRITE_OWNER` 用于请求修改 Owner 字段；修改 DACL 需要 `WRITE_DAC`；写入文件数据则需要相应的文件数据访问权。

如果希望进一步观察这些概念之间的关系，可以在调试器中逐步执行 `Get-PSGrantedAccess`，查看特权检查、所有者检查和 DACL 检查如何影响剩余访问掩码。也可以改变安全描述符中的 Owner SID、DACL ACE 或请求访问掩码，比较不同条件下的结果。



参考：[SeAccessCheck](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/nf-wdm-seaccesscheck)、[SeTakeOwnershipPrivilege](https://learn.microsoft.com/en-us/windows/win32/secauthz/privilege-constants)、[SetNamedSecurityInfo](https://learn.microsoft.com/en-us/windows/win32/api/aclapi/nf-aclapi-setnamedsecurityinfow)。

#### 计算资源的授予访问权限

分析实际系统对象时，可以使用 NtObjectManager 提供的 `Get-NtGrantedAccess`。该命令会根据对象类型采用相应的 `GenericMapping`，将通用访问权转换为该对象类型对应的具体访问掩码。默认情况下，如果没有指定 `-Access`，命令会请求 `MAXIMUM_ALLOWED`，由 Windows 根据令牌和安全描述符计算该主体能够获得的最大访问权限。代码清单 7-34 在第 6 章对象枚举示例的基础上，读取对象安全描述符并计算当前令牌的访问结果。




```
PS> function Get-NameAndGrantedAccess {
    [CmdletBinding()]
    param(
        [parameter(Mandatory, ValueFromPipeline)]
        $Entry,
        [parameter(Mandatory)]
        $Root
    )

    PROCESS {
        $sd = Get-NtSecurityDescriptor -Path $Entry.Name -Root $Root
-TypeName $Entry.NtTypeName -ErrorAction SilentlyContinue
        if ($null -ne $sd) {
          ❶ $granted_access = Get-NtGrantedAccess -SecurityDescriptor $sd
            if (!(Test-NtAccessMask $granted_access -Empty)) {
                $props = @{
                    Name = $Entry.Name;
                    NtTypeName = $Entry.NtTypeName
                    GrantedAccess = $granted_access
                }

                New-Object -TypeName PSObject -Prop $props
            }
        }
    }
}

PS> Use-NtObject($dir = Get-NtDirectory \BaseNamedObjects) {
    Get-NtDirectoryEntry $dir | Get-NameAndGrantedAccess -Root $dir
}
Name                               NtTypeName  GrantedAccess
----                               ----------  -------------
SM0:8924:120:WilError_03_p0        Semaphore   QueryState, ModifyState, ...
CLR_PerfMon_DoneEnumEvent          Event       QueryState, ModifyState, ...
msys-2.0S5-1888ae32e00d56aa        Directory   Query, Traverse, ...
SyncRootManagerRegistryUpdateEvent Event       QueryState, ModifyState, ...
--snip--
```


*代码清单 7-34：枚举对象并获取其授予访问权限*

参考：[Get-NtGrantedAccess 实现（NtObjectManager）](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/main/NtObjectManager/Cmdlets/Object/GetGrantedAccessCmdletBase.cs)、[Get-NtGrantedAccess 参数实现](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/main/NtObjectManager/Cmdlets/Object/GetNtGrantedAccessCmdlet.cs)。

该脚本由代码清单 6-37 修改而来。与原脚本只检查对象的 Owner SID 不同，这里将对象安全描述符传递给 `Get-NtGrantedAccess`，让系统根据访问令牌和 DACL 执行访问检查❶。未指定 `-Token` 时，命令使用当前有效令牌，并以 Identification 级别的模拟令牌执行检查。未指定 `-Access` 时，命令请求 `MAXIMUM_ALLOWED`，因此输出表示该令牌依据对象安全描述符能够获得的最大访问掩码。

这里得到的是根据指定令牌和安全描述符计算出的访问检查结果，而不是某个已打开句柄实际获得的访问权限。若要检查其他主体，可以通过 `-Token` 传入相应的访问令牌。命令需要查询并复制该令牌，因此传入的令牌句柄必须具有相应的访问权限。

### 总结

本章围绕 Windows 如何决定主体能否访问对象展开。访问检查会综合考虑访问令牌中的用户与组身份、特权和完整性级别，以及安全描述符中的所有者信息、DACL 和其他适用的安全策略，最终确定请求能够获得哪些访问权限。

本章还介绍了受限令牌、Write-restricted Token 和 LowBox 令牌如何改变访问检查过程，解释普通 SID、Restricting SID、Package SID 与 Capability SID 在授权中的不同作用。最后，通过对象类型访问检查和中央访问策略，进一步说明 Windows 如何将授权控制细化到对象、属性以及企业资源层面。

## 8. 其他访问检查使用场景

访问检查通常用于确定调用者能否打开某个对象，以及打开后能够执行哪些操作。但 Windows 也会在其他安全场景中使用访问检查，将它作为判断调用者身份和权限状态的辅助机制。本章将介绍几种这样的用途。

首先介绍遍历检查，了解系统如何判断调用者能否沿目录或对象命名空间到达目标资源；随后讨论句柄复制时何时需要重新执行访问检查。接着，说明内核如何利用访问检查识别沙箱调用者，并限制其查询敏感内核信息或执行危险操作的能力。最后介绍用于批量检查资源访问权限的 PowerShell 命令。

### 遍历检查

访问对象目录或文件系统目录等层级资源时，系统必须沿路径逐级查找，才能到达最终对象。路径中的目录或容器构成了访问路径上的中间节点，系统可以对这些节点执行遍历检查，以判断调用者是否有权继续向下查找。此类检查发生在 I/O 管理器或对象管理器解析路径的过程中。图 8-1 展示了通过路径 *ABC\\QRS\\XYZ\\OBJ* 打开 OMNS 对象时涉及的遍历检查。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure8-1.webp)

图8-1：访问OBJ所需的遍历检查

如图所示，在到达 *OBJ* 之前，需要经过 *ABC*、*QRS* 和 *XYZ* 等中间目录。路径解析过程中，系统会检查相应目录的安全描述符，判断调用者是否具有继续遍历所需的访问权。对象管理器命名空间（OMNS）中的目录和文件系统目录都可以通过访问控制规则允许或拒绝遍历。例如，若 *QRS* 拒绝调用者的遍历访问，路径解析就会在该处失败，如图 8-2 所示。

![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure8-2.webp)

图8-2：遍历检查在QRS处被阻止

如果本次访问需要执行遍历检查，那么即使调用者有权访问 *XYZ* 和 *OBJ*，只要不能通过中间容器 *QRS*，就无法沿完整路径 *ABC\\QRS\\XYZ\\OBJ* 打开目标。这里的前提是系统确实检查了该中间容器的遍历权限。

在文件系统里，沿已知路径通过一个目录、列出该目录的内容、打开最终文件，是三项不同的操作。允许遍历不意味着允许列目录，能否打开最终文件也仍取决于对文件本身的访问检查。逐级检查中间目录会增加路径解析开销；接下来介绍 Windows 如何在适用时跳过这一步。

#### SeChangeNotifyPrivilege特权

[`SeChangeNotifyPrivilege`（绕过遍历检查）](https://learn.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/bypass-traverse-checking)通常默认启用。它只让调用者在解析路径时跳过中间目录的遍历权限检查，不授予列目录或访问最终对象的权限。代码清单 8-1 使用对象管理器命名空间（OMNS）里的目录对象演示这一行为。




```
PS> $path = "\BaseNamedObjects\ABC\QRS\XYZ\OBJ"
❶ PS> $os = New-NtMutant $path -CreateDirectories
❷ PS> Enable-NtTokenPrivilege SeChangeNotifyPrivilege
PS> Test-NtObject $path
True

PS> $sd = New-NtSecurityDescriptor -EmptyDacl
❸ PS> Set-NtSecurityDescriptor "\BaseNamedObjects\ABC\QRS" $sd Dacl
PS> Test-NtObject $path
❹ True

❺ PS> Disable-NtTokenPrivilege SeChangeNotifyPrivilege
PS> Test-NtObject $path
False

❻ PS> Test-NtObject "OBJ" -Root $os[1]
True
```


*代码清单 8-1：测试SeChangeNotifyPrivilege以绕过遍历检查*

首先创建一个 Mutant 对象，并通过 `-CreateDirectories` 自动创建路径中缺少的父目录❶。随后启用 `SeChangeNotifyPrivilege`❷，再使用 `Test-NtObject` 检查能否打开该 Mutant。此时检查成功，说明对象可以通过给定路径访问。

接着，为 *QRS* 目录设置一个空 DACL❸。空 DACL 不包含任何允许 ACE，因此普通访问检查不会授予对该目录的访问权，包括遍历所需的访问权。然而，再次执行路径打开时仍然成功❹。这是因为令牌启用了 `SeChangeNotifyPrivilege`，系统绕过了中间目录的遍历检查。

随后禁用该特权，再次尝试打开 Mutant❺。由于 *QRS* 的空 DACL 阻止遍历检查，路径解析失败。最后，示例将 *XYZ* 目录句柄作为 `-Root` 参数，使用相对路径打开 Mutant❻。此时查找从 *XYZ* 开始，不再经过 *QRS*，因此只要后续路径和目标对象的访问检查通过，仍然可以成功打开。

#### 有限检查

当 `SeChangeNotifyPrivilege` 未启用时，内核会先对适用的目录对象执行 `SeFastTraverseCheck`。该快速检查依据令牌标志和 DACL 中的特定 ACE 判断能否直接放行遍历请求。返回 `TRUE` 时，调用方跳过完整访问检查；返回 `FALSE` 时，调用方继续执行 `SeAccessCheck`，由完整的主体上下文和 DACL 决定最终访问结果。代码清单 8-2 用 PowerShell 展示快速检查的简化逻辑。




```
function Get-FastTraverseCheck {
    Param(
      ❶ $TokenFlags,
        $SecurityDescriptor,
        $AccessMask
    )

  ❷ if ($SecurityDescriptor.DaclNull) {
        return $true
    }
  ❸ if (($TokenFlags -band "IsFiltered, IsRestricted") -ne 0) {
        return $false
    }
    $sid = Get-Ntsid -KnownSid World
    foreach($ace in $SecurityDescriptor.Dacl) {
      ❹ if ($ace.IsInheritOnly -or !$ace.IsAccessGranted($AccessMask)) {
            continue
        }
      ❺ if ($ace.IsDeniedAce) {
            return $false
        }
      ❻ if ($ace.IsAllowedAce -and $ace.Sid -eq $sid) {
            return $true
        }
    }
  ❼ return $false
}
```


*代码清单 8-2：SeFastTraverseCheck的PowerShell实现*

函数接收三个参数：令牌标志、安全描述符，以及本次检查所需的遍历访问掩码❶。之所以将访问掩码作为参数，是因为对象管理器目录和文件系统目录使用的遍历权限并不相同；调用者必须提供与目标对象类型对应的访问位。

首先检查安全描述符是否具有 NULL DACL。NULL DACL 表示 DACL 不限制访问，因此快速检查直接返回允许❷。随后检查令牌是否带有 `IsFiltered` 或 `IsRestricted` 标志❸。任一标志存在时，快速检查返回 `FALSE`，调用方转入完整访问检查。内核从调用者的令牌对象读取这些标志；用户模式程序也可以通过令牌对象的 `Flags` 属性查询，如代码清单 8-3 所示。

```
PS> $token = Get-NtToken -Pseudo -Primary
PS> $token.Flags
VirtualizeAllowed, IsFiltered, NotLow

PS> $token.ElevationType
Limited
```

*代码清单 8-3：查询令牌标志*

注意，输出中包含 `IsFiltered` 标志。即使当前进程并非运行在通常所说的受限令牌沙箱中，该标志也可能出现。进一步查看 `ElevationType`，结果为 `Limited`，说明当前令牌是 UAC 管理员账户日常使用的筛选令牌。

对于 UAC 管理员账户，LSASS 通过 `NtFilterToken` 创建日常使用的筛选令牌，并移除或禁用部分管理员组身份。该令牌带有 `IsFiltered` 标志，但没有 Restricting SID，因此不带 `IsRestricted` 标志。`SeFastTraverseCheck` 检测到 `IsFiltered` 后返回 `FALSE`，随后由完整访问检查根据筛选令牌中的 SID 和目标目录的 ACE 判定遍历权限。`IsFiltered` 决定快速检查路径，不直接决定最终访问结果。

接下来，函数按顺序检查 DACL 中的 ACE。如果 ACE 仅用于继承，或其访问掩码不包含本次要求的遍历权限，就跳过该 ACE❹。遇到适用的拒绝 ACE 时，快速检查立即返回 `FALSE`❺；该快速路径不再判断拒绝 ACE 中的 SID。遇到允许 ACE 时，只有其 SID 为 *Everyone*（S-1-1-0），快速检查才返回 `TRUE`❻。遍历完所有 ACE 仍未找到直接放行条件时，函数返回 `FALSE`❼，调用方随后执行完整访问检查。

这项快速检查不会逐一确认调用者的令牌是否启用了 *Everyone* 组，而是利用令牌标志作出简化判断：正常情况下，过滤令牌会被前面的 `IsFiltered` 检查排除。匿名令牌是一个特殊情况，它不包含通常的 *Everyone* 组身份，但并不因此自动带有这里检查的过滤标志。

现在，让我们转向访问检查的另一个用途：在分配重复句柄时考虑授予的访问权限。

### 句柄复制访问检查

创建或打开内核对象并返回句柄时，系统通常会执行访问检查，以确定句柄能够获得哪些权限。那么，复制一个已经存在的句柄时，是否也会重新检查？这取决于新句柄请求的访问权限。

如果新句柄保留原句柄已有的访问掩码，或者只请求其中一部分权限，系统不需要重新授予额外权限，因此通常不会再次执行访问检查。相反，如果新句柄请求了原句柄不具备的访问位，内核就需要根据对象的安全描述符重新执行访问检查，判断这些新增权限是否可以授予。

句柄复制涉及源进程和目标进程。请求新增访问权限时，内核依据目标进程的安全上下文执行访问检查，而不是沿用源进程取得原句柄时的授权结果。若执行复制的线程处于模拟状态，线程模拟令牌也会参与主体上下文的确定；这一情况将在后面的“线程的进程上下文”一节说明。

![句柄复制时的访问检查分支](./image/diagrams/handle-duplication-access-check.svg)

*补充示意图：请求权限不超过源句柄时可直接复制；请求新增权限时，需要通过句柄标志检查及相应的完整访问检查。*

代码清单 8-4 演示了这种句柄复制访问检查行为。




```
PS> $sd = New-NtSecurityDescriptor -EmptyDacl
❶ PS> $m = New-NtMutant -Access ModifyState, ReadControl -SecurityDescriptor $sd
❷ PS> Use-NtObject($m2 = Copy-NtObject -Object $m) {
    $m2.GrantedAccess
}
ModifyState, ReadControl

PS> $mask = Get-NtAccessMask -MutantAccess ModifyState
❸ PS> Use-NtObject($m2 = Copy-NtObject -Object $m -DesiredAccessMask $mask) {
    $m2.GrantedAccess
}
ModifyState

❹ PS> Use-NtObject($m2 = Copy-NtObject -Object $m -DesiredAccess GenericAll) {
    $m2.GrantedAccess
}
Copy-NtObject : (0xC0000022) - {Access Denied}
A process has requested access to an object, ...
```


*代码清单 8-4：测试句柄复制访问检查行为*

首先创建一个具有空 DACL 的 Mutant 对象，并在创建时请求 `ModifyState` 和 `ReadControl`❶。`New-NtMutant` 返回的初始句柄具有这两项请求权限；空 DACL 不包含授予这些权限的 ACE。对象所有者还可以依据所有者规则获得 `ReadControl` 和 `WriteDac`。随后复制句柄，不指定新的访问掩码，复制得到的句柄保留原句柄已有的授予权限❷。

接下来，复制时只请求 `ModifyState`❸。新句柄仍然获得该权限，说明系统只是从原句柄已授予的访问掩码中取出所请求的子集，无须针对对象重新执行 DACL 访问检查。最后，尝试将新句柄的访问权限提升为 `GenericAll`❹。由于请求包含原句柄不具备的访问位，内核必须重新执行访问检查；空 DACL 无法为这些新增权限提供允许 ACE，因此操作返回拒绝访问。

如果创建 Mutant 时没有指定安全描述符，对象就不会使用本例中的空 DACL 限制访问。此时，后续请求更高访问权限的句柄复制可能成功，因为对象的安全属性允许该访问。

不过，在向低权限进程传递未命名对象的句柄时，仅仅降低第一次复制时的访问掩码并不足以确保目标进程永远无法提升权限。若对象没有可限制访问的安全描述符，目标进程可能再次复制该句柄，并请求更多访问权限。代码清单 8-5 展示 `Copy-NtObject -NoRightsUpgrade` 如何为新句柄设置禁止权限升级属性。




```
PS> $m = New-NtMutant -Access ModifyState
PS> Use-NtObject($m2 = Copy-NtObject -Object $m -DesiredAccess GenericAll) {
    $m2.GrantedAccess
}
ModifyState, Delete, ReadControl, WriteDac, WriteOwner, Synchronize

PS> Use-NtObject($m2 = Copy-NtObject -Object $m -NoRightsUpgrade) {
    Use-NtObject($m3 = Copy-NtObject -Object $m2 -DesiredAccess GenericAll) {}
}
Copy-NtObject : (0xC0000022) - {Access Denied}
A process has requested access to an object, ...
```


*代码清单 8-5：测试 OBJ_NO_RIGHTS_UPGRADE 句柄属性*

首先创建一个未命名的 Mutant 对象，并只为初始句柄请求 `ModifyState`。由于对象没有关联的安全描述符，随后复制句柄并请求 `GenericAll` 仍然成功，新句柄因此获得了 Mutant 对象支持的全部访问权限。

接下来，使用 `Copy-NtObject -NoRightsUpgrade` 复制原句柄。这里的 `NoRightsUpgrade` 对应对象管理器句柄属性 `OBJ_NO_RIGHTS_UPGRADE`，它不是 `NtDuplicateObject` 的 `Options` 参数中的 `DUPLICATE_*` 选项，而是附着在新句柄表项上的属性。由于没有指定新的访问掩码，新句柄仍只具有 `ModifyState`。然后尝试从这个新句柄再次复制，并请求 `GenericAll`。这次操作直接失败。

这里的拒绝并非来自对象安全描述符的 DACL 检查，而是因为内核在句柄表项上记录了禁止权限升级的标志。此后，任何试图通过该句柄请求更多访问权限的复制操作都会被拒绝，从而避免接收方利用再次复制来扩大句柄权限。

句柄复制时对访问权限处理不当，可能形成安全漏洞。一个例子是 CVE-2019-0943：某个负责缓存字体文件信息的特权服务，将 Section 对象句柄以只读权限复制给沙箱进程，但没有阻止接收方通过再次复制句柄请求更高权限。沙箱进程因此能够取得可写的 Section 句柄，并将其映射为可写内存，进而修改特权服务使用的状态，突破原有隔离边界。微软通过在句柄复制过程中使用 `NoRightsUpgrade` 标志，阻止接收方提升句柄权限，修复了这一问题。

#### 线程的进程上下文

每个线程都隶属于一个进程。通常，内核执行访问检查时，会根据线程所属的进程找到该进程的主令牌，并将其作为访问检查的主体上下文之一。不过，线程还可能处于另一个进程的地址空间上下文中。这个当前进程上下文表示线程此刻正在使用哪个进程的地址空间和相关资源，与线程原本隶属的进程并不是同一个概念。

大多数情况下，线程所属的进程与当前进程上下文相同。但内核在处理某些操作时，可能临时切换线程的当前进程上下文，以便访问另一个进程的地址空间或句柄表。句柄复制就是一个例子：内核先从源进程的句柄表中取得对象句柄，再切换到目标进程的上下文，在目标进程的句柄表中创建新句柄。因此，分析此类操作时，必须区分线程的归属关系与操作执行时的当前进程上下文。

这种上下文切换与线程模拟令牌结合时，会产生需要特别注意的结果。调用线程若正在模拟一个对对象具有更高权限的身份，并在此状态下调用 `NtDuplicateObject`，访问检查所使用的安全主体上下文可能同时包含目标进程的主令牌和线程当前的模拟令牌。模拟令牌可能成为实际参与访问检查的主体，从而使新增权限检查依据模拟身份通过，而不是依据目标进程的主令牌通过。

因此，不能仅凭“句柄将被复制到哪个进程”就推断访问检查一定只使用目标进程的主令牌。线程模拟状态也可能影响检查结果。不过，这属于具体内核实现路径的行为，不应被应用程序当作稳定的权限委派机制；安全设计应明确控制句柄的授予掩码，并避免依赖这一实现细节。

遍历检查和句柄复制中的访问检查通常不会直接呈现在用户界面中，但它们都会影响单个对象能否被访问，以及句柄能够携带哪些权限。接下来讨论的沙箱令牌检查则更进一步：它并非只判断某个对象能否被打开，而是识别调用者是否处于受限的安全环境，并据此限制一类信息查询和系统操作。

### 沙箱令牌检查

从 Windows 8 开始，Windows 增加了针对受限调用者的检查，以便内核组件识别运行在沙箱或其他受限安全上下文中的代码。这对于网页浏览器、文档阅读器等需要处理互联网不可信内容的应用尤其重要：即使应用已经运行在沙箱中，内核仍需防止它通过信息查询接口或特殊对象操作获取额外的系统信息和权限。

内核提供 `ExIsRestrictedCaller`，用于检查当前调用者是否属于受限调用者；用户模式则可以通过 NTDLL 中的 `RtlCheckSandboxedToken`，针对指定令牌查询沙箱状态。两者都基于访问检查判断安全上下文是否满足系统定义的非沙箱条件，但检查对象不同：`ExIsRestrictedCaller` 检查当前调用者的主体上下文；`RtlCheckSandboxedToken` 接收令牌句柄，因此可以检查不属于当前线程的令牌。

`ExIsRestrictedCaller` 和 `RtlCheckSandboxedToken` 用于判断安全主体是否满足系统定义的非沙箱条件。早期 Windows 版本通过构造带有 Medium 完整性标签的安全描述符，并执行访问检查完成判定；较新版本提供 `TokenIsSandboxed` 令牌信息类，供用户模式接口查询。本节的 PowerShell 示例展示早期基于访问检查的判定模型。模拟令牌的模拟级别会影响访问检查能否取得有效的主体上下文，接口错误状态应与沙箱判定结果分别处理。代码清单 8-6 展示该教学模型。




```
PS> $type = New-NtType -Name "Sandbox" -GenericRead 0x20000 
-GenericAll 0x1F0001
PS> $sd = New-NtSecurityDescriptor -NullDacl -Owner "SY" -Group "SY" 
-Type $type
PS> Set-NtSecurityDescriptorIntegrityLevel $sd Medium -Policy NoReadUp
PS> Get-NtGrantedAccess -SecurityDescriptor $sd -Access 0x20000 -PassResult
Status               Granted Access Privileges
------               -------------- ----------
STATUS_SUCCESS       GenericRead    NONE

PS> Use-NtObject($token = Get-NtToken -Duplicate -IntegrityLevel Low) {
    Get-NtGrantedAccess -SecurityDescriptor $sd -Access 0x20000
-Token $token -PassResult
}
Status               Granted Access Privileges
------               -------------- ----------
STATUS_ACCESS_DENIED None           NONE
```


*代码清单 8-6：沙箱令牌的访问检查*

首先，使用 `New-NtType` 定义一个仅用于本次访问检查的虚拟对象类型，并为它指定通用访问权限映射。示例只定义 `GenericRead` 和 `GenericAll`，因为这里关注的是读取访问，其他通用权限并不参与判断。这个类型只存在于 PowerShell 的 NtObjectManager 环境中，并不是向内核注册了新的对象类型。

随后创建一个具有 NULL DACL 的安全描述符，并将 Owner 和 Group 设置为 *SYSTEM*。在本例的访问检查模型中，NULL DACL 会允许普通令牌通过 DACL 阶段，但 AppContainer 还需要满足额外的包身份授权条件，因此不能仅凭 NULL DACL 获得访问。受限令牌则不一定会因这一条件而被拒绝。

为了识别其他类型的低权限令牌，示例又为安全描述符设置 Medium 完整性级别，并采用 `NoReadUp` 策略。这样，完整性级别低于 Medium 的令牌在请求映射到 `GenericRead` 的访问位时，会受到 MIC 的限制。LowBox 的完整性检查行为与普通低完整性令牌不同，因此示例还依赖 AppContainer 的额外身份授权条件来区分这类令牌。

需要注意，这个教学构造并不能覆盖 Windows 对所有沙箱令牌的完整分类。例如，具有 Medium 完整性级别的受限令牌可能通过这里的访问检查。该结果说明本例只是对内核判断思路的近似演示，不能将它视为 `ExIsRestrictedCaller` 或 `RtlCheckSandboxedToken` 的完整替代实现。

接下来，使用 `Get-NtGrantedAccess` 以当前令牌执行检查。该令牌通过访问检查并获得 `GenericRead`。再换成 Low 完整性级别的令牌执行相同检查，MIC 的 `NoReadUp` 限制使请求失败。这个结果说明该低完整性令牌符合本例构造的受限条件。

实际内核检查还会考虑调用线程的模拟状态。对于某些模拟级别（例如 Identification 级别）的模拟令牌，`SeAccessCheck` 无法按普通主体访问检查方式使用它，相关接口会据此返回错误或将调用者视为受限调用者。因此，不能仅凭代码清单 8-6 的简化模型判断所有模拟令牌的沙箱状态；内核接口还会应用额外的主体上下文规则。

当这些接口判断调用者属于受限调用者时，内核中的相关组件会限制某些敏感操作，例如：

- 仅列出可直接访问的进程和线程。
- 阻止访问已加载的内核模块。
- 枚举打开的句柄及其内核对象地址。
- 创建任意文件和对象管理器符号链接。
- 创建具有更多访问权限的新受限令牌。

例如，在代码清单 8-7中，我们在模拟低完整性级别令牌时查询句柄，但被拒绝访问。




```
PS> Invoke-NtToken -Current -IntegrityLevel Low {
    Get-NtHandle -ProcessId $pid
}
Get-NtHandle : (0xC0000022) - {Access Denied}
A process has requested access to an object, ...
```


*代码清单 8-7：模拟低完整性级别令牌时查询句柄信息*

应用程序通过 NTDLL 导出的 `RtlCheckSandboxedToken`，传入令牌句柄查询沙箱状态。NtObjectManager 将该查询封装为令牌对象的 `IsSandbox` 属性。该属性先查询 `TokenIsSandboxed` 令牌信息类；系统不支持该信息类时，再根据令牌类型复制为模拟令牌或调用 `RtlCheckSandboxedToken` 完成查询。`IsSandbox` 是 NtObjectManager 提供的统一接口，底层查询路径由系统版本和令牌类型决定。实现参见 [NtToken.cs](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/main/NtCoreLib/NtToken.cs)。代码清单 8-8 展示该属性的用法。




```
PS> Use-NtObject($token = Get-NtToken) {
    $token.IsSandbox
}
False

PS> Use-NtObject($token = Get-NtToken -Duplicate -IntegrityLevel Low) {
    $token.IsSandbox
}
True
```


*代码清单 8-8：检查令牌的沙箱状态*

`Get-NtProcess`返回的进程对象具有`IsSandboxToken`属性。在内部，此属性打开进程的令牌并调用`IsSandbox`。我们可以使用此属性轻松发现哪些进程处于沙箱中，例如使用代码清单 8-9中的脚本。




```
PS> Use-NtObject($ps = Get-NtProcess -FilterScript {$_.IsSandboxToken}) {
    $ps | ForEach-Object {Write-Host "$($_.ProcessId) $($_.Name)"}
}
7128 StartMenuExperienceHost.exe
7584 TextInputHost.exe
4928 SearchApp.exe
7732 ShellExperienceHost.exe
1072 Microsoft.Photos.exe
7992 YourPhone.exe
```


*代码清单 8-9：枚举当前用户的所有沙箱进程*

这些检查的目的不仅是阻止直接访问受保护对象，还包括减少沙箱进程能够收集的系统内部信息，并限制可能被用于扩大权限的操作。例如，限制对系统句柄信息的查询，可以减少内核对象地址泄露的机会；这些地址一旦被攻击者掌握，可能被用于辅助利用内核内存破坏漏洞。限制创建任意符号链接和提升句柄权限，也有助于缩小沙箱逃逸的攻击面。

以上介绍了访问检查在资源打开之外的几种用途。本章最后介绍一组批量检查命令，说明如何对大量系统资源执行访问检查，并快速了解当前令牌能够访问哪些对象。

### 自动化访问检查

上一章介绍了如何使用 `Get-NtGrantedAccess` 检查一组内核对象的授予访问权限。如果要检查文件等其他资源类型，就需要针对相应资源编写不同的枚举和打开逻辑。为了避免重复编写这些流程，NtObjectManager 还提供了专门的批量访问检查命令。

对一组资源批量执行访问检查，是评估系统安全配置和攻击面的常见需求。NtObjectManager 提供了多个命令来自动完成资源枚举、打开和访问检查。这些命令均以 `Get-Accessible` 开头，可以使用 `Get-Command` 一次列出，如代码清单 8-10 所示。



```
PS> Get-Command Get-Accessible* | Format-Wide
Get-AccessibleAlpcPort                       Get-AccessibleDevice
Get-AccessibleEventTrace                     Get-AccessibleFile
Get-AccessibleHandle                         Get-AccessibleKey
Get-AccessibleNamedPipe                      Get-AccessibleObject
Get-AccessibleProcess                        Get-AccessibleScheduledTask
Get-AccessibleService                        Get-AccessibleToken
Get-AccessibleWindowStation                  Get-AccessibleWnf
```


*代码清单 8-10：列出 Get-Accessible\* 命令*

后续章节还会介绍其中一些命令。本节重点介绍 `Get-AccessibleObject`：它可以从指定的对象管理器命名空间（OMNS）路径开始枚举对象，并对每个对象执行访问检查。根据参数设置，命令可以报告令牌能够获得的最大访问权限，也可以筛选出能够授予指定访问掩码的对象。

访问检查不必局限于当前 PowerShell 进程的令牌。还可以指定其他主体所使用的令牌，命令支持以下几种令牌来源：

- 令牌对象
- 进程对象
- 进程名称
- 进程 ID
- 进程命令行

如果没有指定其他令牌来源，命令默认使用当前进程的主令牌。随后，它从给定的 OMNS 路径开始枚举对象，并针对指定令牌逐个执行访问检查。检查成功的对象会以结构化对象的形式输出，其中包含令牌标识、授予的访问权限和对象名称等信息。代码清单 8-11 展示了一个简单示例。



```
PS> Get-AccessibleObject -Path "\"
TokenId Access                     Name
------- ------                     ----
C5856B9 GenericExecute|GenericRead    \
```


*代码清单 8-11：从 OMNS 根获取可访问对象*

本例从 OMNS 根目录开始执行检查，输出包含三个主要字段：

- **TokenId**：参与访问检查的令牌标识符，可用于区分不同令牌产生的结果。
- **Access**：该令牌获得的访问权限，以通用访问权限名称表示。
- **Name**：本次检查的对象名称。

表格输出只展示了 `Get-AccessibleObject` 结果对象中的部分字段。若要查看完整属性，可以使用 `Format-List` 等格式化命令。还可以通过 `Format-NtSecurityDescriptor` 查看访问检查所依据的安全描述符副本，如代码清单 8-12 所示。



```
PS> Get-AccessibleObject -Path \ | Format-NtSecurityDescriptor -Summary
<Owner> : BUILTIN\Administrators
<Group> : NT AUTHORITY\SYSTEM
<DACL>
Everyone: (Allowed)(None)(Query|Traverse|ReadControl)
NT AUTHORITY\SYSTEM: (Allowed)(None)(Full Access)
BUILTIN\Administrators: (Allowed)(None)(Full Access)
NT AUTHORITY\RESTRICTED: (Allowed)(None)(Query|Traverse|ReadControl)
```


*代码清单 8-12：显示用于访问检查的安全描述符*

由于我们在这里对目录运行了命令，您可能想知道它是否也会列出目录中包含的对象。默认情况下不会；该命令将路径作为对象打开并执行访问检查。如果您想递归检查目录中的所有对象，则需要指定 `Recurse` 参数。`Get-AccessibleObject` 命令还接受 `Depth` 参数，您可以使用它来指定最大递归深度。如果您以非管理员用户身份运行递归检查，可能会看到许多警告，如 代码清单 8-13 所示。



```
PS> Get-AccessibleObject -Path "\" -Recurse
WARNING: Couldn't access \PendingRenameMutex - Status: STATUS_ACCESS_DENIED
WARNING: Couldn't access \ObjectTypes - Status: STATUS_ACCESS_DENIED
--snip--
```


*代码清单 8-13：递归枚举对象时的警告*

可以通过将 `-WarningAction` 设置为 `Ignore` 隐藏这些警告，但不建议在分析时直接忽略它们。常规路径是先读取对象的安全描述符，再使用指定令牌计算该对象能够授予的访问权限；读取安全描述符通常需要 `READ_CONTROL`。如果当前句柄不具备该权限，命令会尝试复制或重新打开对象；在仍无法取得安全描述符时，还可能在目标令牌的模拟上下文中请求 `MAXIMUM_ALLOWED`，直接依据新句柄返回的授予掩码判断是否满足筛选条件。只有这些路径都无法完成时，该对象才无法被检查。因此，递归枚举时出现警告，表示命令无法按当前路径完成该对象的检查，不应直接理解为该对象对目标令牌一定不可访问。当前实现会同时使用进程主令牌和对应的模拟令牌：能够读取安全描述符时，以主令牌计算访问结果；需要在目标主体上下文中重新打开对象时，则使用模拟令牌。相关处理可参阅 [GetAccessibleObjectCmdlet.cs](https://github.com/googleprojectzero/sandbox-attacksurface-analysis-tools/blob/main/NtObjectManager/Cmdlets/Accessible/GetAccessibleObjectCmdlet.cs)。

因此，提升执行命令的权限可以扩大可检查对象的范围。可以使用管理员令牌运行命令；若要尽可能完整地枚举系统对象，还可以通过 `Start-Win32ChildProcess` 以 *SYSTEM* 身份启动 PowerShell。

需要区分用于枚举和打开对象的进程，与用于评估访问权限的令牌。默认情况下，命令使用调用者的令牌执行访问检查。如果当前 PowerShell 以管理员身份运行，结果可能反映管理员权限，而不是普通用户日常使用时的访问范围。此时可以指定另一个进程的令牌进行检查。例如，下面的命令仍由当前管理员进程递归枚举和打开对象，但使用 Explorer 进程的令牌计算访问权限：


```
PS> Get-AccessibleObject -Path \ -ProcessName explorer.exe -Recurse
```

实际分析时，通常只关心某些类型或名称的对象。若先对整个命名空间执行访问检查，再筛选结果，会产生大量不必要的工作。`Get-AccessibleObject` 因此提供了多个筛选参数，可以在枚举和检查过程中缩小目标范围：

- **TypeFilter**：指定要检查的 NT 对象类型名称。
- **Filter**：限制尝试打开的对象名称，可使用通配符。
- **Include**：筛选最终输出中要包含的对象名称。
- **Exclude**：指定从最终输出中排除的对象名称。
- **Access**：只输出获得指定访问掩码的对象。

例如，下面的命令递归检查 OMNS 根路径下的 Mutant 对象，并筛选出能够获得 `GenericAll` 访问权限的对象：

```
PS> Get-AccessibleObject -Path \ -TypeFilter Mutant -Access GenericAll -Recurse
```

默认情况下，只有指定的访问掩码全部获得授予时，对象才会出现在结果中。指定 `-AllowPartialAccess` 后，只要对象获得了请求掩码中的部分访问位，也会输出该对象；若要查看所有被检查对象，包括没有获得任何请求访问权的对象，则可以使用 `-AllowEmptyAccess`。

### 实际示例

让我们通过一些实际示例来总结本章中你学到的命令。

#### 简化对象的访问检查

上一章使用 `Get-NtGrantedAccess` 对内核对象执行访问检查时，需要先取得对象的安全描述符，再将安全描述符和对象类型对应的通用权限映射传给命令。

如果已经持有对象句柄，则可以直接使用 `-Object` 参数调用 `Get-NtGrantedAccess`，不必手动提取安全描述符。代码清单 8-14 展示了这一用法。




```
PS> $key = Get-NtKey HKLM\Software -Win32Path -Access ReadControl
PS> Get-NtGrantedAccess -Object $key
QueryValue, EnumerateSubKeys, Notify, ReadControl
```


*代码清单 8-14：对对象执行访问检查*

使用 `-Object` 参数时，命令会从句柄取得对象的安全描述符，并根据对象类型选择相应的通用权限映射。这样可以减少手动准备安全描述符和映射结构时出现的错误。

#### 查找可写的 Section 对象

Windows 使用 Section 对象表示可由一个或多个进程映射的内存区域。若特权进程为 Section 配置了过于宽松的安全描述符，低权限进程就可能获得打开该对象并映射其内容的权限。如果共享区域中保存着特权进程信任的数据或控制信息，低权限进程便可能修改这些内容，影响特权进程的行为，进而形成安全问题。

CVE-2014-6349 展示了这类问题的风险：Internet Explorer 的沙箱配置未能正确保护某个共享 Section 对象，使沙箱进程能够以可写方式访问该区域，从而破坏沙箱边界。发现此类问题的一种方法，是检查低权限令牌能否对命名 Section 对象获得 `MapWrite` 权限，再进一步分析这些对象是否包含可影响特权组件的数据。代码清单 8-15 使用 `Get-AccessibleObject` 自动查找此类可写 Section。




```
❶ PS> $access = Get-NtAccessMask -SectionAccess MapWrite -AsGenericAccess
❷ PS> $objs = Use-NtObject($token = Get-NtToken -Duplicate 
-IntegrityLevel Low) {
  ❸ Get-AccessibleObject -Win32Path "\" -Recurse -Token $token
-TypeFilter Section -Access $access
}
PS> $objs | ForEach-Object {
  ❹ Use-NtObject($sect = Get-NtSection -Path $_.Name) {
      Use-NtObject($map = Add-NtSection $sect -Protection ReadWrite 
-ViewSize 4096) {
         Write-Host "$($sect.FullPath)"
         Out-HexDump -ShowHeader -ShowAscii -HideRepeating -Buffer $map | 
Out-Host
      }
    }
}
\Sessions\1\BaseNamedObjects\windows_ie_global_counters
00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  - 0123456789ABCDEF
-------------------------------------------------------------------
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00  - ................
-> REPEATED 1 LINES
00 00 00 00 00 00 00 00 00 00 00 00 1C 00 00 00  - ................
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00  - ................
--snip--
```


*代码清单 8-15：枚举低完整性级别令牌的可写 Section 对象*

首先，取得 Section 对象的 `MapWrite` 访问掩码，并将其转换为通用访问权限表示❶。`Get-AccessibleObject` 需要使用通用访问掩码进行筛选，因为它会枚举不同类型的对象，而每种对象类型的具体访问位并不相同。随后，复制当前用户的令牌，并将其完整性级别设置为 Low，构造一个用于本次检查的低完整性令牌❷。

接着，将低完整性令牌和目标访问掩码传给 `Get-AccessibleObject`，并使用 `-Win32Path "\" -Recurse` 从 Win32 对象命名空间根路径开始递归枚举❸。通过 `-TypeFilter Section` 和 `-Access $access`，结果会限制为该令牌能够获得 `MapWrite` 权限的 Section 对象。

最后，遍历筛选出的 Section 对象，输出对象名称，并尝试以读写方式映射其内容❹。示例最多映射前 4,096 字节，再将这些内容以十六进制形式显示。需要区分两件事：访问检查表明令牌是否获得了 Section 的 `MapWrite` 权限；实际映射还取决于 Section 创建时的属性及映射请求是否满足系统要求。因此，某个对象即使通过了访问检查，也不意味着后续的读写映射一定成功。

这个示例可作为查找可写 Section 的起点。除了低完整性令牌，也可以使用普通用户令牌进行检查，以发现普通用户能够访问、但由更高权限组件创建或使用的共享内存对象。类似方法也可以用于其他命名内核对象：选择对象类型、确定需要检查的访问掩码，再结合适当的令牌批量执行访问检查。

### 总结

本章介绍了访问检查在常规对象打开之外的几种用途。遍历检查决定调用者能否沿目录层级到达目标对象；句柄复制时的访问检查则用于判断新句柄能否获得超出原句柄范围的权限。通过这些机制，Windows 不仅控制对象本身的访问，也控制对象访问路径和句柄权限的传递。

随后，本章介绍了内核如何识别受限或沙箱化的调用者，并据此限制敏感信息查询及可能扩大权限的操作。最后，借助 `Get-Accessible` 系列命令，可以批量枚举资源并评估不同令牌能够获得的访问权限。这些机制共同说明，Windows 的访问控制不仅发生在打开对象的瞬间，也贯穿资源查找、句柄传递和系统信息访问等过程。

至此，我们完成了对 Windows 访问检查机制及其扩展用途的讨论。下一章将介绍 SRM 的另一项重要职责——安全审计，说明系统如何记录资源访问行为，并利用这些记录进行安全监控与调查。

## 9. 安全审计

访问检查决定某次操作是否能够获得所请求的权限；安全审计则负责记录符合审计条件的访问活动及安全配置变更。管理员可以配置系统审计策略，并在资源的 SACL 中指定需要监控的主体、访问类型以及成功或失败条件。系统据此生成安全事件，记录相关主体、进程、对象和访问信息。这些记录有助于调查异常访问、发现不恰当的安全配置，并追踪对敏感资源的操作。

访问检查有结果，不等于系统一定会写入审计事件。以文件和注册表的对象访问为例，需要相应的审计子类别已启用，而且本次操作匹配有效 SACL 中的审计 ACE。登录等其他类别由其各自的审计策略控制，不以目标文件存在 SACL 为前提。

本章首先介绍安全事件日志中与对象访问相关的事件，然后说明如何配置系统级和每用户审计策略，以及如何控制对审计策略本身的访问。最后，我们将通过 SACL 中的审计 ACE，观察系统如何记录对象访问和句柄操作。

![Windows 对象访问审计的生成条件](./image/diagrams/audit-generation-flow.svg)

*补充示意图：DACL 决定访问是否获准；系统审计策略、SACL 审计 ACE 和访问结果共同决定是否生成审计事件。*

### 安全事件日志

Windows 不会无条件记录每一次访问检查。只有审计策略和对象 SACL 的配置同时满足要求时，相关访问活动才会生成审计事件。事件通常写入 Windows 的*安全日志*；读取该日志需要相应权限，通常由管理员或被明确授权的主体执行。

与对象访问和句柄操作相关的常见安全事件包括：

- **4656**：请求对象句柄。事件记录请求的访问权限及访问检查结果；它本身并不证明后续操作已经执行。
- **4658**：关闭对象句柄。
- **4659**：请求对象句柄，并带有删除意图。
- **4660**：删除对象。
- **4661**：请求对 SAM 对象或其他受支持对象的句柄。
- **4663（成功）**：记录对象上的具体访问权已被使用；该事件只记录成功访问，不产生失败事件。
- **4690**：尝试复制对象句柄。
- **4715**：对象的审计策略（SACL）已更改。
- **4907**：对象的审计设置已更改。

Windows 根据对象类型、已启用的审计子类别、有效 SACL 中的审计 ACE 和实际操作生成相应事件。事件 4656 记录句柄请求；事件 4663 记录访问权的实际使用；事件 4715 和 4907 记录 SACL 或对象审核设置变更。分析对象访问时，应按事件语义和 Handle ID、进程标识及时间顺序关联记录。

对象访问审计由系统审计策略和有效 SACL 共同控制。系统必须启用对应的高级审计策略子类别；有效 SACL 必须包含与主体、访问掩码及成功或失败结果匹配的审计 ACE。有效 SACL 可以来自对象自身，也可以来自适用的全局 SACL。内核对象访问还需要启用 **Audit Kernel Object** 子类别。独立设置 **Audit: Audit the access of global system objects**（`AuditBaseObjects`）决定新建命名内核对象时是否自动应用默认 SACL。本章实验直接为 Mutant 设置 SACL，因此不依赖该默认设置。

#### 配置系统审计策略

并非所有审计子类别在默认配置下都处于关闭状态；不同 Windows 版本和系统角色可能具有不同的默认设置。不过，内核对象访问审计通常不会在没有明确配置的情况下全面启用。企业环境一般通过组策略集中配置高级审计策略，再将设置应用到域成员计算机。

独立计算机也可以通过*本地安全策略*配置审计。审计策略分为传统审计策略和高级审计策略；高级审计策略将审计配置细分为类别及子类别，可以分别控制成功和失败事件，提供比传统策略更精细的控制。本章重点介绍高级审计策略。

如果在 PowerShell 中运行 `secpol.msc` 命令打开本地安全策略编辑器，可以查看高级审计策略的当前配置，如 图 9-1 所示。



![img](./image/02.PART%20II%20THE%20WINDOWS%20SECURITY%20REFERENCE%20MONITOR/Figure9-1.webp)

图 9-1：显示高级审计策略的安全策略编辑器

图中显示的类别当前没有配置本地审计设置。为了观察审计事件的生成过程，本章将使用 PowerShell 临时修改所需的审计策略，再执行相应的对象访问操作。

域组策略管理的计算机在刷新策略时会重新应用域中配置的审计设置，本地修改会被有效组策略覆盖。运行 `gpupdate.exe /force` 可以立即刷新策略。实验结束后，应按记录的原始配置恢复审计策略。

高级审计策略采用类别和子类别两级结构。类别用于组织相关审计功能，真正控制审计行为的是各个子类别。可以使用 `Get-NtAuditPolicy` 查看系统支持的顶层类别，如代码清单 9-1 所示。




```
PS> Get-NtAuditPolicy
Name               SubCategory Count
----               -----------------
System             5
Logon/Logoff       11
Object Access      14
Privilege Use      3
Detailed Tracking  6
Policy Change      6
Account Management 6
DS Access          4
Account Logon      4
```


*代码清单 9-1：顶层审计策略类别*

输出列出了类别名称及其包含的子类别数量。每个类别还具有唯一的 GUID，可用于在脚本或管理工具中准确引用类别。默认表格没有显示该字段，可以通过选择 `Id` 属性查看，如代码清单 9-2 所示。




```
PS> Get-NtAuditPolicy | Select-Object Name, Id
Name               Id
----               --
System             69979848-797a-11d9-bed3-505054503030
Logon/Logoff       69979849-797a-11d9-bed3-505054503030
Object Access      6997984a-797a-11d9-bed3-505054503030
--snip--
```


*代码清单 9-2：显示类别 GUID*

使用 `-ExpandCategory` 可以展开指定类别，查看其子类别及当前策略状态。代码清单 9-3 选择 System 类别，并列出其包含的子类别。




```
PS> Get-NtAuditPolicy -Category System -ExpandCategory
Name                      Policy
----                      ------
Security State Change     Unchanged
Security System Extension Unchanged
System Integrity          Unchanged
IPsec Driver              Unchanged
Other System Events       Unchanged
```


*代码清单 9-3：显示审计策略的子类别*

也可以通过 `-CategoryGuid` 使用类别 GUID 选择类别。审计策略实际应用于子类别，每个子类别可以设置以下状态：

- **Unchanged（未更改）**：作为设置参数时，表示保留该子类别现有的策略；作为查询结果时，表示该子类别当前没有启用成功或失败审计。
- **Success（成功）**：记录符合条件的成功审计事件。
- **Failure（失败）**：记录符合条件的失败审计事件。
- **None（无）**：不为该子类别启用成功或失败审计。

这里的“成功”和“失败”表示子类别所覆盖操作的审计结果。文件打开失败只有在有效 SACL 中存在匹配主体、访问类型和失败结果的审计 ACE 时，才会生成失败审计事件。

代码清单 9-3 的查询成功时，`Unchanged` 表示该子类别当前未启用成功或失败审计。作为设置参数时，`Unchanged` 表示保留现有策略。NtObjectManager 在查询失败且调用方选择不抛出错误时，会以默认枚举值 `Unchanged` 返回；因此，使用查询结果判断策略状态时，应同时检查查询是否成功。代码清单 9-4 启用 Object Access 类别下各子类别的成功和失败审计。修改系统审计策略需要相应权限，本例通过启用 `SeSecurityPrivilege` 执行操作。




```
PS> Enable-NtTokenPrivilege SeSecurityPrivilege
PS> Set-NtAuditPolicy -Category ObjectAccess -Policy Success, 
Failure -PassThru
Name                           Policy
----                           ------
File System                    Success, Failure
Registry                       Success, Failure
Kernel Object                  Success, Failure
SAM                            Success, Failure
Certification Services         Success, Failure
Application Generated          Success, Failure
Handle Manipulation            Success, Failure
File Share                     Success, Failure
Filtering Platform Packet Drop Success, Failure
Filtering Platform Connection  Success, Failure
Other Object Access Events     Success, Failure
Detailed File Share            Success, Failure
Removable Storage              Success, Failure
Central Policy Staging         Success, Failure
```

*代码清单 9-4：设置策略并查看生成的 ObjectAccess 审计策略列表*

本例将 Object Access 类别下的所有子类别设置为同时审计成功和失败事件。执行此类策略修改需要启用 `SeSecurityPrivilege`。如果只想调整某一项审计功能，可以使用 `-SubCategoryName` 指定子类别名称，或使用 `-SubCategoryGuid` 指定其 GUID，而不必修改整个类别。

通过 `-PassThru` 可以查看修改后的子类别对象及其策略状态。输出中的 File System、Registry 和 Kernel Object 分别控制相应对象类型的系统级审计；实际记录哪些访问，仍由对象的有效 SACL 决定。

实验结束后，可以使用以下命令关闭 Object Access 类别的审计设置：


```
PS> Set-NtAuditPolicy -Category ObjectAccess -Policy None
```


`Set-NtAuditPolicy -Category ObjectAccess -Policy None` 会关闭 Object Access 类别下的全部子类别。实验前应保存原始策略；清理时按原始状态逐项恢复，避免覆盖实验前已经启用的审计配置。

#### 配置每用户审计策略

除系统范围的审计策略外，Windows 还支持针对单个用户设置审计策略。它可以为特定用户额外启用成功或失败审计，也可以在适用条件下排除该用户的某类审计事件。每用户策略的状态包括：

- **Unchanged（未更改）**：不设置该用户的覆盖项，沿用系统范围的审计策略。
- **SuccessInclude（包含成功）**：即使系统策略未启用成功审计，也为该用户启用成功审计。
- **SuccessExclude（排除成功）**：对该用户抑制成功审计，即使系统策略启用了成功审计。
- **FailureInclude（包含失败）**：即使系统策略未启用失败审计，也为该用户启用失败审计。
- **FailureExclude（排除失败）**：对该用户抑制失败审计，即使系统策略启用了失败审计。
- **None（无）**：对该用户显式关闭该子类别的审计；它不同于 `Unchanged`，不会恢复为系统范围策略。

每用户审计策略通过包含和排除标志调整指定用户的系统审计结果。包含标志优先于对应的排除标志。对本地 Administrators 组成员，排除标志不构成可靠的审计屏蔽；设计审计策略时，应将管理员账户的审计要求配置在系统策略层面。

配置每用户策略时，将用户 SID 传递给 `Set-NtAuditPolicy -User`。该参数要求具体用户帐户的 SID，不能使用 *Administrators* 这样的组 SID，也不能使用 *SYSTEM* 等服务主体 SID。

代码清单 9-5 为当前用户配置了每用户策略。您必须以管理员身份运行这些命令。




```
PS> Enable-NtTokenPrivilege SeSecurityPrivilege
PS> $sid = Get-NtSid
PS> Set-NtAuditPolicy -Category ObjectAccess -User $sid -UserPolicy 
SuccessExclude
PS> Get-NtAuditPolicy -User $sid -Category ObjectAccess -ExpandCategory
Name          User           Policy
----          ----           ------
File System   GRAPHITE\admin SuccessExclude
Registry      GRAPHITE\admin SuccessExclude
Kernel Object GRAPHITE\admin SuccessExclude
SAM           GRAPHITE\admin SuccessExclude
--snip--
```


*代码清单 9-5：配置每用户审计策略*

本例取得当前用户的 SID，并为 Object Access 类别下的子类别设置 `SuccessExclude`，只抑制该用户的成功审计，失败审计仍按有效策略处理。要移除该用户的全部每用户审计策略，使用 `auditpol /remove /user:<SID>`。`None` 只关闭指定子类别的该用户审计设置，不会删除该用户的每用户策略对象：


```
PS> auditpol /remove "/user:{$sid}"
```


相关 API 定义与命令参考：[AUDIT_POLICY_INFORMATION](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/ns-ntsecapi-audit_policy_information)、[AuditSetPerUserPolicy](https://learn.microsoft.com/en-us/windows/win32/api/ntsecapi/nf-ntsecapi-auditsetperuserpolicy)、[auditpol remove](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol-remove)。

您还可以使用 `Get-NtAuditPolicy` 的 `AllUser` 参数枚举所有已配置策略的用户，如 代码清单 9-6 所示。




```
PS> Get-NtAuditPolicy -AllUser
Name          User           SubCategory Count
----          ----           -----------------
System        GRAPHITE\admin 5
Logon/Logoff  GRAPHITE\admin 11
Object Access GRAPHITE\admin 14
--snip--
```


*代码清单 9-6：查询所有用户的每用户策略*

至此，我们已经分别设置了系统范围和每用户的审计策略。接下来需要了解：哪些主体有权读取或修改这些策略？Windows 通过审计策略专用的安全描述符和 `SeSecurityPrivilege` 共同控制这些操作。

### 审计策略安全性

查询或修改审计策略时，调用者可以使用已启用的 `SeSecurityPrivilege`；如果没有使用该特权，LSASS 则会依据审计策略安全描述符执行访问检查。因此，审计策略的管理权限并不只由“是否为管理员”决定，还取决于调用者是否启用了该特权，或是否通过安全描述符获得了相应访问权。

审计策略安全描述符定义了以下访问权限：

`SetSystemPolicy`  允许设置系统审计策略

`QuerySystemPolicy`  允许查询系统审计策略

`SetUserPolicy`  允许设置按用户的审计策略

`QueryUserPolicy`  允许查询按用户的审计策略

`EnumerateUsers`  允许枚举所有按用户的审计策略

`SetMiscPolicy`  允许设置杂项审计策略

`QueryMiscPolicy`  允许查询杂项审计策略

`SetMiscPolicy` 和 `QueryMiscPolicy` 也在 Windows SDK 中定义，但常见的审计策略管理流程通常不会直接使用它们。这里列出这两个权限，是为了完整呈现审计策略安全描述符所支持的访问类型。

作为管理员，您可以通过启用 `SeSecurityPrivilege` 并使用 `Get-NtAuditSecurity` 命令查询当前配置的安全描述符，如 代码清单 9-7 所示。



```
PS> Enable-NtTokenPrivilege SeSecurityPrivilege
PS> $sd = Get-NtAuditSecurity
PS> Format-NtSecurityDescriptor $sd -Summary -MapGeneric
<DACL>
❶ BUILTIN\Administrators: (Allowed)(None)(GenericRead)
NT AUTHORITY\SYSTEM: (Allowed)(None)(GenericRead)
```


*代码清单 9-7：查询并显示审计安全描述符*

将查询到的安全描述符传给 `Format-NtSecurityDescriptor`，可以看到其 DACL 当前只向 *Administrators* 和 *SYSTEM* 授予访问权❶，而且授予范围仅为 `GenericRead`。这意味着它们可以读取策略信息，却不能仅凭该 DACL 修改策略。

启用 `SeSecurityPrivilege` 后，调用者可以使用该特权执行相应的审计策略管理操作，而不再依赖 DACL 授予的普通访问权。若未启用该特权，则必须通过审计策略安全描述符获得相应的查询或设置权限。

> 注意
>
> *即使用户没有读取已配置审计策略的权限，仍可能查询到系统支持的高级审计类别和子类别名称；但这不代表其有权读取实际配置值。对于无法读取的设置，`Get-NtAuditPolicy` 可能返回 `Unchanged`，因此不能将该值直接解释为系统没有启用审计。*

如果您希望允许非管理员更改高级审计策略，可以使用 `Set-NtAuditSecurity` 命令更改安全描述符。以管理员身份运行 代码清单 9-8 中的命令。



```
PS> Enable-NtTokenPrivilege SeSecurityPrivilege
PS> $sd = Get-NtAuditSecurity
PS> Add-NtSecurityDescriptorAce $sd -Sid "LA" -Access GenericAll
PS> Set-NtAuditSecurity $sd
```


*代码清单 9-8：修改审计安全描述符*

首先读取现有的审计策略安全描述符，并向本地 *Administrators* 组添加允许 ACE，授予 `GenericAll`。随后使用 `Set-NtAuditSecurity` 写回修改后的安全描述符。完成后，本地管理员可以依据该 DACL 查询和修改审计策略，而不必为这些操作启用 `SeSecurityPrivilege`。

通常不应随意修改审计策略安全描述符，更不应向普通用户广泛授予写入权限。还要区分两类操作：安全描述符决定谁能查询或修改审计策略；而读取或修改审计策略安全描述符本身，则受到单独的特权要求保护。修改审计策略安全描述符需要启用 `SeSecurityPrivilege`，不能仅凭该描述符自身的 DACL 授权完成。

#### 配置资源 SACL

启用系统审计策略只是第一步。要决定具体记录哪些对象访问，还必须在对象的 SACL 中配置审计 ACE。审计 ACE 指定需要监控的主体、访问掩码，以及记录成功访问、失败访问或两者的条件。设置对象 SACL 通常需要启用 `SeSecurityPrivilege`。代码清单 9-9 通过创建带有审计 SACL 的 Mutant 对象，演示这一配置过程。



```
PS> $sd = New-NtSecurityDescriptor -Type Mutant
PS> Add-NtSecurityDescriptorAce $sd -Type Audit -Access GenericAll
-Flags SuccessfulAccess, FailedAccess -KnownSid World -MapGeneric
PS> Enable-NtTokenPrivilege SeSecurityPrivilege
PS> Clear-EventLog -LogName "Security"
PS> Use-NtObject($m = New-NtMutant "ABC" -Win32Path -SecurityDescriptor $sd) {
    Use-NtObject($m2 = Get-NtMutant "ABC" -Win32Path) {
    }
}
```


*代码清单 9-9：创建带有 SACL 的 Mutant 对象*

首先创建 Mutant 对象的安全描述符，并向 SACL 添加一条 Audit ACE。除普通审计 ACE 外，SACL 还支持对象审计 ACE 和回调审计 ACE，例如 `AuditObject` 与 `AuditCallback`。这些类型分别支持对象类型范围或条件表达式等更细粒度的审计控制。

审计 ACE 的匹配过程与 DACL 允许或拒绝 ACE 有相似之处，但目的不同：它不决定是否授予访问，而是决定某次访问尝试是否需要记录。系统会检查 ACE 中的 SID 是否与访问令牌中的用户或组身份匹配；用于拒绝访问的 `DenyOnly` SID 也可以参与审计 ACE 的主体匹配。随后，系统根据 ACE 的访问掩码与本次请求或实际授予的访问位，判断该 ACE 是否适用。*Everyone*（S-1-1-0）是特殊的通用主体 SID，可匹配通常属于该主体范围的访问令牌。

除 `InheritOnly` 等继承标志外，Audit ACE 还需要设置 `SuccessfulAccess`、`FailedAccess` 中的一个或两个标志。前者要求在符合条件的访问成功时记录事件，后者则要求在符合条件的访问失败时记录事件。若未设置这两个标志中的任何一个，该 ACE 就没有指定需要审计的结果类型。

随后创建带有该 SACL 的 Mutant 对象。由于设置对象 SACL 需要相应权限，示例在创建对象前启用 `SeSecurityPrivilege`。为了让实验输出更容易辨认，原示例清空了 Security 日志；**这一操作会删除现有安全审计记录，并可能影响事件调查，绝不能在生产系统或真实调查环境中执行**。实际操作应保留现有日志，改用事件时间范围、记录时间或其他筛选条件定位本次实验产生的事件。对象创建后，示例再次打开 Mutant，以触发与该访问尝试相匹配的审计记录。

现在，我们可以使用Get-WinEvent查询安全事件日志，传入事件ID 4656以查找生成的审计事件（代码清单 9-10）。




```
PS> $filter = @{logname = 'Security'; id = @(4656)}
PS> Get-WinEvent -FilterHashtable $filter | Select-Object -ExpandProperty Message
A handle to an object was requested.
Subject:
        Security ID:    S-1-5-21-2318445812-3516008893-216915059-1002
        Account Name:   user
        Account Domain: GRAPHITE
        Logon ID:       0x524D0

Object:
        Object Server:          Security
        Object Type:            Mutant
        Object Name:            \Sessions\2\BaseNamedObjects\ABC
        Handle ID:              0xfb4
        Resource Attributes:    -

Process Information:
        Process ID:     0xaac
        Process Name:   C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe

Access Request Information:
        Transaction ID:         {00000000-0000-0000-0000-000000000000}
        Accesses:               DELETE
                                READ_CONTROL
                                WRITE_DAC
                                WRITE_OWNER
                                SYNCHRONIZE
                                Query mutant state

        Access Reasons:                         -
        Access Mask:                            0x1F0001
        Privileges Used for Access Check:       -
        Restricted SID Count:                   0
```


*代码清单 9-10：查看Mutant对象的打开审计事件*

首先创建一个事件筛选条件，将日志限定为 Security，并将事件 ID 设为 4656。该事件表示系统收到对象句柄请求，并记录请求的访问权限及审计结果。随后使用 `Get-WinEvent` 查询匹配事件，并展开其消息内容。

事件消息首先给出事件类型，随后是 Subject（主体）信息，包括用户 SID、账户名、域名和登录会话 ID。审计记录中的账户名称是与该安全主体关联的账户信息，不应理解为内核在每次事件生成时都直接查询并拼接用户名；事件由安全审计基础设施收集和写入，相关账户信息由系统安全组件解析。

接下来是 Object（对象）部分，包含对象服务器、对象类型、对象名称和句柄 ID。示例中的对象类型为 Mutant，对象名称是其在对象管理器命名空间中的路径。句柄 ID 可用于将相关事件关联起来；在同一进程和相应句柄生命周期内，它通常可以与创建或打开操作返回的句柄值对应。随后，Process Information 给出发起请求的进程 ID 和映像路径。最后的 Access Request Information 列出请求的访问位、访问掩码、访问检查使用的特权以及受限 SID 数量等信息。

要特别注意，4656 记录的是句柄访问请求及其访问检查结果，不等同于证明对象上的后续操作已经执行。事件 4663（成功）则表示相应访问权已经实际使用，而且没有失败事件版本。调查时应结合两类事件及其 Handle ID、进程标识和时间顺序分析。

参考：[事件 4656：请求对象句柄](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4656)、[事件 4663：对象访问权已使用](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4663)、[Audit Generation](https://learn.microsoft.com/en-us/windows/win32/secauthz/audit-generation)。

如何区分审计成功和审计失败？可以查看事件的 `KeywordsDisplayNames` 属性。该字段会显示 `Audit Success` 或 `Audit Failure`，表示本次审计所记录的访问请求通过或未通过相应检查。它描述的是事件对应的审计结果，不应仅凭该字段推断后续所有对象操作都已成功执行。代码清单 9-11 展示了如何提取该属性。




```
PS> Get-WinEvent -FilterHashtable $filter | Select-Object KeywordsDisplayNames
KeywordsDisplayNames
--------------------
{Audit Success}
{Audit Failure}
--snip--
```


*代码清单 9-11：提取KeywordsDisplayNames以查看成功或失败状态*

如果本次对象打开审计要求在句柄关闭时生成通知，那么关闭句柄时还会产生事件 4658，如代码清单 9-12 所示。并非每一次句柄关闭都会生成该事件。




```
PS> $filter = @{logname = 'Security'; id = @(4658)}
PS> Get-WinEvent -FilterHashtable $filter | Select-Object -ExpandProperty Message
The handle to an object was closed.
Subject :
        Security ID:    S-1-5-21-2318445812-3516008893-216915059-1002
        Account Name:   user
        Account Domain: GRAPHITE
        Logon ID:       0x524D0

Object:
        Object Server:  Security
        Handle ID:      0xfb4

Process Information:
        Process ID:     0xaac
        Process Name:   C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe
```


*代码清单 9-12：查看Mutant对象句柄关闭时生成的审计事件*

与 4656 相比，4658 提供的对象信息较少，通常主要包含主体、进程和句柄 ID。分析时可以利用句柄 ID，并结合进程标识和时间顺序，将句柄关闭事件与先前的句柄请求事件关联起来。由于句柄值可能在进程中重复使用，关联时不应只依赖句柄 ID 一个字段。

用户模式程序还可以通过专门的系统调用主动请求生成对象审计记录，而不只是依赖普通对象访问过程中自动触发的审计。这类操作需要启用 `SeAuditPrivilege`；该特权通常授予 *SYSTEM*，普通管理员账户一般并不默认拥有。

`NtAccessCheckAndAuditAlarm` 可以在执行访问检查的同时，根据安全描述符中的审计规则生成相应记录。NtObjectManager 通过 `Get-NtGrantedAccess -Audit` 提供了对这一机制的访问，使示例能够在计算授予访问权限时同时演示审计参数。

另外，`NtOpenObjectAuditAlarm` 和 `NtCloseObjectAuditAlarm` 可以分别用于报告对象打开和关闭相关的审计信息。NtObjectManager 通过 `Write-NtAudit` 封装了这些调用。代码清单 9-13 以 *SYSTEM* 身份执行，展示如何手动提交一组对象审计信息。




```
❶ PS> Enable-NtTokenPrivilege SeAuditPrivilege -WarningAction Stop
PS> $owner = Get-NtSid -KnownSid Null
PS> $sd = New-NtSecurityDescriptor -Type Mutant -Owner $owner -Group $owner
PS> Add-NtSecurityDescriptorAce $sd -KnownSid World -Access GenericAll 
-MapGeneric
❷ PS> Add-NtSecurityDescriptorAce $sd -Type Audit -Access GenericAll
-Flags SuccessfulAccess, FailedAccess -KnownSid World -MapGeneric
❸ PS> $handle = 0x1234
❹ PS> $r = Get-NtGrantedAccess $sd -Audit -SubsystemName "SuperSecurity"
-ObjectTypeName "Badger" -ObjectName "ABC" -ObjectCreation
-HandleId $handle -PassResult
❺ PS> Write-NtAudit -Close -SubsystemName "SuperSecurity" -HandleId $handle
-GenerateOnClose:$r.GenerateOnClose
```


*代码清单 9-13：手动生成审计日志事件*

首先在当前主令牌上启用 `SeAuditPrivilege`❶。该示例要求调用进程自身具备并启用此特权；不能仅通过模拟另一个具有该特权的令牌来满足要求。因此，实验通常需要在以 *SYSTEM* 身份运行的 PowerShell 会话中执行。

启用特权后，先创建包含审计 ACE 的安全描述符，使其记录成功和失败的访问尝试❷。接着指定一个示例句柄 ID❸。这里的句柄 ID 只是手动审计流程使用的标识值，并不是实际打开的内核句柄。随后调用带有 `-Audit` 参数的 `Get-NtGrantedAccess`，并提供子系统名称、对象类型名称、对象名称和句柄 ID❹。由于这是用户模式主动提交的审计信息，这些名称由调用者提供，用于描述审计事件中的对象和子系统。

访问检查结果还包含 `GenerateOnClose` 属性，用于指示这次打开审计是否要求后续提交关闭通知。接着调用 `Write-NtAudit -Close`，由其封装的 `NtCloseObjectAuditAlarm` 提交关闭信息，并将 `GenerateOnClose` 的值传入❺。如果该值为 `False`，关闭通知仍可用于完成审计流程，但不会因此在安全日志中产生对应的关闭审计事件。

如果在运行 代码清单 9-13 中的命令时没有收到任何审计事件，请确保您已启用对象审计，如我们在 代码清单 9-4 中所做的那样。

#### Alarm ACE：保留的访问控制项

第 5 章的 ACE 类型列表中还包括一种名为 Alarm 的类型。它与 Audit ACE 一样属于 SACL 相关 ACE，但现代 Windows 文档将 `SYSTEM_ALARM_ACE` 标记为保留供将来使用。那么，为什么 Windows 仍然保留这一结构和相关类型定义？

关于 Alarm ACE 的历史用途，公开资料并没有给出完整解释。早期 Windows NT 内核曾包含对 Alarm ACE 类型的处理逻辑；后来 Windows XP 移除了相关检查。开发接口中还出现过 `AlarmCallback`、`AlarmObject` 和 `AlarmObjectCallback` 等变体，但这并不能证明这些变体曾在正式系统中提供可用的审计功能。现行文档将相关结构标记为保留或不支持，因此在现代 Windows 安全配置中，不应依赖 Alarm ACE 实现审计或告警。

一种可能的历史解释是，Alarm ACE 与 VMS 的安全模型有关。VMS 同样使用 ACL 和 ACE：审计 ACE 将事件写入审计日志，而警报 ACE 可以在启用相应安全通知后，将实时安全消息发送到系统控制台或操作员终端。Windows NT 的设计可能借鉴了这一概念，但现有证据不足以确认 Windows 曾完整实现相同的告警机制。如今，Windows 已有事件日志和 ETW 等成熟的事件记录与实时跟踪机制，因此 Alarm ACE 更适合作为安全描述符历史设计中的保留类型来理解，而不是现代 Windows 审计方案的一部分。

#### 配置全局 SACL

Windows 可以为文件系统或注册表定义[全局对象访问审计](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)。有效 SACL 由对象自身的 SACL 与对应类型的全局 SACL 共同形成。只要已启用相应的审计子类别，操作匹配两者中的任意一项，就可能生成审计事件；不要求对象也配置一份相同的审计 ACE。

全局 SACL 的适用范围较广，可能产生大量审计事件。如果没有明确的监控目标和日志分析能力，过度配置全局审计会增加日志负担，并使真正重要的事件难以识别，因此应谨慎使用。

您可以通过指定 `File` 或 `Key` 值到 `Get-NtAuditSecurity` PowerShell 命令的 `GlobalSacl` 参数来查询全局 SACL。您也可以使用 `Set-NtAuditSecurity` 命令修改全局 SACL，指定相同的 `GlobalSacl` 参数。要测试此行为，请以管理员身份运行 代码清单 9-14 中的命令。




```
PS> Enable-NtTokenPrivilege SeSecurityPrivilege
PS> $sd = New-NtSecurityDescriptor -Type File
PS> Add-NtSecurityDescriptorAce $sd -Type Audit -KnownSid World
-Access WriteData -Flags SuccessfulAccess
PS> Set-NtAuditSecurity -GlobalSacl File -SecurityDescriptor $sd
PS> Get-NtAuditSecurity -GlobalSacl File |
Format-NtSecurityDescriptor -SecurityInformation Sacl -Summary
<SACL>
Everyone: (Audit)(SuccessfulAccess)(WriteData)
```


*代码清单 9-14：设置和查询全局文件 SACL*

首先创建一个安全描述符，并在其 SACL 中添加一条 Audit ACE，指定对文件数据写入操作进行成功审计。随后使用 `Set-NtAuditSecurity -GlobalSacl File` 设置文件系统全局 SACL，再通过 `Get-NtAuditSecurity` 查询该配置，确认规则已保存。

如果要移除文件系统全局 SACL，可以向 `Set-NtAuditSecurity` 传入带有 NULL SACL 的安全描述符。需要区分 NULL SACL 与空 SACL：NULL SACL 表示安全描述符中没有定义 SACL；空 SACL 则表示 SACL 存在，但其中没有 ACE。两者都不会通过对象自身的 SACL 产生对象访问审计记录。**不要把 NULL SACL 类比为 NULL DACL**：NULL DACL 会取消 DACL 对访问的限制，而 NULL SACL 不会因此自动审计所有访问。下面创建用于移除全局 SACL 的安全描述符：


```
PS> $sd = New-NtSecurityDescriptor -NullSacl
```

### 实际示例

让我们通过一些实际示例来总结本章中你学到的命令。

#### 验证审计访问安全性

调查 Windows 系统是否遭到入侵时，除了检查可疑进程和对象访问记录，也应检查审计配置是否被未经授权地修改。攻击者若能关闭关键审计子类别，或改变审计策略安全描述符，就可能降低后续活动被记录的机会。因此，一个有价值的检查是确认普通用户是否意外获得了读取或修改审计策略的权限。

可以直接检查审计策略安全描述符，也可以使用 `Get-NtGrantedAccess` 根据指定令牌计算其能够获得的访问权限。代码清单 9-15 先读取审计策略安全描述符，再分别使用当前管理员令牌和移除了 Administrators 组的筛选令牌执行访问检查。




```
PS> Enable-NtTokenPrivilege SeSecurityPrivilege
PS> $sd = Get-NtAuditSecurity
PS> Set-NtSecurityDescriptorOwner $sd -KnownSid LocalSystem
PS> Set-NtSecurityDescriptorGroup $sd -KnownSid LocalSystem
PS> Get-NtGrantedAccess $sd -PassResult
Status         Granted Access Privileges
------         -------------- ----------
STATUS_SUCCESS GenericRead    NONE

PS> Use-NtObject($token = Get-NtToken -Filtered -Flags LuaToken) {
  Get-NtGrantedAccess $sd -Token $token -PassResult
}
Status               Granted Access Privileges
------               -------------- ----------
STATUS_ACCESS_DENIED 0              NONE
```


*代码清单 9-15：对审计策略安全描述符执行访问检查*

首先查询审计策略安全描述符，并补充 `Owner` 和 `Group` 字段。该命令返回的安全描述符未包含这两个字段；而访问检查需要完整的所有者和组信息，因此示例将它们设置为 *SYSTEM*。

随后将安全描述符传给 `Get-NtGrantedAccess`，以当前管理员令牌执行访问检查。结果显示，该令牌通过 DACL 获得 `GenericRead`，因此可以读取审计策略信息；但仅凭这一权限并不能修改策略。若要执行设置操作，还需要相应的写入权限，或启用 `SeSecurityPrivilege`。

最后，使用 `LuaToken` 创建筛选令牌，从中移除 *Administrators* 组，再次执行访问检查。示例结果为 `STATUS_ACCESS_DENIED`，表示该令牌无法通过当前 DACL 获得审计策略访问权。如果实际系统中的结果不同，应进一步检查审计策略安全描述符及其继承或显式 ACE，确认是否存在额外授权。需要注意，单凭一次访问检查结果不能断定配置变更一定是恶意行为；还应结合系统基线、组策略和变更记录判断。

#### 查找具有审计ACE的资源

并非所有系统资源都配置了审计 ACE。枚举具有审计 ACE 的对象，可以帮助管理员了解哪些资源可能针对特定访问活动生成审计记录。代码清单 9-16 以进程对象为例，筛选出配置了审计 ACE 的进程。执行此类查询需要相应权限。




```
PS> Enable-NtTokenPrivilege SeDebugPrivilege, SeSecurityPrivilege
❶ PS> $ps = Get-NtProcess -Access QueryLimitedInformation, AccessSystemSecurity
-FilterScript {
  ❷ $sd = Get-NtSecurityDescriptor $_ -SecurityInformation Sacl
    $sd.HasAuditAce
}
❸ PS> $ps | Format-NtSecurityDescriptor -SecurityInformation Sacl
Path: \Device\HarddiskVolume3\Windows\System32\lsass.exe
Type: Process
Control: SaclPresent

<SACL>
 - Type  : Audit
 - Name  : Everyone
 - SID   : S-1-1-0
 - Mask  : 0x00000010
 ❹ - Access: VmRead
 - Flags : SuccessfulAccess, FailedAccess

PS> $ps.Close()
```


*代码清单 9-16：查找配置了SACL的进程*

本例检查的是 `Process` 对象，同样的思路也可以用于其他支持 SACL 的对象类型。

首先枚举进程，并请求 `QueryLimitedInformation` 与 `AccessSystemSecurity` 权限❶。随后在筛选过程中读取每个进程对象的 SACL，并检查 `HasAuditAce` 属性❷。该属性用于判断安全描述符中是否至少存在一条审计 ACE。读取 SACL 需要相应的系统访问权限，通常还需要启用 `SeSecurityPrivilege`。

接着，将筛选出的进程对象传递给 `Format-NtSecurityDescriptor`，显示其 SACL❸。示例输出中，LSASS 进程的 SACL 包含一条针对 *Everyone* 的审计 ACE，其访问掩码对应 `VmRead`❹。该规则用于审计符合条件的进程虚拟内存读取访问尝试。

`VmRead` 允许调用者读取目标进程的虚拟内存。针对 LSASS 配置此类审计规则，有助于发现可能读取其进程内存的行为；LSASS 内存中可能包含凭据材料及其他身份验证相关信息。该 ACE 只匹配其访问掩码覆盖的访问类型，因此仅请求其他访问权限时，不会因为这条 ACE 而生成相同的审计记录。实际系统中的默认 SACL 会受到 Windows 版本、安全基线和系统配置影响，不能将示例输出视为所有 Windows 安装都完全相同的固定状态。



### 总结

本章区分了日志、审计策略和 SACL。事件日志保存已经发生的审计记录；系统级和每用户审计策略决定哪些类别记录成功或失败；对于基于 SACL 的对象访问审计，有效 SACL 再限定哪些主体、访问类型和操作结果需要记录。SACL 不决定操作能否成功，授权仍由访问检查决定。

随后，本章说明了审计策略自身如何受到安全描述符和 `SeSecurityPrivilege` 的保护，并通过示例展示了对象访问审计、句柄关闭审计、手动审计通知和全局 SACL 的使用方式。理解这些机制后，就可以从事件记录反向分析访问主体、目标对象、请求权限及其结果，也能够检查审计配置是否存在被削弱的风险。

至此，SRM 的主要职责已经介绍完毕：安全主体与访问令牌提供身份和权限上下文，安全描述符保存对象的访问控制规则，访问检查据此决定授予的权限，而安全审计则记录符合策略要求的安全活动。本书接下来的内容将转向 Windows 身份验证机制，说明用户和服务如何建立安全主体上下文。