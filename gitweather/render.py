"""终端里的天气日报。"""

import os

from . import core

KW = {"clear": "晴", "cloudy": "多云", "overcast": "阴", "rain": "小雨", "storm": "雷暴"}


def supports_color(stream=None):
    stream = stream or os.environ.get("NO_COLOR") and None
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    return bool(getattr(stream, "isatty", lambda: False)())


def _bar(value, top, width=18):
    top = max(1, top)
    filled = int(round(width * min(value, top) / top))
    return "✦" * filled + "·" * (width - filled)


def format_report(report):
    lines = []
    lines.append("🌦  %s · %s 天气日报" % (report["repo"], report["today"]))
    lines.append("")
    lines.append(
        "  %s %s   %d°C   湿度 %d%%   %s（%s）"
        % (
            report["icon"],
            report["label"],
            report["temperature"],
            report["humidity"],
            report["wind"],
            report["dominant_label"],
        )
    )
    lines.append("  %s" % report["line"])
    lines.append("")
    lines.append(
        "  今天 %d 次提交 · +%d / -%d 行 · 连续 %d 天有提交"
        % (
            report["commits"],
            report["insertions"],
            report["deletions"],
            report["streak"],
        )
    )
    lines.append("  最近七天 %d 次提交" % report["week_commits"])
    lines.append("")
    lines.append("  近七天：")
    top = max([row["commits"] for row in report["days"][-7:]] + [1])
    for row in report["days"][-7:]:
        mark = "今天" if row is report["days"][-1] else "周" + row["weekday"]
        lines.append(
            "    %s %s %s  %s %d"
            % (row["day"][5:], mark, row["icon"], _bar(row["commits"], top), row["commits"])
        )
    return "\n".join(lines)


def format_forecast(report):
    lines = []
    lines.append("🌦  %s · 最近 %d 天" % (report["repo"], len(report["days"])))
    lines.append("")
    lines.append("    日期        天气    提交   增减")
    for row in report["days"]:
        lines.append(
            "    %s  %s %-4s  %3d   +%d/-%d"
            % (
                row["day"],
                row["icon"],
                KW[row["kind"]],
                row["commits"],
                row["insertions"],
                row["deletions"],
            )
        )
    return "\n".join(lines)
