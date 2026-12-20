from tyche.backtests.engine import backtest
from tyche.backtests.mixed import ARMS, bucket, fit, run_mixed, _signal
from tyche.data.observations import Observation

def rows():
    out = []
    for i in range(1, 60):
        mid = 0.5 + 0.1 * ((i // 4) % 3 - 1) + 0.01 * (i % 2)
        out.append(Observation(i * 5000, 100 + (i % 7), mid, mid - 0.02, mid + 0.02))
    return out

def test_empty_policy_is_flat():
    assert run_mixed(rows(), {}) == 0

def test_always_one_arm_matches_engine():
    r = rows()
    policy = {(p, l): ("momentum", "yes") for p in ("early", "mid", "late") for l in ("low", "even", "high")}
    assert abs(run_mixed(r, policy) - backtest(r, _signal("momentum"))) < 1e-9

def test_fit_only_picks_profitable_arms():
    policy, stats = fit([rows()] * 3, min_trades=1)
    for b, arm in policy.items():
        assert arm in ARMS and stats[b][arm][1] > 0

def test_bucket_uses_past_only():
    r = rows()
    assert bucket(r, 1)[0] == "early"
