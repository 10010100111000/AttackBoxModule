---
summary: 《Windows Security Internals》第1卷介绍 Windows 操作系统的底层架构，为后续安全机制分析建立基础。内容包括 PowerShell 实验环境、内核与执行体、对象管理器、系统调用、进程和线程管理、内存管理、代码完整性、ALPC、Win32 子系统、注册表、设备路径以及进程创建。
---

## 全书结构

本书逐章介绍现代 Windows 中的核心安全机制。PowerShell 示例主要用于观察系统行为、读取安全信息和验证正文中的概念；命令输出不是本书的最终学习目标，理解 Windows 的身份、权限、访问控制和身份验证机制才是重点。全书分为三个部分。

### 第一部分：Windows 操作系统架构

第一部分介绍理解 Windows 安全机制所需的系统基础，包括安全参考监视器、对象与句柄、用户模式接口及相关安全边界。本部分不会全面讲解操作系统的实现，而是围绕后续的访问控制和身份验证内容建立必要背景。

- **第 1 章：搭建 PowerShell 测试环境**  
  配置运行后续示例所需的 PowerShell 环境，包括安装用于访问 Windows 内部对象和安全机制的 NtObjectManager 模块，并介绍后续示例会用到的 PowerShell 基础语法。

- **第 2 章：Windows 内核**  
  介绍 Windows 内核及其系统调用接口，并分析负责管理内核资源生命周期和命名空间的对象管理器（Object Manager）。

- **第 3 章：用户模式应用程序**  
  大多数应用程序不会直接发起内核系统调用，而是通过更高层的编程接口与系统交互。本章介绍 Win32 子系统，包括文件操作、注册表访问、GUI 消息机制和控制台会话隔离。

### 第二部分：Windows 安全参考监视器

第二部分围绕 Windows 的核心安全组件——安全参考监视器（Security Reference Monitor，SRM）展开，介绍安全主体身份的表示方式，以及系统如何控制对文件和其他资源的访问。

- **第 4 章：安全访问令牌**  
  Windows 为每个进程分配访问令牌（Access Token），用来表示进程所使用的安全身份。本章介绍令牌中与访问检查有关的属性，包括 SID、特权（Privilege）、完整性级别和沙箱令牌。

- **第 5 章：安全描述符**  
  受保护资源需要通过安全描述符声明哪些主体可以访问资源，以及允许执行哪些操作。本章分析安全描述符的二进制结构、控制标志、DACL、SACL 和 ACE。

- **第 6 章：读取和分配安全描述符**  
  分析 Windows 安全配置，需要能够读取资源的安全描述符。本章介绍不同资源类型的查询方式，以及 Windows 在创建资源时分配安全描述符所采用的继承和默认映射机制。

- **第 7 章：访问检查过程**  
  Windows 使用访问检查（Access Check）算法，判断是否向请求主体授予指定的资源访问权限。该过程结合访问令牌和安全描述符进行判断。本章通过 PowerShell 示例逐步重建这一算法，分析其底层工作方式。

- **第 8 章：访问检查的其他应用场景**  
  访问检查不仅用于打开资源时的授权，还用于资源枚举、进程权限隔离和沙箱防护等场景。本章介绍这些扩展用途。

- **第 9 章：安全审计**  
  访问检查还可以生成审计事件，记录哪些主体尝试访问了哪些资源，以及操作是否成功。本章介绍 Windows 安全审计策略和 SACL 审计规则的配置方式。

### 第三部分：Windows 身份验证

第三部分介绍 Windows 身份验证体系，重点说明系统如何在执行访问控制之前确认用户身份。

- **第 10 章：Windows 身份验证**  
  介绍 Windows 身份验证基础架构、本地用户数据库（SAM）、LSA 安全策略，以及密码哈希的存储和提取机制。

- **第 11 章：Active Directory**  
  介绍 Windows 企业域架构，分析 Active Directory 的目录存储结构、LDAP 访问方式、架构定义、信任关系，以及目录对象的安全描述符。

- **第 12 章：交互式身份验证**  
  介绍用户通过键盘输入凭据登录 Windows 桌面的完整过程，分析 Winlogon、LogonUI、凭据提供程序、安全注意序列（SAS）和 `LsaLogonUser` API 之间的交互。

- **第 13 章：网络身份验证**  
  介绍用户通过网络访问服务时使用的身份验证机制，重点分析 NTLM 质询/响应（Challenge/Response）协议、NTLMv2，以及 NTLM 中继攻击和相应的防御措施。

- **第 14 章：Kerberos**  
  分析 Windows 企业域使用的 Kerberos 身份验证协议，涵盖 KDC、AS-REQ/AS-REP、TGS-REQ/TGS-REP、特权属性证书（Privilege Attribute Certificate，PAC）、协议委派和 Kerberoasting。

- **第 15 章：协商身份验证与其他安全包**  
  介绍其他身份验证机制，包括 SPNEGO 协商包（Negotiate）、Schannel（TLS/SSL）、CredSSP，以及 AppContainer / LowBox 进程中的代理身份验证限制。

- **附录 A：构建用于测试的 Windows 域网络**  
  介绍如何使用 PowerShell 自动构建实验域网络。

- **附录 B：SDDL SID 别名映射**  
  汇总第 5 章涉及的常用 SDDL 缩写和知名 SID，供查阅时参考。

---

## 本书中的 PowerShell 约定

本书使用 PowerShell 示例辅助观察 Windows 内部安全机制。PowerShell 已内置于现代 Windows 版本中；由于它基于 .NET 运行时，原书还使用作者编写的 .NET 扩展库与 Windows 底层 API 交互，以简化部分复杂操作。读者不需要把这些封装命令本身当作学习目标：遇到与身份、权限或访问检查有关的示例时，应结合正文理解命令背后的 Windows 对象、数据结构和安全判断。对于关键机制，本书的补充说明会优先解释其安全含义，并提供相应的 Microsoft API 或技术文档作为延伸阅读。所有原书示例脚本均可从官方代码仓库获取：[windows-security-internals](https://github.com/tyranid/windows-security-internals)。

各章中的 PowerShell 示例采用统一的排版方式，分为**交互式代码清单**和**非交互式代码清单**两类。

**交互式代码清单**展示需要在命令行中输入并观察结果的命令序列。例如：

```powershell
❶ PS> ls C:\
❷ Directory: C:\
Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
d-r---               4/17  11:45 AM        Program Files
❸ --snip--
```

交互式代码清单中，每条待输入命令前都有 PowerShell 提示符（`PS>`），命令本身以粗体显示❶。命令下方是执行结果❷。输出较长时，为节省篇幅，会使用 `--snip--` 表示省略的部分❸。部分示例输出仅供参考，实际结果可能因 Windows 版本或网络配置不同而有所差异。

大多数交互式代码清单可以在普通用户账户下运行。但有些示例需要管理员权限才能访问受保护的系统功能。如果某个示例必须以管理员身份运行，正文会提前说明。

**非交互式代码清单**展示可复制到脚本文件中、供后续重复使用的 PowerShell 代码。例如：

```powershell
function Get-Hello {
    "Hello"
}
```

非交互式代码清单不包含 `PS>` 提示符，代码也不会使用粗体。

PowerShell 的命令和参数名称通常较长，因此部分命令可能超出页面宽度。遇到这种情况，代码清单会在排版时折行。例如：

```powershell
PS> Get-ChildItem -LiteralPath "C:\" -Filter "*.exe" -Recurse -Hidden
❶ -System -Depth 5 | Where-Object {
  ❷ $_.Name -eq "Hello"
}
```

上例中的第一条命令因长度超过页面宽度而折行显示❶。折行只是排版处理，并不表示实际命令中应在该位置插入换行符；在 shell 或脚本文件中输入时，应将它作为一条完整命令。判断折行后的内容是否仍属于命令的一部分，可以观察行首的粗体标记。

PowerShell 也支持在某些语法位置自然换行，例如管道符（`|`）、逗号（`,`）或大括号（`{}`）处。上例在左大括号之后换行，并将后续语句缩进放入代码块❷。此处 shell 可以识别这种换行方式。右大括号单独放在一行是常见排版方式，但并非语法上的强制要求。

Windows 会持续更新。本书中的示例均在成书时可用的较新 Windows 版本上进行过测试，但在阅读本书时，Microsoft 可能已经增加新的安全功能，或弃用旧机制。作者编写和测试示例时使用的操作系统版本及主要 Build 如下：

- Windows 11（OS build 22631）
- Windows 10（OS build 19045）
- Windows Server 2022（OS build 20384）
- Windows Server 2019（OS build 17763）

正文中提到的“最新版本”，均指上述测试环境中的版本。


## 1. 搭建 PowerShell 测试环境

在本章中，你将配置 PowerShell，以便能够运行本书其余部分提供的代码示例。随后，我们将快速概述 PowerShell 语言，包括其类型、变量和表达式。我们还将介绍如何执行命令、如何获取帮助，以及如何导出数据以供后续使用。

### 选择 PowerShell 版本

要有效使用本书，最重要的工具是 PowerShell，自 Windows 7 起，它已默认安装在 Windows 操作系统中。然而，该工具有许多不同版本。当前受支持的 Windows 版本默认安装的版本是 5.1，尽管 Microsoft 不再完全支持它，但它仍适合我们的用途。较新版本的 PowerShell 是跨平台且开源的，但必须在 Windows 上单独安装。

本书中提供的所有代码都将在 PowerShell 5.1 和最新的开源版本中运行，因此选择哪个版本并不重要。如果你想使用开源 PowerShell，请访问该项目的 GitHub 页面 *https://github.com/PowerShell/PowerShell*，查找适用于你 Windows 版本的安装说明。

### 配置 PowerShell

在 PowerShell 中，我们需要做的第一件事是设置 *脚本执行策略*，该策略决定了 PowerShell 可以执行哪些类型的脚本。对于运行 PowerShell 5.1 的 Windows 客户端，默认策略是 Restricted，这会阻止所有脚本运行，除非它们使用受信任的证书签名。由于本书中的脚本未签名，我们将执行策略更改为 RemoteSigned。此执行策略允许我们运行本地创建的未签名 PowerShell 脚本，但不允许执行通过网页浏览器下载或附加在电子邮件中的未签名脚本。运行以下命令来设置执行策略：

```
PS> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force
```

该命令仅更改当前用户的执行策略，而非整个系统。如果你想为所有用户更改它，则需要以管理员身份启动 PowerShell，然后重新运行该命令，并移除 Scope 参数。

如果你使用的是开源版 PowerShell 或 Windows Server 上的 5.1 版本，那么默认脚本执行策略是 RemoteSigned，你无需更改任何内容。

现在我们可以运行未签名脚本了，接下来可以安装本书将使用的 PowerShell 模块。PowerShell *模块* 是脚本和 .NET 二进制文件的包，用于导出 PowerShell 命令。每个 PowerShell 安装都预装了几个模块，用于从配置应用程序到设置 Windows Update 等任务。你可以通过复制文件手动安装模块，但最简单的方法是使用 PowerShell Gallery（*[https://www.powershellgallery.com](https://www.powershellgallery.com/)*），这是一个在线模块仓库。

要从 PowerShell Gallery 安装模块，我们使用 PowerShell 的 Install-Module 命令。对于本书，我们需要安装 NtObjectManager 模块，可以使用以下命令完成：

```
PS> Install-Module NtObjectManager -Scope CurrentUser -Force
```

如果安装程序询问你任何问题（当然，在你阅读并理解问题之后），请确保回答“是”。如果你已经安装了该模块，可以使用 Update-Module 命令确保你拥有最新版本：

```
PS> Update-Module NtObjectManager
```

安装完成后，可以使用 Import-Module 命令加载模块：

```
PS> Import-Module NtObjectManager
```

如果在导入模块后看到任何错误，请仔细检查你是否正确设置了执行策略；这是模块无法正常加载的最常见原因。作为最终测试，让我们运行一个随模块提供的命令来检查它是否正常工作。执行 代码清单 1-1 中的命令，并验证输出是否与 PowerShell 控制台中显示的内容匹配。我们将在后续章节中探讨此命令的用途。

```
PS> New-NtSecurityDescriptor
Owner DACL ACE Count SACL ACE Count Integrity Level
----- -------------- -------------- ---------------
NONE  NONE           NONE           NONE
```

*代码清单 1-1：测试 NtObjectManager 模块是否正常工作*

如果一切正常且你熟悉 PowerShell，可以继续阅读下一章。如果你需要快速回顾 PowerShell 语言，请继续阅读。

### PowerShell 语言概述

对 PowerShell 的完整介绍超出了本书的范围。然而，本节将涉及您需要熟悉的各种语言特性，以便最有效地使用本书。

#### 理解类型、变量和表达式

PowerShell 支持多种类型，从基本的整数和字符串到复杂的对象。表 1-1 展示了一些最常见的内置类型，以及它们底层的 .NET 运行时类型和一些简单示例。

| 类型      | .NET 类型                    | 示例               |
| :-------- | :--------------------------- | :----------------- |
| int       | System.Int32                 | 142, 0x8E, 0216    |
| long      | System.Int64                 | 142L, 0x8EL, 0216L |
| string    | System.String                | "Hello", 'World!'  |
| double    | System.Double                | 1.0, 1e10          |
| bool      | System.Boolean               | $true, $false      |
| array     | System.Object[]              | @(1, "ABC", $true) |
| hashtable | System.Collections.Hashtable | @{A=1; B="ABC"}    |

要对基本类型进行计算，我们可以使用众所周知的运算符，如 +、−、* 和 /。这些运算符可以被重载；例如，+ 既用于加法，也用于字符串和数组的拼接。表 1-2 提供了常用运算符的列表，并附有简单示例及其结果。您可以自行测试这些示例，以检查每个运算符的输出。

| 运算符 | 名称                      | 示例                      | 结果             |
| :----- | :------------------------ | :------------------------ | :--------------- |
| +      | 加法或拼接                | 1 + 2, "Hello" + "World!" | 3, "HelloWorld!" |
| −      | 减法                      | 2 − 1                     | 1                |
| *      | 乘法                      | 2 * 4                     | 8                |
| /      | 除法                      | 8 / 4                     | 2                |
| %      | 取模                      | 6 % 4                     | 2                |
| []     | 索引                      | @(3, 2, 1, 0)[1]          | 2                |
| -f     | 字符串格式化              | "0x{0:X} {1}" -f 42, 123  | "0x2A 123"       |
| -band  | 按位与                    | 0x1FF -band 0xFF          | 255              |
| -bor   | 按位或                    | 0x100 -bor 0x20           | 288              |
| -bxor  | 按位异或                  | 0xCC -bxor 0xDD           | 17               |
| -bnot  | 按位非                    | -bnot 0xEE                | -239             |
| -and   | 布尔与                    | $true -and $false         | $false           |
| -or    | 布尔或                    | $true -or $false          | $true            |
| -not   | 布尔非                    | -not $true                | $false           |
| -eq    | 等于                      | "Hello" -eq "Hello"       | $true            |
| -ne    | 不等于                    | "Hello" -ne "Hello"       | $false           |
| -lt    | 小于                      | 4 -lt 10                  | $true            |
| -gt    | 大于                      | 4 -gt 10                  | $false           |

```
PS> $var = 3, 2, 1, 0
PS> $var[1]
2
```

*代码清单 1-2：将数组捕获到变量中，并通过变量名进行索引*

在本书的其余部分，我们还会使用一些预定义变量。这些变量包括：

$null  表示 NULL 值，用于在比较中指示值的缺失

$pwd  包含当前工作目录

$pid  包含 shell 的进程 ID

$env  访问进程环境（例如，$env:WinDir 获取 *Windows* 目录）

您可以使用 Get-Variable 命令枚举所有变量。

在表1-1中，你可能注意到了两个字符串示例，一个使用双引号，另一个使用单引号。两者之间的一个区别是，双引号字符串支持*字符串插值*，即你可以将变量名作为占位符插入字符串中，PowerShell会在结果中包含其值。代码清单 1-3展示了在双引号和单引号字符串中执行此操作时会发生什么。

```
PS> $var = 42
PS> "The magic number is $var"
The magic number is 42

PS> 'It is not $var'
It is not $var
```

*代码清单 1-3：字符串插值示例*

首先，我们定义一个值为42的变量，以便插入到字符串中。然后，我们创建一个双引号字符串，其中包含变量名。结果是字符串中的变量名被其值替换，并格式化为字符串。（如果你需要更精确地控制格式，可以使用表1-2中定义的字符串格式化运算符。）

接下来，为了演示单引号字符串的不同行为，我们定义一个包含变量名的单引号字符串。我们可以观察到，在这种情况下，变量名被原样复制，并未被其值替换。

另一个区别是，双引号字符串可以包含字符转义，而单引号字符串则忽略这些转义。这些转义使用与C编程语言类似的语法，但PowerShell使用反引号（`）而不是反斜杠（\）。这是因为Windows使用反斜杠作为路径分隔符，如果每次都必须转义反斜杠，编写文件路径会非常麻烦。表1-3列出了PowerShell中可用的字符转义。

| 字符转义 | 名称                                |
| :--------------- | :---------------------------------- |
| `0               | NUL字符，值为零                     |
| `a               | 响铃                                |
| `b               | 退格                                |
| `n               | 换行                                |
| `r               | 回车                                |
| `t               | 水平制表符                          |
| `v               | 垂直制表符                          |
| ``               | 反引号字符                          |
| `"               | 双引号字符                          |

如果你想在双引号字符串中插入双引号字符，需要使用`"转义。要在单引号字符串中插入单引号，你需要将引号字符加倍：例如，'Hello''There'会转换为Hello'There。还要注意此表中提到的NUL字符。由于PowerShell使用.NET字符串类型，它可以包含嵌入的NUL字符。与C语言不同，添加NUL不会提前终止字符串。

因为所有值都是.NET类型，我们可以在对象上调用方法和访问属性。例如，以下代码在字符串上调用`ToCharArray`方法，将其转换为单个字符数组：

```
PS> "Hello".ToCharArray()
H
e
l
l
o
```

我们可以使用PowerShell构造几乎任何.NET类型。最简单的方法是通过在方括号中指定.NET类型来将值强制转换为该类型。强制转换时，PowerShell会尝试找到适合该类型的构造函数并调用它。例如，以下命令将字符串转换为`System.Guid`对象；PowerShell会找到一个接受字符串的构造函数并调用它：

```
PS> [System.Guid]"6c0a3a17-4459-4339-a3b6-1cdb1b3e8973"
```

你也可以通过调用类型上的`new`方法显式调用构造函数。前面的示例可以重写如下：

```
PS> [System.Guid]::new("6c0a3a17-4459-4339-a3b6-1cdb1b3e8973")
```

这种语法也可以用于创建其他类型，例如：

```
PS> [System.Guid]::NewGuid()
```

在PowerShell中，几乎所有命令都遵循一个命名模式：一个动词和一个名词，用连字符分隔。例如，考虑命令`Get-Item`。动词`Get`暗示检索现有资源，而`Item`是要返回的资源类型。

每个命令都可以接受一组参数来控制命令的行为。例如，`Get-Item`命令接受一个`Path`参数，指示要检索的现有资源，如下所示：

```
PS> Get-Item -Path "C:\Windows"
```

Path 参数是一个*位置*参数。这意味着你可以省略参数名称，PowerShell 会尽力选择最佳匹配。因此，之前的命令也可以写成如下形式：


```
PS> Get-Item "C:\Windows"
```


如果参数接受字符串值，且字符串不包含任何特殊字符或空白，则无需在字符串周围使用引号。例如，`Get-Item` 命令也可以使用以下方式工作：


```
PS> Get-Item C:\Windows
```


单个命令的输出是零个或多个值，这些值可以是基本类型或复杂对象类型。你可以使用*管道*将一个命令的输出作为输入传递给另一个命令，管道由竖线字符 `|` 表示。在本章后面讨论筛选、分组和排序时，我们会看到使用管道的示例。

你可以将整个命令或管道的输出捕获到变量中，然后与结果进行交互。例如，以下命令捕获 `Get-Item` 命令的结果并查询 `FullName` 属性：


```
PS> $var = Get-Item -Path "C:\Windows"
PS> $var.FullName
C:\Windows
```


如果你不想将结果捕获到变量中，可以将命令括在括号中，并直接访问其属性和方法：


```
PS> (Get-Item -Path "C:\Windows").FullName
C:\Windows
```


命令行的长度实际上是无限的。但是，你应尽量将长行拆分，以使命令更具可读性。Shell 会自动在管道字符处拆分行。如果需要在没有管道的情况下拆分长行，可以使用反引号字符，然后开始新行。反引号必须是该行的最后一个字符；否则，脚本解析时会出现错误。

#### 发现命令和获取帮助

默认安装的 PowerShell 有数百个命令可供选择。这意味着找到执行特定任务的命令可能很困难，即使找到了命令，也可能不清楚如何使用它。为了帮助解决这个问题，你可以使用两个内置命令：`Get-Command` 和 `Get-Help`。

`Get-Command` 命令可用于枚举所有可用的命令。在其最简单的形式中，你可以不带任何参数执行它，它将打印所有模块中的所有命令。然而，更实用的可能是根据你感兴趣的特定词进行筛选。例如，代码清单 1-4 将仅列出名称中包含 `SecurityDescriptor` 的命令。




```
PS> Get-Command -Name *SecurityDescriptor*
CommandType     Name                              Source
-----------     ----                              ------
Function        Add-NtSecurityDescriptorControl   NtObjectManager
Function        Add-NtSecurityDescriptorDaclAce   NtObjectManager
Function        Clear-NtSecurityDescriptorDacl    NtObjectManager
Function        Clear-NtSecurityDescriptorSacl    NtObjectManager
--snip--
```


*代码清单 1-4：使用 Get-Command 枚举命令*

此命令使用*通配符语法*来仅列出名称中包含指定单词的命令。通配符语法使用 `*` 字符来表示任何字符或字符序列。在这里，我们在 `SecurityDescriptor` 的两侧都放置了 `*`，以指示其前后可以有任何文本。

你还可以列出模块中可用的命令。例如，代码清单 1-5 将仅列出由 `NtObjectManager` 模块导出且以动词 `Start` 开头的命令。




```
PS> Get-Command -Module NtObjectManager -Name Start-*
CommandType     Name                             Source
-----------     ----                             ------
Function        Start-AccessibleScheduledTask    NtObjectManager
Function        Start-NtFileOplock               NtObjectManager
Function        Start-Win32ChildProcess          NtObjectManager
Cmdlet          Start-NtDebugWait                NtObjectManager
Cmdlet          Start-NtWait                     NtObjectManager
```


*代码清单 1-5：使用 Get-Command 枚举 NtObjectManager 模块中的命令*

一旦找到看起来有希望的命令，你可以使用 `Get-Help` 命令检查其参数并获取一些使用示例。在 代码清单 1-6 中，我们将 代码清单 1-5 中的 `Start-NtWait` 命令传递给 `Get-Help`。




```
PS> Get-Help Start-NtWait
NAME
  ❶ Start-NtWait
SYNOPSIS
  ❷ Wait on one or more NT objects to become signaled.
SYNTAX
  ❸ Start-NtWait [-Object] <NtObject[]> [-Alertable <SwitchParameter>]
    [-Hour <int>] [-MilliSecond <long>]
    [-Minute <int>] [-Second <int>] [-WaitAll <SwitchParameter>]
    [<CommonParameters>]

    Start-NtWait [-Object] <NtObject[]> [-Alertable <SwitchParameter>]
    [-Infinite <SwitchParameter>] [-WaitAll <SwitchParameter>]
    [<CommonParameters>]
DESCRIPTION
  ❹ This cmdlet allows you to issue a wait on one or more NT
    objects until they become signaled.
--snip--
```


*代码清单 1-6：显示 Start-NtWait 命令的帮助*

默认情况下，`Get-Help` 输出命令的名称 ❶、简短摘要 ❷、命令语法 ❸ 以及更详细的描述 ❹。在命令语法部分，你可以看到其多种可能的操作模式：在这种情况下，要么指定小时、分钟、秒和/或毫秒的时间，要么指定 `Infinite` 以无限期等待。

当语法的任何部分显示在方括号 `[]` 中时，表示它是可选的。例如，唯一必需的参数是 `Object`，它接受一个 `NtObject` 值数组。即使该参数的名称也是可选的，因为 `-Object` 在方括号中。

你可以使用 `Parameter` 命令获取有关参数的更多信息。代码清单 1-7 显示了 `Object` 参数的详细信息。




```
PS> Get-Help Start-NtWait -Parameter Object
-Object <NtObject[]>
    Specify a list of objects to wait on.

    Required?                    true
    Position?                    0
    Default value
    Accept pipeline input?       true (ByValue)
    Accept wildcard characters?  False
```


*代码清单 1-7：使用 Parameter 命令查询 Object 参数的详细信息*

你可以使用通配符语法来选择一组相似的参数名称。例如，如果你指定 `Obj*`，那么你将获得名称以 `Obj` 前缀开头的任何参数的信息。

如果你想要某个命令的用法示例，可以使用 Examples 参数，如 代码清单 1-8 所示。




```
PS> Get-Help Start-NtWait -Examples
--snip--
    ----------  EXAMPLE 1  ----------
 ❶ $ev = Get-NtEvent \BaseNamedObjects\ABC
    Start-NtWait $ev -Second 10

 ❷ Get an event and wait for 10 seconds for it to be signaled.
--snip--
```


*代码清单 1-8：展示 Start-NtWait 的示例*

每个示例应包含一行或两行的 PowerShell 脚本片段 ❶ 以及对其功能的描述 ❷。你也可以通过指定 Full 参数查看命令的完整帮助输出。若要在单独的弹出窗口中查看此输出，请使用 ShowWindow 参数。例如，尝试运行以下命令：


```
PS> Get-Help Start-NtWait -ShowWindow
```


你应该会看到如 图 1-1 所示的对话框。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure1-1.webp)

图 1-1: 使用 ShowWindow 参数显示 Get-Help 信息的对话框

关于命令的最后一个话题是，你可以设置 *别名*，即命令的替代名称。例如，你可以使用别名来缩短命令的输入。PowerShell 预定义了许多别名，你也可以使用 New-Alias 命令自定义别名。例如，我们可以将 Start-NtWait 命令设置为别名 swt，如下所示：


```
PS> New-Alias -Name swt -Value Start-NtWait
```


要显示所有已定义别名的列表，请使用 Get-Alias 命令。在本书中，我们将避免不必要地使用别名，因为如果你不知道别名代表什么，可能会使脚本更令人困惑。

#### 定义函数

与所有编程语言一样，在 PowerShell 中降低复杂性是有益的。降低复杂性的一种方法是将常见代码组合成函数。一旦定义了函数，PowerShell 脚本就可以调用该函数，而无需在多个位置重复相同的代码。PowerShell 中的基本函数语法很简单；代码清单 1-9 显示了一个示例。




```
PS> function Get-NameValue {
    param(
        [string]$Name = "",
        $Value
    )
    return "We've got $Name with value $Value"
}

PS> Get-NameValue -Name "Hello" -Value "World"
We've got Hello with value World

PS> Get-NameValue "Goodbye" 12345
We've got Goodbye with value 12345
```


*代码清单 1-9：定义一个名为 Get-NameValue 的简单 PowerShell 函数*

定义函数的语法以关键字 function 开头，后跟要定义的函数名称。虽然不强制要求使用标准的 PowerShell 命令命名约定（动词后跟名词），但这样做是有益的，因为它能让用户清楚地了解函数的功能。

接下来，定义函数的命名参数。与变量一样，参数使用以 $ 前缀的名称定义，如 代码清单 1-9 所示。你可以在括号中指定类型，但这是可选的；在此示例中，$Name 是字符串，但 $Value 参数可以接受调用者传递的任何值。指定命名参数不是必需的。如果未包含 param 块，则任何传递的参数都会放入 $args 数组中。第一个参数位于 $args[0]，第二个位于 $args[1]，依此类推。

Get-NameValue 函数的主体使用参数并通过字符串插值构建字符串。函数使用 return 关键字返回字符串，该关键字也会立即结束函数。在这种情况下，你可以省略 return 关键字，因为 PowerShell 会返回任何未捕获到变量中的值。

定义函数后，我们调用它。你可以显式指定参数名称。但是，如果调用是无歧义的，则不需要指定参数名称。代码清单 1-9 显示了两种方法。

如果你想运行一小段代码而不定义函数，可以创建一个脚本块。*脚本块* 是用花括号 {} 括起来的一条或多条语句。该块可以分配给变量，并在需要时使用 Invoke-Command 命令或 & 运算符执行，如 代码清单 1-10 所示。




```
PS> $script = {Write-Output "Hello"}
PS> & $script
Hello
```


*代码清单 1-10：创建脚本块并执行*

#### 显示和操作对象

如果你执行命令但未将结果捕获到变量中，结果将传递给 PowerShell 控制台。控制台将使用格式化程序显示结果，以表格或列表形式呈现（格式会根据结果中包含的对象类型自动选择）。也可以指定自定义格式化程序。例如，如果你使用内置的 Get-Process 命令检索正在运行的进程列表，PowerShell 会使用自定义格式化程序将条目显示为表格，如 代码清单 1-11 所示。




```
PS> Get-Process
Handles  NPM(K)    PM(K)      WS(K)     CPU(s)     Id  SI ProcessName
-------  ------    -----      -----     ------     --  -- -----------
    476      27    25896      32044       2.97   3352   1 ApplicationFrameHost
    623      18    25096      18524     529.95  19424   0 audiodg
    170       8     6680       5296       0.08   5192   1 bash
    557      31    23888        332       0.59  10784   1 Calculator
--snip--
```

*代码清单 1-11：以表格形式输出进程列表*

如果希望减少输出中的列数，可以使用 `Select-Object` 命令仅选择所需的属性。例如，代码清单 1-12 选择了 `Id` 和 `ProcessName` 属性。




```
PS> Get-Process | Select-Object Id, ProcessName
   Id ProcessName
   -- -----------
 3352 ApplicationFrameHost
19424 audiodg
 5192 bash
10784 Calculator
--snip--
```


*代码清单 1-12：仅选择 Id 和 ProcessName 属性*

您可以通过使用 `Format-Table` 或 `Format-List` 命令来更改输出的默认行为，这两个命令分别强制使用表格或列表格式。例如，代码清单 1-13 展示了如何使用 `Format-List` 命令将输出更改为列表格式。




```
PS> Get-Process | Format-List
Id      : 3352
Handles : 476
CPU     : 2.96875
SI      : 1
Name    : ApplicationFrameHost
--snip--
```


*代码清单 1-13：使用 Format-List 以列表视图显示进程*

要查找可用属性的名称，可以对 `Get-Process` 返回的对象之一使用 `Get-Member` 命令。例如，代码清单 1-14 列出了 `Process` 对象的属性。




```
PS> Get-Process | Get-Member -Type Property
   TypeName: System.Diagnostics.Process
Name                MemberType Definition
----                ---------- ----------
BasePriority        Property   int BasePriority {get;}
Container           Property   System.ComponentModel.IContainer Container {get;}
EnableRaisingEvents Property   bool EnableRaisingEvents {get;set;}
ExitCode            Property   int ExitCode {get;}
ExitTime            Property   datetime ExitTime {get;}
--snip--
```


*代码清单 1-14：使用 Get-Member 命令列出 Process 对象的属性*

您可能会注意到输出中未包含其他属性。要显示它们，需要覆盖自定义格式。访问隐藏属性的最简单方法是使用 `Select-Object` 显式提取值，或者将属性指定给 `Format-Table` 或 `Format-List` 命令进行显示。您可以使用 `*` 作为通配符来显示所有属性，如代码清单 1-15所示。




```
PS> Get-Process | Format-List *
Name            : ApplicationFrameHost
Id              : 3352
PriorityClass   : Normal
FileVersion     : 10.0.18362.1 (WinBuild.160101.0800)
HandleCount     : 476
WorkingSet      : 32968704
PagedMemorySize : 26517504
--snip--
```


*代码清单 1-15：以列表形式显示 Process 对象的所有属性*

许多对象还具有可以调用的方法，用于对对象执行某些操作。代码清单 1-16 展示了如何使用 `Get-Member` 查询方法。




```
PS> Get-Process | Get-Member -Type Method
   TypeName: System.Diagnostics.Process

Name                MemberType Definition
----                ---------- ----------
BeginErrorReadLine  Method     void BeginErrorReadLine()
BeginOutputReadLine Method     void BeginOutputReadLine()
CancelErrorRead     Method     void CancelErrorRead()
CancelOutputRead    Method     void CancelOutputRead()
Close               Method     void Close()
--snip--
```


*代码清单 1-16：显示 Process 对象上的方法*

如果命令的输出过长，无法在屏幕上完整显示，您可以对输出进行*分页*，以便仅显示第一部分，控制台将等待您按键后再显示更多内容。您可以通过将输出通过管道传递给 `Out-Host` 命令并指定 `Paging` 参数，或使用 `more` 命令来启用分页。代码清单 1-17 展示了一个示例。




```
PS> Get-Process | Out-Host -Paging
Handles  NPM(K)    PM(K)      WS(K)     CPU(s)     Id  SI ProcessName
-------  ------    -----      -----     ------     --  -- -----------
    476      27    25896      32044       2.97   3352   1 ApplicationFrameHost
    623      18    25096      18524     529.95  19424   0 audiodg
    170       8     6680       5296       0.08   5192   1 bash
    557      31    23888        332       0.59  10784   1 Calculator
<SPACE> next page; <CR> next line; Q quit
```


*代码清单 1-17：使用 Out-Host 进行分页输出*

您可以在自己的脚本中使用 `Write-Host` 命令直接写入控制台窗口。这允许您使用 `ForegroundColor` 和 `BackgroundColor` 参数更改输出的颜色以符合您的喜好。它还有一个优点，即默认情况下不会将对象插入管道，如下所示：


```
PS> $output = Write-Host "Hello"
Hello
```


这意味着，默认情况下，您无法将输出重定向到文件或管道中。但是，您可以通过使用类似以下命令将主机输出流重定向到标准输出流来重定向主机输出：


```
PS> $output = Write-Host "Hello" 6>&1
PS> $output
Hello
```


PowerShell 还支持一个基本的 GUI，用于显示对象。您可以使用 `Out-GridView` 命令将对象输出到网格视图。请注意，自定义格式仍会限制 PowerShell 显示的列。如果您想查看其他列，请在管道中使用 `Select-Object` 选择属性。以下示例在网格视图 GUI 中显示所有属性：


```
PS> Get-Process | Select-Object * | Out-GridView
```


运行此命令应会显示一个对话框，如图 1-2所示。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure1-2.webp)

