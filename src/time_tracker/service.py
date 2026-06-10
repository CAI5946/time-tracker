import os
import signal
import subprocess
import sys
import time
import threading
import ctypes
from pathlib import Path


DATA_DIR = Path("data")
PID_FILE = DATA_DIR / "tracker.pid"
STOP_FLAG = DATA_DIR / "stop.flag"

_tracker_thread: threading.Thread | None = None


def _is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def start() -> str:
    global _tracker_thread
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if is_running():
        return "已在运行"

    if STOP_FLAG.exists():
        STOP_FLAG.unlink()

    if _is_frozen():
        from .tracker import run_tracker

        def _run():
            run_tracker(stop_flag=STOP_FLAG)

        _tracker_thread = threading.Thread(target=_run, daemon=True)
        _tracker_thread.start()
        PID_FILE.write_text(str(os.getpid()), encoding="utf-8")
        return "已启动"

    env = os.environ.copy()
    src_path = str((Path.cwd() / "src").resolve())
    env["PYTHONPATH"] = (
        src_path
        if not env.get("PYTHONPATH")
        else src_path + os.pathsep + env["PYTHONPATH"]
    )

    process = subprocess.Popen(
        [sys.executable, "-m", "time_tracker", "--run-tracker"],
        cwd=Path.cwd(),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    PID_FILE.write_text(str(process.pid), encoding="utf-8")
    return "已启动"


def stop(timeout_seconds: int = 10) -> str:
    global _tracker_thread
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if _is_frozen():
        if _tracker_thread is None or not _tracker_thread.is_alive():
            _tracker_thread = None
            _cleanup_runtime_files(remove_stop_flag=True)
            return "未运行"
        STOP_FLAG.write_text("stop", encoding="utf-8")
        _tracker_thread.join(timeout=timeout_seconds)
        still_alive = _tracker_thread.is_alive()
        _tracker_thread = None
        _cleanup_runtime_files(remove_stop_flag=True)
        return "停止超时" if still_alive else "已停止"

    if not PID_FILE.exists():
        return "未运行"

    STOP_FLAG.write_text("stop", encoding="utf-8")
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        if not is_running():
            _cleanup_runtime_files(remove_stop_flag=True)
            return "已停止"
        time.sleep(0.2)

    return "停止超时"


def status() -> str:
    return "运行中" if is_running() else "未运行"


def is_running() -> bool:
    if _is_frozen():
        return _tracker_thread is not None and _tracker_thread.is_alive()

    pid = _read_pid()
    if pid is None:
        return False

    if not _process_exists(pid):
        _cleanup_runtime_files(remove_stop_flag=False)
        return False
    return True


def run_tracker_process() -> int:
    from .tracker import run_tracker

    try:
        run_tracker(stop_flag=STOP_FLAG)
        return 0
    finally:
        _cleanup_runtime_files(remove_stop_flag=True)


def _read_pid() -> int | None:
    if not PID_FILE.exists():
        return None
    try:
        return int(PID_FILE.read_text(encoding="utf-8").strip())
    except ValueError:
        _cleanup_runtime_files(remove_stop_flag=False)
        return None


def _cleanup_runtime_files(remove_stop_flag: bool) -> None:
    if PID_FILE.exists():
        PID_FILE.unlink()
    if remove_stop_flag and STOP_FLAG.exists():
        STOP_FLAG.unlink()


def _process_exists(pid: int) -> bool:
    if sys.platform == "win32":
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        process_query_limited_information = 0x1000
        handle = kernel32.OpenProcess(
            process_query_limited_information,
            False,
            int(pid),
        )
        if not handle:
            return False

        try:
            exit_code = ctypes.c_ulong()
            if not kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                return False
            return exit_code.value == 259
        finally:
            kernel32.CloseHandle(handle)

    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def force_stop_for_tests(pid: int) -> None:
    os.kill(pid, signal.SIGTERM)


def is_autostart_enabled() -> bool:
    if sys.platform != "win32":
        return False
    import winreg
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    key_name = "TimeTracker"
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ)
        value, _ = winreg.QueryValueEx(key, key_name)
        winreg.CloseKey(key)
        return True
    except FileNotFoundError:
        return False
    except Exception:
        return False


def set_autostart(enabled: bool) -> None:
    if sys.platform != "win32":
        return
    import winreg
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    key_name = "TimeTracker"

    if getattr(sys, "frozen", False):
        exe_path = sys.executable
        cmd = f'"{exe_path}" --startup'
    else:
        main_path = Path(__file__).parents[0] / "__main__.py"
        cmd = f'"{sys.executable}" "{main_path.resolve()}" --startup'

    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
        if enabled:
            winreg.SetValueEx(key, key_name, 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(key, key_name)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception as e:
        raise RuntimeError(f"设置开机自启动失败: {e}")
