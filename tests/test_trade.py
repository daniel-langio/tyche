from tyche.live.trade import after_trade, entry_price, final_pnl, parse_fill, take_profit_hit

def test_parse_fill():
    assert parse_fill({"success": True, "status": "matched", "makingAmount": "2.5", "takingAmount": "5"}, "buy") == (5.0, 2.5)
    assert parse_fill({"success": True, "status": "matched", "makingAmount": "5", "takingAmount": "3"}, "sell") == (5.0, 3.0)
    assert parse_fill({"success": True, "status": "delayed", "makingAmount": "0", "takingAmount": "0"}, "buy") is None
    assert parse_fill({"success": False}, "buy") is None

def test_day_stop():
    day = {"pnl": 0.0, "stopped": False}
    assert after_trade(day, 0.4, 1.0, True)["stopped"] is False
    assert after_trade(day, -0.1, 1.0, True)["stopped"] is True       # first loss
    assert after_trade(day, -0.1, 1.0, False)["stopped"] is False     # only the limit applies
    assert after_trade({**day, "pnl": -0.9}, -0.1, 1.0, False)["stopped"] is True

def test_final_pnl():
    assert final_pnl(5, 2.0, (0, 0), True) == 3.0              # held to a win
    assert final_pnl(5, 2.0, (0, 0), False) == -2.0            # held to a loss
    assert final_pnl(5, 2.0, (5, 2.5), False) == 0.5           # all sold by hand, market then lost
    assert final_pnl(5, 2.0, (2, 1.0), True) == 3 + 1.0 - 2.0  # half sold, rest won

def test_take_profit():
    assert take_profit_hit(0.31, 4.0, 1.0, 0.2)        # entry 0.25, +20% = 0.30
    assert not take_profit_hit(0.29, 4.0, 1.0, 0.2)
    assert not take_profit_hit(0.99, 4.0, 1.0, 0.0)    # off
    assert not take_profit_hit(0.99, 0.0, 0.0, 0.2)    # nothing held

def test_entry_price():
    assert entry_price({"avg_price": 0.22, "entry_cost_usdc": 1.0, "total_size": 4.5}) == 0.22
    assert abs(entry_price({"avg_price": 0, "entry_cost_usdc": 1.0, "total_size": 4.5}) - 1 / 4.5) < 1e-9
    assert entry_price({"avg_price": 0, "entry_cost_usdc": 0, "total_size": 0}) == 0.0
