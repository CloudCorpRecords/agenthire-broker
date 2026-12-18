# PROTOCOL.md — AgentHire Broker Protocol Reference

All five agents speak one protocol, defined in `shared/models.py`
(Fetch.ai uAgents `Model` classes). This document matches the code as
of Dec 18, 2026 — routing keywords are copied from
`shared/logic.py: route_job`, ports and addresses from the agent files
and `PROGRESS.md`.

## Message models

```python
# shared/models.py
class JobRequest(Model):
    job: str                 # the job text: a topic, a query, a URL, or text to review
    sender_note: str = ""    # optional free-text note from the sender (unused by routing)

class JobResponse(Model):
    agent: str               # responding agent's name, e.g. "trading-agent"
    result: str              # JSON string (indent=2) with the structured result
    data_label: str = ""     # where the data came from; fallbacks are labelled here
```

`result` is a JSON *string*, not a nested object — parse it after
receiving the response. Every specialist's parsed result also carries
its own `data_label` where the logic provides one.

## Agents

Addresses below are derived from the **public demo seeds** in the agent
files (see the security disclosure in `ENTERPRISE.md` section 3). Set
fresh seeds in `.env` for a real deployment and the addresses change.

| Agent | Name in responses | Port | Endpoint | Address (demo seed) |
|---|---|---|---|---|
| Broker | `broker-agent` | 8000 | `http://127.0.0.1:8000/submit` | `agent1qvy2h7ydrwc4de8w4ucaz8kdh779qy2x5qsxqx5g7luvl00du0sqshfnxrm` |
| Research Brief | `research-brief-agent` | 8001 | `http://127.0.0.1:8001/submit` | `agent1q0nzj48fhlndr5nld7q2p58tgxa8pg0sq8vuvz02cu8auzadqg7d2p0khtm` |
| SF Events Scout | `sf-events-scout-agent` | 8002 | `http://127.0.0.1:8002/submit` | `agent1q0g9kprvefmw7ncaffzm2enrusr372lh5xd3rxn038l8vj4pq2hjk66lrnp` |
| Resume / Repo Review | `resume-repo-review-agent` | 8003 | `http://127.0.0.1:8003/submit` | `agent1qgj4pktdngtw3c75arwcdkm4a6m55f2jhah49ymx6yufnu8c4h8vsd5r32z` |
| Trading | `trading-agent` | 8004 | `http://127.0.0.1:8004/submit` | `agent1qvwqpl0c3utvzer44wzpx7h26rsgpv7ll9ra3045jzhyl5npk3nyq9ftlvv` |

In Bureau mode (`run_all.py`) all agents share one process and the
Bureau endpoint on port 8000.

## Broker routing

Send a job to the Broker and it picks the specialist. Routing is
keyword matching on the lowercased job text, evaluated **in this
order** (`route_job` in `shared/logic.py`):

| Priority | Route | Keywords (substring match, any one) |
|---|---|---|
| 1 | `trading` | `trading`, `trade`, `market price`, `price of`, `momentum`, `paper trade`, `btc`, `eth`, `sol`, `crypto price` |
| 2 | `events` | `event`, `meetup`, `sf ` (with trailing space), `san francisco` |
| 3 | `review` | `github`, `repo`, `resume`, `review`, `cv` |
| 4 | `research` | default — anything else |

Consequences worth knowing, stated plainly:

- Trading wins ties: "review the BTC market price" routes to Trading.
- Events beats Review: "review the SF meetup" routes to Events.
- The Broker's response `result` JSON wraps the specialist result:

```json
{
  "routed_to": "trading-agent",
  "broker": "<broker agent address>",
  "external_agents_configured": [],
  "result": { "...specialist result object..." }
}
```

`external_agents_configured` echoes the addresses set in
`EXTERNAL_AGENT_ADDRESSES` (empty list when none are configured — the
Broker logs the same fact at startup). In Bureau mode the Broker calls
the specialists' shared logic in-process; standalone, specialists can
also be hired directly at their own endpoints, and external Agentverse
agents are addressed with the same `JobRequest`/`JobResponse` protocol.

