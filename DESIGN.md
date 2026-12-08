# DESIGN & WORK LOG — Build with CMC: API Hackathon Round 2

- **Event:** Build with CMC: API Hackathon Round 2 (CoinMarketCap × DoraHacks)
- **Deadline:** 2026-12-09 23:59 UTC (2026-12-10 08:59 JST) · **Track:** AI Agents and Automation
- **Judging:** works 30 / usefulness 25 / interesting API use 20 / code quality 15 / presentation 10
- **Status:** Registration DONE (DoraHacks `kingcry811`; CMC API free account on the same account email). Phase 1 (research + design + scaffold) done 2026-12-04.
- **Gates NOT crossed in this phase:** no public GitHub repo created, no DoraHacks submission, no X post. Those are separate gated steps (see "Needed from Renga").

## Process — four-party council (standing pattern)

Per Renga's standing rule (2026-11-26 / 2026-12-04): Claude Code, Codex and Gemini/agy each deliberated **internally first** (knowledge-equipped majority + fresh-eyes minority), then a joint council decided; Mira (coordinator) joins directly. Volume weighted toward Codex; Claude Code reserved for deeper tasks. Subscription credits only; no new paid API.

**Council execution record (2026-12-04, all three parties actually ran):**
- **Codex** (`codex-cli 0.164.0-alpha.9`, subscription): internal deliberation completed on retry (first run hung on stdin; rerun with stdin closed succeeded). Position: `council/codex.md` (527 words).
- **Claude Code** (`~/.local/bin/claude`, subscription): completed (923 words). Position: `council/claude.md`. It also inspected the scaffold and critiqued its scoring.
- **Gemini / agy** (`agy 1.5.24`, `GEMINI_FORCE_FILE_STORAGE=true TZ=UTC`, family-plan quota): completed (1,254 words). Position: `council/agy.md`.
- **Mira (coordinator):** API research from official docs (below), scaffold build, live keyless verification, joint synthesis.
- No party was unavailable; the full four-party council was achieved for this phase.

## 1. CMC API research (official sources, verified 2026-12-04)

Sources:
- Docs home: https://coinmarketcap.com/api/documentation/v1/
- Quick start / auth: https://coinmarketcap.com/api/documentation/guides/quick-start
- API + plans: https://coinmarketcap.com/api/
- Hackathon page: https://coinmarketcap.com/api/resources/api-hackathon-2026-11/

**Auth:** header `X-CMC_PRO_API_KEY: <key>` (query-param form exists but is discouraged — leaks into logs). Base URL `https://pro-api.coinmarketcap.com`. Response envelope: `data` + `status{timestamp, error_code, elapsed, credit_count}` — the status block is our built-in evidence source. Do not call the Pro API from client-side JS (key must stay server-side).

**Keyless Public API (official):** selected endpoints answer with **no key** at `https://pro-api.coinmarketcap.com/public-api` (18 Standard + 17 DEX endpoints, GET only, shared IP rate pool, 429 possible). Verified live from this VM on 2026-12-04 (see §4).

**Plans (official pricing page, as read 2026-11/12):**
- **Basic (free):** 15,000 call credits/month, 50 requests/minute, 60+ endpoints, 1 year daily / 1 month intraday history, commercial-use licence. Credits: 1 per successful call + 1 per extra 100 data points on list endpoints + 1 per extra `convert` currency.
- **Startup:** free for every hackathon participant **for the duration of the event** (granted after DoraHacks registration — Renga is registered, so it should attach to his CMC account email). Higher credits/limits; exact figures to be confirmed on his dashboard in Phase 2.
- Endpoint entitlement is per-plan: endpoints outside a plan return HTTP 403, error `1006` "Plan Not Authorized" (documented for e.g. historical quotes and trending/gainers-losers on lower tiers).

**Endpoints selected (all usable on Basic/Startup):**

