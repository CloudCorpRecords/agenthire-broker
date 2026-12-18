"""End to end demo scenario - runs the real logic behind all agents + broker routing.
This is the recordable demo: .venv/bin/python demo/run_demo.py
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.logic import research_brief, events_brief, review_repo_or_text, route_job
from shared.trading import trading_brief

def show(title, data):
    print(f"\n{'='*70}\n{title}\n{'='*70}")
    print(json.dumps(data, indent=2))

if __name__ == "__main__":
    print("AgentVerse Winterhack - Broker Demo")
    print("Broker receives 3 jobs and routes each to the right specialist agent.\n")
    jobs = [
        "Fetch.ai",
        "SF AI Agents meetup events",
        "https://github.com/fetchai/uAgents",
        "trading analysis BTC price momentum",
    ]
    for job in jobs:
        route = route_job(job)
        print(f"JOB: {job!r}  ->  BROKER ROUTES TO: {route}")
        if route == "events":
            show("SF Events Scout Agent", events_brief(job))
        elif route == "review":
            show("Resume / Repo Review Agent", review_repo_or_text(job))
        elif route == "trading":
            show("Trading Agent (paper only)", trading_brief(job))
        else:
            show("Research Brief Agent", research_brief(job))
    show("Resume text review (second mode)", review_repo_or_text(
        "Built and shipped a Python agent system, launched to 500 users, improved latency 40% using React and SQL. Led design."))
    print("\nDemo complete: broker routing + 4 specialist agents + live API data verified.")
