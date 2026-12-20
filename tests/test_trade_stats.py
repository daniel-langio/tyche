from tyche.tools.trade_stats import simulate

def trade(window, price, pnl, elapsed=10.0, side="yes"):
    return {"date": "d", "side": side, "window": window, "elapsed": elapsed, "price": price, "pnl": pnl}

def test_balance_streaks_and_drawdown():
    trades = [trade(0, 0.5, 0.5), trade(300, 0.5, -0.5), trade(600, 0.4, -0.4), trade(900, 0.6, 0.4)]
    s = simulate(trades, start=5.0, shares=1.0)
    assert s["trades"] == 4 and s["wins"] == 2 and s["longest_losing_streak"] == 2 and s["longest_winning_streak"] == 1
    assert abs(s["final"] - 5.0) < 1e-9 and abs(s["max_balance"] - 5.5) < 1e-9 and abs(s["min_balance"] - 4.6) < 1e-9
    assert abs(s["max_drawdown"] - 0.9) < 1e-9
    assert abs(s["min_cash"] - 4.0) < 1e-9  # 4.6 in cash after trade 3, then 0.6 goes into trade 4

def test_shares_scale_the_result():
    trades = [trade(0, 0.5, 0.5), trade(300, 0.4, -0.4)]
    one, five = simulate(trades, 10, 1), simulate(trades, 10, 5)
    assert abs(five["pnl"] - 5 * one["pnl"]) < 1e-9

def test_trades_are_skipped_when_cash_is_short():
    trades = [trade(0, 0.9, 0.1), trade(100, 0.9, 0.1)]  # overlapping: the second cannot be paid for
    s = simulate(trades, start=1.0, shares=1.0)
    assert s["trades"] == 1 and s["skipped_for_cash"] == 1

def test_settlement_frees_cash_for_the_next_market():
    trades = [trade(0, 0.9, 0.1), trade(300, 0.9, 0.1)]
    assert simulate(trades, start=1.0)["trades"] == 2
