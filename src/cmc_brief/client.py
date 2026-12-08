"""CoinMarketCap Pro API client (stdlib only).

Auth: API key is read ONLY from the CMC_API_KEY environment variable and sent
in the X-CMC_PRO_API_KEY header. The key is never logged, never written to the
evidence block, and never committed (see .env.example / .gitignore).

If no key is present, callers fall back to clearly-labelled MOCK data so the
demo and tests run anywhere.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

BASE_URL = os.environ.get("CMC_BASE_URL", "https://pro-api.coinmarketcap.com")
EXAMPLES = Path(__file__).resolve().parents[2] / "examples"

# Endpoints used by this project (named explicitly, as the hackathon requires):
ENDPOINTS = {
    "listings": "/v1/cryptocurrency/listings/latest",
    "global_metrics": "/v1/global-metrics/quotes/latest",
    "fear_and_greed": "/v3/fear-and-greed/latest",
    "info": "/v2/cryptocurrency/info",
}

KEYLESS_BASE = "https://pro-api.coinmarketcap.com/public-api"


@dataclass
class ApiCall:
    """Evidence record for one API call — shown verbatim in the brief."""
    endpoint: str
    url: str
    timestamp: str | None
    credit_count: int | None
    elapsed: int | None = None
    sha256: str | None = None
    mock: bool = False
    snippet: str = ""


@dataclass
class FetchResult:
    data: Any
    calls: list[ApiCall] = field(default_factory=list)


def _mock(name: str, endpoint: str) -> FetchResult:
    raw = json.loads((EXAMPLES / name).read_text())
    return FetchResult(
        data=raw.get("data"),
        calls=[ApiCall(endpoint=endpoint, url=f"MOCK://{endpoint}", timestamp=None,
                        credit_count=None, mock=True,
                        snippet=json.dumps(raw.get("data"))[:200])],
    )


def _get(endpoint: str, params: dict[str, str], api_key: str, base: str | None = None) -> FetchResult:
    url = f"{base or BASE_URL}{endpoint}?{urllib.parse.urlencode(params)}"
    headers = {"Accept": "application/json"}
    if api_key:
        headers["X-CMC_PRO_API_KEY"] = api_key  # header auth, per official docs
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (fixed https host)
        raw = json.loads(resp.read())
    status = raw.get("status", {})
    payload = json.dumps(raw.get("data"), sort_keys=True)
    return FetchResult(
        data=raw.get("data"),
        calls=[ApiCall(endpoint=endpoint, url=url, timestamp=status.get("timestamp"),
                        credit_count=status.get("credit_count"),
                        elapsed=status.get("elapsed"),
                        sha256=hashlib.sha256(payload.encode()).hexdigest(),
                        mock=False,
                        snippet=json.dumps(raw.get("data"))[:200])],
    )


def fetch_all(limit: int = 100, convert: str = "USD") -> FetchResult:
    """Fetch every endpoint the agent needs. Mock mode when no key is set."""
    api_key = os.environ.get("CMC_API_KEY", "").strip()
    keyless = os.environ.get("CMC_KEYLESS", "").strip().lower() in ("1", "true", "yes")
    if not api_key and keyless:
        # Keyless Public API: real live data, no key/header, shared rate pool.
        base = KEYLESS_BASE
        merged, calls = {}, []
        for key, endpoint, params in [
            ("listings", ENDPOINTS["listings"],
             {"start": "1", "limit": str(limit), "convert": convert}),
            ("global_metrics", ENDPOINTS["global_metrics"], {"convert": convert}),
            ("fear_and_greed", ENDPOINTS["fear_and_greed"], {}),
        ]:
            r = _get(endpoint, params, "", base=base)
            merged[key] = r.data
            calls.extend(r.calls)
        return FetchResult(data=merged, calls=calls)
    if not api_key:
        merged: dict[str, Any] = {}
        calls: list[ApiCall] = []
        for key, fname in (("listings", "mock_listings.json"),
                           ("global_metrics", "mock_global_metrics.json"),
                           ("fear_and_greed", "mock_fear_and_greed.json")):
            r = _mock(fname, ENDPOINTS[key])
            merged[key] = r.data
            calls.extend(r.calls)
        return FetchResult(data=merged, calls=calls)

    merged, calls = {}, []
    plan = [
        ("listings", ENDPOINTS["listings"],
         {"start": "1", "limit": str(limit), "convert": convert,
          "sort": "market_cap", "cryptocurrency_type": "all"}),
        ("global_metrics", ENDPOINTS["global_metrics"], {"convert": convert}),
        ("fear_and_greed", ENDPOINTS["fear_and_greed"], {}),
    ]
    for key, endpoint, params in plan:
        r = _get(endpoint, params, api_key)
        merged[key] = r.data
        calls.extend(r.calls)
    return FetchResult(data=merged, calls=calls)


def mode() -> str:
    """Current data mode, mirroring fetch_all's selection: key > keyless > mock."""
    if os.environ.get("CMC_API_KEY", "").strip():
        return "live"
    if os.environ.get("CMC_KEYLESS", "").strip().lower() in ("1", "true", "yes"):
        return "keyless"
    return "mock"


def fetch_info(asset_id: int) -> tuple[dict | None, ApiCall, str | None]:
    """One escalation call: GET /v2/cryptocurrency/info?id=..&aux=notice.

    Returns (info_entry, evidence_call, error). Never raises: any failure
    (403 plan entitlement, 429 keyless pool, network, parse) comes back as
    ``error`` with an evidence call whose snippet records what happened —
    the escalation check must degrade cleanly, never block the brief.
    Cost when it succeeds: 1 credit.
    """
    endpoint = ENDPOINTS["info"]
    params = {"id": str(asset_id), "aux": "notice"}
    m = mode()
    if m == "mock":
        raw = json.loads((EXAMPLES / "mock_info_notice.json").read_text())
        entry = (raw.get("data") or {}).get(str(asset_id))
        call = ApiCall(endpoint=endpoint, url=f"MOCK://{endpoint}?id={asset_id}&aux=notice",
                       timestamp=None, credit_count=None, mock=True,
                       snippet=json.dumps(entry)[:200] if entry else "")
        return entry, call, None
    api_key = os.environ.get("CMC_API_KEY", "").strip() if m == "live" else ""
    base = None if m == "live" else KEYLESS_BASE
    try:
        r = _get(endpoint, params, api_key, base=base)
    except Exception as e:  # noqa: BLE001 — clean fallback is the contract
        call = ApiCall(endpoint=endpoint,
                       url=f"{base or BASE_URL}{endpoint}?id={asset_id}&aux=notice",
                       timestamp=None, credit_count=None, mock=False,
                       snippet=f"escalation call failed: {type(e).__name__}: {e}"[:200])
        return None, call, f"{type(e).__name__}: {e}"
    data = r.data or {}
    entry = data.get(str(asset_id)) if isinstance(data, dict) else None
    return entry, r.calls[0], None
