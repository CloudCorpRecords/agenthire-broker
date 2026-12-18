#!/usr/bin/env python3
"""RiverBit testnet run script. STOPS at the human fund-claim step.

Run: .venv/bin/python trading/run_riverbit_test.py
It prints exactly what Rene must click, then exits. It never tries to
pass a human check, never asks for a private key, and places no orders
until RIVERBIT_BASE_URL and an authorized API wallet address exist.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.riverbit_client import RiverBitClient, HumanStepRequired

HUMAN_STEPS = """
=== HUMAN STEP REQUIRED - RENE, IN A BROWSER (about 10 minutes) ===
The RiverBit faucet has a human check an agent must not try to pass.
NOTE: the Finch task for RiverBit showed "Submission Limit Reached"
(100 submitted) in the live check on 2026-12-18 09:12 PT, so do this
only if a slot opens or the organizers confirm eligibility.

1. Create a NEW wallet (e.g. a fresh MetaMask account) that holds
   nothing of value. Never use a wallet with real funds.
2. Open the RiverBit testnet faucet page (pre.riverbit.io faucet),
   connect that new wallet, complete the human check, and sign.
   You receive test USDC (testnet only, no real money).
3. Create an API wallet (trading-only key, cannot withdraw) and
   authorize it once in the browser with the same wallet, validity
   7 days. NEVER paste a private key into chat, a repo, or a report.
4. Set RIVERBIT_BASE_URL and the API wallet ADDRESS (public only) in
   your local .env, then re-run this script to execute the agent test
   on 2 markets (XRP + LINK by default) plus the limit tests.
====================================================================
"""

if __name__ == "__main__":
    client = RiverBitClient()
    try:
        report = client.run_two_market_test()
        import json
        print(json.dumps(report, indent=2))
    except HumanStepRequired:
        print(HUMAN_STEPS)
        print("Stopping here by design. No orders placed, no funds claimed.")
