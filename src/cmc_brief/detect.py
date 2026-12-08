"""Deterministic anomaly detection. No LLM in the core path: every flag is a
documented statistical rule over fields returned by the CMC endpoints, so a
brief is fully reproducible from its evidence block.

Scoring (Phase 3, Claude camp's robust-z design, council-adopted Phase 1–2):
for each measure we compute a *robust z-score* across the snapshot universe,
z = (x - median) / (1.4826 * MAD), which scales itself to whatever the market
is doing that day instead of relying on fixed thresholds with incomparable
ad-hoc multipliers (the Phase 1 scaffold's flaw). Measures per asset:

- ``price_move_24h``     — percent_change_24h
- ``momentum_1h``        — percent_change_1h
- ``volume_intensity``   — log10(volume_24h / market_cap) (log: the raw ratio
                           is heavily right-skewed)
- ``trend_move_7d``      — percent_change_7d

An asset is flagged on a measure when |z| >= 3. Its severity ``score`` is the
largest |z| across measures, + 0.5 for each *additional* measure that also
crosses |z| >= 3 (agreement bonus: independent measures agreeing is stronger
evidence than one measure alone).

Scale fallbacks, both documented and deterministic:
- MAD == 0 (half the universe identical): fall back to mean absolute
  deviation, then to the standard deviation; if all values are identical,
  every z is 0 and nothing flags on that measure.
- Universe < MIN_Z_UNIVERSE non-stablecoin assets: robust statistics are
  meaningless on a handful of assets, so the legacy absolute thresholds are
  used instead (flagged in the anomaly detail as legacy mode). This is also
  what keeps the bundled 3-asset mock fixtures meaningful.

Every Anomaly carries a *receipt*: receipt_id (A-001... assigned by rank
after sorting), the endpoint that produced it, that call's ``as_of``
timestamp, the rule text (measure, z, threshold) and the raw inputs — so a
judge can trace each flag to the exact API response behind it.
"""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field

Z_THRESHOLD = 3.0
AGREEMENT_BONUS = 0.5
MIN_Z_UNIVERSE = 8
LISTINGS_ENDPOINT = "/v1/cryptocurrency/listings/latest"


@dataclass
class Anomaly:
    symbol: str
    name: str
    kind: str          # measure/rule that flagged it
    score: float       # severity: max |z| (+ agreement bonus) in z mode;
                       # legacy absolute units in small-universe fallback mode
    detail: str        # human-readable evidence, numbers only from the API payload
    asset_id: int | None = None
    scoring_mode: str = "z"                    # "z" | "legacy" — gate thresholds differ per mode
    receipt_id: str = ""                       # e.g. "A-001", assigned by rank
    endpoint: str = LISTINGS_ENDPOINT          # response that produced this flag
    as_of: str | None = None                   # that call's status.timestamp
    rule: str = ""                             # rule text: measure, z, threshold
    inputs: dict = field(default_factory=dict)  # raw inputs behind the flag


def _quote(asset: dict, convert: str = "USD") -> dict:
    q = asset.get("quote")
    if isinstance(q, list):  # v3 shape: quote is a list
        return next((x for x in q if x.get("symbol") == convert), q[0] if q else {})
    return (q or {}).get(convert, {})  # v1 shape: quote is a dict keyed by currency


# Stablecoins / USD-pegged CMC IDs excluded from anomaly flags: their
# volume/market-cap ratios are structurally high and their "moves" are peg
# noise, not market signal. (Observed live 2026-12-04: USDT, FDUSD, USD1
# dominated the volume_intensity ranking.) Documented, deterministic list.
STABLECOIN_IDS = {825, 3408, 4943, 2563, 19891, 26081, 31605, 5123, 14643, 11840}


def _robust_scale(values: list[float]) -> tuple[float, float]:
    """(median, scale) with documented degenerate fallbacks:
    1.4826*MAD, then mean absolute deviation about the median, then the
    population standard deviation; scale 0 means all values identical."""
    med = statistics.median(values)
    devs = [abs(v - med) for v in values]
    scale = 1.4826 * statistics.median(devs)  # MAD -> sigma estimate
    if scale == 0:
        scale = sum(devs) / len(values)  # mean absolute deviation about the median
    if scale == 0:
        scale = statistics.pstdev(values) if len(values) > 1 else 0.0
    return med, scale