| Endpoint | Use | Tier note |
|---|---|---|
| `GET /v1/cryptocurrency/listings/latest` | Top-100 universe: price, %chg 1h/24h/7d, volume_24h, market_cap | Core; ~1 credit per 100 assets |
| `GET /v1/global-metrics/quotes/latest` | Regime: total market cap, BTC dominance | Core; 1 credit |
| `GET /v3/fear-and-greed/latest` | Sentiment regime: value + classification | Core; 1 credit; updates ~15 min |
| `GET /v1/cryptocurrency/trending/gainers-losers` | Cross-check of extreme movers | **Optional / feature-flagged** — may 403 on Basic; skip cleanly, fall back to listings-derived movers |

Polling guidance from official Academy guides: listings/quotes ~60 s cache; Fear & Greed ~15 min. A full scan costs ~3–4 credits → even a 15-min schedule (~11.5k credits/mo) fits Basic; the demo needs only a handful of runs.

## 2. Council positions (summaries; full texts in `council/`)

- **Codex — "Market Triage":** simple web UI, one Run button, ≤5 ranked attention cards; 3 endpoints only (cut gainers-losers); relative move vs universe median + turnover flags; **exclude stablecoins** (documented CMC-ID list); expandable request ledger as evidence; risks: tier entitlement, uneventful market (keep a labelled recorded run), misleading-signal wording.
- **Claude Code — "CMC Brief Agent":** stdlib-only Python CLI (`now` + `watch` modes) + static HTML; criticised the scaffold's arbitrary score multipliers and misnamed "momentum_divergence"; proposed **robust z-score (median/MAD)** scoring per snapshot, evidence footer with `status.elapsed`/`credit_count` + sha256 of saved raw JSON (`--record`); feature-freeze Day 3; submit Dec 8 for buffer.
- **agy/Gemini — "CMC PulseGuard":** cross-endpoint triangulation (4 endpoints incl. gainers-losers with 403 fallback); macro **regime classifier** (5 regimes from F&G + breadth + mcap change); an **Agent Gate** verdict (`ALLOW` / `CAUTION` / `HALT_RISK`) as machine-readable JSON for downstream agents; live-proof drawer with credit-budget meter; cuts: no LLM in core, no DB, no wallets/auth, single static HTML (no JS build pipeline).
- **Fresh-eyes minorities (all camps, convergent):** a judge gives ~3 minutes — lead with one plain-language verdict ("what's unusual, why, proof it's live"), make the live moment undeniable within 10 seconds, never let mock data pass for live.

## 3. Joint council decision

**Adopted concept — "CMC Brief Agent" (`cmc-brief`):** a stdlib-only Python agent (CLI first, static-HTML rendering of the same brief, no server/framework) that:

1. Fetches the 3 core endpoints (gainers-losers optional, feature-flagged, graceful 403 skip).
2. Classifies the market regime (F&G + global metrics + breadth) in one headline line.
3. Detects anomalies deterministically and ranks them; emits an **Agent Gate** verdict (`ALLOW`/`CAUTION`/`HALT_RISK`, with reasons) in the JSON output — the "automation" hook other agents can consume.
4. Prints a Markdown brief whose **Evidence section names every endpoint** with CMC's own `status.timestamp`, `credit_count` (and `elapsed` from Phase 2), plus a payload snippet.
5. Runs in three clearly-labelled modes: **live** (env key), **keyless live** (official public API), **mock** (bundled fixtures, banner-labelled MOCK — never presented as live).

**Rationale:** CLI+static HTML is the only UI all three camps' scope cuts survive; deterministic rules protect the 30-point "works" score and are unit-testable; cross-endpoint regime+anomaly+gate gives the "interesting API use" (20) without an LLM in the core path; the evidence ledger directly answers the submission requirement of "visible evidence of a real API call".

**Adopted for Phase 2 (from camps):** robust z-score (median/MAD) scoring replacing/augmenting fixed thresholds (Claude); relative-to-median move (Codex); stablecoin exclusion — **already implemented** (Codex; independently confirmed by live data, §4); `--record` raw-JSON evidence + `elapsed` (Claude/agy); `watch` mode (Claude) as stretch only; regime classifier (agy) in simplified form.

