"""Resume / Repo Review Agent - scored feedback from GitHub API or text scoring."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uagents import Agent, Context
from shared.models import JobRequest, JobResponse
from shared.logic import review_repo_or_text

agent = Agent(name="resume-repo-review-agent", seed=os.getenv("REVIEW_SEED", "resume-repo-review-agent-winterhack-seed-v1"),
              port=8003, endpoint=["http://127.0.0.1:8003/submit"])

@agent.on_event("startup")
async def startup(ctx: Context):
    ctx.logger.info(f"Review Agent address: {agent.address}")

@agent.on_message(model=JobRequest, replies=JobResponse)
async def handle(ctx: Context, sender: str, msg: JobRequest):
    result = review_repo_or_text(msg.job)
    await ctx.send(sender, JobResponse(agent="resume-repo-review-agent", result=json.dumps(result, indent=2), data_label=result.get("data_label", "")))

if __name__ == "__main__":
    agent.run()
