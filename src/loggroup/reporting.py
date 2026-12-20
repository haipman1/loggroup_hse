from __future__ import annotations

import csv
import html
import json
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from loggroup.models import AnalysisResult

GROUP_FIELDS = [
    "group_id",
    "fingerprint",
    "level",
    "template",
    "normalized_template",
    "count",
    "first_seen",
    "last_seen",
    "source_files",
    "examples",
]
TIMELINE_FIELDS = [
    "group_id",
    "fingerprint",
    "level",
    "template",
    "bucket_start",
    "interval_start",
    "interval_end",
    "period",
    "count",
]
DIAGNOSTIC_FIELDS = ["source_file", "line_number", "status", "reason"]


def _write_csv(path: Path, fieldnames: list[str], rows: Iterable[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            payload = dict(row)
            for field in ("examples", "source_files"):
                if field in payload:
                    payload[field] = json.dumps(payload[field], ensure_ascii=False)
            writer.writerow(payload)


def _bar_svg(rows: list[dict[str, Any]], width: int = 760, height: int = 230) -> str:
    selected = rows[:8]
    if not selected:
        return '<p class="muted">Нет групп ошибок для отображения.</p>'
    max_value = max(int(row["count"]) for row in selected) or 1
    left, top, bar_height, gap = 180, 18, 18, 8
    chart_height = top + len(selected) * (bar_height + gap) + 8
    pieces = [
        f'<svg role="img" aria-label="Частота ошибок по группам" viewBox="0 0 {width} {chart_height}" width="100%" height="{chart_height}">'
    ]
    for index, row in enumerate(selected):
        y = top + index * (bar_height + gap)
        label = html.escape(str(row["template"])[:28])
        value = int(row["count"])
        bar_width = int((width - left - 50) * value / max_value)
        pieces.append(f'<text x="0" y="{y + 14}" font-size="11" fill="#475569">{label}</text>')
        pieces.append(f'<rect x="{left}" y="{y}" width="{bar_width}" height="{bar_height}" rx="4" fill="#2563eb"/>')
        pieces.append(f'<text x="{left + bar_width + 8}" y="{y + 14}" font-size="11" fill="#0f172a">{value}</text>')
    pieces.append("</svg>")
    return "".join(pieces)


def _timeline_svg(timeline: list[dict[str, Any]], width: int = 760, height: int = 220) -> str:
    totals: Counter[str] = Counter()
    for row in timeline:
        totals[str(row["bucket_start"])] += int(row["count"])
    buckets = sorted(totals.items())[-24:]
    if not buckets:
        return '<p class="muted">Нет временных данных для отображения.</p>'
    max_value = max(value for _, value in buckets) or 1
    left, right, top, bottom = 34, 18, 18, 42
    plot_width = width - left - right
    plot_height = height - top - bottom
    slot = plot_width / len(buckets)
    bar_width = max(4, slot * 0.62)
    pieces = [
        f'<svg role="img" aria-label="Динамика ошибок по времени" viewBox="0 0 {width} {height}" width="100%" height="{height}">'
    ]
    pieces.append(
        f'<line x1="{left}" y1="{top + plot_height}" x2="{width - right}" y2="{top + plot_height}" stroke="#94a3b8"/>'
    )
    for index, (bucket, value) in enumerate(buckets):
        x = left + index * slot + (slot - bar_width) / 2
        bar_height = plot_height * value / max_value
        y = top + plot_height - bar_height
        pieces.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_width:.1f}" height="{bar_height:.1f}" rx="3" fill="#0f766e"/>'
        )
        label = bucket[5:16].replace("T", " ")
        if len(buckets) <= 12 or index % 2 == 0:
            pieces.append(
                f'<text x="{x + bar_width / 2:.1f}" y="{height - 14}" text-anchor="middle" font-size="9" fill="#475569">{html.escape(label)}</text>'
            )
    pieces.append("</svg>")
    return "".join(pieces)


def render_html(
    summary: dict[str, int],
    groups: list[dict[str, Any]],
    timeline: list[dict[str, Any]],
    title: str = "Отчёт LogGroup",
    period: str = "hour",
    levels: tuple[str, ...] = (),
    diagnostics: list[dict[str, Any]] | None = None,
) -> str:
    safe_title = html.escape(title)
    rows = []
    for group in groups[:100]:
        examples = "<br>".join(html.escape(item) for item in group.get("examples", []))
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(group['group_id']))}</td>"
            f'<td><span class="level">{html.escape(str(group["level"]))}</span></td>'
            f"<td><code>{html.escape(str(group['template']))}</code></td>"
            f"<td>{int(group['count'])}</td>"
            f"<td>{html.escape(str(group['first_seen'] or ''))}</td>"
            f"<td>{html.escape(str(group['last_seen'] or ''))}</td>"
            f"<td>{examples}</td>"
            "</tr>"
        )
    if not rows:
        rows.append('<tr><td colspan="7">Ошибки не обнаружены.</td></tr>')
    metric_cards = "".join(
        f'<div class="metric"><span>{html.escape(label)}</span><strong>{int(summary[key])}</strong></div>'
        for key, label in [
            ("total_lines", "Строк прочитано"),
            ("parsed_records", "Записей разобрано"),
            ("error_records", "Ошибок найдено"),
            ("groups_count", "Групп сформировано"),
            ("malformed_records", "Повреждённых строк"),
            ("filtered_records", "Неошибочных записей"),
            ("diagnostics_truncated", "Не показано диагностик"),
            ("valid_error_unprocessed", "Ошибок без группы"),
        ]
    )
    diagnostic_rows = "".join(
        f"<tr><td>{html.escape(str(d['source_file']))}</td><td>{d['line_number']}</td><td>{html.escape(str(d['reason']))}</td></tr>"
        for d in (diagnostics or [])[:50]
    )
    return f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title}</title><style>
