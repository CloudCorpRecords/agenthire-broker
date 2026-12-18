# Changelog

All notable changes to AgentHire Broker. Dates are PT, 2026.

## [Unreleased] — 2026-12-18: Naked Enterprise upgrade

- `ENTERPRISE.md`: architecture, deployment model, security model,
  data sources and fallbacks, observability, scaling notes, honest
  limitations, and trading compliance/risk disclosures.
- `docs/PROTOCOL.md`: full JobRequest/JobResponse protocol reference —
  routing keywords, per-agent address/port/inputs/outputs, and example
  requests/responses from real demo output.
- `Dockerfile` + `docker-compose.yml`: all five agents as container
  services with per-service TCP healthchecks; non-root image.
- `.github/workflows/ci.yml`: CI running the trading suite and the demo
  suite; the live GitHub API test is non-blocking (third-party rate
  limit) with the reason documented in the workflow.
- `LICENSE` (MIT), `CONTRIBUTING.md`, this changelog.
- `.env.example`: added `TRADING_SEED` and `RIVERBIT_BASE_URL`.
- README: enterprise badge line, Mermaid architecture diagram, 5-agent
  table, local + Docker quickstarts, prize-stack summary.

## [0.2.0] — 2026-12-18: Five-agent prize stack

- Added the **Trading Agent** (port 8004, `shared/trading.py`): live
  public market data (Binance klines, CoinGecko fallback, labelled
  synthetic fallback), SMA 5/20 crossover / momentum signal, paper-only
  risk gates ($10 min, $100 cap, 5% drawdown). Broker routing extended
  to trading keywords and symbols.
- Added `shared/riverbit_client.py` + `trading/run_riverbit_test.py`:
  RiverBit testnet order-lifecycle shape, gated on a human test-fund
  claim; no endpoint or keys shipped.
- Added `tests/test_trading.py` — all trading tests passed on the day.
- Added `PRIZES.md` (money-only prize tracker) and `TRADING.md`;
  Finch skill package in `skills/agenthire-broker/`; AdaL spec in
  `adal-holiday-remix/` (paid gate, not entered).

## [0.1.0] — 2026-12-18: Initial Winterhack build

- Four Fetch.ai uAgents — Broker (8000), Research Brief (8001),
  SF Events Scout (8002), Resume / Repo Review (8003) — on one shared
  JobRequest/JobResponse protocol.
- Live Wikipedia/GitHub research and repo review, labelled curated SF
  events list with real filtering logic, local resume scoring.
- Demo (`demo/run_demo.py`), tests (`tests/test_demo.py`), marketplace
  and submission docs. Repo published at
  https://github.com/CloudCorpRecords/agenthire-broker
