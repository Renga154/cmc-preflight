# CMC Preflight (`cmc-brief`)

**The check your agent runs before it acts on a market brief — exit 0, or stand down.**

**Build with CMC: API Hackathon Round 2 — AI Agents and Automation track**

An agent that turns live CoinMarketCap data into a short, evidence-backed market
brief: it fetches the top listings, global metrics and the Fear & Greed index,
runs deterministic anomaly detection over the snapshot, and emits a Markdown
brief where **every claim traces to a named API call** (endpoint, response
timestamp, credit count, payload snippet).

## Quick start

```bash
# 1) No key needed — labelled MOCK sample data:
PYTHONPATH=src python3 -m cmc_brief.cli

# 2) Real live data, still no key — CoinMarketCap Keyless Public API:
CMC_KEYLESS=1 PYTHONPATH=src python3 -m cmc_brief.cli --out brief.md --json brief.json

# 3) Authenticated (higher limits, full catalog):
export CMC_API_KEY=<your key>   # from https://pro.coinmarketcap.com — never commit it
PYTHONPATH=src python3 -m cmc_brief.cli --limit 100 --convert USD

# 4) Record a run, then replay it offline (no API call, original receipts):
PYTHONPATH=src python3 -m cmc_brief.cli --record run1 --json brief.json
PYTHONPATH=src python3 -m cmc_brief.cli --replay run1

# 5) Single-file HTML brief + escalation check (1 extra credit, see below):
PYTHONPATH=src python3 -m cmc_brief.cli --html brief.html --escalate
```

Or install: `pip install -e .` then run `cmc-brief`.

## Demo (no key, no network — 2 minutes)

**Video:** [`examples/demo.mp4`](examples/demo.mp4) (61 s) — a terminal replay
of the authenticated run recorded 2026-12-08 23:54 UTC, the downstream-agent
consumer standing down on `HALT_RISK`, and the HTML brief. The replay is
labelled as a replay in the video; it is not passed off as a live call.

**Run it yourself, offline, from a clean checkout:**

```bash
PYTHONPATH=src python3 -m cmc_brief.cli --replay examples/record_authenticated
# exit code 20 = HALT_RISK (the Gate verdict of that snapshot)
python3 examples/agent_consumer.py examples/sample_authenticated_brief.json
```

**Authenticated sample (real data):**
[`examples/sample_authenticated_brief.md`](examples/sample_authenticated_brief.md)
(+ [HTML](examples/sample_authenticated_brief.html) /
[JSON](examples/sample_authenticated_brief.json)) — generated from real
CoinMarketCap Pro API responses fetched 2026-12-08 23:54:56 UTC with a real
API key (4 credits total, escalation check included). Raw response envelopes
are kept in `examples/raw_authenticated_envelopes/` and the replayable
recordings in `examples/record_authenticated/`, so every figure can be
re-checked against CMC's own `status.timestamp` / `credit_count` receipts.

## CoinMarketCap endpoints used (named explicitly, as required)

| Endpoint | Purpose |
|---|---|
| `GET /v1/cryptocurrency/listings/latest` | Ranked top-N universe; price, % changes (1h/24h/7d), volume, market cap |
| `GET /v1/global-metrics/quotes/latest` | Market regime: total market cap, BTC dominance |
| `GET /v3/fear-and-greed/latest` | Sentiment regime: value + classification |
| `GET /v2/cryptocurrency/info?aux=notice` | Escalation check only (`--escalate`): does the top anomaly carry a CMC notice (migration / exploit / delisting)? 1 credit, top anomaly only |

Auth: `X-CMC_PRO_API_KEY` header, key read only from the `CMC_API_KEY`
environment variable. Base URL `https://pro-api.coinmarketcap.com`
(keyless mode uses the documented `/public-api` prefix).

## How the agent decides

Deterministic robust statistics (no LLM in the core path — fully
reproducible): for each measure (24h %, 1h %, log₁₀(volume/market-cap), 7d %)
we compute a robust z-score across the snapshot universe,
`z = (x − median) / (1.4826 · MAD)`. An asset flags at `|z| ≥ 3`; its score
is the largest `|z|` plus 0.5 per additional agreeing measure. Universes
under 8 assets fall back to documented legacy absolute thresholds (robust
statistics are meaningless on a handful of assets). Every flag carries a
**receipt** (`A-001`, `A-002`, … by rank) naming the endpoint, that call's
`as_of` timestamp, the rule with its z value, and the raw inputs — and the
brief's Evidence section records each API call with CMC's own
`status.timestamp`, `credit_count`, `elapsed`, and the payload's sha256.

With `--escalate`, the top anomaly gets one extra check: a 1-credit
`info?aux=notice` call. A found notice (migration / exploit / delisting)
raises the Gate to at least `CAUTION` — the move may be administrative, not
market-driven. Any failure (403, no key, unparsable) degrades to
`unavailable` and changes nothing.

## The Agent Gate (the point of the tool)

The brief ends in a machine-readable **Gate verdict** for downstream agents:

- `ALLOW` / `CAUTION` / `HALT_RISK` — market conditions, with `reason_codes`
- `NOT_VERIFIABLE` — a required input was missing, stale (per-endpoint
  freshness windows), or not live data. Unknown is reported as unknown,
  never dressed up as fresh.

Scope: a preflight for *using a market brief*. It is **not** trade advice
and never recommends buying or selling anything. The CLI mirrors the
verdict in its exit code (`0/10/20/30`), so a cron job or agent can run
`cmc-brief --json brief.json || stand-down`. See
`examples/agent_consumer.py` for a ~20-line consumer that does exactly
that, and `API_FEEDBACK.md` for what the API made possible and where it
got in the way (a required submission note).

## Layout

- `src/cmc_brief/client.py` — API client + evidence records (+ mock/keyless modes)
- `src/cmc_brief/detect.py` — robust z-score anomaly detection + per-anomaly receipts
- `src/cmc_brief/gate.py` — Agent Gate verdict + freshness/provenance rules
- `src/cmc_brief/escalate.py` — aux=notice escalation check for the top anomaly
- `src/cmc_brief/render.py` — Markdown brief rendering
- `src/cmc_brief/render_html.py` — single-file HTML brief (same content)
- `src/cmc_brief/cli.py` — CLI entry point (`--html`, `--escalate`, `--record`/`--replay`)
- `examples/` — mock payloads (clearly labelled) + a real live sample brief
- `tests/` — unit tests over the mock payloads (`python3 -m unittest discover -s tests`)

## Status

Feature-complete for submission (Dec 2026): 14/14 unit tests pass
(`python3 -m unittest discover -s tests`), an authenticated live run is
recorded under `examples/`, and the demo replays offline with no key.
See `DESIGN.md` for the design decision and build record, and
`research/winners-research.md` for the winner-pattern research behind it.
Not financial advice.
