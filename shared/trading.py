"""Trading logic for the Trading Agent. PAPER / TESTNET ONLY.

No real money, no private keys, no order placement on any real venue.
Market data: Binance public klines (no key) with CoinGecko as a second
public source. If both are unreachable, returns a clearly labelled
fallback built from a deterministic synthetic series so the strategy
logic can still be demonstrated and tested offline. The fallback is
never presented as live data.
"""
import math
import requests

HEADERS = {"User-Agent": "AgentVerse-Winterhack/1.0 (CloudCorpRecords)"}

SYMBOLS = {
    "BTC": ("BTCUSDT", "bitcoin"),
    "ETH": ("ETHUSDT", "ethereum"),
    "SOL": ("SOLUSDT", "solana"),
    "FET": ("FETUSDT", "fetch-ai"),
    "XRP": ("XRPUSDT", "ripple"),
}

MAX_POSITION_USD = 100.0      # paper cap per position
MAX_DRAWDOWN_PCT = 5.0        # refuse new entries past this paper drawdown
MIN_ORDER_USD = 10.0          # mirrors common venue minimums


def parse_symbol(job: str) -> str:
    j = (job or "").upper()
    for sym in SYMBOLS:
        if sym in j:
            return sym
    return "BTC"


def fetch_klines(symbol: str, limit: int = 60) -> dict:
    """Return {'closes': [...], 'data_label': str}. Live first, labelled fallback last."""
    pair, _ = SYMBOLS.get(symbol, SYMBOLS["BTC"])
    try:
        r = requests.get(
            "https://api.binance.com/api/v3/klines",
            params={"symbol": pair, "interval": "1h", "limit": limit},
            headers=HEADERS, timeout=10,
        )
        if r.ok and r.json():
            closes = [float(k[4]) for k in r.json()]
            return {"closes": closes,
                    "data_label": "Live data from Binance public klines API (no key, read only)"}
    except Exception:
        pass
    try:
        _, cg_id = SYMBOLS.get(symbol, SYMBOLS["BTC"])
        r = requests.get(
            f"https://api.coingecko.com/api/v3/coins/{cg_id}/market_chart",
            params={"vs_currency": "usd", "days": "3"},
            headers=HEADERS, timeout=10,
        )
        if r.ok and r.json().get("prices"):
            closes = [float(p[1]) for p in r.json()["prices"]][-limit:]
            return {"closes": closes,
                    "data_label": "Live data from CoinGecko public API (no key, read only)"}
    except Exception:
        pass
    # Labelled fallback: deterministic sine series, NOT market data.
    closes = [100.0 + 8.0 * math.sin(i / 6.0) + i * 0.15 for i in range(limit)]
    return {"closes": closes,
            "data_label": "FALLBACK: live APIs unreachable, using a labelled synthetic series to demonstrate strategy logic only. Not market data."}


def sma(values, window):
    if len(values) < window:
        return None
    return sum(values[-window:]) / window


def strategy_signal(closes, fast=5, slow=20) -> dict:
    """SMA crossover / momentum signal on a close series. Pure function, unit tested."""
    if len(closes) < slow + 1:
        return {"signal": "HOLD", "reason": "not enough data", "fast_sma": None, "slow_sma": None}
    f_now, s_now = sma(closes, fast), sma(closes, slow)
    f_prev, s_prev = sma(closes[:-1], fast), sma(closes[:-1], slow)
    momentum = (closes[-1] / closes[-slow] - 1.0) * 100 if closes[-slow] else 0.0
    if f_prev <= s_prev and f_now > s_now:
        signal, reason = "BUY", "fast SMA crossed above slow SMA (golden cross)"
    elif f_prev >= s_prev and f_now < s_now:
        signal, reason = "SELL", "fast SMA crossed below slow SMA (death cross)"
    elif f_now > s_now:
        signal, reason = "HOLD_LONG_BIAS", "fast SMA above slow SMA, uptrend, no fresh cross"
    else:
        signal, reason = "HOLD", "fast SMA below slow SMA, downtrend, no fresh cross"
    return {"signal": signal, "reason": reason,
            "fast_sma": round(f_now, 4), "slow_sma": round(s_now, 4),
            "momentum_pct_slow_window": round(momentum, 3)}


def risk_check(signal: str, order_usd: float, paper_drawdown_pct: float = 0.0) -> dict:
    checks = {
        "paper_only": True,
        "order_within_cap": order_usd <= MAX_POSITION_USD,
        "order_above_minimum": order_usd >= MIN_ORDER_USD,
        "drawdown_within_limit": paper_drawdown_pct <= MAX_DRAWDOWN_PCT,
        "actionable_signal": signal in ("BUY", "SELL"),
    }
    return {"approved": all(checks.values()), "checks": checks,
            "note": "Paper trading only. No real money, no keys, no venue order is ever sent by this agent."}


def trading_brief(job: str, order_usd: float = 20.0) -> dict:
    symbol = parse_symbol(job)
    data = fetch_klines(symbol)
    closes = data["closes"]
    sig = strategy_signal(closes)
    risk = risk_check(sig["signal"], order_usd)
    last = closes[-1] if closes else None
    action = "PAPER " + sig["signal"] if risk["approved"] else "NO PAPER TRADE (risk or signal gate)"
    return {
        "symbol": symbol,
        "last_price": round(last, 4) if last else None,
        "candles_used": len(closes),
        "signal": sig,
        "risk": risk,
        "paper_action": action,
        "paper_order_usd": order_usd,
        "data_label": data["data_label"],
        "venue_note": "Built for the 1024EX Trading Agent Challenge concept (prediction / trading agent on testnet). This agent reads public data and paper trades only; connecting it to 1024EX requires Rene to sign up / connect a wallet on 1024ex.com in a browser (see PRIZES.md).",
    }
