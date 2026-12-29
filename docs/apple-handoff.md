# RC5 Apple 端交接

## 通用签名件

`mac/AI Apple Planner Sync.shortcut` 是 RC5 通用签名文件。导入时保留文件名和快捷指令名 `AI Apple Planner Sync`。签名验收及 SHA-256 见 `mac/AI-Apple-Planner-RC5-Validation.md`。`mac/AI-Apple-Planner-RC5-Source.zip` 是构建来源材料，模板 JSON 不是可导入快捷指令。

签名快捷指令手填四个文本值，顺序为 Gist raw JSON 文件 HTTPS 直链、专用日历名、专用提醒列表名、source。只使用本工具专用容器，source 默认 `ap`，记录和墓碑 ID 均须匹配 source 与 `cal`/`rem` 类型。README 中的 raw 地址只是虚构格式示例。

## 隔离设备验收

先核对签名文件 SHA-256，再在隔离设备导入并填写四问。仅授权新建的专用日历和提醒列表。使用虚构队列检查新增、重复运行、跨日改期、单条墓碑删除和无关记录保护。首次权限提示、原生动作类型、日期输入转换、读写结果均需现场核验；出现拒权、断网、无效 JSON 或部分失败时停止并核对状态。原生动作不提供跨应用事务回滚。

## 验收边界

RC5 回读核对 2,263 个动作和 4 个问题。Mac 核验 30 组回归、786 个正则用例及 20 处筛选/108 个参数。写后复核失败或部分写入时先检查状态；尚无 iPhone 全流程结论。
