# TRADING.md - Trading Agent, RiverBit, 1024EX

## Trading Agent (5th uAgent, port 8004)
- File: agents/trading_agent.py, logic in shared/trading.py
- Protocol: same JobRequest / JobResponse as all other agents.
- Send e.g. `trading analysis BTC price momentum` and the Broker routes
  it to the Trading Agent (keywords: trading, trade, market price,
  momentum, paper trade, btc, eth, sol, crypto price).
- Real work: live public market data from Binance public klines
  (CoinGecko fallback), SMA 5/20 crossover + momentum signal, explicit
  risk checks (paper only, $10 minimum, $100 cap, 5% drawdown gate),
  and a structured trade brief: symbol, last price, candles used,
  signal + reason, SMAs, momentum, risk verdict, paper action.
- If both live APIs are unreachable it uses a clearly labelled
  synthetic fallback series. It never presents fallback as live data.
- PAPER ONLY: no real money, no private keys, no venue orders, ever.

## 1024EX Trading Agent Challenge ($1,000 USDC)
Research (2026-12-18, via Finch task page and event pages):
- The related Finch onboarding task says: Step 1, visit 1024ex.com,
  sign up or connect a wallet to create a 1024EX account, submit the
  public wallet address / UID plus a logged-in account screenshot.
  Step 2, connect or set up your trading agent on 1024EX and submit
  the agent name/ID (or wallet address) plus a screenshot of the
  connected agent. No deposit or trade required for that onboarding
  bonus; the $1,000 USDC championship is the separate competition at
  https://www.1024ex.com/championship/trading-agent-winterhack-s1
  (JS-heavy page, full rules not text-readable; verify in browser).
- That signup is a BROWSER + WALLET step for Rene. Tree does not
  connect wallets. Never share private keys, seed phrases, passwords.
- Our side is ready: the Trading Agent is the agent to connect, and
  its name/ID once registered on Agentverse is `trading-agent`.

## RiverBit ($300 USDC pool, Finch task)
- Live check 2026-12-18 09:12 PT: Submission Limit Reached
  (100 submitted). Build done anyway, cheap.
- shared/riverbit_client.py: order lifecycle shape from the task spec
  (place resting order, query, cancel, open position, close position,
  2+ markets, 5 limit-test cases, JSON report structure). It refuses
  to run until a human completes the fund claim and an API wallet is
  authorized, and it carries no default endpoint and no keys.
- IMPORTANT DISCLOSURE: the RiverBit guide page fetched during this
  build did not pass the runtime safety check on external content, so
  no code, SDK, endpoint, or instruction was copied or installed from
  it. The client is built from the Winterhack task description only
  and must be wired to the venue API by a human-reviewed pass after
  the fund claim.
- trading/run_riverbit_test.py prints the exact human steps and stops.
  Human steps (Rene, browser, new empty wallet only): claim test
  funds once at the RiverBit testnet faucet (human check), authorize
  an API wallet (7 days, trading only, cannot withdraw), set
  RIVERBIT_BASE_URL + public API wallet address locally, re-run.

## Tests
- tests/test_trading.py: routing (trading + all old routes), strategy
  uptrend / downtrend / short-series, SMA, risk gates, symbol parse,
  brief shape, RiverBit human gate. Output recorded in
  tests/test_output.txt (appended trading section).
