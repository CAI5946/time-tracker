import sys
from datetime import date
from pathlib import Path

from .. import service
from ..storage import Storage


class Api:
    """暴露给 pywebview 前端的 Python API。"""

    def __init__(self) -> None:
        self._storage = Storage()

    def get_status(self) -> dict:
        return {"running": service.is_running()}

    def start(self) -> dict:
        try:
            msg = service.start()
            return {"ok": True, "message": msg}
        except Exception as e:
            return {"ok": False, "message": str(e)}

    def stop(self) -> dict:
        try:
            msg = service.stop()
            return {"ok": True, "message": msg}
        except Exception as e:
            return {"ok": False, "message": str(e)}

    def get_report(self, report_date: str = "") -> dict:
        if not report_date:
            report_date = date.today().isoformat()
        try:
            rows = self._storage.usage_for_date(report_date)
            items = [{"app": name, "seconds": secs} for name, secs in rows]
            total = sum(s for _, s in rows)
            return {
                "date": report_date,
                "items": items,
                "total_seconds": total,
            }
        except Exception as e:
            return {"date": report_date, "items": [], "total_seconds": 0, "error": str(e)}

    def is_autostart_enabled(self) -> bool:
        try:
            return service.is_autostart_enabled()
        except Exception:
            return False

    def set_autostart(self, enabled: bool) -> dict:
        try:
            service.set_autostart(enabled)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "message": str(e)}
