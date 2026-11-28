import json
import subprocess

import pytest

from gitweather.cli import main


def git(repo, *args, **kwargs):
    env = {
        "GIT_AUTHOR_NAME": "ayano",
        "GIT_AUTHOR_EMAIL": "ayano@example.com",
        "GIT_COMMITTER_NAME": "ayano",
        "GIT_COMMITTER_EMAIL": "ayano@example.com",
        "HOME": str(repo.parent),
        "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin",
    }
    subprocess.run(["git"] + list(args), cwd=str(repo), check=True, capture_output=True, env=env, **kwargs)


@pytest.fixture()
def repo(tmp_path):
    path = tmp_path / "weather-demo"
    path.mkdir()
    git(path, "init", "-q", "-b", "main")
    (path / "a.txt").write_text("hello\n", encoding="utf-8")
    git(path, "add", "a.txt")
    git(path, "commit", "-q", "-m", "feat: 第一阵风")
    (path / "b.txt").write_text("world\n", encoding="utf-8")
    git(path, "add", "b.txt")
    git(path, "commit", "-q", "-m", "fix: 补一阵小雨")
    return path


def test_weather_output(repo, capsys):
    assert main(["--repo", str(repo), "weather"]) == 0
    out = capsys.readouterr().out
    assert "天气日报" in out
    assert "次提交" in out
    assert "°C" in out


def test_forecast_output(repo, capsys):
    assert main(["--repo", str(repo), "forecast", "--days", "3"]) == 0
    out = capsys.readouterr().out
    assert "最近 3 天" in out


def test_card_is_written(repo, tmp_path, capsys):
    output = tmp_path / "weather.svg"
    assert main(["--repo", str(repo), "card", "-o", str(output)]) == 0
    svg = output.read_text(encoding="utf-8")
    assert svg.startswith("<svg")
    assert "天气日报" in svg
    assert "weather-demo" in svg


def test_json_output(repo, capsys):
    assert main(["--repo", str(repo), "json", "--pretty"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["commits"] == 2
    assert data["repo"] == "weather-demo"
    assert len(data["days"]) == 14


def test_missing_repo_returns_2(tmp_path, capsys):
    code = main(["--repo", str(tmp_path / "nope"), "weather"])
    assert code == 2
    assert "天气读不出来" in capsys.readouterr().err


def test_version(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])
    assert excinfo.value.code == 0
    assert "git-weather 0.1.0" in capsys.readouterr().out
