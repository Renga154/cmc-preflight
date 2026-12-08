"""Escalation check (Phase 3, feature-flagged): the tiered-enrichment item
from the Phase 2 council — Successor's decisive endpoint used as an
*escalation check*, not a census.

When (and only when) the brief has a top anomaly, spend 1 credit on
``GET /v2/cryptocurrency/info?id=<top>&aux=notice`` to ask CMC whether that
asset carries a notice (migration / rename / exploit / delisting). A move
with an administrative notice behind it is a different story from a market
move, so a found notice escalates the Agent Gate to at least CAUTION
(reason code NOTICE_ESCALATION, applied in gate.py).

Failure contract: no key, endpoint not entitled (403/1006), keyless-pool
429, unparsable payload — all yield status ``unavailable`` and change
nothing. The check never blocks the brief and never invents a notice.
"""
from __future__ import annotations

from dataclasses import dataclass

from .client import ApiCall, fetch_info
from .detect import Anomaly

INFO_ENDPOINT = "/v2/cryptocurrency/info"


@dataclass
class Escalation:
    status: str            # notice_found | no_notice | unavailable | skipped
    symbol: str = ""
    receipt_id: str = ""   # receipt of the anomaly that was escalated
    notice: str = ""       # notice text (truncated), only when notice_found
    detail: str = ""       # what happened, for the brief / JSON
    call: ApiCall | None = None  # evidence record of the info call, if attempted


def _extract_notice(entry) -> str:
    """Defensively pull notice text out of a /v2 info entry.

    CMC shapes seen in the wild: ``notice`` as a plain string, or a list of
    objects carrying text/message fields. Anything else = no notice.
    """
    if not isinstance(entry, dict):
        return ""
    for key in ("notice", "notices", "alert", "alerts"):
        v = entry.get(key)
        if isinstance(v, str) and v.strip():
            return v.strip()
        if isinstance(v, list):
            texts = []
            for item in v:
                if isinstance(item, str) and item.strip():
                    texts.append(item.strip())
                elif isinstance(item, dict):
                    t = item.get("text") or item.get("message") or item.get("notice")
                    if t:
                        texts.append(str(t).strip())
            if texts:
                return "; ".join(texts)
    return ""


def escalate_top(anomalies: list[Anomaly]) -> Escalation:
    """Run the escalation check for the top-ranked anomaly (1 credit max)."""
    if not anomalies:
        return Escalation(status="skipped", detail="No anomalies to escalate.")
    top = anomalies[0]
    if top.asset_id is None:
        return Escalation(status="unavailable", symbol=top.symbol,
                          receipt_id=top.receipt_id,
                          detail="Top anomaly carries no CMC asset id; escalation not attempted.")
    entry, call, error = fetch_info(top.asset_id)
    if error:
        return Escalation(status="unavailable", symbol=top.symbol,
                          receipt_id=top.receipt_id,
                          detail=f"Escalation call unavailable ({error}); verdict unchanged.",
                          call=call)
    notice = _extract_notice(entry)
    if notice:
        return Escalation(status="notice_found", symbol=top.symbol,
                          receipt_id=top.receipt_id,
                          notice=notice[:300],
                          detail=f"CMC notice found for {top.symbol} via aux=notice.",
                          call=call)
    return Escalation(status="no_notice", symbol=top.symbol,
                      receipt_id=top.receipt_id,
                      detail=f"No CMC notice on {top.symbol} (aux=notice checked).",
                      call=call)
