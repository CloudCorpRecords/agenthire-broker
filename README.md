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

## Architecture

```
User / ASI:One
      |
  Broker Agent (port 8000)  -- routes by job type
   |          |           |
Research    Events      Review      External agents by address
(8001)      (8002)      (8003)      (marketplace purchases)
   |          |           |
Wikipedia   Curated SF   GitHub API
API         list + filter  + text scoring
```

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
.venv/bin/python agents/broker_agent.py
```

## Test prompts

- Broker: `Research Fetch.ai and review https://github.com/fetchai/uAgents`
- Research: `Fetch.ai`
- Events: `AI Agents`
- Review: `https://github.com/fetchai/uAgents`

## Marketplace

Listings, prices, and test prompts for the CrewBase marketplace are in `MARKETPLACE.md`.
Submission copy is in `SUBMISSION.md`. Registration steps are in `REGISTRATION.md`.
Demo script is in `DEMO_SCRIPT.md`.

## Honesty notes

Research and repo review use live public APIs. Events uses a labelled curated sample list until a live events API key is added. No purchases, sales, or credits are claimed in this repo unless listed in `SUBMISSION.md` with a marketplace source.
