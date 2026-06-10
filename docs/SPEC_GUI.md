# GUI 升级 Spec

## 变更目标

将 time_tracker 从纯 CLI 工具升级为带 GUI 的桌面应用，用户双击 exe 即可使用，无需命令行或 Python 环境配置。

## 技术方案

### 框架：pywebview

- Python 后端 + HTML/CSS/JS 前端
- 使用系统 WebView2（Windows 10/11 内置），无需额外打包浏览器引擎
- 前端用原生 HTML/CSS/JS，不引入 React/Vue 等框架，保持极简

### 打包：PyInstaller

- 单文件 exe 分发
- 自动包含 Python 运行时和所有依赖

### 依赖

- `pywebview` — GUI 窗口
- `pystray` + `Pillow` — 系统托盘图标
- 核心模块复用：`tracker.py`、`platform_windows.py`、`storage.py`（不改动）
- `report.py` 的 format_report 保留给 CLI 使用，GUI 报告由前端渲染

## 功能清单

### 1. 主窗口

- 固定尺寸窗口（约 800x600），标题 "Time Tracker"
- 顶部状态栏：显示采集状态（运行中/已停止）+ 指示灯
- 三个主要操作按钮：启动 / 停止 / 刷新报告
- 日期选择器：查看指定日期的报告（默认今天）

### 2. 启停控制

- 点击「启动」→ 后台开始采集，状态变为「运行中」（绿色指示灯）
- 点击「停止」→ 停止采集，状态变为「已停止」（灰色指示灯）
- 启动时自动刷新状态，无需手动操作

### 3. 使用报告

- 柱状图展示各应用使用时长（横向，按时间降序）
- 鼠标悬停显示精确时长（小时:分钟:秒）
- 图表下方显示总使用时长
- 无数据时显示友好提示

### 4. 系统托盘

- 程序启动后在系统托盘显示图标
- 点击窗口关闭按钮 → 窗口隐藏到托盘，采集继续运行
- 双击托盘图标 → 恢复窗口
- 右键托盘菜单：显示窗口 / 退出
- 「退出」才真正停止采集并退出程序

## 交互流程

```
双击 exe
  → 主窗口打开 + 系统托盘图标出现
  → 自动检测采集状态
  → 如果未运行，显示「启动」按钮可用
  → 用户点击「启动」
  → 状态变为「运行中」，按钮变为「停止」
  → 用户点击日期或切换到报告视图
  → 柱状图展示当日应用使用时长
  → 用户点击窗口关闭按钮 → 窗口隐藏，托盘图标保留，采集继续
  → 双击托盘图标 → 窗口恢复
  → 右键托盘 →「退出」→ 停止采集，程序退出
```

## 文件结构变更

```
src/time_tracker/
├── __init__.py
├── __main__.py          # 修改：支持 --gui 参数启动 GUI
├── cli.py               # 保留，CLI 入口不变
├── gui/
│   ├── __init__.py
│   ├── app.py           # pywebview 窗口创建和生命周期管理
│   ├── api.py           # 暴露给前端的 Python API（启停、查询）
│   ├── tray.py          # 系统托盘图标和菜单
│   └── web/
│       ├── index.html   # 主页面
│       ├── style.css    # 样式
│       └── app.js       # 前端逻辑（图表渲染、事件绑定）
├── platform_windows.py  # 不变
├── report.py            # 不变（CLI 报告保留）
├── service.py           # 小改：start/stop 函数复用给 GUI API
├── storage.py           # 不变
└── tracker.py           # 不变
```

## API 设计（gui/api.py → 前端）

pywebview 暴露给 JS 的 API 对象：

```python
class Api:
    def get_status(self) -> dict:
        # 返回 {"running": bool}

    def start(self) -> dict:
        # 启动采集，返回 {"ok": bool, "message": str}

    def stop(self) -> dict:
        # 停止采集，返回 {"ok": bool, "message": str}

    def get_report(self, date: str) -> dict:
        # 返回 {"date": str, "items": [{"app": str, "seconds": int}], "total_seconds": int}
```

## 前端图表

- 用原生 HTML/CSS 实现横向柱状图（div + 百分比宽度），不引入 Chart.js 等库
- 颜色方案：单色渐变，保持极简
- 响应式适配窗口尺寸

## 打包配置

- PyInstaller 单文件模式：`pyinstaller --onefile --windowed --name TimeTracker`
- 入口：`src/time_tracker/__main__.py`（新增 `--gui` 参数）
- 前端资源（HTML/CSS/JS）通过 `--add-data` 打包进 exe
- 托盘图标资源（PNG）通过 `--add-data` 打包

## 不做的事

- 不改动现有 CLI 功能，CLI 和 GUI 共存
- 不引入前端框架（React/Vue 等）
- 不做云同步、账户、导出
- 不记录窗口标题或用户输入

## 验收标准

1. `python -m time_tracker --gui` 能打开 GUI 窗口
2. GUI 中能一键启停采集服务
3. GUI 中能查看指定日期的应用使用时长柱状图
4. 关闭窗口时隐藏到系统托盘，采集继续运行
5. 双击托盘图标恢复窗口，右键退出停止采集并退出
6. PyInstaller 打包后双击 exe 可直接运行
7. 现有 CLI 功能不受影响
