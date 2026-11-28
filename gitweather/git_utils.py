"""和 git 打交道的最小封装。"""

import os
import subprocess


class WeatherError(RuntimeError):
    """git 不听话的时候抛这个。"""


def _run(args, cwd=None):
    try:
        proc = subprocess.run(
            ["git"] + args,
            cwd=cwd,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        raise WeatherError("找不到 git，先装一个吧")
    if proc.returncode != 0:
        message = (proc.stderr or proc.stdout or "").strip()
        raise WeatherError(message or "git 命令失败了")
    return proc.stdout


def repo_root(cwd=None):
    return _run(["rev-parse", "--show-toplevel"], cwd).strip()


def repo_name(cwd=None):
    return os.path.basename(repo_root(cwd))


def log_entries(cwd=None, limit=4000):
    """读提交：sha、日期、标题、增删行数。

    用 \\x1e 分隔提交、\\x1f 分隔字段，numstat 的每个文件一行。
    """
    output = _run(
        [
            "log",
            "-n",
            str(limit),
            "--date=short",
            "--pretty=format:%x1e%H%x1f%ad%x1f%s",
            "--numstat",
        ],
        cwd,
    )
    entries = []
    for chunk in output.split("\x1e"):
        chunk = chunk.strip("\n")
        if not chunk.strip():
            continue
        head, _, rest = chunk.partition("\n")
        fields = head.split("\x1f")
        if len(fields) < 3:
            continue
        sha, day, subject = fields[0], fields[1], fields[2]
        insertions = deletions = files = 0
        for line in rest.splitlines():
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            files += 1
            if parts[0].isdigit():
                insertions += int(parts[0])
            if parts[1].isdigit():
                deletions += int(parts[1])
        entries.append(
            {
                "sha": sha,
                "day": day,
                "subject": subject,
                "insertions": insertions,
                "deletions": deletions,
                "files": files,
            }
        )
    return entries
