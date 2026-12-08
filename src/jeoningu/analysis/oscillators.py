"""과매수·과매도 지표 기준 분석: 영상 전망 점수를 수익률 대신 '그 시점 주가가 얼마나 과열/침체였나'와 비교합니다.

질문
  Q1 (발언 시점) 이 사람은 과매수 구간에서 낙관하고 과매도 구간에서 비관하는가(추세 추종)?
                 아니면 반대인가(역발상)?
  Q2 (예측력)    과매수·과매도 지표 자체가 이후 수익률을 예측하는가(평균회귀)?
                 그 지표를 통제해도 전망 점수에 남는 예측력이 있는가?
  Q3 (지표 변화) 상승 전망 뒤 과열 지표가 식는가(과열 해소), 하락 전망 뒤 침체 지표가 풀리는가?

지표 (일별 고가·저가·종가, 그날 종가 기준)
  RSI(14, Wilder)        70 이상 과매수, 30 이하 과매도
  스토캐스틱 %K(14, 3)   80 이상 과매수, 20 이하 과매도
  볼린저 %B(20, 2σ)      1 이상 과매수(상단 돌파), 0 이하 과매도(하단 이탈)
  이격도(종가/20일 평균) 105 이상 과매수, 95 이하 과매도
  과열지수               네 지표를 각각 표준화(z)해 평균. +면 과열, −면 침체

시점
  '발언 시점 지표'는 사건일(day 0) 바로 전 거래일 종가 기준입니다. 영상을 올릴 때 화자가 볼 수 있었던
  마지막 종가이므로, 지표가 발언에 영향을 줬는지는 볼 수 있어도 발언이 지표를 만들지는 않습니다.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

from .pilot import MARKET_TICKER, cluster_ols, event_day_index, placebo_pvalues
from .stats import ols

INDICATORS = ["rsi", "stoch", "pctb", "disp"]
LABELS = {"rsi": "RSI(14)", "stoch": "스토캐스틱 %K", "pctb": "볼린저 %B", "disp": "이격도(20일)", "osc": "과열지수"}
THRESH = {"rsi": (30, 70), "stoch": (20, 80), "pctb": (0.0, 1.0), "disp": (95, 105)}
HORIZONS = {"h1": (1, 1), "h5": (1, 5), "h10": (1, 10), "h20": (1, 20)}


# ------------------------------------------------------------------ 지표 계산


def rsi(close: pd.Series, n: int = 14) -> pd.Series:
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 - 100 / (1 + up / dn)


def stochastic(high: pd.Series, low: pd.Series, close: pd.Series, n: int = 14, smooth: int = 3) -> pd.Series:
    hh, ll = high.rolling(n).max(), low.rolling(n).min()
    return (100 * (close - ll) / (hh - ll)).rolling(smooth).mean()


def percent_b(close: pd.Series, n: int = 20, k: float = 2.0) -> pd.Series:
    ma, sd = close.rolling(n).mean(), close.rolling(n).std()
    return (close - (ma - k * sd)) / (2 * k * sd)


def disparity(close: pd.Series, n: int = 20) -> pd.Series:
    return 100 * close / close.rolling(n).mean()


def indicator_table(ohlc: pd.DataFrame) -> pd.DataFrame:
    """일별 OHLC(High, Low, Close) → rsi, stoch, pctb, disp, osc(표준화 평균) 표."""
    h, lo, c = ohlc["High"], ohlc["Low"], ohlc["Close"]
    t = pd.DataFrame({"rsi": rsi(c), "stoch": stochastic(h, lo, c), "pctb": percent_b(c), "disp": disparity(c)})
    z = (t - t.mean()) / t.std()
    t["osc"] = z.mean(axis=1, skipna=False)
    t["close"] = c
    return t


def state(value: float, key: str) -> str:
    lo, hi = THRESH[key]
    if pd.isna(value):
        return ""
    return "과매수" if value >= hi else "과매도" if value <= lo else "중립"


# ------------------------------------------------------------------ 관측치 만들기


def build_obs(items: pd.DataFrame, videos: pd.DataFrame, ohlc: dict[str, pd.DataFrame],
              ticker_col: str | None = None) -> pd.DataFrame:
    """영상(또는 종목-영상)마다 사건일, 발언 시점 지표(t0−1), 이후 수익률과 지표 변화를 붙입니다.

    items: video_id, stance (+ code: 종목 티커. 없으면 코스피)
    ohlc: {티커: 일별 OHLC}. 코스피(^KS11)는 반드시 포함
    """
    days = pd.DatetimeIndex(ohlc[MARKET_TICKER].index)
    tables = {k: indicator_table(v.reindex(days).ffill()) for k, v in ohlc.items()}
    pub = videos.set_index("video_id")["published_at"]
    rows = []
    for r in items.to_dict("records"):
        tic = r.get(ticker_col) if ticker_col else MARKET_TICKER
        if tic not in tables or r["video_id"] not in pub.index:
            continue
        t0 = event_day_index(pd.Timestamp(pub[r["video_id"]]), days)
        if t0 < 1 or t0 >= len(days):
            continue
        tab = tables[tic]
        logc = np.log(tab["close"].to_numpy())
        o = dict(r, ticker=tic, event_date=days[t0].date(), t0=t0)
        for k in INDICATORS + ["osc"]:
            o[f"{k}_pre"] = tab[k].iat[t0 - 1]
            o[f"{k}_day0"] = tab[k].iat[t0]
            o[f"{k}_h5"] = tab[k].iat[t0 + 5] if t0 + 5 < len(days) else np.nan
        for k in INDICATORS:
            o[f"state_{k}"] = state(o[f"{k}_pre"], k)
        o["ret_day0"] = logc[t0] - logc[t0 - 1]
        for k, (a, b) in HORIZONS.items():
            o[f"ret_{k}"] = logc[t0 + b] - logc[t0 + a - 1] if t0 + b < len(days) else np.nan
        rows.append(o)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ 분석


def _perm_corr(x, y, n_perm: int = 5000, seed: int = 0) -> tuple[float, float]:
    d = pd.DataFrame({"x": x, "y": y}).dropna()
    r0 = sps.spearmanr(d.x, d.y).statistic
    rng = np.random.default_rng(seed)
    perm = np.array([sps.spearmanr(rng.permutation(d.x.to_numpy()), d.y).statistic for _ in range(n_perm)])
    return float(r0), float((np.abs(perm) >= abs(r0)).mean())


def timing_table(obs: pd.DataFrame) -> pd.DataFrame:
    """Q1. 전망 점수와 발언 시점 지표의 상관, 전망 그룹별 지표 평균."""
    grp = np.sign(obs["stance"]).map({-1: "하락", 0: "중립", 1: "상승"})
    rows = []
    for k in INDICATORS + ["osc"]:
        r, p = _perm_corr(obs["stance"], obs[f"{k}_pre"])
        m = obs.groupby(grp)[f"{k}_pre"].mean()
        rows.append({"indicator": k, "label": LABELS[k], "spearman": round(r, 3), "p_perm": round(p, 3),
                     "mean_bull": round(m.get("상승", np.nan), 2), "mean_neutral": round(m.get("중립", np.nan), 2),
                     "mean_bear": round(m.get("하락", np.nan), 2), "n": int(obs[f"{k}_pre"].notna().sum())})
    return pd.DataFrame(rows)


def state_crosstab(obs: pd.DataFrame, key: str = "rsi") -> pd.DataFrame:
    """Q1. 전망(상승·중립·하락) × 발언 시점 상태(과매도·중립·과매수) 교차표."""
    grp = np.sign(obs["stance"]).map({-1: "하락 전망", 0: "중립 전망", 1: "상승 전망"})
    ct = pd.crosstab(grp, obs[f"state_{key}"]).reindex(index=["상승 전망", "중립 전망", "하락 전망"],
                                                      columns=["과매도", "중립", "과매수"]).fillna(0).astype(int)
    return ct


def predictive_table(obs: pd.DataFrame, cluster: bool = False, hac_lags: int = 5) -> pd.DataFrame:
    """Q2. ret_h = a + c·과열지수(지표만) / a + b·전망 + c·과열지수(함께). 시장은 HAC, 종목은 주 군집."""
    rows = []
    d0 = obs.sort_values("event_date")
    for h in HORIZONS:
        d = d0.dropna(subset=[f"ret_{h}", "stance", "osc_pre"])
        if len(d) < 15:
            continue
        y = d[f"ret_{h}"].to_numpy()
        week = pd.to_datetime(d["event_date"]).dt.to_period("W").astype(str)
        if cluster:
            only = cluster_ols(y, d[["osc_pre"]], week)
            both = cluster_ols(y, d[["stance", "osc_pre"]], week)
            st = cluster_ols(y, d[["stance"]], week)
            c_only, p_only = only["coef"][1], only["p"][1]
            b_alone, p_alone = st["coef"][1], st["p"][1]
            b, pb, c, pc = both["coef"][1], both["p"][1], both["coef"][2], both["p"][2]
            pperm = np.nan
        else:
            only = ols(y, d["osc_pre"].to_numpy(), hac_lags=hac_lags)
            st = ols(y, d["stance"].to_numpy(), hac_lags=hac_lags)
            both = ols(y, d[["stance", "osc_pre"]].to_numpy(), hac_lags=hac_lags)
            c_only, p_only = only.coef[1], only.p[1]
            b_alone, p_alone = st.coef[1], st.p[1]
            b, pb, c, pc = both.coef[1], both.p[1], both.coef[2], both.p[2]
            pperm = placebo_pvalues(y, d["stance"].to_numpy(), d["osc_pre"].to_numpy(), n_perm=2000)["p_perm"]
        rows.append({"horizon": h, "n": len(d),
                     "osc_only_c": round(c_only * 100, 2), "osc_only_p": round(p_only, 3),
                     "stance_only_b": round(b_alone * 100, 2), "stance_only_p": round(p_alone, 3),
                     "both_stance_b": round(b * 100, 2), "both_stance_p": round(pb, 3),
                     "both_stance_p_perm": round(pperm, 3) if not np.isnan(pperm) else np.nan,
                     "both_osc_c": round(c * 100, 2), "both_osc_p": round(pc, 3)})
    return pd.DataFrame(rows)


def cooling_table(obs: pd.DataFrame) -> pd.DataFrame:
    """Q3. 전망 그룹별 과열지수 변화: 발언 시점(t0−1) → 5거래일 뒤(t0+5)."""
    d = obs.dropna(subset=["osc_pre", "osc_h5"]).copy()
    d["d_osc"] = d["osc_h5"] - d["osc_pre"]
    d["d_rsi"] = d["rsi_h5"] - d["rsi_pre"]
    grp = np.sign(d["stance"]).map({-1: "하락", 0: "중립", 1: "상승"})
    out = d.groupby(grp).agg(n=("d_osc", "size"), osc_pre=("osc_pre", "mean"), osc_h5=("osc_h5", "mean"),
                             d_osc=("d_osc", "mean"), rsi_pre=("rsi_pre", "mean"), rsi_h5=("rsi_h5", "mean"),
                             d_rsi=("d_rsi", "mean")).round(2)
    return out.reindex(["상승", "중립", "하락"]).reset_index(names="group")


def run_oscillator(market_stance: pd.DataFrame, stock_stance: pd.DataFrame, videos: pd.DataFrame,
                   ohlc: dict[str, pd.DataFrame], out_dir: str | Path, make_figures: bool = True) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ms = market_stance[(market_stance["guest"].fillna(0) == 0) & market_stance["stance"].notna()]
    mk = build_obs(ms[["video_id", "stance"]], videos, ohlc)
    ss = stock_stance[stock_stance["stance"].notna()]
    st = build_obs(ss[["video_id", "code", "name", "stance"]], videos, ohlc, ticker_col="code")
    res = {}
    for name, obs, cl in [("market", mk, False), ("stock", st, True)]:
        obs.to_csv(out / f"{name}_obs.csv", index=False, encoding="utf-8-sig")
        tt, pt, ct = timing_table(obs), predictive_table(obs, cluster=cl), cooling_table(obs)
        for tag, df in [("timing", tt), ("predictive", pt), ("cooling", ct)]:
            df.to_csv(out / f"{name}_{tag}.csv", index=False, encoding="utf-8-sig")
        cts = {k: state_crosstab(obs, k) for k in INDICATORS}
        for k, c in cts.items():
            c.to_csv(out / f"{name}_crosstab_{k}.csv", encoding="utf-8-sig")
        res[name] = {"n": len(obs), "timing": tt.to_dict("records"), "predictive": pt.to_dict("records"),
                     "cooling": ct.to_dict("records"),
                     "crosstab": {k: c.to_dict() for k, c in cts.items()}}
    if make_figures:
        _figures(out, mk, st, ohlc)
    return res


# ------------------------------------------------------------------ 그림


def _figures(out: Path, mk: pd.DataFrame, st: pd.DataFrame, ohlc: dict[str, pd.DataFrame]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from .stock_level import _setup_font
    _setup_font()
    col = {2: "#08519c", 1: "#6baed6", 0: "#bdbdbd", -1: "#fc9272", -2: "#a50f15"}

    # 그림 1: 코스피 RSI 시계열과 발언(전망 색)
    days = pd.DatetimeIndex(ohlc[MARKET_TICKER].index)
    tab = indicator_table(ohlc[MARKET_TICKER])
    start = pd.Timestamp(min(mk["event_date"])) - pd.Timedelta(days=10)
    tab = tab[tab.index >= start]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 6.4), sharex=True, gridspec_kw={"height_ratios": [1.2, 1]})
    a1.plot(tab.index, tab["close"], color="#222", lw=1.3)
    a2.plot(tab.index, tab["rsi"], color="#555", lw=1.1)
    a2.axhspan(70, 100, color="#fde0dd", lw=0)
    a2.axhspan(0, 30, color="#deebf7", lw=0)
    for s in sorted(mk["stance"].unique()):
        d = mk[mk["stance"] == s]
        dt = pd.to_datetime(d["event_date"]) - pd.Timedelta(days=0)
        prev = [days[t - 1] for t in d["t0"]]
        a1.scatter(prev, tab["close"].reindex(prev), color=col[int(s)], s=34, zorder=3, edgecolor="white", lw=0.5,
                   label=f"전망 {int(s):+d}")
        a2.scatter(prev, d["rsi_pre"], color=col[int(s)], s=34, zorder=3, edgecolor="white", lw=0.5)
        del dt
    a1.set_ylabel("코스피")
    a1.legend(ncol=5, fontsize=8, frameon=False, loc="upper right")
    a1.set_title("발언 직전 거래일의 코스피와 RSI(14): 점 = 영상(색 = 코스피 전망)", loc="left", fontsize=11)
    a2.set_ylim(0, 100)
    a2.set_ylabel("RSI(14)")
    a2.text(tab.index[0], 72, "과매수(≥70)", fontsize=8, color="#a50f15")
    a2.text(tab.index[0], 23, "과매도(≤30)", fontsize=8, color="#08519c")
    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "fig_osc1_kospi_rsi.png", dpi=150)
    plt.close(fig)

    # 그림 2: 전망 점수 vs 발언 시점 과열지수 (시장, 종목)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    rng = np.random.default_rng(0)
    for ax, obs, ttl in [(axs[0], mk, "시장: 코스피 전망 vs 코스피 과열지수"),
                         (axs[1], st, "종목: 종목 전망 vs 그 종목 과열지수")]:
        x = obs["stance"] + rng.uniform(-0.15, 0.15, len(obs))
        ax.scatter(x, obs["osc_pre"], c=[col[int(s)] for s in obs["stance"]], s=26, edgecolor="white", lw=0.4)
        m = obs.groupby("stance")["osc_pre"].mean()
        ax.plot(m.index, m.values, color="#222", lw=1.2, marker="D", ms=5, label="전망별 평균")
        r, p = _perm_corr(obs["stance"], obs["osc_pre"], n_perm=2000)
        ax.axhline(0, color="#999", lw=0.8, ls="--")
        ax.set_xticks([-2, -1, 0, 1, 2])
        ax.set_xlabel("전망 점수")
        ax.set_ylabel("과열지수 (발언 직전 거래일, +과열, -침체)")
        ax.set_title(f"{ttl}\nSpearman {r:+.2f} (순열 p = {p:.3f}, n = {len(obs)})", loc="left", fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(out / "fig_osc2_stance_vs_osc.png", dpi=150)
    plt.close(fig)