**Rejected / cut:** web server & JS frameworks, LLM summarisation in the core path, wallets/portfolios/alerts/accounts, historical/OHLCV & DEX endpoints, databases, multi-currency conversion, Telegram/Discord delivery (a generic `--webhook` may be added only if time remains).

## 4. Verification performed in Phase 1

- Scaffold runs end-to-end in mock mode; 3 unit tests pass.
- **Live keyless run succeeded 2026-12-04 11:37 UTC** (no key): brief generated from real CMC data — total market cap $1,835,180,554,348, BTC dominance 56.0%, Fear & Greed **5 (Extreme fear)**, top anomaly ZEC +30.39%/24h; evidence shows `status.timestamp 2026-12-04T11:37:26.446Z`, `credit_count 1`. Sample saved at `examples/sample_live_brief.md`.
- Live run also exposed the stablecoin volume artefact (USDT/FDUSD/USD1 topping volume-intensity) → stablecoin exclusion implemented same day; tests still pass.

## 5. Build plan & milestones (deadline 2026-12-09 23:59 UTC)

| Date (UTC) | Milestone |
|---|---|
| Dec 4 | ✅ Research, council, design, scaffold (mock + keyless live verified) |
| Dec 5 | Authenticated run with Renga's key (via Secure Vault); record live fixtures + contract tests; z-score scoring rewrite of `detect.py`; evidence `elapsed` + `--record` |
| Dec 6 | Static HTML output; Agent Gate JSON finalised; regime headline; `watch` mode (stretch); expanded tests |
| Dec 7 | **Feature freeze.** README polish, demo script, demo video draft (live run on camera) |
| Dec 8 | Public GitHub repo (**gated — Renga approval**); final demo recording with real key; submission form pre-filled |
| Dec 9 | Renga posts #BuildwithCMC on X (**his account, gated**); paste post URL into DoraHacks form; **submit before 23:59 UTC** (target: submit Dec 8–9 morning JST, keeping buffer) |

## 6. Needed from Renga (and when)

1. **CMC API key — by Dec 5–6:** add it via the Secure Vault capture page (never in chat, never committed; code reads `CMC_API_KEY` env only). Needed for the authenticated demo recording and to confirm the Startup-tier upgrade landed on his account. Note: the project already demos live without it via the official keyless API, so this is not a hard blocker for building.
2. **Public GitHub repo approval — Dec 8:** the submission requires a *public* repo (hackathon exception to the private-by-default rule, per his 2026-12-04 standing note). Creating/publishing it is a separate gated step.
3. **#BuildwithCMC X post — at submission (Dec 8–9):** must come from Renga's X account, linking the DoraHacks submission; the post URL is pasted into the submission form. Wording will be drafted for his one-tap approval.
4. Nothing else: no fees, no paid APIs, no other accounts.

## 7. Risks

- **Startup tier not yet attached** to Renga's CMC account → mitigated: core endpoints work on Basic and even keyless; verify tier on Dec 5.
- **Quiet market on demo day** → relative/z-score scoring always yields a ranked list; keep the labelled Dec 4 live sample + record the video in a volatile window.
- **Gainers-losers 403 on Basic** → feature-flagged, clean skip, listings-derived fallback (per Claude + agy camps).
- **Key leakage** → env-var only, `.gitignore` covers `.env`, evidence never includes headers; keys scrubbed from logs/recordings checklist.

## 8. Research reflection (Phase 2, 2026-12-04)

Full research: `research/winners-research.md`. Four-party council re-run
for this phase (Codex / Claude Code / agy internal deliberations in
`council/phase2-*.md`, volume weighted to Codex+agy; all three ran, none
unavailable). Strongest patterns found: **one decision not a data dump;
receipts everywhere; honest limits (NOT VERIFIABLE, no buy/sell) as a
feature** — the style that took Round 1 #1 (Investor Intel) and #2, and
that Round 2's strongest entrant (Successor/NetMint) repeats. Round 2's
AI-Agents field is saturated with generic MCP servers (7–20 tools) and
screeners; the white space is an enforceable *gate contract*.

