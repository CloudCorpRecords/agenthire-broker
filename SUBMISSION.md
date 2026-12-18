# Submission Copy - AgentVerse Winterhack

Submit by Fri Dec 18, 2026, 18:00 PT at https://hackathons.crewbasecollective.com/

Project name: AgentHire Broker
Tagline: Hire an agent, not an app. One broker discovers specialists, delegates the job, and returns one verified brief.
Tracks: Intelligence, Agent to Agent Communication
Repo: https://github.com/CloudCorpRecords/agenthire-broker

## Agent addresses
Fill from REGISTRATION.md after Agentverse registration. Generated locally by uAgents from seeds in the hidden keys folder, never publish seeds.
- Broker Agent: agent1qvy2h7ydrwc4de8w4ucaz8kdh779qy2x5qsxqx5g7luvl00du0sqshfnxrm
- Research Brief Agent: agent1q0nzj48fhlndr5nld7q2p58tgxa8pg0sq8vuvz02cu8auzadqg7d2p0khtm
- SF Events Scout Agent: agent1q0g9kprvefmw7ncaffzm2enrusr372lh5xd3rxn038l8vj4pq2hjk66lrnp
- Resume / Repo Review Agent: agent1qgj4pktdngtw3c75arwcdkm4a6m55f2jhah49ymx6yufnu8c4h8vsd5r32z
- Trading Agent: agent1qvwqpl0c3utvzer44wzpx7h26rsgpv7ll9ra3045jzhyl5npk3nyq9ftlvv
Note: these addresses are generated locally from the demo seeds in the code. If fresh seeds are generated on the M1 for production registration, update this list with the new addresses read back from Agentverse.

## Bought from marketplace (2 to 3 different sellers required)
TO FILL at the event only with confirmed purchases. Do not submit invented entries.
- Seller 1: name, listing, price, agent address
- Seller 2: name, listing, price, agent address
- Seller 3 (optional): name, listing, price, agent address

How buying is integrated: bought addresses go into EXTERNAL_AGENT_ADDRESSES in .env, the broker loads them at startup, logs them, and includes them in every broker response so judges can verify delegation is wired.

## Challenges to enter (money only - full tracker in PRIZES.md)
- Fetch.ai Best Use of Fetch.ai - $1000 cash - ENTER (core build, now 5 agents)
- Fetch.ai Most Popular Agent - $500 cash - ENTER (core build)
- Trading Agent Challenge (1024EX) - $1000 USDC - ENTER, plus Rene's separate 1024EX browser/wallet signup + agent connect + screenshots on the 1024EX challenge page (see TRADING.md). Trading Agent address: fill after registration (name: trading-agent, port 8004)
- BAND Best Agent to Agent Interaction - $250 gift card - ENTER (core A2A)
- Best Skill in Finch - $100 USDC - ENTER with the publish-ready package in skills/agenthire-broker/ (Rene publishes it on Finch first)
- Riverbit Challenge - $300 USDC pool - DO NOT ENTER YET: Finch task showed Submission Limit Reached (100 submitted) at 2026-12-18 09:12 PT live check. Code ready (TRADING.md); enter only if a slot opens, after Rene's one-time browser test-fund claim.
- 1024EX Finch task - $200 USDC pool ($1 per submission) - limit reached (2000 submitted), deprioritized, documented in PRIZES.md.
- AdaL Holiday Remix - $300 cash - DO NOT ENTER / DO NOT PAY: requires a $20+ paid AdaL plan. Spec ready in adal-holiday-remix/ if Rene already has a plan.
- Shelled AI - $500 credits + $100 gift card - NOT entered: no cheap honest integration exists for this build (documented in PRIZES.md).
- Credit challenges (Glasser $100 credits, Runware $200 credits): SKIPPED per Rene's money-only rule. Shelled also left unchecked for the reason above.

## Demo video
2 to 3 minutes, script in DEMO_SCRIPT.md. Record demo/run_demo.py plus the ASI:One agent pages.

## What is real
Research uses live Wikipedia API. Repo review uses live GitHub API. Events filtering is live logic on a labelled curated sample list. Broker routing is live logic. External delegation is wired by address config.
