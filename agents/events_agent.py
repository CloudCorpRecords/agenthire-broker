"""SF Events Scout Agent - filtered SF tech events brief."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uagents import Agent, Context
from shared.models import JobRequest, JobResponse
from shared.logic import events_brief

agent = Agent(name="sf-events-scout-agent", seed=os.getenv("EVENTS_SEED", "sf-events-scout-agent-winterhack-seed-v1"),
              port=8002, endpoint=["http://127.0.0.1:8002/submit"])

@agent.on_event("startup")
async def startup(ctx: Context):
    ctx.logger.info(f"SF Events Scout address: {agent.address}")

@agent.on_message(model=JobRequest, replies=JobResponse)
async def handle(ctx: Context, sender: str, msg: JobRequest):
    result = events_brief(msg.job)
    await ctx.send(sender, JobResponse(agent="sf-events-scout-agent", result=json.dumps(result, indent=2), data_label=result["data_label"]))

if __name__ == "__main__":
    agent.run()
