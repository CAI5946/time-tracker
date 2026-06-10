import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Callable

from .platform_windows import PlatformError, get_active_app_name
from .storage import Storage

logger = logging.getLogger(__name__)

DEFAULT_INTERVAL_SECONDS = 5
DEFAULT_STOP_FLAG = Path("data") / "stop.flag"


def run_tracker(
    storage: Storage | None = None,
    stop_flag: Path | str = DEFAULT_STOP_FLAG,
    interval_seconds: int = DEFAULT_INTERVAL_SECONDS,
    app_provider: Callable[[], str] = get_active_app_name,
) -> None:
    storage = storage or Storage()
    stop_path = Path(stop_flag)
    stop_path.parent.mkdir(parents=True, exist_ok=True)

    current_app: str | None = None
    current_started_at: datetime | None = None

    try:
        while not stop_path.exists():
            now = datetime.now()
            try:
                app_name = app_provider()
            except (PlatformError, OSError) as exc:
                logger.debug("采样失败，跳过本轮: %s", exc)
                time.sleep(max(1, int(interval_seconds)))
                continue

            if current_app is None:
                current_app = app_name
                current_started_at = now
            elif app_name != current_app:
                _record_segment(storage, current_app, current_started_at, now)
                current_app = app_name
                current_started_at = now

            time.sleep(max(1, int(interval_seconds)))
    finally:
        if current_app is not None and current_started_at is not None:
            _record_segment(storage, current_app, current_started_at, datetime.now())


def _record_segment(
    storage: Storage,
    app_name: str,
    started_at: datetime | None,
    ended_at: datetime,
) -> None:
    if started_at is None:
        return
    duration_seconds = int((ended_at - started_at).total_seconds())
    storage.record_event(app_name, started_at, ended_at, duration_seconds)
