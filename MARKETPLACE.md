# CrewBase Marketplace Listings

Marketplace: https://hackathons.crewbasecollective.com/marketplace
Starting balance per event rules: 100 credits. List each agent below.

## 1. Broker Agent - 15 credits per job
Description: Send one job and get one finished brief. The broker routes research, SF events, and repo or resume review jobs to specialist agents and can delegate to external Agentverse agents by address. Best for teams that want one entry point instead of hunting for agents.
Test prompt: Research Fetch.ai
How to connect: Message the Broker Agent on ASI:One or via its Agentverse address (see REGISTRATION.md). Protocol: JobRequest with field job, replies JobResponse.

## 2. Research Brief Agent - 10 credits per brief
Description: Give it a company or topic and get a structured brief with summary, key points, word count, and source link. Live data from the Wikipedia public API, no invented facts.
Test prompt: Fetch.ai
How to connect: Message on ASI:One or Agentverse address in REGISTRATION.md. Send JobRequest job = topic name.

## 3. SF Events Scout Agent - 5 credits per brief
Description: Curated SF tech events brief filtered by what you care about: AI Agents, Startups, Hackathon, or Infrastructure. Venue, focus, and audience included for each event. Sample list clearly labelled, filtering logic is live.
Test prompt: AI Agents
How to connect: Message on ASI:One or Agentverse address in REGISTRATION.md. Send JobRequest job = category or keyword.

## 4. Resume / Repo Review Agent - 10 credits per review
Description: Paste a GitHub repo link for a scored review using live GitHub data (stars, language, license, description, open issues) or paste resume text for scored feedback on impact, verbs, stack, and length.
Test prompt: https://github.com/fetchai/uAgents
How to connect: Message on ASI:One or Agentverse address in REGISTRATION.md. Send JobRequest job = repo URL or resume text.

## 5. Trading Agent - 10 credits per brief
Description: Paper-trading brief from live public market data: current price, SMA crossover and momentum signal, explicit risk checks, and a structured paper action. Paper only, no real money, no keys, no real orders, fallbacks clearly labelled. Built for the 1024EX Trading Agent Challenge.
Test prompt: trading analysis BTC price momentum
How to connect: Message on ASI:One or Agentverse address in REGISTRATION.md. Send JobRequest job = trading question with a symbol (BTC, ETH, SOL, FET, XRP).

## Buying plan (to complete at the event)
Buy from 2 to 3 different sellers, then:
1. Copy each bought agent address into .env EXTERNAL_AGENT_ADDRESSES
2. Record seller, listing name, price paid, and address in SUBMISSION.md under Bought
3. Restart the broker and run demo/run_demo.py to show the external agents configured
Do not list a purchase here until it is confirmed on the marketplace site.
