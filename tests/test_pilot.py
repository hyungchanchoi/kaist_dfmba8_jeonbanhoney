"""영상 단위 파일럿 분석(analysis/pilot.py) 테스트. 네트워크·FinBERT 없이 합성 데이터로 확인합니다."""
import numpy as np
import pandas as pd
import pytest

from jeoningu.analysis.pilot import (
    cluster_ols, event_day_index, pesaran_timmermann, placebo_pvalues, run_pilot, window_return,
)

# 2026-07-01(수) ~ 07-10(금) 거래일, 07-06(월)은 휴장일로 가정
DAYS = pd.DatetimeIndex(["2026-07-01", "2026-07-02", "2026-07-03", "2026-07-07", "2026-07-08",
                         "2026-07-09", "2026-07-10"])


@pytest.mark.parametrize("utc, expected", [
    ("2026-07-01T05:00:00Z", 0),   # KST 14:00, 장중 → 당일
    ("2026-07-01T07:00:00Z", 1),   # KST 16:00, 장 마감 후 → 다음 거래일
    ("2026-07-03T20:00:00Z", 3),   # KST 토요일 05:00 → 다음 거래일(휴장일 07-06 건너뜀)
    ("2026-07-05T23:00:00Z", 3),   # KST 07-06(휴장) 08:00 → 07-07
    ("2026-07-10T07:00:00Z", 7),   # 마지막 거래일 장 마감 후 → 표본 밖
])
def test_event_day_index(utc, expected):
    assert event_day_index(pd.Timestamp(utc), DAYS) == expected


def test_window_return():
    lp = np.log(np.array([100, 110, 121, 133.1]))
    assert window_return(lp, 1, 0, 0) == pytest.approx(np.log(1.1))       # 당일
    assert window_return(lp, 1, 1, 2) == pytest.approx(np.log(1.21))      # 다음 2일
    assert np.isnan(window_return(lp, 0, -1, -1))                         # 범위 밖
    assert np.isnan(window_return(lp, 3, 1, 1))


def test_pesaran_timmermann_perfect_and_constant():
    act = np.array([1, 0, 1, 0, 1, 0, 1, 0, 1, 1])
    perfect = pesaran_timmermann(act, act)
    assert perfect["hit_rate"] == 1.0 and perfect["pt_stat"] > 2
    # 항상 '상승'만 말하면 적중률이 높아도 정보가 없다 → 통계량 정의 불가(NaN)
    const = pesaran_timmermann(np.ones(10, int), act)
    assert const["hit_rate"] == 0.6 and np.isnan(const["pt_stat"])


def test_placebo_detects_planted_effect_and_not_noise():
    rng = np.random.default_rng(1)
    x = rng.normal(size=80)
    y_eff = -0.5 * x + rng.normal(scale=0.5, size=80)
    y_null = rng.normal(size=80)
    eff = placebo_pvalues(y_eff, x, n_perm=500)
    null = placebo_pvalues(y_null, x, n_perm=500)
    assert eff["b"] < 0 and eff["p_perm"] < 0.01 and eff["p_circular"] < 0.05
    assert null["p_perm"] > 0.05


def test_cluster_ols_matches_ols_coefficients():
    rng = np.random.default_rng(2)
    X = rng.normal(size=(60, 2))
    y = 1 + X @ np.array([0.5, -0.2]) + rng.normal(scale=0.1, size=60)
    res = cluster_ols(y, X, groups=np.repeat(np.arange(20), 3))
    assert res["coef"] == pytest.approx([1, 0.5, -0.2], abs=0.05)
    assert res["n_clusters"] == 20


def test_run_pilot_end_to_end(tmp_path):
    """합성 시장: 전망이 다음 5일 수익률과 반대로 움직이게 심어 두고, 음의 관계를 찾는지 봅니다."""
    rng = np.random.default_rng(3)
    days = pd.bdate_range("2025-10-01", "2026-12-31")
    n = len(days)
    stance_days = days[180:420:4]
    stance_vals = rng.choice([-2, -1, 0, 1, 2], size=len(stance_days))
    r = rng.normal(0, 0.01, n)
    for d, s in zip(stance_days, stance_vals):
        i = days.get_loc(d)
        r[i + 1:i + 6] += -0.004 * s       # 심어 둔 역지표 효과
    mkt = 5000 * np.exp(np.cumsum(r))
    prices = pd.DataFrame({"^KS11": mkt,
                           "005930.KS": 100 * np.exp(np.cumsum(r + rng.normal(0, 0.01, n))),
                           "000660.KS": 200 * np.exp(np.cumsum(r + rng.normal(0, 0.01, n)))}, index=days)
    vids = [f"v{i}" for i in range(len(stance_days))]
    videos = pd.DataFrame({"video_id": vids, "title": vids,
                           "published_at": [f"{d.date()}T01:00:00Z" for d in stance_days],
                           "transcript_status": "success"})
    words = {-2: "폭락", -1: "하락", 0: "보합", 1: "상승", 2: "급등"}
    sentences = pd.DataFrame([(v, j, f"코스피 {words[s]} 삼성전자 {words[s]}")
                              for v, s in zip(vids, stance_vals) for j in range(3)],
                             columns=["video_id", "sent_idx", "sentence"])
    finbert = sentences[["video_id", "sent_idx"]].copy()
    sv = dict(zip(vids, stance_vals))
    finbert["positive"] = [max(sv[v], 0) / 2 for v in finbert.video_id]
    finbert["negative"] = [max(-sv[v], 0) / 2 for v in finbert.video_id]
    finbert["neutral"] = 1 - finbert.positive - finbert.negative
    stance = pd.DataFrame({"video_id": vids, "stance": stance_vals, "guest": 0})

    R = run_pilot(videos, sentences, stance, prices, tmp_path, finbert, make_figures=False)
    assert R["n_main"] == len(vids)
    assert R["leadlag_corr"]["fwd5"]["stance"] < -0.3
    assert R["predictive"]["fwd5~stance"]["b"] < 0
    assert R["predictive"]["fwd5~stance"]["p_perm"] < 0.05
    assert (tmp_path / "video_scores.csv").exists() and (tmp_path / "results.json").exists()
    assert R["event_study"]["n_events"] > 0
