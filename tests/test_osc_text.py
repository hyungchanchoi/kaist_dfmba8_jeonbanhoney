import numpy as np
import pandas as pd

from jeoningu.analysis.osc_text import rule_hit_rates, text_measures, upload_timing, zone_returns


def _ohlc(close):
    idx = pd.bdate_range("2026-01-01", periods=len(close))
    c = pd.Series(close, index=idx, dtype=float)
    return pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c})


def test_upload_timing_shapes_and_shares():
    close = 100 + np.cumsum(np.random.default_rng(2).normal(0, 1, 200))
    ohlc = _ohlc(close)
    days = ohlc.index
    vids = pd.DataFrame({"video_id": list("abcdefgh"),
                         "published_at": [f"{days[i]:%Y-%m-%d}T00:00:00Z" for i in range(60, 180, 15)]})
    ut = upload_timing(vids, ohlc, n_shift_min=5)
    s = ut["states"]
    assert len(s) == 4 and (s["n_videos"] == 8).all()
    share = s[["video_과매도", "video_중립", "video_과매수"]].sum(axis=1)
    assert np.allclose(share, 100, atol=0.2)
    assert ut["levels"]["p_circular"].between(0, 1).all()


def test_text_measures_shares():
    scores = pd.DataFrame({"video_id": ["a"], "guest": [0], "stance": [1], "finbert_mkt": [0.1],
                           "finbert_all": [0.0], "dict_mkt": [0.2], "dict_all": [0.3]})
    op = pd.DataFrame({"video_id": ["a"], "share_pct": [20.0], "예측": [5], "권유경고": [10], "n_sentences": [100]})
    d = text_measures(scores, op)
    assert d.loc[0, "predict_share"] == 5 and d.loc[0, "warn_share"] == 10 and d.loc[0, "opinion_share"] == 20


def test_zone_returns_and_rules():
    obs = pd.DataFrame({"stance": [1, -1, 1, -1, 0, 1], "state_rsi": ["과매수"] * 3 + ["과매도"] * 3,
                        "ret_h5": [-0.02, 0.01, -0.01, 0.03, 0.01, 0.02],
                        "osc_pre": [1.5, 1.2, 1.1, -1.3, -1.1, -1.4],
                        **{f"state_{k}": ["과매수"] * 3 + ["과매도"] * 3 for k in ["stoch", "pctb", "disp"]}})
    z = zone_returns(obs, "rsi", "h5").set_index("state")
    assert z.loc["과매수", "n_상승"] == 2 and np.isclose(z.loc["과매수", "ret_상승"], -1.5)
    r = rule_hit_rates(obs, "h5").set_index("rule")
    # RSI 역발상: 과매수 3건 중 하락 2건, 과매도 3건 모두 상승 → 5/6
    assert np.isclose(r.loc["RSI(14) 역발상", "hit_rate"], 83.3)
    assert np.isclose(r.loc["전망 역행(전반꿀)", "hit_rate"], 80.0)  # 중립 1건 제외 5건 중 4건