:root{{font-family:Inter,Segoe UI,Arial,sans-serif;color:#172033;background:#f5f7fb}}
body{{margin:0;padding:32px}}main{{max-width:1200px;margin:auto}}h1{{margin:0 0 8px}}.muted{{color:#64748b}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:24px 0}}
.metric{{background:white;border:1px solid #e2e8f0;border-radius:12px;padding:16px}}
.metric span{{display:block;color:#64748b;font-size:12px}}.metric strong{{display:block;font-size:26px;margin-top:8px}}
.panel{{background:white;border:1px solid #e2e8f0;border-radius:12px;padding:20px;margin:16px 0;overflow:auto}}
table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{text-align:left;padding:10px;border-bottom:1px solid #e2e8f0;vertical-align:top}}
th{{color:#64748b;white-space:nowrap}}code{{white-space:pre-wrap;overflow-wrap:anywhere}}.level{{font-weight:700}}
@media(max-width:640px){{body{{padding:14px}}}}
</style></head><body><main><h1>{safe_title}</h1><p class="muted">Период: {html.escape(period)}; уровни: {html.escape(", ".join(levels))}.</p>
<section class="metrics">{metric_cards}</section><section class="panel"><h2>Наиболее частые группы</h2>{_bar_svg(groups)}</section>
<section class="panel"><h2>Динамика ошибок по времени</h2>{_timeline_svg(timeline)}</section>
<section class="panel"><h2>Группы ошибок</h2><table><thead><tr><th>ID</th><th>Уровень</th><th>Шаблон</th><th>Частота</th><th>Первое появление</th><th>Последнее появление</th><th>Примеры</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></section><section class="panel"><h2>Диагностика (первые 50 строк)</h2><table><thead><tr><th>Файл</th><th>Строка</th><th>Причина</th></tr></thead><tbody>{diagnostic_rows}</tbody></table></section></main></body></html>"""


def write_analysis_report(result: AnalysisResult, output_dir: str | Path, title: str = "Отчёт LogGroup") -> Path:
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    _write_csv(target / "groups.csv", GROUP_FIELDS, result.groups)
    _write_csv(target / "timeline.csv", TIMELINE_FIELDS, result.timeline)
    _write_csv(target / "diagnostics.csv", DIAGNOSTIC_FIELDS, result.diagnostics)
    summary = result.summary.to_dict()
    (target / "summary.json").write_text(
        json.dumps(
            {"summary": summary, "period": result.period, "levels": result.levels},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (target / "report.html").write_text(
        render_html(summary, result.groups, result.timeline, title, result.period, result.levels, result.diagnostics),
        encoding="utf-8",
    )
    return target


def write_comparison_report(summary: dict[str, int], rows: list[dict[str, Any]], output_dir: str | Path) -> Path:
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    fields = ["fingerprint", "level", "template", "baseline_count", "candidate_count", "delta", "status"]
    _write_csv(target / "comparison.csv", fields, rows)
    body = []
    for row in rows:
        body.append(
            "<tr>"
            f"<td>{html.escape(row['status'])}</td>"
            f"<td>{html.escape(row['level'])}</td>"
            f"<td><code>{html.escape(row['template'])}</code></td>"
            f"<td>{row['baseline_count']}</td><td>{row['candidate_count']}</td><td>{row['delta']:+d}</td>"
            "</tr>"
        )
    metric_html = "".join(f"<li>{html.escape(key)}: <strong>{value}</strong></li>" for key, value in summary.items())
    document = (
        "<!doctype html><html lang='ru'><meta charset='utf-8'><title>Сравнение анализов</title>"
        "<style>body{font:14px Arial;margin:32px;color:#172033}table{border-collapse:collapse;width:100%}"
        "td,th{padding:9px;border-bottom:1px solid #ddd;text-align:left}code{overflow-wrap:anywhere}</style>"
        "<h1>Сравнение анализов</h1><ul>" + metric_html + "</ul><table><thead><tr>"
        "<th>Статус</th><th>Уровень</th><th>Шаблон</th><th>Было</th><th>Стало</th><th>Изменение</th>"
        "</tr></thead><tbody>" + "".join(body) + "</tbody></table></html>"
    )
    (target / "comparison.html").write_text(document, encoding="utf-8")
    (target / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return target
