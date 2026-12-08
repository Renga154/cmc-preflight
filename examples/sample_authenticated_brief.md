> **Provenance:** authenticated CoinMarketCap Pro API responses fetched 2026-12-08 23:54:56–23:55:16 UTC (2026-12-09 08:54 JST) with Renga's API key via a Secure-Vault helper (the key never appears in this repo), recorded in `examples/record_authenticated/` + `examples/raw_authenticated_envelopes/`, and rendered from those recordings seconds later. Reproduce offline with `cmc-brief --replay examples/record_authenticated`.

# CMC Market Brief

_Generated 2026-12-08T23:55:28.296512+00:00 by cmc-brief._

> Live data fetched from the CoinMarketCap Pro API (see Evidence).

## Market regime
- Global: total market cap $1,717,146,094,136, BTC dominance 55.3%
- Fear & Greed: 3 (Extreme fear)

## Notable moves (top 10 anomalies)
- **[A-001] ENA** (Ethena) — `price_move_24h` score 12.2: 24h change +23.99% — robust z +11.7 vs top-100 universe (median/MAD); also momentum_1h z=-3.5
  - receipt: `A-001` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: price_move_24h: |robust z| >= 3.0 (z=+11.69, score = max|z| + 0.5 x 1 agreeing measure(s))
- **[A-002] STRK** (Starknet) — `trend_move_7d` score 10.4: 7d change +77.79% — robust z +9.9 vs top-100 universe (median/MAD); also price_move_24h z=-4.0
  - receipt: `A-002` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: trend_move_7d: |robust z| >= 3.0 (z=+9.90, score = max|z| + 0.5 x 1 agreeing measure(s))
- **[A-003] BSV** (Bitcoin SV) — `price_move_24h` score 7.2: 24h change +13.62% — robust z +6.7 vs top-100 universe (median/MAD); also momentum_1h z=+4.5
  - receipt: `A-003` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: price_move_24h: |robust z| >= 3.0 (z=+6.68, score = max|z| + 0.5 x 1 agreeing measure(s))
- **[A-004] ALGO** (Algorand) — `price_move_24h` score 7.0: 24h change -12.70% — robust z -6.0 vs top-100 universe (median/MAD); also momentum_1h z=-4.0, trend_move_7d z=+3.7
  - receipt: `A-004` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: price_move_24h: |robust z| >= 3.0 (z=-6.01, score = max|z| + 0.5 x 2 agreeing measure(s))
- **[A-005] PIEVERSE** (Pieverse) — `trend_move_7d` score 6.5: 7d change +46.58% — robust z +6.5 vs top-100 universe (median/MAD)
  - receipt: `A-005` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: trend_move_7d: |robust z| >= 3.0 (z=+6.51, score = max|z| + 0.5 x 0 agreeing measure(s))
- **[A-006] LEO** (UNUS SED LEO) — `volume_intensity` score 5.8: 24h volume/market-cap ratio 0.00 (vol $948,719 vs mcap $8,363,687,408) — robust z -5.8 vs top-100 universe (median/MAD)
  - receipt: `A-006` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: volume_intensity: |robust z| >= 3.0 (z=-5.78, score = max|z| + 0.5 x 0 agreeing measure(s))
- **[A-007] XMR** (Monero) — `price_move_24h` score 4.7: 24h change +9.44% — robust z +4.7 vs top-100 universe (median/MAD)
  - receipt: `A-007` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: price_move_24h: |robust z| >= 3.0 (z=+4.66, score = max|z| + 0.5 x 0 agreeing measure(s))
- **[A-008] LIT** (Lighter) — `momentum_1h` score 4.4: 1h change +0.95% — robust z +4.4 vs top-100 universe (median/MAD)
  - receipt: `A-008` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: momentum_1h: |robust z| >= 3.0 (z=+4.43, score = max|z| + 0.5 x 0 agreeing measure(s))
- **[A-009] AERO** (Aero) — `momentum_1h` score 3.8: 1h change -1.31% — robust z -3.8 vs top-100 universe (median/MAD)
  - receipt: `A-009` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: momentum_1h: |robust z| >= 3.0 (z=-3.78, score = max|z| + 0.5 x 0 agreeing measure(s))
- **[A-010] M** (MemeCore) — `volume_intensity` score 3.3: 24h volume/market-cap ratio 0.00 (vol $2,172,701 vs mcap $1,462,064,972) — robust z -3.3 vs top-100 universe (median/MAD)
  - receipt: `A-010` ← `GET /v1/cryptocurrency/listings/latest` as of `2026-12-08T23:54:56.996Z` — rule: volume_intensity: |robust z| >= 3.0 (z=-3.33, score = max|z| + 0.5 x 0 agreeing measure(s))

## Escalation check — aux=notice (top anomaly only, 1 credit)
- Status: `no_notice` — No CMC notice on ENA (aux=notice checked).

## Verdict — Agent Gate
**HALT_RISK** — max position scale 0.0. Fear & Greed at 3 (Extreme fear) — extreme sentiment; Fear & Greed <= 5: capitulation-grade fear; 8 assets with severe anomalies (per-mode severe threshold) — broad dislocation; Extreme fear combined with a severe single-asset move (per-mode fear+severe threshold). Next: pause: do not act on this brief; route to human review. Data as of `2026-12-08T23:54:56.996Z` (oldest call in this brief).

## Evidence — real API calls

- `GET /v1/cryptocurrency/listings/latest` — status.timestamp `2026-12-08T23:54:56.996Z`, credit_count `1`, elapsed `34` ms, payload sha256 `f1f1e11e6b469e56…`
  - snippet: `[{"id": 1, "name": "Bitcoin", "symbol": "BTC", "slug": "bitcoin", "infinite_supply": false, "circulating_supply": 20119925, "total_supply": 20119925, "max_supply": 21000000, "date_added": "2010-07-13T…`
- `GET /v1/global-metrics/quotes/latest` — status.timestamp `2026-12-08T23:54:58.452Z`, credit_count `1`, elapsed `21` ms, payload sha256 `42c844cdd9ce46c9…`
  - snippet: `{"quote": {"USD": {"total_market_cap": 1717146094136.0195, "total_volume_24h": 64411940074.26, "total_volume_24h_reported": 496150059488.61, "altcoin_volume_24h": 36659242706.41279, "altcoin_volume_24…`
- `GET /v3/fear-and-greed/latest` — status.timestamp `2026-12-08T23:54:59.694Z`, credit_count `1`, elapsed `5` ms, payload sha256 `0f32d82f60e107e7…`
  - snippet: `{"value": 3, "update_time": "2026-12-08T23:53:10.742Z", "value_classification": "Extreme fear"}…`
- `GET /v2/cryptocurrency/info` — status.timestamp `2026-12-08T23:55:16.849Z`, credit_count `1`, elapsed `8` ms, payload sha256 `73ce62a01e80a20c…`
  - snippet: `{"id": 30171, "name": "Ethena", "symbol": "ENA", "category": "token", "slug": "ethena", "subreddit": "", "notice": "", "tag-names": ["DeFi", "Ethereum Ecosystem", "YZi Labs Portfolio", "OKX Ventures P…`

_Not financial advice. Scoring: robust z-score (median/MAD) per measure across the snapshot universe, flag at |z| ≥ 3, score = max|z| + 0.5 per additional agreeing measure; universes under 8 assets use documented legacy absolute thresholds (see detect.py)._
