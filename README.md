<div align="center">

<img src="assets/hero-banner-zh.svg" alt="AI Apple Planner 首屏主视觉：本地 AI 与 CLI 安全同步到 Apple 日历和提醒事项" width="100%" />

<p>
  <strong>简体中文</strong> / <a href="README.en.md">English</a>
  &nbsp;·&nbsp;
  <a href="#5-分钟快速上手">快速上手</a>
  &nbsp;·&nbsp;
  <a href="#工作原理">工作原理</a>
  &nbsp;·&nbsp;
  <a href="#让-ai-直接帮你排日程">AI 排日程</a>
  &nbsp;·&nbsp;
  <a href="#边界与安全">边界与安全</a>
  &nbsp;·&nbsp;
  <a href="#文档索引与开源协议">文档索引</a>
</p>

<p>
  <code>MIT License</code> · <code>v0.1.1</code> · <code>Python 3.10+ Stdlib</code> · <code>Apple Shortcuts</code> · <code>Orca Ready</code>
</p>

</div>

# AI Apple Planner

> **让本地 AI 助手或终端命令，安全、幂等地同步到你的 Apple 日历与提醒事项。**  
> 无需交出 Apple ID 密码，无需付费订阅第三方中转服务，零第三方 Python 依赖；所有日程与提醒仅写入你指定的专用容器，按 ID 防重复，支持安全改期与定向删除。

---

## 为什么这样设计

| 常见痛点 | AI Apple Planner 的解法 |
| --- | --- |
| **手动录入繁琐**：和 AI 聊完计划后，还要在手机上逐条建日程、设提醒。 | **本地 CLI 一键写入**：AI 或终端直接写入结构化队列，手机端一键或定时拉取。 |
| **第三方工具要账号或订阅**：常见同步方案要求交出 Apple ID 专用密码或付费托管。 | **私有 GitHub Gist 中转**：凭据仅留在你自己的 `gh` / `GH_TOKEN` 环境中，完全免费可控。 |
| **`.ics` 订阅只读且无提醒**：传统日历订阅不能覆盖 Apple 提醒事项，更新延迟且难定向删除。 | **日历 + 提醒双支持**：通过 Apple 原生快捷指令写入专用日历与提醒列表，支持新增、改期与删除。 |
| **重复同步变脏数据**：脚本重跑容易生成一堆重复日程，改期后旧条目残留。 | **ID 标记 + 版本校验**：每条记录携带 `[gg-id]` 与 `[gg-ver]`，重跑自动跳过，改期保留原 ID。 |

---

## 工作原理

<p align="center">
  <img src="assets/architecture-zh.svg" alt="AI Apple Planner 三步工作流架构图" width="100%" />
</p>

<details>
<summary>查看纯文本版架构摘要（适合终端阅读与无障碍访问）</summary>

```text
[1] 你与 AI（或本地 CLI）
      python -m planner.cli add-event / add-reminder / reschedule-* / remove
      └──> 生成带全局唯一 ID、版本标记与墓碑的本地 JSON 队列（默认完全离线）
              │
              ▼  python -m planner.cli publish-gist <queue.json>
[2] 你的私有 GitHub Gist（ai-apple-planner.json · schema v2）
      └──> 暴露不含 commit hash 的固定 HTTPS raw 直链
              │
              ▼  iPhone「快捷指令」一键运行或定时自动化
[3] Apple 日历与提醒事项（仅限专用容器）
      ├──> Planner Calendar  （按 ID 防重复、跨日改期保 ID、写后复核）
      └──> Planner Reminders （支持到期提醒与定向墓碑删除，不碰其他日常列表）
```

</details>

---

## 5 分钟快速上手

