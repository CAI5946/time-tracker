import ctypes
import sys
from pathlib import Path
from ctypes import wintypes


class PlatformError(RuntimeError):
    pass


def get_active_app_name() -> str:
    if sys.platform != "win32":
        raise PlatformError("仅支持 Windows")

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        raise PlatformError("无法获取前台窗口")

    process_id = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(process_id))
    if not process_id.value:
        raise PlatformError("无法获取前台进程")

    process_query_limited_information = 0x1000
    handle = kernel32.OpenProcess(
        process_query_limited_information,
        False,
        process_id.value,
    )
    if not handle:
        raise PlatformError("无法打开前台进程")

    try:
        buffer_size = wintypes.DWORD(32768)
        buffer = ctypes.create_unicode_buffer(buffer_size.value)
        ok = kernel32.QueryFullProcessImageNameW(
            handle,
            0,
            buffer,
            ctypes.byref(buffer_size),
        )
        if not ok:
            raise PlatformError("无法读取前台应用名称")
        
        name = Path(buffer.value).name
        if name.lower().endswith(".exe"):
            name = name[:-4]
            
        if name.lower() == "chrome":
            title_len = user32.GetWindowTextLengthW(hwnd)
            if title_len > 0:
                title_buf = ctypes.create_unicode_buffer(title_len + 1)
                user32.GetWindowTextW(hwnd, title_buf, title_len + 1)
                window_title = title_buf.value
                suffix = " - Google Chrome"
                if window_title.endswith(suffix):
                    tab_title = window_title[:-len(suffix)].strip()
                else:
                    tab_title = window_title.strip()
                if tab_title:
                    return f"Chrome: {tab_title}"
            return "Chrome"
            
        return name
    finally:
        kernel32.CloseHandle(handle)