def _robust_z(values: list[float]) -> list[float]:
    if not values:
        return []
    med, scale = _robust_scale(values)
    if scale == 0:
        return [0.0] * len(values)
    return [(v - med) / scale for v in values]


def _finite(v) -> float | None:
    return v if isinstance(v, (int, float)) and math.isfinite(v) else None


def _measures(asset: dict, convert: str) -> dict[str, float | None]:
    q = _quote(asset, convert)
    vol, mcap = _finite(q.get("volume_24h")), _finite(q.get("market_cap"))
    log_vol_ratio = None
    if vol and mcap and vol > 0 and mcap > 0:
        log_vol_ratio = math.log10(vol / mcap)
    return {
        "price_move_24h": _finite(q.get("percent_change_24h")),
        "momentum_1h": _finite(q.get("percent_change_1h")),
        "volume_intensity": log_vol_ratio,
        "trend_move_7d": _finite(q.get("percent_change_7d")),
    }


_MEASURE_LABEL = {
    "price_move_24h": "24h change {v:+.2f}%",
    "momentum_1h": "1h change {v:+.2f}%",
    "volume_intensity": "24h volume/market-cap ratio {ratio:.2f}",
    "trend_move_7d": "7d change {v:+.2f}%",
}


def _detect_z(assets: list[dict], convert: str, as_of: str | None) -> list[Anomaly]:
    per_asset = [_measures(a, convert) for a in assets]
    kinds = list(_MEASURE_LABEL)
    zmap: dict[str, list[float | None]] = {}
    baselines: dict[str, dict] = {}
    for kind in kinds:
        idx = [i for i, m in enumerate(per_asset) if m[kind] is not None]
        col: list[float | None] = [None] * len(assets)
        if len(idx) >= MIN_Z_UNIVERSE:  # eligibility is per measure, not per snapshot
            vals = [per_asset[i][kind] for i in idx]
            med, scale = _robust_scale(vals)
            baselines[kind] = {"median": round(med, 6), "scale": round(scale, 6),
                               "n": len(idx)}
            for i, z in zip(idx, _robust_z(vals)):
                col[i] = z
        zmap[kind] = col

    out: list[Anomaly] = []
    for i, a in enumerate(assets):
        flagged = [(kind, zmap[kind][i]) for kind in kinds
                   if zmap[kind][i] is not None and abs(zmap[kind][i]) >= Z_THRESHOLD]
        if not flagged:
            continue
        flagged.sort(key=lambda kz: abs(kz[1]), reverse=True)
        top_kind, top_z = flagged[0]
        score = abs(top_z) + AGREEMENT_BONUS * (len(flagged) - 1)
        q = _quote(a, convert)
        m = per_asset[i]
        if top_kind == "volume_intensity":
            detail_val = (f"24h volume/market-cap ratio "
                          f"{(q.get('volume_24h') or 0) / (q.get('market_cap') or 1):.2f} "
                          f"(vol ${q.get('volume_24h') or 0:,.0f} vs mcap ${q.get('market_cap') or 0:,.0f})")
        else:
            detail_val = _MEASURE_LABEL[top_kind].format(v=m[top_kind])
        agree = ""
        if len(flagged) > 1:
            agree = "; also " + ", ".join(
                f"{k} z={z:+.1f}" for k, z in flagged[1:])
        detail = (f"{detail_val} — robust z {top_z:+.1f} vs top-100 universe "
                  f"(median/MAD){agree}")
        rule = (f"{top_kind}: |robust z| >= {Z_THRESHOLD} "
                f"(z={top_z:+.2f}, score = max|z| + {AGREEMENT_BONUS} x "
                f"{len(flagged) - 1} agreeing measure(s))")
        raw_field = {"price_move_24h": "percent_change_24h",
                     "momentum_1h": "percent_change_1h",
                     "trend_move_7d": "percent_change_7d",
                     "volume_intensity": "log10(volume_24h/market_cap)"}
        inputs = {raw_field[k]: m[k] for k, _ in flagged}
        inputs["z"] = {k: round(z, 3) for k, z in flagged}
        inputs["baseline"] = {k: baselines[k] for k, _ in flagged if k in baselines}
        out.append(Anomaly(a.get("symbol", "?"), a.get("name", "?"), top_kind,
                           score, detail, asset_id=a.get("id"), as_of=as_of,
                           rule=rule, inputs=inputs))
    return out