前置要求：**Python 3.10+**（无需 `pip install` 任何依赖）、一台 **iPhone**、已登录的 [GitHub CLI (`gh`)](https://cli.github.com/)（或设置 `GH_TOKEN` 环境变量）。

### 第 1 步｜准备 1 个私有 Gist（一次性）

先在本地生成一个合法的初始队列文件，并用 `gh` 创建一个私有（Secret）Gist：

```powershell
# 1. 生成初始队列文件（PowerShell / macOS / Linux 均可）
python -m planner.cli demo --out ai-apple-planner.json

# 2. 创建私有 Gist（不加 --public 即为 Secret Gist）
gh gist create ai-apple-planner.json -d "AI Apple Planner queue"
```

创建完成后，记下返回的 Gist URL 末尾的 `<GIST_ID>`，完成两件事：
1. 在本地终端设置环境变量 `AI_APPLE_PLANNER_GIST_ID`：
   ```powershell
   # Windows PowerShell（当前会话）
   $env:AI_APPLE_PLANNER_GIST_ID = "<你的 GIST_ID>"

   # macOS / Linux（当前会话）
   export AI_APPLE_PLANNER_GIST_ID="<你的 GIST_ID>"
   ```
2. 拼出**不含 commit hash** 的固定 raw 直链（供下一步 iPhone 快捷指令使用，始终指向最新版本）：
   ```text
   https://gist.githubusercontent.com/<你的GitHub用户名>/<你的GIST_ID>/raw/ai-apple-planner.json
   ```

### 第 2 步｜iPhone 导入快捷指令（一次性，1 分钟）

在 iPhone 上先新建一个专用日历（例如 `Planner Calendar`）和一个专用提醒列表（例如 `Planner Reminders`），确保名称唯一。

然后从 [v0.1.1 Release](https://github.com/JonJChen/AI-Apple-Planner/releases/latest) 下载 `AI-Apple-Planner-Sync.shortcut`（或直接使用仓库中的 [mac/AI Apple Planner Sync.shortcut](mac/AI%20Apple%20Planner%20Sync.shortcut)），在 iPhone 上点开导入并按顺序填写 4 个问题：

| 序号 | 导入提问 | 填写内容 | 提示 |
| :---: | --- | --- | --- |
| 1 | Gist raw 直链 | 第 1 步拼出的 HTTPS raw 直链 | **不要包含 commit hash** |
| 2 | 专用日历名称 | 例如 `Planner Calendar` | 需与 iPhone 日历中名称完全一致且唯一 |
| 3 | 专用提醒列表名称 | 例如 `Planner Reminders` | 需与 iPhone 提醒事项中名称完全一致且唯一 |
| 4 | `source` 标识 | `ap` | **保持默认 `ap`，直接点下一步即可** |

> **实用技巧**：导入并首跑确认无误后，可在 iPhone「快捷指令 → 自动化」中新建一条定时触发（如每天早晚或固定时段运行 `AI Apple Planner Sync`），实现无感自动同步。

### 第 3 步｜写入并同步第一条测试日程

直接向队列新增一条日程、一条提醒，并推送到私有 Gist（**无需手填 `--id`**，工具会自动生成唯一 ID）：

```powershell
python -m planner.cli add-event --queue ai-apple-planner.json --title "项目周会" --start "2027-01-15 14:00" --end "2027-01-15 15:00"
python -m planner.cli add-reminder --queue ai-apple-planner.json --title "会前确认议程" --due "2027-01-15 13:30"
python -m planner.cli publish-gist ai-apple-planner.json
```

随后在 iPhone 上运行 `AI Apple Planner Sync`，即可在专用日历与提醒列表中看到这两条记录；再次运行会自动跳过已同步项，不会重复创建。

<details>
<summary>想先不联网、本地离线试跑体验？（点击展开）</summary>

所有本地命令与模拟器都不联网、不访问 Apple 应用，仅读写你显式指定的临时文件：

```powershell
# Windows PowerShell
$fixture = Join-Path $env:TEMP 'ai-apple-planner-fixture.json'
$state   = Join-Path $env:TEMP 'ai-apple-planner-device-state.json'
python -m planner.cli demo --out $fixture
python -m planner.cli validate $fixture
python -m planner.cli simulate $fixture --state $state
python -m planner.cli simulate $fixture --state $state   # 第二次运行会显示全部跳过
```

更多改期、删除与拉取命令请见 [CLI 命令手册](docs/CLI_GUIDE.md)。

</details>

---

## 让 AI 直接帮你排日程

日常使用不需要自己敲长命令。本项目天然适配 **Orca**、Claude Code、Codex 以及任何具备本地终端能力的 AI 助手——如果你还不熟悉多 Agent 工作区，可以先了解 Orca，或者直接在你常用的终端 AI 工具里使用；核心命令行工具与具体 AI 平台完全解耦。

把下面这段提示词交给你的 AI 助手（把路径换成你的队列文件即可），之后直接说「帮我明天下午 2 点加个评审会，提前半小时提醒我，然后同步」就行：

```text
你可以使用本地的 AI Apple Planner CLI 帮我管理 Apple 日历与提醒事项。
队列文件路径：ai-apple-planner.json（环境变量 AI_APPLE_PLANNER_GIST_ID 已配置）。
所有时间必须使用本地无时区格式 YYYY-MM-DD HH:MM（例如 2027-01-15 14:00）。

可用命令：
- 新增日程（自动生成 ID，--end 省略时默认 60 分钟）：
  python -m planner.cli add-event --queue ai-apple-planner.json --title "<标题>" --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM" [--notes "<备注>"]
- 新增提醒（自动生成 ID）：
  python -m planner.cli add-reminder --queue ai-apple-planner.json --title "<标题>" --due "YYYY-MM-DD HH:MM" [--notes "<备注>"]
- 日程改期（保留原 ID）：
  python -m planner.cli reschedule-event --queue ai-apple-planner.json --id "<ID>" --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM"
- 提醒改期（保留原 ID）：
  python -m planner.cli reschedule-reminder --queue ai-apple-planner.json --id "<ID>" --due "YYYY-MM-DD HH:MM"
- 定向删除（写入墓碑标记，kind 取 calendar 或 reminder）：
  python -m planner.cli remove --queue ai-apple-planner.json --kind calendar --id "<ID>"
- 推送到私有 Gist（仅在确认写入完成后执行）：
  python -m planner.cli publish-gist ai-apple-planner.json
```

---

## 边界与安全

- **Secret Gist 不是加密保险箱**：Secret Gist 不会出现在公开搜索中，但**任何持有链接的人均可读取**，切勿将敏感隐私、密码或机密信息写入同步队列。
- **严格容器隔离**：快捷指令仅在导入时指定的专用日历与专用提醒列表中，按完整 `[gg-id:...]` 标记匹配操作，不会触碰你的其他日常日历或提醒列表。
- **删除确认与 366 天窗口**：删除操作依赖墓碑标记与系统确认界面，请核对系统提示中的待删记录；日历事件查找与校验窗口限制在 `updated_at` 前后各 **366 天**内。
- **写后核对与无事务回滚**：快捷指令在改期与写入后会重新查询核对保存结果；若中途断网或部分写入失败，原生动作不提供跨应用回滚，请先核对设备状态再重跑（详见 [排错与边界指南](docs/TROUBLESHOOTING.md)）。
- **当前验证范围如实说明**：独立试装版已在 iPhone 真机完成新增、重复运行防重、跨日改期与定向删除的实测；公开通用签名版（`AI Apple Planner Sync.shortcut`）已完成离线回归与 Mac 原生组件校验，**尚未单独完成完整的 iPhone 全流程实跑**。

---

## 文档索引与开源协议

| 类别 | 文件入口 | 说明 |
| --- | --- | --- |
| **CLI 手册** | [docs/CLI_GUIDE.md](docs/CLI_GUIDE.md) · [docs/CLI_GUIDE.en.md](docs/CLI_GUIDE.en.md) | 全部子命令参数、Gist 环境变量、离线模拟与 v2 协议说明 |
| **排错与边界** | [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) · [docs/TROUBLESHOOTING.en.md](docs/TROUBLESHOOTING.en.md) | 导入四问细则、权限、删除确认、断网恢复与验证边界 |
| **英文主页** | [README.en.md](README.en.md) | English documentation homepage |
| **审计与技术参考** | [mac/AI-Apple-Planner-RC5-Validation.md](mac/AI-Apple-Planner-RC5-Validation.md) · [mac/AI-Apple-Planner-RC5-Source.zip](mac/AI-Apple-Planner-RC5-Source.zip) · [shortcuts/shortcut-template.json](shortcuts/shortcut-template.json) · [examples/protocol-v2.example.json](examples/protocol-v2.example.json) | 签名文件 SHA-256 校验记录、构建来源包、快捷指令模板清单与 v2 协议样例 |

本项目基于 [MIT License](LICENSE) 开源（Copyright (c) 2026 AI Apple Planner contributors）。
