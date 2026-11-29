"""remote 模块：不联网，用假数据把 GitHub API 的解析跑一遍。"""

import pytest

from gitweather import remote
from gitweather.cli import main


def fake_get(url, token="", timeout=30):
    if "/repos?" in url:
        return [{"full_name": "u/one"}, {"full_name": "u/two"}]
    if "/commits?" in url and "/u/one/" in url:
        return [
            {"sha": "b" * 40, "commit": {"message": "fix: 修一下\n\n细节", "author": {"date": "2026-11-28T10:00:00Z"}}},
            {"sha": "a" * 40, "commit": {"message": "feat: 加一点", "author": {"date": "2026-11-27T09:00:00Z"}}},
        ]
    if "/commits?" in url and "/u/two/" in url:
        return [
            {"sha": "a" * 40, "commit": {"message": "feat: 加一点", "author": {"date": "2026-11-27T09:00:00Z"}}},
            {"sha": "c" * 40, "commit": {"message": "docs: 写文档", "author": {"date": "2026-11-28T12:00:00Z"}}},
        ]
    if "/commits/" in url:
        return {"stats": {"additions": 10, "deletions": 2}, "files": [{"filename": "x"}, {"filename": "y"}]}
    return None


def test_commits_dedupes_and_sorts(monkeypatch):
    monkeypatch.setattr(remote, "_get", fake_get)
    entries = remote.commits("u", days=7, token="t")
    assert [entry["sha"][:1] for entry in entries] == ["a", "b", "c"]
    assert entries[0]["day"] == "2026-11-27"
    assert entries[0]["subject"] == "feat: 加一点"
    assert entries[0]["insertions"] == 10
    assert entries[0]["files"] == 2


def test_commits_without_stats(monkeypatch):
    monkeypatch.setattr(remote, "_get", fake_get)
    entries = remote.commits("u", days=7, token="t", with_stats=False)
    assert all(entry["insertions"] == 0 for entry in entries)


def test_token_falls_back_to_env(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "from-env")
    assert remote._token("") == "from-env"
    assert remote._token("given") == "given"


def test_unknown_user_raises(monkeypatch):
    monkeypatch.setattr(remote, "_get", lambda *a, **k: None)
    with pytest.raises(remote.RemoteError):
        remote.list_repos("nobody", "t")


def test_cli_github_mode(monkeypatch, capsys):
    entries = [
        {"sha": "a", "day": "2026-11-29", "subject": "feat: 一点", "insertions": 4, "deletions": 0, "files": 1},
        {"sha": "b", "day": "2026-11-29", "subject": "fix: 一点", "insertions": 2, "deletions": 1, "files": 1},
    ]
    monkeypatch.setattr("gitweather.cli.remote.commits", lambda *a, **k: entries)
    assert main(["--github", "somebody", "weather"]) == 0
    out = capsys.readouterr().out
    assert "somebody（整个账号）" in out
    assert "次提交" in out


def test_cli_github_error(monkeypatch, capsys):
    def boom(*args, **kwargs):
        raise remote.RemoteError("连不上 GitHub")

    monkeypatch.setattr("gitweather.cli.remote.commits", boom)
    assert main(["--github", "somebody", "weather"]) == 2
    assert "连不上 GitHub" in capsys.readouterr().err
