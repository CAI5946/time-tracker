import unittest

from time_tracker.report import format_report


class ReportTest(unittest.TestCase):
    def test_formats_usage_as_sorted_terminal_bar_chart(self):
        output = format_report(
            [
                ("WindowsTerminal.exe", 60),
                ("Code.exe", 420),
            ],
            title="今日使用时长",
        )

        lines = output.splitlines()

        self.assertEqual(lines[0], "今日使用时长")
        self.assertIn("Code.exe", lines[1])
        self.assertIn("7m", lines[1])
        self.assertIn("█", lines[1])
        self.assertIn("WindowsTerminal.exe", lines[2])
        self.assertIn("1m", lines[2])

    def test_formats_empty_usage_concisely(self):
        self.assertEqual(format_report([], title="今日使用时长"), "今日使用时长\n无数据")


if __name__ == "__main__":
    unittest.main()
