<p align="center">
  <img src="weather.svg" alt="仓库今天的天气" width="760">
</p>

# 🌦 git-weather

[![test](https://github.com/AAAAyano206/git-weather/actions/workflows/test.yml/badge.svg)](https://github.com/AAAAyano206/git-weather/actions/workflows/test.yml)
[![release](https://img.shields.io/github/v/release/AAAAyano206/git-weather?label=release&color=ff69b4)](https://github.com/AAAAyano206/git-weather/releases)
[![weather card](https://github.com/AAAAyano206/git-weather/actions/workflows/weather-card.yml/badge.svg)](https://github.com/AAAAyano206/git-weather/actions/workflows/weather-card.yml)

> 把仓库的提交量翻译成天气日报。

`git-weather` 读一个仓库的 git 日志，按天统计提交：今天提交多，天气就热闹一点；
再把增删行数变成气温、fix 比例变成湿度、主导的提交类型变成风向。终端能看，也能画成卡片。

```
🌦  git-weather · 2026-11-28 天气日报

  ⛈ 雷暴   24°C   湿度 33%   侧风（修修补补）
  今天是真的拼

  今天 7 次提交 · +812 / -204 行 · 连续 3 天有提交
  最近七天 19 次提交

  近七天：
    11-22 周一 ☀️ ✦················· 0
    11-23 周二 🌤 ✦✦✦··············· 2
    ...
```

## 天气对照表

| 今天的提交数 | 天气 |
| --- | --- |
| 0 | ☀️ 晴 |
| 1–2 | 🌤️ 多云 |
| 3–5 | ☁️ 阴 |
| 6–9 | 🌧️ 小雨 |
| ≥10 | ⛈️ 雷暴 |

- **气温**：18°C 起，按今天增删行数往上加，最多 +12°C。
- **湿度**：最近七天里 `fix` 提交的占比。
- **风向**：最近七天最常见的提交类型——feat 顺风、fix 侧风、docs 微风、test 阵风、refactor 回旋风、perf 疾风、chore 静风。

## 安装

```bash
pipx install git-weather
# 或者
uv tool install git-weather
```

从源码：

```bash
git clone git@github.com:AAAAyano206/git-weather.git
cd git-weather
python -m venv .venv && . .venv/bin/activate
pip install -e .
```

## 用法

```bash
weather                      # 今天的天气（默认命令）
weather forecast --days 30   # 最近 30 天的逐日天气
weather card                 # 生成 weather.svg
weather card -o sky.svg
weather json --pretty        # 机器可读的日报
```

| 参数 | 说明 |
| --- | --- |
| `--repo PATH` | 仓库路径（默认当前目录） |
| `--days N` | 统计多少天（默认 14） |
| `--no-color` | 不要颜色 |

## 统计整个账号（可选）

默认只看当前仓库。想让天气代表「最近写了多少代码」，加上 `--github`：

```bash
weather --github AAAAyano206 weather
weather --github AAAAyano206 card -o weather.svg
```

会通过 GitHub API 拉取该账号最近 14 天的提交（公开仓库，按 `--days` 调整），
配好 `GITHUB_TOKEN` 还能提高频率上限；没有 token 也能跑，只是请求额度低一些。

## 每天自动更新卡片

`.github/workflows/weather-card.yml` 每天 08:00（北京时间）和 push 时重新画一张 `weather.svg`，
有变化就由 bot 提交。晴天的时候卡片几乎不变，所以平时不会太吵。

## 发版

1. 改 `pyproject.toml` 和包里 `__init__.py` 的版本号，在 `CHANGELOG.md` 顶部补一段 `## v0.2.0`
2. `git tag -a v0.2.0 -m "v0.2.0" && git push origin v0.2.0`
3. `release` 工作流会自动跑测试、构建 wheel/sdist，并按 CHANGELOG 生成中文 Release

要重发已有版本，就在 Actions 里手动跑 `release`、填上 tag——会更新那次 Release 的说明和附件。

## 开发

```
gitweather/
  git_utils.py  读 git log（sha、日期、标题、增删行数）
  core.py       提交 → 天气 / 气温 / 湿度 / 风向
  render.py     终端日报
  card.py       SVG 天气卡片
  cli.py        命令行
tests/          pytest
```

```bash
pip install -e .
pip install pytest
pytest -q
```

## License

MIT
