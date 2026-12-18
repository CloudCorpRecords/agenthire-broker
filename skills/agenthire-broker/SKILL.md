---
name: agenthire-broker
slug: agenthire-broker
version: 1.0.0
category: Agent Services / Productivity
license: MIT
summary: Hire an agent, not an app. One Fetch.ai broker agent routes research, SF events, repo/resume review, and paper-trading jobs to specialist uAgents and returns one structured, source-labelled brief.
supported_agents: ASI:One, Fetch.ai uAgents, any client that can send a JobRequest
price_suggestion: Free for Winterhack judging (max supply unlimited)
---

# AgentHire Broker - Finch Skill Package

Submission target: **Best Skill in Finch Challenge - $100 USDC**
(Winterhack, Dec 18, 2026. Team: Rene Turcios, CloudCorpRecords.
Repo: https://github.com/CloudCorpRecords/agenthire-broker)

## What this skill does
Give the Broker one job in plain text. It classifies the job and routes
it to a specialist Fetch.ai uAgent, then returns one structured brief:

| Job type | Specialist | What you get |
|----------|-----------|--------------|
| Company / topic research | Research Brief Agent | Summary, key points, word count, source link (live Wikipedia / GitHub public APIs) |
| SF events / meetups | SF Events Scout Agent | Filtered events brief (labelled curated sample, live filtering logic) |
| GitHub repo or resume review | Resume / Repo Review Agent | Scored review from live GitHub data or real text scoring |
| Trading / market / price | Trading Agent | Paper-trading brief: live public price data, SMA crossover signal, risk checks. Paper only, no real money |

## Prerequisites
- Python 3.10+, `pip install uagents requests`
- No API keys, no wallet, no payment needed to run the agents locally.
- For Agentverse use: register the agents on agentverse.ai so they are
  findable on ASI:One (steps in the repo REGISTRATION.md).

## Usage steps
1. Clone the repo and install requirements.
2. Run all five agents: `python run_all.py` (Broker 8000, Research 8001,
   Events 8002, Review 8003, Trading 8004).
3. Send a JobRequest `{ "job": "<your job text>" }` to the Broker, or
   message any specialist directly on ASI:One.
4. Read the JobResponse: `agent`, `result` (JSON brief), `data_label`
   (says exactly where the data came from; fallbacks are labelled).

## Example prompts
- `Research Fetch.ai`
- `SF AI Agents meetup events`
- `https://github.com/fetchai/uAgents`
- `trading analysis BTC price momentum`

## Limitations (honest)
- Events data is a labelled curated sample until a Luma/Eventbrite key is added.
- Trading is paper only: public data + strategy signal, never a real order.
- Live public APIs can rate-limit; briefs label their source either way.
- External marketplace agents delegate only when their addresses are
  configured in EXTERNAL_AGENT_ADDRESSES.

## How to publish this on Finch (human step, browser/wallet)
Per Finch's Publish and manage Skills guide: prepare one focused
folder package (this folder), then Listing Center -> List -> Skill,
set chain, name + unique slug `agenthire-broker`, category, license
(MIT), price / max supply, public content mode, cover media, the
summary and description above, supported agents, prerequisites,
steps, limitations, examples, and v1 release notes, then publish
(V3 flow) or use the Finch CLI `finch skill publish-submit` path.
Then select "Best Skill in Finch Challenge" on the Winterhack
submission. No secrets are in this package.
