"""Single-file HTML rendering of the same brief (Phase 3).

Stdlib only: one self-contained .html file, inline CSS, every dynamic string
passed through html.escape. Content mirrors the Markdown brief exactly —
regime, ranked anomalies with receipt IDs, escalation check, Agent Gate
banner, and the evidence receipts — so the demo surface and the CLI output
can never drift apart in substance.
"""
from __future__ import annotations

import html
from datetime import datetime, timezone

from .client import FetchResult
from .detect import Anomaly
from .gate import assess_data_issues
from .gate import gate as _gate
from .render import _fng, _global_line

_CSS = """
body{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;max-width:860px;
margin:2rem auto;padding:0 1rem;color:#1a1d21;line-height:1.5}
h1{font-size:1.5rem} h2{font-size:1.1rem;margin-top:1.8rem}
.banner{border-radius:8px;padding:.8rem 1rem;font-weight:600}
.mock{background:#fdecea;border:1px solid #d33;color:#7a1610}
.live{background:#e8f5e9;border:1px solid #2e7d32;color:#1b4d1e}
.gate{border-radius:8px;padding:.8rem 1rem;margin-top:1rem}
.ALLOW{background:#e8f5e9;border:1px solid #2e7d32}
.CAUTION{background:#fff8e1;border:1px solid #f9a825}
.HALT_RISK{background:#fdecea;border:1px solid #d33}
.NOT_VERIFIABLE{background:#eceff1;border:1px solid #607d8b}
table{border-collapse:collapse;width:100%;font-size:.9rem}
th,td{border:1px solid #ccc;padding:.35rem .5rem;text-align:left;vertical-align:top}
code{font-size:.85em;word-break:break-all}
footer{color:#555;font-size:.85rem;margin-top:2rem}
"""


def render_html(result: FetchResult, anomalies: list[Anomaly], top_n: int = 10,
                escalation=None) -> str:
    e = html.escape
    mock = any(c.mock for c in result.calls)
    now = datetime.now(timezone.utc).isoformat()
    verdict = _gate(result.data.get("fear_and_greed"), anomalies,
                    data_issues=assess_data_issues(result.calls, result.data),
                    escalation=escalation)
    stamps = [c.timestamp for c in result.calls if c.timestamp]
    fresh = (f" Data as of {e(min(stamps))} (oldest call in this brief)." if stamps else "")

    parts = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">',
             "<title>CMC Preflight — Market Brief</title>", f"<style>{_CSS}</style>",
             "</head>", "<body>",
             "<h1>CMC Preflight — Market Brief</h1>",
             f"<p><em>Generated {e(now)} by cmc-brief.</em></p>"]
    if mock:
        parts.append('<div class="banner mock">⚠️ MOCK DATA — no CMC_API_KEY was set; '
                     "figures below come from bundled sample payloads, NOT live "
                     "CoinMarketCap data.</div>")
    else:
        parts.append('<div class="banner live">Live data fetched from the CoinMarketCap '
                     "Pro API (see Evidence).</div>")

    parts += ["<h2>Market regime</h2>", "<ul>",
              f"<li>Global: {e(_global_line(result.data.get('global_metrics')))}</li>",
              f"<li>Fear &amp; Greed: {e(_fng(result.data.get('fear_and_greed')))}</li>",
              "</ul>"]

    parts.append(f"<h2>Notable moves (top {top_n} anomalies)</h2>")
    if anomalies:
        parts.append("<table><tr><th>Receipt</th><th>Asset</th><th>Rule</th>"
                     "<th>Score</th><th>Evidence</th></tr>")
        for a in anomalies[:top_n]:
            parts.append(
                f"<tr><td><code>{e(a.receipt_id)}</code></td>"
                f"<td><strong>{e(a.symbol)}</strong> ({e(a.name)})</td>"
                f"<td><code>{e(a.kind)}</code><br>{e(a.rule)}</td>"
                f"<td>{a.score:.1f}</td><td>{e(a.detail)}<br>"
                f"<code>GET {e(a.endpoint)}</code> as of <code>{e(str(a.as_of))}</code></td></tr>")
        parts.append("</table>")
    else:
        parts.append("<p>No asset crossed the anomaly thresholds in this snapshot.</p>")

    if escalation is not None:
        parts.append("<h2>Escalation check — aux=notice (top anomaly only, 1 credit)</h2>")
        parts.append(f"<p>Status: <code>{e(escalation.status)}</code> — {e(escalation.detail)}</p>")
        if escalation.status == "notice_found":
            parts.append(f"<p>Notice on <strong>{e(escalation.symbol)}</strong> "
                         f"[{e(escalation.receipt_id)}]: {e(escalation.notice)}</p>")

    reasons = "; ".join(verdict.reasons)
    parts.append(
        f'<div class="gate {e(verdict.verdict)}"><strong>Agent Gate: {e(verdict.verdict)}</strong>'
        f" — max position scale {verdict.max_position_scale:.1f}. {e(reasons)}."
        f" Next: {e(verdict.next_action)}.{e(fresh)}</div>")

    parts.append("<h2>Evidence — real API calls</h2>")
    parts.append("<table><tr><th>Endpoint</th><th>Timestamp</th><th>Credits</th>"
                 "<th>Elapsed</th><th>Payload sha256</th><th>Snippet</th></tr>")
    for c in result.calls:
        if c.mock:
            parts.append(f"<tr><td><code>GET {e(c.endpoint)}</code> <strong>[MOCK]</strong></td>"
                         f"<td>—</td><td>—</td><td>—</td><td>—</td>"
                         f"<td><code>{e(c.snippet)}…</code></td></tr>")
        else:
            parts.append(
                f"<tr><td><code>GET {e(c.endpoint)}</code></td>"
                f"<td><code>{e(str(c.timestamp))}</code></td>"
                f"<td>{e(str(c.credit_count))}</td>"
                f"<td>{e(str(c.elapsed))} ms</td>"
                f"<td><code>{e((c.sha256 or '')[:16])}…</code></td>"
                f"<td><code>{e(c.snippet)}…</code></td></tr>")
    parts.append("</table>")

    parts.append("<footer>Not financial advice. Scoring: robust z-score (median/MAD) "
                 "per measure across the snapshot universe, flag at |z| ≥ 3, score = "
                 "max|z| + 0.5 per additional agreeing measure; universes under 8 "
                 "assets use documented legacy absolute thresholds (see detect.py). "
                 "Anomaly receipts (A-001…) link each flag to the listings response "
                 "that produced it.</footer>")
    parts += ["</body>", "</html>"]
    return "\n".join(parts) + "\n"