**Changes applied because of the research:**
1. **Gate is now a contract** (Codex+Claude+agy convergent): JSON gains
   `scope` ("agent_preflight_for_brief_use" — explicitly *not* trade
   advice, adopting Investor Intel's refusal), `policy_version`,
   `reason_codes[]`, `next_action`. Implemented in `gate.py`.
2. **NOT_VERIFIABLE fourth state** (Successor's best move, all camps):
   missing/mock/stale required inputs short-circuit the Gate; unknown
   freshness is reported UNKNOWN, never assumed fresh.
3. **Executable freshness** (Investor Intel/Keldavo receipts): per-endpoint
   windows (listings 10m, global 15m, F&G 26h) in `assess_data_issues()`.
4. **Exit-code contract** (Claude+agy): CLI exits 0 ALLOW / 10 CAUTION /
   20 HALT_RISK / 30 NOT_VERIFIABLE, so any cron/CI/agent can preflight
   with `cmc-brief … || stand-down`.
5. **Receipts upgraded** (Investor Intel/NetMint/Pegwatch): evidence now
   carries `status.elapsed` and the payload's sha256 per call.
6. **`--record` / `--replay`** (Claude+agy): recorded bundles (payloads +
   evidence.json) replay offline with original receipts, labelled
   REPLAY — judges can verify with no key (Round 1/2 winners all ship a
   demo that runs without the author present).
7. **Downstream consumer demo** (Codex): `examples/agent_consumer.py` —
   a ~20-line agent that reads only the Gate JSON and stands down on
   HALT/NOT_VERIFIABLE. This is the demo video's central beat.
8. **`API_FEEDBACK.md`** (CMC's own "worth more than any submission"):
   5 real dated frictions (keyless 429 with no retry hint, v1/v3 quote
   shape, F&G's two clocks, late 403/1006 entitlement discovery,
   credit-budget invisibility) + what we did about each.
9. **Naming/presentation:** display name becomes **CMC Preflight**
   (Claude's proposal, agy's "CMC Gate" close second; package/CLI stay
   `cmc-brief`). Tagline: "The check your agent runs before it acts on a
   market brief — exit 0, or stand down." Demo opens with the consumer
   being halted, then the receipt behind the halt.
10. **Watch mode DROPPED** (all camps: replay + failure handling beat a
    daemon for a solo Dec 9 build). Plan table in §5 is amended by this
    section: Dec 6 = HTML receipt page + per-anomaly receipt IDs +
    z-score (unchanged); the stretch slot goes to the tiered-enrichment
    item below, not watch.

**Accepted but scheduled (not yet implemented):**
- Per-anomaly receipt IDs linking each flag to endpoint/as_of/rule/inputs
  (Dec 5–6, with the z-score rewrite).
- Tiered enrichment (agy): only when z-score flags a mover, one batched
  `/v2/cryptocurrency/info?aux=notice` call (1 credit) to check migration/
  exploit/delist notices and escalate the Gate — Successor's decisive
  endpoint, used as an escalation check, not a top-2000 crawl (Dec 6, if
  the z-score rewrite lands on time).

**Rejected, with reasons:**
- Generic MCP server / tool breadth (Razzshare/Scout saturation; a day of
  work to become less distinct). At most a single stdio `check_market_gate`
  tool on Dec 8 if everything else is done.
- 0–100 risk score (Scout's pattern): false precision next to a categorical
  gate with reasons.
- LLM narration / NL screener / chat analyst: breaks determinism, adds
  keys; the field is crowded with them.
- Live hosted deployment: ops risk for a solo build; static HTML from a
  replay bundle is the demo surface.
- Top-2000 census (Successor): credit burn for a stat we don't need;
  our base-rate line uses the top-100 universe we already fetch.
- Historical/trend claims from a snapshot (Keldavo's scope lesson): a
  brief is labelled a snapshot, never a reconstruction or a trend.
