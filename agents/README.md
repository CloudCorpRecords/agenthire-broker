# Agents

- broker_agent.py - Broker Agent, port 8000, routes jobs, external delegation by address
- research_agent.py - Research Brief Agent, port 8001, live Wikipedia briefs
- events_agent.py - SF Events Scout Agent, port 8002, filtered SF events briefs
- review_agent.py - Resume / Repo Review Agent, port 8003, GitHub API and text scoring

Shared protocol in shared/models.py, shared logic in shared/logic.py.
Each agent runs alone with .venv/bin/python agents/<file>.py or together via run_all.py.
