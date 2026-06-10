import sys

from time_tracker.cli import main


def _should_launch_gui() -> bool:
    if "--gui" in sys.argv or "--startup" in sys.argv:
        return True
    if getattr(sys, "frozen", False) and len(sys.argv) == 1:
        return True
    return False


if __name__ == "__main__":
    if _should_launch_gui():
        from time_tracker.gui.app import run_gui

        run_gui()
        raise SystemExit(0)
    raise SystemExit(main())