图 1-2：在网格视图中显示 Process 对象

您可以在网格视图 GUI 中筛选和操作数据。尝试使用这些控件。您还可以为 `Out-GridView` 指定 `PassThru` 参数，这会使命令等待您在 GUI 中单击“确定”按钮。当您单击“确定”时，视图中选中的任何行都将写入命令管道。

#### 筛选、排序和分组对象

传统 Shell 通常在命令之间传递文本；PowerShell 则主要通过管道传递对象。传递对象使您能够访问对象的各个属性，并轻松筛选管道。您甚至可以轻松地对对象进行排序和分组。

你可以使用 `Where-Object` 命令来过滤对象，它有两个别名：`Where` 和 `?`。最简单的过滤方式是检查某个参数的值，如 代码清单 1-18 所示，我们过滤内置的 `Get-Process` 命令的输出，以查找 explorer 进程。

```
PS> Get-Process | Where-Object ProcessName -EQ "explorer"
Handles  NPM(K)    PM(K)      WS(K)     CPU(s)     Id  SI ProcessName
-------  ------    -----      -----     ------     --  -- -----------
   2792     130   118152     158144     624.83    6584  1 explorer
```

*代码清单 1-18：使用 Where-Object 过滤进程列表*

在 代码清单 1-18 中，我们仅传递 `ProcessName` 等于（`-EQ`）"explorer" 的 `Process` 对象。你可以使用多种运算符进行过滤，其中一些在 表 1-4 中列出。

| 运算符    | 示例                          | 描述                                       |
| :-------- | :---------------------------- | :----------------------------------------- |
| -EQ       | ProcessName -EQ "explorer"    | 等于该值                                   |
| -NE       | ProcessName -NE "explorer"    | 不等于该值                                 |
| -Match    | ProcessName -Match "ex.*"     | 将字符串与正则表达式匹配                   |
| -NotMatch | ProcessName -NotMatch "ex.*"  | -Match 运算符的反向操作                    |
| -Like     | ProcessName -Like "ex*"       | 将字符串与通配符匹配                       |
| -NotLike  | ProcessName -NotLike "ex*"    | -Like 运算符的反向操作                     |
| -GT       | ProcessName -GT "ex"          | 大于比较                                   |
| -LT       | ProcessName -LT "ex"          | 小于比较                                   |

你可以通过 `Get-Help` 查看 `Where-Object` 命令支持的所有运算符。如果过滤条件比简单比较更复杂，你可以使用脚本块。脚本块应返回 `True` 以保留管道中的对象，或返回 `False` 以过滤掉它。例如，你也可以将 代码清单 1-18 写成如下形式：

```
PS> Get-Process | Where-Object {$_.ProcessName -eq "explorer"}
```

传递给脚本块的 `$_` 变量代表管道中的当前对象。通过使用脚本块，你可以在过滤中使用完整的语言功能，包括调用函数。

要对对象进行排序，请使用 `Sort-Object` 命令。如果对象本身可以排序（如字符串或数字），你只需将对象通过管道传递给该命令。否则，你需要指定一个属性来进行排序。例如，你可以按进程的句柄数（由 `Handles` 属性表示）对进程列表进行排序，如 代码清单 1-19 所示。

```
PS> Get-Process | Sort-Object Handles
Handles  NPM(K)    PM(K)      WS(K)     CPU(s)     Id  SI ProcessName
-------  ------    -----      -----     ------     --  -- -----------
      0       0       60          8                 0   0 Idle
     32       9     4436       6396              1032   1 fontdrvhost
     53       3     1148       1080               496   0 smss
     59       5      804       1764               908   0 LsaIso
--snip--
```

*代码清单 1-19：按句柄数对进程进行排序*

要以降序而非升序排序，请使用 `Descending` 参数，如 代码清单 1-20 所示。

```
PS> Get-Process | Sort-Object Handles -Descending
Handles   NPM(K)    PM(K)      WS(K)     CPU(s)      Id   SI  ProcessName
-------  ------     -----      -----     ------      --   --  -----------
   5143       0       244      15916                  4    0  System
   2837     130    116844     156356     634.72    6584    1  explorer
   1461      21     11484      16384               1116    0  svchost
   1397      52     55448       2180      12.80   12452    1  Microsoft.Photos
```

*代码清单 1-20：按句柄数降序排序进程*

在此阶段，你还可以通过为 `Sort-Object` 指定 `Unique` 参数来过滤掉重复条目。

最后，你可以使用 `Group-Object` 命令根据属性名对对象进行分组。例如，你可以按 `ProcessName` 属性对进程进行分组，如 代码清单 1-21 所示。

```
PS> Get-Process | Group-Object ProcessName
Count Name                 Group
----- ----                 -----
    1 ApplicationFrameHost {System.Diagnostics.Process (ApplicationFrameHost)}
    1 Calculator           {System.Diagnostics.Process (Calculator)}
   11 conhost              {System.Diagnostics.Process (conhost)...}
--snip--
```

*代码清单 1-21：按 ProcessName 对进程对象进行分组*

或者，你也可以在单个管道中组合使用所有这些命令，如 代码清单 1-22 所示。

```
PS> Get-Process | Group-Object ProcessName |
Where-Object Count -GT 10 | Sort-Object Count
Count Name                 Group
----- ----                 -----
   11 conhost              {System.Diagnostics.Process (conhost),...}
   83 svchost              {System.Diagnostics.Process (svchost),...}
```

*代码清单 1-22：组合使用 Where-Object、Group-Object 和 Sort-Object*

#### 导出数据

一旦你获得了想要检查的理想对象集合，你可能希望将这些信息持久化到磁盘上的文件中。PowerShell 提供了多种选项，这里我将讨论其中几种。第一种选项是使用 `Out-File` 将对象以文本形式输出到文件。该命令捕获格式化后的文本输出并将其写入文件。你可以使用 `Get-Content` 再次读取该文件，如 代码清单 1-23 所示。

```
PS> Get-Process | Out-File processes.txt
PS> Get-Content processes.txt
Handles  NPM(K)    PM(K)      WS(K)     CPU(s)     Id  SI ProcessName
-------  ------    -----      -----     ------     --  -- -----------
    476      27    25896      32044       2.97   3352   1 ApplicationFrameHost
    623      18    25096      18524     529.95  19424   0 audiodg
    170       8     6680       5296       0.08   5192   1 bash
    557      31    23888        332       0.59  10784   1 Calculator
--snip--
```

*代码清单 1-23：将内容写入文本文件并再次读取*

你也可以像在其他 shell 中一样，使用大于号运算符将输出发送到文件。例如：

```
PS> Get-Process > processes.txt
```

如果你想要更结构化的格式，可以使用 `Export-Csv` 将对象转换为逗号分隔值（CSV）表格格式。然后，你可以将此文件导入电子表格程序进行离线分析。代码清单 1-24 中的示例展示了这一过程。

```
PS> Get-Process | Select-Object Id, ProcessName |
Export-Csv processes.csv -NoTypeInformation
PS> Get-Content processes.csv
"Id","ProcessName"
"3352","ApplicationFrameHost"
"19424","audiodg"
"5192","bash"
"10784","Calculator"
--snip--
```

*代码清单 1-24：将对象导出为 CSV 格式*

如果你需要保留对象的完整结构，包括类型信息，那么 CLI XML 格式是更好的选择。这种格式可以序列化对象的属性和方法，并在重新导入时还原其原始状态。代码清单 1-25 展示了如何使用 `Export-CliXml` 和 `Import-CliXml` 命令以这种格式导出对象，然后重新导入它们。

```
PS> Get-Process | Select-Object Id, ProcessName | Export-CliXml processes.xml
PS> Get-Content processes.xml
<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">
  <Obj RefId="0">
    <TNRef RefId="0" />
    <MS>
      <I32 N="Id">3352</I32>
      <S N="ProcessName">ApplicationFrameHost</S>
    </MS>
  </Obj>
--snip--
</Objs>
PS> $ps = Import-CliXml processes.xml
PS> $ps[0]
  Id ProcessName
  -- -----------
3352 ApplicationFrameHost
```

*代码清单 1-25：导出并重新导入 CLI XML 文件*

至此，我们结束了关于 PowerShell 语言的讨论。如果你有些生疏，我建议找一本关于该主题的好书来阅读，例如 Adam Bertram 所著的 *PowerShell for Sysadmins*（No Starch Press，2020年）。

### 总结

本章简要介绍了如何配置PowerShell环境，以便运行书中包含的代码示例。我们讨论了配置PowerShell以运行脚本，以及安装所需的外部PowerShell模块。

本章其余部分提供了关于PowerShell语言的一些背景知识，包括PowerShell语法的基础，以及如何使用`Get-Command`发现命令、使用`Get-Help`获取帮助，以及显示、筛选、分组和导出PowerShell对象。

掌握了PowerShell的基础知识后，我们可以开始深入探讨Windows操作系统的内部工作原理。在下一章中，我们将讨论Windows内核以及如何使用PowerShell与之交互。

## 2. Windows 内核

Windows 是一款支持多用户的操作系统，也包含许多复杂的内部机制。本章不打算全面介绍 Windows 内核的实现，而是从安全角度理解后续章节需要用到的基础概念：哪些内核对象受到安全描述符保护、访问令牌如何参与访问检查，以及系统如何限制对受保护资源的操作。

本章会重点介绍安全参考监视器（SRM）、对象管理器、对象句柄、访问掩码和代码完整性。输入/输出、进程与线程、内存等内容只在解释安全对象、访问权限或隔离边界时作为必要背景，不需要把它们当作独立的操作系统实现主题来学习。下一章再从用户模式应用程序的角度，观察 Windows API 与安全边界之间的关系。

### Windows 内核执行体

Windows NT 内核执行体（NTOS Executive，以下简称内核执行体）是操作系统核心部分，负责提供各类特权操作，并为用户应用程序与硬件交互提供系统接口。内核执行体由多个职责不同的子系统组成。图 2-1 展示了本书重点讨论的组件。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure2-1.webp)

图 2-1：Windows 内核执行体模块

内核执行体中的每个子系统都公开 API 供其他子系统调用。如果您正在查看内核代码，可以通过其两个字符的前缀快速确定每个 API 属于哪个子系统。图 2-1 中子系统的前缀显示在表 2-1 中。

| 前缀 | 子系统 | 示例 |
| :------- | :------------------------- | :------------------------ |
| Nt 或 Zw | 系统调用接口 | NtOpenFile/ZwOpenFile |
| Se       | 安全参考监视器(Security Reference Monitor, SRM) | SeAccessCheck |
| Ob       | 对象管理器 | ObReferenceObjectByHandle |
| Ps       | 进程和线程管理器 | PsGetCurrentProcess |
| Cm       | 配置管理器 | CmRegisterCallback |
| Mm       | 内存管理器 | MmMapIoSpace |
| Io       | 输入/输出管理器 | IoCreateFile |
| Ci       | 代码完整性 | CiValidateFileObject |

我们将在以下各节中探讨所有这些子系统。

### SRM

在本书讨论的组件中，安全参考监视器（Security Reference Monitor，SRM）占有重要位置。它参与 Windows 的访问控制与安全审计机制，用于判断安全主体能否访问文件及其他受保护资源。图 2-2 展示了 SRM 及其相关系统组件。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure2-2.webp)

图 2-2：SRM 的相关组件

Windows 的对象访问控制可以先从三个输入理解：**请求主体的有效访问令牌、请求的访问权限，以及目标对象的安全描述符**。进程通常具有主令牌（Primary Token）；如果线程正在模拟其他安全主体，访问检查则会使用该线程适用的模拟令牌（Impersonation Token），而不是简单地始终使用进程主令牌。令牌中包含用户 SID、组 SID 及其他安全属性；访问请求通过访问掩码（Access Mask）表达希望执行的操作；对象的安全描述符（Security Descriptor）则保存所有者、自由访问控制列表（DACL）和系统访问控制列表（SACL）等信息。

![Windows 对象访问检查的三个核心输入](./image/diagrams/access-check-overview.svg)

*补充示意图：访问检查将请求线程的有效安全上下文、请求的访问掩码和对象安全描述符结合起来。图中省略了部分细节；实际判断还可能涉及通用权限映射、特权、受限 SID、强制完整性策略及对象类型特定规则。*

访问检查的结果不是简单地回答“这个用户是不是管理员”，而是判断当前安全上下文是否满足这一次具体操作所要求的权限。即使两个用户属于同一个组，他们对不同对象、不同操作的访问结果也可能不同。访问检查成功后，系统会返回带有已授予访问权限（Granted Access）的句柄；后续通过该句柄执行操作时，还必须满足句柄上已经授予的访问权限。

SRM 还参与资源访问的安全审计。DACL 用于决定是否授予访问，SACL 则定义哪些访问尝试需要记录审核事件；SACL 本身不授予访问权限。只有在系统审核策略启用、且访问请求匹配相应审核规则时，系统才会生成相应的安全事件。管理员可以利用这些事件检查访问行为并排查权限配置问题。

Windows 在访问控制中使用*安全标识符*（Security Identifier，SID）表示用户、组和其他安全主体。SID 在系统中以二进制结构保存，访问检查比较的是 SID，而不是账户名称。用户和管理员通常使用 `CONTOSO\\Alice` 或 `BUILTIN\\Users` 这样的名称；当应用程序需要将名称转换为 SID，或反向查询 SID 对应的名称时，会使用 Windows 账户查找接口及 LSA、SAM 或域目录等相关服务。LSASS 承载本地安全机构（Local Security Authority，LSA）的相关功能，但不能简单理解为 SRM 每次访问资源时都会根据名称重新查找账户。

SID 也可以使用标准字符串形式表示，例如 `S-1-5-32-545`。这是一种便于显示和阅读的 SID 字符串表示法。安全描述符定义语言（Security Descriptor Definition Language，SDDL）则是更完整的安全描述符文本格式；它会在所有者、主组和 ACE 的主体字段中使用 SID 字符串。因此，代码清单 2-1 输出的 `S-1-5-32-545` 是 SID 的字符串表示，不应称为“SDDL 格式的 SID”。在代码清单 2-1 中，我们使用 PowerShell 的 `Get-NtSid` 命令查询 `Users` 组对应的 SID。




```
PS> Get-NtSid -Name "Users"
Name          Sid
----          ---
BUILTIN\Users S-1-5-32-545
```


*代码清单 2-1：使用Get-NtSid查询* Users *组的SID*

我们将*Users*组的名称传递给Get-NtSid，它返回完全限定的名称，并附加了本地域*BUILTIN*。*BUILTIN\Users*的SID在不同Windows系统之间始终相同。输出还包含SDDL格式的SID，可以分解为以下用破折号分隔的部分：

- `S` 是 SID 字符串的固定前缀。
- `1` 是 SID 结构的修订版本。
- `5` 是标识符颁发机构（Identifier Authority），表示 `SECURITY_NT_AUTHORITY`（NT Authority）。
- `32` 是第一个子授权值 `SECURITY_BUILTIN_DOMAIN_RID`，表示内置账户域（BUILTIN）。
- `545` 是该内置域中的相对标识符（RID），对应 `BUILTIN\\Users` 组。

SID 的结构包含修订版本、标识符颁发机构和一个或多个子授权值。最后一个子授权值常用于标识颁发机构范围内的具体账户或组，但不能把 SID 中的每个子授权值都笼统称为 RID。

我们还可以使用Get-NtSid执行反向操作，将SDDL SID转换回名称，如代码清单 2-2所示。


```
PS> Get-NtSid -Sddl "S-1-5-32-545"
Name          Sid
----          ---
BUILTIN\Users S-1-5-32-545
```


*代码清单 2-2：使用Get-NtSid查找与SID关联的名称*

第 4 章至第 9 章将进一步讨论访问令牌、安全描述符、访问检查和安全审计；第 5 章会再次分析 SID 的二进制结构及其在安全描述符中的使用。此处先建立一个基本认识：SID 是 Windows 安全模型中标识安全主体的基础，账户名称只是便于人阅读和管理的名称，不能替代 SID 参与访问检查。接下来介绍对象管理器，以及对象句柄如何承载已经授予的访问权限。

扩展阅读：[SID Components](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-components)、[SID Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-strings)、[How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object)。

### 对象管理器

在类 Unix 操作系统中，常见的抽象是“一切皆文件”；而在 Windows 中，内核资源通常以*对象*的形式表示。文件、进程和线程等资源在内核内存中都有相应的对象结构。

