# 《Active Directory, 5th Edition》五卷收尾审查记录

> 范围：`book/Active Directory, 5th Edition/` 下五卷中文 Markdown 和 `image/` 配套插图。本记录是本仓库当前润色分支的静态检查结果，不代表英文原书逐句对照或 Windows 实机验收。

## 已检查

| 卷册 | 章节 | Markdown 图片引用 | SVG 引用 |
| --- | --- | ---: | ---: |
| 第 1 卷 | 1–7 | 71 | 8 |
| 第 2 卷 | 8–10 | 74 | 18 |
| 第 3 卷 | 11–15 | 63 | 6 |
| 第 4 卷 | 16–19 | 69 | 8 |
| 第 5 卷 | 20–21 | 7 | 5 |
| **总计** | **1–21** | **284** | **45** |

- 五卷章节编号覆盖 1–21，未发现缺章。
- 281 个旧图片引用及新增的 3 个 SVG 引用已进行仓库路径存在性检查；五卷 5 处本地跨卷 Markdown 链接指向的目标文件存在。
- 明确使用《Active Directory》“第 N 卷第 M 章”形式的 21 处交叉引用，其目标章均存在。引用《Windows Security Internals》的卷章号不应按本书章节目录判为错误。
- 五卷 Markdown 代码围栏闭合；表格列数静态扫描未发现异常。
- 图号静态扫描已识别斜体格式的图注；第 2 卷图 10-11、10-12、10-15 均有对应的 SVG 和图注，不属于缺图。
- `image/diagrams/` 中共有 46 个 SVG。对 46 个文件逐一检查了 SVG 根标签、常见未转义字符，以及明显的外部脚本或资源导入，未发现这些类型的异常。45 个 SVG 在正文中有引用。
- `image/diagrams/ad-rodc-prp-decision.svg` 保留为备用图；正文已有 `rodc-prp-cache-decision.svg`，两者主题重叠，不为增加引用数量而重复插图。
- 已开展功能级别、PAC、访问令牌、SID Filtering、Claims Transformation、AD FS 与动态访问控制的跨卷术语和机制定向检查。检查范围以此前实际核对段落为限，不代表全书逐句技术验收。

## 尚未验证与交付边界

1. **英文原书对照**：尚未取得足以逐节复核的完整英文原书。依据 Microsoft Learn、Open Specifications 和 RFC 作出的新增说明不应冒充原书文字；不能确认的原书对应关系维持待核状态。
2. **严格 XML 与视觉验收**：已通过 GitHub 连接器重新读取 46 个 SVG 并检查标签配对、重复 ID 与未解析的内部 ID 引用，未检出异常；这仍属于静态检查。新增可在仓库本地运行的 `tools/verify_svg.py`，使用 Python `xml.etree.ElementTree` 严格解析 XML，检查内部引用，并可选使用 CairoSVG 与 Pillow 导出 PNG。该脚本已用最小有效及无效示例验证成功，但尚未在完整仓库的 46 张图上实际运行；浏览器视觉核对（文字溢出、重叠、缺字、裁切、字体回退和印刷效果）仍待完成。可在本目录执行 `python tools/verify_svg.py image/diagrams`；如需 PNG 预览先安装 CairoSVG 与 Pillow，再执行 `python tools/verify_svg.py image/diagrams --render-dir /tmp/ad-svg-preview`。
3. **Windows 实机验证**：域控升级、RODC、gMSA/dMSA、Kerberos PAC、Claims、DAC、AD FS 等版本敏感操作及命令结果尚未做完整实机 E2E 验证。静态核对不能替代真实运行结果。
4. **跨书引用**：已读取当前分支的《Windows Security Internals》三卷中文正文，核实第 2 卷第 4–7 章（令牌、安全描述符与访问检查）、第 3 卷第 10、12、14 章及其“受信任域对象”“跨域身份验证”“从 Kerberos 凭据到 Windows 安全上下文”等对应小节确实存在，并纠正《Active Directory》第 3 卷一处笼统的跨书定位。随后根据源书正文分别核对 SRM 的令牌与访问检查、第 12 章交互式登录，以及第 14 章 PAC 与 Windows 安全上下文的分工，并修订《Active Directory》第 4 卷 16.1 节的跨书引用，使各机制指向具体章节。上述定向核对尚不等于全部引用内容逐句验证；其他书稿与剩余细粒度交叉引用继续待核。
5. **外部参考资料**：不能将所有链接的可访问性、当前版本内容及适用范围视为已完成全量核验；版本更新可能改变行为描述。

## 维护约束

- 修改仍在 `docs/book-polish-20261213-current` 分支；本次收尾不创建 PR，不合并 `main`。
- 后续确认具体错误时直接修改原有正文，逐节提交并明确验证范围；不要堆叠“注意事项”来掩盖原文错误。
- 验收时先核对真实机制、版本前提、图示与正文一致性，再决定是否删除、替换或新增内容。
