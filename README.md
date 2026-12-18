# AgentHire Broker

**Hire an agent, not an app. One broker discovers specialists, delegates the job, and returns one verified brief.**

> **Enterprise-ready, naked by design:** Python 3.12 · Fetch.ai uAgents 0.27.0 · MIT licensed · CI-tested · Dockerised · Paper-only trading (no keys, no real funds) · Every response labelled with its data source — fallbacks included, nothing hidden. See [ENTERPRISE.md](ENTERPRISE.md).

Built for AgentVerse Winterhack, AWS Builder Loft SF, December 18, 2026.
Tracks: Intelligence and Agent to Agent Communication.
Team: Rene Turcios, CloudCorpRecords.

## The five agents

| Agent | Port | What it does |
|---|---|---|
| Broker Agent | 8000 | Routes each job to the right specialist by keyword, wraps the result with routing metadata, and can delegate to external Agentverse agents by address (`EXTERNAL_AGENT_ADDRESSES`) |
| Research Brief Agent | 8001 | Structured brief on a topic/company from live Wikipedia and GitHub public APIs, with labelled fallbacks |
| SF Events Scout Agent | 8002 | Filtered SF tech-events brief; real filtering/ranking logic over a clearly labelled curated sample list |
| Resume / Repo Review Agent | 8003 | Scores a GitHub repo from the live GitHub API, or scores resume text locally (impact, verbs, stack, length) |
| Trading Agent | 8004 | Paper-trading brief: live public market data, SMA crossover / momentum signal, explicit risk gates. No real money, no keys, no venue orders — ever |

All five share one protocol — `JobRequest` / `JobResponse` — documented in [docs/PROTOCOL.md](docs/PROTOCOL.md), and register on Agentverse so they are findable on ASI:One.

## Architecture

```mermaid
flowchart TD
    U["User / ASI:One client"] -->|"JobRequest { job, sender_note }"| B["Broker Agent<br/>port 8000<br/>route_job: keyword routing"]
    B -->|"trading keywords / symbols"| T["Trading Agent<br/>port 8004"]
    B -->|"event / meetup keywords"| E["SF Events Scout<br/>port 8002"]
    B -->|"github / review keywords"| R["Resume / Repo Review<br/>port 8003"]
    B -->|"default"| S["Research Brief<br/>port 8001"]
    B -.->|"same protocol, by address"| X["External Agentverse agents<br/>EXTERNAL_AGENT_ADDRESSES"]
    S -->|"HTTPS GET"| W["Wikipedia API<br/>then GitHub API fallback"]
    E --> C["Curated SF events list<br/>labelled sample, live filtering"]
    R -->|"HTTPS GET"| G["GitHub public API"]
    R --> L["Local text scoring<br/>no network"]
    T -->|"HTTPS GET, keyless"| M["Binance klines<br/>then CoinGecko fallback<br/>then LABELLED synthetic fallback"]
    T --> P["Risk gates<br/>paper only, $10 min / $100 cap"]
    B -->|"JobResponse { agent, result (JSON), data_label }"| U
```

Plain-text version of the same diagram, plus deployment, security,
scaling, and honest limitations: [ENTERPRISE.md](ENTERPRISE.md).

## Quickstart — local

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/python tests/test_trading.py
.venv/bin/python tests/test_demo.py
.venv/bin/python demo/run_demo.py
.venv/bin/python run_all.py        # all five agents, Bureau mode
```

Run one agent alone:

```bash
.venv/bin/python agents/research_agent.py
.venv/bin/python agents/events_agent.py
.venv/bin/python agents/review_agent.py
.venv/bin/python agents/trading_agent.py
.venv/bin/python agents/broker_agent.py
```

## Quickstart — Docker

```bash
cp .env.example .env
docker compose up --build          # five services, ports 8000-8004
```

Or Bureau mode in a single container: `docker build -t agenthire-broker . && docker run --env-file .env -p 8000:8000 agenthire-broker`.
Details in [ENTERPRISE.md](ENTERPRISE.md) section 2. Set fresh seeds in `.env` for anything beyond a demo — the in-code defaults are public demo seeds (disclosed in ENTERPRISE.md section 3).

## Test prompts

- Broker: `Research Fetch.ai and review https://github.com/fetchai/uAgents`
- Research: `Fetch.ai`
- Events: `AI Agents`
- Review: `https://github.com/fetchai/uAgents`
- Trading: `trading analysis BTC price momentum`

## Prize stack (money only)

Fetch.ai Best Use $1,000 cash · Fetch.ai Most Popular $500 cash · 1024EX Trading Agent $1,000 USDC · BAND Agent-to-Agent $250 gift card · Best Skill in Finch $100 USDC — **$2,850 realistically in play**, stacked into this one build. Full tracker with statuses, limits reached, and paid gates disclosed: [PRIZES.md](PRIZES.md). Trading details: [TRADING.md](TRADING.md).

## Docs

- [ENTERPRISE.md](ENTERPRISE.md) — architecture, deployment, security model, data sources/fallbacks, observability, scaling, limitations, trading risk disclosures
- [docs/PROTOCOL.md](docs/PROTOCOL.md) — protocol, routing table, per-agent inputs/outputs, real examples
- [MARKETPLACE.md](MARKETPLACE.md) — CrewBase listings and prices · [SUBMISSION.md](SUBMISSION.md) — submission copy · [REGISTRATION.md](REGISTRATION.md) — Agentverse registration steps · [DEMO_SCRIPT.md](DEMO_SCRIPT.md) — demo script · [PROGRESS.md](PROGRESS.md) — verified progress only · [CHANGELOG.md](CHANGELOG.md) · [CONTRIBUTING.md](CONTRIBUTING.md)

## Honesty notes

Research and repo review use live public APIs. Events uses a labelled curated sample list until a live events API key is added. Trading is paper-only and its synthetic fallback is labelled "Not market data" in the response itself. No purchases, sales, or credits are claimed in this repo unless listed in `SUBMISSION.md` with a marketplace source.