从安全角度看，这一点很重要：内核对象可以关联安全描述符，用来限制哪些用户能够访问对象，以及允许执行哪些操作，例如读取或写入。

对象管理器（Object Manager）是 Windows 内核中的组件，负责管理内核对象，包括对象的创建与生命周期、对象类型，以及对象命名空间。本节先介绍对象类型，再说明如何通过对象路径和系统调用打开内核对象，最后介绍如何使用返回的句柄访问对象。

#### 对象类型

内核维护着一份对象类型列表。每种对象类型都定义了自身支持的操作和安全属性，因此内核需要知道当前对象属于哪一种类型。代码清单 2-3 展示了如何使用 `Get-NtType` 命令列出内核支持的对象类型。

~~~
PS> Get-NtType
Name
----
Type
Directory
SymbolicLink
Token
Job
Process
Thread
--snip--
~~~

*代码清单 2-3：执行 Get-NtType*

这里省略了完整列表。在作者使用的计算机上，内核支持 72 种对象类型。即使只看这段简短输出，也有几个值得注意的地方。

列表中的第一个类型是 `Type`。这意味着对象类型本身也是通过内核对象表示的。其他值得关注的类型包括 `Process` 和 `Thread`，分别对应进程和线程对象。我们将在本章后面进一步分析其他对象类型。

可以使用 `Format-List` 查看某个对象类型的属性，从而获得更多信息。稍后会展示具体示例。现在，先来看如何访问这些对象类型，这需要了解对象管理器命名空间。

#### 对象管理器命名空间

用户在文件资源管理器中看到的通常是文件系统驱动器。除此之外，Windows 内核还维护着一个用于组织和命名内核对象的空间，称为*对象管理器命名空间*（Object Manager Namespace，OMNS）。它与文件系统命名空间相互独立，主要用于内核对象的组织和查找。

OMNS 由目录对象（Directory Object）构成。目录对象的行为类似于文件系统目录：每个目录都可以包含其他对象，可以将这些对象理解为目录中的条目。不过，OMNS 中的目录并不等同于文件系统目录。每个目录对象都有自己的安全描述符，用于控制哪些用户可以列出其中的内容，以及哪些用户可以在其中创建子目录或其他对象。

可以使用反斜杠分隔的字符串表示对象在 OMNS 中的完整路径。

本书使用的 PowerShell 模块提供了一个驱动器提供程序，可以像浏览文件系统一样枚举 OMNS。代码清单 2-4 展示了如何列出 `NtObject` 驱动器的根目录。

~~~
PS> ls NtObject:\ | Sort-Object Name
Name             TypeName
----             --------
ArcName          Directory
BaseNamedObjects Directory
BindFltPort      FilterConnectionPort
Callback         Directory
CLDMSGPORT       FilterConnectionPort
clfs             Device
CsrSbSyncEvent   Event
Device           Directory
Dfs              SymbolicLink
DosDevices       SymbolicLink
--snip--
~~~

*代码清单 2-4：列出 OMNS 根目录*

代码清单 2-4 展示了 OMNS 根目录中的部分对象。默认情况下，输出包含对象名称和类型。可以看到其中有多个目录对象；只要当前用户具备相应权限，就可以继续列出这些目录的内容。

输出中还有一种重要类型：`SymbolicLink`。对象管理器符号链接可以将一个 OMNS 路径重定向到另一个路径。SymbolicLink 对象包含 `SymbolicLinkTarget` 属性，其中保存链接指向的目标路径。

~~~
PS> ls NtObject:\Dfs | Select-Object SymbolicLinkTarget
SymbolicLinkTarget
------------------
\Device\DfsClient

PS> Get-Item NtObject:\Device\DfsClient | Format-Table
Name      TypeName
----      --------
DfsClient Device
~~~

*代码清单 2-5：查看符号链接的目标*

这里先列出 `NtObject` 驱动器根目录中的对象，再读取符号链接的 `SymbolicLinkTarget` 属性，取得它指向的真实路径。随后检查目标路径 `Device\DfsClient`，可以看到它对应的是一个 `Device` 类型对象。

Windows 预先创建了几个重要的目录对象，如表 2-2 所示。

| 路径 | 描述 |
| --- | --- |
| `\BaseNamedObjects` | 用户对象的全局目录。 |
| `\Device` | 包含设备对象，例如已挂载文件系统所对应的设备。 |
| `\GLOBAL??` | 全局符号链接目录，包括驱动器映射。 |
| `\KnownDlls` | 包含特殊的已知 DLL 映射。 |
| `\ObjectTypes` | 包含已命名对象类型。 |
| `\Sessions` | 用于组织独立控制台会话的对象。 |
| `\Windows` | 包含与窗口管理器相关的对象。 |
| `\RPC Control` | 包含远程过程调用（Remote Procedure Call，RPC）端点。 |

表 2-2 中的第一个目录 `BaseNamedObjects`（BNO）在对象管理器中尤其重要。它允许用户创建命名内核对象，使本地系统上不同进程和用户能够通过名称共享资源。需要注意，创建对象时并不一定必须使用 BNO；它只是 Windows 中广泛采用的一种命名约定。

本章后面会进一步介绍其他对象目录。现在，可以在 PowerShell 中为路径添加 `NtObject:` 前缀，以列出相应目录的内容。

#### 系统调用

用户模式应用程序如何访问 OMNS 中的命名对象？用户模式代码本身不能直接操作内核对象，因此需要通过系统调用请求内核执行相应操作。系统调用接口允许用户模式应用程序调用内核模式代码。

大多数系统调用都针对对象管理器支持的某种内核对象执行操作。例如，`NtCreateMutant` 系统调用会创建一个 `Mutant` 对象。Mutant 是一种用于互斥和线程同步的内核对象。

系统调用名称通常遵循固定模式：以 `Nt` 或 `Zw` 开头。对于用户模式调用者，这两个前缀的行为相同；但如果系统调用由内核代码发起，`Zw` 前缀会影响安全检查过程。第 7 章讨论访问模式时，会进一步解释 `Zw` 前缀的作用。

前缀后面是表示操作的动词。例如，`NtCreateMutant` 中的动词是 `Create`。名称的剩余部分通常与系统调用操作的内核对象类型有关。常见的系统调用动词包括：

- **Create**：创建新对象。对应 PowerShell 中的 `New-Nt<Type>` 命令。
- **Open**：打开现有对象。对应 PowerShell 中的 `Get-Nt<Type>` 命令。
- **QueryInformation**：查询对象的信息和属性。
- **SetInformation**：设置对象的信息和属性。

有些系统调用会执行特定于对象类型的操作。例如，`NtQueryDirectoryFile` 用于查询文件目录中的条目。

下面通过 `NtCreateMutant` 的 C 语言原型，了解典型的对象创建系统调用需要哪些参数。代码清单 2-6 展示了 `NtCreateMutant` 的原型。

~~~
NTSTATUS NtCreateMutant(
    HANDLE* FileHandle,
    ACCESS_MASK DesiredAccess,
    OBJECT_ATTRIBUTES* ObjectAttributes,
    BOOLEAN InitialOwner
);
~~~

*代码清单 2-6：NtCreateMutant 的 C 原型*

第一个参数是指向 `HANDLE` 的指针。许多系统调用都会通过这类输出参数返回对象句柄；在本例中，返回的是新创建的 Mutant 对象句柄。

第二个参数是 `DesiredAccess`，用于指定调用者希望获得的访问权限。该参数是访问检查的关键，因为对象管理器会根据它判断调用者是否有权访问对象。访问检查由安全参考监视器（SRM）执行，结果取决于调用者的访问令牌和对象的安全描述符。下一节将进一步介绍句柄和 `DesiredAccess`。

第三个参数是 `ObjectAttributes`，用于定义要打开或创建的对象的属性。代码清单 2-7 展示了 `OBJECT_ATTRIBUTES` 结构。

~~~
struct OBJECT_ATTRIBUTES {
    ULONG           Length;
    HANDLE          RootDirectory;
    UNICODE_STRING* ObjectName;
    ULONG           Attributes;
    PVOID           SecurityDescriptor;
    PVOID           SecurityQualityOfService;
}
~~~

*代码清单 2-7：OBJECT_ATTRIBUTES 结构*

结构中的第一个字段是 `Length`，用于表示整个结构的长度。C 语言中常见这种设计：将结构长度作为字段保存，以便系统调用确认调用者传入的结构版本和大小是否符合要求。

接下来是 `RootDirectory` 和 `ObjectName`。这两个字段需要结合使用，它们共同决定系统调用如何查找目标对象。

`RootDirectory` 是一个已打开内核对象的句柄，用作查找目标对象时的起点。`ObjectName` 则是指向 `UNICODE_STRING` 结构的指针。该结构用于表示带有明确长度的字符串，代码清单 2-8 展示了它的 C 语言定义。

~~~
struct UNICODE_STRING {
    USHORT Length;
    USHORT MaximumLength;
    WCHAR* Buffer;
};
~~~

*代码清单 2-8：UNICODE_STRING 结构*

`UNICODE_STRING` 通过 `Buffer` 字段指向字符串数据。缓冲区由 16 位代码单元组成。Windows 文档和早期资料有时会将其描述为 UCS-2 字符串；阅读时应注意，这里的长度字段按字节计量，而不是按字符数量计量。

该结构还包含两个长度字段：`Length` 和 `MaximumLength`。`Length` 表示 `Buffer` 当前包含的有效字符串长度，单位是字节，而不是 Unicode 字符数量。对于具有 C 语言编程背景的读者，还需要注意：这个长度不包含 NUL 终止符。事实上，对象名称本身允许包含 NUL 字符。

`MaximumLength` 表示 `Buffer` 所指向缓冲区的最大长度，同样以字节为单位。由于有效长度和最大长度分别保存，调用者可以先分配一个较大的缓冲区，即使当前有效长度为零，之后也可以通过 `Buffer` 更新字符串内容。

这两个长度字段都是 `USHORT`，即无符号 16 位整数。由于长度以字节为单位，字符串最多可以包含 32,767 个字符。

指定对象名称时有两种方式：

- 将 `ObjectName` 设置为完整的绝对路径，例如 `\BaseNamedObjects\ABC`。
- 将 `RootDirectory` 设置为 `\BaseNamedObjects` 目录对象的句柄，再将 `ABC` 作为 `ObjectName` 传递。

这两种方式最终都会打开同一个对象。

回到代码清单 2-7，`ObjectName` 后面是 `Attributes` 字段。它包含一组标志，用于修改对象名称查找过程，或控制返回句柄的属性。表 2-3 列出了这些标志。

表 2-3. 对象属性标志

| 标志名称 | 描述 |
| --- | --- |
| Inherit | 将句柄标记为可继承。 |
| Permanent | 将对象标记为永久对象。 |
| Exclusive | 创建对象时将其标记为独占对象。只有同一进程能够打开该对象的句柄。 |
| CaseInsensitive | 查找对象名称时不区分大小写。 |
| OpenIf | 使用 Create 调用时，如果对象已经存在，则打开现有对象。 |
| OpenLink | 如果对象是符号链接，则打开链接对象本身；否则跟随链接。此标志仅由配置管理器使用。 |
| KernelHandle | 在内核模式下使用时，将句柄作为内核句柄打开，防止用户模式应用程序直接访问该句柄。 |
| ForceAccessCheck | 在内核模式下使用时，强制执行访问检查，即使调用的是系统调用的 Zw 版本。 |
| IgnoreImpersonatedDeviceMap | 在线程模拟其他身份时，禁用设备映射。 |
| DontReparse | 指示系统不要跟随路径中包含的符号链接。 |

`OBJECT_ATTRIBUTES` 结构中的最后两个字段允许调用者指定安全服务质量（Security Quality of Service，SQoS）和安全描述符。第 4 章将介绍 SQoS，第 5 章则会讨论安全描述符。

代码清单 2-6 中的 `NtCreateMutant` 还有一个特定于 Mutant 对象的布尔参数 `InitialOwner`，用于指定新创建的 Mutant 是否立即由调用者拥有。其他系统调用也可能包含更复杂、且只适用于特定对象类型的参数；本书后面会进一步介绍这些情况。


#### NTSTATUS 代码

所有系统调用都返回一个 32 位的 NTSTATUS 代码。此状态代码由多个组件打包到 32 位中组成，如 图 2-3 所示。



![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure2-3.webp)

图 2-3：NT 状态代码结构

最高的两位（第 31 和 30 位）表示状态代码的*严重性*。表 2-4 显示了可用的值。

| 严重性名称                  | 值    |
| :-------------------------- | :---- |
| STATUS_SEVERITY_SUCCESS     | 0     |
| STATUS_SEVERITY_INFORMATIONAL | 1   |
| STATUS_SEVERITY_WARNING     | 2     |
| STATUS_SEVERITY_ERROR       | 3     |

如果严重性级别表示警告或错误，则状态代码的第 31 位将被设置为 1。如果状态代码被视为有符号的 32 位整数，则该位表示负值。常见的编程实践是假设如果状态代码为负，则代表错误；如果为正，则代表成功。从表中可以看出，这种假设并不完全正确——负状态代码也可能是警告——但在实践中已经足够有效。

图 2-3 中的下一个组件 *CC* 是客户代码。这是一个单比特标志，指示状态代码是由 Microsoft 定义（值为 0）还是由第三方定义（值为 1）。第三方并没有义务严格遵循此约定，因此不能将其作为绝对的判断依据。

客户代码之后是 *R* 位，这是一个保留位，必须设置为 0。

接下来的 12 位表示*功能设施（Facility）*代码——即与该状态码关联的内核子系统或组件。微软已预先定义了约 50 个用于自身系统的功能设施代码（Facility）。第三方应定义自己的设施，并将其与客户代码结合，以区别于 Microsoft。表 2-5 显示了一些常见的设施。

| 设施名称        | 值    | 描述                                        |
| :-------------- | :---- | :------------------------------------------ |
| FACILITY_DEFAULT | 0    | 用于常见状态代码的默认设施                  |
| FACILITY_DEBUGGER | 1   | 用于与调试器关联的代码                      |
| FACILITY_NTWIN32 | 7    | 用于源自 Win32 API 的代码                   |

最后一个组件 *状态代码* 是一个 16 位数字，在其所属的功能设施（Facility）代码范围内保持唯一，由具体实现者定义每个数值的含义。PowerShell 模块包含一个示例，展示了如何从状态代码中提取信息，如 代码清单 2-9 所示。




```
PS> Get-NtStatus
Status     StatusName                Message
------     ----------                -------
00000000   STATUS_SUCCESS            STATUS_SUCCESS
00000001   STATUS_WAIT_1             STATUS_WAIT_1
00000080   STATUS_ABANDONED_WAIT_0   STATUS_ABANDONED_WAIT_0
000000C0   STATUS_USER_APC           STATUS_USER_APC
000000FF   STATUS_ALREADY_COMPLETE   The requested action was completed by...
00000100   STATUS_KERNEL_APC         STATUS_KERNEL_APC
00000101   STATUS_ALERTED            STATUS_ALERTED
00000102   STATUS_TIMEOUT            STATUS_TIMEOUT
00000103   STATUS_PENDING            The operation that was requested is p...
--snip--
```


*代码清单 2-9：从 NTSTATUS 代码中提取信息的示例*

注意一些状态值，如 STATUS_PENDING，具有人类可读的消息。此消息并未嵌入在 PowerShell 模块中；相反，它存储在 Windows 库中，可以在运行时提取。

当我们通过 PowerShell 命令调用系统调用时，其状态代码通过 .NET 异常呈现。例如，如果我们尝试打开一个不存在的目录对象，我们将在控制台中看到如 代码清单 2-10 所示的异常。




```
PS> Get-NtDirectory \THISDOESNOTEXIST
❶ Get-NtDirectory : (0xC0000034) - Object Name not found.
--snip--

PS> Get-NtStatus 0xC0000034 | Format-List
Status         : 3221225524
❷ StatusSigned   : -1073741772
StatusName     : STATUS_OBJECT_NAME_NOT_FOUND
Message        : Object Name not found.
Win32Error     : ERROR_FILE_NOT_FOUND
Win32ErrorCode : 2
Code           : 52
CustomerCode   : False
Reserved       : False
Facility       : FACILITY_DEFAULT
Severity       : STATUS_SEVERITY_ERROR
```


*代码清单 2-10：尝试打开不存在的目录时生成的 NTSTATUS 异常*

在代码清单 2-10 中，我们使用 `Get-NtDirectory` 尝试打开不存在的路径 `\THISDOESNOTEXIST`，因此得到 NTSTATUS `0xC0000034`，输出中同时显示了解码后的错误信息❶。若要查看该状态码的其他字段，可以将其传递给 `Get-NtStatus`，并使用 `Format-List` 展开结果，其中包括 Facility 和 Severity。NTSTATUS 按 32 位值解释；某些输出还会将相同位模式显示为有符号整数，因此数值看起来可能不同❷。

#### 对象句柄

对象管理器在内核中通过指针引用对象。由于用户模式应用程序不能直接读写内核内存，因此需要通过系统调用返回的句柄来访问对象。每个运行中的进程都有自己的*句柄表（Handle Table）*，其中的每个条目主要包含以下三项信息：

- 句柄的数值标识
- 授予该句柄的访问权限，例如读取或写入权限
- 指向内核内存中对象结构的指针

内核在根据句柄访问对象之前，需要通过 `ObReferenceObjectByHandle` 等内核 API，从句柄表中查找对应的对象指针。采用这种间接引用机制，内核可以向用户模式应用程序返回句柄值，而无需直接暴露内核对象的地址。图 2-4 展示了句柄的查找过程。

句柄不仅用于定位对象，也承载打开对象时已经授予的访问权限。应用程序请求打开对象时，系统根据请求线程的有效安全上下文和对象安全描述符执行访问检查；检查成功后，返回的句柄会记录实际授予的访问掩码。之后通过该句柄执行操作时，系统会检查句柄是否具有该操作所需的权限。一般而言，修改对象的 DACL 不会自动收回此前已经通过句柄授予的权限，因此不能把“修改 DACL”理解为立即撤销所有现有句柄的访问能力。具体对象操作仍可能包含额外的安全检查。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure2-4.webp)

图 2-4：句柄表查找过程

图 2-4 展示了用户进程尝试对 Mutant 对象执行操作的过程。进程首先将句柄值作为参数传递给系统调用❶；随后，系统调用的内核实现通过相应的内核 API 查询该进程的句柄表，取得句柄所引用的内核对象指针❷。

内核 API 会检查句柄已获授的访问权限是否足以执行本次操作，并确认句柄引用的对象类型是否符合系统调用的要求。若权限不足，操作会以 `STATUS_ACCESS_DENIED` 失败；若对象类型不匹配❸，则返回 `STATUS_OBJECT_TYPE_MISMATCH`。

这两项检查都与系统安全有关。访问权限检查可防止调用者利用权限不足的句柄执行操作，例如通过只具有读取权限的文件句柄写入数据。对象类型检查则确保系统调用收到的是预期类型的对象，避免将不匹配的对象按错误类型处理。检查通过后，系统调用才能继续使用取得的对象指针处理请求。

##### 访问掩码

句柄表中记录已授予权限的字段是一个 32 位位域，称为*访问掩码（Access Mask）*。系统调用的 `DesiredAccess` 参数也采用相同的位域格式。第 7 章将详细介绍请求的访问权限以及访问检查如何决定实际授予的权限。

访问掩码由四个部分组成，如图 2-5 所示。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure2-5.webp)

图 2-5：访问掩码结构

其中最重要的是占 16 位的*对象类型特定访问权限（Type-specific Access）*，用于表示特定类型内核对象所支持的操作。例如，File 对象的访问掩码可以使用不同的位分别表示读取和写入权限，而用于同步的 Event 对象可能只需要一个权限位来表示是否允许将事件设置为有信号状态。

接下来是*标准访问权限（Standard Access）*部分，用于表示适用于不同对象类型的通用操作，包括：

- 删除  移除对象；例如，从磁盘或注册表中删除

- 读取控制  读取对象的安全描述符信息

- 写入DAC  将安全描述符的自由访问控制列表(Access Control List, ACL)写入对象

- 写入所有者  将所有者信息写入对象

- 同步等待对象；例如，等待进程退出或互斥体被解锁。


我们将在第5章和第6章中更详细地介绍与安全相关的访问。

在此之前是*保留*和*特殊访问*位。这些位大多为保留位，但包含两个访问值：

- AccessSystemSecurity  读取或写入对象的审计信息

- MaximumAllowed  在执行访问检查时请求对对象的最大访问权限


我们将在第9章中介绍AccessSystemSecurity访问，在第7章中介绍MaximumAllowed访问。

访问掩码的四个高位表示*通用访问权限*（Generic Access Rights）：`GENERIC_READ`、`GENERIC_WRITE`、`GENERIC_EXECUTE` 和 `GENERIC_ALL`。它们并不只出现在系统调用的 `DesiredAccess` 参数中，也可以出现在 ACE 的权限掩码中。通用权限提供了一组与具体对象类型无关的请求类别，但“读取”或“写入”在文件、进程、令牌等不同对象上对应的具体操作并不相同。

因此，每种可保护对象类型都定义自己的*通用映射表*（Generic Mapping），将四类通用权限映射为该对象类型支持的具体访问位。系统在执行访问检查时，会结合目标对象类型处理请求中的通用权限及 ACE 中的通用权限。成功打开对象后，句柄记录的是适用于该对象类型的实际授予权限，而不是让调用者以后继续使用一个含义模糊的 `GENERIC_READ`。代码清单 2-11 使用原书工具展示不同对象类型的通用映射表。


```
PS> Get-NtType | Select-Object Name, GenericMapping
Name                            GenericMapping
----                            --------------
Type                            R:00020000 W:00020000 E:00020000 A:000F0001
Directory                       R:00020003 W:0002000C E:00020003 A:000F000F
SymbolicLink                    R:00020001 W:00020000 E:00020001 A:000F0001
Token                           R:0002001A W:000201E0 E:00020005 A:000F01FF
--snip--
```


*代码清单 2-11：显示对象类型的通用映射表*

类型数据不提供每个特定访问掩码的名称。然而，对于所有常见类型，PowerShell模块提供了一个枚举类型来表示类型特定访问。我们可以通过Get-NtTypeAccess命令访问此类型。代码清单 2-12展示了File类型的示例。


```
PS> Get-NtTypeAccess -Type File
Mask       Value                GenericAccess
----       -----                -------------
00000001   ReadData             Read, All
00000002   WriteData            Write, All
00000004   AppendData           Write, All
00000008   ReadEa               Read, All
00000010   WriteEa              Write, All
00000020   Execute              Execute, All
00000040   DeleteChild          All
00000080   ReadAttributes       Read, Execute, All
00000100   WriteAttributes      Write, All
00010000   Delete               All
00020000   ReadControl          Read, Write, Execute, All
00040000   WriteDac             All
00080000   WriteOwner           All
00100000   Synchronize          Read, Write, Execute, All
```


*代码清单 2-12：显示File对象类型的访问掩码*

Get-NtTypeAccess命令的输出显示访问掩码值、PowerShell模块已知的访问名称以及它将映射到的通用访问。请注意，某些访问类型仅授予All；这意味着即使您请求了通用读、写和执行访问，也不会获得这些权限。

软件开发工具包（SDK）名称

为提高可用性，PowerShell模块修改了Windows软件开发工具包（SDK）中访问权限的原始名称。您可以使用Get-NtTypeAccess命令的SDKName属性查看等效的SDK名称：


```
PS> Get-NtTypeAccess -Type File | Select SDKName, Value
SDKName                  Value
-------                  -----
FILE_READ_DATA        ReadData
FILE_WRITE_DATA      WriteData
FILE_APPEND_DATA    AppendData
--snip--
```


这些名称映射对于将原生代码移植到PowerShell非常有用。

您可以使用Get-NtAccessMask命令在数值访问掩码和特定对象类型之间进行转换，如代码清单 2-13所示。


```
PS> Get-NtAccessMask -FileAccess ReadData, ReadAttributes, ReadControl
Access
------
00020081

PS> Get-NtAccessMask -FileAccess GenericRead
Access
------
80000000

PS> Get-NtAccessMask -FileAccess GenericRead -MapGenericRights
Access
------
00120089

PS> Get-NtAccessMask 0x120089 -AsTypeAccess File
ReadData, ReadEa, ReadAttributes, ReadControl, Synchronize
```


*代码清单 2-13：使用Get-NtAccessMask转换访问掩码*

在代码清单 2-13中，我们为File类型指定了访问权限，该命令使用File类型的通用映射转换为特定访问掩码。最后，我们使用AsTypeAccess参数将原始访问掩码转换回类型访问，并指定要使用的内核类型。

如代码清单 2-14所示，您可以通过PowerShell对象的GrantedAccess属性查询对象句柄的已授予访问掩码。这将返回访问掩码的枚举类型格式。要检索数值，请使用GrantedAccessMask属性。


```
PS> $mut = New-NtMutant
PS> $mut.GrantedAccess
ModifyState, Delete, ReadControl, WriteDac, WriteOwner, Synchronize

PS> $mut.GrantedAccessMask
Access
------
001F0001
```


*代码清单 2-14：使用GrantedAccessMask显示访问掩码的数值*

内核通过 `NtQuerySystemInformation` 系统调用提供了一个功能，用于转储系统上所有句柄表条目。我们可以使用 PowerShell 中的 `Get-NtHandle` 命令访问句柄表，如 代码清单 2-15 所示。


