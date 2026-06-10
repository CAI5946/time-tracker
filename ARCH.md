# ARCH

## 技术栈
- 语言：Python 3.11+
- CLI：`argparse`
- GUI：`pywebview`（系统 WebView2）+ `pystray`（系统托盘）+ `Pillow`（图标）
- 本地存储：SQLite（使用 Python 标准库 `sqlite3`）
- Windows 活跃应用采集：`ctypes` 调用 Windows API
- 终端图表：纯文本字符柱状图
- 打包：PyInstaller 单文件 exe

## 架构原则
- 极简：默认配置即可运行
- 本地优先：数据只写入本机文件
- 按应用聚合：只记录应用进程名和使用时长，不记录窗口标题内容
- 可验证：核心统计逻辑与展示逻辑拆开，便于单独测试

## 模块边界

### `src/time_tracker/cli.py`
- 负责解析 CLI 命令
- 命令包括：`start`、`stop`、`status`、`report`
- 不直接处理 Windows API 和数据库细节

### `src/time_tracker/tracker.py`
- 负责后台采样循环
- 定时获取当前活跃应用
- 将采样结果写入存储层
- 响应停止信号

### `src/time_tracker/platform_windows.py`
- 负责 Windows 平台能力
- 获取当前前台窗口对应进程
- 返回应用名称或可执行文件名
- 隔离 Windows API 细节

### `src/time_tracker/storage.py`
- 负责 SQLite 初始化、写入、查询
- 保存应用使用事件和聚合时长
- 向报告模块提供查询结果

### `src/time_tracker/report.py`
- 负责统计结果整理
- 生成终端字符图表
- 控制输出保持简洁

### `src/time_tracker/gui/app.py`
- 负责 pywebview 窗口创建和生命周期管理
- 整合 API、托盘、前端资源
- 处理窗口关闭 → 隐藏到托盘

### `src/time_tracker/gui/api.py`
- 暴露给前端的 Python API（get_status、start、stop、get_report）
- 复用 service.py 和 storage.py

### `src/time_tracker/gui/tray.py`
- 系统托盘图标和右键菜单
- 双击恢复窗口、退出停止采集

### `src/time_tracker/gui/web/`
- 前端资源：index.html、style.css、app.js
- 原生 HTML/CSS/JS 实现横向柱状图
- 不引入前端框架

### `src/time_tracker/service.py`
- 负责后台进程控制
- 启动后台记录进程
- 写入和读取 pid 文件
- 停止后台记录进程
- 查询运行状态

## 数据格式

### SQLite 文件
- 默认位置：项目目录下 `data/time_tracker.db`
- 仅本地保存

### 表：`usage_events`
| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY | 自增 ID |
| `app_name` | TEXT | 应用名称或可执行文件名 |
| `started_at` | TEXT | 本次应用活跃开始时间，ISO 8601 |
| `ended_at` | TEXT | 本次应用活跃结束时间，ISO 8601 |
| `duration_seconds` | INTEGER | 本次持续秒数 |

### 运行状态文件
- pid 文件：`data/tracker.pid`
- 停止信号文件：`data/stop.flag`

## 后台运行方式
- `start` 命令启动一个独立后台 Python 进程
- 后台进程按固定间隔采样当前活跃应用
- 默认采样间隔：5 秒
- `stop` 命令写入停止信号并等待后台进程退出
- `status` 命令根据 pid 文件和进程状态判断是否运行

## 报告范围
- 默认报告当天使用时长
- 按应用总时长从高到低排序
- 使用终端字符柱状图展示相对时长
- 不支持导出文件

## 文件结构
```text
.
├── BRIEF.md
├── PRD.md
├── ARCH.md
├── WORKFLOW.md
├── requirements.txt
├── build.bat
├── src/
│   └── time_tracker/
│       ├── __init__.py
│       ├── __main__.py          # --gui 启动 GUI，否则 CLI
│       ├── cli.py
│       ├── gui/
│       │   ├── __init__.py
│       │   ├── app.py           # 窗口 + 托盘生命周期
│       │   ├── api.py           # Python API → 前端
│       │   ├── tray.py          # 系统托盘
│       │   └── web/
│       │       ├── index.html
│       │       ├── style.css
│       │       └── app.js
│       ├── platform_windows.py
│       ├── report.py
│       ├── service.py
│       ├── storage.py
│       └── tracker.py
└── data/
    ├── time_tracker.db
    ├── tracker.pid
    └── stop.flag
```

## 关键约束
- 只支持 Windows
- 不做云同步
- 不做账户系统
- 不做导出功能
- 不记录窗口标题、网页内容或用户输入内容
