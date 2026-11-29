"""从 GitHub API 读整个账号的提交，跨仓库统计天气。

本地 `git log` 只能看一个仓库；这个模块用公开 API 把一个账号最近的
提交都捞出来，让天气代表「你最近写了多少代码」，而不是某个仓库。
"""

import datetime as dt
import json
import os
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://api.github.com"


class RemoteError(RuntimeError):
    """GitHub 不配合的时候抛这个。"""


def _token(explicit=""):
    return explicit or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""


def _get(url, token="", timeout=30):
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "git-weather",
        },
    )
    if token:
        request.add_header("Authorization", "token " + token)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 404):
            return None
        raise RemoteError("GitHub 返回 %s：%s" % (exc.code, exc.reason))
    except (urllib.error.URLError, OSError) as exc:
        raise RemoteError("连不上 GitHub：%s" % exc)


def list_repos(login, token="", limit=100):
    """账号名下的仓库（公开的才能读到）。"""
    data = _get(
        "%s/users/%s/repos?per_page=100&sort=pushed&type=owner" % (API, login),
        token,
    )
    if data is None:
        raise RemoteError("读不到用户 %s 的仓库，检查名字或 token 权限" % login)
    return [item["full_name"] for item in data[:limit]]


def _commit_detail(full_name, sha, token):
    return _get("%s/repos/%s/commits/%s" % (API, full_name, sha), token)


def commits(login, days=14, token="", repos=None, workers=6, with_stats=True):
    """账号最近 days 天的提交，格式和 git_utils.log_entries 一致。"""
    token = _token(token)
    since = (dt.datetime.utcnow() - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    names = list(repos) if repos is not None else list_repos(login, token)

    found = {}
    for full_name in names:
        items = _get(
            "%s/repos/%s/commits?author=%s&since=%s&per_page=100"
            % (API, full_name, login, since),
            token,
        )
        for item in items or []:
            sha = item.get("sha", "")
            if sha and sha not in found:
                found[sha] = (full_name, item)

    def build(pair):
        full_name, item = pair
        info = item.get("commit") or {}
        date = ((info.get("author") or info.get("committer") or {}).get("date") or "")[:10]
        message = info.get("message") or ""
        entry = {
            "sha": item.get("sha", ""),
            "day": date,
            "subject": message.splitlines()[0] if message else "",
            "insertions": 0,
            "deletions": 0,
            "files": 0,
        }
        if with_stats:
            detail = _commit_detail(full_name, item.get("sha", ""), token)
            if detail:
                stats = detail.get("stats") or {}
                entry["insertions"] = int(stats.get("additions") or 0)
                entry["deletions"] = int(stats.get("deletions") or 0)
                entry["files"] = len(detail.get("files") or [])
        return entry

    pairs = list(found.values())
    if with_stats and pairs:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            entries = list(pool.map(build, pairs))
    else:
        entries = [build(pair) for pair in pairs]

    entries.sort(key=lambda row: (row["day"], row["sha"]))
    return entries
