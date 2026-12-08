# Winners research — Build with CMC (Phase 2, 2026-12-04)

Renga's instruction (2026-12-04): examine past winners of similar
competitions and apply every useful research angle to reach the optimal
design. All sources checked 2026-12-04 (UTC) via public web. Summaries are
in our own words; no long quotations.

## Sources

- Round 1 official page (Sep 2026 edition, `coinmarketcap-api-202609`):
  https://coinmarketcap.com/alexandria/article/api-hackathon
- Round 2 official page: https://coinmarketcap.com/api/resources/api-hackathon-2026-11/
- Round 1 winners announcement (CMC on X, 2026-10-23; names masked there):
  https://nitter.mie.foundation/CoinMarketCap/status/2113438418822906088
- Investor Intel (Round 1 #1): https://thecontentforge.io/investors/ and
  https://thecontentforge.io/investors/methodology and /changelog
- Pegwatch (Round 1 top 30): https://pegwatch.fyra.fun/ ,
  https://data.ochinimus.app/p/pegwatch , builder profile
  https://nolwenhononta.cloud/
- Keldavo Journal (Round 1 top 30): https://demo.keldavo.com/demo/coinmarketcap-hackathon
- Successor (Round 2, AI Agents): https://github.com/edycutjong/successor ,
  write-up https://aiwithghost.com/news/news-i-let-a-model-read-coinmarketcaps-migration-notices-and-made-code-decide-the-ver/
- NetMint (Round 2, RWA): https://github.com/edycutjong/netmint
- CMC Scout Agent (Round 2, AI Agents): https://github.com/Bobonsam/cmc-scout-agent
- cmc-mcp-server (Round 2, AI Agents): https://github.com/Razzshare102/cmc-mcp-server
  (via https://m8ven.ai/mcp/razzshare102/cmc-mcp-server)
- CoinGecko MCP Hackathon 2025 winners (adjacent):
  https://www.coingecko.com/learn/mcp-hackathon-winners-2025
- DoraHacks Round 2 BUIDL list (JS app; direct fetch returned HTTP 405 on
  2026-12-04, so the field below is catalogued from the competitors' own
  public repos/write-ups, which the BUIDLs link):
  https://dorahacks.io/hackathon/coinmarketcap-api-202611/buidl

## 1. Round 1 (Sep 2026) — 109 projects, 104 repos, 89 demos

Officially, top 3 were announced by masked handle only (Professional /
Growth / Startup API years). Cross-referencing the winners' own posts:

### #1 — Investor Intel, by TheContentForge (handle Con***orge)
- **What:** an all-in-one trader research workspace on CMC data — markets
  board, charts, portfolio, alerts, narratives, thesis journal, RWA views —
  plus a public **MCP server (19 read tools in the demo)** so AI assistants
  can query it.
- **Signature pattern — "every figure shows its work":** tapping any number
  prints a *receipt*: who calculated it, the source, `as_of`, refresh
  cadence, when it goes stale, and whether you may quote it. Answers carry
  `as_of / source / calculated_by / freshness.stale` fields.
- **Stance:** explicitly refuses buy/sell calls; when it doesn't know, it
  says so. Kept shipping after winning (Professional tier put to work
  within 24 h; changelog shows continuous releases).
- **Plausible scoring:** usefulness (a real, already-running product for a
  named user) + interesting API use (broad, deep CMC surface incl.
  derivatives, history, holders) + presentation (the receipt interaction
  *is* the demo). It was also a pre-existing product with a new CMC
  integration — allowed, and it shows: depth beats novelty.

### #2 — Edy***ong (builder: edycutjong)
- Identified by handle match with the Round 2 author of Successor/NetMint
  (same masked pattern, same receipt-obsessed style). The specific Round 1
  project name could **not** be confirmed from public sources in this pass
  — see Gaps. His public Round 2 write-ups reference an RWA/wrapper
  analysis theme ("how far apart are the wrappers of the same asset?"),
  consistent with an RWA-flavoured Round 1 entry.

### #3 — Eep***eer
- **Not identified.** No public post surfaced that unmasks the handle or
  names the project. Recorded as a research gap, not guessed.

### Top 30 — Pegwatch (swag box tier)
- **What:** one sharp question — the *real* price of a dollar, a tokenised
  stock or gold, *from where you are* (country/rail-aware cost ladder).
- **Patterns:** every number on the page is a fetchable JSON file; a public
  read-only MCP server (`true_price` etc.); daily snapshots archived with
  a sha256; method notes published (measured vs the real underlying trade
  price, per-symbol percentiles so one outlier can't set the headline,
  outliers named and excluded explicitly).

### Top 30 — Keldavo Journal
- **What:** a post-trade evidence journal — reconstruct a finished trade,
  inspect a timestamped CMC market snapshot, save a private review.
- **Patterns:** evidence *scope kept intact* — the snapshot is explicitly
  NOT presented as a reconstruction of the trade window; source, freshness,
  cache state and a packet fingerprint shown; "facts with their scope
  kept intact" as the design slogan.

## 2. Round 2 live field (as of 2026-12-04, ~5 days left)

Catalogued from public repos/write-ups (the DoraHacks BUIDL page itself
is JS-rendered and returned 405 to text fetch — see Gaps):

| Project | Track | Concept | Notable patterns |
|---|---|---|---|
| **Successor** (edycutjong) | AI Agents | One question per holder of a migrated/renamed token: SWAP / SELL OLD / WRITE OFF / NOT VERIFIABLE | Obscure endpoint `/v2/cryptocurrency/info?aux=notice`; LLM *reads* the notice, **code decides** the verdict; census over top-2000 (161 notices, most end NOT VERIFIABLE — reported honestly); live site + 2:46 demo video; fails closed with no key |
| **NetMint** (edycutjong) | RWA | Tokenised-stock supply → net creation/redemption in USD, one verdict (REAL_INFLOW / OUTFLOW / RECOUNT / NOT VERIFIABLE) | Cross-checks CMC supply against on-chain `totalSupply` before believing its own headline (retracted a headline publicly); **receipt drawer** listing every CMC call verbatim (endpoint, params, UTC, credits, raw JSON); performance stats (5 calls / 7 credits / ~2 s) |
| **CMC Scout Agent** (Bobonsam) | AI Agents | MCP server (7 tools) + scheduled alerts | **Deterministic natural-language screener**: returns `parsed_filters`, the exact `api_query`, scanned/candidate counts, and a per-result explanation; transparent 0–100 risk_score with every component returned; live-evidence section in README with a dated real run |
| **cmc-mcp-server** (Razzshare102) | AI Agents | Keyless-first generic CMC MCP server, **20 tools** (prices, briefs, due diligence, DEX) | Breadth play; no single decision or user story |
| **Pegwatch** (returning) | RWA/Data | (Round 1 top-30, still publishing data) | See above |

**Saturation:** generic MCP tool servers (≥2, with 7–20 undifferentiated
tools), generic dashboards/screeners, LLM chat analysts, market briefs.
**White space:** (a) a *policy/gate decision* for downstream agents — Scout
has a score, Successor/NetMint have per-asset verdicts, nobody gates the
*whole market snapshot* with an enforceable contract; (b) freshness/
staleness semantics as a first-class, executable rule; (c) honest
NOT_VERIFIABLE as a designed state for *market* data; (d) the API-feedback
note treated as a deliverable (CMC: "worth more to us than any single
submission" — and it is a required submission item).

## 3. Adjacent winners — CoinGecko MCP Hackathon 2025

Judged on innovation / usefulness / community engagement. Winners:
- **Most Useful:** a beginner **trading simulator** — $1,000 virtual cash,
  real-time MCP data, risk-free practice. Usefulness = a concrete user
  doing a concrete thing safely.
- **Most Innovative:** voice access to market data via Siri + Claude.
- **Community Love:** **GeckoPilot**, a conversational analyst turning raw
  data into digestible expert-style analysis (gainers/losers, trending).
- Others: a market-as-weather browser widget (one-glance legibility), a
  liquidity-flow visualisation, a Telegram market assistant.
- **Lesson for us:** even in an MCP-native contest, the prizes went to a
  *specific user experience*, not to tool count. A gate with an exit code
  is a specific experience for a specific user (an agent operator).

## 4. Judging mapping (Round 2 criteria verified on the official page)

The official Round 2 page lists one weight set for all tracks (works 30 /
usefulness 25 / interesting API use 20 / code quality 15 / presentation
10) while noting per-track weightings live on the DoraHacks Tracks tab —
we could not read that tab (JS/405); treat 30/25/20/15/10 as governing
until the submission form confirms otherwise.

| Winner pattern | Criterion it feeds | Our adoption |
|---|---|---|
| Receipt per figure (Investor Intel, NetMint drawer, Pegwatch hashes) | Interesting API use 20, Presentation 10 | Evidence receipts upgraded: `elapsed` + payload sha256 per call; per-anomaly receipts scheduled |
| Single sharp verdict, code decides (Successor, NetMint) | Works 30, Usefulness 25 | Gate is the headline; brief is supporting evidence |
| Honest NOT VERIFIABLE / refuses buy-sell (Successor, Investor Intel) | Works 30, Usefulness 25 | Gate gains NOT_VERIFIABLE + explicit scope ("not trade advice") |
| Freshness/stale semantics (Investor Intel, Keldavo) | Works 30, Code quality 15 | Per-endpoint freshness windows; stale ⇒ NOT_VERIFIABLE, never silently fresh |
| Live deployed demo + dated live-evidence run (all) | Works 30, Presentation 10 | Keyless live run + `--record`/`--replay` bundles judges can re-run offline |
| Deterministic parser/score with inputs shown (Scout) | Code quality 15, Interesting 20 | Gate contract: reason_codes, policy_version, next_action, exit codes |
| API feedback as a deliverable (CMC's own text) | Required item; goodwill across criteria | `API_FEEDBACK.md` with 5 real, dated frictions |
| Narrow question, named user (Pegwatch, CoinGecko winners) | Usefulness 25 | Tagline rewritten as a question the gate answers for agent operators |

## 5. Win patterns (ranked)

1. **One decision, not a data dump.** Every top entry compresses CMC data
   into a single verdict a named user acts on.
2. **Receipts everywhere.** Provenance (source, timestamp, credits, hash,
   freshness) is displayed as a feature, not logged as an afterthought.
3. **Honest limits as a feature.** NOT VERIFIABLE states, scope kept
   intact, no buy/sell calls — epistemic discipline is what this jury
   demonstrably rewards (the same builder took #2 in Round 1 and is the
   strongest Round 2 entrant so far, with exactly this style).
4. **Runs without you.** Live deployed demo or an offline-replayable
   bundle; a dated, real live-evidence run in the README.
5. **Depth over breadth in API use.** One obscure-but-decisive endpoint
   (Successor's `aux=notice`) beats twenty generic ones.
6. **Deterministic core, LLM at the edges or nowhere.** Where an LLM
   appears, code still decides.
7. **A feedback note that proves real integration pain.** Required, and
   CMC says it out-values a submission.

## 6. Gaps we could not close

- Round 1 #3 (Eep***eer) project unidentified; Round 1 #2's project name
  unconfirmed (handle-level identification only).
- The DoraHacks BUIDL list and Tracks tab are JS-rendered (405 to text
  fetch); the Round 2 catalogue is from competitors' public repos and
  write-ups, so it is a strong sample, not a census. Late submissions
  (Dec 7–9) will change the field.
- Per-track judging weightings on the Tracks tab unverified; the official
  CMC page's single weight set is used.
- Round 1 winners' DoraHacks BUIDL pages (descriptions, demo links) could
  not be fetched directly for the same JS reason; extraction relies on
  the projects' own sites/repos.
