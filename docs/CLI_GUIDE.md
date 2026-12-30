# 完整安装与 CLI 命令手册

[English](CLI_GUIDE.en.md) · [返回中文主页](../README.md) · [排错与边界指南](TROUBLESHOOTING.md)

`AI Apple Planner` 的命令行工具完全基于 **Python 3.10+ 标准库**，零第三方依赖（无需 `pip install`）。所有命令在仓库根目录通过 `python -m planner.cli <子命令>` 执行，且均要求显式传入队列文件路径，不会自动扫描或覆盖其他 JSON 文件。

---

## 0. 完整首次配置步骤（手动 / AI 助手照此执行）

前置要求：**Python 3.10+**、已登录的 [GitHub CLI (`gh`)](https://cli.github.com/)（或已配置 `GH_TOKEN` / `GITHUB_TOKEN` 环境变量）。

### 第 1 步：生成初始队列并创建私有（Secret）Gist

```powershell
# 1. 在本地生成合法的初始队列文件（PowerShell / macOS / Linux 通用）
python -m planner.cli demo --out ai-apple-planner.json

# 2. 创建私有 Gist（不加 --public 默认即为 Secret Gist）
gh gist create ai-apple-planner.json -d "AI Apple Planner queue"
```

创建完成后，从返回的 Gist URL 末尾提取 `<GIST_ID>`。

### 第 2 步：配置环境变量 `AI_APPLE_PLANNER_GIST_ID`

```powershell
# Windows PowerShell（当前会话；如需持久生效可用 [Environment]::SetEnvironmentVariable）
$env:AI_APPLE_PLANNER_GIST_ID = "<你的 GIST_ID>"

# macOS / Linux（当前会话；如需持久生效可写入 ~/.zshrc 或 ~/.bashrc）
export AI_APPLE_PLANNER_GIST_ID="<你的 GIST_ID>"
```

### 第 3 步：拼出不含 commit hash 的固定 raw 直链（发给用户填入 iPhone 快捷指令）

```text
https://gist.githubusercontent.com/<你的GitHub用户名>/<你的GIST_ID>/raw/ai-apple-planner.json
```

> **关键提醒**：绝对不要包含 `/raw/<40位commit hash>/` 这一段，否则 iPhone 快捷指令永远只会拉取旧版本。

### 第 4 步：写入首条测试日程与提醒并同步

```powershell
python -m planner.cli add-event --queue ai-apple-planner.json --title "项目周会" --start "2027-01-15 14:00" --end "2027-01-15 15:00"
python -m planner.cli add-reminder --queue ai-apple-planner.json --title "会前确认议程" --due "2027-01-15 13:30"
python -m planner.cli publish-gist ai-apple-planner.json
```

完成后，提示用户在 iPhone 快捷指令中填入上述固定 raw 直链、专用日历名、专用提醒列表名与默认 `ap`，运行快捷指令即可看到测试条目。

---

## 1. 给 AI 助手的详细 CLI 调用规范

当你（AI 助手）替用户管理 Apple 日历与提醒事项时，请严格遵循以下规则：

- **队列文件**：默认使用用户本地的 `ai-apple-planner.json`（环境变量 `AI_APPLE_PLANNER_GIST_ID` 需指向目标 Secret Gist）。
- **时间格式**：所有 `--start`、`--end`、`--due` 必须使用本地无时区格式 `YYYY-MM-DD HH:MM`（例如 `2027-01-15 14:00`）。
- **自定义容器名**：若用户使用了非默认的 Apple 日历名或提醒列表名，务必显式传入 `--calendar "<日历名>"` 或 `--list "<提醒列表名>"`（默认值分别为 `Planner Calendar` 和 `Planner Reminders`）。
- **ID 管理**：新增时无需手填 `--id`，工具会自动生成全局唯一 ID；改期与删除时，先读取队列 JSON 确认目标 `id` 再操作。
- **发布时机**：仅在队列修改完成并核对无误后，再执行 `publish-gist`。

```powershell
# 新增日程（--end 省略时默认 +60 分钟）
python -m planner.cli add-event --queue ai-apple-planner.json --title "<标题>" --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM" [--notes "<备注>"] [--calendar "<专用日历名>"]

# 新增提醒
python -m planner.cli add-reminder --queue ai-apple-planner.json --title "<标题>" --due "YYYY-MM-DD HH:MM" [--notes "<备注>"] [--list "<专用提醒列表名>"]

# 日程改期（保留原 ID）
python -m planner.cli reschedule-event --queue ai-apple-planner.json --id "<ID>" --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM"

# 提醒改期（保留原 ID）
python -m planner.cli reschedule-reminder --queue ai-apple-planner.json --id "<ID>" --due "YYYY-MM-DD HH:MM"

# 定向删除（写入墓碑标记，--kind 取 calendar 或 reminder）
python -m planner.cli remove --queue ai-apple-planner.json --kind calendar --id "<ID>"
python -m planner.cli remove --queue ai-apple-planner.json --kind reminder --id "<ID>"

# 推送到私有 Gist
python -m planner.cli publish-gist ai-apple-planner.json
```

---

## 2. 日程与提醒子命令参数详解

### 新增日程（`add-event`）

```powershell
python -m planner.cli add-event --queue planner-queue.json --title "项目周会" --start "2027-01-15 14:00" --end "2027-01-15 15:00" --notes "带评审材料" --calendar "Planner Calendar"
```

| 参数 | 必填 | 默认值 | 说明 |
| --- | :---: | --- | --- |
| `--queue` | 是 | — | 本地队列 JSON 路径（不存在时自动新建） |
| `--title` | 是 | — | 日程标题（不可为空） |
| `--start` | 是 | — | 开始时间，本地无时区格式 `YYYY-MM-DD HH:MM` |
| `--end` | 否 | 开始时间 +60 分钟 | 结束时间，必须晚于 `--start` |
| `--notes` | 否 | `""` | 备注正文（系统会自动追加 `[gg-id:...]` 与 `[gg-ver:...]` 标记） |
| `--calendar` | 否 | `Planner Calendar` | 专用 Apple 日历名称 |
| `--source` | 否 | `ap` | 来源标识，须匹配 `[a-z][a-z0-9_-]{0,31}` |
| `--id` | 否 | 自动生成 | 自定义 ID，若手填须以 `<source>-cal-` 开头 |

### 新增提醒（`add-reminder`）

```powershell
python -m planner.cli add-reminder --queue planner-queue.json --title "会前确认议程" --due "2027-01-15 13:30" --notes "检查投影仪" --list "Planner Reminders"
```

| 参数 | 必填 | 默认值 | 说明 |
| --- | :---: | --- | --- |
| `--queue` | 是 | — | 本地队列 JSON 路径 |
| `--title` | 是 | — | 提醒标题（不可为空） |
| `--due` | 是 | — | 到期时间，本地无时区格式 `YYYY-MM-DD HH:MM` |
| `--notes` | 否 | `""` | 备注正文 |
| `--list` | 否 | `Planner Reminders` | 专用 Apple 提醒列表名称 |
| `--source` | 否 | `ap` | 来源标识 |
| `--id` | 否 | 自动生成 | 自定义 ID，若手填须以 `<source>-rem-` 开头 |

### 日程改期（`reschedule-event`）与提醒改期（`reschedule-reminder`）

改期会**保留原 ID** 并重新计算 `rev` 与 `ver_tag`，避免在手机端产生重复条目：

```powershell
# 日程改期（--end 可选，省略时默认 +60 分钟）
python -m planner.cli reschedule-event --queue planner-queue.json --id ap-cal-demo01 --start "2027-01-16 14:00" --end "2027-01-16 15:00"

# 提醒改期
python -m planner.cli reschedule-reminder --queue planner-queue.json --id ap-rem-demo01 --due "2027-01-16 13:30"
```

### 定向删除（`remove`）

从活动列表中移除指定 ID，并写入带 `source`、目标容器名和 `id_tag` 的墓碑记录，供 iPhone 快捷指令定向删除：

```powershell
# 删除日程或提醒（--kind 取 calendar 或 reminder）
python -m planner.cli remove --queue planner-queue.json --kind calendar --id ap-cal-demo01
python -m planner.cli remove --queue planner-queue.json --kind reminder --id ap-rem-demo01
```

> **提示**：队列内容确有变化时才会刷新 `updated_at`；重复写入完全相同的内容不会伪更新时间戳。

---

## 3. Gist 同步命令（显式网络操作）

仅 `fetch-gist` 和 `publish-gist` 会访问网络，离线流程不会调用它们。

### 环境变量

| 变量名 | 必填 | 说明 |
| --- | :---: | --- |
| `AI_APPLE_PLANNER_GIST_ID` | 是 | 目标私有 Gist 的 ID |
| `GH_TOKEN` / `GITHUB_TOKEN` | 否 | GitHub 访问令牌；未设置时自动回退调用 `gh auth token` |
| `AI_APPLE_PLANNER_API_BASE` | 否 | 自定义 API 基址，默认 `https://api.github.com` |

### 拉取与推送

```powershell
# 从私有 Gist 下载 ai-apple-planner.json 并校验后保存到本地
python -m planner.cli fetch-gist --out ai-apple-planner.json

# 严格校验本地队列并推送到私有 Gist 的 ai-apple-planner.json
python -m planner.cli publish-gist ai-apple-planner.json
```

> **注意**：普通本地读取（`load_queue`）会将空 `updated_at` 自动迁移为当前本地时间；`publish-gist` 会对原始 JSON 做严格校验，直接拒绝空 `updated_at`。

---

## 4. 本地离线体验与自动化测试

### 离线样例、校验与设备模拟

`demo` 生成完全虚构的示例数据；`validate` 检查 schema v2 完整性；`simulate` 在本地 JSON 状态文件上模拟设备同步（不联网、不调用 Apple 应用）：

```powershell
# Windows PowerShell 示例（macOS/Linux 可将路径替换为 /tmp/...）
$fixture = Join-Path $env:TEMP 'ai-apple-planner-fixture.json'
$state   = Join-Path $env:TEMP 'ai-apple-planner-device-state.json'

python -m planner.cli demo --out $fixture
python -m planner.cli validate $fixture
python -m planner.cli simulate $fixture --state $state
python -m planner.cli simulate $fixture --state $state
```

### 双编码单元测试

在仓库根目录运行默认编码与 UTF-8 模式的全部单元测试：

```powershell
python -m unittest discover -s tests -v
python -X utf8 -m unittest discover -s tests -v
```

测试覆盖新增、重复运行防重、跨日改期、两类定向删除、无关项目保护、错误输入拦截及 Gist 传输重试逻辑。

---

## 5. Schema v2 协议摘要

完整样例见 [examples/protocol-v2.example.json](../examples/protocol-v2.example.json)，顶层字段如下：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `schema_version` | `int` | 固定为 `2` |
| `updated_at` | `string` | 本地无时区时间 `YYYY-MM-DD HH:MM`，用作 ±366 天事件窗口锚点 |
| `calendar_events` | `array` | 活动日程列表；每项含 `id`、`rev`、`id_tag`、`ver_tag`、`title`、`start`、`end`、`calendar`、`notes`、`source` |
| `reminders` | `array` | 活动提醒列表；每项含 `id`、`rev`、`id_tag`、`ver_tag`、`title`、`due`、`list`、`notes`、`source` |
| `deleted_calendar_events` | `array` | 日程删除墓碑；每项含 `id`、`id_tag`、`calendar`、`deleted_at`、`source` |
| `deleted_reminders` | `array` | 提醒删除墓碑；每项含 `id`、`id_tag`、`list`、`deleted_at`、`source` |

**核心校验约束**：
- 四个数组中的所有 `id` 必须全局唯一；
- ID 前缀必须严格匹配 `<source>-cal-` 或 `<source>-rem-`；
- 每条活动日程的 `start` 必须在 `updated_at` 前后 **366 天**内，且 `end > start`；
- `notes` 末尾会自动携带 `[gg-id:<id>] [gg-ver:<id>:<rev>]` 供快捷指令精确识别。
