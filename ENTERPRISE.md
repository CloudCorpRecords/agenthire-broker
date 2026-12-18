# ENTERPRISE.md — AgentHire Broker: Enterprise Readiness

"Naked enterprise" means everything about this system is inspectable:
architecture, data sources, fallbacks, limits, and risks are documented
in this repo, next to the code that implements them. Nothing in this
document describes a capability the code does not have. Where a feature
is a demo, a fallback, or not yet wired, it says so.

- Project: AgentHire Broker — a broker agent that routes jobs to
  specialist agents and returns one structured brief.
- Owner: CloudCorpRecords / Rene Turcios.
- Built for: AgentVerse Winterhack, AWS Builder Loft SF, Dec 18, 2026.
- Stack: Python 3.12, Fetch.ai uAgents 0.27.0, `requests`. That is the
  whole runtime dependency list (`requirements.txt`).

## 1. Architecture overview

Five agents, one shared protocol (`shared/models.py`:
`JobRequest` / `JobResponse`), one process model with two run modes.

| Agent | File | Port | Role |
|---|---|---|---|
| Broker | `agents/broker_agent.py` | 8000 | Routes each job by keyword (`shared/logic.py: route_job`), calls the matching specialist logic, wraps the result with routing metadata, and can be configured with external Agentverse agent addresses |
| Research Brief | `agents/research_agent.py` | 8001 | Structured brief on a topic/company from live public APIs |
| SF Events Scout | `agents/events_agent.py` | 8002 | Filtered SF tech-events brief from a labelled curated list |
| Resume / Repo Review | `agents/review_agent.py` | 8003 | GitHub repo review via live GitHub API, or local resume/text scoring |
| Trading | `agents/trading_agent.py` | 8004 | Paper-trading brief from live public market data, SMA/momentum strategy, explicit risk gates |

Run modes:

1. **Bureau mode (demo / single host):** `run_all.py` starts all five
   agents in one Bureau on port 8000. In this mode the Broker calls the
   specialists' shared logic directly in-process; this is the mode the
   demo (`demo/run_demo.py`) exercises.
2. **Standalone mode:** each agent file runs its own agent on its own
   port with a `/submit` endpoint, so any Agentverse client (including
   ASI:One) can hire a specialist directly. The Broker also supports
   true agent-to-agent forwarding by address for external agents listed
   in `EXTERNAL_AGENT_ADDRESSES`.

Full protocol details: `docs/PROTOCOL.md`.

## 2. Deployment model

- **Local:** virtualenv + `requirements.txt`, `cp .env.example .env`,
  then `run_all.py` or a single agent file. See README quickstart.
- **Container:** `Dockerfile` (python:3.12-slim, non-root user) and
  `docker-compose.yml` run the five agents as five services, one port
  each, with a TCP healthcheck per service. Configuration is injected
  via `.env`; no secrets are baked into the image.
- **Agentverse:** each agent registers on Agentverse under the
  Almanac contract when run with network access to the Almanac, making
  it discoverable on ASI:One. Registration is an operator step
  (`REGISTRATION.md`); this repo does not claim registration that has
  not been read back — current status is tracked in `PROGRESS.md`.
- **State:** the system is stateless. No database, no message queue, no
  persisted user data. Restarting any agent loses nothing but in-flight
  requests.

## 3. Security model

- **Paper-only trading, by construction.** The Trading Agent contains
  no order-placement code path for any real venue. It reads public
  market data and computes a *paper* action. Risk gates are enforced in
  `shared/trading.py: risk_check` and unit-tested: paper-only flag,
  $10 minimum, $100 maximum per paper position, 5% paper drawdown
  limit, and only BUY/SELL signals are actionable (HOLD never trades).
- **No keys, no real funds.** No agent reads, stores, or transmits a
  private key, seed phrase, wallet credential, or API secret for any
  trading venue. Market data comes from keyless public endpoints.
  The RiverBit module (`shared/riverbit_client.py`) is testnet-only,
  ships with no default endpoint and no keys, and refuses to run until
  a human has claimed test funds in a browser and authorised an API
  wallet — it never automates a faucet claim and never reads a private
  key.
- **Secrets handling.** Agent identity seeds come from environment
  variables (`BROKER_SEED`, `RESEARCH_SEED`, `EVENTS_SEED`,
  `REVIEW_SEED`, `TRADING_SEED`). `.env` and `hidden_keys/` are
  gitignored. Honest disclosure: the agent files contain *public demo
  seed defaults* so the demo runs out of the box; those identities must
  be treated as public. Any production deployment MUST set fresh seeds
  via the environment and keep them secret — an address derived from a
  demo seed is not a secured identity.
- **Network surface.** Each agent exposes only its uAgents `/submit`
  endpoint on its port. All outbound calls are HTTPS GETs to the public
  APIs listed in section 4. No inbound data is executed; job text is
  treated as data (routing keywords, a URL to look up, or text to
  score).
- **Input handling limits (stated, not hidden).** Job text is not
  sanitised beyond the parsers in `shared/`; the GitHub URL parser only
  accepts `github.com/<owner>/<repo>` shapes, and the trading symbol
  parser only recognises the five symbols in `shared/trading.py`.
  Deployments exposing these agents publicly should put them behind
  rate limiting (see scaling notes).

## 4. Data sources and fallbacks

Every response carries a `data_label` field stating where its data
came from. Fallbacks are labelled in the response itself, never
silently substituted.

