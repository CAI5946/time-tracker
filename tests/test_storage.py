import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from time_tracker.storage import Storage


class StorageTest(unittest.TestCase):
    def test_records_and_groups_usage_by_date(self):
        temp_root = Path("build") / "test-tmp"
        temp_root.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=temp_root) as temp_dir:
            db_path = Path(temp_dir) / "test_time_tracker.db"
            storage = Storage(db_path)
            storage.record_event(
                "Code.exe",
                datetime(2026, 5, 22, 9, 0, 0),
                datetime(2026, 5, 22, 9, 5, 0),
                300,
            )
            storage.record_event(
                "Code.exe",
                datetime(2026, 5, 22, 10, 0, 0),
                datetime(2026, 5, 22, 10, 2, 0),
                120,
            )
            storage.record_event(
                "WindowsTerminal.exe",
                datetime(2026, 5, 22, 11, 0, 0),
                datetime(2026, 5, 22, 11, 1, 0),
                60,
            )

            usage = storage.usage_for_date("2026-05-22")

            self.assertEqual(
                usage,
                [
                    ("Code", 420),
                    ("WindowsTerminal", 60),
                ],
            )

    def test_exe_suffix_stripping_and_aggregation(self):
        temp_root = Path("build") / "test-tmp"
        temp_root.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=temp_root) as temp_dir:
            db_path = Path(temp_dir) / "test_time_tracker.db"
            storage = Storage(db_path)
            
            storage.record_event(
                "chrome.exe",
                datetime(2026, 5, 22, 9, 0, 0),
                datetime(2026, 5, 22, 9, 5, 0),
                300,
            )
            storage.record_event(
                "chrome",
                datetime(2026, 5, 22, 10, 0, 0),
                datetime(2026, 5, 22, 10, 2, 0),
                120,
            )
            storage.record_event(
                "CHROME.EXE",
                datetime(2026, 5, 22, 11, 0, 0),
                datetime(2026, 5, 22, 11, 1, 0),
                60,
            )

            usage = storage.usage_for_date("2026-05-22")
            self.assertEqual(len(usage), 1)
            self.assertEqual(usage[0][0].lower(), "chrome")
            self.assertEqual(usage[0][1], 480)


if __name__ == "__main__":
    unittest.main()
