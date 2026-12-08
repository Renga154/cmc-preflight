# CoinMarketCap API feedback — from building CMC Preflight (cmc-brief)

The hackathon brief asks for "a short note on what the API made possible and
where it got in the way", and says this feedback goes to the product team.
These are real frictions hit while building, each with the date observed.
Last updated 2026-12-04.

## What the API made possible

- **The `status` envelope is a built-in receipt.** Every response carries
  `status.timestamp`, `status.credit_count` and `status.elapsed`. Our whole
  evidence model — per-call receipts a judge can re-check — is built on it,
  at zero extra cost. Few market-data APIs give you this.
- **The keyless Public API** (`/public-api`) let us verify a fully live
  brief before any key existed, and lets judges reproduce a live run.
- **One listings call is a whole universe.** Top-100 with 1h/24h/7d changes,
  volume and market cap in a single 1-credit call makes cross-sectional
  statistics (median/MAD) practical on the free tier.

## Where it got in the way

1. **Keyless pool 429s are abrupt and undifferentiated** (observed
   2026-12-04, ~11:52 UTC): after a handful of successful keyless calls
   earlier the same day, `listings/latest` returned `HTTP 429 Too Many
   Requests` with no `Retry-After`-style guidance in the error body we
   received. A shared-IP pool is understandable; a machine-readable
   retry hint would let agents back off politely instead of guessing.
2. **Quote shape differs by API version.** v1 quotes are a dict keyed by
   currency; v3 responses can present `quote` as a list. Client code must
   defensively handle both. A documented, stable shape per version (or a
   migration note in the v3 reference) would remove a whole class of
   integration bugs.
3. **Fear & Greed has two clocks.** `/v3/fear-and-greed/latest` returns
   `status.timestamp` (when the API answered) and a payload `update_time`
   (when the index was computed, ~15 min earlier in our capture). Which
   one a consumer should use for freshness/staleness decisions is not
   documented; we had to infer that `update_time` is the data's age and
   `status.timestamp` is the call's receipt. Please document this.
4. **Plan entitlement errors surface late.** Endpoints outside a plan
   (e.g. trending/gainers-losers on lower tiers) return HTTP 403 with
   error `1006` only when called. A machine-readable entitlement matrix
   (endpoint × plan) would let builders feature-flag at build time
   instead of discovering it mid-demo.
5. **`credit_count` semantics per call are clear, per month less so.**
   The envelope reports the call's cost precisely (good), but there is no
   equally simple in-band way for an agent to ask "how much of my monthly
   budget remains?" — a credit-aware agent has to track it itself.

## What we did about each (so the feedback is checkable)

1. Fail-closed: any failed/stale required call makes our Agent Gate return
   `NOT_VERIFIABLE` instead of a verdict built on partial data.
2. `_quote()` in `client.py`/`detect.py` normalises both quote shapes.
3. Freshness windows are per-endpoint (listings 10 min, global metrics
   15 min, Fear & Greed 26 h) and documented in `gate.py`.
4. Gainers-losers stays feature-flagged with a clean 403 skip.
5. Every brief prints the summed `credit_count` evidence per call.
