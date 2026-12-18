"""Trading Agent - paper-trading briefs from live public market data.
PAPER ONLY: no real money, no private keys, no venue orders.
Strategy: SMA crossover / momentum with explicit risk checks.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uagents import Agent, Context
from shared.models import JobRequest, JobResponse
from shared.trading import trading_brief

agent = Agent(name="trading-agent", seed=os.getenv("TRADING_SEED", "trading-agent-winterhack-seed-v1"),
              port=8004, endpoint=["http://127.0.0.1:8004/submit"])

@agent.on_event("startup")
async def startup(ctx: Context):
    ctx.logger.info(f"Trading Agent address: {agent.address}")

@agent.on_message(model=JobRequest, replies=JobResponse)
async def handle(ctx: Context, sender: str, msg: JobRequest):
    ctx.logger.info(f"Trading request from {sender}: {msg.job}")
    result = trading_brief(msg.job)
    await ctx.send(sender, JobResponse(agent="trading-agent", result=json.dumps(result, indent=2), data_label=result["data_label"]))

if __name__ == "__main__":
    agent.run()
