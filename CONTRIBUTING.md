# Contributing to AgentHire Broker

Short version: keep it honest, keep it tested.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # replace the demo seeds with your own
```

## Ground rules

- **No invented data.** Every response carries a `data_label`. If a
  source is a fallback, a sample, or synthetic, the label says so in
  the response itself. PRs that blur that line will not be merged.
- **Paper only.** No code path may place a real order, touch a real
  wallet, or read a private key. Trading stays paper/testnet, with the
  risk gates in `shared/trading.py` intact.
- **No secrets in the repo.** Seeds and tokens go in `.env` (gitignored).
  The demo seed defaults in the agent files are public by design; never
  commit a real seed anywhere else.
- **One protocol.** New agents speak `JobRequest` / `JobResponse`
  (`shared/models.py`) and document themselves in `docs/PROTOCOL.md`.

## Before you open a PR

```bash
.venv/bin/python tests/test_trading.py
.venv/bin/python tests/test_demo.py
.venv/bin/python demo/run_demo.py
```

All trading tests must pass. The demo suite's live GitHub test can fail
on a third-party rate limit (HTTP 403) — if that is the only failure,
say so in the PR with the error; do not claim an all-pass you did not see.

Update `CHANGELOG.md`, and update `ENTERPRISE.md` / `docs/PROTOCOL.md`
in the same PR whenever behaviour, ports, routing, or data sources change.
