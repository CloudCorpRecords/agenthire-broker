import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.logic import route_job
from shared.trading import strategy_signal, risk_check, parse_symbol, trading_brief, sma
from shared.riverbit_client import RiverBitClient, HumanStepRequired

def test_route_trading():
    assert route_job("trading analysis for BTC price") == "trading"
    assert route_job("market price momentum for ETH") == "trading"
    assert route_job("paper trade SOL") == "trading"
    # old routes unchanged
    assert route_job("SF meetup events") == "events"
    assert route_job("review https://github.com/fetchai/uAgents") == "review"
    assert route_job("Fetch.ai company") == "research"
    print("PASS trading routing + old routes intact")

def test_strategy_uptrend_cross():
    # series engineered so fast SMA crosses above slow SMA at the end
    closes = [100.0] * 25 + [100.0, 102.0, 105.0, 109.0, 114.0]
    sig = strategy_signal(closes)
    assert sig["signal"] in ("BUY", "HOLD_LONG_BIAS"), sig
    assert sig["fast_sma"] > sig["slow_sma"], sig
    print("PASS strategy uptrend", sig["signal"], sig["fast_sma"], sig["slow_sma"])

def test_strategy_downtrend_no_buy():
    closes = [120.0 - i * 0.8 for i in range(40)]
    sig = strategy_signal(closes)
    assert sig["signal"] in ("SELL", "HOLD"), sig
    print("PASS strategy downtrend", sig["signal"])

def test_strategy_short_series():
    sig = strategy_signal([1.0, 2.0, 3.0])
    assert sig["signal"] == "HOLD"
    print("PASS strategy short series HOLD")

def test_sma():
    assert sma([1, 2, 3, 4], 2) == 3.5
    assert sma([1, 2], 5) is None
    print("PASS sma")

def test_risk():
    assert risk_check("BUY", 20.0)["approved"] is True
    assert risk_check("BUY", 500.0)["approved"] is False   # over cap
    assert risk_check("BUY", 5.0)["approved"] is False     # below minimum
    assert risk_check("HOLD", 20.0)["approved"] is False   # not actionable
    assert risk_check("SELL", 20.0, paper_drawdown_pct=9.0)["approved"] is False
    print("PASS risk checks")

def test_parse_symbol():
    assert parse_symbol("trade ETH now") == "ETH"
    assert parse_symbol("what about solana SOL") == "SOL"
    assert parse_symbol("no symbol here") == "BTC"
    print("PASS symbol parse")

def test_trading_brief_shape():
    r = trading_brief("trading BTC price")
    for k in ("symbol", "last_price", "signal", "risk", "paper_action", "data_label"):
        assert k in r, r
    assert r["symbol"] == "BTC"
    assert "PAPER" in r["paper_action"] or "NO PAPER TRADE" in r["paper_action"]
    print("PASS trading brief shape | label:", r["data_label"][:60], "| price:", r["last_price"])

def test_riverbit_human_gate():
    c = RiverBitClient(base_url="", api_wallet_address="")
    try:
        c.place_resting_order("XRP", "buy", 1.0, 20.0)
        raise AssertionError("should have raised HumanStepRequired")
    except HumanStepRequired:
        pass
    tests = c.limit_tests()
    assert len(tests) >= 3
    print("PASS riverbit human gate +", len(tests), "limit tests defined")

if __name__ == "__main__":
    test_route_trading(); test_strategy_uptrend_cross(); test_strategy_downtrend_no_buy()
    test_strategy_short_series(); test_sma(); test_risk(); test_parse_symbol()
    test_trading_brief_shape(); test_riverbit_human_gate()
    print("\nALL TRADING TESTS PASSED")
