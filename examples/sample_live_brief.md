# CMC Market Brief

_Generated 2026-12-04T11:37:30.761213+00:00 by cmc-brief._

> Live data fetched from the CoinMarketCap Pro API (see Evidence).

## Market regime
- Global: total market cap $1,835,180,554,348, BTC dominance 56.0%
- Fear & Greed: 5 (Extreme fear)

## Notable moves (top 10 anomalies)
- **STRK** (Starknet) — `volume_intensity` score 36.8: 24h volume/market-cap ratio 1.84 (vol $485,390,733 vs mcap $263,784,328)
- **ZEC** (Zcash) — `price_move_24h` score 30.4: 24h change +30.39% (price $915.3)
- **BSV** (Bitcoin SV) — `momentum_divergence` score 25.2: 1h change +5.04% vs 24h -1.02%
- **FDUSD** (First Digital USD) — `volume_intensity` score 18.4: 24h volume/market-cap ratio 0.92 (vol $240,394,203 vs mcap $261,851,844)
- **USDT** (Tether USDt) — `volume_intensity` score 16.1: 24h volume/market-cap ratio 0.80 (vol $138,485,129,535 vs mcap $172,372,736,956)
- **USD1** (World Liberty Financial USD) — `volume_intensity` score 13.5: 24h volume/market-cap ratio 0.68 (vol $1,483,985,577 vs mcap $2,195,973,529)
- **WLFI** (World Liberty Financial) — `price_move_24h` score 13.0: 24h change -13.00% (price $0.0102)
- **M** (MemeCore) — `price_move_24h` score 12.0: 24h change -11.97% (price $0.6225)
- **FET** (Artificial Superintelligence Alliance) — `volume_intensity` score 12.0: 24h volume/market-cap ratio 0.60 (vol $173,437,250 vs mcap $290,113,783)
- **WLFI** (World Liberty Financial) — `volume_intensity` score 11.0: 24h volume/market-cap ratio 0.55 (vol $149,507,119 vs mcap $272,018,134)

## Evidence — real API calls

- `GET /v1/cryptocurrency/listings/latest` — status.timestamp `2026-12-04T11:37:26.446Z`, credit_count `1`
  - snippet: `[{"id": 1, "name": "Bitcoin", "symbol": "BTC", "slug": "bitcoin", "infinite_supply": false, "circulating_supply": 20119925, "total_supply": 20119925, "max_supply": 21000000, "date_added": "2010-07-13T…`
- `GET /v1/global-metrics/quotes/latest` — status.timestamp `2026-12-04T11:37:28.599Z`, credit_count `1`
  - snippet: `{"quote": {"USD": {"total_market_cap": 1835180554348.219, "total_volume_24h": 180297162962.13, "total_volume_24h_reported": 1196886110555.12, "altcoin_volume_24h": 80920403802.2372, "altcoin_volume_24…`
- `GET /v3/fear-and-greed/latest` — status.timestamp `2026-12-04T11:37:31.596Z`, credit_count `1`
  - snippet: `{"value": 5, "update_time": "2026-12-04T11:23:10.029Z", "value_classification": "Extreme fear"}…`

_Not financial advice. Thresholds: |24h%| ≥ 10, |1h%| ≥ 3 and ≥ 40% of |24h%|, volume/mcap ≥ 0.5._
