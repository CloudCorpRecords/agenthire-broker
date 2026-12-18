"""RiverBit testnet client - STRUCTURE ONLY, built from the task spec.

Status / honesty note: the RiverBit agent test guide page fetched during
this build did not pass the runtime safety check on external content, so
no code, SDK, endpoint, or instruction was copied or installed from it.
This module implements the order-lifecycle SHAPE the Winterhack task
itself specifies (place a resting order, query it, cancel it, open a
position, close a position, on at least 2 markets, plus 3 limit tests,
plus a JSON report) against a base URL supplied by the operator via the
RIVERBIT_BASE_URL environment variable. It ships with no default venue
endpoint, no keys, and it refuses to run until a human has completed the
one-time test-fund claim in a browser (see trading/run_riverbit_test.py).

Rules honoured here: testnet only, orders at or below 100 USDC, no
faucet automation, no private key is ever read from this repo, printed,
or logged by this module.
"""
import os

MAX_ORDER_USD = 100.0
RECOMMENDED_MARKETS = ["XRP", "BNB", "LINK", "AVAX", "SUI", "TRX", "UNI", "ADA", "ARB"]


class HumanStepRequired(RuntimeError):
    pass


class RiverBitClient:
    def __init__(self, base_url: str = "", api_wallet_address: str = ""):
        self.base_url = base_url or os.getenv("RIVERBIT_BASE_URL", "")
        self.api_wallet_address = api_wallet_address

    def _require_ready(self):
        if not self.base_url:
            raise HumanStepRequired(
                "RIVERBIT_BASE_URL is not set. A human must first claim test funds "
                "in a browser and authorize an API wallet (see trading/run_riverbit_test.py), "
                "then set RIVERBIT_BASE_URL and the API wallet address from that session.")
        if not self.api_wallet_address:
            raise HumanStepRequired("API wallet address not set: complete the human authorization step first.")

    # --- Order lifecycle (task-specified shape; wire to the venue REST API
    #     once the human steps above are done and the base URL is configured) ---
    def place_resting_order(self, market: str, side: str, price: float, size_usd: float) -> dict:
        self._require_ready()
        assert size_usd <= MAX_ORDER_USD, "order above 100 USDC test cap"
        raise NotImplementedError("Wire to venue POST order endpoint after human claim + API wallet authorization.")

    def query_order(self, market: str, order_id: str) -> dict:
        self._require_ready()
        raise NotImplementedError("Wire to venue order-status endpoint after human claim + API wallet authorization.")

    def cancel_order(self, market: str, order_id: str) -> dict:
        self._require_ready()
        raise NotImplementedError("Wire to venue cancel endpoint after human claim + API wallet authorization.")

    def open_position(self, market: str, size_usd: float = 20.0) -> dict:
        self._require_ready()
        assert size_usd <= MAX_ORDER_USD
        raise NotImplementedError("Wire to venue market/limit buy endpoint after human steps.")

    def close_position(self, market: str) -> dict:
        self._require_ready()
        raise NotImplementedError("Wire to venue reduce-only sell endpoint after human steps.")

    def limit_tests(self) -> list:
        """The 3+ limit tests the task requires, as structured cases.
        Each expects a clear rejection from the venue."""
        return [
            {"name": "order_below_minimum", "case": "order worth less than 10 USDC", "expected": "rejected"},
            {"name": "excess_decimals", "case": "size/price with too many decimals", "expected": "rejected"},
            {"name": "post_only_cross", "case": "post-only buy priced above best ask", "expected": "rejected"},
            {"name": "reduce_only_no_position", "case": "reduce-only order with no open position", "expected": "rejected"},
            {"name": "double_cancel", "case": "cancel an already-cancelled order", "expected": "rejected"},
        ]

    def run_two_market_test(self, markets=("XRP", "LINK")) -> dict:
        """Full lifecycle on at least 2 markets + limit tests + report.
        Stops at the human step by design until configured."""
        self._require_ready()
        report = {"markets": {}, "limit_tests": self.limit_tests()}
        for m in markets:
            resting = self.place_resting_order(m, "buy", price=0.0, size_usd=20.0)
            status = self.query_order(m, resting.get("order_id", ""))
            cancelled = self.cancel_order(m, resting.get("order_id", ""))
            opened = self.open_position(m, 20.0)
            closed = self.close_position(m)
            report["markets"][m] = {"resting": resting, "query": status,
                                    "cancel": cancelled, "open": opened, "close": closed}
        return report
