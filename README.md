# Story Branch · 短剧创作工作台 v0.7.1

SYE 6602 · AI-Driv Innov Sems & Projs

Story Branch 帮助小组把创作定位逐步写成前三集大纲和首集英文剧本。作者可以从同一版本试写不同分支。修改人物设定后，系统标出需要复核的下游文稿，保留原稿供对照。

项目曾在阿里云完成部署，服务器只租用了一个月。**本次课程评阅只需在本机运行。** 课程演示使用独立的 SQLite 数据库，首次安装依赖需要联网，查看和编辑内置样例无需 API Key。

## Local review · 课程评阅快速开始

**Windows** — Install Python 3.12 or 3.13, extract the source ZIP to a writable folder and double-click **`start_local.cmd`**. Keep the terminal open. The script prepares a virtual environment, installs dependencies and opens [the local login page](http://127.0.0.1:8767/login). Click **登录工作台** to sign in with the prefilled demo account.

**在 Windows 上**，安装 Python 3.12 或 3.13，完整解压源码包后双击 `start_local.cmd`。第一次启动请等依赖安装完成，保持终端窗口开启。浏览器未自动打开时，手动访问 <http://127.0.0.1:8767/login>。登录页会自动填好演示账号，直接点击「登录工作台」。用完后在终端按 `Ctrl+C` 停止。

| Local demo account / 演示账号 | Public sample password / 演示口令 | Role / 权限 |
|---|---|---|
| `reviewer` | `StoryBranch-Demo` | Administrator · 可查看模型设置 |
| `writer` | `StoryBranch-Demo` | Member · 可编辑项目，无模型设置权限 |

These public examples work only in the local review database. No team credentials, previous projects or API keys are included. The team rented a cloud server for one month during development. This submission runs locally.

### What to check · 建议检查路径

1. **Open The Signature** in the left sidebar. The main branch has six confirmed stages. Select **首集剧本** for the English script and Chinese synopsis.
2. **Switch to 先查条款 · 待检查**. Maya now checks the terms before confronting Alex. The outline, scene plan and script show **待检查** (needs review). Switch back to **主线** to compare the original.
3. **Try a revision.** Choose **＋ 分支**, name the new branch, edit **人物与关系** and select **保存为新版本**. Refresh to check persistence. **导出整条路线** downloads the selected route as Markdown.

内置的《The Signature》由固定样例构成。主线六阶段均已确认，分支修改了 Maya 的应对方式，可观察后三个阶段的「待检查」标记。此样例用于复现流程。实际创作案例与模型效果请结合录屏和报告评估。要对比权限，可在另一浏览器或隐私窗口用 `writer` 登录同一演示地址。

### Manual startup · 手动启动

在包含 `requirements.txt` 和 `studio` 的项目根目录执行。Windows 已双击成功的用户可跳过。

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m studio.review --open
```

**macOS / Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m studio.review --open
```

Run only the last command on later visits. To change the port, append `--port 8768` to the last command. To start without opening a browser, omit `--open` or run `.\start_local.cmd --no-open` on Windows. The demo saves edits in `data/review.db`. Restarting keeps your changes. For a fresh copy, extract the ZIP into a new folder.

下次只需执行最后一行或再次双击启动脚本。演示只监听本机地址，使用独立的 `data/review.db`，不会读取小组库或继承环境中的 DeepSeek 密钥。若需使用真实模型，请在演示管理员的「模型设置」中自行配置，发送请求可能计费，重启后恢复样例模式。

## 小组成员的本地项目

**课程评阅跳过本节。** 组员在本机处理原有项目时使用 `data/projects.db` 和下列五个固定账号。演示库的两个账号无法登录小组库。独立安装的数据不会自动同步。

| 姓名 | 账号 | 角色 |
|---|---|---|
| PENG Ao | `peng_ao` | 管理员 |
| LYU Xingzhi | `lyu_xingzhi` | 成员 |
| XU Xiaodong | `xu_xiaodong` | 成员 |
| WANG Sikai | `wang_sikai` | 成员 |
| ZHAO Zhe | `zhao_zhe` | 成员 |

**已有小组库**可直接启动。用对应的固定密码登录 <http://127.0.0.1:8766/login>。普通启动和重启不会更改密码。

```powershell
.\.venv\Scripts\python.exe -m uvicorn studio.main:app --host 127.0.0.1 --port 8766
```

**第一次建立小组库**时，管理员在安装依赖后将私下保管的 UTF-8 文件 `team-credentials.json` 放在数据库同目录（默认 `data/`），再执行下列命令，随后按上方命令启动。文件是一个 JSON 对象，键为表中的五个完整账号，值为各自固定密码，长度为 12–128 个字符。该文件不随源码交付。设置了 `STUDIO_DB_PATH` 时，请使用该路径对应的数据库目录。

```powershell
.\.venv\Scripts\python.exe -m studio.bootstrap
```

**从旧的随机密码迁移或管理员修改密码**时，先保存稿件，停止小组服务，核对私有配置并备份。确认备份成功后才执行第二条命令。

```powershell
.\.venv\Scripts\python.exe -m studio.backup
.\.venv\Scripts\python.exe -m studio.bootstrap --sync
```

初始化只添加缺失成员，遇到与现有账号不符的配置会停止。显式同步保留用户 ID、作者记录和项目关系，更改密码或角色的账号需重新登录。旧的 `initial-credentials-*.txt` 在改密后失效。数据库只保存加盐的 scrypt 密码哈希。私有配置、数据库、备份及 API Key 均不得随源码提交。

## 六阶段使用方法（v0.7）

**创作定位 → 故事立意 → 人物与关系 → 前三集大纲 → 首集分场 → 首集剧本**。审阅、修改、分支与对照贯穿所有阶段。

1. 新建项目，按“创作定位”的四个二级标题填写。右侧“本阶段交付要求”显示职责、边界与缺失项；可补入缺失标题，再整理并保存内容。
2. 点击“检查完成 · 确认本阶段”。未完成的草稿可以保存；确认时会检查必填段落及上游状态。结构通过不等于质量合格。
3. 进入“故事立意”生成三个候选。点击“选定 / 修改故事立意”，复制并整理一个方向的身份、目标、冲突与代价，保存后再确认。后续只引用人工选定的内容，三个候选仍保留。
4. 依次生成人物与关系、前三集大纲、首集分场并确认。分场只拆解第一集，用 `### 场景1` 等标题列出目标、行动与变化；最后才写首集英文剧本和中文梗概。
5. 任意阶段选择“只审阅，不改稿”可取得意见；审阅只追加回复，不修改稿件或确认状态。右侧可展开“本路线各阶段审阅记录”。实际修改请在对应阶段操作。
6. 从任意版本创建分支，继承整条路线。改选立意或修改上游后，下游出现“待检查”；由人决定重新生成或检查后确认沿用。修改候选原稿会清除当前选定立意，需重新选择。
7. 提示词库默认只显示本阶段适用模板；另存小组模板时可指定阶段。自由提示词仍受阶段职责限制。
8. 导出整条路线包含六阶段成果、状态、人工选定立意、本路线审阅记录及旧版历史材料。右侧对照仍为全文阅读，不提供自动合并。

更新前建议运行 `.\.venv\Scripts\python.exe -m studio.backup`。停止旧服务，更新源码后按原命令启动并刷新浏览器；无需重置账号或删除数据库。

旧六阶段数据采用读取时兼容转换：原文本与数据库历史版本不重写，旧审阅可在“历史审阅 · 只读”查看；新增分场为空，旧确认状态在新流程下需重新检查，避免自动将旧材料当作满足新约定。更早的未分类稿仍保留在历史稿件区。完整说明见 [WORKFLOW_V07.md](WORKFLOW_V07.md)。

样例模式提供固定阶段样本，只验证操作流程。其剧情不会随人工改选自动变化，不能用来判断真实写作效果。

## 已实现

- 登录、退出、12 小时会话、密码哈希、服务端会话摘要、登录尝试限制。
- 共享项目与逐项目成员检查，普通成员不能修改模型连接。
- 内置/自定义提示词、对话生成、人工编辑、Markdown 导出。
- 不可覆盖的版本，记录作者、提示词和模型来源。
- 从历史版本创建分支，查看另一版本全文。
- 人工保存冲突保留编辑内容，支持另存分支；AI 生成期间发生冲突，结果自动保留为分支。
- 标签页内草稿恢复（sessionStorage；退出登录会清除），不等同于服务端自动保存。
- 首次升级旧数据库时自动创建 `.pre-v03-*.db` 备份；旧版本标为“历史记录”。旧版流程数据保留，但旧接口已停用。

## 写作方法与任务模式

在五项通用编剧方法基础上，新增海外文化定位、短剧立意、分集悬念、短集分场与英文文化适配模块。来源为两个 MIT 开源项目，已记录许可证与文件 SHA；按阶段加载，避免把所有规则混入每次请求。页面可查看来源。

本轮任务支持创作/修改、只讨论、只审阅、英文对白润色。只讨论和只审阅由服务端保持原稿。每轮记录规则版本和来源，方便复盘。

详见 [WRITING_SKILLS.md](WRITING_SKILLS.md)，包含开源筛选、适配边界和对照试写命令。写作质量提升仍需独立评估。

## 在本机使用 DeepSeek（可选）

使用当前数据库的管理员登录，打开「模型设置」，切换到 DeepSeek，填写自己账户可用的模型名和 API Key。先用一个简短任务确认能生成并保存新版本。只有发送模型请求才会产生调用费用。页面配置只在当前进程有效。普通成员无需配置密钥。

小组工作台也可通过本机进程环境变量 `DEEPSEEK_API_KEY`、`DEEPSEEK_MODEL` 和 `DEEPSEEK_MAX_TOKENS` 配置，直接启动 Python 不会自动读取 `.env`。独立课程演示默认清空环境中的 API Key，使用固定样例。

模型上下文包含当前路线的定位、当前稿件、已确认上游成果、最近的本阶段请求和本轮要求。默认输出上限为 81920 token，需遵守所选模型实际限制。若模型返回截断或格式异常，原版本保留，可在切换项目或刷新前下载未通过校验的返回文本。

## 测试与数据保留

在项目根目录运行本地自动化测试。测试使用隔离数据库和模拟模型响应，无需 API Key。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

已保存的版本写入对应数据库。未保存的编辑只暂存在当前标签页。停止服务或切换账号前先保存。备份小组库运行 `python -m studio.backup`，备份演示库运行 `python -m studio.backup --source data/review.db`，均使用项目虚拟环境。备份保存在数据库旁的 `backups` 目录。

## 小组成员先看哪些文件

| 文件 | 主要内容 | 建议阅读者 |
|---|---|---|
| [README.md](README.md) | 本地演示、小组账号、安装与故障排查 | 所有人先看 |
| [TEAM_QUICKSTART.md](TEAM_QUICKSTART.md) | 按姓名分工、操作步骤与交付物 | 所有人 |
| [VALIDATION.md](VALIDATION.md) | 验收清单、问题记录和测试优先级 | 吕兴治、赵哲、彭奥 |
| [WRITING_SKILLS.md](WRITING_SKILLS.md) | 写作方法来源、提示词适配和对照试写 | 王司恺、吕兴治 |
| [ROADMAP.md](ROADMAP.md) | 项目范围、开发计划和历史排期 | 所有人，尤其PPT负责人 |
| [DEVELOPMENT.md](DEVELOPMENT.md) | 技术实现、开发与验证记录 | 彭奥、赵哲；整理技术汇报时参考 |

## Windows 安装与故障排查

### 1. 准备 Python 和项目文件

已有可用的 Python 3.12 或 3.13 时，直接检查版本并跳到第 2 步，不必重复安装。下面两种方式任选一种；本项目已在 Windows 的 Python 3.12.14 和 3.13.17 上验证。

**方式A：官网安装。** 从 [Python 官方 Windows 下载页](https://www.python.org/downloads/windows/) 下载适合电脑架构的安装包，新安装可选择 Python 3.13。安装时选择将 Python 加入 PATH。安装后完全关闭旧的 PowerShell、Windows Terminal 或 VS Code 终端，再重新打开检查：

```powershell
python --version
```

如果显示未找到命令或打开 Microsoft Store，先执行 `Get-Command python -All` 查看命令位置。指向 `Microsoft\WindowsApps` 时可能只是商店占位入口，并不说明 Python 已安装。若 `py -3.13 --version` 可用，可在下面创建环境时改用 `py -3.13 -m venv .venv`；使用3.12的成员替换版本号即可。`py` 是可选启动器，没有它也可以用 `python` 完成全部步骤。

如果 Python 已安装但旧终端尚未刷新 PATH，也可以直接调用已确认存在的解释器，例如默认用户目录的3.13：

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" --version
```

该路径只适用于安装在此目录的电脑，不要把它当成所有安装方式的固定路径。

**方式B：国内镜像完整运行时（可选）。** 官网下载慢，或EXE安装器受本机MSI问题阻碍时，可以使用下面的解压配置方式。本例固定为 **Windows x64 的 Python 3.13.17**，已在本项目验证；ARM电脑请使用方式A选择对应版本。

下载来源是 [华为云Python镜像](https://repo.huaweicloud.com/python/3.13.17/python-3.13.17-amd64.zip)，校验值来自 [Python官网发布清单](https://www.python.org/ftp/python/3.13.17/windows-3.13.17.json)。这是包含标准库、venv和pip的完整运行时，不是名称中带 `embeddable` 的精简包。

先在PowerShell下载并校验；出现报错就停止，完成后应显示“校验通过”：

```powershell
$pythonZip = Join-Path $env:TEMP 'story-branch-python-3.13.17-amd64.zip'
curl.exe --fail --location --retry 2 --output "$pythonZip" "https://repo.huaweicloud.com/python/3.13.17/python-3.13.17-amd64.zip"
if ($LASTEXITCODE -ne 0) { throw '下载未完成，请检查网络后重试' }
$expectedHash = 'b26ca4b4ee51e157836049934d2b8eabd55939be296f3130254251b6df96ec2f'
if ((Get-FileHash -LiteralPath $pythonZip -Algorithm SHA256).Hash -ne $expectedHash) { throw '校验失败，请勿使用此文件' }
Write-Output '校验通过'
```

在同一个PowerShell窗口中，解压到新的用户目录并检查签名和版本：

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

应显示 `Python 3.13.17`。这只设置当前终端的PATH；继续在同一个窗口完成第2、3步即可。若中途关闭窗口，在项目根目录用下面命令创建环境，再接第3步的依赖安装：

```powershell
& "$env:LOCALAPPDATA\Programs\Python\StoryBranch313\python.exe" -m venv .venv
```

这种方式不注册MSI卸载项，也不修改系统PATH或修复Windows安装器。后续启动使用项目 `.venv`；不要移动或删除它依赖的上述Python目录。镜像示例固定了版本和哈希，更换版本时要同时核对对应官网清单。

**获取项目文件**。使用本次提交的源码 ZIP，解压到可写目录。打开后应能看到 `start_local.cmd`、`README.md`、`requirements.txt` 和 `studio`。请勿直接在 ZIP 内运行。

### 2. 在正确目录打开 PowerShell

如果使用 ZIP，在资源管理器打开上述项目文件夹，在地址栏输入 `powershell` 并回车。执行：

```powershell
Get-Location
Test-Path .\requirements.txt
```

第二条应显示 `True`；如果为 `False`，说明尚未进入项目根目录。

### 3. 创建环境并安装依赖

逐行执行，上一条成功后再执行下一条：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

这里始终直接调用虚拟环境的 Python，不需要执行激活脚本，也不需要修改 PowerShell 执行策略。安装依赖需要联网。出现红色报错时先保留完整错误信息，不要继续后续步骤。

**依赖安装的可选方式：清华镜像。** 完成环境创建后，如果默认下载源速度慢或超时，可用下面命令替代上面的 `pip install` 命令。两种来源任选一种即可，不需要都安装一次；这仅对当前命令生效，不修改电脑的全局pip配置：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt --index-url https://pypi.tuna.tsinghua.edu.cn/simple --timeout 30 --retries 2
.\.venv\Scripts\python.exe -m pip check
```

最后应显示 `No broken requirements found.`。Python安装包本身如从镜像下载，应核对对应版本在官网公布的校验值和数字签名；它与上面的依赖镜像是两回事。

### 4. 运行本地演示

```powershell
.\.venv\Scripts\python.exe -m studio.review --open
```

保留该终端窗口。默认入口为 <http://127.0.0.1:8767/login>。按 `Ctrl+C` 停止。

### 常见问题

| 现象 | 处理 |
|---|---|
| 找不到 requirements.txt 或 studio | 检查第2步，终端必须位于项目根目录 |
| 找不到 .venv 中的 python.exe | 第3步环境创建尚未成功，查看其报错 |
| python 打开商店，或安装后仍找不到命令 | 完全退出终端应用再打开；执行 `Get-Command python -All` 检查路径，必要时用实际解释器的完整路径创建环境 |
| Python安装器报0x80070003 | 保存安装日志，定位找不到的目录或缓存包；这是安装器问题，需要单独处理，反复安装项目依赖无法修复 |
| 安装依赖超时 | 检查网络，重试依赖安装；把完整报错交给技术同学 |
| 端口占用 / WinError 10048 | 演示启动命令末尾添加 `--port 8768`，访问 http://127.0.0.1:8768/login |
| 浏览器无法连接 | 确认服务终端仍运行、地址和端口一致，不要只双击HTML文件 |
| 账号或密码错误 | 8767 使用演示账号，8766 使用五人小组账号。检查浏览器是否自动填入旧密码 |
| 登录次数过多 | 等待15分钟，核对密码后再试 |
| 没有“模型设置”按钮 | 普通成员不显示，需管理员账号 |
| 模型401 / 402 / 429 | 分别检查密钥、账户余额、请求频率；不把密钥贴进问题截图 |
| 一直提示样例 | 检查模型设置是否切换并保存；服务重启后界面配置会丢失 |
| 下游不能生成 | 先保存并确认前序阶段；“待检查”需要人工核对后确认或重生成 |
| 另一位成员看不到项目 | 确认是否访问同一个服务；各自本机运行时数据不共享 |

macOS/Linux成员可在项目目录用 `python3 -m venv .venv` 创建环境，再将上面的 `.\.venv\Scripts\python.exe` 替换为 `.venv/bin/python`；其余模块名和端口不变。当前浏览器验收主要在Windows完成，其他系统需由使用者实际验证。
