<div align="center">

<img src="assets/hero-banner-zh.svg" alt="AI Apple Planner：跟 AI 说出计划，自动同步到 iPhone 日历和提醒" width="100%" />

<p>
  <strong>简体中文</strong> / <a href="README.en.md">English</a>
  &nbsp;·&nbsp;
  <a href="#它有什么用">它有什么用</a>
  &nbsp;·&nbsp;
  <a href="#怎么用">怎么用</a>
  &nbsp;·&nbsp;
  <a href="#使用前须知">使用前须知</a>
  &nbsp;·&nbsp;
  <a href="#技术文档">技术文档</a>
</p>

</div>

# AI Apple Planner

> **跟 AI 说出你的计划，它就会帮你同步到 iPhone 的「日历」和「提醒事项」。**  
> **不需要懂什么是 Gist 或 Python**——不用交出 Apple ID 密码、免费开源，电脑上的配置也可以直接交给你的 AI 助手替你完成。

---

## 它有什么用？

- **告别手动抄日程**：跟 AI 聊完工作或生活安排，直接同步进手机，不用再一条条手打。
- **日历和提醒一起管**：无论是新增、改时间，还是取消删除，都能同步更新到苹果原生 App。
- **怎么点都不会重复**：重复运行会自动跳过已经添加过的条目，不会在手机里刷出一堆重复日程。
- **安全不串台**：不用交出 Apple ID 密码，只写进你新建的专用日历和提醒列表，绝不碰你原来的安排。

---

## 工作原理

<p align="center">
  <img src="assets/architecture-zh.svg" alt="AI Apple Planner 三步工作原理" width="100%" />
</p>

**不需要懂什么是 Gist 或 Python**——你可以把中间的 GitHub Gist 当成一张**只有你自己能改的免费云端小纸条**：AI 负责往纸条上写计划，iPhone 自带的「快捷指令」负责把纸条上的计划抄进你的日历和提醒。

---

## 怎么用？

### 日常用法（天天只做这两步）

1. **跟你的 AI 助手说一句大白话**，例如：“帮我把明天下午 2 点开周会加到日历，提前半小时提醒我，同步一下”。
2. **在 iPhone 上点一下「AI Apple Planner Sync」快捷指令**，计划就会出现在手机里（也可以在苹果「快捷指令 → 自动化」里设成每天定时跑，之后全程全自动）。

### 首次配置（只需做 1 次，约 3 分钟）

#### 第 1 步｜电脑端交给你的 AI 助手替你配好（推荐，无需懂 Python / Gist）

本项目可配合 **Orca**、Claude Code、Codex、Cursor 等能操作电脑的 AI 工具使用（若还不了解多智能体协作工具，建议先了解一下 Orca；项目本身不绑定任何平台）。打开你的 AI 工具，把下面这段话直接发给它就行：

```text
请先阅读本仓库的 docs/CLI_GUIDE.md，然后一步步帮我完成首次配置：
1. 检查并准备好运行环境，帮我建好私人云端小纸条（Secret Gist）；
2. 帮我写入一条测试日程和一条测试提醒并同步上去；
3. 最后只把要粘进 iPhone 快捷指令的链接发给我，并带我测试成功。
以后我直接用大白话让你新增、改时间或删日程提醒，你按这份文档操作即可。
```

> 熟悉命令行、想自己手动配置？直接看 [完整安装与命令行指南](docs/CLI_GUIDE.md)。

#### 第 2 步｜iPhone 导入快捷指令（1 分钟）

1. 在 iPhone「日历」里新建一个专用日历（如 `Planner Calendar`），在「提醒事项」里新建一个专用列表（如 `Planner Reminders`）。
2. 在 iPhone 上打开 [最新版下载页](https://github.com/JonJChen/AI-Apple-Planner/releases/latest)，下载并点开 `AI-Apple-Planner-Sync.shortcut` 自动导入，按顺序填 4 个框：
   - 第 1 格：贴入上一步拿到的云端小纸条链接
   - 第 2 格：填你刚建的专用日历名（如 `Planner Calendar`）
   - 第 3 格：填你刚建的专用提醒列表名（如 `Planner Reminders`）
   - 第 4 格：保持默认的 `ap`，直接点下一步
3. 点一下运行，去「日历」和「提醒事项」里确认第一条测试安排出现，就大功告成了！

---

## 使用前须知

- **云端小纸条不要放隐私**：Secret Gist 虽然在公开页面搜不到，但任何拿到链接的人都能看到内容，所以只放普通日程，不要写密码或敏感隐私。
- **只动你的专用列表**：快捷指令只操作你新建的专用日历和提醒列表，删除前也会弹出确认，不会影响你其他的日常工作和生活安排。
- **如实说明验证进度**：核心的新增、防重、改时间与删除流程已在 iPhone 真机试装版验证通过；公开通用版快捷指令已完成离线与 Mac 原生组件校验，建议先在新建的专用测试列表里试跑体验。

---

## 技术文档

| 分类 | 文档入口 | 内容说明 |
| --- | --- | --- |
| **手动安装与命令手册** | [docs/CLI_GUIDE.md](docs/CLI_GUIDE.md) · [docs/CLI_GUIDE.en.md](docs/CLI_GUIDE.en.md) | 完整手动配置步骤、全部命令参数与 AI 助手操作规范 |
| **常见问题与安全边界** | [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) · [docs/TROUBLESHOOTING.en.md](docs/TROUBLESHOOTING.en.md) | 导入细则、系统权限、删除确认、断网恢复与详细边界说明 |
| **英文主页与校验参考** | [README.en.md](README.en.md) · [mac/AI-Apple-Planner-RC5-Validation.md](mac/AI-Apple-Planner-RC5-Validation.md) · [shortcuts/shortcut-template.json](shortcuts/shortcut-template.json) · [examples/protocol-v2.example.json](examples/protocol-v2.example.json) | 英文主页、签名校验记录与源码参考 |

基于 [MIT License](LICENSE) 开源（Copyright (c) 2026 AI Apple Planner contributors）。
