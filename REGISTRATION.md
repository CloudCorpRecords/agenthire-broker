# Agentverse Registration - Exact Steps

Status: Code ready. Registration needs Rene's ASI:One / Agentverse account sign in, which is a logged in web UI step handled on Rene's M1. Everything below is ready to paste. No seeds or passwords are in this file or the repo.

## How uAgents registration works
- Each Agent created with a seed gets a deterministic address (agent1...). Running the agent with an endpoint registers it with the Almanac contract, which makes it findable.
- For Agentverse hosted discovery, sign in at https://agentverse.ai, create or connect the agents, paste the README content below, and confirm they appear on ASI:One (https://asi1.ai).
- Programmatic route investigated: uagents Agent(..., endpoint=[...]) plus agent.run() performs Almanac registration automatically on startup when the endpoint is reachable. For a local laptop run, use a public tunnel or run on the M1 and use the Agentverse Agents tab to connect a local agent. There is no separate API key signup that bypasses the ASI:One account.

## Agent 1 - Broker Agent
Name: AgentHire Broker
Description: Routes a single job to the right specialist agent and can delegate to external Agentverse agents by address. Returns one combined brief.
README to paste: Send a JobRequest with field job containing a research topic, an SF events keyword, or a GitHub repo link / resume text. Test prompt: Research Fetch.ai
Price: 15 credits

## Agent 2 - Research Brief Agent
Name: Research Brief Agent by CloudCorpRecords
Description: Structured research brief on a company or topic with summary, key points, and source. Live Wikipedia public API data.
README to paste: Send JobRequest job = topic name, for example Fetch.ai. Returns JobResponse with a JSON brief.
Test prompt: Fetch.ai
Price: 10 credits

## Agent 3 - SF Events Scout Agent
Name: SF Events Scout
Description: Filtered SF tech events brief by category with venue, focus, and audience. Curated sample list, live filtering.
README to paste: Send JobRequest job = AI Agents, Startups, Hackathon, or Infrastructure.
Test prompt: AI Agents
Price: 5 credits

## Agent 4 - Resume / Repo Review Agent
Name: Resume and Repo Review Agent
Description: Scored review of a GitHub repo using live GitHub API data, or scored resume text feedback.
README to paste: Send JobRequest job = a github.com repo URL or resume text.
Test prompt: https://github.com/fetchai/uAgents
Price: 10 credits

## After sign in, do in order
1. Run .venv/bin/python run_all.py on the M1, copy the 4 printed agent addresses into SUBMISSION.md
2. In Agentverse, verify each agent is registered and search for it on ASI:One
3. On CrewBase marketplace, create the 4 listings from MARKETPLACE.md
4. Buy from 2 to 3 other sellers, record them in SUBMISSION.md, add addresses to .env EXTERNAL_AGENT_ADDRESSES, restart broker
5. Submit at https://hackathons.crewbasecollective.com/ before 18:00 PT

## Keys handling
Generated agent seeds used for local testing are the defaults in the agent files (public demo seeds, not Rene's accounts). For production registration, generate fresh seeds on the M1, store them only in ~/workspace/agentverse-winterhack/hidden_keys/ on that machine, never in git, chat, or this file. This workspace copy contains no secret values.
