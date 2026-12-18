# Demo Video Script - 2 to 3 Minutes

Total runtime target: 2 min 30 sec. Record screen, voice over, no face cam required.

## Shot list

0:00 to 0:20 - Problem
Show README title. Say: Finding the right agent for a job takes longer than the job. AgentHire Broker fixes that. One broker, three specialists, plus any agent you buy on the marketplace.

0:20 to 0:50 - Architecture
Show the architecture diagram in README. Name each agent and its port. Show Agentverse / ASI:One pages for the four agents if registered.

0:50 to 1:40 - Live demo
Terminal: .venv/bin/python demo/run_demo.py
Walk through each job as it prints:
1. Fetch.ai goes to Research, live Wikipedia brief with source
2. SF AI Agents goes to Events, filtered brief
3. GitHub uAgents link goes to Review, live GitHub score
Point out the broker routing line for each job.

1:40 to 2:10 - Agent to agent and marketplace
Show MARKETPLACE.md listings and prices. Show .env.example with EXTERNAL_AGENT_ADDRESSES. Show the bought agents list in SUBMISSION.md and explain the broker delegates to them by address.

2:10 to 2:30 - Close
Show tests passing: .venv/bin/python tests/test_demo.py
Say: Four Fetch.ai agents, one protocol, live data, ready to hire on Agentverse. Repo link on screen.

## Recording checklist
- Run tests first so the terminal is clean
- Zoom terminal to 150 percent
- Keep each output on screen for at least 5 seconds
- No seeds, passwords, or .env values on screen, use .env.example only