## Per-agent inputs and outputs

### Research Brief Agent — `research_brief(job)`
- **Input:** `job` = topic or company name (e.g. `Fetch.ai`).
- **Output fields:** `topic`, `summary` (≤1200 chars), `word_count`,
  `key_points` (first 3 sentences), `source`, `data_label`.
- **Sources:** Wikipedia REST summary → Wikipedia search (title match
  only) → GitHub org/user API (+ top 3 repos by stars).
- **No-coverage behaviour:** returns a brief whose summary says no
  summary was found. It never invents content.

### SF Events Scout Agent — `events_brief(job)`
- **Input:** `job` = free-text query; tokens longer than 2 chars
  (excluding `meetup`/`event(s)`) are matched against event
  name+category+focus. No matches returns the full list.
- **Output fields:** `query`, `count`, `events[]` (`name`, `venue`,
  `category`, `focus`, `audience`), `data_label`, `tip`.
- **Source:** a 5-event curated sample list in `shared/logic.py`,
  labelled as such in every response. Filtering and ranking are live
  logic; the list is the demo limitation, disclosed in the label.

### Resume / Repo Review Agent — `review_repo_or_text(job)`
Two modes, chosen by content:
- **Repo mode** — `job` contains `github.com/<owner>/<repo>`:
  live GitHub API lookup. Output: `type: "github_repo"`, `repo`,
  `score` (50 base, +10 each for description, >10 stars, language,
  licence, not archived; capped at 100), `stars`, `forks`, `language`,
  `description`, `open_issues`, `feedback[]`, `data_label`.
  If the GitHub call fails (e.g. HTTP 403 rate limit), the input falls
  through to text mode — check `type` and `data_label` to tell which
  path produced a response.
- **Text mode** — anything else: local scoring, 25 points per signal.
  Output: `type: "text_review"`, `score`, `signals` (`quantified
  impact`, `action verbs`, `tech stack named`, `length ok` = 200–4000
  chars), `feedback[]`, `data_label`.

### Trading Agent — `trading_brief(job, order_usd=20.0)`
- **Input:** `job` = free text containing a symbol. Recognised symbols
  (`shared/trading.py`): `BTC`, `ETH`, `SOL`, `FET`, `XRP`; default
  `BTC` when none is found.
- **Output fields:** `symbol`, `last_price`, `candles_used`, `signal`
  (`signal`: BUY / SELL / HOLD_LONG_BIAS / HOLD, `reason`, `fast_sma`,
  `slow_sma`, `momentum_pct_slow_window`), `risk` (`approved`,
  `checks`, `note`), `paper_action`, `paper_order_usd`, `data_label`,
  `venue_note`.
- **Strategy:** SMA crossover, fast 5 / slow 20, plus momentum over
  the slow window, on 60 candles (Binance 1h klines; CoinGecko ~3-day
  chart as fallback; labelled synthetic series if both are down).
- **Risk gates (all must pass for a paper action):** paper-only,
  order ≤ $100 cap, order ≥ $10 minimum, paper drawdown ≤ 5%, signal
  is BUY or SELL. Otherwise `paper_action` is
  `NO PAPER TRADE (risk or signal gate)`.
- **Hard limit:** this agent cannot place a real order. There is no
  code path for it. See `ENTERPRISE.md` section 8.

## Examples — from real demo output

Verbatim from `demo/demo_output.txt`, generated by
`.venv/bin/python demo/run_demo.py` on Dec 18, 2026 (~09:47 PT).
Live values (prices, stars) are from that run and will differ on yours.
The full file is committed in `demo/demo_output.txt`.

### Example 1 — Repo review (live GitHub data)

Request:
```json
{"job": "https://github.com/fetchai/uAgents"}
```
Response `result` (parsed):
```json
{
  "type": "github_repo",
  "repo": "fetchai/uAgents",
  "score": 100,
  "stars": 1644,
  "forks": 361,
  "language": "Python",
  "description": "A fast and lightweight framework for creating decentralized agents with ease.",
  "open_issues": 63,
  "feedback": [
    "Has a clear description",
    "Licensed",
    "Primary language: Python"
  ],
  "data_label": "Live data from GitHub public API"
}
```

