import numpy as np
import pandas as pd

from jeoningu.analysis.oscillators import build_obs, indicator_table, rsi, state, timing_table


def _ohlc(close):
    idx = pd.bdate_range("2026-01-01", periods=len(close))
    c = pd.Series(close, index=idx, dtype=float)
    return pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c})


def test_rsi_extremes():
    up = rsi(pd.Series(np.arange(1, 60, dtype=float)))
    down = rsi(pd.Series(np.arange(60, 1, -1, dtype=float)))
    assert up.iloc[-1] > 95 and down.iloc[-1] < 5


def test_indicator_table_and_state():
    t = indicator_table(_ohlc(100 + np.cumsum(np.random.default_rng(0).normal(0, 1, 120))))
    assert {"rsi", "stoch", "pctb", "disp", "osc"} <= set(t.columns)
    assert t["rsi"].dropna().between(0, 100).all()
    assert state(75, "rsi") == "과매수" and state(25, "rsi") == "과매도" and state(50, "rsi") == "중립"


def test_build_obs_uses_previous_close():
    close = 100 + np.cumsum(np.random.default_rng(1).normal(0, 1, 120))
    ohlc = {"^KS11": _ohlc(close)}
    days = ohlc["^KS11"].index
    videos = pd.DataFrame({"video_id": ["a", "b"],
                           "published_at": [f"{days[60]:%Y-%m-%d}T00:00:00Z", f"{days[80]:%Y-%m-%d}T00:00:00Z"]})
    obs = build_obs(pd.DataFrame({"video_id": ["a", "b"], "stance": [1, -1]}), videos, ohlc)
    tab = indicator_table(ohlc["^KS11"])
    assert obs.loc[0, "t0"] == 60  # 09:00 KST 업로드 → 당일이 사건일
    assert np.isclose(obs.loc[0, "rsi_pre"], tab["rsi"].iat[59])
    assert len(timing_table(obs)) == 5
