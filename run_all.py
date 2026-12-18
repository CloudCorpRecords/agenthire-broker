"""Run all 5 agents together with a Bureau. Usage: .venv/bin/python run_all.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from uagents import Bureau
from agents.research_agent import agent as research
from agents.events_agent import agent as events
from agents.review_agent import agent as review
from agents.trading_agent import agent as trading
from agents.broker_agent import agent as broker

if __name__ == "__main__":
    bureau = Bureau(port=8000, endpoint=["http://127.0.0.1:8000/submit"])
    for a in [research, events, review, trading, broker]:
        bureau.add(a)
        print(f"{a.name}: {a.address}")
    bureau.run()
