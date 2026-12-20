from tyche.tools.ci_logs import clean, parse_examples, parse_summaries, parse_trades, unmask_braces

RAW = (
    "2026-12-20T17:56:04.6388620Z ﻿TRADEHDR,date,market,side,pnl_settled,win,edge\r\n"
    "2026-12-20T17:56:05.1000000Z TRADE,2026-11-04,btc-updown-5m-1,yes,0.3000,1,0.0950\n"
    "2026-12-20T17:56:05.2000000Z TRADE,2026-11-04,btc-updown-5m-2,no,-0.4600,0,0.1200\n"
    "2026-12-20T17:57:00.0000000Z \x1b[36;1mfair_value: 262 markets; mtm 2.86; settled 24.58; wins 91/204 (settled 112/204) of 262\x1b[0m\n"
    "2026-12-20T17:57:01.0000000Z inverse_momentum: 50 markets; mtm -36.421; settled -30.347; wins 2/50 (settled 12/50)\n"
    "2026-12-20T17:57:02.0000000Z EXAMPLE_JSON::***\"kind\":\"win\",\"entry\":***\"sec\":240.0,\"ask\":0.7***,\"series\":[***\"s\":0***,***\"s\":1***]***\n"
)

def test_clean_strips_timestamp_bom_cr_and_ansi():
    lines = clean(RAW)
    assert lines[0].startswith("TRADEHDR,") and "\r" not in lines[0] and "\x1b" not in lines[3]

def test_parse_summaries():
    s = parse_summaries(clean(RAW))
    assert [x["name"] for x in s] == ["fair_value", "inverse_momentum"]
    assert s[0]["markets"] == 262 and s[0]["settled"] == 24.58 and s[0]["wins"] == 112 and s[0]["played"] == 204 and s[0]["tested"] == 262
    assert s[1]["mtm"] == -36.421 and s[1]["wins"] == 12 and s[1]["tested"] == 50  # no "of N" suffix: falls back to markets

def test_parse_trades_makes_numbers_floats():
    rows = parse_trades(clean(RAW))
    assert len(rows) == 2 and rows[0]["side"] == "yes" and rows[1]["pnl_settled"] == -0.46 and rows[0]["edge"] == 0.095

def test_masked_json_braces_are_restored():
    assert unmask_braces('***"a":***"b":1***,"c":[***"d":2***]***') == '{"a":{"b":1},"c":[{"d":2}]}'
    example = parse_examples(clean(RAW))[0]
    assert example["entry"]["sec"] == 240.0 and example["series"][1]["s"] == 1
