"""把天气画成一张 760×420 的 SVG 卡片。"""

from xml.sax.saxutils import escape as _esc

from . import __version__

WIDTH = 760
HEIGHT = 420


def _fit(text, limit):
    text = str(text or "")
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _sun(cx, cy, r, color="#ffb347", glow=True):
    parts = []
    if glow:
        parts.append(
            '<circle cx="%s" cy="%s" r="%.1f" fill="%s" opacity="0.18"/>'
            % (cx, cy, r * 1.55, color)
        )
    parts.append('<circle cx="%s" cy="%s" r="%.1f" fill="%s"/>' % (cx, cy, r, color))
    for index in range(8):
        import math

        angle = math.pi / 4 * index
        x1 = cx + math.cos(angle) * (r + 8)
        y1 = cy + math.sin(angle) * (r + 8)
        x2 = cx + math.cos(angle) * (r + 20)
        y2 = cy + math.sin(angle) * (r + 20)
        parts.append(
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
            'stroke-width="4" stroke-linecap="round" opacity="0.75"/>'
            % (x1, y1, x2, y2, color)
        )
    return "".join(parts)


def _cloud(cx, cy, scale=1.0, color="#ffffff", opacity=0.95):
    parts = []
    for dx, dy, rx, ry in (
        (-34, 6, 26, 20),
        (0, -6, 30, 24),
        (32, 8, 24, 18),
        (0, 12, 44, 18),
    ):
        parts.append(
            '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="%s"/>'
            % (cx + dx * scale, cy + dy * scale, rx * scale, ry * scale, color, opacity)
        )
    return "".join(parts)


def _rain(cx, cy, scale=1.0):
    parts = [_cloud(cx, cy, scale)]
    for offset in (-26, 0, 26):
        parts.append(
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#4f9fe0" '
            'stroke-width="4" stroke-linecap="round" opacity="0.8"/>'
            % (
                cx + offset * scale,
                cy + 34 * scale,
                cx + (offset - 8) * scale,
                cy + 52 * scale,
            )
        )
    return "".join(parts)


def _storm(cx, cy, scale=1.0):
    parts = [_cloud(cx, cy, scale, color="#dfe8f5")]
    bolt = (
        "M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z"
        % (
            cx - 6 * scale,
            cy + 28 * scale,
            cx + 10 * scale,
            cy + 28 * scale,
            cx + 1 * scale,
            cy + 48 * scale,
            cx + 12 * scale,
            cy + 48 * scale,
            cx - 8 * scale,
            cy + 76 * scale,
            cx + 2 * scale,
            cy + 52 * scale,
        )
    )
    parts.append('<path d="%s" fill="#f7b955"/>' % bolt)
    return "".join(parts)


def _icon(kind, cx, cy, scale=1.0):
    if kind == "clear":
        return _sun(cx, cy, 34 * scale)
    if kind == "cloudy":
        return _sun(cx - 26 * scale, cy - 18 * scale, 26 * scale) + _cloud(
            cx + 8 * scale, cy + 8 * scale, scale, color="#ffffff"
        )
    if kind == "overcast":
        return (
            _cloud(cx - 14 * scale, cy - 12 * scale, scale * 0.82, color="#e7eef8", opacity=0.8)
            + _cloud(cx + 14 * scale, cy + 10 * scale, scale, color="#ffffff")
        )
    if kind == "rain":
        return _rain(cx, cy, scale)
    if kind == "storm":
        return _storm(cx, cy, scale)
    return _sun(cx, cy, 30 * scale)


def _mini_icon(kind, cx, cy, scale=0.32):
    return _icon(kind, cx, cy, scale)


