"""Render a structured, evidence-backed Markdown brief."""
from __future__ import annotations

from datetime import datetime, timezone

from .client import FetchResult
from .detect import Anomaly
from .gate import assess_data_issues
from .gate import gate as _gate


def _fng(data) -> str:
    if isinstance(data, dict):
        v, label = data.get("value"), data.get("value_classification")
        return f"{v} ({label})" if v is not None else "n/a"
    return "n/a"


def _global_line(data, convert: str = "USD") -> str:
    if not isinstance(data, dict):
        return "n/a"
    q = (data.get("quote") or {}).get(convert, {})
    total = q.get("total_market_cap")
    dom = data.get("btc_dominance")
    parts = []
    if total:
        parts.append(f"total market cap ${total:,.0f}")
    if dom is not None:
        parts.append(f"BTC dominance {dom:.1f}%")
    return ", ".join(parts) or "n/a"


def render(result: FetchResult, anomalies: list[Anomaly], top_n: int = 10,
           escalation=None) -> str:
    mock = any(c.mock for c in result.calls)
    now = datetime.now(timezone.utc).isoformat()
    lines = [
        "# CMC Market Brief",
        "",
        f"_Generated {now} by cmc-brief._",
        "",
        "> ⚠️ **MOCK DATA** — no CMC_API_KEY was set; figures below come from bundled "
        "sample payloads, NOT live CoinMarketCap data." if mock else
        "> Live data fetched from the CoinMarketCap Pro API (see Evidence).",
        "",
        "## Market regime",
        f"- Global: {_global_line(result.data.get('global_metrics'))}",
        f"- Fear & Greed: {_fng(result.data.get('fear_and_greed'))}",
        "",
        f"## Notable moves (top {top_n} anomalies)",
    ]
    if anomalies:
        for a in anomalies[:top_n]:
            lines.append(f"- **[{a.receipt_id}] {a.symbol}** ({a.name}) — `{a.kind}` score {a.score:.1f}: {a.detail}")
            lines.append(f"  - receipt: `{a.receipt_id}` ← `GET {a.endpoint}` as of `{a.as_of}` — rule: {a.rule}")
    else:
        lines.append("- No asset crossed the anomaly thresholds in this snapshot.")
    if escalation is not None:
        lines += ["", "## Escalation check — aux=notice (top anomaly only, 1 credit)"]
        lines.append(f"- Status: `{escalation.status}` — {escalation.detail}")
        if escalation.status == "notice_found":
            lines.append(f"- Notice on **{escalation.symbol}** [{escalation.receipt_id}]: {escalation.notice}")
    verdict = _gate(result.data.get("fear_and_greed"), anomalies,
                    data_issues=assess_data_issues(result.calls, result.data),
                    escalation=escalation)
    stamps = [c.timestamp for c in result.calls if c.timestamp]
    fresh = f" Data as of `{min(stamps)}` (oldest call in this brief)." if stamps else ""
    lines += [
        "",
        "## Verdict — Agent Gate",
        f"**{verdict.verdict}** — max position scale {verdict.max_position_scale:.1f}. "
        + "; ".join(verdict.reasons) + f". Next: {verdict.next_action}." + fresh,
    ]
    lines += ["", "## Evidence — real API calls", ""]
    for c in result.calls:
        extra = ""
        if c.elapsed is not None:
            extra += f", elapsed `{c.elapsed}` ms"
        if c.sha256:
            extra += f", payload sha256 `{c.sha256[:16]}…`"
        lines.append(
            f"- `GET {c.endpoint}`"
            + (" **[MOCK]**" if c.mock else f" — status.timestamp `{c.timestamp}`, credit_count `{c.credit_count}`{extra}")
            + f"\n  - snippet: `{c.snippet}…`"
        )
    lines += ["", "_Not financial advice. Scoring: robust z-score (median/MAD) per measure "
                    "across the snapshot universe, flag at |z| ≥ 3, score = max|z| + 0.5 per "
                    "additional agreeing measure; universes under 8 assets use documented "
                    "legacy absolute thresholds (see detect.py)._"]
    return "\n".join(lines) + "\n"
