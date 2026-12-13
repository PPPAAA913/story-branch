# Story Branch · 海外短剧创作工作台

这是 SYE 6602 课程的小组项目。编剧从一个想法出发，逐步确定故事方向、人物关系和前三集大纲，最后写出首集英文剧本和中文梗概。小组可以从同一稿件尝试不同分支。上游设定改动后，工作台会标出需要复核的下游文稿，并保留原版本供对照。

项目曾部署在阿里云，服务器租期为一个月。**本次课程评阅统一在本机运行。** 初次安装依赖需要联网，之后查看样例、编辑、分支对比和导出都可以离线完成。

[在 GitHub 查看源码](https://github.com/PPPAAA913/story-branch) · [下载主分支压缩包](https://github.com/PPPAAA913/story-branch/archive/refs/heads/main.zip)

## 首次启动与登录

评阅包保留五位成员的用户名和权限，密码由评阅人在自己的电脑上生成。课程提交文件不含小组密码、数据库或 API 密钥。请按下面的步骤在本机生成账号表，无需向小组索取密码。

1. 在 Windows 上安装 Python 3.12 或 3.13。将源码完整解压到有写入权限的文件夹。
2. 在含有 `start_local.cmd` 的目录打开终端，运行 `python prepare_accounts.py`。如果使用 Python 启动器，也可以运行 `py -3 prepare_accounts.py`。程序会在本机生成 `Story_Branch_Accounts.txt`，每行依次为姓名、用户名、密码、权限。请勿共享生成的文件。已有账号表、配置或数据库时，脚本会停止，不会覆盖已有内容。
3. 双击 `start_local.cmd`，等待程序创建运行环境、安装依赖并打开登录页。使用期间请保持终端窗口开启。如果浏览器没有自动打开，访问 <http://127.0.0.1:8766/login>。
4. 打开账号表，任选一位成员，复制同一行的账号和密码，点击「登录工作台」。如需检查模型设置，请用管理员 `peng_ao` 登录。

首次启动成功后，可以把账号表移到安全位置。以后在同一文件夹中双击 `start_local.cmd`，仍用原账号和密码登录。结束前先保存稿件，再在终端按 `Ctrl+C` 停止服务。

### 五位成员的权限

| 姓名 | 账号 | 角色 |
|---|---|---|
| PENG Ao | `peng_ao` | 管理员 |
| LYU Xingzhi | `lyu_xingzhi` | 成员 |
| XU Xiaodong | `xu_xiaodong` | 成员 |
| WANG Sikai | `wang_sikai` | 成员 |
| ZHAO Zhe | `zhao_zhe` | 成员 |

五位成员都能创建项目、编辑稿件、管理分支和导出成果。只有管理员可以修改模型设置。若要同时检查两种权限，可在浏览器普通窗口和隐私窗口分别登录管理员和一位普通成员。

## 建议评阅步骤

新安装会自动创建《The Signature · 六阶段样例》。已有小组数据库会保留原项目和账号，不会重复添加样例。

1. **查看完整成果。** 在左侧打开样例，选择「主线」。确认六个阶段均已完成，再打开「首集剧本」阅读英文剧本和中文梗概。
2. **对比故事分支。** 切换到「先查条款 · 待检查」，查看「人物与关系」。主角遇到压力时改为先核对协议，再决定是否当面对质。前三集大纲、首集分场和首集剧本随之标为「待检查」。回到主线，原来的稿件和确认状态仍然保留。
3. **验证版本保存。** 在主线上点击「＋ 分支」，给新分支命名。修改人物设定，点击「保存为新版本」。刷新页面后重新打开该分支，在「版本对照 / 生成记录」中查看修改前后的内容。
4. **导出成果。** 点击「导出整条路线」，检查下载的 Markdown 文件是否包含当前分支的六阶段文稿和审阅记录。

内置样例使用固定文本，方便复现流程。要判断模型的实际写作效果，请结合真实生成记录、录屏和报告。

## 从头创作一部短剧

| 阶段 | 本阶段完成的工作 |
|---|---|
| 1. 创作定位 | 新建项目，按页面提示填写四个部分。右侧「本阶段交付要求」会列出缺失项。 |
| 2. 故事立意 | 比较三个候选方向，点击「选定 / 修改故事立意」，写明主角身份、目标、冲突与代价。后续只使用选定的方向。 |
| 3. 人物与关系 | 明确人物动机、相互关系、各自掌握的信息和压力下的选择。 |
| 4. 前三集大纲 | 规划每集的冲突、关键变化和结尾悬念。 |
| 5. 首集分场 | 用 `### 场景1` 等标题拆解首集，逐场写清目标、行动和变化。 |
| 6. 首集剧本 | 依据已确认的分场写出英文剧本，附中文梗概。 |

每个阶段先保存，再点击「检查完成 · 确认本阶段」。可以先保存未完成的草稿。确认时系统会检查必要段落和前序阶段状态，内容质量由作者判断。修改立意候选稿后需要重新选定方向。遇到「待检查」时，作者可以核对后确认沿用，也可以重新生成。

- **写作辅助**　提示词库按阶段筛选模板，支持另存小组模板。「只讨论」和「只审阅」保留原稿。「英文对白润色」用于首集剧本。
- **版本管理**　每次保存都新增一个版本，留下作者和生成记录。可从历史版本创建分支，人工选择要保留的内容。
- **多人协作**　两人编辑同一版本时，后保存的一方可以把冲突草稿另存为分支。生成期间如果他人已更新，系统会把生成结果保存到新分支。不同电脑各自启动时，数据互相独立。

## 按需启用模型

默认使用固定样例。若需生成新内容，请用 `peng_ao` 登录，在「模型设置」中选择 DeepSeek，填入可用的模型名称和自己的接口密钥。建议先用一个简短请求，确认返回内容可以保存为新版本。实际调用可能产生费用。

本地启动脚本不会使用系统中已有的模型密钥。页面填写的密钥仅在当前服务进程中有效，重启后需重新配置。请勿将密钥写入账号表、源码或截图。

模型会参考当前稿件、已确认的上游成果、本阶段近期请求和本轮要求。默认输出上限为 81,920 个词元，实际长度还受所选模型限制。遇到返回截断或格式不完整时，旧版本仍会保留。如果页面提供下载选项，请在刷新或切换项目前先保存返回文本。

## 手动启动

以下命令均在包含 `start_local.cmd` 和 `requirements.txt` 的项目目录中运行。首次启动前在该目录执行一次账号生成命令，Windows 使用 `python prepare_accounts.py`，macOS 或 Linux 使用 `python3 prepare_accounts.py`。已成功双击启动的用户可以跳过本节。

### 在 Windows 上运行

在项目文件夹的地址栏输入 `powershell` 并回车。按顺序执行以下命令。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m studio.review --open
```

### 在 macOS 或 Linux 上运行

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m studio.review --open
```

创建环境和安装依赖只需在首次运行时执行。默认使用同一个本地地址 <http://127.0.0.1:8766/login>。本次主要在 Windows 上验证。

## 安装与常见问题

| 遇到的情况 | 处理方法 |
|---|---|
| 找不到账号表 | 确认 `Story_Branch_Accounts.txt` 和 `start_local.cmd` 在同一层。检查是否多了 `(1)` 或重复的 `.txt` 后缀。全新安装先运行 `python prepare_accounts.py`。已有数据库时请勿删除或重置数据。 |
| 账号或密码错误 | 清除浏览器自动填入的旧内容。复制账号和密码时，避开两侧的空格和竖线。连续失败次数过多时，请等待 15 分钟再试。 |
| 没有「模型设置」 | 退出后使用管理员账号 `peng_ao` 登录。 |
| 找不到 Python，或输入命令后打开应用商店 | 重新打开终端，执行 `Get-Command python -All` 检查路径。如可用，将创建环境的命令换为 `py -3.13 -m venv .venv`。 |
| 找不到依赖文件 | 在终端执行 `Test-Path .\requirements.txt`，结果应为 `True`。否则请进入解压后的项目文件夹。 |
| 浏览器无法连接 | 检查服务终端是否仍在运行。若端口被占用，在手动启动的最后一条命令末尾加 `--port 8768`，然后访问 <http://127.0.0.1:8768/login>。 |
| 模型返回 401、402 或 429 | 分别检查密钥、账户余额或请求频率。 |
| 无法继续生成 | 检查前序阶段是否已保存和确认，或是否有内容仍为「待检查」。 |

### 下载依赖较慢时使用清华镜像

在 Windows 上创建虚拟环境后，可以用以下命令安装并检查依赖。镜像设置只对这次安装生效。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt --index-url https://pypi.tuna.tsinghua.edu.cn/simple --timeout 30 --retries 2
.\.venv\Scripts\python.exe -m pip check
```

### 安装 Python 或使用国内镜像

优先从 [Python 官方下载页](https://www.python.org/downloads/windows/) 安装，勾选将 Python 加入环境变量的选项。重新打开终端，用 `python --version` 检查版本。

若官网下载较慢或安装程序报错，可在 Windows x64 上使用[华为云镜像](https://repo.huaweicloud.com/python/3.13.17/python-3.13.17-amd64.zip)提供的 Python 3.13.17 完整运行环境。下列命令按[官方发布清单](https://www.python.org/ftp/python/3.13.17/windows-3.13.17.json)核对文件。校验或签名检查失败时请停止操作。

```powershell
$pythonZip = Join-Path $env:TEMP 'story-branch-python-3.13.17-amd64.zip'
curl.exe --fail --location --retry 2 --output "$pythonZip" "https://repo.huaweicloud.com/python/3.13.17/python-3.13.17-amd64.zip"
if ($LASTEXITCODE -ne 0) { throw '下载未完成，请检查网络后重试' }
$expectedHash = 'b26ca4b4ee51e157836049934d2b8eabd55939be296f3130254251b6df96ec2f'
if ((Get-FileHash -LiteralPath $pythonZip -Algorithm SHA256).Hash -ne $expectedHash) { throw '校验失败，请勿使用此文件' }
Write-Output '校验通过'
```

校验通过后，在同一终端继续解压并检查签名和版本。

```powershell
$pythonDir = Join-Path $env:LOCALAPPDATA 'Programs\Python\StoryBranch313'
if (Test-Path -LiteralPath $pythonDir) { throw '目标目录已存在，请先确认是否已有可用Python，不要覆盖' }
Expand-Archive -LiteralPath $pythonZip -DestinationPath $pythonDir
$pythonExe = Join-Path $pythonDir 'python.exe'
$signature = Get-AuthenticodeSignature -LiteralPath $pythonExe
if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'O=Python Software Foundation') { throw '签名检查未通过，请停止并联系技术同学' }
& $pythonExe --version
$env:Path = "$pythonDir;$env:Path"
python --version
```

这只更新当前终端的环境变量。请在同一终端进入项目目录，按前面的手动启动步骤创建虚拟环境、安装依赖并运行。后续请保留解压得到的 Python 目录。

## 本地数据、备份和测试

已保存的版本存放在 `data/projects.db`。未保存的草稿只暂存在当前浏览器标签页。更新代码或调整账号前，先保存稿件并停止服务，再运行备份命令。备份位于 `data/backups/`。

```powershell
.\.venv\Scripts\python.exe -m studio.backup
```

**已有小组数据库的维护。** 正常启动不会修改密码。只有管理员需要迁移或重置密码时，才在备份后执行 `.\.venv\Scripts\python.exe -m studio.bootstrap --sync`。如已有小组私有配置 `data/team-credentials.json`，程序优先读取该文件，否则读取项目根目录中的成员账号表。同步会保留用户编号、作品和项目关系，已改密的账号需要重新登录。

**自动化测试。** 在项目目录执行以下命令。测试使用独立的临时数据库和模拟响应，不需要真实账号表或模型密钥。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## 复现课程五项测试

安装上述依赖后在项目目录执行：

```powershell
.\.venv\Scripts\python.exe verify_cases.py .
```

此命令使用临时数据库和本机测试会话，依次检查正常输入、空文稿、不支持的操作、模拟超时和新进程读回。第五项使用固定样例验证数据传递，不产生实际模型费用。测试不需要生成账号表。

视频中的《最后一班》是小组使用 DeepSeek 及人工编辑完成的实际案例。examples 文件夹内提供主线 V24 和备选分支 V26 的只读 Markdown 导出，供对照。全新安装自带的《The Signature》用于复现操作。

## 项目文档

- [五人操作指南](TEAM_QUICKSTART.md) 列出各成员分工和交付内容。
- [六阶段创作流程](WORKFLOW_V07.md) 说明阶段边界、确认条件和旧项目兼容方式。
- [写作方法与提示词](WRITING_SKILLS.md) 介绍方法来源和对照试写步骤。
- [本地验收清单](VALIDATION.md) 列出测试场景与预期结果。
- [项目计划](ROADMAP.md) 和 [开发记录](DEVELOPMENT.md) 记录项目范围和主要版本变化。
