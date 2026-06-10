# USAGE

## 环境要求
- Windows
- Python 3.11+
- PowerShell

## 安装
当前版本不需要安装第三方依赖。

在项目根目录执行：
```powershell
$env:PYTHONPATH='src'
```

## 使用

### 查看帮助
```powershell
python -m time_tracker --help
```

### 启动后台记录
```powershell
python -m time_tracker start
```

输出：
```text
已启动
```

### 查看运行状态
```powershell
python -m time_tracker status
```

可能输出：
```text
运行中
```

或：
```text
未运行
```

### 停止后台记录
```powershell
python -m time_tracker stop
```

输出：
```text
已停止
```

### 查看今日报告
```powershell
python -m time_tracker report
```

示例：
```text
2026-05-22 使用时长
WindowsTerminal.exe     1m ████████████████████████
Notion.exe             25s ███████
```

### 查看指定日期报告
```powershell
python -m time_tracker report --date 2026-05-22
```

## 数据位置
- 数据库：`data/time_tracker.db`
- 运行时 pid 文件：`data/tracker.pid`
- 停止信号文件：`data/stop.flag`

后台正常停止后，`tracker.pid` 和 `stop.flag` 会被清理。

## 注意事项
- 只支持 Windows。
- 不提供 GUI。
- 不提供云同步。
- 不提供账户系统。
- 不提供导出功能。
- 当前按应用名称聚合，不记录窗口标题、网页内容或用户输入内容。

## 验证
运行自动化测试：
```powershell
$env:PYTHONPATH='src'
python -m unittest discover -s tests
```

已验证：
- 后台进程可以启动和停止
- 状态查询可用
- 报告命令可显示终端字符图表
- 存储层和报告层测试通过

## Workflow 执行总结
- 阶段0：已生成 `PRD.md`
- 阶段1：已生成 `ARCH.md`
- 阶段2：已生成 `TASKS.md`
- 阶段3：已完成代码实现
- 阶段4：已生成 `test-report.md` 并完成基本功能验证
- 阶段5：已生成 `USAGE.md`
