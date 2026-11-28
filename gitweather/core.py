"""仓库天气：把每天的提交量翻译成天气。"""

import datetime

WEATHERS = [
    {"kind": "clear", "label": "晴", "icon": "☀️", "line": "适合出门写代码"},
    {"kind": "cloudy", "label": "多云", "icon": "🌤️", "line": "偶尔有提交飘过"},
    {"kind": "overcast", "label": "阴", "icon": "☁️", "line": "云层很厚，有点闷"},
    {"kind": "rain", "label": "小雨", "icon": "🌧️", "line": "键盘声像雨点"},
    {"kind": "storm", "label": "雷暴", "icon": "⛈️", "line": "今天是真的拼"},
]

BY_KIND = {weather["kind"]: weather for weather in WEATHERS}

TYPES = ("feat", "fix", "docs", "test", "refactor", "perf", "chore")

TYPE_LABEL = {
    "feat": "新功能",
    "fix": "修修补补",
    "docs": "写文档",
    "test": "补测试",
    "refactor": "重构",
    "perf": "调性能",
    "chore": "打杂",
    "other": "说不清",
}

TYPE_WIND = {
    "feat": "顺风",
    "fix": "侧风",
    "docs": "微风",
    "test": "阵风",
    "refactor": "回旋风",
    "perf": "疾风",
    "chore": "静风",
    "other": "无风",
}


def kind_for(commits):
    """提交越多，天气越热闹。"""
    if commits <= 0:
        return "clear"
    if commits <= 2:
        return "cloudy"
    if commits <= 5:
        return "overcast"
    if commits <= 9:
        return "rain"
    return "storm"


def classify(subject):
    """从 "feat: xxx" 里认出提交类型。"""
    text = (subject or "").strip().lower()
    if not text:
        return "other"
    head = text.split(":", 1)[0].strip() if ":" in text else text.split(" ", 1)[0]
    for key in TYPES:
        if head == key:
            return key
    return "other"


def group_by_day(entries):
    days = {}
    for entry in entries:
        day = entry["day"]
        info = days.setdefault(
            day, {"commits": 0, "insertions": 0, "deletions": 0, "types": {}}
        )
        info["commits"] += 1
        info["insertions"] += int(entry.get("insertions") or 0)
        info["deletions"] += int(entry.get("deletions") or 0)
        kind = classify(entry.get("subject"))
        info["types"][kind] = info["types"].get(kind, 0) + 1
    return days


def _dominant(types):
    if not types:
        return "other"
    return sorted(types.items(), key=lambda item: (-item[1], item[0]))[0][0]


def _streak(days):
    streak = 0
    for day in reversed(days):
        if day["commits"] <= 0:
            break
        streak += 1
    return streak


def build(entries, days=14, today=None):
    """entries 来自 git log，返回一份可以渲染的天气报告。"""
    today = today or datetime.date.today()
    grouped = group_by_day(entries)
    series = []
    empty = {"commits": 0, "insertions": 0, "deletions": 0, "types": {}}
    for offset in range(days - 1, -1, -1):
        day = today - datetime.timedelta(days=offset)
        info = grouped.get(day.isoformat(), empty)
        kind = kind_for(info["commits"])
        series.append(
            {
                "day": day.isoformat(),
                "weekday": "一二三四五六日"[day.weekday()],
                "commits": info["commits"],
                "insertions": info["insertions"],
                "deletions": info["deletions"],
                "kind": kind,
                "icon": BY_KIND[kind]["icon"],
            }
        )

    today_row = series[-1]
    churn = today_row["insertions"] + today_row["deletions"]
    temperature = 18 + min(12, churn // 200)
    week = series[-7:]
    week_types = {}
    for row in week:
        info = grouped.get(row["day"], empty)
        for key, value in info["types"].items():
            week_types[key] = week_types.get(key, 0) + value
    total_week = sum(week_types.values())
    fix_share = week_types.get("fix", 0) / total_week if total_week else 0.0
    dominant = _dominant(week_types)
    weather = BY_KIND[today_row["kind"]]

    return {
        "repo": "",
        "today": today.isoformat(),
        "days": series,
        "kind": today_row["kind"],
        "label": weather["label"],
        "icon": weather["icon"],
        "line": weather["line"],
        "temperature": temperature,
        "humidity": int(round(fix_share * 100)),
        "wind": TYPE_WIND.get(dominant, "无风"),
        "dominant": dominant,
        "dominant_label": TYPE_LABEL.get(dominant, "说不清"),
        "commits": today_row["commits"],
        "insertions": today_row["insertions"],
        "deletions": today_row["deletions"],
        "week_commits": sum(row["commits"] for row in week),
        "streak": _streak(series),
    }