```
PS> Get-NtHandle -ProcessId $pid
ProcessId  Handle     ObjectType           Object               GrantedAccess
---------  ------     ----------           ------               -------------
22460      4          Process              FFFF800224F02080     001FFFFF
22460      8          Thread               FFFF800224F1A140     001FFFFF
22460      12         SymbolicLink         FFFF9184AC639FC0     000F0001
22460      16         Mutant               FFFF800224F26510     001F0001
--snip--
```


*代码清单 2-15：使用 Get-NtHandle 显示当前进程的句柄表*

每个句柄条目包含对象的类型、内核对象在内核内存中的地址以及授予的访问掩码。

一旦应用程序使用完句柄，可以通过 `NtClose` API 关闭它。如果您从 Get 或 New 调用中收到了 PowerShell 对象，则可以调用该对象的 `Close` 方法关闭句柄。您还可以在 PowerShell 中使用 `Use-NtObject` 命令自动关闭对象句柄，该命令会调用一个脚本块，在脚本块执行完毕后自动关闭句柄。代码清单 2-16 提供了这两种方法的示例。


```
PS> $m = New-NtMutant \BaseNamedObjects\ABC
PS> $m.IsClosed
False

PS> $m.Close()
PS> $m.IsClosed
True

PS> Use-NtObject($m = New-NtMutant \BaseNamedObjects\ABC) {
    $m.FullPath
}
\BaseNamedObjects\ABC

PS> $m.IsClosed
True
```


*代码清单 2-16：关闭对象句柄*

如果您不手动关闭句柄，.NET 垃圾回收器会自动关闭未被引用（例如，保存在 PowerShell 变量中）的对象的句柄。不过，您应该养成手动关闭句柄的习惯；否则，您可能需要等待很长时间才能释放资源，因为垃圾回收器可能在任何时候运行。

如果内核对象结构不再被引用，无论是通过句柄还是内核组件，该对象也会被销毁。一旦对象被销毁，其所有分配的内存都会被清理，如果它在 OMNS 中存在名称，该名称也会被移除。

##### 永久对象

可以让内核将对象标记为永久对象，防止对象在所有句柄关闭时被销毁，并允许其名称保留在 OMNS 中。要使对象永久化，您需要在创建对象时指定 `Permanent` 属性标志，或者使用系统调用 `NtMakePermanentObject`，该调用映射到任何 Get 或 New 命令返回的对象句柄上的 `MakePermanent` 调用。您需要特殊特权 `SeCreatePermanentPrivilege` 才能执行此操作；我们将在 第 4 章 中讨论特权。

相反的操作，`NtMakeTemporaryObject`（或 PowerShell 中的 `MakeTemporary` 方法），会移除永久设置并允许对象被销毁。销毁不会发生，直到所有指向该对象的句柄都已关闭。此操作不需要任何特殊特权，但确实需要对对象具有 Delete 访问权限才能成功。

请注意，File 和 Key 对象始终具有永久名称，因为它们不存在于 OMNS 中；要移除这些类型对象的名称，您必须使用系统调用显式删除它们。

##### 句柄复制

您可以使用 `NtDuplicateObject` 系统调用复制句柄。您可能想要这样做的主要原因是允许进程对内核对象进行额外引用。内核对象在所有句柄关闭之前不会被销毁，因此创建新句柄可以维持内核对象的存在。

句柄复制还可以用于在进程之间传递对象访问能力。复制时可以保留源句柄的访问权限，也可以为新句柄指定较窄的访问掩码。例如，将文件句柄复制给另一个进程时，可以只授予读取权限，使接收方无法通过这个新句柄写入文件。

但需要区分两种情况：如果接收进程的自身安全令牌也满足对象 DACL 的要求，它可能直接重新打开对象并请求更高权限；此时，限制复制句柄的权限并不能阻止它通过独立的访问检查获得权限。相反，如果接收进程本身无权重新打开对象，那么传递一个权限受限的句柄就可能成为它访问该对象的唯一途径。句柄传递因此也是一种权限委派，不能只把它看作普通的数据传递。

代码清单 2-17 展示了使用 `Copy-NtObject` 命令（封装了 `NtDuplicateObject`）在同一进程内进行复制的一些示例。我们将在 第 8 章 中再次讨论句柄复制和安全检查。


```
❶ PS> $mut = New-NtMutant "\BaseNamedObjects\ABC"
PS> $mut.GrantedAccess
ModifyState, Delete, ReadControl, WriteDac, WriteOwner, Synchronize

❷ PS> Use-NtObject($dup = Copy-NtObject $mut) {
    $mut
    $dup
    Compare-NtObject $mut $dup
}
Handle Name NtTypeName Inherit ProtectFromClose
------ ---- ---------- ------- ----------------
1616   ABC  Mutant     False   False
2212   ABC  Mutant     False   False
True

❸ PS> $mask = Get-NtAccessMask -MutantAccess ModifyState
PS> Use-NtObject($dup = Copy-NtObject $mut -DesiredAccessMask $mask) {
    $dup.GrantedAccess
    Compare-NtObject $mut $dup
}
ModifyState
True
```


*代码清单 2-17：使用 Copy-NtObject 复制句柄*

首先，我们创建一个新的 Mutant 对象来测试句柄复制，并提取当前授予的访问权限，结果显示有六种访问权限 ❶。对于初始复制，我们将保持相同的授予访问权限 ❷。你可以在输出的第一列中看到句柄是不同的。然而，我们调用 `Compare-NtObject` 来确定这两个句柄是否指向相同的底层内核对象，返回结果为 `True`。接下来，我们获取 Mutant 的 `ModifyState` 访问权限的访问掩码，并复制句柄，请求该访问权限 ❸。我们可以在输出中看到，授予的访问权限现在仅为 `ModifyState`。然而，`Compare-NtObject` 的返回值仍然表明这两个句柄指向同一个对象。

与句柄复制相关的还有句柄属性 `Inherit` 和 `ProtectFromClose`。设置 `Inherit` 允许新进程在创建时继承该句柄。这允许你将句柄传递给新进程，以执行诸如将控制台输出文本重定向到文件等任务。

设置 `ProtectFromClose` 可保护句柄不被关闭。你可以通过设置对象的 `ProtectFromClose` 属性来设置此属性，这将在原生句柄上设置该属性。代码清单 2-18 展示了其使用示例。




```
PS> $mut = New-NtMutant
PS> $mut.ProtectFromClose = $true
PS> Close-NtObject -SafeHandle $mut.Handle -CurrentProcess
STATUS_HANDLE_NOT_CLOSABLE
```


*代码清单 2-18：测试 ProtectFromClose 句柄属性*

任何关闭句柄的尝试都会以 `STATUS_HANDLE_NOT_CLOSABLE` 状态码失败，并且句柄将保持打开状态。

#### 查询和设置信息系统调用

内核对象通常存储有关其状态的信息。例如，进程对象存储其创建时的时间戳。为了允许我们检索此信息，内核可能已经实现了一个特定的“获取进程创建时间”系统调用。然而，由于各种对象类型存储的信息量庞大，这种方法很快就会变得不可行。

相反，内核实现了通用的查询和设置信息系统调用，其参数遵循所有内核对象类型的通用模式。代码清单 2-19 展示了查询信息系统调用的模式，以进程类型为例；对于其他类型，只需将 `Process` 替换为内核类型的名称。


```
NTSTATUS NtQueryInformationProcess(
    HANDLE                    Handle,
    PROCESS_INFORMATION_CLASS InformationClass,
    PVOID                     Information,
    ULONG                     InformationLength,
    PULONG                    ReturnLength
)
```


*代码清单 2-19：进程类型的查询信息系统调用示例*

所有查询信息系统调用都将对象句柄作为第一个参数。第二个参数 `InformationClass` 描述了要查询的进程信息类型。信息类是一个枚举值；SDK 指定了信息类的名称，我们可以提取并在 PowerShell 中实现。查询某些类型的信息可能需要特殊权限或管理员访问权限。

对于每个信息类，我们需要指定一个不透明缓冲区来接收查询的信息，以及缓冲区的长度。系统调用还会返回一个长度值，该值有两个用途：如果系统调用成功，它指示缓冲区中有多少内容被填充；如果系统调用失败，它指示缓冲区需要多大，并返回 `STATUS_INFO_LENGTH_MISMATCH` 或 `STATUS_BUFFER_TOO_SMALL`。

然而，你应该谨慎依赖返回的长度来确定传递给查询的缓冲区大小。某些信息类和类型在提供的缓冲区过小时不会正确设置所需的长度。这使得在不预先知道数据格式的情况下查询数据变得困难。不幸的是，即使是 SDK 也很少记录所需的确切大小。

如 代码清单 2-20 所示，设置信息调用遵循类似的模式。主要区别在于没有返回长度参数，并且在这种情况下，缓冲区是系统调用的输入。




```
NTSTATUS NtSetInformationProcess(
    HANDLE                    Handle,
    PROCESS_INFORMATION_CLASS InformationClass,
    PVOID                     Information,
    ULONG                     InformationLength
)
```


*代码清单 2-20：进程类型的设置信息系统调用示例*

在 PowerShell 模块中，你可以使用 `Get-NtObjectInformation` 和 `Set-NtObjectInformation` 命令来调用这些系统调用。例如，要查询进程信息类，可以使用 `Get-NtObjectInformation` 命令，如 代码清单 2-21 所示。请注意，某些信息类名称可能从列表中缺失，因为微软并不总是记录它们。




```
PS> Get-NtObjectInformationClass Process
Key                     Value
---                     -----
ProcessBasicInformation     0
ProcessQuotaLimits          1
ProcessIoCounters           2
ProcessVmCounters           3
ProcessTimes                4
--snip--
```


*代码清单 2-21：列出进程类型的信息类*

要调用查询信息系统调用，可使用 `Get-NtObjectInformation`，并指定一个打开的对象句柄和信息类别。要调用设置信息，则使用 `Set-NtObjectInformation`。代码清单 2-22 展示了如何使用 `Get-NtObjectInformation` 的示例。




```
PS> $proc = Get-NtProcess -Current
❶ PS> Get-NtObjectInformation $proc ProcessTimes
Get-NtObjectInformation : (0xC0000023) - {Buffer Too Small}
The buffer is too small to contain the entry. No information has been written to the buffer.
--snip--

❷ PS> Get-NtObjectInformation $proc ProcessTimes -Length 32
43
231
39
138
--snip--

❸ PS> Get-NtObjectInformation $proc ProcessTimes -AsObject
CreateTime         ExitTime KernelTime UserTime
----------         -------- ---------- --------
132480295787554603 0        35937500   85312500
```


*代码清单 2-22：查询进程对象的基本信息*

`Process` 类型未为 `ProcessTimes` 信息类别设置返回长度，因此如果不指定任何长度，操作会生成 `STATUS_BUFFER_TOO_SMALL` 错误❶。然而，通过检查或暴力尝试，您可以发现数据长度为 32 字节。使用 `Length` 参数❷指定此值后，查询即可成功，并返回字节数组形式的数据。

对于许多信息类别，`Get-NtObjectInformation` 命令已知查询数据的大小和结构。如果指定 `AsObject` 参数❸，您将获得预格式化的对象，而非字节数组。

此外，对于许多信息类别，句柄对象本身已公开了用于设置或查询值的属性和方法。这些值会被解码为使用格式；例如，在代码清单 2-22中，时间采用内部格式。对象上的 `CreationTime` 属性会以人类可读的日期和时间格式呈现。




```
PS> $proc | Format-List
SessionId       : 2
ProcessId       : 5484
ParentProcessId : 8108
PebAddress      : 46725963776
--snip--

PS> $proc.CreationTime
Saturday, October 24, 17:12:58
```


*代码清单 2-23：查询句柄对象的属性并检查 `CreationTime`*

类型的 `QueryInformation` 和 `SetInformation` 类别通常具有相同的枚举值。内核可以将信息类别的枚举值限制为一种操作类型，如果值无效，则返回 `STATUS_INVALID_INFO_CLASS` 状态码。对于某些类型（如注册表键），查询和设置的信息类别有所不同，如代码清单 2-24所示。




```
PS> Get-NtObjectInformationClass Key
Key                     Value
---                     -----
KeyBasicInformation         0
--snip--

PS> Get-NtObjectInformationClass Key -Set
Key                     Value
---                     -----
KeyWriteTimeInformation     0
--snip--
```


*代码清单 2-24：检查 `Key` 类型的 `QueryInformation` 和 `SetInformation` 类别*

仅使用类型名称调用 `Get-NtObjectInformationClass` 会返回 `QueryInformation` 类别。如果指定类型名称和 `Set` 参数，则会获得 `SetInformation` 类别。请注意，显示的两个条目名称不同，因此代表不同的信息。

### 输入/输出管理器

输入/输出（I/O）管理器通过*设备驱动程序*提供对I/O设备的访问。这些驱动程序的主要目的是实现文件系统。例如，当您在计算机上打开文档时，文件通过文件系统驱动程序变得可用。I/O管理器还支持其他类型的驱动程序，例如键盘和显卡等设备，但这些驱动程序实际上只是文件系统驱动程序的变体。

驱动程序可以通过 `NtLoadDriver` 系统调用加载，也可以由即插即用（Plug and Play，PnP）管理器根据设备状态和驱动程序配置进行加载。I/O 管理器会维护已加载驱动程序对应的驱动程序对象；相关对象可在对象管理器的 `\Driver` 目录中查看，但普通用户通常不需要直接访问该目录。与设备驱动程序交互时，应用程序通常通过设备对象及相应的 I/O 请求完成操作。

驱动程序负责使用`IoCreateDevice` API创建新的设备对象。一个驱动程序可以关联多个设备对象；如果不需要用户交互，它也可以关联零个设备对象。如代码清单 2-25所示，我们可以通过OMNS以普通用户身份列出*Device*目录的内容。




```
PS> ls NtObject:\Device
Name                                     TypeName
----                                     --------
_HID00000034                             Device
DBUtil_2_3                               Device
000000c7                                 Device
000000b3                                 Device
UMDFCtrlDev-0f8ff736-55d7-11ea-b5d8-2... Device
0000006a                                 Device
--snip--
```


*代码清单 2-25：显示设备对象*

在输出中，我们可以看到对象的类型名称都是Device。但是，如果您寻找名称中包含Device的系统调用，您将一无所获。这是因为我们不使用专用的系统调用与I/O管理器交互；而是使用文件对象系统调用，如`NtCreateFile`。我们可以通过`New-NtFile`和`Get-NtFile`访问这些系统调用，它们分别用于创建和打开文件，如代码清单 2-26所示。




```
PS> Use-NtObject($f = Get-NtFile "\SystemRoot\notepad.exe") {
    $f | Select-Object FullPath, NtTypeName
}
FullPath                                    NtTypeName
--------                                    ----------
❶ \Device\HarddiskVolume3\Windows\notepad.exe File

PS> Get-Item NtObject:\Device\HarddiskVolume3
Name            TypeName
----            --------
HarddiskVolume3 Device
```


*代码清单 2-26：打开设备对象并显示其卷路径*

在此示例中，我们从*Windows*目录打开*notepad.exe*。*SystemRoot*符号链接指向系统驱动器上的*Windows*目录。由于*SystemRoot*符号链接是OMNS的一部分，OMNS最初处理文件访问。通过打开的句柄，我们可以选择文件的完整路径和类型名称。

查看结果，我们可以看到完整路径以*Device\HarddiskVolume3\*开头。如果我们尝试显示设备，我们会发现它的类型是Device。一旦对象管理器找到设备对象，它就将路径的其余部分的责任移交给I/O管理器，后者调用内核驱动程序中的适当方法。

我们可以使用`Get-NtKernelModule`命令列出加载到内核中的驱动程序（代码清单 2-27）。




```
PS> Get-NtKernelModule
Name         ImageBase        ImageSize
----         ---------        ---------
ntoskrnl.exe FFFFF8053BEAA000 11231232
hal.dll      FFFFF8053BE07000 667648
kd.dll       FFFFF8053B42E000 45056
msrpc.sys    FFFFF8053B48E000 393216
ksecdd.sys   FFFFF8053B45E000 172032
--snip--
```


*代码清单 2-27：枚举所有已加载的内核驱动程序*

与其他操作系统（如Linux）不同，Windows不通过内置系统调用实现核心网络协议（如TCP/IP）。相反，Windows有一个I/O管理器驱动程序，即*辅助功能驱动程序（AFD）*，它为应用程序提供对网络服务的访问。您无需直接处理该驱动程序；Win32提供了一个BSD套接字风格的API，称为*WinSock*，用于处理对它的访问。除了标准的互联网协议套件（如TCP/IP）外，AFD还实现了其他网络套接字类型，例如Unix套接字和用于与虚拟机通信的定制Hyper-V套接字。

关于I/O管理器，我们暂时就介绍到这里。接下来，让我们转向另一个重要的子系统，进程和线程管理器。

### 进程与线程管理器

用户模式代码通常在*进程*（Process）的地址空间和执行环境中运行。每个进程包含一个或多个*线程*（Thread），由线程实际执行指令。进程和线程都是受访问控制保护的内核对象。这一点很重要，因为进程与线程的访问权限关系到代码执行及其安全上下文。与许多具有对象名称的内核对象不同，通常需要使用数值形式的*进程 ID（PID）*或*线程 ID（TID）*来标识和打开进程或线程。

要获取正在运行的进程和线程列表，你可以通过调用打开系统调用并尝试每个可能的ID来暴力枚举ID空间，但这会花费较长时间。幸运的是，`NtQuerySystemInformation`系统调用提供了`SystemProcessInformation`信息类，使我们无需访问进程对象即可枚举进程和线程。

我们可以使用`Get-NtProcess`和`Get-NtThread`命令并传入`InfoOnly`参数来访问进程和线程列表，如代码清单 2-28所示。我们也可以使用内置的`Get-Process`命令来产生类似的输出。每个返回的对象都有一个`Threads`属性，我们可以查询该属性以获取线程信息。

```
PS> Get-NtProcess -InfoOnly
PID PPID Name          SessionId
--- ---- ----          ---------
0   0    Idle          0
4   0    System        0
128 4    Secure System 0
192 4    Registry      0
812 4    smss.exe      0
920 892  csrss.exe     0
--snip--

PS> Get-NtThread -InfoOnly
TID PID ProcessName StartAddress
--- --- ----------- ------------
0   0   Idle        FFFFF8004C9CAFD0
0   0   Idle        FFFFF8004C9CAFD0
--snip--
```

*代码清单 2-28：无需高权限即可显示进程和线程*

输出中的前两个进程比较特殊。第一个是 PID 为 0 的空闲进程（Idle Process），其中的线程在系统空闲时运行，通常不需要直接操作它。第二个是 PID 为 4 的系统进程（System Process）。该进程完全在内核模式下运行，内核或驱动程序执行的后台线程通常与系统进程关联。

要打开进程或线程，我们需要知道其PID或TID。我们可以使用`OpenProcess`或`OpenThread` API，或者使用`Get-NtProcess`和`Get-NtThread`命令。例如，代码清单 2-29展示了如何查询当前进程的命令行和可执行文件路径。

```
PS> $proc = Get-NtProcess -ProcessId $pid
PS> $proc.CommandLine
"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"

PS> $proc.Win32ImagePath
C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe
```

*代码清单 2-29：通过进程ID打开当前进程*

当你使用ID打开进程或线程对象时，你将收到一个句柄。为方便起见，内核还支持两个*伪句柄*，分别引用当前进程和当前线程。当前进程的伪句柄是转换为句柄的值-1，当前线程的伪句柄是-2。你可以通过向`Get-NtProcess`和`Get-NtThread`命令传递`Current`参数而不是ID来访问这些伪句柄。

需要注意的是，进程与线程是分别受到访问控制保护的对象。能否取得某个线程的句柄，并不完全取决于调用者能否访问该线程所属的进程。

### 内存管理器

每个进程都有自己独立的虚拟内存地址空间，供开发者按需使用。32位进程最多可访问2GB的虚拟内存地址空间（在64位Windows上为4GB），而64位进程则可访问高达128TB。内核的*内存管理器*子系统负责分配这一地址空间。

你的计算机不太可能拥有128TB的物理内存，但内存管理器有办法让它看起来比实际物理内存更多。例如，它可以使用文件系统上的专用文件，称为*页面文件*，在内存暂时不需要时存储数据。由于文件系统的可用存储空间远大于计算机的物理内存，这可以营造出大内存的假象。

虚拟内存空间由内存分配共享，它存储每个进程的运行状态及其可执行代码。每个内存分配可以有一系列保护状态，如只读或读写，这些状态必须根据内存的用途来设置。例如，要执行代码，内存的保护状态必须是执行读或执行读写。

如果你对进程句柄拥有查询有限信息访问权限，可以通过调用`NtQueryVirtualMemory`查询进程的所有内存状态信息。然而，读取和写入内存数据分别需要`VmRead`和`VmWrite`访问权限，并调用`NtReadVirtualMemory`和`NtWriteVirtualMemory`。

可以使用`NtAllocateVirtualMemory`和`NtFreeVirtualMemory`在进程中分配新内存和释放内存，这两者都需要`VmOperation`访问权限。最后，你可以使用`NtProtectVirtualMemory`更改内存的保护状态，这也需要`VmOperation`访问权限。

#### NtVirtualMemory命令

PowerShell通过`Get-`、`Add-`、`Read-`、`Write-`、`Remove-`和`Set-NtVirtualMemory`命令封装了这些系统调用。请注意，这些命令都接受一个可选的`Process`参数，允许你访问不同于当前进程的内存。代码清单 2-30展示了这些命令的实际应用。

```
❶ PS> Get-NtVirtualMemory
Address          Size   Protect          Type    State   Name
-------          ----   -------          ----    -----   ----
000000007FFE0000 4096   ReadOnly         Private Commit
000000007FFEF000 4096   ReadOnly         Private Commit
000000E706390000 241664 None             Private Reserve
000000E7063CB000 12288  ReadWrite, Guard Private Commit
000000E7063CE000 8192   ReadWrite        Private Commit
000000F6583F0000 12288  ReadOnly         Mapped  Commit  powershell.exe.mui
--snip--

❷ PS> $addr = Add-NtVirtualMemory -Size 1000 -Protection ReadWrite
PS> Get-NtVirtualMemory -Address $addr
Address          Size   Protect          Type    State   Name
-------          ----   -------          ----    -----   ----
000002624A440000 4096   ReadWrite        Private Commit

❸ PS> Read-NtVirtualMemory -Address $addr -Size 4 | Out-HexDump
00 00 00 00

❹ PS> Write-NtVirtualMemory -Address $addr -Data @(1,2,3,4)
4

❺ PS> Read-NtVirtualMemory -Address $addr -Size 4 | Out-HexDump
01 02 03 04

❻ PS> Set-NtVirtualMemory -Address $addr -Protection ExecuteRead -Size 4
ReadWrite

❼ PS> Get-NtVirtualMemory -Address $addr
Address          Size   Protect          Type    State   Name
-------          ----   -------          ----    -----   ----
000002624A440000 4096   ExecuteRead      Private Commit

❽ PS> Remove-NtVirtualMemory -Address $addr
PS> Get-NtVirtualMemory -Address $addr
Address          Size   Protect          Type    State   Name
-------          ----   -------          ----    -----   ----
000002624A440000 196608 NoAccess         None    Free
```

*代码清单 2-30：对进程执行各种内存操作*

在这里，我们执行了几项操作。首先，我们使用`Get-NtVirtualMemory`列出当前进程使用的所有内存区域❶。返回的列表会很大，但这里显示的摘录应该能让你大致了解信息的呈现方式。它包括内存区域的地址、大小、保护状态和状态。有三种可能的状态值：

提交  表示虚拟内存区域已分配并可供使用。

保留  表示虚拟内存区域已分配，但目前没有后备内存。使用保留的内存区域会导致崩溃。

空闲  表示虚拟内存区域未使用。使用空闲的内存区域会导致崩溃。

你可能会好奇，如果使用保留和空闲内存区域都会导致崩溃，那么保留和空闲之间有什么区别。保留状态允许你为将来使用预留虚拟内存区域，这样其他任何东西都无法在该内存地址范围内分配内存。你可以稍后通过重新调用`NtAllocateVirtualMemory`将保留状态转换为提交状态。空闲状态表示可供分配的区域。我们将在本节稍后介绍`Type`和`Name`列的含义。

接下来，我们分配一个1000字节的读/写区域，并将地址捕获到一个变量中❷。将地址传递给`Get-NtVirtualMemory`允许我们仅查询该特定虚拟内存区域。你可能会注意到，尽管我们请求了1000字节的区域，但返回的区域大小是4096字节。这是因为内存管理器以页面为单位分配内存，页面大小通常是4096字节。

接下来，我们读取并写入刚分配的内存区域。首先，我们使用`Read-NtVirtualMemory`读取该内存区域的4个字节，发现这些字节全为零❸。然后，我们使用`Write-NtVirtualMemory`将字节1、2、3和4写入该内存区域❹。我们再次读取这些字节以确认写入操作成功❺；两个值应该匹配，如输出所示。

内存分配完成后，我们可以使用 `Set-NtVirtualMemory` 更改保护属性。在此例中，我们通过将保护属性指定为 `ExecuteRead` ❻，使分配的内存可执行。使用 `Get-NtVirtualMemory` 命令查询内存区域的当前状态 ❼，显示保护属性已从 `ReadWrite` 更改为 `ExecuteRead`。同时请注意，尽管我们仅请求更改4字节的保护属性，但整个4,096字节的区域现在都可执行。这同样是由于最小内存分配大小的限制。

