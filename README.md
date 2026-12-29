# AI Apple Planner RC5（通用版）

通用 RC5：Python 生成并校验本地日历和提醒事项队列；RC5 通用签名快捷指令从用户填写的 Gist raw 地址读取数据，并只同步到指定的专用容器。

## 本地离线验收

需要 Python 3.10 或更高版本，无第三方依赖。所有命令在本目录执行：

```powershell
python -m unittest discover -s tests -v
python -X utf8 -m unittest discover -s tests -v
$fixture = Join-Path $env:TEMP 'ai-apple-planner-fixture.json'
$state = Join-Path $env:TEMP 'ai-apple-planner-device-state.json'
python -m planner.cli demo --out $fixture
python -m planner.cli validate $fixture
python -m planner.cli simulate $fixture --state $state
python -m planner.cli simulate $fixture --state $state
```

`simulate` 只操作本机 JSON 模拟状态，不连接网络、不调用 Apple 应用。`demo` 生成完全虚构的日历和提醒事项数据；自动化测试额外覆盖重复运行、跨日改期、两类定向删除、无关项目保护和错误输入。

## 普通用户命令流程

以下命令只用虚构数据，并在临时目录中建立队列和设备模拟状态。ID 格式为 `source-cal-...` 或 `source-rem-...`，默认 source 为 `ap`；手动 ID 也必须匹配 source 和记录类型。改期保留 ID 并重算版本标记；删除生成带 source、容器目标和 ID 标记的墓碑。记录确有变化才刷新本地 `updated_at`。

```powershell
$queue = Join-Path $env:TEMP 'planner-user-queue.json'
$state = Join-Path $env:TEMP 'planner-user-state.json'
python -m planner.cli add-event --queue $queue --title '虚构园艺课' --start '2027-01-05 14:00' --end '2027-01-05 15:00' --calendar 'Planner Calendar' --id ap-cal-demo01
python -m planner.cli add-reminder --queue $queue --title '虚构带水壶' --due '2027-01-05 13:30' --list 'Planner Reminders' --id ap-rem-demo01
python -m planner.cli simulate $queue --state $state
python -m planner.cli simulate $queue --state $state
python -m planner.cli reschedule-event --queue $queue --id ap-cal-demo01 --start '2027-01-06 14:00' --end '2027-01-06 15:00'
python -m planner.cli reschedule-reminder --queue $queue --id ap-rem-demo01 --due '2027-01-06 13:30'
python -m planner.cli simulate $queue --state $state
python -m planner.cli remove --queue $queue --kind calendar --id ap-cal-demo01
python -m planner.cli remove --queue $queue --kind reminder --id ap-rem-demo01
python -m planner.cli simulate $queue --state $state
```

队列操作也支持 `add-event`、`add-reminder`、`reschedule-event`、`reschedule-reminder` 和 `remove`。所有命令要求显式指定队列路径，不会自动发现或载入其他 JSON。空 `updated_at` 的旧队列在普通本地读取时迁移为当前本地时间；`publish-gist` 对原始 JSON 严格校验并拒绝空值。

## 通用签名快捷指令四问

导入后按顺序手填：Gist raw 文件直链、专用日历名、专用提醒列表名、source。快捷指令名保留 `AI Apple Planner Sync`，source 默认 `ap`。地址示例为虚构 HTTPS raw 文件直链：

https://gist.githubusercontent.com/example-user/00000000000000000000000000000000/raw/ai-apple-planner.json

source 同时确定默认 ID 范围，事件开始时间须在 `updated_at` 前后 366 天内。快捷指令只在指定日历/提醒列表中以完整 ID 标记匹配。Secret Gist URL 的持有者可读取内容，不可存个人或敏感资料。`publish-gist` 是显式网络写入，离线流程不调用它。

## 文件

- `planner/`：离线队列生成、验证、Gist 传输实现与模拟设备适配器。
- `examples/`：虚构配置和 v2 协议样本。
- `shortcuts/`：字段和动作清单，不可导入。
- `docs/`：中文安装、配置、排错及 Apple 端交接说明。
- `LICENSE`：MIT。
- `mac/AI Apple Planner Sync.shortcut`：通用 RC5 签名文件。
- `mac/AI-Apple-Planner-RC5-Source.zip`：对应签名来源包。
- `mac/AI-Apple-Planner-RC5-Validation.md`：签名摘要、改期复核行为及验收边界。

## Mac 签名候选与隔离 iPhone 验收

签名文件名必须保持 `AI Apple Planner Sync.shortcut`。RC5 回读 2,263 个动作和 4 个问题。目标名称需唯一且已同步，并授权完整读取。首次预检只有一次自定义确认；确认前核对缺失条目、目标和预计新增。删除时自定义界面不列出名称或数量，系统原生确认提示也可能因权限而异，因此只能对专用目标操作并仔细核对系统提示中的待删记录。原样重跑应跳过既有项。改期后时间异常、提示重复新增、异常删除或目标不符时取消。RC5 写入前复核保存时间，异常可经确认仅修时间；写后复核失败或部分写入时停止重跑并先核对状态。详见 `mac/AI-Apple-Planner-RC5-Validation.md`。

隔离试装仅准备一台 iPhone、一个专用 Gist raw URL、一份虚构 v2 JSON、一个全新且无重名的专用日历，以及一个全新且无重名的专用提醒列表。先确认签名与文件 SHA，再导入并仅授权这些目标；依次运行新增、重跑、跨日改期、单条删除确认。确认删除前核对系统原生提示与专用目标记录；自定义确认不会展示待删项目名称或数量。完成后检查目标和无关默认日历/提醒列表。日历查找仅覆盖样例 `updated_at` 前后各 366 天。若中途断网、拒权、撤权或出现部分失败，停止自动重试，先逐项核对已写入、待写入和墓碑状态，再仅对剩余项目重跑；系统动作不提供跨应用事务回滚。

## Gist 可访问性

Secret Gist 不会出现在公开搜索或个人 Gist 列表中，但知道 URL 的人可以读取。它不是访问控制机制。勿将敏感个人资料放入同步 JSON。Gist ID 仅使用环境变量 `AI_APPLE_PLANNER_GIST_ID`，GitHub CLI 的认证凭证由 `gh` 管理；不要把令牌写进配置或提交记录。网络模式需要显式运行 `publish-gist`，默认验收路径完全离线。

## 当前验收边界

Windows Python 离线验收不代表 Apple 原生验收。RC5 Mac 核验含 30 组回归、786 个正则用例、20 处筛选和 108 个动作参数；尚无 iPhone 全流程结论。参见 [安装排错](docs/install-and-troubleshooting.md) 和 [Apple 交接](docs/apple-handoff.md)。

## 许可证状态

`LICENSE` 文本为 MIT License，标注 Copyright (c) 2026 AI Apple Planner contributors；没有待填占位符。公开前仍请项目主人确认 contributors 署名是否准确、是否涵盖全部权利人，以及是否批准按 MIT 发布。
