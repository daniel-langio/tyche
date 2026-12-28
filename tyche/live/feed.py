"""Public, keyless market data for live paper trading: Polymarket (gamma + CLOB book) and BTC spot.

Read-only GET requests; nothing here can place an order.
"""
import json
import time
from urllib.request import Request, urlopen

GAMMA = "https://gamma-api.polymarket.com/markets"
BOOK = "https://clob.polymarket.com/book"
BTC_SOURCES = (
    ("https://data-api.binance.vision/api/v3/ticker/price?symbol=BTCUSDT", lambda d: float(d["price"])),
    ("https://api.coinbase.com/v2/prices/BTC-USD/spot", lambda d: float(d["data"]["amount"])),
)

def get_json(url: str, timeout: float = 5.0):
    request = Request(url, headers={"User-Agent": "tyche-paper/1.0"})
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read())

def best_quotes(book: dict) -> tuple[float, float] | None:
    """(best bid, best ask) from a CLOB book. The API does not sort levels, so take max/min.

    Once a market is decided one side of its book empties (a collapsing YES has no bids, a certain one
    has no asks). Empty bids mean a bid of 0 and empty asks an ask of 1, so those rows are kept; only a
    book with no levels at all, or a crossed one, gives no quote."""
    bids = [float(level["price"]) for level in book.get("bids", [])]
    asks = [float(level["price"]) for level in book.get("asks", [])]
    if not bids and not asks:
        return None
    bid, ask = (max(bids) if bids else 0.0), (min(asks) if asks else 1.0)
    return (bid, ask) if 0 <= bid <= ask <= 1 else None

def book_levels(book: dict) -> tuple[list, list]:
    """(bids best-first, asks best-first) as lists of (price, size)."""
    bids = sorted(((float(l["price"]), float(l["size"])) for l in book.get("bids", [])), reverse=True)
    asks = sorted((float(l["price"]), float(l["size"])) for l in book.get("asks", []))
    return bids, asks

def up_book(token_id: str) -> dict:
    return get_json(f"{BOOK}?token_id={token_id}")

def market_info(window_start: int) -> dict:
    """Gamma record of the btc-updown-5m market that opens at `window_start` (unix seconds)."""
    markets = get_json(f"{GAMMA}?slug=btc-updown-5m-{window_start}")
    if not markets:
        raise LookupError(f"no market btc-updown-5m-{window_start}")
    market = markets[0]
    outcomes = json.loads(market["outcomes"])
    tokens = json.loads(market["clobTokenIds"])
    return {"slug": market["slug"], "up_token": tokens[outcomes.index("Up")], "down_token": tokens[outcomes.index("Down")]}

def resolved_up(window_start: int) -> bool | None:
    """True/False once Polymarket has resolved the market, None while it has not."""
    markets = get_json(f"{GAMMA}?slug=btc-updown-5m-{window_start}")
    return parse_outcome(markets[0]) if markets else None

def parse_outcome(market: dict) -> bool | None:
    if not market.get("closed"):
        return None
    outcomes = json.loads(market["outcomes"])
    prices = [float(p) for p in json.loads(market["outcomePrices"])]
    up = prices[outcomes.index("Up")]
    return True if up >= 0.99 else False if up <= 0.01 else None

def up_quotes(token_id: str) -> tuple[float, float] | None:
    return best_quotes(get_json(f"{BOOK}?token_id={token_id}"))

def btc_price() -> float:
    last_error = None
    for url, parse in BTC_SOURCES:
        try:
            return parse(get_json(url, timeout=4.0))
        except Exception as exc:  # fall through to the next source
            last_error = exc
    raise RuntimeError(f"no BTC source reachable: {last_error}")

def now_ms() -> int:
    return int(time.time() * 1000)