最后，我们使用 `Remove-NtVirtualMemory` 释放内存，并验证内存现在处于 `Free` 状态 ❽。通过 `NtAllocateVirtualMemory` 分配的内存被视为私有内存，如 代码清单 2-30 中 `Type` 属性的值所示。

#### 节对象

分配虚拟内存的另一种方式是通过节对象。节对象是一种内核类型，用于实现内存映射文件。我们可以将节对象用于两个相关目的：

- 将文件读取或写入，如同整个文件已读入内存
- 在进程之间共享内存，使一个进程中的修改反映到另一个进程中

我们可以通过 `NtCreateSection` 系统调用或 `New-NtSection` PowerShell 命令创建节对象。我们必须指定映射的大小、内存的保护属性以及可选的文件句柄；作为回报，我们会获得一个节句柄。

然而，创建节并不会自动允许我们访问内存；我们首先需要使用 `NtMapViewOfSection` 或 `Add-NtSection` 将其映射到虚拟内存地址空间中。代码清单 2-31 提供了一个示例，其中我们创建了一个匿名节并将其映射到内存中。




```
❶ PS> $s = New-NtSection -Size 4096 -Protection ReadWrite
❷ PS> $m = Add-NtSection -Section $s -Protection ReadWrite
PS> Get-NtVirtualMemory $m.BaseAddress
Address          Size Protect   Type   State  Name
-------          ---- -------   ----   -----  ----
000001C3DD0E0000 4096 ReadWrite Mapped Commit

❸ PS> Remove-NtSection -Mapping $m
PS> Get-NtVirtualMemory -Address 0x1C3DD0E0000
Address          Size Protect   Type   State  Name
-------          ---- -------   ----   -----  ----
000001C3DD0E0000 4096 NoAccess  None   Free

❹ PS> Add-NtSection -Section $s -Protection ExecuteRead
Exception calling "Map" with "9" argument(s):
  "(0xC000004E) - A view to a section specifies a protection which is
   incompatible with the initial view's protection."
```


*代码清单 2-31：创建节并将其映射到内存*

首先，我们创建一个大小为4,096字节、保护属性为 `ReadWrite` 的节对象 ❶。我们未指定 `File` 参数，这意味着它是匿名的，不依赖于任何文件。如果我们为节对象指定一个 OMNS 路径，它代表的匿名内存就可以与其他进程共享。

然后，我们使用 `Add-NtSection` 将节映射到内存中，指定我们想要的内存保护属性，并查询映射地址以验证操作成功 ❷。请注意，`Type` 设置为 `Mapped`。当我们完成映射后，调用 `Remove-NtSection` 取消映射节，然后验证它现在处于空闲状态 ❸。

最后，我们演示了不能使用与创建节对象时不同的保护属性来映射节 ❹。当我们尝试以不兼容的读取和执行权限映射节时，会看到异常。

允许用于将节对象映射到内存的保护属性取决于两个因素。第一个是创建节对象时指定的保护属性。例如，如果节是以 `ReadOnly` 保护属性创建的，则永远不能将其映射为可写。

第二个依赖因素是对正在映射的节句柄所授予的访问权限。如果要将节映射为可读，则句柄必须具有 `MapRead` 访问权限。要将其映射为可写，则需要同时具有 `MapRead` 和 `MapWrite` 访问权限。（当然，如果原始节对象未指定可写保护属性，仅具有 `MapWrite` 访问权限也不足以将节映射为可写。）

通过向 `Add-NtSection` 指定进程句柄，可以将节映射到另一个进程中。我们不需要为 `Remove-NtSection` 指定进程，因为映射对象知道它映射在哪个进程中。在内存信息输出中，`Type` 列显示为 `Mapped`。




```
PS> Get-NtVirtualMemory -Type Mapped | Where-Object Name -ne ""
Address          Size    Protect  Type   State  Name
-------          ----    -------  ----   -----  ----
000001760DB90000 815104  ReadOnly Mapped Commit locale.nls
000001760DC60000 12288   ReadOnly Mapped Commit powershell.exe.mui
000001760DEE0000 20480   ReadOnly Mapped Commit winnlsres.dll
000001760F720000 3371008 ReadOnly Mapped Commit SortDefault.nls
--snip--
```


*代码清单 2-32：列出具有名称的映射文件*

除了 `Anonymous` 和 `Mapped` 类型外，还有第三种节类型，即 `Image` 类型。当提供指向 Windows 可执行文件的文件句柄时，内核会自动解析其格式，并生成多个子节，代表可执行文件的各种组件。要从文件创建映射映像，我们只需要文件句柄上的 `Execute` 访问权限；文件本身不需要对我们可读。

Windows广泛使用映像节来简化可执行文件到内存的映射。我们可以通过在创建Section对象时传递Image标志，或使用New-NtSectionImage命令来指定映像节，如代码清单 2-33所示。

```
PS> $sect = New-NtSectionImage -Win32Path "C:\Windows\notepad.exe"
❶ PS> $map = Add-NtSection -Section $sect -Protection ReadOnly
PS> Get-NtVirtualMemory -Address $map.BaseAddress
Address          Size   Protect     Type  State  Name
-------          ----   -------     ----  -----  ----
❷ 00007FF667150000 4096   ReadOnly    Image Commit notepad.exe

❸ PS> Get-NtVirtualMemory -Type Image -Name "notepad.exe"
Address          Size   Protect     Type  State  Name
-------          ----   -------     ----  -----  ----
00007FF667150000 4096   ReadOnly    Image Commit notepad.exe
00007FF667151000 135168 ExecuteRead Image Commit notepad.exe
00007FF667172000 36864  ReadOnly    Image Commit notepad.exe
00007FF66717B000 12288  WriteCopy   Image Commit notepad.exe
00007FF66717E000 4096   ReadOnly    Image Commit notepad.exe
00007FF66717F000 4096   WriteCopy   Image Commit notepad.exe
00007FF667180000 8192   ReadOnly    Image Commit notepad.exe

❹ PS> Out-HexDump -Buffer $map -ShowAscii -Length 128
4D 5A 90 00 03 00 00 00 04 00 00 00 FF FF 00 00  - MZ..............
B8 00 00 00 00 00 00 00 40 00 00 00 00 00 00 00  - ........@.......
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00  - ................
00 00 00 00 00 00 00 00 00 00 00 00 F8 00 00 00  - ................
0E 1F BA 0E 00 B4 09 CD 21 B8 01 4C CD 21 54 68  - ........!..L.!Th
69 73 20 70 72 6F 67 72 61 6D 20 63 61 6E 6E 6F  - is program canno
74 20 62 65 20 72 75 6E 20 69 6E 20 44 4F 53 20  - t be run in DOS
6D 6F 64 65 2E 0D 0D 0A 24 00 00 00 00 00 00 00  - mode....$.......
```

*代码清单 2-33：映射notepad.exe并查看加载的映像*

如您所见，在映射映像节时，我们无需指定ExecuteRead或ExecuteReadWrite保护。任何保护，包括ReadOnly，都可以使用❶。当我们获取基于映射的地址的内存信息时，发现那里没有可执行内存，且分配大小仅为4,096字节❷，这对于*notepad.exe*来说似乎太小了。这是因为该节由多个较小的映射区域组成。如果我们过滤出映射名称的内存信息❸，就能看到可执行内存。使用Out-HexDump命令，我们可以打印映射文件缓冲区的内容❹。

### 代码完整性

一项重要的安全任务是确保计算机上运行的代码与制造商预期运行的代码一致。如果恶意用户修改了操作系统文件，您可能会遇到安全问题，如私人数据泄露。

微软认为Windows上运行代码的完整性至关重要，以至于有整个子系统专门处理此问题。这个*代码完整性*子系统通过检查代码的完整性，验证并限制哪些文件可以在内核中执行，以及可选地在用户模式下执行。当内存管理器加载映像文件时，如果需要检查可执行文件是否正确签名，它可以与代码完整性子系统协商。

Windows 使用数字签名验证软件发布者身份，并检查文件在签名后是否被修改。Authenticode 是常见的代码签名机制，签名可以嵌入文件，也可以由目录文件提供。需要注意，并不是所有用户模式可执行文件在默认 Windows 配置下都必须签名；是否强制检查用户模式代码，取决于系统启用的安全策略。

还要区分**签名有效**与**允许执行**：有效签名说明签名验证通过、发布者证书链受到信任且文件内容与签名匹配，但这本身不等于文件安全，也不保证系统一定允许它运行。代码完整性（Code Integrity，CI）会结合适用的系统策略作出信任判断。对于内核模式驱动程序，Windows 有更严格的签名与加载策略；具体要求会随 Windows 版本、启动配置和启用的安全策略而变化。

我们可以使用Get-AuthenticodeSignature命令查询可执行文件的签名状态，如代码清单 2-34所示。



```
PS> Get-AuthenticodeSignature "$env:WinDir\system32\notepad.exe" | Format-List
SignerCertificate : [Subject]
    CN=Microsoft Windows, O=Microsoft Corporation, L=Redmond, S=Washington, C=US
--snip--
Status            : Valid
StatusMessage     : Signature verified.
Path              : C:\WINDOWS\system32\notepad.exe
SignatureType     : Catalog
IsOSBinary        : True
```


*代码清单 2-34：检查系统可执行文件的 Authenticode 签名状态*

这里查询的是用户模式程序 *notepad.exe*，而不是内核驱动程序。输出首先显示签名者的 X.509 证书信息；示例中的主题名称表明签名者为 Microsoft。`Status` 为 `Valid`，表示该文件的 Authenticode 签名验证通过；`SignatureType` 为 `Catalog`，表示签名信息来自目录文件，而不是直接嵌入该可执行文件。`IsOSBinary` 是该工具给出的操作系统二进制文件标记，不应把它与签名有效性混为一谈。

代码完整性机制在内核模式代码加载方面尤其重要。对于内核驱动程序，Windows 会根据适用的内核模式代码签名策略验证驱动程序签名和信任链；在当前受支持的 Windows 版本中，公开发布的驱动程序通常需要通过 Microsoft 的硬件开发者中心签名流程。测试签名、开发配置、旧版本兼容策略以及特定启动选项可能改变实际执行的规则，因此不能简单概括为“所有驱动程序都必须由某一张 Microsoft 证书直接签名”。

签名验证也不是恶意代码检测。一个文件即使具有有效签名，仍可能包含漏洞或恶意功能；反过来，一个未签名的用户模式程序也不一定会被默认策略阻止。签名提供的是来源与完整性证据，是否允许运行还要看系统应用的代码完整性策略。

扩展阅读：[Authenticode](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/authenticode)、[Kernel-mode code signing and integrity](https://learn.microsoft.com/en-us/windows/security/operating-system-security/driver-security/kernel-mode-code-signing-and-integrity)、[Introduction to Release-Signing](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/introduction-to-release-signing)。



### 高级本地过程调用(Advanced Local Procedure Call, ALPC)

*ALPC*子系统实现本地跨进程通信。要使用ALPC，您必须首先使用NtCreateAlpcPort系统调用创建服务器ALPC端口，并在OMNS中为其指定名称。然后，客户端可以通过调用NtConnectAlpcPort系统调用使用此名称连接到服务器端口。

在基本层面上，ALPC端口允许在服务器和客户端之间安全传输离散消息。ALPC为Windows中实现的本地RPCAPI提供底层传输。

### 配置管理器

**配置管理器（Configuration Manager）**，通常更为人熟知的名称是**注册表（Registry）**，是 Windows 操作系统中负责管理系统配置信息的重要组件。

它存储着各种各样的配置数据，其重要程度跨度很大。例如：

- 系统关键配置：**I/O 管理器（I/O Manager）可用的设备驱动程序列表**；
- 普通应用配置：例如**文本编辑器窗口上一次关闭时在屏幕上的位置**。

你可以将注册表视为一个文件系统，其中*键*类似于文件夹，*值*类似于文件。你可以通过对象管理器命名空间（OMNS）访问它，但必须使用注册表特定的系统调用。注册表的根是OMNS路径*REGISTRY*。你可以使用*NtObject*驱动器在PowerShell中列出注册表，如代码清单 2-35所示。




```
PS> ls NtObject:\REGISTRY
Name    TypeName
----    --------
A       Key
MACHINE Key
USER    Key
WC      Key
```


*代码清单 2-35：枚举注册表根键*

你可以将代码清单 2-35中的NtObject:\REGISTRY替换为NtKey:\，以简化注册表的访问。

内核在初始化时预先创建了此处显示的四个键。每个键都是一个特殊的*挂载点*，你可以在其上附加注册表配置单元。*配置单元*是单个根键下的Key对象层次结构。管理员可以从文件加载新的配置单元，并将它们附加到这些预先存在的键上。

你可以直接与注册表交互，使用Get-NtKey和New-NtKey命令分别打开和创建Key对象。你也可以使用Get-NtKeyValue和Set-NtKeyValue来获取和设置键值。要删除键或值，请使用Remove-NtKey或Remove-NtKeyValue。代码清单 2-36展示了这些命令的一些实际应用。




```
PS> $key = Get-NtKey \Registry\Machine\SOFTWARE\Microsoft\.NETFramework
PS> Get-NtKeyValue -Key $key
Name                     Type   DataObject
----                     ----   ----------
Enable64Bit              Dword  1
InstallRoot              String C:\Windows\Microsoft.NET\Framework64\
UseRyuJIT                Dword  1
DbgManagedDebugger       String "C:\Windows\system32\vsjitdebugger.exe"...
DbgJITDebugLaunchSetting Dword  16
```


*代码清单 2-36：打开注册表键并查询其值*

我们使用Get-NtKey命令打开一个Key对象。然后，我们可以使用Get-NtKeyValue命令查询存储在Key对象中的值。输出中的每个条目显示值的名称、存储的数据类型以及数据的字符串表示形式。

### 实际示例

使用PowerShell，你可以轻松修改本书中的示例脚本，以实现各种不同的功能。为了鼓励动手实验，每一章末尾都会提供一组实际示例，重新利用你所学到的各种命令。

在这些示例中，我还会重点指出我使用这些工具发现安全漏洞的时刻。这将为你作为安全研究人员在微软或第三方应用程序中寻找什么提供明确的指引；同样，对于开发人员，它也将帮助你避免一些常见的陷阱。

#### 按名称查找打开的句柄

`Get-NtHandle` 命令返回的对象具有额外的属性，允许你查询对象的名称和安全描述符。这些属性默认不显示，因为查询它们开销较大；这需要打开包含句柄的进程以获取 `DupHandle` 访问权限，将句柄复制回调用PowerShell实例，最后再查询属性。

如果你不关心性能，可以使用 代码清单 2-37 中的代码来查找所有匹配特定文件名的打开文件。




```
PS> $hs = Get-NtHandle -ObjectType File | Where-Object Name -Match Windows
PS> $hs | Select-Object ProcessId, Handle, Name
ProcessId Handle Name
--------- ------ ----
     3140     64 \Device\HarddiskVolume3\Windows\System32
     3140   1628 \Device\HarddiskVolume3\Windows\System32\en-US\KernelBase.dll.mui
     3428     72 \Device\HarddiskVolume3\Windows\System3
     3428    304 \Device\HarddiskVolume3\Windows\System32\en-US\svchost.exe.mui
     3428    840 \Device\HarddiskVolume3\Windows\System32\en-US\crypt32.dll.mui
     3428   1604 \Device\HarddiskVolume3\Windows\System32\en-US\winnlsres.dll.mui
--snip--
```


*代码清单 2-37：查找匹配特定名称的文件对象句柄*

此脚本查询所有文件对象句柄，并筛选出 `Name` 属性（表示文件路径）中包含字符串 `Windows` 的句柄。一旦查询了 `Name` 属性，它就会被缓存，因此你可以通过自定义选择将其显示到控制台。

请注意，由于该脚本会从进程中复制句柄，因此它只能显示调用者能够打开的进程中的句柄。为了获得最佳结果，请以管理员用户身份运行，这样可以打开尽可能多的进程。

#### 查找共享对象

当你使用 `Get-NtHandle` 命令查询句柄列表时，你还会获得内核内存中对象的地址。当你打开同一个内核对象时，你会得到不同的句柄，但它们仍然指向相同的内核对象地址。

你可以使用对象地址来查找共享句柄的进程。这在安全方面可能很有意义，特别是当对象在两个具有不同权限的进程之间共享时。低权限进程可能能够修改对象的属性，以绕过高权限进程中的安全检查，从而获得额外的权限。

事实上，我使用这种技术发现了Windows中的安全问题 CVE-2019-0943。问题的根源是一个特权进程——Windows字体缓存——与低权限进程共享了节（Section）句柄。低权限进程可以将共享节映射为可写，并修改特权进程认为不可修改的内容。这实际上允许低权限进程修改特权进程中的任意内存，从而导致特权代码执行。

代码清单 2-38 给出了一个查找两个进程之间共享的可写节对象的示例。




```
PS> $ss = Get-NtHandle -ObjectType Section -GroupByAddress |
Where-Object ShareCount -eq 2
PS> $mask = Get-NtAccessMask -SectionAccess MapWrite
PS> $ss = $ss | Where-Object {Test-NtAccessMask $_.AccessIntersection $mask}
PS> foreach($s in $ss) {
    $count = ($s.ProcessIds | Where-Object {
        Test-NtProcess -ProcessId $_ -Access DupHandle
    }).Count
    if ($count -eq 1) {
        $s.Handles | Select ProcessId, ProcessName, Handle
    }
}
ProcessId ProcessName Handle
--------- ----------- ------
     9100 Chrome.exe    4400
     4072 audiodg.exe   2560
```


*代码清单 2-38：查找共享的节句柄*

我们首先获取句柄，并指定 `GroupByAddress` 参数。这将返回基于内核对象地址分组的列表，而不是句柄列表。你也可以使用内置的 `Group-Object` 命令对句柄进行分组；但是，`GroupByAddress` 返回的组具有额外的属性，包括 `ShareCount`，它表示对象与多少个唯一进程共享。在这里，我们筛选出仅在两个进程之间共享的句柄。

接下来，我们要查找可以映射为可写的节对象。我们首先检查所有句柄是否具有 `MapWrite` 访问权限。如前所述，节对象的保护也必须可写，我们才能将其映射为可写。奇怪的是，我们无法查询原始保护设置，但我们可以尝试以可写方式映射节，并查看是否成功。

代码清单 2-38 中显示的结果是 Chrome 与音频设备图形进程之间共享的一个节区。该共享节区用于从浏览器播放音频，这可能不是安全问题。然而，如果你在自己的系统上运行该脚本，可能会发现一些共享节区确实存在安全问题。

请注意，一旦节区对象被映射到内存中，句柄就不再需要了。因此，你可能会遗漏一些在原始句柄关闭时已被映射的共享节区。同时，你很可能会遇到误报，例如某些节区对象被有意设置为所有人可写。这里的目标是找出 Windows 上潜在的受攻击面。然后，你必须检查这些句柄，以确定共享它们是否引入了安全问题。

#### 修改已映射的节区

如果你发现了一个有趣的节区对象需要修改，可以使用 `Add-NtSection` 将其映射到内存中。但如何修改映射的内存呢？从命令行来看，最简单的方法是使用 `Write-NtVirtualMemory` 命令，它支持传入一个已映射的节区和一个要写入的字节数组。代码清单 2-39 演示了这一技术，假设你有一个感兴趣的句柄存储在 `$handle` 变量中。




```
PS> $sect = $handle.GetObject()
PS> $map = Add-NtSection -Section $sect -Protection ReadWrite
PS> $random = Get-RandomByte -Size $map.Length
PS> Write-NtVirtualMemory -Mapping $map -Data $random
4096

PS> Out-HexDump -Buffer $map -Length 16 -ShowAddress -ShowHeader
                  00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F
-----------------------------------------------------------------
000001811C860000: DF 24 04 E1 AB 2A E1 76 EB 19 00 8D 79 28 9C BA
```


*代码清单 2-39：映射并修改节区对象*

我们首先对句柄调用 `GetObject` 方法，将其复制到当前进程中并返回一个节区对象。要使此操作成功，运行此命令的进程必须能够访问持有该句柄的进程。然后，我们将该句柄以 `ReadWrite` 方式映射到当前进程的内存中。

现在，我们可以创建一个大小不超过映射节区大小的随机字节数组，并使用 `Write-NtVirtualMemory` 将其写入内存区域。这是对共享内存进行快速而粗糙的模糊测试。我们的希望是，通过修改内存，特权进程会错误处理该内存区域的内容。如果特权进程崩溃，我们应该进行调查，以确定是否可以通过更有针对性的共享内存修改来控制崩溃。

我们可以使用 `Out-HexDump` 显示内存。与内置的 `Format-Hex` 相比，该命令的一个有用特性是，它会基于映射文件打印内存中的地址，而 `Format-Hex` 只是打印从 0 开始的偏移量。

你还可以使用 `Show-NtSection` 命令创建 GUI 十六进制编辑器，指定要编辑的节区对象。由于节区可以映射到任何进程中，在 GUI 十六进制编辑器中写入内容也会修改该节区的所有其他映射。以下是显示十六进制编辑器的命令：


```
PS> Show-NtSection -Section $sect
```


图 2-6 显示了运行上述命令后生成的编辑器示例。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure2-6.webp)

图 2-6：节区编辑器 GUI

图 2-6 中显示的 GUI 将节区映射到内存中，然后以十六进制编辑器形式显示。如果节区是可写的，你可以通过编辑器修改内存内容。

#### 查找可写且可执行的内存

在 Windows 中，进程要执行指令，内存必须标记为可执行。然而，也可以将内存同时映射为可写和可执行。攻击者有时会利用这种组合，将 shell 代码注入进程，并使用宿主进程的身份运行恶意代码。

代码清单 2-40 展示了如何检查进程中既可写又可执行的内存。找到此类内存可能表明存在恶意活动，尽管在大多数情况下，这类内存是良性的。例如，.NET 运行时会创建可写且可执行的内存，以执行 .NET 字节码的即时（JIT）编译，将其转换为本机指令。




```
PS> $proc = Get-NtProcess -ProcessId $pid -Access QueryLimitedInformation
PS> Get-NtVirtualMemory -Process $proc | Where-Object {
    $_.Protect -band "ExecuteReadWrite"
}
Address          Size  Protect          Type    State  Name
-------          ----  -------          ----    -----  ----
0000018176450000 4096  ExecuteReadWrite Private Commit
0000018176490000 8192  ExecuteReadWrite Private Commit
0000018176F60000 61440 ExecuteReadWrite Private Commit
--snip--

PS> $proc.Close()
```


*代码清单 2-40：查找进程中可执行且可写的内存*

我们首先以 `QueryLimitedInformation` 访问权限打开一个进程，这是我们枚举虚拟内存区域所需的全部权限。这里，我们打开的是当前的 PowerShell 进程；由于 PowerShell 是基于 .NET 的，我们知道它会有一些可写且可执行的内存区域，但你打开的进程可以是任何你想检查的进程。

然后，我们使用 `Get-NtVirtualMemory` 枚举所有内存区域，并筛选出 `ExecuteReadWrite` 保护类型。由于保护标志可能附加其他位，如 `Guard`（这会创建防护页，导致无法直接进行相等性检查），因此我们需要使用按位与（AND）操作来进行筛选。

### 总结

本章带领您浏览了Windows内核及其内部机制。内核由许多独立的子系统组成，如SRM、对象管理器、配置管理器（或注册表）、I/O管理器以及进程和线程管理器。

您了解了对象管理器如何管理内核资源和类型，如何通过系统调用访问内核资源，以及句柄如何以特定的访问权限进行分配。您还通过*NtObject*驱动器提供程序以及单独的命令访问了对象管理器资源。

随后，我讨论了进程和线程创建的基础知识，并演示了如何使用如`Get-NtProcess`等命令查询系统上的进程信息。我解释了如何检查进程的虚拟内存，以及一些单独的内存类型。

用户并不直接与内核交互；相反，用户模式应用程序驱动了用户体验。在下一章中，我们将更详细地讨论用户模式组件。

## 3. 用户模式应用程序

上一章介绍了 Windows 内核中的安全相关机制。用户通常通过用户模式应用程序使用操作系统，这些程序再通过 Win32 API 等接口请求系统服务。本章从安全视角观察用户模式与内核之间的边界，以及应用程序如何受到系统安全机制的约束。

本章会介绍 Win32 API 与系统调用之间的关系，并结合 DLL 加载、文件路径、注册表、进程启动和系统服务等主题，说明哪些配置和接口可能影响程序加载、权限边界及安全上下文。窗口站、桌面和控制台会话只讨论与隔离、UIPI 和 Shatter 攻击有关的内容，不展开一般 GUI 编程。

### Win32 与用户模式 Windows API

Windows 上的大多数应用程序不会直接调用内核系统调用接口，这源于 Windows NT 最初采用的子系统架构。Microsoft 在早期开发过程中曾计划使 Windows NT 支持多套应用程序接口。在不同发展阶段，系统提供过 POSIX、OS/2 和 Win32 子系统。

Microsoft 与 IBM 的合作结束后，Win32 逐渐成为 Windows 的主要应用程序接口。早期 OS/2 和 POSIX 兼容子系统也陆续退出系统。Windows 10 时代，Win32 成为传统环境子系统架构中保留的主要子系统。后来引入的 Windows Subsystem for Linux（WSL）采用了不同于旧式环境子系统的实现机制。

