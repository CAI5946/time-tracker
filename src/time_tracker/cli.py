import argparse
from datetime import date

from . import service
from .report import format_report
from .storage import Storage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="time_tracker")
    parser.add_argument(
        "--run-tracker",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help=argparse.SUPPRESS,
    )

    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("start", help="启动后台记录")
    subparsers.add_parser("stop", help="停止后台记录")
    subparsers.add_parser("status", help="查看运行状态")

    report_parser = subparsers.add_parser("report", help="查看今日报告")
    report_parser.add_argument(
        "--date",
        default=date.today().isoformat(),
        help="报告日期，格式 YYYY-MM-DD",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.run_tracker:
        return service.run_tracker_process()

    if args.command == "start":
        print(service.start())
        return 0

    if args.command == "stop":
        print(service.stop())
        return 0

    if args.command == "status":
        print(service.status())
        return 0

    if args.command == "report":
        usage = Storage().usage_for_date(args.date)
        print(format_report(usage, title=f"{args.date} 使用时长"))
        return 0

    parser.print_help()
    return 0
