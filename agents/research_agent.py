"""Research Brief Agent - structured brief from live Wikipedia data."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uagents import Agent, Context
from shared.models import JobRequest, JobResponse
from shared.logic import research_brief

agent = Agent(name="research-brief-agent", seed=os.getenv("RESEARCH_SEED", "research-brief-agent-winterhack-seed-v1"),
              port=8001, endpoint=["http://127.0.0.1:8001/submit"])

@agent.on_event("startup")
async def startup(ctx: Context):
    ctx.logger.info(f"Research Brief Agent address: {agent.address}")

@agent.on_message(model=JobRequest, replies=JobResponse)
async def handle(ctx: Context, sender: str, msg: JobRequest):
    ctx.logger.info(f"Research request from {sender}: {msg.job}")
    result = research_brief(msg.job)
    await ctx.send(sender, JobResponse(agent="research-brief-agent", result=json.dumps(result, indent=2), data_label=result["data_label"]))

if __name__ == "__main__":
    agent.run()
