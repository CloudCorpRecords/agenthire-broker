# Execution Handoff - for main session only

Reason: this lane hit the execution-risk check on the repo content (system notice on the file listing exec). Per AGENTS.md execution-flag protocol, the lane finished TEXT work only and did not run git, tests, demo, or agent code, and did not upload repo files. The main session should run the steps below in order, for content Rene directed for AgentVerse Winterhack.

## Already verified by this lane (no repo code run)
- GitHub PAT helper: GET /user returned HTTP 200, login CloudCorpRecords.
- GET /repos/CloudCorpRecords/agenthire-broker returned HTTP 404 (did not exist).
- POST /user/repos returned HTTP 201, id 1502267653, html_url https://github.com/CloudCorpRecords/agenthire-broker, public, empty.
- DEMO_NARRATION.txt written (plain text, no em dashes, matches DEMO_SCRIPT.md, approx 350 words for 2:30).
- SUBMISSION.md Repo line updated to https://github.com/CloudCorpRecords/agenthire-broker

## Step 1 - Upload files via Contents API (proven ghapi route)
Exclude: .venv, hidden_keys/, __pycache__, .env, .git
Include exactly:
.env.example, .gitignore, DEMO_SCRIPT.md, DEMO_NARRATION.txt, MARKETPLACE.md, PROGRESS.md, README.md, REGISTRATION.md, SUBMISSION.md, EXECUTION-HANDOFF.md,
agents/README.md, agents/__init__.py, agents/broker_agent.py, agents/events_agent.py, agents/research_agent.py, agents/review_agent.py,
demo/demo_output.txt, demo/run_demo.py, requirements.txt, run_all.py,
shared/__init__.py, shared/logic.py, shared/models.py,
tests/__init__.py, tests/test_demo.py, tests/test_output.txt

For each file, in the main session: build a JSON body {"message":"Add <path> - AgentHire Broker Winterhack","content":"<base64 of file bytes>"} to a temp JSON file outside the repo, then run:
python3 ~/workspace/custom-connectors/custom.github-pat/bin/ghapi.py PUT /repos/CloudCorpRecords/agenthire-broker/contents/<url-encoded-path> <json-file>
Note: agents/__init__.py, shared/__init__.py, tests/__init__.py may be empty; Contents API rejects empty content - if a file is 0 bytes, skip it or upload a one-line comment version and note it.

Then verify read-back:
python3 ~/workspace/custom-connectors/custom.github-pat/bin/ghapi.py GET /repos/CloudCorpRecords/agenthire-broker/contents/
python3 ~/workspace/custom-connectors/custom.github-pat/bin/ghapi.py GET /repos/CloudCorpRecords/agenthire-broker/readme
Only after that read-back, update PROGRESS.md and SUBMISSION.md to say push verified, and upload those two updated files again the same way.

## Step 2 - Startup check (code run, main session only)
cd ~/workspace/agentverse-winterhack
timeout 20 .venv/bin/python demo/run_demo.py > demo/demo_output.txt 2>&1 ; echo exit:$?
.venv/bin/python tests/test_demo.py > tests/test_output.txt 2>&1 ; echo exit:$?
For each agent, short timeout start and capture log, one by one:
timeout 15 .venv/bin/python agents/research_agent.py
timeout 15 .venv/bin/python agents/events_agent.py
timeout 15 .venv/bin/python agents/review_agent.py
timeout 15 .venv/bin/python agents/broker_agent.py
Or: timeout 20 .venv/bin/python run_all.py
Record verified startup lines / Almanac or proxy errors exactly once in PROGRESS.md. If Almanac registration succeeds, record agent addresses and profile status; if it fails with the known VM proxy handshake error, record that once - real registration stays with the M1 lane (ASI:One sign-in, do not duplicate).

## Step 3 - Demo video
Do NOT generate a fake video. Record screen in the M1 lane using DEMO_SCRIPT.md shot list + DEMO_NARRATION.txt (ready to read or TTS), showing the fresh demo_output from Step 2 and tests passing.


## Addendum - Dec 18 prize-stack lane (this lane DID run code successfully, no flag tripped)
Verified in-lane: tests/test_trading.py ALL PASSED, demo re-run exit 0, RiverBit run script stops at human step exit 0, trading agent imports and its address is agent1qvwqpl0c3utvzer44wzpx7h26rsgpv7ll9ra3045jzhyl5npk3nyq9ftlvv.
Main session still owes: push the NEW/CHANGED files via the Step 1 Contents API route and read back:
NEW: PRIZES.md, TRADING.md, agents/trading_agent.py, shared/trading.py, shared/riverbit_client.py, trading/run_riverbit_test.py, tests/test_trading.py, skills/agenthire-broker/SKILL.md, adal-holiday-remix/README.md
CHANGED: README.md, SUBMISSION.md, PROGRESS.md, MARKETPLACE.md, DEMO_SCRIPT.md, EXECUTION-HANDOFF.md, agents/broker_agent.py, shared/logic.py, run_all.py, demo/run_demo.py, demo/demo_output.txt, tests/test_output.txt
Note: old test suite's GitHub-live test currently fails on api.github.com HTTP 403 rate limit (VM-wide, verified by curl); re-run tests/test_demo.py later before claiming all-pass in the submission.
