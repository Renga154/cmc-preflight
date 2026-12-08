"""Agent Gate: a deterministic policy verdict for downstream agents.

Research reflection (2026-12-04, winners-research.md): Round 2's AI-Agents
field is saturated with generic MCP tool servers and screeners; the white
space is a *decision* — should an automated agent act at all right now, and
how much? Round 1's winner made every figure carry a receipt; Successor
(Round 2) showed a single code-decided verdict beats a data dump. The Gate
is that verdict for market-wide risk: ALLOW / CAUTION / HALT_RISK, with
machine-readable reasons and a position scale. No LLM, fully reproducible
from the same snapshot the brief prints.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .detect import Anomaly


POLICY_VERSION = "gate-v1.2"

# Severity scales (Phase 3): z-mode anomaly scores are robust z-scores (see
# detect.py), so "severe" is calibrated in z units. Legacy-mode scores
# (small-universe fallback) keep the Phase 1 thresholds they were tuned to —
# the two scales are incomparable and are never mixed (Codex camp, Phase 3
# review): severity is judged per anomaly against its own mode's threshold.
SEVERE_SCORE = 4.0        # z mode: a flag at |z| >= 4 is severe
FEAR_SEVERE_SCORE = 5.0   # z mode: fear + a |z| >= 5 move escalates to HALT_RISK
LEGACY_SEVERE_SCORE = 20.0
LEGACY_FEAR_SEVERE_SCORE = 25.0


def _is_severe(a: Anomaly) -> bool:
    return a.score >= (LEGACY_SEVERE_SCORE if a.scoring_mode == "legacy" else SEVERE_SCORE)


def _fear_severe_threshold(a: Anomaly) -> float:
    return LEGACY_FEAR_SEVERE_SCORE if a.scoring_mode == "legacy" else FEAR_SEVERE_SCORE
# What the Gate governs — and what it does not. It is a preflight check a
# downstream agent runs before acting on a market brief (publish it, attach
# caveats, or pause for review). It never recommends buying or selling
# anything (the Round 1 winner's explicit refusal, adopted).
SCOPE = "agent_preflight_for_brief_use"

# Freshness windows per required input (seconds). A required input older
# than its window makes the snapshot NOT_VERIFIABLE rather than silently
# ALLOW — unknown or stale provenance is never reported as fresh.
FRESHNESS_WINDOWS = {"listings": 600, "global_metrics": 900, "fear_and_greed": 26 * 3600}

_NEXT = {
    "ALLOW": "proceed: downstream agents may use this brief at normal scale",
    "CAUTION": "proceed with caveats attached and position scale reduced",
    "HALT_RISK": "pause: do not act on this brief; route to human review",
    "NOT_VERIFIABLE": "pause: required data missing or stale; re-fetch before any use",
}


@dataclass
class GateVerdict:
    verdict: str  # ALLOW | CAUTION | HALT_RISK | NOT_VERIFIABLE
    max_position_scale: float  # 1.0 / 0.5 / 0.0 — how much of normal size is allowed
    reasons: list[str] = field(default_factory=list)
    reason_codes: list[str] = field(default_factory=list)
    scope: str = SCOPE
    policy_version: str = POLICY_VERSION
    next_action: str = ""


def gate(fear_and_greed: dict | None, anomalies: list[Anomaly],
         data_issues: list[str] | None = None,
         escalation=None) -> GateVerdict:
    """data_issues: provenance problems (missing/stale required inputs).
    Any issue short-circuits to NOT_VERIFIABLE — a decision we cannot
    stand behind is reported as such, never dressed up as ALLOW.

    escalation: optional Escalation (see escalate.py). A *found* notice for
    the top anomaly raises the verdict to at least CAUTION; an unavailable
    or empty escalation never changes the verdict.

    Score market-wide risk from sentiment + anomaly severity.

    Rules (deterministic, documented for judges; scores are robust z-scores
    since Phase 3 — see SEVERE_SCORE):
    - Extreme sentiment (F&G <= 10 or >= 90) is itself a caution signal.
    - F&G <= 5 (capitulation-grade fear) escalates to HALT_RISK when the
      snapshot also shows a severe move (per-mode severe threshold).
    - >= 3 distinct assets with severe anomalies = CAUTION,
      >= 5 = HALT_RISK: broad dislocation, not a single-coin story.
    - A CMC notice (migration / exploit / delisting) on the top anomaly
      = at least CAUTION: the move may be administrative, not market-driven.
    """
    if data_issues:
        return GateVerdict(verdict="NOT_VERIFIABLE", max_position_scale=0.0,
                           reasons=list(data_issues),
                           reason_codes=["DATA_ISSUE"] * len(data_issues),
                           next_action=_NEXT["NOT_VERIFIABLE"])
    reasons: list[str] = []
    codes: list[str] = []
    level = 0  # 0 ALLOW, 1 CAUTION, 2 HALT_RISK

    fg = fear_and_greed if isinstance(fear_and_greed, dict) else {}
    value = fg.get("value")
    if value is not None:
        if value <= 10 or value >= 90:
            level = max(level, 1)
            reasons.append(
                f"Fear & Greed at {value} ({fg.get('value_classification', '?')}) — extreme sentiment"
            ); codes.append("EXTREME_SENTIMENT")
        if value <= 5:
            reasons.append("Fear & Greed <= 5: capitulation-grade fear"); codes.append("CAPITULATION_FEAR")

    severe = [a for a in anomalies if _is_severe(a)]
    severe_assets = {a.symbol for a in severe}
    if len(severe_assets) >= 5:
        level = max(level, 2)
        reasons.append(f"{len(severe_assets)} assets with severe anomalies (per-mode severe threshold) — broad dislocation"); codes.append("BROAD_DISLOCATION")
    elif len(severe_assets) >= 3:
        level = max(level, 1)
        reasons.append(f"{len(severe_assets)} assets with severe anomalies (per-mode severe threshold)"); codes.append("MULTI_SEVERE")

    if value is not None and value <= 5 and severe and any(
            a.score >= _fear_severe_threshold(a) for a in severe):
        level = 2
        reasons.append("Extreme fear combined with a severe single-asset move (per-mode fear+severe threshold)"); codes.append("FEAR_PLUS_SEVERE_MOVE")

    if escalation is not None and getattr(escalation, "status", None) == "notice_found":
        level = max(level, 1)
        reasons.append(
            f"CMC notice on top anomaly {escalation.symbol} "
            f"[{escalation.receipt_id}]: {escalation.notice} — the move may be "
            f"administrative (migration/exploit/delisting), not market-driven")
        codes.append("NOTICE_ESCALATION")

    if not reasons:
        reasons.append("No extreme sentiment and no severe anomalies in this snapshot"); codes.append("CLEAR")

    verdict = ("ALLOW", "CAUTION", "HALT_RISK")[level]
    scale = (1.0, 0.5, 0.0)[level]
    return GateVerdict(verdict=verdict, max_position_scale=scale, reasons=reasons,
                       reason_codes=codes, next_action=_NEXT[verdict])


def assess_data_issues(calls, data: dict, now=None) -> list[str]:
    """Provenance gate: missing, mock, replayed or stale required inputs.

    Returns human-readable issues; empty list means the snapshot's
    provenance is clean enough for the Gate to stand behind a verdict.
    """
    from datetime import datetime, timezone

    issues: list[str] = []
    if any(c.mock for c in calls):
        issues.append("Sample/mock data — not a live CMC snapshot")
        return issues
    by_key = {}
    for c in calls:
        for key, frag in (("listings", "listings/latest"),
                          ("global_metrics", "global-metrics"),
                          ("fear_and_greed", "fear-and-greed")):
            if frag in c.endpoint:
                by_key[key] = c
    if not (data or {}).get("listings"):
        issues.append("Required input missing: listings/latest returned no assets")
    now = now or datetime.now(timezone.utc)
    for key, window in FRESHNESS_WINDOWS.items():
        c = by_key.get(key)
        if c is None:
            issues.append(f"Required input missing: no {key} API call in this run")
            continue
        if not c.timestamp:
            issues.append(f"{key}: source timestamp unavailable — freshness UNKNOWN, not assumed fresh")
            continue
        try:
            ts = datetime.fromisoformat(c.timestamp.replace("Z", "+00:00"))
        except ValueError:
            issues.append(f"{key}: unparseable source timestamp {c.timestamp!r}")
            continue
        age = (now - ts).total_seconds()
        if age > window:
            issues.append(f"{key}: data is {int(age // 60)} min old, beyond the {window // 60} min freshness window")
    return issues
