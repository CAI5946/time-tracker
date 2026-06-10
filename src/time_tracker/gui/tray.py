import sys
from pathlib import Path

import pystray
from PIL import Image, ImageDraw


def _create_default_icon() -> Image.Image:
    """生成一个简单的时钟图标（16x16）。"""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # 圆形背景
    draw.ellipse([1, 1, 14, 14], fill=(52, 152, 219))
    # 指针
    draw.line([(8, 8), (8, 4)], fill=(255, 255, 255), width=2)
    draw.line([(8, 8), (11, 10)], fill=(255, 255, 255), width=2)
    return img


def _load_icon() -> Image.Image:
    """尝试从文件加载图标，失败则生成默认图标。"""
    # 打包后的路径
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).parent

    icon_path = base / "tray_icon.png"
    if icon_path.exists():
        return Image.open(icon_path)
    return _create_default_icon()


class TrayManager:
    """系统托盘管理器。"""

    def __init__(self, on_show_window, on_quit) -> None:
        self._on_show = on_show_window
        self._on_quit = on_quit
        self._icon: pystray.Icon | None = None

    def start(self) -> None:
        icon_img = _load_icon()
        menu = pystray.Menu(
            pystray.MenuItem("显示窗口", lambda: self._on_show(), default=True),
            pystray.MenuItem("退出", lambda: self._on_quit()),
        )
        self._icon = pystray.Icon(
            "TimeTracker",
            icon_img,
            "Time Tracker",
            menu,
        )
        # 双击恢复窗口
        self._icon.run_detached()

    def stop(self) -> None:
        if self._icon:
            self._icon.stop()
            self._icon = None

    def update_tooltip(self, text: str) -> None:
        if self._icon:
            self._icon.title = text