| Agent | Primary source | Fallback(s) | Labelled in response? |
|---|---|---|---|
| Research | Wikipedia REST summary API | Wikipedia search (title-match only), then GitHub org/user API + top repos | Yes — `data_label` |
| Events | Curated sample list in `shared/logic.py` (5 events) | None — list *is* the source; filtering/ranking logic is live | Yes — label states it is a curated demo list and names the Luma/Eventbrite plug-in point |
| Review (repo) | GitHub public API | If the API call fails, falls through to local text scoring of the input string | Yes — `data_label` on both paths |
| Review (text) | Local scoring logic (quantified impact, action verbs, tech stack, length) | n/a — fully local | Yes |
| Trading | Binance public klines (keyless, read-only) | CoinGecko public market chart; if both are unreachable, a deterministic synthetic sine series | Yes — the synthetic fallback label explicitly says "Not market data" |

Known external dependency risk: the unauthenticated GitHub public API
rate-limits by IP (HTTP 403). This affects the repo-review path and one
test; it is a documented, pre-existing limitation, not a code defect.
Setting `GITHUB_TOKEN` is listed in `.env.example` as a future option;
the current code does not send it.

## 5. Observability and logging

- Each agent logs to stdout via the uAgents `Context` logger: startup
  logs print the agent's own address; the Broker logs every routing
  decision (`job prefix -> route`); Research and Trading log the sender
  and job on each request.
- The Broker logs how many external agents are configured at startup
  ("none yet" is logged honestly when the list is empty).
- Demo and test runs are captured as files: `demo/demo_output.txt` and
  `tests/test_output.txt` are the verbatim outputs of the last verified
  runs, committed to the repo.
- Container mode: `docker-compose.yml` services log to stdout/stderr,
  so `docker compose logs` is the log route; the healthcheck is a TCP
  connect to each agent's port.
- Not present (stated plainly): no metrics exporter, no tracing, no
  centralised log aggregation, no alerting. For a hackathon-scale
  deployment stdout logs are proportionate; section 6 names the path.

## 6. Scaling notes

- Agents are stateless and independent: scale by running more copies
  of a specialist behind its own addresses/ports; the Broker's routing
  function (`route_job`) is a pure function and is trivially testable
  and replaceable.
- The real bottlenecks are the third-party public APIs (Wikipedia,
  GitHub, Binance, CoinGecko rate limits), not this code. Production
  scaling means: authenticated GitHub requests, response caching for
  research/trading briefs, and per-agent rate limiting in front of
  `/submit`.
- Bureau mode is single-process and is a demo topology. The production
  topology is the standalone/container mode: one process per agent,
  independently restartable.
- uAgents/Almanac registration, not local throughput, is the discovery
  scaling path: registered agents are findable on ASI:One without the
  operator running public infrastructure per agent.

## 7. Limitations — stated honestly

- Events data is a 5-item curated sample, not a live events feed.
- Research quality depends on Wikipedia/GitHub coverage; a topic with
  no article and no GitHub org returns an explicit "no summary found"
  brief rather than invented content.
- Trading strategy is a single textbook indicator (SMA 5/20 crossover
  plus momentum over a 60-candle window, 1h candles on Binance /
  ~3 days on CoinGecko). It is a demonstration strategy, not a
  validated investment strategy (see section 8).
- The RiverBit client implements the order-lifecycle shape from the
  task spec and raises `NotImplementedError` for venue calls until an
  operator wires a real testnet endpoint after the human claim step.
  It has never placed an order.
- No authentication is enforced on agent endpoints beyond the uAgents
  protocol itself; anyone who can reach a port can submit a job.
- CI exists (`.github/workflows/ci.yml`); the one live-GitHub-API test
  is non-blocking there because of the third-party rate limit above.
  All other tests are blocking.

## 8. Compliance and risk disclosures — Trading Agent

- **Not financial advice.** Trading Agent output is a mechanical
  indicator readout on public data. It is not a recommendation to buy
  or sell any asset, and it is not produced by a licensed adviser.
- **Paper only.** No real money is used, no real order can be sent by
  this code, and no venue account is connected. Connecting the agent
  concept to the 1024EX Trading Agent Challenge is a separate human
  step (sign-up / wallet connection on 1024ex.com) that this repo does
  not perform — see `PRIZES.md` and `TRADING.md`.
- **Backtest honesty.** No backtest, win rate, or profitability claim
  is made anywhere in this repo, because none has been run.
- **Data risk.** Public API prices can be delayed, incomplete, or —
  when both live sources fail — replaced by a labelled synthetic series
  for logic demonstration only. Any consumer must check `data_label`
  before using a brief for anything.
- **Jurisdiction / eligibility** for any prize or trading competition
  is the entrant's responsibility; this repo makes no representation
  about it.

## 9. Verification

- Tests: `tests/test_trading.py` (blocking, all passing at last run)
  and `tests/test_demo.py` (live-API suite; see the GitHub rate-limit
  note). Exact last-run results are recorded in `PROGRESS.md` and
  `tests/test_output.txt`.
- Every file pushed to GitHub for this upgrade was read back through
  the GitHub API after upload; read-back evidence is in `PROGRESS.md`.
- Licence: MIT (`LICENSE`). Changes: `CHANGELOG.md`.
  Contributions: `CONTRIBUTING.md`.
