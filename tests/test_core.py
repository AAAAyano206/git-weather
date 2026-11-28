import datetime

from gitweather import core


def make(day, subject="feat: x", insertions=10, deletions=2):
    return {"day": day, "subject": subject, "insertions": insertions, "deletions": deletions}


TODAY = datetime.date(2026, 11, 28)


def test_kind_for_thresholds():
    assert core.kind_for(0) == "clear"
    assert core.kind_for(1) == "cloudy"
    assert core.kind_for(2) == "cloudy"
    assert core.kind_for(3) == "overcast"
    assert core.kind_for(5) == "overcast"
    assert core.kind_for(6) == "rain"
    assert core.kind_for(9) == "rain"
    assert core.kind_for(10) == "storm"


def test_classify():
    assert core.classify("feat: 加一个功能") == "feat"
    assert core.classify("fix: 补洞") == "fix"
    assert core.classify("Docs: 写说明") == "docs"
    assert core.classify("refactor: 搬家") == "refactor"
    assert core.classify("Merge branch 'main'") == "other"
    assert core.classify("") == "other"


def test_build_core_numbers():
    entries = [
        make(TODAY.isoformat(), "feat: a", 120, 10),
        make(TODAY.isoformat(), "fix: b", 20, 5),
        make((TODAY - datetime.timedelta(days=1)).isoformat(), "docs: c", 5, 0),
    ]
    report = core.build(entries, days=7, today=TODAY)
    assert report["commits"] == 2
    assert report["kind"] == "cloudy"
    assert report["label"] == "多云"
    assert report["temperature"] == 18 + (155 // 200)
    assert report["streak"] == 2
    assert report["insertions"] == 140
    assert len(report["days"]) == 7
    assert report["days"][-1]["day"] == TODAY.isoformat()
    assert report["week_commits"] == 3
    assert report["humidity"] == 33


def test_build_quiet_day():
    report = core.build([], days=7, today=TODAY)
    assert report["kind"] == "clear"
    assert report["commits"] == 0
    assert report["streak"] == 0
    assert report["humidity"] == 0
    assert report["wind"] in ("无风", "微风", "顺风", "侧风", "阵风", "回旋风", "疾风", "静风")


def test_build_wind_and_storm():
    entries = [make(TODAY.isoformat(), "feat: %d" % index) for index in range(11)]
    report = core.build(entries, days=7, today=TODAY)
    assert report["kind"] == "storm"
    assert report["wind"] == "顺风"
    assert report["dominant_label"] == "新功能"


def test_streak_stops_at_gap():
    entries = [
        make(TODAY.isoformat()),
        make((TODAY - datetime.timedelta(days=2)).isoformat()),
    ]
    report = core.build(entries, days=7, today=TODAY)
    assert report["streak"] == 1