为了支持不同的应用程序接口，Windows 内核提供了一套通用系统调用。各子系统的库和服务负责将相应的 API 请求转换为底层操作。图 3-1 展示了 Win32 API 库的基本结构。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure3-1.webp)

图 3-1：Win32 API 模块

Win32 基础 API 的核心实现位于 *KERNEL32* 和 *KERNELBASE* 等库中。这些库会调用 *NTDLL* 提供的接口。NTDLL 包含系统调用入口以及执行常见底层操作所需的运行时库函数。

应用程序通常不直接包含 Windows 系统 API 的实现，而是通过动态链接使用系统库。NTDLL 中的 DLL 加载器负责加载依赖库。构建程序时，链接器根据依赖关系生成可执行文件的导入表；加载器读取导入表，加载所需库并解析导入的函数。应用程序也可以导出函数，供其他模块调用。

#### 加载新库

可以在运行时手动访问导出的函数，而无需导入表条目。您可以使用 Win32 API `LoadLibrary` 加载新库，该 API 通过 PowerShell 的 `Import-Win32Module` 命令暴露。要查找 DLL 导出的函数的内存地址，请使用 Win32 API `GetProcAddress`，该 API 通过 PowerShell 的 `Get-Win32ModuleExport` 命令暴露（代码清单 3-1）。

```
❶ PS> $lib = Import-Win32Module -Path "kernel32.dll"
❷ PS> $lib
Name         ImageBase        EntryPoint
----         ---------        ----------
KERNEL32.DLL 00007FFA088A0000 00007FFA088B7C70

❸ PS> Get-Win32ModuleExport -Module $lib
Ordinal Name                    Address
------- ----                    -------
1       AcquireSRWLockExclusive NTDLL.RtlAcquireSRWLockExclusive
2       AcquireSRWLockShared    NTDLL.RtlAcquireSRWLockShared
3       ActivateActCtx          0x7FFA088BE640
4       ActivateActCtxWorker    0x7FFA088BA950
--snip--

❹ PS> "{0:X}" -f (Get-Win32ModuleExport -Module $lib 
-ProcAddress "AllocConsole")
7FFA088C27C0
```

*代码清单 3-1：* KERNEL32 *库的导出*

在这里，我们使用 PowerShell 加载 *KERNEL32* 库并枚举导出的和导入的 API。首先，我们使用 `Import-Win32Module` 将其加载到内存中 ❶。*KERNEL32* 库始终被加载，因此此命令只会返回已加载的地址；但对于其他库，加载将导致 DLL 被映射到内存并初始化。

警告

*`Import-Win32Module` 命令会将 DLL 加载到内存中并可能执行代码。在此示例中，这是可以接受的，因为* KERNEL32 *是受信任的系统库之一。但是，请勿对不受信任的 DLL 使用此命令，尤其是在分析恶意软件时，因为它可能导致恶意代码执行。为安全起见，请始终在恶意软件分析时使用隔离环境。*

接下来，我们转储 DLL 中的所有导出函数 ❸。在此情况下，我们为每个函数看到三条信息：序号（Ordinal）、名称（Name）和地址（Address）。序号是一个小数字，唯一标识 DLL 中导出的函数。可以按序号导入 API，这意味着无需导出名称；每当微软不希望将某个函数作为公共 API 正式支持时，您会看到 DLL 的导出表中缺少某些名称。

名称只是导出函数的名称。它不需要与原始源代码中函数的名称一致，尽管通常是一致的。最后，Address 是函数第一条指令在内存中的地址。你会注意到前两个导出项显示的是字符串而不是地址。这是*导出转发*的情况；它允许 DLL 按名称导出函数，并让加载器自动将其重定向到另一个 DLL。在这种情况下，AcquireSRWLockExclusive 在 *NTDLL* 中实现为 RtlAcquireSRWLockExclusive。我们也可以使用 Get-Win32ModuleExport 通过 GetProcAddress API ❹ 查找单个导出函数。

#### 查看导入的 API

类似地，我们可以使用 Get-Win32ModuleImport 命令查看可执行文件从其他 DLL 导入的 API，如 代码清单 3-2 所示。




```
PS> Get-Win32ModuleImport -Path "kernel32.dll"
DllName                                   FunctionCount DelayLoaded
-------                                   ------------- -----------
api-ms-win-core-rtlsupport-l1-1-0.dll     13            False
ntdll.dll                                 378           False
KERNELBASE.dll                            90            False
api-ms-win-core-processthreads-l1-1-0.dll 39            False
--snip--

PS> Get-Win32ModuleImport -Path "kernel32.dll" -DllName "ntdll.dll" |
Where-Object Name -Match "^Nt"
Name                          Address
----                          -------
NtEnumerateKey                7FFA090BC6F0
NtTerminateProcess            7FFA090BC630
NtMapUserPhysicalPagesScatter 7FFA090BC110
NtMapViewOfSection            7FFA090BC5B0
--snip--
```


*代码清单 3-2：枚举 KERNEL32 库的导入项*

我们首先调用 Get-Win32ModuleImport，指定 *KERNEL32* DLL 作为路径。当指定路径时，该命令会为你调用 Import-Win32Module 并显示所有导入项，包括要加载的 DLL 名称和导入的函数数量。最后一列指示该 DLL 是否被开发者标记为*延迟加载*。这是一种性能优化；它允许 DLL 仅在其某个导出函数被使用时才加载。这种延迟避免了在初始化期间将所有 DLL 加载到内存中，从而减少了进程启动时间，并且如果导入从未被使用，还能降低运行时内存占用。

接下来，我们转储某个 DLL 的导入函数。由于可执行文件可以从多个库导入代码，我们使用 DllName 属性指定所需的库。然后我们筛选出所有以 Nt 前缀开头的导入函数；这样我们就能确切地看到 *KERNEL32* 从 *NTDLL* 导入了哪些系统调用。

API 集

你可能会注意到 代码清单 3-2 中导入 DLL 名称列表里有些奇怪的地方。如果你在文件系统中搜索 api-ms-win-core-rtlsupport-l1-1-0.dll 文件，你找不到它。这是因为该 DLL 名称指的是一个 API 集。API 集在 Windows 7 中引入，用于模块化系统库，它们将集合名称抽象为导出该 API 的 DLL。

API 集允许可执行文件在多个不同版本的 Windows 上运行，例如客户端、服务器或嵌入式版本，并根据可用的库在运行时改变其功能。当 DLL 加载器遇到这些 API 集名称之一时，它会查阅一个加载到每个进程中的表，该表来源于 apisetschema.dll 文件，将名称映射到真实的 DLL。你可以使用 Get-NtApiSet 命令并指定 API 集的名称来查询 API 集的详细信息：


```
PS> Get-NtApiSet api-ms-win-core-rtlsupport-l1-1-0.dll
Name                               HostModule   Flags
----                               ------------ -----
api-ms-win-core-rtlsupport-l1-1-1  ntdll.dll    Sealed
```


我们可以看到在这种情况下，API 集解析为 NTDLL 库。你也可以为 Get-Win32ModuleImport 命令指定 ResolveApiSet 参数，以根据真实的 DLL 对导入项进行分组：


```
PS> Get-Win32ModuleImport -Path "kernel32.dll"  -ResolveApiSet
DllName                           FunctionCount   DelayLoaded
--------                          --------------- -------------
ntdll.dll                         392             False
KERNELBASE.dll                    867             False
ext-ms-win-oobe-query-l1-1-0.dll  1               True
RPCRT4.dll                        10              True
```


如果你将 代码清单 3-2 中的输出与此处相同命令的输出进行比较，你会注意到解析后的导入列表要短得多，并且核心库获得了额外的函数导入。还要注意未解析的 API 集名称，例如 api-ms-win-core-rtlsupport-l1-1-0，它被标记为“未解析”。这是因为该 API 集没有对应的 DLL 文件，而是由 NTDLL 直接实现。

#### 搜索 DLL

假设你将字符串 ABC.DLL 传递给 LoadLibrary API。该 API 如何知道在哪里找到该 DLL？如果文件没有指定为绝对路径，API 会实现路径搜索算法。该算法最初在 Windows NT 3.1 中实现，按以下顺序搜索文件：

  1.  当前进程可执行文件所在的目录

  2.  当前工作目录

  3.  Windows *System32* 目录

  4.  *Windows* 目录

  5.  PATH 环境变量中每个以分号分隔的位置

这种加载顺序的问题在于，它可能导致特权进程从不安全的位置加载DLL。例如，如果特权进程使用`SetCurrentDirectory` API将其当前工作目录更改为低权限用户可写的位置，那么DLL将从该位置加载，而不是从*System32*目录加载。这种攻击被称为*DLL劫持*，是Windows上一个长期存在的问题。

Vista将默认加载顺序更改为以下顺序，这更安全：

  1.  当前进程可执行文件所在的目录

  2.  Windows *System32*目录

  3.  *Windows*目录

  4.  当前工作目录

  5.  PATH环境变量中每个以分号分隔的位置

现在，我们不再在*System32*或*Windows*目录之前从当前工作目录加载。然而，如果攻击者能够写入可执行文件的目录，DLL劫持仍可能发生。因此，如果可执行文件以特权进程运行，只有管理员应能修改其目录，以防止DLL劫持的发生。

.DLL文件扩展名

另一个加载怪癖涉及DLL文件名中文件扩展名的处理。如果未指定扩展名，DLL加载器将自动添加.DLL扩展名。如果指定了任何扩展名，文件名将按原样处理。最后，如果扩展名仅由一个句点组成（例如，LIB.），加载器将移除句点并尝试加载不带扩展名的文件（此处为LIB）。

这种文件扩展名行为可能导致应用程序尝试加载的DLL与实际加载的DLL之间出现不匹配。例如，应用程序可能检查文件LIB是否有效（即，正确加密签名）；然而，DLL加载器随后会加载未检查的LIB.DLL。如果您能诱骗特权应用程序将错误的DLL加载到内存中，这可能导致安全漏洞，因为入口点将在特权上下文中执行。

虽然DLL加载器通常会转向磁盘检索库，但某些库使用频率极高，因此预先初始化它们是有意义的。这可以提高性能并防止DLL被劫持。两个明显的例子是*KERNEL32*和*NTDLL*。

在Windows上任何用户应用程序启动之前，系统会配置一个*KnownDlls* OMNS目录，其中包含预加载映像节的列表。*KnownDlls*节对象的名称只是库的文件名。DLL加载器可以在访问磁盘之前先检查*KnownDlls*。这提高了性能，因为加载器无需访问磁盘。

```
PS> ls NtObject:\KnownDlls
Name                TypeName
----                --------
kernel32.dll        Section
kernel.appcore.dll  Section
windows.storage.dll Section
ucrtbase.dll        Section
MSCTF.dll           Section
--snip--
```


*代码清单 3-3：列出*KnownDlls*对象目录的内容*

本节涵盖了Win32子系统的基础知识，以及它如何使用库来实现用户模式应用程序与操作系统交互的API。我们稍后将回到Win32 API，但首先必须讨论Windows用户界面，它与Win32子系统的功能密不可分。

### Win32 图形用户界面

Windows 图形用户界面（GUI）由窗口及其中的按钮、文本输入框等控件构成。自 Windows 1.0 起，GUI 一直是该操作系统的核心功能之一，其实现也随着系统发展变得更加复杂。现代 Windows 将 GUI 的实现划分为用户模式和内核模式两部分，如图 3-2 所示。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure3-2.webp)

图3-2：Win32 GUI模块

图 3-2 左侧的结构与图 3-1 所示的常规 Win32 API 模块类似，但这里负责提供 GUI 系统调用存根的是 *WIN32U*，而不是 *NTDLL*。调用 WIN32U 的主要用户模式库包括 *USER32* 和 *GDI32*：USER32 提供窗口、输入和界面管理功能；GDI32 提供字体、图形等绘制功能。

与图 3-1 不同，GUI 相关的系统调用并不直接由 NTOS 内核执行体实现，而是由 *WIN32K* 系列内核模式驱动程序实现。这些组件与对象管理器、内核和显示相关组件协作，处理图形界面及用户输入。WIN32K 使用的系统调用表与常规 NT 系统调用表相分离。

> 注意
>
> 在 Windows 10 之前，后来由 *WIN32U* 提供的 GUI 系统调用存根直接位于相应的用户模式 DLL 中，因此应用程序若要绕过这些库的公开 API 直接调用 WIN32K 的系统调用，通常需要自行处理底层调用接口。

GUI API 还会与客户端服务器运行时子系统（Client/Server Runtime Subsystem，CSRSS）交互。CSRSS 是一个具有较高权限的系统进程，为客户端提供部分需要由系统进程处理的功能，包括驱动器映射、进程管理和错误处理等。

#### GUI 内核资源

从本章讨论的角度来看，GUI 涉及几类彼此关联的系统对象和资源：

- **窗口站（Window Station）**：与进程关联的可保护对象，包含剪贴板、全局原子表以及一个或多个桌面。交互式窗口站 `WinSta0` 与用户的显示和输入设备相关联。
- **桌面（Desktop）**：窗口站中的可保护对象，包含窗口、菜单、钩子等用户界面对象，并提供一个逻辑显示表面。
- **窗口（Window）**：由 Win32 窗口系统管理的界面对象，用于接收输入、显示内容并与用户交互。窗口由 HWND 标识，不应与对象管理器句柄混为一谈。
- **图形资源（Graphics Resources）**：位图、字体、画刷等用于绘制界面的资源，由图形子系统管理。

窗口站和桌面具有安全描述符及相应的访问权限，因此它们不仅用于组织 GUI 对象，也构成了交互环境的安全边界。窗口、菜单和图形资源则由 Win32 用户界面及图形子系统管理。窗口站与桌面可以通过相应的系统对象接口访问，如代码清单 3-4 所示。

```
PS> Get-NtType WindowStation,Desktop
Name
----
WindowStation
Desktop
```

*代码清单 3-4：窗口站和桌面对象类型*

进程与窗口站建立关联；可以通过 Win32 API `GetProcessWindowStation` 查询当前进程的窗口站，并通过 `SetProcessWindowStation` 在满足条件时更改关联。线程则关联一个桌面，可以通过 `GetThreadDesktop` 查询，并通过 `SetThreadDesktop` 设置。通常，线程在创建窗口或安装钩子之前就应确定桌面；已经连接到桌面并创建 GUI 对象的线程，不能随意切换到另一个桌面。代码清单 3-5 展示了原书工具如何查询窗口站和桌面的名称。

![Session、Window Station 与 Desktop 的关系](./image/diagrams/session-window-station-desktop.svg)

*补充示意图：示意一个交互式会话内的窗口站与桌面；进程关联窗口站，线程关联相应桌面。*

```
❶ PS> Get-NtWindowStationName
WinSta0
Service-0x0-b17580b$

❷ PS> Get-NtWindowStationName -Current
WinSta0

❸ PS> Get-NtDesktopName
Default
WinLogon

❹ PS> Get-NtDesktopName -Current
Default
```

*代码清单 3-5：显示所有当前窗口站和桌面*

首先查询当前可枚举的窗口站名称❶。本例返回两个窗口站：默认的 `WinSta0` 和另一个名为 `Service-0x0-b17580b$` 的窗口站。独立的窗口站可以隔离不同进程所使用的 GUI 资源。在同一个交互式会话中，`WinSta0` 是具有特殊地位的交互式窗口站，与用户的显示和输入设备相关联。

接下来使用 `Current` 参数查询当前进程所关联的窗口站❷，结果为 `WinSta0`。

随后枚举该窗口站中的桌面❸。本例可见 `Default` 和 `Winlogon` 两个桌面。`Default` 通常承载用户日常使用的窗口；`Winlogon` 用于安全登录界面，并在用户按下 Ctrl+Alt+Delete 或显示安全桌面 UAC 提示等场景中使用。桌面对象隶属于窗口站，打开桌面时必须先定位其所属窗口站，并满足桌面对象安全描述符所要求的访问权限。

最后查询当前线程所关联的桌面❹。本例为 `Default`，这是普通交互式应用程序通常使用的桌面。一个窗口站可以包含多个桌面，但同一交互式窗口站在同一时刻只有一个输入桌面处于活动状态；活动桌面负责显示界面并接收用户输入。应用程序可以在权限允许的情况下打开其他桌面，但能否切换到该桌面还取决于相应权限及系统状态。代码清单 3-6 使用 `Get-NtDesktop` 和 `Get-NtWindow` 枚举桌面中的窗口。




```
PS> $desktop = Get-NtDesktop -Current
PS> Get-NtWindow -Desktop $desktop
Handle ProcessId ThreadId ClassName
------ --------- -------- ---------
66104  11864     12848    GDI+ Hook Window Class
65922  23860     18536    ForegroundStaging
65864  23860     24400    ForegroundStaging
65740  23860     20836    tooltips_class32
--snip--
```


*代码清单 3-6：枚举当前桌面的窗口*

输出显示了各窗口的属性。首先是窗口句柄（HWND），由窗口系统分配，用于标识窗口。HWND 是 Win32 用户界面对象的句柄，不等同于上一章介绍的进程句柄、文件句柄等对象管理器句柄；二者的管理方式、可用 API 和访问检查路径都不同。

窗口通过处理消息（Message）响应系统和用户的操作。例如，在窗口上单击鼠标时，系统会传递包含相应输入信息的消息，窗口根据消息更新自身状态。应用程序也可以通过 `SendMessage` 和 `PostMessage` 向窗口传递消息。

每条窗口消息包含一个数值标识符和两个附加参数。例如 `0x10` 对应 `WM_CLOSE`，表示关闭窗口的请求，其两个附加参数均不使用。其他消息则可能将参数解释为整数、指针或其他值，具体含义由消息类型决定。

消息传递主要有两种方式：发送（Send）与投递（Post）。`SendMessage` 将消息交给目标窗口过程处理，并等待窗口过程返回结果；如果目标线程没有及时处理消息，发送方也可能一直等待。`PostMessage` 则把消息放入创建该窗口的线程消息队列后立即返回，目标线程稍后在消息循环中取出并处理。投递成功只表示消息进入队列，不代表窗口过程已经执行或操作已经完成。

代码清单 3-6 中的 `ProcessId` 和 `ThreadId` 表示创建窗口的进程和线程。窗口与创建它的线程关联，窗口过程通常由该线程执行。窗口消息只能在位于同一桌面的进程之间传递；即使位于同一桌面，跨进程消息仍可能受到 UIPI 等安全机制限制。创建窗口的线程通常运行消息循环：通过 `GetMessage` 或 `PeekMessage` 取得消息，必要时调用 `TranslateMessage` 转换键盘消息，再由 `DispatchMessage` 将消息分派给相应的窗口过程。如果线程长时间不处理消息，窗口就可能被系统标记为无响应。

最后一列 `ClassName` 是窗口类（Window Class）的名称。窗口类定义创建窗口时使用的公共属性及窗口过程等信息。调用 `CreateWindowEx` 时需要指定窗口类，应用程序可以注册自己的窗口类，也可以使用系统提供的按钮等标准控件类。

可以把窗口消息的处理过程概括为：发送方选择目标 HWND 和消息编号；系统根据 HWND 找到目标窗口及其所属线程；消息要么同步进入窗口过程（Send），要么进入线程消息队列等待消息循环处理（Post）。窗口过程根据消息编号解释参数并执行相应操作，最后返回消息结果或继续调用默认窗口过程。这个过程说明了 HWND、线程消息队列和窗口过程之间的关系，也解释了为什么窗口消息并不是简单地向另一个进程写入一段数据。

#### 窗口消息

让我们看一个简单的示例，在代码清单 3-7中，我们发送一条窗口消息来查找桌面上所有窗口的标题文本。


```
❶ PS> $ws = Get-NtWindow
❷ PS> $char_count = 2048
PS> $buf = New-Win32MemoryBuffer -Length ($char_count*2)

❸ PS> foreach($w in $ws) {
    $len = Send-NtWindowMessage -Window $w -Message 0xD -LParam $buf.DangerousGetHandle() -WParam $char_count -Wait
    $txt = $buf.ReadUnicodeString($len.ToInt32())
    if ($txt.Length -eq 0) {
        continue
    }
    "PID: $($w.ProcessId) - $txt"
}
PID: 10064 - System tray overflow window.
PID: 16168 - HardwareMonitorWindow
PID: 10064 - Battery Meter
--snip--
```


*代码清单 3-7：向桌面上的所有窗口发送 `WM_GETTEXT` 消息*

首先，我们使用 `Get-NtWindow` 命令枚举当前桌面上的所有窗口❶。接下来，我们分配一个内存缓冲区来存储 2,048 个字符❷。请记住，我们将使用此缓冲区存储 16 位 Unicode 字符，因此字符数必须乘以 2 才能确定缓冲区的大小（以字节为单位）。

在循环❸中，我们向每个窗口发送 `WM_GETTEXT` 消息（消息编号为 `0x000D`），以查询窗口标题。该消息使用 `LParam` 传递接收文本的缓冲区地址，使用 `WParam` 指定缓冲区可容纳的字符数量。消息参数的含义由具体消息定义，不能把这两个参数一概理解为指针和长度。

这里使用的是系统定义的 `WM_GETTEXT` 消息。对于这类系统消息，Windows 会处理跨进程发送时所需的参数封送；但对于应用程序自定义的 `WM_USER` 及以上消息，系统不会自动理解任意指针所指向的数据结构，不能简单地把发送进程中的地址交给另一个进程使用。另一个需要注意的地方是，`SendMessage` 会等待目标窗口过程返回，因此枚举大量窗口时可能被无响应的窗口拖住；实际工具通常还需要考虑超时、消息过滤和 UIPI 等限制。

窗口系统中还有更多值得探索的内容，但这些细节超出了本书的范围。如果你想了解更多关于Win32应用程序开发的知识，我推荐Charles Petzold的经典著作《Programming Windows》第5版（Microsoft Press，1998）。接下来，我们将探讨多个用户如何通过控制台会话在同一系统上使用各自的用户界面。



