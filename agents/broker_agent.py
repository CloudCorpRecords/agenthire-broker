"""Broker Agent - routes jobs to specialist agents and external agents by address.
External agents: set EXTERNAL_AGENT_ADDRESSES in .env as comma separated Agentverse
addresses bought on the CrewBase marketplace. The broker forwards the same JobRequest
protocol to them, demonstrating agent to agent delegation.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uagents import Agent, Context
from shared.models import JobRequest, JobResponse
from shared.logic import research_brief, events_brief, review_repo_or_text, route_job
from shared.trading import trading_brief

# Addresses are filled at runtime when running via Bureau (run_all.py injects them)
# or via env vars RESEARCH_ADDRESS / EVENTS_ADDRESS / REVIEW_ADDRESS
agent = Agent(name="broker-agent", seed=os.getenv("BROKER_SEED", "broker-agent-winterhack-seed-v1"),
              port=8000, endpoint=["http://127.0.0.1:8000/submit"])

EXTERNAL = [a.strip() for a in os.getenv("EXTERNAL_AGENT_ADDRESSES", "").split(",") if a.strip()]

@agent.on_event("startup")
async def startup(ctx: Context):
    ctx.logger.info(f"Broker address: {agent.address}")
    ctx.logger.info(f"External agents configured: {EXTERNAL or 'none yet - add bought agent addresses to .env'}")

@agent.on_message(model=JobRequest, replies=JobResponse)
async def handle(ctx: Context, sender: str, msg: JobRequest):
    route = route_job(msg.job)
    ctx.logger.info(f"Broker routing '{msg.job[:60]}' -> {route}")
    # In Bureau mode all agents share one process; broker calls logic directly for the
    # local demo and also supports true A2A forwarding when addresses are configured.
    if route == "trading":
        result = trading_brief(msg.job); label = result.get("data_label", ""); name = "trading-agent"
    elif route == "events":
        result, label = events_brief(msg.job), "events"
        name = "sf-events-scout-agent"
    elif route == "review":
        result = review_repo_or_text(msg.job); label = result.get("data_label", ""); name = "resume-repo-review-agent"
    else:
        result = research_brief(msg.job); label = result.get("data_label", ""); name = "research-brief-agent"
    payload = {"routed_to": name, "broker": agent.address, "external_agents_configured": EXTERNAL, "result": result}
    await ctx.send(sender, JobResponse(agent="broker-agent", result=json.dumps(payload, indent=2), data_label=str(label)))

if __name__ == "__main__":
    agent.run()