def _detect_legacy(assets: list[dict], convert: str, as_of: str | None) -> list[Anomaly]:
    """Legacy absolute thresholds — small universes only (see module docstring)."""
    out: list[Anomaly] = []
    for a in assets:
        q = _quote(a, convert)
        sym, name = a.get("symbol", "?"), a.get("name", "?")
        p24 = q.get("percent_change_24h") or 0.0
        p1 = q.get("percent_change_1h") or 0.0
        vol, mcap = q.get("volume_24h") or 0.0, q.get("market_cap") or 0.0

        if abs(p24) >= 10:
            out.append(Anomaly(sym, name, "price_move_24h", abs(p24),
                               f"24h change {p24:+.2f}% (price ${q.get('price', 0):,.4g}) "
                               f"[legacy thresholds: universe < {MIN_Z_UNIVERSE}]",
                               asset_id=a.get("id"), scoring_mode="legacy", as_of=as_of,
                               rule=f"price_move_24h: |24h %| >= 10 (legacy, small universe)",
                               inputs={"percent_change_24h": p24}))
        # 1h move running strongly against / beyond the 24h trend = momentum shift
        if abs(p1) >= 3 and abs(p1) >= 0.4 * max(abs(p24), 1e-9):
            out.append(Anomaly(sym, name, "momentum_divergence", abs(p1) * 5,
                               f"1h change {p1:+.2f}% vs 24h {p24:+.2f}% "
                               f"[legacy thresholds: universe < {MIN_Z_UNIVERSE}]",
                               asset_id=a.get("id"), scoring_mode="legacy", as_of=as_of,
                               rule="momentum_divergence: |1h %| >= 3 and >= 40% of |24h %| (legacy, small universe)",
                               inputs={"percent_change_1h": p1, "percent_change_24h": p24}))
        if mcap > 0 and vol / mcap >= 0.5:
            out.append(Anomaly(sym, name, "volume_intensity", vol / mcap * 20,
                               f"24h volume/market-cap ratio {vol / mcap:.2f} "
                               f"(vol ${vol:,.0f} vs mcap ${mcap:,.0f}) "
                               f"[legacy thresholds: universe < {MIN_Z_UNIVERSE}]",
                               asset_id=a.get("id"), scoring_mode="legacy", as_of=as_of,
                               rule="volume_intensity: volume/market_cap >= 0.5 (legacy, small universe)",
                               inputs={"volume_24h": vol, "market_cap": mcap}))
    return out


def detect(listings: list[dict], convert: str = "USD",
           as_of: str | None = None) -> list[Anomaly]:
    """Detect anomalies in a listings snapshot.

    ``as_of`` is the listings call's ``status.timestamp`` — stamped onto every
    receipt so each flag traces to the exact response that produced it.
    Receipt IDs are assigned by rank (A-001 = highest severity) after sorting.
    """
    assets = [a for a in (listings or []) if a.get("id") not in STABLECOIN_IDS]
    if len(assets) >= MIN_Z_UNIVERSE:
        out = _detect_z(assets, convert, as_of)
    else:
        out = _detect_legacy(assets, convert, as_of)
    # Deterministic ranking: severity desc, CMC id asc as tie-breaker, so a
    # replay of the same snapshot always assigns the same receipt IDs.
    out.sort(key=lambda x: (-x.score, x.asset_id if x.asset_id is not None else 1 << 62,
                            x.symbol))
    for i, a in enumerate(out, 1):
        a.receipt_id = f"A-{i:03d}"
    return out
