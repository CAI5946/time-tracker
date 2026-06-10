def format_duration(seconds: int) -> str:
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    if hours:
        return f"{hours}h{minutes}m"
    if minutes:
        return f"{minutes}m"
    return f"{seconds}s"


def format_report(
    usage: list[tuple[str, int]],
    title: str = "今日使用时长",
    width: int = 24,
) -> str:
    if not usage:
        return f"{title}\n无数据"

    sorted_usage = sorted(usage, key=lambda item: (-item[1], item[0].lower()))
    max_seconds = max(seconds for _, seconds in sorted_usage) or 1
    name_width = min(max(len(name) for name, _ in sorted_usage), 28)
    lines = [title]

    for app_name, seconds in sorted_usage:
        bar_length = max(1, round(seconds / max_seconds * width))
        bar = "█" * bar_length
        display_name = app_name[:name_width]
        lines.append(
            f"{display_name:<{name_width}} {format_duration(seconds):>6} {bar}"
        )

    return "\n".join(lines)
