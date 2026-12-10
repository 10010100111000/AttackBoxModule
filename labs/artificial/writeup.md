# Artificial — 完整技术题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与正常业务

Artificial 是一台 HTB Linux 机器。公开入口是 Nginx（TCP/80）和 OpenSSH（TCP/22）；HTTP 站点使用训练域名 `artificial.trytopwn.test`。正常 Web 业务包括账户注册、登录、模型上传、Dashboard 和模型推理。

TryToPwn 使用 Ubuntu 20.04 Linux Docker 目标，保留 TensorFlow CPU 2.13.1、Backrest 1.7.2 和 Restic 0.17.3。Flask 只监听 `127.0.0.1:5000`，由 Nginx 对外提供 HTTP；Backrest 只监听 `127.0.0.1:9898`，需要通过 SSH 本地端口转发访问。

原题完整 Flask 源码没有公开。Web 应用路由、SQLite 表结构和正常业务根据公开页面、组件信息与独立 Writeup 重建；不声称这是原始 Flask 源码的逐字节复刻。上游组件版本和重建边界记录在 `labs/artificial/source-lock.json`。

## 参考资料

- [0xdf — HTB Artificial](https://0xdf.gitlab.io/2025/10/25/htb-artificial.html)
- [HackPaper — HTB Artificial](https://hackpaper.com/2025/htb-artificial-writeup/)
- [Backrest v1.7.2 source](https://github.com/garethgeorge/backrest/tree/v1.7.2)
- [Backrest v1.7.2 configuration schema](https://github.com/garethgeorge/backrest/blob/v1.7.2/proto/v1/config.proto)
- [Backrest v1.7.2 service API](https://github.com/garethgeorge/backrest/blob/v1.7.2/proto/v1/service.proto)
- [Restic v0.17.3 release](https://github.com/restic/restic/releases/tag/v0.17.3)
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN web -->
## Web foothold — TensorFlow HDF5 Lambda deserialization

应用允许注册用户上传旧版 Keras HDF5 模型，并在 Prediction 流程中调用 `tf.keras.models.load_model()`。目标保留 TensorFlow CPU 2.13.1。旧版 HDF5 模型中的 Lambda 层会在模型加载/执行过程中反序列化并评估序列化函数，因此攻击者控制的模型可以在 Flask 进程上下文中执行 Python 代码。

通过正常上传和推理流程触发受影响的 Lambda 处理路径后，代码以 Linux 用户 `app`（UID 1001）运行。TryToPwn 将本阶段 Flag 设计为 Flask 实际使用的 64 字节 session signing key 的前缀。完整密钥由 Supervisor 通过 `FLASK_SECRET_KEY` 环境变量传给 Gunicorn，Flask 使用它签名真实的 session cookie；随机后缀保留密钥强度。

独立玩家 E2E 通过真实 HDF5 Lambda 模型、公开上传接口和预测接口读取实际进程环境中的完整密钥，验证 Flag 前缀、密钥长度和执行身份 `app`。该阶段考察的是不可信模型加载导致的服务端执行，以及服务进程配置秘密的暴露边界。
<!-- TTP-WRITEUP:STAGE:END web -->

<!-- TTP-WRITEUP:STAGE:BEGIN database -->
## SQLite model record — 应用业务数据发现

Web foothold 提供应用进程权限后，可以检查应用实际使用的 SQLite 数据库：`/home/app/app/instance/users.db`。数据库保留原题使用的 `user` 和 `model` 表；`model` 表包含模型文件名、存储路径和所有者 ID。

TryToPwn 在现有 `user` 表中加入一个有效的模型审阅账户，其 `username` 字段携带本阶段教学 Flag；该账户拥有一条指向真实、可加载 HDF5 参考模型的 `model` 记录。没有新增 Flag 表、隐藏 API 或独立读取接口；玩家需要通过 SQLite 发现现有业务记录。该账户与模型记录是 TryToPwn 教学扩展，不声称存在于原始 HTB 数据库。

Flag 在 SQLite 的 `user.username` 字段中，不以独立明文文件留在运行镜像中。构建时通过只读 BuildKit bind mount 将值写入数据库；运行期应用只能通过真实数据库记录访问它。该账户拥有现有 `model` 表中的有效模型记录。E2E 从模型反序列化获得的进程执行能力读取 SQLite，并验证 Flag 来自现有 `user` 表。
<!-- TTP-WRITEUP:STAGE:END database -->

<!-- TTP-WRITEUP:STAGE:BEGIN user -->
## SSH user — MD5 credential recovery

SQLite 的 `user` 表保留原题观察到的账户记录和 MD5 密码摘要。对 gael 的摘要进行离线字典恢复后，得到原题使用的 SSH 凭据。该凭据可通过目标的真实 OpenSSH 服务登录为 `gael`；该账户属于 `sysadm` 补充组。

成功登录后读取原题路径 `/home/gael/user.txt`，取得 User Flag。独立 E2E 从数据库中恢复原始 MD5 摘要，使用离线候选字典验证口令，再通过 SSH 登录并读取文件，验证身份和 Flag 值。

这里的关键点是应用账户与 Linux 系统账户是两个不同的身份边界：数据库中的 Web 用户记录本身不是 Linux 用户，但密码复用让应用数据泄露进一步转化为 SSH 访问。
<!-- TTP-WRITEUP:STAGE:END user -->

<!-- TTP-WRITEUP:STAGE:BEGIN backrest-jwt -->
## Backrest archive — JWT signing secret 与认证配置

`gael` 属于 `sysadm` 组，因此可以读取 `/var/backups/backrest_backup.tar.gz`。该文件名带有 `.tar.gz` 后缀，但内容是普通 TAR 归档。归档包含真实 Backrest 1.7.2 二进制、Restic 0.17.3 二进制、Backrest 配置和 `jwt-secret`。

`jwt-secret` 是 Backrest 实际用于签发和验证 JWT 的 64 字节密钥。TryToPwn 将本阶段教学 Flag 设计为 Backrest 实际使用的 64 字节 JWT signing key 的前缀。玩家从归档提取 `backrest/jwt-secret` 后提交其中的 Flag 前缀；随机后缀保留密钥强度，这不是单独放入归档的说明文件。

同一配置中的 `passwordBcrypt` 是 Base64 包装的 bcrypt 摘要。解码并使用候选字典恢复密码后，才能通过 Backrest 1.7.2 的真实认证接口登录。原题 Backrest 账户和口令保持原有设计；JWT Flag 是 TryToPwn 对真实配置密钥的教学扩展。
<!-- TTP-WRITEUP:STAGE:END backrest-jwt -->

<!-- TTP-WRITEUP:STAGE:BEGIN backrest-snapshot -->
## Backrest snapshot — Plan、Backup、Restore 与下载

Backrest 只绑定在目标回环地址 `127.0.0.1:9898`。从攻击端直接连接该端口不可行；玩家需要通过 `gael` 的 SSH 会话建立本地端口转发，再访问真实 Backrest Web/API 服务。

原题的 Root 目录备份中包含 `/root/scripts/config.json`。TryToPwn 在这个已有配置路径中增加 `audit_reference` 教学字段，不新增独立 Flag 文件。玩家登录 Backrest 后，使用真实 Repository 和 Plan 功能创建备份仓库与备份计划，对 `/root/scripts` 执行一次真实备份；随后通过快照列表选择该快照，调用 Restore，将所选内容恢复到临时目录，再通过 Backrest 签名下载 URL 下载恢复归档。

恢复结果中的 `config.json` 包含 `audit_reference` 字段。E2E 通过 Backrest 的 GetConfig、AddRepo、SetConfig、Backup、ListSnapshots、Restore、GetOperations 和 GetDownloadURL 等真实 Connect API 完成同一流程，并从签名下载的 TAR.GZ 中读取该配置值。备份范围仅限 `/root/scripts`，不会把最终 Root Flag 一起暴露。
<!-- TTP-WRITEUP:STAGE:END backrest-snapshot -->

<!-- TTP-WRITEUP:STAGE:BEGIN root -->
## Root — Backrest Run Command 与 Restic password-command

Backrest 以 Root 身份运行。完成备份服务认证后，玩家可以使用真实 Backrest Run Command 功能向 Restic 传递参数。Restic 的 `--password-command` 会执行指定的密码获取命令；该命令运行在 root-owned Backrest 进程上下文中。

TryToPwn 的独立 E2E 使用该真实功能读取 Root-only 的 `/root/root.txt`，通过攻击端回调接收结果，并验证执行身份为 UID 0，且 Flag 与当前版本 Manifest 完全一致。它不使用 `docker exec`、宿主机挂载、Docker socket 或测试专用后门。

Root Flag 保留原题路径。Backrest Snapshot 阶段和 Run Command 阶段是两个不同的学习目标：前者是通过备份恢复功能读取特定配置数据，后者才跨越到 Root 命令执行边界。
<!-- TTP-WRITEUP:STAGE:END root -->
