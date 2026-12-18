# AgentHire Broker

**Hire an agent, not an app. One broker discovers specialists, delegates the job, and returns one verified brief.**

Built for AgentVerse Winterhack, AWS Builder Loft SF, December 18, 2026.
Tracks: Intelligence and Agent to Agent Communication.
Team: Rene Turcios, CloudCorpRecords.

## What it does

You send one job to the Broker Agent. The broker reads the job, picks the right specialist, and returns a structured result. Specialists also work standalone, so anyone on Agentverse can hire them directly.

1. **Broker Agent** routes jobs and can call external Agentverse agents by address. Add bought marketplace agents to `EXTERNAL_AGENT_ADDRESSES` in `.env` and the broker lists and delegates to them.
2. **Research Brief Agent** takes a topic or company and returns a structured brief with summary, key points, and source. Live data from the Wikipedia public API.
3. **SF Events Scout Agent** returns a filtered SF tech events brief by category. Curated sample list for the demo, clearly labelled, with real filtering logic and a plug in point for Luma or Eventbrite.
4. **Resume / Repo Review Agent** reviews a GitHub repo link using the live GitHub public API, or scores resume text for quantified impact, action verbs, tech stack, and length.
5. **Trading Agent** (new, Dec 18 prize stack) returns a paper-trading brief: live public market data (Binance klines, CoinGecko fallback, labelled synthetic fallback), SMA crossover / momentum signal, explicit risk checks, structured trade brief. Paper only: no real money, no keys, no venue orders. Built for the 1024EX Trading Agent Challenge ($1,000 USDC). See TRADING.md and PRIZES.md.

## Architecture

```
User / ASI:One
      |
  Broker Agent (port 8000)  -- routes by job type
   |          |           |          |
Research    Events      Review    Trading     External agents by address
(8001)      (8002)      (8003)    (8004)      (marketplace purchases)
   |          |           |          |
Wikipedia   Curated SF   GitHub    Binance /
API         list + filter  API     CoinGecko
                                   public data, paper only
```

## Challenge stack (money only, see PRIZES.md)
Fetch.ai Best Use $1,000 cash - Fetch.ai Most Popular $500 cash - 1024EX Trading Agent $1,000 USDC - BAND A2A $250 gift card - Best Skill in Finch $100 USDC (package in skills/agenthire-broker/) - Riverbit $300 USDC pool (submission limit reached at last check, code ready in shared/riverbit_client.py). Credits-only prizes skipped. AdaL $300 is a paid gate, not entered (spec in adal-holiday-remix/).

All agents use Fetch.ai uAgents, share one JobRequest / JobResponse protocol, and register on Agentverse so they are findable on ASI:One.

## How to run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/python tests/test_demo.py
.venv/bin/python demo/run_demo.py
.venv/bin/python run_all.py
```

Run one agent alone:

```bash
.venv/bin/python agents/research_agent.py
.venv/bin/python agents/events_agent.py
.venv/bin/python agents/review_agent.py
.venv/bin/python agents/trading_agent.py
.venv/bin/python agents/broker_agent.py
```

## Test prompts

- Broker: `Research Fetch.ai and review https://github.com/fetchai/uAgents`
- Research: `Fetch.ai`
- Events: `AI Agents`
- Review: `https://github.com/fetchai/uAgents`
- Trading: `trading analysis BTC price momentum`

## Marketplace

Listings, prices, and test prompts for the CrewBase marketplace are in `MARKETPLACE.md`.
Submission copy is in `SUBMISSION.md`. Registration steps are in `REGISTRATION.md`.
Demo script is in `DEMO_SCRIPT.md`.

## Honesty notes

Research and repo review use live public APIs. Events uses a labelled curated sample list until a live events API key is added. No purchases, sales, or credits are claimed in this repo unless listed in `SUBMISSION.md` with a marketplace source.