def render(report):
    parts = []
    parts.append(
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d" role="img" aria-label="%s 天气卡片">'
        % (WIDTH, HEIGHT, WIDTH, HEIGHT, _esc(report.get("repo") or "repo"))
    )
    parts.append(
        """<defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#f7fbff"/>
          <stop offset="0.55" stop-color="#dcebfb"/>
          <stop offset="1" stop-color="#b9d6f2"/>
        </linearGradient>
        <linearGradient id="sunset" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="#ffd27a" stop-opacity="0.55"/>
          <stop offset="1" stop-color="#ff9a76" stop-opacity="0.25"/>
        </linearGradient>
        <clipPath id="card"><rect width="760" height="420" rx="22"/></clipPath>
      </defs>"""
    )
    parts.append('<g clip-path="url(#card)">')
    parts.append('<rect width="760" height="420" fill="url(#sky)"/>')
    parts.append('<circle cx="620" cy="70" r="150" fill="url(#sunset)"/>')
    parts.append('<circle cx="120" cy="360" r="120" fill="#ffffff" opacity="0.22"/>')
    parts.append('<g opacity="0.9">%s</g>' % _icon(report["kind"], 150, 205, 1.85))

    # 页眉
    parts.append(
        '<text x="46" y="52" font-family="monospace, \'SF Mono\', Menlo" font-size="12" '
        'letter-spacing="3" fill="#4a6b8f">%s</text>' % _esc(_fit(report["repo"], 28))
    )
    parts.append(
        '<text x="714" y="52" text-anchor="end" font-family="monospace, \'SF Mono\', Menlo" '
        'font-size="12" letter-spacing="2" fill="#4a6b8f">%s · 天气日报</text>' % report["today"]
    )
    parts.append('<line x1="46" y1="66" x2="714" y2="66" stroke="#8fb3d6" stroke-opacity="0.45"/>')

    # 温度与天气
    parts.append(
        '<text x="330" y="150" font-family="-apple-system, \'PingFang SC\', sans-serif" '
        'font-size="66" font-weight="700" fill="#1d3b5c">%d°C</text>' % report["temperature"]
    )
    parts.append(
        '<text x="332" y="192" font-family="-apple-system, \'PingFang SC\', sans-serif" '
        'font-size="24" fill="#2f6b9a">%s %s</text>' % (report["icon"], report["label"])
    )
    parts.append(
        '<text x="332" y="220" font-family="-apple-system, \'PingFang SC\', sans-serif" '
        'font-size="13" fill="#5d7f9e">%s</text>' % _esc(report["line"])
    )

    # 统计
    stats = [
        ("湿度", "%d%%" % report["humidity"]),
        ("风向", report["wind"]),
        ("今日提交", "%d 次" % report["commits"]),
        ("连续", "%d 天" % report["streak"]),
    ]
    for index, (label, value) in enumerate(stats):
        x = 332 + index * 96
        parts.append(
            '<text x="%d" y="266" font-family="monospace" font-size="10" letter-spacing="2" '
            'fill="#7f9cb8">%s</text>' % (x, label)
        )
        parts.append(
            '<text x="%d" y="288" font-family="-apple-system, \'PingFang SC\', sans-serif" '
            'font-size="17" font-weight="600" fill="#25496d">%s</text>' % (x, _esc(value))
        )

    # 七日预报
    parts.append('<line x1="46" y1="318" x2="714" y2="318" stroke="#8fb3d6" stroke-opacity="0.4"/>')
    week = report["days"][-7:]
    cell = 95
    for index, row in enumerate(week):
        x = 46 + index * cell + cell / 2
        is_today = index == len(week) - 1
        parts.append(
            '<rect x="%.1f" y="332" width="84" height="56" rx="12" fill="%s" '
            'fill-opacity="%s" stroke="%s" stroke-opacity="0.25"/>'
            % (
                x - 42,
                "#ffffff" if is_today else "#ffffff",
                0.72 if is_today else 0.35,
                "#5d8fbf",
            )
        )
        parts.append(
            '<text x="%.1f" y="350" text-anchor="middle" font-family="monospace" font-size="10" '
            'fill="#6d8dab">%s</text>'
            % (x, "今天" if is_today else "周" + row["weekday"])
        )
        parts.append(
            '<text x="%.1f" y="372" text-anchor="middle" font-size="15">%s</text>'
            % (x, row["icon"])
        )
        parts.append(
            '<text x="%.1f" y="384" text-anchor="middle" font-family="monospace" font-size="10" '
            'fill="#4a6b8f">%d 次</text>' % (x, row["commits"])
        )

    parts.append(
        '<text x="46" y="408" font-family="-apple-system, \'PingFang SC\', sans-serif" '
        'font-size="11" fill="#6d8dab">%d 天里 %d 次提交 · 每次落笔都是一阵风</text>'
        % (len(report["days"]), sum(row["commits"] for row in report["days"]))
    )
    parts.append(
        '<text x="714" y="408" text-anchor="end" font-family="monospace" font-size="11" '
        'fill="#6d8dab">git-weather %s</text>' % __version__
    )
    parts.append("</g>")
    parts.append("</svg>")
    return "\n".join(parts)