扩展阅读：[About Window Stations and Desktops](https://learn.microsoft.com/en-us/windows/win32/winstation/about-window-stations-and-desktops)、[Desktops](https://learn.microsoft.com/en-us/windows/win32/winstation/desktops)、[Thread Connection to a Desktop](https://learn.microsoft.com/en-us/windows/desktop/winstation/thread-connection-to-a-desktop)、[Messages and Message Queues](https://learn.microsoft.com/en-us/windows/win32/winmsg/messages-and-message-queues)、[About Messages and Message Queues](https://learn.microsoft.com/en-us/windows/win32/winmsg/about-messages-and-message-queues)。

会话与服务隔离的扩展阅读：[Service Changes for Windows Vista](https://learn.microsoft.com/en-us/windows/win32/services/service-changes-for-windows-vista)、[Interactive Services](https://learn.microsoft.com/en-us/windows/win32/services/interactive-services)、[ChangeWindowMessageFilterEx](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-changewindowmessagefilterex)。

#### 控制台会话

早期 Windows NT 已支持多个用户同时通过身份验证并分别运行进程，但在引入终端服务之前，交互式图形操作通常依赖同一个物理控制台。Windows NT 4.0 Terminal Server Edition 提供了多用户交互式会话支持，Windows XP 则将相关机制用于远程桌面和快速用户切换。

远程桌面服务（RDS）允许用户通过网络连接到 Windows 图形界面并与系统交互，可用于远程管理和多用户会话托管，具体并发能力取决于系统版本和许可。Windows 的快速用户切换功能也利用了相关会话隔离机制，使用户能够在不注销现有会话的情况下切换账户。

Windows 使用会话（Session）隔离不同的交互式环境。每个会话拥有自己的会话相关资源，并可包含窗口站（Window Station）和桌面（Desktop）等 GUI 对象。会话由整数形式的 Session ID 标识；它用于区分会话，不是用户身份凭据，也不能单独作为授权依据。对象管理器命名空间中的 `\Sessions` 等目录反映了部分会话相关对象的组织方式，但不应把目录结构本身等同于会话的全部内部实现。

这里还需要区分三个容易混淆的标识符：

- **Session ID**：标识 Terminal Services / 交互式会话，用于区分不同的桌面会话环境。
- **Authentication ID（Logon ID）**：一个 LUID，用于标识登录会话（Logon Session），代表一次身份验证所建立的安全上下文。
- **Token ID**：一个 LUID，用于标识某一个具体的访问令牌对象。

它们回答的是不同问题：Session ID 表示进程属于哪个会话环境；Authentication ID 表示令牌属于哪个登录安全上下文；Token ID 则标识令牌对象本身。同一个登录会话可以对应多个访问令牌，因此多个 Token ID 可以具有相同的 Authentication ID；一个交互式 Session 中也可能同时存在多个登录会话，例如交互式登录、服务登录或通过其他凭据建立的登录上下文。

![Logon ID、Token ID 与 Session ID 的区别](./image/diagrams/logon-id-session-id.svg)

*补充示意图：一个 Windows Session 可以包含多个登录会话；同一登录会话也可以对应多个 Token 对象。图中的编号仅用于说明标识符之间的关系。*

访问令牌中的 `TokenSessionId` 与 `TOKEN_STATISTICS.AuthenticationId` 是不同字段。前者表示会话 ID，后者表示登录会话的 Authentication ID。需要查看令牌统计信息时，可以通过 `GetTokenInformation(TokenStatistics)` 获取 `TOKEN_STATISTICS` 结构。

创建交互式会话时，系统会启动该会话所需的系统进程和基础设施，其中包括会话专用的 CSRSS，以及负责交互式登录协调的 Winlogon。Winlogon 会在适当阶段启动 LogonUI 显示凭据界面。具体启动顺序和参与组件会随 Windows 版本及登录场景有所变化；第 12 章将进一步讨论身份验证过程。

访问令牌中包含会话标识符（Session ID），这一字段将在第 4 章介绍。代码清单 3-8 使用 PowerShell 按会话标识符对系统进程进行分组。

扩展阅读：[TOKEN_STATISTICS](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-token_statistics)、[TOKEN_INFORMATION_CLASS](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ne-winnt-token_information_class)。



```
PS> Get-NtProcess -InfoOnly | Group-Object SessionId
Count Name        Group
----- ----        -----
  156 0           {, System, Secure System, Registry...}
    1 1           {csrss.exe}
    1 2           {csrss.exe}
  113 3           {csrss.exe, winlogon.exe, fontdrvhost.exe, dwm.exe...}
```


*代码清单 3-8：使用Get-NtProcess显示每个控制台会话中的进程*

Windows 可以通过物理控制台上的键盘、鼠标和显示设备提供交互，也可以借助远程桌面协议（RDP）让网络客户端连接到相应的远程交互式会话。

快速用户切换功能允许不同用户轮流使用物理控制台，而不必注销此前已登录的用户。切换后，先前用户的进程仍可在后台运行，但当前控制台不再显示其桌面。

Windows 为各会话维护独立的会话相关资源，以实现会话之间的隔离。在现代 Windows 中，会话 0 专门用于服务及其他非交互式系统进程；交互式用户登录通常位于其他会话中。服务即使创建 GUI 窗口，也不会因此获得向用户当前桌面显示界面的能力。需要与用户交互的服务通常应在用户会话中启动独立的界面进程，再通过受访问控制保护的 IPC（例如命名管道）与服务通信，而不是让高权限服务直接创建交互式窗口。

##### Shatter 攻击

在 Windows Vista 之前，交互式用户程序与许多服务都运行在会话 0 中。窗口消息机制允许同一桌面上的进程相互发送消息；当高权限服务创建了可被低权限进程访问的窗口，而服务又不安全地处理来自其他进程的消息时，就可能形成被称为“Shatter 攻击”的攻击面。Shatter 攻击发生在普通用户能够向同一会话中权限更高的应用程序发送窗口消息以提升权限时。例如，`WM_TIMER`消息可以接受一个任意的函数指针，权限更高的应用程序在收到该消息时会调用这个指针。普通用户可以发送带有精心选择的函数指针的消息，从而在特权应用程序的上下文中执行任意代码。

Windows Vista 引入了两项重要缓解措施。第一项是会话 0 隔离，将交互式用户会话与服务所在的会话 0 分离，降低用户进程直接向会话 0 中服务窗口发送消息的机会。第二项是用户界面特权隔离（User Interface Privilege Isolation，UIPI），依据进程的完整性级别限制低完整性进程向较高完整性进程的窗口发送部分消息。UIPI 并不意味着所有跨进程窗口消息都会被无条件拒绝；具体消息是否允许，取决于消息类型、过滤规则和进程安全上下文。应用程序可以通过 `ChangeWindowMessageFilterEx` 为特定窗口调整消息过滤规则，但这会改变窗口的安全边界，不能把它当作通用的兼容性开关。

与控制台会话相关的另一个重要功能是命名对象的分离。在上一章中，我们讨论了`*BaseNamedObjects*`目录，它是命名对象的全局位置，为多个用户提供共享资源的手段。然而，如果多个用户可以同时登录系统，很容易出现名称冲突。Windows通过在每个控制台会话的`*\Sessions\<N>\BaseNamedObjects*`目录下创建BNO目录来解决这个问题，其中`*<N>*`是控制台会话ID。`*\Sessions*`目录还包含一个用于窗口站的目录，位于`*\Sessions\<N>\Windows*`下，这确保了窗口资源也被分离。你可以使用`*NtObjectSession*`驱动器列出当前控制台会话的BNO目录，如代码清单 3-9所示。



```
PS> ls NtObjectSession:\ | Group-Object TypeName
Count Name                Group
----- ----                -----
  246 Semaphore           {SM0:10876:304:WilStaging_02_p0h...}
  263 Mutant              {SM0:18960:120:WilError_02,...}
  164 Section             {fd8HWNDInterface:3092e,...}
  159 Event               {BrushTransitionsCom...}
    4 SymbolicLink        {AppContainerNamedObjects, Local, Session, Global}
    1 ALPC Port           {SIPC_{2819B8FF-EB1C-4652-80F0-7AB4EFA88BE4}}
    2 Job                 {WinlogonAccess, ProcessJobTracker1980}
    1 Directory           {Restricted}
```


*代码清单 3-9：会话的BNO目录内容*

会话0没有按控制台会话划分的BNO；它使用全局BNO目录。

远程桌面服务的起源

RDS功能并非源自微软。相反，一家名为Citrix的公司为Windows开发了这项技术，并将其授权给微软用于NT 4。这项技术最初被称为终端服务，因此有时会看到它使用该名称。至今，仍可以购买Citrix版本的RDS，它使用不同的网络协议——独立计算架构（ICA），而不是微软的RDP。

### 比较Win32 API与系统调用

并非所有系统调用都直接通过Win32暴露，在某些情况下，Win32 API会减少所暴露系统调用的功能。在本节中，我们将探讨系统调用与其Win32 API对应版本之间的一些常见差异。

作为案例研究，我们将考虑`CreateMutexEx` API，即我们在前一章中看到的`NtCreateMutant`系统调用的Win32版本。该API的C原型如代码清单 3-10所示。




```
HANDLE CreateMutexEx(
    SECURITY_ATTRIBUTES* lpMutexAttributes,
    const WCHAR*         lpName,
    DWORD                dwFlags,
    DWORD                dwDesiredAccess
);
```


*代码清单 3-10：CreateMutexEx Win32 API的原型*

将其与`NtCreateMutant`原型进行比较，如代码清单 3-11所示。




```
NTSTATUS NtCreateMutant(
    HANDLE*              MutantHandle,
    ACCESS_MASK          DesiredAccess,
    OBJECT_ATTRIBUTES*   ObjectAttributes,
    BOOLEAN              InitialOwner
);
```


*代码清单 3-11：NtCreateMutant系统调用的原型*

原型之间的第一个区别是，Win32 API返回内核对象的句柄，而系统调用返回NTSTATUS代码（并通过第一个参数以指针方式接收句柄）。

您可能会想：如果不是通过NTSTATUS代码，错误是如何传播回API调用者的？在这方面，Win32 API并不总是一致的。如果API返回句柄，通常返回值为NULL。然而，某些API（如文件API）返回-1。如果不返回句柄，通常返回布尔值，TRUE表示成功，FALSE表示错误。

但如果我们想知道API失败*的原因*呢？为此，API定义了一组错误代码。与NTSTATUS代码不同，这些错误代码没有结构；它们只是数字。当Windows API失败时，您可以通过调用`GetLastError` API来查询此错误代码。

*NTDLL*提供了一个`RtlNtStatusToDosError` API，用于将NTSTATUS代码转换为预定义的Win32错误代码。`CreateMutexEx` API在失败时可以将NTSTATUS代码转换为Win32错误代码，然后使用`SetLastError` API将其写入当前线程的最后错误位置。

我们可以使用PowerShell中的`Get-Win32Error`查找错误代码，如代码清单 3-12所示。




```
PS> Get-Win32Error 5
ErrorCode Name                Message
--------- ----                -------
        5 ERROR_ACCESS_DENIED Access is denied.
```


*代码清单 3-12：查找Win32错误代码5*

系统调用与Win32 API之间的第二个重大区别是，API不接受`OBJECT_ATTRIBUTES`结构。相反，它将属性拆分到两个参数中：`lpName`用于指定对象的名称，`lpMutexAttributes`是指向`SECURITY_ATTRIBUTES`结构的指针。

`lpName`参数是一个以NUL结尾的字符串，由16位Unicode字符组成。尽管对象管理器使用计数的`UNICODE_STRING`，Win32 API使用C风格的终止字符串。这意味着虽然NUL字符是对象名称的有效字符，但无法通过Win32 API指定。

另一个区别是，名称不是对象在OMNS位置的完整路径；相反，它是相对于当前会话的BNO目录的。这意味着如果名称是*ABC*，则最终使用的路径是*\Sessions\<N>\BaseNamedObjects\ABC*，其中*<N>*是控制台会话ID。如果要在全局BNO目录中创建对象，可以在名称前加上*Global*前缀（例如，*Global\ABC*）。这是因为*Global*是指向*\BaseNamedObjects*的符号链接，该链接与每个会话的BNO目录一起自动创建。如果要在PowerShell中使用`Get`和`New`命令模拟此行为，请传递`-Win32Path`选项，如代码清单 3-13所示。




```
PS> $m = New-NtMutant ABC -Win32Path
PS> $m.FullPath
\Sessions\2\BaseNamedObjects\ABC
```


*代码清单 3-13：使用-Win32Path创建新的Mutant*

代码清单 3-14显示了`SECURITY_ATTRIBUTES`结构。




```
struct SECURITY_ATTRIBUTES {
    DWORD  nLength;
    VOID*  lpSecurityDescriptor;
    BOOL   bInheritHandle;
};
```


*代码清单 3-14：SECURITY_ATTRIBUTES结构*

这允许您指定新对象的安全描述符，以及句柄是否可继承。`CreateMutexEx` Win32 API没有暴露`OBJECT_ATTRIBUTES`中的其他选项。

这引出了代码清单 3-10中的最后两个参数：`dwDesiredAccess`直接映射到`DesiredAccess`，而本地的`InitialOwner`参数通过`dwFlags`和`CREATE_MUTEX_INITIAL_OWNER`标志指定。

你可能会遇到的一个意外情况是，当你尝试在 *KERNEL32* DLL 的导出表中查找 CreateMutexEx API 的地址时（代码清单 3-15）。




```
PS> Get-Win32ModuleExport "kernel32.dll" -ProcAddress CreateMutexEx
Exception calling "GetProcAddress" with "2" argument(s):
"(0x8007007F) - The specified procedure could not be found."
```


*代码清单 3-15：从* KERNEL32 *获取 CreateMutexEx*

我们不仅没有获得地址，反而遇到了异常。是不是我们选错了库？让我们尝试通过转储所有导出项并按名称筛选来查找该 API，如 代码清单 3-16 所示。




```
PS> Get-Win32ModuleExport "kernel32.dll" | Where-Object Name -Match CreateMutexEx

Ordinal Name           Address
------- ----           -------
217     CreateMutexExA 0x7FFA088C1EB0
218     CreateMutexExW 0x7FFA088C1EC0
```


*代码清单 3-16：通过列出所有导出项来查找 CreateMutexEx API*

如你所见，CreateMutexEx API 不仅存在，而且出现了两次。每个函数都有一个后缀，要么是 A，要么是 W。这是因为 Windows 95（大多数 API 最初创建于此系统）并不原生支持 Unicode 字符串，因此这些 API 使用当前文本编码中的单字符字符串。随着 Windows NT 的引入，内核完全支持 Unicode，但为了兼容旧版 Windows 95 应用程序，每个函数都提供了两个 API。

带有 A 后缀的 API 接受单字符字符串，即 *ANSI 字符串*。这些 API 会将字符串转换为 Unicode 字符串以传递给内核，并在需要返回字符串时再转换回来。另一方面，为 Windows NT 构建的应用程序可以使用带有 W 后缀的 API，即 *宽字符串*；这些 API 无需进行任何字符串转换。当你构建原生应用程序时，具体使用哪个 API 取决于你的构建配置，而这属于另一本书的讨论范畴。

### Win32 注册表路径

在第2章中，您学习了如何使用OMNS中的路径通过原生系统调用来访问注册表的基本知识。用于访问注册表的Win32 API（如`RegCreateKeyEx`）并不直接暴露这些OMNS路径。相反，您需要相对于预定义的根键来访问注册表键。如果您曾经使用过Windows的`regedit`应用程序，您会对这些键感到熟悉，如图3-3所示。

![img](./image/01.%20PART%20I%20AN%20OVERVIEW%20OF%20THE%20WINDOWS%20OPERATING%20SYSTEM/Figure3-3.webp)

图3-3：`regedit`工具的主视图

图3-3中显示的句柄值及其对应的OMNS路径列于表3-1中。

| 预定义句柄名称       | OMNS路径                                                     |
| :------------------- | :----------------------------------------------------------- |
| HKEY_LOCAL_MACHINE   | \REGISTRY\MACHINE                                            |
| HKEY_USERS           | \REGISTRY\USER                                               |
| HKEY_CURRENT_CONFIG  | \REGISTRY\MACHINE\SYSTEM\CurrentControlSet\Hardware Profiles\Current |
| HKEY_CURRENT_USER    | \REGISTRY\USER\<SDDL SID>                                    |
| HKEY_CLASSES_ROOT    | \REGISTRY\MACHINE\SOFTWARE\Classes 和 \REGISTRY\USER\<SDDL SID>_Classes 的合并视图 |

前三个预定义句柄（HKEY_LOCAL_MACHINE、HKEY_USERS和HKEY_CURRENT_CONFIG）并不特别特殊；它们直接映射到单个OMNS注册表键路径。下一个句柄HKEY_CURRENT_USER则更有趣；它映射到为当前已认证用户加载的配置单元。该配置单元键的名称是用户SID的SDDL字符串。

最后一个键HKEY_CLASSES_ROOT存储诸如文件扩展名映射等信息，它是用户类配置单元和机器配置单元的合并视图。用户配置单元优先于机器配置单元，允许用户更改其文件扩展名而无需管理员权限。

#### 打开键

使用`Get-NtKey`和`New-NtKey`命令时，我们可以通过指定`Win32Path`参数来使用Win32路径（见代码清单 3-17）。




```
PS> Use-NtObject($key = Get-NtKey \REGISTRY\MACHINE\SOFTWARE) {
    $key.Win32Path
}
HKEY_LOCAL_MACHINE\SOFTWARE

PS> Use-NtObject($key = Get-NtKey -Win32Path "HKCU\SOFTWARE") {
    $key.FullPath
}
\REGISTRY\USER\S-1-5-21-818064985-378290696-2985406761-1002\SOFTWARE
```


*代码清单 3-17：使用Win32路径与注册表交互*

我们首先使用`Get-NtKey`命令打开一个`Key`对象。我们使用OMNS路径打开键，然后通过`Win32Path`属性将路径转换为其Win32版本。在此例中，我们看到*\REGISTRY\MACHINE\SOFTWARE*映射到*HKEY_LOCAL_MACHINE\SOFTWARE*。

然后我们反向操作，通过指定`Win32Path`参数使用Win32名称打开一个键，并打印其原生OMNS路径。这里我们使用当前用户的配置单元。请注意，我们使用了预定义键名的缩写形式：`HKCU`，而不是`HKEY_CURRENT_USER`。所有其他预定义键都有类似的缩写形式；例如，`HKLM`指的是`HKEY_LOCAL_MACHINE`。

在输出中，您可以看到表示当前用户的SDDL SID字符串。正如这个示例所示，使用Win32路径访问当前用户的配置单元比查找当前用户的SID并使用OMNS路径打开它要简单得多。

#### 列出注册表内容

在上一章中，您看到了如何使用*NtObject*或*NtKey*驱动器提供程序路径来列出注册表的内容。对于Win32注册表，您还有一些额外的选项。为了简化对当前用户配置单元的访问，您可以使用*NtKeyUser*。例如，您可以使用以下命令列出当前用户的软件键：


```
PS> ls NtKeyUser:\SOFTWARE
```


PowerShell还自带内置驱动器*HKLM*和*HKCU*，分别用于本地机器和当前用户的配置单元。例如，与上述命令等效的命令如下：


```
PS> ls HKCU:\SOFTWARE
```


为什么您会使用其中一个驱动器提供程序而不是另一个呢？嗯，PowerShell模块的驱动器提供程序的优势在于允许您查看整个注册表。它们还使用原生API，这些API使用计数字符串并支持在注册表键和值的名称中使用NUL字符。相比之下，Win32 API使用以NUL结尾的C风格字符串，无法处理嵌入的NUL字符。因此，如果名称中嵌入了NUL，内置提供程序将无法访问该键或值。代码清单 3-18演示了这一点。




```
❶ PS> $key = New-NtKey -Win32Path "HKCU\ABC`0XYZ"
❷ PS> Get-Item "NtKeyUser:\ABC`0XYZ"
Name    TypeName
----    --------
ABC XYZ Key

❸ PS> Get-Item "HKCU:\ABC`0XYZ"
Get-Item : Cannot find path 'HKCU:\ABC XYZ' because it does not exist.

PS> Remove-NtKey $key
PS> $key.Close()
```

*代码清单 3-18：添加并访问包含 NUL 字符的注册表键*

我们首先创建一个名称中包含 NUL 字符的新键，该字符由 `0 转义符 ❶ 表示。如果你通过 *NtKeyUser* 驱动器访问此路径，可以成功检索到该键 ❷。然而，如果你尝试使用内置的驱动器提供程序，则无法正常工作；它找不到该注册表键 ❸。

Win32 API 的这种行为可能导致安全问题。例如，恶意代码可以通过在名称中嵌入 NUL 字符，向任何使用 Win32 API 的软件隐藏注册表键和值。这可以防止恶意代码被检测到。我们将在本章稍后的“查找隐藏的注册表键或值”一节中了解如何检测并揭示这种隐藏技术的利用。

如果某些软件使用原生系统调用，而其他软件使用 Win32 API，也可能出现不匹配的情况。例如，如果某些代码检查 *ABC`0XYZ* 路径以确保其已正确设置，然后将此路径交给另一个应用程序，该应用程序使用 Win32 API 访问该路径，那么新应用程序将转而访问未经过检查的无关 *ABC* 键。如果 *ABC* 的内容被返回给调用者，这可能导致信息泄露问题。

内置的注册表提供程序也有一个优势：它可以在不安装外部模块的情况下使用。它还允许你创建新键并添加值，而模块的提供程序则不允许这样做。

### DOS 设备路径

Win32 API 与原生系统调用之间的另一个重大区别在于它们如何处理文件路径。在上一章中，我们了解到可以通过 *Device\<VolumeName>* 路径访问已挂载的文件系统。然而，我们无法使用 Win32 API 指定这种原生路径。相反，我们使用众所周知的路径，如 *C:\Windows*，这些路径带有驱动器号。由于驱动器号路径是 MS-DOS 的遗留物，我们将其称为 *DOS 设备路径*。

当然，Win32 API 需要向系统调用传递原生路径，以便系统调用正确工作。*NTDLL* API 中的 `RtlDosPathNameToNtPathName` 负责处理这一转换过程。该 API 接受一个 DOS 设备路径，并返回完全转换后的原生路径。最简单的转换发生在调用者提供了完整驱动器路径时，例如 *C:\Windows*。在这种情况下，转换过程仅需在路径前加上预定义路径前缀 *\??*，得到结果 *\??\C:\Windows*。

*\??* 路径，也称为 *DOS 设备映射前缀*，指示对象管理器使用两步查找过程来查找驱动器号。对象管理器首先会检查路径 *Sessions\0\DosDevices\<AUTHID>* 下的每用户 DOS 设备映射目录。由于对象管理器首先检查每用户位置，因此每个用户都可以创建自己的驱动器映射。*<AUTHID>* 组件与调用者令牌的认证会话相关；我将在第4章中对此进行描述，但目前只需知道其值对每个用户是唯一的即可。请注意，控制台会话 ID 使用 *0* 并非笔误：所有 DOS 设备映射都放置在单一位置，无论用户登录到哪个控制台会话。

如果在每用户位置未找到驱动器号，对象管理器将检查全局目录 *GLOBAL??*。如果在那里也未找到，则文件查找失败。驱动器号是一个对象管理器符号链接，指向已挂载的卷设备。我们可以通过使用 `Get-NtSymbolicLink` 命令打开驱动器号并显示其属性来观察这一过程（代码清单 3-19）。

```
PS> Use-NtObject($cdrive = Get-NtSymbolicLink "\??\C:") {
    $cdrive | Select-Object FullPath, Target
}
FullPath     Target
--------     ------
❶ \GLOBAL??\C: \Device\HarddiskVolume3

❷ PS> Add-DosDevice Z: C:\Windows
PS> Use-NtObject($zdrive = Get-NtSymbolicLink "\??\Z:") {
    $zdrive | Select-Object FullPath, Target
}
FullPath                                    Target
--------                                    ------
❸ \Sessions\0\DosDevices\00000000-011b224b\Z: \??\C:\windows

❹ PS> Remove-DosDevice Z:
```

*代码清单 3-19：显示* C: *和* Z: *驱动器的符号链接*

首先，我们打开 *C:* 驱动器符号链接并显示其 `FullPath` 和 `Target` 属性。完整路径位于 *\GLOBAL??* 目录中，目标是卷路径 ❶。然后，我们使用 `Add-DosDevice` 命令创建一个新的 *Z:* 驱动器，将其指向 *Windows* 目录 ❷。请注意，*Z:* 驱动器在任何用户应用程序中都可访问，而不仅仅是在 PowerShell 中。显示 *Z:* 驱动器的属性揭示其位于每用户 DOS 设备映射中，目标是 *Windows* 目录的原生路径 ❸。这表明驱动器号的目标不必直接指向卷，只要最终能到达那里即可（在这种情况下，通过跟随 *C:* 驱动器符号链接）。最后，为了完整性，我们使用 `Remove-DosDevice` 移除 *Z:* 驱动器 ❹。

#### 路径类型

表 3-2 显示了 Win32 API 支持的几种不同路径类型，以及转换后的示例原生路径。

| DOS 路径            | 原生路径               | 描述                        |
| :------------------ | :------------------------ | :--------------------------------- |
| some\path           | \??\C:\ABC\some\path      | 相对于当前目录的路径 |
| C:\some\path        | \??\C:\some\path          | 绝对路径                      |
| C:some\path         | \??\C:\ABC\some\path      | 驱动器相对路径                |
| \some\path          | \??\C:\some\path          | 相对于当前驱动器根目录            |
| \\.\C:\some\..\path | \??\C:\path               | 设备路径，规范化         |
| \\?\C:\some\..\path | \??\C:\some\..\path       | 设备路径，非规范化     |
| \??\C:\some\path    | \??\C:\some\path          | 设备路径，非规范化     |
| \\server\share\path | \??\UNC\server\share\path | 服务器上共享的 UNC 路径        |

由于 DOS 路径的指定方式，多个 DOS 路径可能表示相同的原生路径。为确保最终的原生路径正确，DOS 路径必须经过 *规范化* 过程，将这些不同的表示转换为相同的规范形式。

规范化处理中一个简单的操作是处理路径分隔符。对于原生路径，只有一个路径分隔符，即反斜杠（`\`）字符。如果使用正斜杠（`/`），对象管理器会将其视为另一个文件名中的字符。然而，DOS路径同时支持正斜杠和反斜杠作为路径分隔符。规范化过程通过确保所有正斜杠转换为反斜杠来处理这一点。因此，`C:\Windows` 和 `C:/Windows` 是等价的。

另一个规范化操作是解析父目录引用。在编写DOS路径时，可能会指定带有一个点（`.`）或两个点（`..`）的文件名，每个都有特殊含义。单个点表示当前目录，规范化过程会将其从路径中移除。双点表示父目录，因此父目录会被移除。因此，路径 `C:\ABC\.\XYZ` 会被转换为 `C:\ABC\XYZ`，而 `C:\ABC\..\XYZ` 会被转换为 `C:\XYZ`。与正斜杠一样，原生API不知道这些特殊文件名，会假定它们是待查找文件的名称。

> 注意
>
> *大多数其他操作系统，如Linux，在内核中处理此规范化过程。然而，由于子系统模型，Windows必须在用户模式下，在子系统特定的库中执行路径规范化。这是为了支持OS/2和POSIX环境中的行为差异。*

如果DOS路径以 `\\?\` 或 `\??\` 为前缀，则该路径不会被规范化，而是按原样使用，包括任何父目录引用或正斜杠。在某些情况下，`\??\` 前缀可能会使Win32 API混淆为当前驱动器根路径，导致打开类似 `\??\C:\??\Path` 的路径。考虑到其潜在的混淆性，微软为何添加这种DOS路径类型尚不清楚。

你可以使用 `Get-NtFilePath` 命令手动将Win32路径转换为原生路径。还可以使用 `Get-NtFilePathType` 命令检查路径类型。代码清单 3-20 展示了使用这些命令的一些示例。




```
PS> Set-Location $env:SystemRoot
PS C:\Windows> Get-NtFilePathType "."
Relative

PS C:\Windows> Get-NtFilePath "."
\??\C:\Windows

PS C:\Windows> Get-NtFilePath "..\"
\??\C:\

PS C:\Windows> Get-NtFilePathType "C:ABC"
DriveRelative

PS C:\Windows> Get-NtFilePath "C:ABC"
\??\C:\Windows\ABC

PS C:\Windows> Get-NtFilePathType "\\?\C:\abc/..\xyz"
LocalDevice

PS C:\Windows> Get-NtFilePath "\\?\C:\abc/..\xyz"
\??\C:\abc/..\xyz
```


*代码清单 3-20：Win32文件路径转换示例*

当使用 `Get-NtFile` 或 `New-NtFile` 命令时，可以使用 `Win32Path` 属性将路径视为Win32路径并自动转换。

#### 最大路径长度

Windows支持的最大文件名长度受限于 `UNICODE_STRING` 结构中可存储的最大字符数（32,767）。然而，Win32 API有更严格的要求。默认情况下，如 代码清单 3-21 所示，任何尝试传递超过 `MAX_PATH`（定义为260个字符）长度的路径都会失败。此行为在将路径从Win32转换为原生格式时，在 *NTDLL* API `RtlDosPathNameToNtPathName` 中实现。




```
PS> $path = "C:\$('A'*256)"
PS> $path.Length
259

PS> Get-NtFilePath -Path $path
\??\C:\AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA...

PS> $path += "A"
PS> $path.Length
260

PS> Get-NtFilePath -Path $path
Get-NtFilePath : "(0xC0000106) - A specified name string is too long..."

PS> $path = "\\?\" + $path
PS> $path.Length
264

PS> Get-NtFilePath -Path $path
\??\C:\AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA...
```


*代码清单 3-21：测试Win32 MAX_PATH路径限制*

我们通过 `Get-NtFilePath` 命令调用 `RtlDosPathNameToNtPathName` API。我们创建的第一个路径长度为259个字符，可以成功转换为原生路径。然后我们向路径添加一个字符，使路径长度为260个字符；此尝试失败并返回错误 `STATUS_NAME_TOO_LONG`。如果 `MAX_PATH` 是260，你可能会想：260个字符长的路径不应该成功吗？不幸的是，不会。API将NUL终止字符计入路径长度，因此最大路径长度实际上只有259个字符。

代码清单 3-21 还展示了一种绕过此限制的方法。如果我们在路径中添加设备前缀 `\\?\`，即使路径长度现在为264个字符，转换也会成功。这是因为前缀被替换为DOS设备前缀 `\??\`，其余路径按原样保留。虽然此技术有效，但请注意它也会禁用一些有用的功能，如路径规范化。作为另一种解决方法，在当前版本的Windows中，有一种选择启用长文件名的方法，如 代码清单 3-22 所示。




```
PS> $path = "HKLM\SYSTEM\CurrentControlSet\Control\FileSystem"
PS> Get-NtKeyValue -Win32Path $path -Name "LongPathsEnabled"
Name             Type  DataObject
----             ----  ----------
LongPathsEnabled Dword 1

PS> (Get-Process -Id $pid).Path | Get-Win32ModuleManifest |
Select-Object LongPathAware
LongPathAware
-------------
        ❶ True

❷ PS> $path = "C:\$('A'*300)"
PS> $path.Length
303

PS> Get-NtFilePath -Path $path
\??\C:\AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA...
```


*代码清单 3-22：检查并测试支持长路径的应用程序*

我们首先要验证 `LongPathsEnabled` 注册表值已设置为 1。该值必须在进程启动前设置，因为它在进程初始化期间只会被读取一次。然而，仅仅启用长路径功能还不够：进程的可执行文件必须通过指定清单属性来选择启用该功能。我们可以使用 `Get-ExecutableManifest` 命令并选择 `LongPathAware` 来查询此属性。幸运的是，PowerShell 已启用此清单选项 ❶。现在，我们可以成功转换更长的路径，如使用 303 个字符的路径所示 ❷。

长路径是否构成安全问题？安全问题通常出现在接口边界处。在这种情况下，文件系统支持超长路径的事实可能导致错误假设，即文件路径永远不会超过 260 个字符。一个潜在的问题可能出现在应用程序查询文件的完整路径，然后将该路径复制到固定大小为 260 个字符的内存缓冲区时。如果未首先检查文件路径的长度，此操作可能导致缓冲区之后的内存损坏，这可能使攻击者能够控制应用程序的执行。

### 进程创建

进程是执行用户模式组件并出于安全目的将其隔离的主要方式，因此详细探讨如何创建进程非常重要。在上一章中，我提到可以使用 `NtCreateUserProcess` 系统调用来创建进程。然而，大多数进程并不会直接通过该系统调用创建，而是通过 Win32 的 `CreateProcess` API 来创建，该 API 充当了一个包装器。

系统调用通常不直接使用，因为大多数进程需要与其他用户模式组件（尤其是 CSRSS）交互，以便与用户的桌面进行交互。`CreateProcess` API 会将系统调用创建的新进程注册到正确初始化所需的相关服务中。本书不会详细讨论进程和线程的创建，但本节我会给出一个简要概述。

#### 命令行解析

创建新进程的最简单方式是指定一个表示要运行的可执行文件的命令行字符串。`CreateProcess` API 随后会解析该命令行，以找到要传递给内核的可执行文件。

为了测试这种命令行解析，让我们使用 `New-Win32Process` PowerShell 命令创建一个新进程，该命令在底层执行 `CreateProcess`。我们可以使用内置命令（如 `Start-Process`）来完成此操作，但 `New-Win32Process` 很有用，因为它暴露了 `CreateProcess` API 的全部功能。我们可以使用以下命令启动一个进程：

```
PS> $proc = New-Win32Process -CommandLine "notepad test.txt"
```

我们提供了一条包含要运行的可执行文件名称（Notepad）和要打开的文件名称（*test.txt*）的命令行。该字符串不一定需要提供可执行文件的完整路径；`New-Win32Process` 命令会解析命令行，以尝试区分初始可执行映像文件的名称和要打开的文件。这并不像听起来那么简单。

`New-Win32Process` 首先会使用一种按空白字符分割的算法来解析命令行，除非该空白字符被双引号括起来。在这种情况下，它会将命令行解析为两个字符串：`notepad` 和 `test.txt`。然后，该命令取第一个字符串并尝试查找匹配的进程。然而，这里有一个小问题：没有名为 *notepad* 的可执行文件，只有 *notepad.exe*。虽然并非必需，但 Windows 可执行文件通常带有 *.exe* 扩展名，因此搜索算法会在没有扩展名时自动追加该扩展名。

然后，该命令会在以下位置搜索可执行文件，这类似于我们在前文“搜索 DLL”一节中讨论的 DLL 路径搜索。请注意，可执行文件的搜索路径与不安全的 DLL 搜索路径相同：

  1.  当前进程可执行文件所在的目录

  2.  当前工作目录

  3.  Windows 的 *System32* 目录

  4.  *Windows* 目录

  5.  PATH 环境变量中每个以分号分隔的位置

如果 `New-Win32Process` 找不到 *notepad.exe*，它会接着尝试查找文件 *notepad test.txt*，以防这是我们想要的结果。由于该文件名已有扩展名，因此不会将其替换为 *.exe*。如果 `New-Win32Process` 找不到该文件，则会返回错误。请注意，如果我们传递的 `notepad` 被双引号括起来，例如 `"notepad" test.txt`，那么 `New-Win32Process` 将只搜索 *notepad.exe*，而不会回退到尝试名称与空白字符的所有组合。

这种命令行解析行为有两个安全影响。首先，如果进程是由更高权限的进程创建的，而权限较低的用户可以在路径搜索列表中更早的位置写入文件，那么该进程可能会被劫持。

第二个安全影响是，如果第一个值包含路径分隔符，路径搜索算法会发生变化。在这种情况下，`New-Win32Process` 不会使用路径搜索规则，而是按空白字符分割路径，然后尝试将各个分段分别视为路径，依次搜索带有 *.exe* 扩展名或不带扩展名的文件名。

让我们看一个例子。如果我们指定命令行 `C:\Program Files\abc.exe`，那么将搜索以下路径以查找可执行文件：

- *C:\Program*
- *C:\Program.exe*
- *C:\Program Files\abc.exe*
- *C:\Program Files\abc.exe.exe*

如果用户能够写入文件 *C:\Program* 或 *C:\Program.exe*，那么他们就可以劫持执行。幸运的是，在默认的 Windows 安装中，普通用户无法写入系统驱动器根目录；然而，配置更改有时会允许这种情况。此外，可执行文件的路径可能位于允许写入根目录的其他驱动器上。

为了避免这两种安全影响，调用者可以通过在调用 `New-Win32Process` 时设置 `ApplicationName` 属性来指定可执行文件的完整路径名：

```
PS> $proc = New-Win32Process -CommandLine "notepad test.txt"
-ApplicationName "C:\windows\notepad.exe"
```

如果我们以这种方式指定路径，该命令将原样将其传递给新进程。

#### Shell API

如果你在资源管理器中双击一个非可执行文件类型（如文本文档），它会自动为你打开一个编辑器。然而，如果你尝试使用 `New-Win32Process` 运行一个文档，你会看到如下错误：

```
PS> New-Win32Process -CommandLine "document.txt"
Exception calling "CreateProcess": "%1 is not a valid Win32 application"
```

此错误表明该文本文件不是有效的 Win32 应用程序。

资源管理器之所以能启动编辑器，是因为它并未直接使用底层的 `CreateProcess` API，而是使用了 Shell API。用于为文件启动编辑器的主要 Shell API 是 `ShellExecuteEx`，它实现在 *SHELL32* 库中。该 API 及其更简单的兄弟版本 `ShellExecute` 过于复杂，无法在此详细讨论。我将仅简要概述后者。

就我们的目的而言，我们需要向 `ShellExecute` 指定三个参数：

- 要执行的文件的路径
- 对文件执行的操作（verb）
- 任何附加参数

`ShellExecute` 首先会查找要执行文件的扩展名对应的处理器。例如，如果文件是 *test.txt*，则需要查找 *.txt* 扩展名的处理器。这些处理器在注册表的 `HKEY_CLASSES_ROOT` 键下注册，正如本章前面所述，该键是机器软件和用户注册表配置单元的部分合并视图。在 代码清单 3-23 中，我们查询了该处理器。

```
PS> $base_key = "NtKey:\MACHINE\SOFTWARE\Classes"
❶ PS> Get-Item "$base_key\.txt" | Select-Object -ExpandProperty Values
Name          Type   DataObject
----          ----   ----------
Content Type  String text/plain
PerceivedType String text
            ❷ String txtfile

❸ PS> Get-ChildItem "$base_key\txtfile\Shell" | Format-Table
Name    TypeName
----    --------
open    Key
print   Key
printto Key

❹ PS> Get-Item "$base_key\txtfile\Shell\open\Command" |
Select-Object -ExpandProperty Values | Format-Table
Name Type         DataObject
---- ----         ----------
   ❺ ExpandString %SystemRoot%\system32\NOTEPAD.EXE %1
```

*代码清单 3-23：查询* .txt *文件的 Shell 处理器*

我们首先查询机器类键下的 *.txt* 扩展名 ❶。虽然我们也可以检查用户特定的键，但检查机器类键可以确保我们检查的是系统默认设置。*.txt* 注册表键并不直接包含处理器。相反，默认值（以空名称表示）指向另一个键：在本例中为 `txtfile` ❷。然后我们列出 `txtfile` 的子键，找到三个键：`open`、`print` 和 `printto` ❸。我们可以将这些操作名称传递给 `ShellExecute`。

每个操作键都可以有一个名为 `Command` 的子键，其中包含要执行的命令行 ❹。我们可以看到 *.txt* 文件的默认操作是打开记事本 ❺；`%1` 会被替换为要执行文件的路径。（命令也可以包含 `%*`，它会包含传递给 `ShellExecute` 的任何附加参数。）现在，`CreateProcess` API 可以启动可执行文件并处理该文件。

你可以向 `ShellExecute` 传递许多不同的标准操作。表 3-3 列出了你可能会遇到的一些常见操作。

| 操作      | 描述                                                         |
| :-------- | :----------------------------------------------------------- |
| open      | 打开文件；这通常是默认操作。                                 |
| edit      | 编辑文件。                                                   |
| print     | 打印文件。                                                   |
| printto   | 打印到指定打印机。                                           |
| explore   | 浏览目录；用于在资源管理器窗口中打开目录。                   |
| runas     | 以管理员身份打开文件；通常仅对可执行文件定义。               |
| runasuser | 以其他用户身份打开文件；通常仅对可执行文件定义。             |

你可能会觉得同时存在 `open` 和 `edit` 操作很奇怪。例如，如果你打开一个 *.txt* 文件，它会在记事本中打开，并且你可以编辑它。但对于批处理文件等文件，这种区分就很有用：`open` 操作会执行文件，而 `edit` 操作会在文本编辑器中打开它。

要从 PowerShell 使用 `ShellExecute`，可以运行 `Start-Process` 命令。默认情况下，`ShellExecute` 会使用 `open` 操作，但你可以使用 `Verb` 参数指定自己的操作。在以下代码中，我们使用 `print` 操作以管理员身份打印一个 *.txt* 文件：

```
PS> Start-Process "test.txt" -Verb "print"
```

操作配置还可以提高安全性。例如，扩展名为 *.ps1* 的 PowerShell 脚本注册了 `open` 操作。然而，点击脚本会在记事本中打开脚本文件，而不是执行脚本。因此，如果你在资源管理器中双击脚本文件，它不会执行。相反，你必须右键单击文件并明确选择 **使用 PowerShell 运行**。

如前所述，Shell API 的完整细节超出了本书的范围；正如你所预料的那样，完整的情况并不像我这里展示的那么简单。

### 系统进程

在本章及前一章中，我多次提到一些以比普通用户更高权限运行的进程。这是因为，即使没有用户登录操作系统，系统仍需要执行诸如等待身份验证、管理硬件以及通过网络通信等任务。

内核可以执行其中部分任务。然而，编写内核代码比编写用户模式代码更为困难，原因有多方面：内核可用的API范围较窄；资源受限，尤其是在内存方面；而且任何编码错误都可能导致系统崩溃或暴露安全漏洞。

为避免这些挑战，Windows在内核模式之外运行多种高权限进程，以提供重要功能。在本节中，我们将介绍其中一些特殊进程。

#### 会话管理器

会话管理器子系统（SMSS）是 Windows 内核启动后创建的第一个用户模式系统进程，负责初始化后续系统进程所需的运行环境。其部分职责包括：

- 为已知 DLL 建立节对象。
- 启动 CSRSS 等子系统进程。
- 初始化串行端口等基本 DOS 设备。
- 执行自动磁盘完整性检查。

#### Windows 登录进程（Winlogon）

Winlogon 负责协调交互式会话的登录过程，并主要通过 LogonUI 显示登录界面。它还负责启动会话中的用户模式字体驱动程序（UMFD）进程和桌面窗口管理器（DWM）进程。前者用于字体相关处理，后者负责桌面窗口的合成与显示。

#### 本地安全机构子系统

前文介绍安全参考监视器（SRM）时已提及 LSASS。LSASS 在用户身份验证和登录过程中承担关键职责，第 10 章将进一步介绍其作用。

#### 服务控制管理器

*服务控制管理器（SCM）* 负责启动Windows上大多数特权系统进程。它管理这些被称为*服务*的进程，并可根据需要启动和停止它们。例如，SCM可以根据特定条件（如网络变为可用）启动服务。

每个服务都有对应的服务对象（Service Object），并具有自己的安全描述符。调用者通过 `OpenService` 打开服务时，系统会根据该服务对象的 DACL 检查所请求的访问权限。服务对象的权限决定调用者能否查询、启动、停止或修改服务配置；这与服务进程自身使用什么账户运行，是两个不同的安全问题。

**服务对象的 DACL 控制“谁能管理服务”，服务进程的访问令牌则决定“服务以什么身份访问系统资源”。** 例如，某个服务可能以 `LocalSystem` 身份运行，但这并不意味着所有本地用户都可以启动、停止或修改它；反过来，用户拥有 `SERVICE_START` 权限，也不代表该用户因此获得服务进程的身份。

| 服务访问权限 | 作用 | 安全意义 |
| --- | --- | --- |
| `SERVICE_QUERY_CONFIG` | 查询服务配置 | 可以读取服务的配置参数 |
| `SERVICE_QUERY_STATUS` | 查询服务状态 | 可以查看服务是否运行 |
| `SERVICE_START` | 启动服务 | 可以触发服务以其配置的身份运行 |
| `SERVICE_STOP` | 停止服务 | 可能影响服务可用性 |
| `SERVICE_CHANGE_CONFIG` | 修改服务配置 | 风险较高，可能允许更改服务所运行的可执行文件或其他关键配置 |
| `WRITE_DAC` / `WRITE_OWNER` | 修改服务对象的 DACL 或所有者 | 可能改变后续谁能够管理该服务 |

因此，审查服务权限时不能只看服务的运行状态或运行账户，还要检查服务对象的 DACL、服务二进制文件及其目录的写入权限，以及服务配置是否允许低权限用户影响高权限服务的执行。尤其是 `SERVICE_CHANGE_CONFIG`，如果低权限主体能够修改一个以高权限账户运行的服务配置，就可能影响该服务后续启动时执行的代码。

服务控制管理器（SCM）本身也有独立的访问控制；连接 SCM、枚举服务和打开某个具体服务对象，是不同的访问操作。以下是 Windows 中一些常见的重要服务：

**RPC子系统（RPCSS）**    RPCSS服务管理RPC端点的注册，将注册信息暴露给本地客户端以及通过网络暴露。此服务对运行中的系统至关重要；实际上，如果此进程崩溃，将强制Windows重新启动。

**DCOM服务器进程启动器**    DCOM服务器进程启动器是RPCSS的对应组件（曾属于同一服务）。它用于代表本地或远程客户端启动组件对象模型（COM）服务器进程。

**任务计划程序**    能够在特定时间和日期安排操作执行是操作系统的一项有用功能。例如，您可能希望确保按特定计划删除未使用的文件。您可以使用任务计划程序服务设置一个操作，按该计划运行清理工具。

**Windows安装程序**    此服务可用于安装新程序和功能。通过以特权服务身份运行，它允许在文件系统上通常受保护的位置进行安装和修改。

**Windows更新**    保持操作系统完全更新对Windows系统的安全至关重要。当Microsoft发布新的安全修复程序时，应尽快安装。为避免要求用户检查更新，此服务在后台运行，定期唤醒以检查互联网上的新补丁。

**应用程序信息（Application Information，Appinfo）**    此服务参与 UAC 的进程提升流程，帮助启动需要更高权限或用户权利的应用程序。当程序请求的执行级别高于当前令牌所允许的级别时，普通的进程创建可能返回 `ERROR_ELEVATION_REQUIRED`；Shell 的提升流程随后会请求 Appinfo 协助创建提升后的进程，并根据 UAC 策略要求用户同意或输入管理员凭据。新进程使用相应的提升令牌运行。

Appinfo 并不是在当前桌面上把用户“切换成管理员”，也不等于注销后改用另一个账户登录。对于启用了 Admin Approval Mode 的管理员账户，UAC 通常会为同一用户提供受限令牌和完整管理员令牌；对于标准用户，则可能需要提供另一个管理员账户的凭据。第 4 章将进一步解释令牌与 UAC 的关系。

扩展阅读：[How User Account Control works](https://learn.microsoft.com/en-us/windows/security/identity-protection/user-account-control/how-user-account-control-works)、[UAC Architecture](https://learn.microsoft.com/en-us/windows-server/security/user-account-control/how-user-account-control-works)。

我们可以使用各种工具查询由SCM控制的所有服务的状态。PowerShell内置了`Get-Service`命令；然而，本书使用的PowerShell模块提供了一个更全面的命令`Get-Win32Service`，该命令能够检查服务的配置安全性以及默认命令未公开的其他属性。代码清单 3-24展示了如何查询所有当前服务。

```
PS> Get-Win32Service
Name               Status   ProcessId
----               ------   ---------
AarSvc             Stopped  0
AESMService        Running  7440
AJRouter           Stopped  0
ALG                Stopped  0
AppIDSvc           Stopped  0
Appinfo            Running  8460
--snip--
```

*代码清单 3-24：使用Get-Win32Service显示所有服务*

输出显示服务的名称、其状态（要么是“已停止”，要么是“正在运行”），以及如果服务正在运行，则显示服务进程的进程ID。如果您使用`Format-List`列出服务的属性，您还将能够看到其他信息，例如服务的完整描述。

扩展阅读：[Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights)、[Access Rights for a Service](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights#access-rights-for-a-service)。

### 实际示例

让我们通过一些实际示例来练习使用本章中介绍的各种命令，以进行安全研究或系统分析。

#### 查找导入特定API的可执行文件

在本章开头，您看到了如何使用 `Get-Win32ModuleImport` 命令来提取可执行文件的导入API。当我试图追踪安全问题时，我发现这个命令的一个特别有用的用途是识别所有使用特定API（如 `CreateProcess`）的可执行文件，然后利用这个列表来减少需要逆向工程的文件数量。您可以使用 代码清单 3-25 中所示的基本PowerShell脚本执行此类搜索。




```
PS> $imps = ls "$env:WinDir\*.exe" | ForEach-Object {
    Get-Win32ModuleImport -Path $_.FullName
}
PS> $imps | Where-Object Names -Contains "CreateProcessW" |
Select-Object ModulePath
ModulePath
----------
C:\WINDOWS\explorer.exe
C:\WINDOWS\unins000.exe
```


*代码清单 3-25：查找导入 CreateProcess 的可执行文件*

在这里，我们首先枚举 *Windows* 目录中的所有 *.exe* 文件。对于每个可执行文件，我们调用 `Get-Win32ModuleImport` 命令。这将加载模块并解析其导入。这可能是一个耗时的过程，因此最好将结果捕获到变量中，就像我们在这里所做的那样。

接下来，我们仅选择包含 `CreateProcessW` API 的导入。`Names` 属性是一个列表，包含单个 DLL 的导入名称。要获取导入特定API的可执行文件的结果列表，我们可以选择 `ModulePath` 属性，该属性包含原始加载的路径名。

您可以使用相同的技术来枚举 DLL 文件或驱动程序，并快速发现逆向工程的目标。

#### 查找隐藏的注册表键或值

在“列出注册表内容”一节中，我提到使用原生系统调用而非 Win32 API 与注册表交互的一大优势是，它们允许您访问名称中包含 NUL 字符的键和值。能够找到这些键和值将非常有用，这样您就可以尝试检测系统中主动向用户隐藏注册表键或值的软件（某些恶意软件家族，如 Kovter 和 Poweliks，已知会使用此技术）。让我们首先查找名称中包含 NUL 字符的键（代码清单 3-26）。




```
PS> $key = New-NtKey -Win32Path "HKCU\SOFTWARE\`0HIDDENKEY"
PS> ls NtKeyUser:\SOFTWARE -Recurse | Where-Object Name -Match "`0"
Name                TypeName
----                --------
SOFTWARE\ HIDDENKEY Key

PS> Remove-NtKey $key
PS> $key.Close()
```


*代码清单 3-26：查找隐藏的注册表键*

我们首先在当前用户配置单元中创建一个名称中包含 NUL 字符的键。如果您尝试使用内置的注册表提供程序查找此键，将会失败。相反，我们递归列出当前用户配置单元，并选择名称中包含 NUL 字符的任何键。在输出中，您可以看到发现了隐藏的键。

要查找隐藏的值，我们可以通过枚举键的 `Values` 属性来查询键的值列表。每个值包含键的名称和数据值（代码清单 3-27）。




```
❶ PS> $key = New-NtKey -Win32Path "HKCU\SOFTWARE\ABC"
PS> Set-NtKeyValue -Key $key -Name "`0HIDDEN" -String "HELLO"
❷ PS> function Select-HiddenValue {
    [CmdletBinding()]
    param(
        [parameter(ValueFromPipeline)]
        $Key
    )

    Process {
      ❸ foreach($val in $Key.Values) {
            if ($val.Name -match "`0") {
                [PSCustomObject]@{
                    RelativePath = $Key.RelativePath
                    Name = $val.Name
                    Value = $val.DataObject
                }
            }
        }
    }
}
❹ PS> ls -Recurse NtKeyUser:\SOFTWARE | Select-HiddenValue | Format-Table
RelativePath Name    Value
------------ ----    -----
SOFTWARE\ABC HIDDEN  HELLO

PS> Remove-NtKey $key
PS> $key.Close()
```


*代码清单 3-27：查找隐藏的注册表值*

我们首先创建一个普通键，然后添加一个名称中包含 NUL 字符的值 ❶。接着，我们定义一个函数 `Select-HiddenValue` ❷，该函数将检查管道中的键，并选择名称中包含 NUL 字符的任何值，然后将自定义对象返回到管道 ❸。

接下来，我们递归枚举当前用户配置单元，并通过 `Select-HiddenValue` 函数过滤键 ❹。您可以在输出中看到我们发现了隐藏的值。

### 总结

本章快速浏览了Windows用户模式组件。我们从深入探讨Win32 API和DLL的加载开始。理解这一主题至关重要，因为它揭示了用户模式应用程序如何与内核通信并实现常见功能。

接下来，我概述了Win32 GUI，包括对用于*WIN32K*的独立系统调用表的描述，*WIN32K*是Win32子系统的内核模式组件。我介绍了窗口站和桌面对象类型，并概述了控制台会话的目的，以及它如何与用户所见的桌面相对应。

随后，我回到Win32 API的主题，详细说明了Win32 API（此处为CreateMutexEx）与底层系统调用（NtCreateMutant）之间的差异与相似之处。这一讨论应能让您更好地理解Win32 API如何与操作系统其余部分交互。我还介绍了DOS设备路径与系统调用所理解的原生路径之间的差异，这一主题对于理解用户模式应用程序如何与文件系统交互至关重要。

最后，我讨论了与Win32进程和线程相关的几个主题，涵盖了直接创建进程或通过shell创建进程所用的API，并概述了知名的系统进程。在后续章节中，我们将更深入地重新探讨这些主题。在接下来的三章中，我们将聚焦于Windows如何通过SRM实现安全性。