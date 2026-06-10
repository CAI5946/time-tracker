import sqlite3
from datetime import datetime
from pathlib import Path


DEFAULT_DATA_DIR = Path("data")
DEFAULT_DB_PATH = DEFAULT_DATA_DIR / "time_tracker.db"


class Storage:
    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        conn = self._connect()
        try:
            with conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS usage_events (
                        id INTEGER PRIMARY KEY,
                        app_name TEXT NOT NULL,
                        started_at TEXT NOT NULL,
                        ended_at TEXT NOT NULL,
                        duration_seconds INTEGER NOT NULL
                    )
                    """
                )
        finally:
            conn.close()

    def record_event(
        self,
        app_name: str,
        started_at: datetime,
        ended_at: datetime,
        duration_seconds: int,
    ) -> None:
        if duration_seconds <= 0:
            return

        conn = self._connect()
        try:
            with conn:
                conn.execute(
                    """
                    INSERT INTO usage_events (
                        app_name,
                        started_at,
                        ended_at,
                        duration_seconds
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        app_name,
                        started_at.isoformat(timespec="seconds"),
                        ended_at.isoformat(timespec="seconds"),
                        int(duration_seconds),
                    ),
                )
        finally:
            conn.close()

    def usage_for_date(self, date_text: str) -> list[tuple[str, int]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT app_name, SUM(duration_seconds) AS total_seconds
                FROM usage_events
                WHERE substr(started_at, 1, 10) = ?
                GROUP BY app_name
                """,
                (date_text,),
            ).fetchall()
        finally:
            conn.close()

        grouped = {}
        case_map = {}
        for app_name, total_seconds in rows:
            name = str(app_name)
            if name.lower().endswith(".exe"):
                name = name[:-4]
            
            name_lower = name.lower()
            if name_lower not in case_map:
                case_map[name_lower] = name
            
            orig_name = case_map[name_lower]
            grouped[orig_name] = grouped.get(orig_name, 0) + int(total_seconds)

        return sorted(grouped.items(), key=lambda item: (-item[1], item[0].lower()))
