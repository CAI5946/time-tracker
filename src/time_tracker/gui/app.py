import sys
import time
from pathlib import Path

import webview

from .api import Api
from .tray import TrayManager


def _get_web_dir() -> Path:
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
        return base / "time_tracker" / "gui" / "web"
    return Path(__file__).parent / "web"


def run_gui() -> None:
    """启动 GUI 应用（窗口 + 托盘）。

    - 关闭窗口 → 隐藏到托盘，采集不停
    - 双击托盘 → 恢复窗口
    - 托盘「退出」→ 停止采集，结束进程
    """
    api = Api()
    web_dir = _get_web_dir()
    entry = web_dir / "index.html"

    if not entry.exists():
        print(f"错误: 找不到前端文件 {entry}")
        sys.exit(1)

    # 启动时自动开启记录
    from .. import service
    if not service.is_running():
        service.start()

    start_hidden = "--startup" in sys.argv

    window = webview.create_window(
        "Time Tracker",
        url=str(entry),
        js_api=api,
        width=820,
        height=600,
        resizable=True,
        min_size=(600, 400),
        hidden=start_hidden,
    )

    tray_mgr: TrayManager | None = None

    def on_show_window() -> None:
        """托盘双击：恢复窗口。"""
        try:
            window.show()
            window.restore()
        except Exception:
            pass

    def on_quit() -> None:
        """托盘退出：停止采集并关闭程序。"""
        try:
            api.stop()
        except Exception:
            pass
        if tray_mgr:
            tray_mgr.stop()
        window.destroy()

    # 启动托盘
    tray_mgr = TrayManager(
        on_show_window=on_show_window,
        on_quit=on_quit,
    )
    tray_mgr.start()

    # 拦截窗口关闭 → 隐藏到托盘
    def on_closing():
        window.hide()
        tray_mgr.update_tooltip("Time Tracker - 双击打开")
        return False  # 阻止真正关闭

    window.events.closing += on_closing

    # 启动主循环（阻塞）
    webview.start(debug=False)
