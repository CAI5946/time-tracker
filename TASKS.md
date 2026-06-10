# TASKS

## 执行原则
- 按任务顺序执行，不跳过依赖
- 每个任务完成后至少运行对应的最小验证
- 代码放 `src/`
- 文档放项目根目录
- 不引入非必要依赖

## Task 1：创建 Python 包骨架
**输入：**
- `ARCH.md` 文件结构

**输出：**
- `src/time_tracker/__init__.py`
- `src/time_tracker/__main__.py`
- `src/time_tracker/cli.py`
- `src/time_tracker/platform_windows.py`
- `src/time_tracker/storage.py`
- `src/time_tracker/report.py`
- `src/time_tracker/service.py`
- `src/time_tracker/tracker.py`

**验收标准：**
- 文件结构与 `ARCH.md` 一致
- 可以执行 `python -m time_tracker --help`
- 暂不实现完整业务逻辑时，命令也不能因导入错误崩溃

## Task 2：实现本地 SQLite 存储层
**输入：**
- `ARCH.md` 的 `usage_events` 表定义

**输出：**
- `storage.py` 中的数据库初始化、事件写入、按日期聚合查询能力
- 自动创建 `data/time_tracker.db`

**验收标准：**
- 首次运行能自动创建数据库和表
- 能写入一条应用使用事件
- 能按日期查询应用累计时长
- 数据只保存在本地 `data/` 目录

## Task 3：实现终端报告图表
**输入：**
- 存储层返回的应用时长聚合结果
- `PRD.md` 的报告要求

**输出：**
- `report.py` 中的报告格式化函数
- 终端字符柱状图输出

**验收标准：**
- 应用按使用时长从高到低排序
- 输出包含应用名、时长、字符柱状图
- 空数据时输出简洁提示
- 不生成导出文件

## Task 4：实现 Windows 活跃应用采集
**输入：**
- `ARCH.md` 的 Windows 平台层设计

**输出：**
- `platform_windows.py` 中获取当前前台应用名称的函数

**验收标准：**
- Windows 下能返回当前活跃应用名称或可执行文件名
- 非 Windows 环境下给出明确错误
- 不记录窗口标题、网页内容或用户输入内容

## Task 5：实现后台采样循环
**输入：**
- Task 2 的存储层
- Task 4 的 Windows 活跃应用采集函数

**输出：**
- `tracker.py` 中的后台采样逻辑
- 按默认 5 秒间隔记录活跃应用切换和持续时长
- 支持通过 `data/stop.flag` 停止

**验收标准：**
- 能持续采样当前活跃应用
- 应用切换时能写入上一段使用事件
- 收到停止信号时能写入最后一段使用事件并退出
- 不写入过细窗口标题

## Task 6：实现后台进程控制
**输入：**
- Task 5 的采样入口
- `ARCH.md` 的 pid 文件和 stop flag 设计

**输出：**
- `service.py` 中的启动、停止、状态查询能力
- `data/tracker.pid`
- `data/stop.flag`

**验收标准：**
- `start` 能启动独立后台进程
- `stop` 能请求后台进程退出
- `status` 能显示运行或未运行
- 重复启动时不创建多个后台记录进程

## Task 7：实现 CLI 命令串联
**输入：**
- Task 2-6 的模块能力
- `PRD.md` 的基本命令预期

**输出：**
- `cli.py` 中的 `start`、`stop`、`status`、`report` 命令
- `__main__.py` 入口

**验收标准：**
- `python -m time_tracker start` 可启动记录
- `python -m time_tracker stop` 可停止记录
- `python -m time_tracker status` 可查看状态
- `python -m time_tracker report` 可查看终端图表报告
- 输出简洁，没有多余说明

## Task 8：补充最小自动化验证
**输入：**
- 已实现的核心模块

**输出：**
- 针对存储层和报告层的最小测试
- 可运行的验证命令

**验收标准：**
- 存储层写入和聚合查询可验证
- 报告排序和字符图表可验证
- 测试不依赖真实后台常驻进程

## Task 9：端到端手动验证
**输入：**
- 完整 CLI 工具

**输出：**
- 可观察的本地运行结果

**验收标准：**
- 启动后台记录后能产生本地数据
- 停止后台记录后进程退出
- 报告命令能展示图表
- 未发现 GUI、云同步、账户系统或导出功能

## 依赖顺序
- Task 1 无依赖
- Task 2 依赖 Task 1
- Task 3 依赖 Task 2
- Task 4 依赖 Task 1
- Task 5 依赖 Task 2、Task 4
- Task 6 依赖 Task 5
- Task 7 依赖 Task 2、Task 3、Task 6
- Task 8 依赖 Task 2、Task 3
- Task 9 依赖 Task 7

## 阶段性检查点
- Task 1-3 完成后：CLI 可导入，存储和报告核心逻辑可验证
- Task 4-7 完成后：后台记录和 CLI 主流程可运行
- Task 8-9 完成后：自动化验证和手动验证完成
