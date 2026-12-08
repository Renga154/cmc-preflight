"""CLI: cmc-brief [--limit 100] [--convert USD] [--out brief.md]"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from .client import fetch_all
from .detect import detect
from .gate import assess_data_issues, gate

EXIT_CODES = {"ALLOW": 0, "CAUTION": 10, "HALT_RISK": 20, "NOT_VERIFIABLE": 30}
from .render import render


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="cmc-brief", description="CMC-powered market anomaly & briefing agent")
    p.add_argument("--limit", type=int, default=100, help="listings universe size (default 100)")
    p.add_argument("--convert", default="USD")
    p.add_argument("--out", help="write the Markdown brief to this file (default: stdout)")
    p.add_argument("--json", help="also write gate+anomalies+evidence as JSON to this file")
    p.add_argument("--record", metavar="DIR",
                   help="also write the raw API payloads + evidence to DIR (re-checkable, replayable)")
    p.add_argument("--replay", metavar="DIR",
                   help="run offline from a directory written by --record (no API call is made)")
    p.add_argument("--html", metavar="FILE",
                   help="also write a single-file HTML brief to FILE (same content as the Markdown brief)")
    p.add_argument("--escalate", action="store_true",
                   help="escalation check: spend 1 credit on /v2/cryptocurrency/info?aux=notice "
                        "for the top anomaly (also enabled by CMC_ESCALATE=1); a found notice "
                        "raises the Gate to at least CAUTION, any failure degrades cleanly")
    args = p.parse_args(argv)

    if args.replay:
        result = _replay(args.replay)
    else:
        result = fetch_all(limit=args.limit, convert=args.convert)
    listings = result.data.get("listings") or []
    listings_call = next((c for c in result.calls if "listings/latest" in c.endpoint), None)
    anomalies = detect(listings, convert=args.convert,
                       as_of=listings_call.timestamp if listings_call else None)

    import os
    escalation = None
    if args.escalate or os.environ.get("CMC_ESCALATE", "").strip().lower() in ("1", "true", "yes"):
        if args.replay:
            # Replay is an offline verification mode: it must never contact
            # the network, so the escalation check is reported as skipped.
            from .escalate import Escalation
            escalation = Escalation(
                status="skipped",
                detail="Replay mode is offline; escalation check not attempted.")
        else:
            from .escalate import escalate_top
            escalation = escalate_top(anomalies)
            if escalation is not None and escalation.call is not None:
                result.calls.append(escalation.call)

    brief = render(result, anomalies, escalation=escalation)

    if args.out:
        with open(args.out, "w") as f:
            f.write(brief)
    else:
        sys.stdout.write(brief)
    if args.html:
        from .render_html import render_html
        with open(args.html, "w") as f:
            f.write(render_html(result, anomalies, escalation=escalation))
    verdict = gate(result.data.get("fear_and_greed"), anomalies,
                   data_issues=assess_data_issues(result.calls, result.data),
                   escalation=escalation)
    if args.json:
        esc = None
        if escalation is not None:
            esc = {k: v for k, v in asdict(escalation).items() if k != "call"}
        with open(args.json, "w") as f:
            json.dump({"gate": asdict(verdict),
                       "anomalies": [asdict(a) for a in anomalies],
                       "escalation": esc,
                       "evidence": [asdict(c) for c in result.calls]}, f, indent=2)
    if args.record:
        from pathlib import Path
        d = Path(args.record)
        d.mkdir(parents=True, exist_ok=True)
        for key, payload in (result.data or {}).items():
            (d / f"{key}.json").write_text(json.dumps(payload, indent=2))
        (d / "evidence.json").write_text(
            json.dumps([asdict(c) for c in result.calls], indent=2))
    return EXIT_CODES[verdict.verdict]


def _replay(record_dir: str):
    """Rebuild a FetchResult from a --record directory, offline.

    Provenance (timestamps, credit counts, hashes) is restored from the
    recorded evidence.json when present, so a replayed brief carries the
    original receipts — labelled REPLAY, never presented as a fresh call.
    """
    from pathlib import Path

    from .client import ApiCall, FetchResult
    d = Path(record_dir)
    data, calls = {}, []
    saved = {}
    ev = d / "evidence.json"
    if ev.exists():
        saved = {c["endpoint"]: c for c in json.loads(ev.read_text())}
    for key, fname in (("listings", "listings.json"),
                       ("global_metrics", "global_metrics.json"),
                       ("fear_and_greed", "fear_and_greed.json")):
        f = d / fname
        if not f.exists():
            continue
        data[key] = json.loads(f.read_text())
        ep = {"listings": "/v1/cryptocurrency/listings/latest",
              "global_metrics": "/v1/global-metrics/quotes/latest",
              "fear_and_greed": "/v3/fear-and-greed/latest"}[key]
        prev = saved.get(ep, {})
        calls.append(ApiCall(endpoint=ep, url=f"REPLAY://{record_dir}/{fname}",
                             timestamp=prev.get("timestamp"),
                             credit_count=prev.get("credit_count"),
                             elapsed=prev.get("elapsed"), sha256=prev.get("sha256"),
                             snippet=json.dumps(data[key])[:200]))
    return FetchResult(data=data, calls=calls)


if __name__ == "__main__":
    raise SystemExit(main())
