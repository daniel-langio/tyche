from tyche.live.trade import after_trade, parse_fill

def test_parse_fill():
    assert parse_fill({"success": True, "status": "matched", "makingAmount": "2.5", "takingAmount": "5"}, "buy") == (5.0, 2.5)
    assert parse_fill({"success": True, "status": "matched", "makingAmount": "5", "takingAmount": "3"}, "sell") == (5.0, 3.0)
    assert parse_fill({"success": True, "status": "delayed", "makingAmount": "0", "takingAmount": "0"}, "buy") is None
    assert parse_fill({"success": False}, "buy") is None

def test_day_stop():
    day = {"day": "x", "pnl": 0.0, "stopped": False}
    assert after_trade(day, 0.4, 1.0, True)["stopped"] is False
    assert after_trade(day, -0.1, 1.0, True)["stopped"] is True       # first loss
    assert after_trade(day, -0.1, 1.0, False)["stopped"] is False     # only the limit applies
    assert after_trade({**day, "pnl": -0.9}, -0.1, 1.0, False)["stopped"] is True
