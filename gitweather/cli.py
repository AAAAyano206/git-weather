"""命令行入口。"""

import argparse
import json
import os
import sys

from . import __version__, card, core, git_utils, remote, render


def _report(args):
    login = getattr(args, "github", None)
    if login:
        entries = remote.commits(
            login,
            days=args.days,
            token=os.environ.get("GITHUB_TOKEN", ""),
        )
        report = core.build(entries, days=args.days)
        report["repo"] = "%s（整个账号）" % login
        return report
    entries = git_utils.log_entries(args.repo)
    report = core.build(entries, days=args.days)
    report["repo"] = git_utils.repo_name(args.repo)
    return report


def cmd_weather(args):
    print(render.format_report(_report(args)))
    return 0


def cmd_forecast(args):
    print(render.format_forecast(_report(args)))
    return 0


def cmd_card(args):
    report = _report(args)
    output = args.output or "weather.svg"
    with open(output, "w", encoding="utf-8") as handle:
        handle.write(card.render(report))
    print("天气卡片写好了：%s" % output)
    return 0


def cmd_json(args):
    print(json.dumps(_report(args), ensure_ascii=False, indent=2 if args.pretty else None, sort_keys=args.pretty))
    return 0


def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--repo", default=".", help="仓库路径（默认当前目录）")
    common.add_argument("--days", type=int, default=14, help="统计多少天（默认 14）")
    common.add_argument("--no-color", action="store_true", help="不要颜色")
    common.add_argument("--github", metavar="LOGIN", help="统计整个 GitHub 账号的提交")

    # 子命令里同名参数不设默认值，免得把全局参数覆盖掉
    sub_common = argparse.ArgumentParser(add_help=False)
    sub_common.add_argument("--repo", default=argparse.SUPPRESS)
    sub_common.add_argument("--days", type=int, default=argparse.SUPPRESS)
    sub_common.add_argument("--no-color", action="store_true", default=argparse.SUPPRESS)
    sub_common.add_argument("--github", default=argparse.SUPPRESS)

    parser = argparse.ArgumentParser(
        prog="weather",
        description="把仓库的提交量翻译成天气日报。",
        parents=[common],
    )
    parser.add_argument("--version", action="version", version="git-weather %s" % __version__)
    sub = parser.add_subparsers(dest="command")

    weather = sub.add_parser("weather", parents=[sub_common], help="今天的天气（默认）")
    weather.set_defaults(func=cmd_weather)

    forecast = sub.add_parser("forecast", parents=[sub_common], help="最近几天的天气")
    forecast.set_defaults(func=cmd_forecast)

    card_parser = sub.add_parser("card", parents=[sub_common], help="生成 weather.svg")
    card_parser.add_argument("-o", "--output", help="输出文件（默认 weather.svg）")
    card_parser.set_defaults(func=cmd_card)

    as_json = sub.add_parser("json", parents=[sub_common], help="吐成 json")
    as_json.add_argument("--pretty", action="store_true", help="缩进美化")
    as_json.set_defaults(func=cmd_json)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        args = parser.parse_args(["weather"] + list(argv or sys.argv[1:]))
    try:
        return args.func(args)
    except (git_utils.WeatherError, remote.RemoteError) as exc:
        print("天气读不出来：%s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
