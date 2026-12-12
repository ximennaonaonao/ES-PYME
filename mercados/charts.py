"""Gráficos SVG autónomos. No se necesitan tipografías ni recursos externos."""

from html import escape

INK, MUTED, LINE, TEAL = "#142637", "#586e80", "#dce5eb", "#008979"
REGIONS = {"UE-27": TEAL, "América Latina": "#e98832", "CCG": "#9957cc", "Asia": "#4279df"}
TOP, STEP = 220, 48
SOURCE = "Datos del Banco Mundial (WDI) y UN Comtrade"


def _text(x, y, label, size=17, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">{escape(str(label))}</text>')


def _line(x1, y1, x2, y2, color=LINE, width=1):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="{width}"/>')


def _frame(title, subtitle, profile, total, bottom):
    count = "1 destino evaluado" if total == 1 else f"{total} destinos evaluados"
    height = bottom + 90
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="{height}" '
        f'viewBox="0 0 1160 {height}" font-family="Arial, Helvetica, sans-serif" '
        'role="img" aria-labelledby="title description">',
        f'<title id="title">{escape(title)} · {escape(profile)}</title>',
        f'<desc id="description">{escape(subtitle)} {count}.</desc>',
        '<rect width="100%" height="100%" fill="white"/>',
        _text(52, 52, "Atlas", 24, TEAL, 700),
        _line(130, 32, 130, 57),
        _text(153, 51, profile, 18, INK, 700),
        _text(1108, 51, count, 16, MUTED, 400, "end"),
        _text(52, 109, title, 35, INK, 700),
        _text(52, 145, subtitle, 18, MUTED),
        _line(52, 171, 1108, 171),
        _line(52, bottom, 1108, bottom),
        _text(1108, bottom + 48, SOURCE, 15, MUTED, 400, "end"),
    ]


def _ranking(items, bottom):
    chart = [_text(52, 204, "Puesto", 15, MUTED, 700),
             _text(128, 204, "Mercado", 15, MUTED, 700),
             _text(1108, 204, "Índice", 15, MUTED, 700, "end")]
    for tick in range(0, 101, 20):
        x = 390 + 6 * tick
        chart += [_text(x, 204, tick, 15, MUTED, 400, "middle"), _line(x, TOP, x, bottom)]
    for i, row in enumerate(items):
        y = TOP + i * STEP + STEP // 2
        score = row["score"]
        color = REGIONS.get(row["region"], INK)
        chart += [
            _text(77, y + 6, row["rank"], 17, MUTED, 700, "middle"),
            _text(128, y + 6, row["market"], 18, INK, 700),
            f'<rect x="390" y="{y-9}" width="{score*6:.4f}" height="18" rx="3" '
            f'fill="{color}"><title>{escape(row["region"])} · {str(score).replace(".", ",")}</title></rect>',
            _text(1108, y + 6, f"{score:.2f}".replace(".", ","), 19, INK, 700, "end"),
        ]
    for x, (label, color) in zip((52, 163, 343, 430), REGIONS.items()):
        chart += [f'<rect x="{x}" y="{bottom+35}" width="14" height="14" rx="3" fill="{color}"/>',
                  _text(x + 22, bottom + 48, label, 15)]
    return chart


def _sensitivity(items, bottom):
    # La misma escala a ambos lados de cero. El puesto 1 es el mejor.
    maximum = max(max(r["rank"] - r["best"], r["worst"] - r["rank"]) for r in items)
    scale = 170 / max(1, maximum)
    chart = [_text(52, 204, "Mercado", 15, MUTED, 700), _line(538, TOP, 538, bottom)]
    for x, label in [(419, "Puestos perdidos"), (538, "0"), (657, "Puestos ganados"),
                     (838, "Peor"), (960, "Base"), (1082, "Mejor")]:
        chart.append(_text(x, 204, label, 15, MUTED, 700, "middle"))
    for i, row in enumerate(items):
        y = TOP + i * STEP + STEP // 2
        if i:
            chart.append(_line(52, y - STEP // 2, 1108, y - STEP // 2, "#edf2f5"))
        chart.append(_text(52, y + 6, row["market"], 18, INK, 700))
        for change, color, ink in [(row["rank"] - row["worst"], "#e98832", "#a14b12"),
                                   (row["rank"] - row["best"], TEAL, "#006e61")]:
            if change:
                x = 538 + scale * change
                dx = 13 if change > 0 else -13
                chart += [_line(538, y, x, y, color, 12),
                          _text(x + dx, y + 5, f"{change:+d}".replace("-", "−"),
                                16, ink, 700, "start" if change > 0 else "end")]
        chart += [f'<circle cx="538" cy="{y}" r="5" fill="{INK}"/>',
                  _text(838, y + 6, row["worst"], 18, MUTED, 400, "middle"),
                  _text(960, y + 6, row["rank"], 19, INK, 700, "middle"),
                  _text(1082, y + 6, row["best"], 18, MUTED, 400, "middle")]
    chart.append(_text(52, bottom + 48, "Los tres puestos son globales. El 1 es el mejor.", 15, MUTED))
    return chart


def render(rows, profile_name, directory):
    """Exportar las diez mejores puntuaciones y los diez intervalos más amplios."""
    ranked = [r for r in (rows or []) if r.get("score") is not None and r.get("rank") is not None]
    ranked.sort(key=lambda r: (r["rank"], r["iso3"]))
    intervals = [r for r in ranked if r.get("best") is not None and r.get("worst") is not None]
    intervals.sort(key=lambda r: (r["best"] - r["worst"], r["rank"], r["iso3"]))
    directory.mkdir(parents=True, exist_ok=True)
    for filename, title, subtitle, series, draw in [
        ("ranking", "Mercados con mayor atractivo",
         "Índice de 0 a 100 puntos. Una puntuación más alta indica mayor atractivo relativo.",
         ranked, _ranking),
        ("sensibilidad", "Mercados con mayor variación de puesto",
         "Cada escenario aumenta o reduce un peso un 20 % y reajusta el total al 100 %.",
         intervals, _sensitivity),
    ]:
        shown = series[:10]
        bottom = TOP + STEP * max(1, len(shown))
        chart = _frame(title, subtitle, profile_name, len(ranked), bottom)
        if shown:
            chart.extend(draw(shown, bottom))
        else:
            chart.append(_text(52, TOP + 10, "La clasificación no consta", 18, MUTED))
        (directory / (filename + ".svg")).write_text("\n".join(chart + ["</svg>", ""]), encoding="utf-8")
