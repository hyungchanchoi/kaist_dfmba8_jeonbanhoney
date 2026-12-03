"""종목-발언 단위 분석(analysis/stock_level.py) 테스트. 합성 가격으로 확인합니다."""
import numpy as np
import pandas as pd
import pytest

from jeoningu.analysis.stock_level import (
    _window, abnormal_returns, build_observations, horizon_table, market_of, run_stock_level, stock_mentions,
    stock_patterns,
)


def test_market_of():
    assert market_of("005930.KS") == "^KS11"
    assert market_of("028300.KQ") == "^KQ11"


def test_window_sums_and_bounds():
    x = np.array([np.nan, 0.01, 0.02, 0.03, np.nan])
    assert _window(x, 2, -1, 1) == pytest.approx(0.06)
    assert np.isnan(_window(x, 2, 0, 2))    # 결측 포함
    assert np.isnan(_window(x, 1, -1, 0))   # 범위 밖(첫 날은 수익률 없음)


def test_abnormal_returns_removes_market_beta():
    rng = np.random.default_rng(0)
    rm = rng.normal(0, 0.01, 300)
    ri = 0.0005 + 1.5 * rm + rng.normal(0, 0.001, 300)
    ar = abnormal_returns(ri, rm, 250)
    assert np.abs(ar[130:230]).mean() < 0.002
    assert abnormal_returns(ri, rm, 40) is None   # 추정 표본 부족


def test_stock_patterns_and_mentions():
    uni = pd.DataFrame({"code": ["000660.KS", "005930.KS"], "name": ["SK하이닉스", "삼성전자"],
                        "aliases": ["하닉;하이닉스", "삼전"]})
    pats = stock_patterns(uni)
    assert pats["000660.KS"][1].search("하이니스 실적")      # 자막 오인식 별칭
    scored = pd.DataFrame({"video_id": ["a", "a", "b"], "sentence": ["하닉 좋다", "삼전 나쁘다", "하이닉스 보합"],
                           "finbert": [0.5, -0.5, 0.0]})
    m = stock_mentions(scored, pats).set_index(["code", "video_id"])
    assert m.loc[("000660.KS", "a"), "finbert_stock"] == 0.5
    assert m.loc[("005930.KS", "a"), "n_sent"] == 1
    assert ("000660.KS", "b") in m.index


def _synthetic(effect):
    """상승 전망 뒤 5일 동안 종목 초과수익이 effect·전망 만큼 나도록 심은 합성 표본."""
    rng = np.random.default_rng(4)
    days = pd.bdate_range("2025-10-01", "2026-12-31")
    n = len(days)
    rm = rng.normal(0, 0.01, n)
    ev_days = days[200:440:3]
    st = rng.choice([-1, 1], size=len(ev_days))
    ri = 1.2 * rm + rng.normal(0, 0.005, n)
    for d, s in zip(ev_days, st):
        i = days.get_loc(d)
        ri[i + 1:i + 6] += effect * s / 5
    prices = pd.DataFrame({"^KS11": 3000 * np.exp(np.cumsum(rm)), "000660.KS": 1e5 * np.exp(np.cumsum(ri))},
                          index=days)
    vids = [f"v{i}" for i in range(len(ev_days))]
    videos = pd.DataFrame({"video_id": vids, "title": vids, "guest": 0,
                           "published_at": [f"{d.date()}T01:00:00Z" for d in ev_days]})
    stance = pd.DataFrame({"code": "000660.KS", "name": "SK하이닉스", "video_id": vids, "stance": st})
    return prices, videos, stance


def test_build_observations_and_horizon_table_detect_inverse_effect():
    prices, videos, stance = _synthetic(effect=-0.05)
    obs = build_observations(stance, videos, prices)
    assert len(obs) == len(stance)
    assert {"car_pre20", "car_day0", "car_h3", "car_h20"} <= set(obs.columns)
    t = horizon_table(obs, "stance", "car", n_perm=300).set_index("horizon")
    assert t.loc["h5", "b"] < 0 and t.loc["h5", "p_perm"] < 0.01
    assert t.loc["h5", "mean_up_pct"] < t.loc["h5", "mean_down_pct"]
    assert abs(t.loc["day0", "b"]) < 0.005     # 당일에는 심은 효과 없음


def test_run_stock_level_end_to_end(tmp_path):
    prices, videos, stance = _synthetic(effect=0.0)
    case = [(stance.video_id.iloc[3], "000660.KS")]
    R = run_stock_level(stance, videos, prices, tmp_path, cases=case, make_figures=False)
    assert R["n_with_stance"] == len(stance)
    assert len(R["cases"]) == 1 and "raw_pre60_pct" in R["cases"][0]
    assert (tmp_path / "horizon_stance_car.csv").exists()
    assert "stance_on_runup" in R["runup"]
