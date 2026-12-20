"""Raw Drive market files -> observations.csv (timestamp_ms,btc_price,market_probability,bid,ask).

Quotes come from polymarket_orderbook.csv rows with both best_bid and best_ask,
emitted only when the quote changes. BTC is the latest bitcoin.csv price at or
before the quote (as-of join; quotes before the first BTC tick are dropped).
Nothing is interpolated or fabricated.
"""
import csv
from bisect import bisect_right
from datetime import datetime, timezone
from io import StringIO

def _ms(stamp: str) -> int:
    fmt = "%Y-%m-%d %H:%M:%S.%f" if "." in stamp else "%Y-%m-%d %H:%M:%S"
    return int(datetime.strptime(stamp, fmt).replace(tzinfo=timezone.utc).timestamp() * 1000)

def normalize(bitcoin_csv: str, orderbook_csv: str) -> str:
    btc = sorted((_ms(r["timestamp"]), float(r["btc_price"])) for r in csv.DictReader(StringIO(bitcoin_csv)))
    times = [t for t, _ in btc]
    out, last_quote, last_ts = ["timestamp_ms,btc_price,market_probability,bid,ask"], None, -1
    for r in csv.DictReader(StringIO(orderbook_csv)):
        if not r["best_bid"] or not r["best_ask"]:
            continue
        bid, ask, ts = float(r["best_bid"]), float(r["best_ask"]), _ms(r["timestamp"])
        i = bisect_right(times, ts) - 1
        if i < 0 or ts <= last_ts or not 0 <= bid <= ask <= 1 or (bid, ask) == last_quote:
            continue
        out.append(f"{ts},{btc[i][1]},{(bid + ask) / 2:.6f},{bid},{ask}")
        last_quote, last_ts = (bid, ask), ts
    return "\n".join(out) + "\n"