### Example 2 — Trading brief (live CoinGecko data, paper only)

Request:
```json
{"job": "trading analysis BTC price momentum"}
```
Response `result` (parsed):
```json
{
  "symbol": "BTC",
  "last_price": 45663.9311,
  "candles_used": 60,
  "signal": {
    "signal": "BUY",
    "reason": "fast SMA crossed above slow SMA (golden cross)",
    "fast_sma": 45041.7481,
    "slow_sma": 44824.6767,
    "momentum_pct_slow_window": -0.032
  },
  "risk": {
    "approved": true,
    "checks": {
      "paper_only": true,
      "order_within_cap": true,
      "order_above_minimum": true,
      "drawdown_within_limit": true,
      "actionable_signal": true
    },
    "note": "Paper trading only. No real money, no keys, no venue order is ever sent by this agent."
  },
  "paper_action": "PAPER BUY",
  "paper_order_usd": 20.0,
  "data_label": "Live data from CoinGecko public API (no key, read only)",
  "venue_note": "Built for the 1024EX Trading Agent Challenge concept (prediction / trading agent on testnet). This agent reads public data and paper trades only; connecting it to 1024EX requires Rene to sign up / connect a wallet on 1024ex.com in a browser (see PRIZES.md)."
}
```

### Example 3 — Events (curated sample, labelled)

Request:
```json
{"job": "SF AI Agents meetup events"}
```
Response `result` (parsed, event list shortened to the first hit —
the full run returned 2 events; see `demo/demo_output.txt`):
```json
{
  "query": "SF AI Agents meetup events",
  "count": 2,
  "events": [
    {
      "name": "AI Agent Builders Meetup",
      "venue": "AWS Builder Loft, SF",
      "category": "AI Agents",
      "focus": "Multi agent systems, Fetch.ai, ASI:One",
      "audience": "Builders"
    }
  ],
  "data_label": "Curated sample list for demo. Filtering and ranking logic is live. Plug in Luma or Eventbrite API key in .env to replace the source.",
  "tip": "Ask for AI Agents, Startups, Hackathon, or Infrastructure to filter."
}
```

### Example 4 — Research with no coverage (real, not staged)

Request:
```json
{"job": "Fetch.ai"}
```
In the same Dec 18 run, Wikipedia had no summary for this exact topic
and the response said so instead of inventing one:
```json
{
  "topic": "Fetch.ai",
  "summary": "No Wikipedia summary found for this exact topic. Try a company or technology name.",
  "word_count": 14,
  "source": "https://en.wikipedia.org",
  "data_label": "Live data from Wikipedia and GitHub public APIs"
}
```
(Earlier the same day, with the GitHub fallback reachable, this job
returned a GitHub-based brief — 100 public repos, top repos listed.
Live-source results vary by reachability and rate limits; the
`data_label` and `source` fields are how you tell what you got.)

### Example 5 — Resume text review (fully local)

Request:
```json
{"job": "Built and shipped a Python agent system, launched to 500 users, improved latency 40% using React and SQL. Led design."}
```
Response `result` (parsed):
```json
{
  "type": "text_review",
  "score": 75,
  "signals": {
    "quantified impact": true,
    "action verbs": true,
    "tech stack named": true,
    "length ok": false
  },
  "feedback": [
    "Good: quantified impact",
    "Good: action verbs",
    "Good: tech stack named",
    "Missing: length ok"
  ],
  "data_label": "Local scoring logic on the text you provided. No data invented."
}
```

## Synthetic-data policy

Nothing in the examples above is synthetic. The only synthetic data
path in the system is the Trading Agent's last-resort price series,
and it is labelled in `data_label` as
"FALLBACK: live APIs unreachable, using a labelled synthetic series to
demonstrate strategy logic only. Not market data." If you ever see
that label, the numbers are a deterministic sine series from
`shared/trading.py`, produced so the strategy logic can be
demonstrated and tested offline — never present them as market data.
