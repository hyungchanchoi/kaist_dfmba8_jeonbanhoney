"""종목-발언 단위 분석: 영상에서 특정 종목에 대해 한 전망을 그 종목의 이후 수익률과 맞춰 봅니다.

교수님 피드백 반영용 파일럿입니다.
  1. 관측 단위 = (영상, 종목) 한 쌍. 포트폴리오(H−L) 대신 개별 관측치로 회귀합니다.
  2. 수익률 기간을 여러 개 둡니다: 당일, 다음 1·3·5·10·20거래일.
  3. 발언 전 주가 흐름(run-up: 과거 60·20·5일)을 같이 계산해 "오른 뒤에 추천하나"를 봅니다.
     사례 분석용 그림(사건 전 60일 ~ 후 20일)도 그립니다.

수익률은 모두 로그수익률입니다.
  - raw: 종목 수익률
  - car: 시장모형 누적초과수익률. 사건일 120~20거래일 전 구간에서 r_i = α + β·r_m 을 추정합니다.
시장 지수는 코스피 종목이면 ^KS11, 코스닥 종목(.KQ)이면 ^KQ11 입니다.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .pilot import MARKET_TICKER, _r, cluster_ols, event_day_index, placebo_pvalues

KOSDAQ_TICKER = "^KQ11"
PRE_WINDOWS = {"pre60": (-60, -1), "pre20": (-20, -1), "pre5": (-5, -1)}
HORIZONS = {"day0": (0, 0), "h1": (1, 1), "h3": (1, 3), "h5": (1, 5), "h10": (1, 10), "h20": (1, 20)}
# 자동 자막의 흔한 오인식까지 잡는 추가 별칭(universe.csv 의 aliases 에 더해짐)
EXTRA_ALIASES = {"005930.KS": ["삼성자", "삼성 전자"], "000660.KS": ["하이니스", "SK 하이닉스"]}


def market_of(code: str) -> str:
    return KOSDAQ_TICKER if code.endswith(".KQ") else MARKET_TICKER


def stock_patterns(universe: pd.DataFrame) -> dict[str, tuple[str, re.Pattern]]:
    """universe(code, name, aliases ';' 구분) → {code: (name, 정규식)}."""
    out = {}
    for r in universe.itertuples():
        names = [r.name] + [a for a in str(getattr(r, "aliases", "") or "").split(";") if a and a != "nan"]
        names += EXTRA_ALIASES.get(r.code, [])
        out[r.code] = (r.name, re.compile("|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True))))
    return out


def stock_mentions(scored: pd.DataFrame, patterns: dict) -> pd.DataFrame:
    """문장 표(video_id, sentence, finbert)에서 종목별 언급 수와 FinBERT 평균 톤을 구합니다."""
    rows = []
    for code, (name, rx) in patterns.items():
        hit = scored[scored["sentence"].astype(str).str.contains(rx)]
        if hit.empty:
            continue
        g = hit.groupby("video_id").agg(n_sent=("sentence", "size"),
                                        finbert_stock=("finbert", "mean") if "finbert" in hit else ("sentence", "size"))
        for vid, x in g.iterrows():
            rows.append({"code": code, "name": name, "video_id": vid, "n_sent": int(x["n_sent"]),
                         "finbert_stock": float(x["finbert_stock"]) if "finbert" in hit else np.nan})
    return pd.DataFrame(rows, columns=["code", "name", "video_id", "n_sent", "finbert_stock"])


def _window(x: np.ndarray, t0: int, a: int, b: int) -> float:
    """일별 수익률 x 를 t0+a ~ t0+b 구간에서 더합니다. 범위를 벗어나거나 결측이면 NaN."""
    lo, hi = t0 + a, t0 + b
    if lo < 1 or hi >= len(x):
        return np.nan
    seg = x[lo:hi + 1]
    return np.nan if np.isnan(seg).any() else float(seg.sum())


def abnormal_returns(ri: np.ndarray, rm: np.ndarray, t0: int, est=(-120, -20), min_obs: int = 30):
    """시장모형 초과수익률 배열(전체 기간)을 돌려줍니다. 추정 표본이 부족하면 None."""
    s = slice(max(1, t0 + est[0]), max(1, t0 + est[1]))
    y, x = ri[s], rm[s]
    ok = ~(np.isnan(y) | np.isnan(x))
    if ok.sum() < min_obs:
        return None
    beta, alpha = np.polyfit(x[ok], y[ok], 1)
    return ri - (alpha + beta * rm)


def build_observations(pairs: pd.DataFrame, videos: pd.DataFrame, prices: pd.DataFrame) -> pd.DataFrame:
    """종목-영상 쌍마다 사건일, run-up, 기간별 raw·car 수익률을 붙입니다.

    pairs: code, name, video_id (+ stance, finbert_stock 등 아무 열)
    videos: video_id, published_at (+ guest)
    prices: 일별 종가. 열 = 종목 티커와 ^KS11(필요 시 ^KQ11)
    """
    prices = prices.dropna(subset=[MARKET_TICKER]).ffill()
    days = pd.DatetimeIndex(prices.index)
    rets = np.log(prices).diff()
    vv = videos.set_index("video_id")
    rows = []
    for r in pairs.to_dict("records"):
        code, vid = r["code"], r["video_id"]
        mkt = market_of(code)
        if code not in rets or mkt not in rets or vid not in vv.index:
            continue
        t0 = event_day_index(pd.Timestamp(vv.at[vid, "published_at"]), days)
        if t0 >= len(days):
            continue
        ri, rm = rets[code].to_numpy(), rets[mkt].to_numpy()
        ar = abnormal_returns(ri, rm, t0)
        o = dict(r, event_date=days[t0].date(), t0=t0)
        for k, (a, b) in {**PRE_WINDOWS, **HORIZONS}.items():
            o[f"raw_{k}"] = _window(ri, t0, a, b)
            o[f"car_{k}"] = _window(ar, t0, a, b) if ar is not None else np.nan
        rows.append(o)
    return pd.DataFrame(rows)


def horizon_table(obs: pd.DataFrame, signal: str, kind: str = "car", control: str | None = "pre20",
                  n_perm: int = 2000, seed: int = 0) -> pd.DataFrame:
    """기간별로 신호와 이후 수익률의 관계를 한 표로 정리합니다.

    각 기간 h 에 대해
      - 상승(신호>0)·하락(신호<0) 전망 뒤 평균 수익률(%)과 그 차이
      - 회귀 y_h = a + b·신호 (+ c·사건 전 20일 수익률), 사건 주(week) 단위 군집 표준오차
      - 순열 p(신호를 관측치 사이에서 섞음)
    당일(day0) 은 발언과 같은 날의 반응이므로 통제변수를 넣지 않습니다.
    """
    out = []
    for h in HORIZONS:
        y = f"{kind}_{h}"
        cols = [y, signal] + ([f"{kind}_{control}"] if control and h != "day0" else [])
        d = obs.dropna(subset=cols)
        if len(d) < 8:
            continue
        week = pd.to_datetime(d["event_date"]).dt.to_period("W").astype(str)
        c = cluster_ols(d[y], d[cols[1:]], week)
        ctrl = d[cols[2]].to_numpy() if len(cols) > 2 else None
        pl = placebo_pvalues(d[y].to_numpy(), d[signal].to_numpy(), ctrl, n_perm=n_perm, seed=seed)
        up, dn = d[d[signal] > 0][y], d[d[signal] < 0][y]
        out.append({"horizon": h, "n": len(d), "n_up": len(up), "n_down": len(dn),
                    "mean_up_pct": _r(up.mean() * 100, 2), "mean_down_pct": _r(dn.mean() * 100, 2),
                    "diff_up_minus_down_pct": _r((up.mean() - dn.mean()) * 100, 2),
                    "b": _r(c["coef"][1], 5), "t_cluster": _r(c["t"][1], 2), "p_cluster": _r(c["p"][1], 3),
                    "p_perm": _r(pl["p_perm"], 3), "clusters": c["n_clusters"]})
    return pd.DataFrame(out)


def runup_table(obs: pd.DataFrame, signal: str = "stance") -> dict:
    """"오른 뒤에 좋게 말하나": 전망 그룹별 사건 전 수익률 평균과 전망을 run-up 에 회귀한 결과."""
    d = obs.dropna(subset=[signal])
    grp = np.sign(d[signal]).map({-1: "bearish", 0: "neutral", 1: "bullish"})
    cols = [f"raw_{k}" for k in PRE_WINDOWS] + ["raw_day0"]
    means = (d[cols].groupby(grp).mean() * 100).round(2)
    res = {"group_mean_raw_pct": means.to_dict(orient="index"), "group_n": grp.value_counts().to_dict()}
    x = d.dropna(subset=["raw_pre60", "raw_pre5", "raw_day0"])
    if len(x) >= 10:
        week = pd.to_datetime(x["event_date"]).dt.to_period("W").astype(str)
        c = cluster_ols(x[signal], x[["raw_pre60", "raw_pre5", "raw_day0"]], week)
        res["stance_on_runup"] = {k: {"b": _r(c["coef"][i + 1], 2), "t": _r(c["t"][i + 1], 2),
                                      "p": _r(c["p"][i + 1], 3)}
                                  for i, k in enumerate(["raw_pre60", "raw_pre5", "raw_day0"])} | {"n": c["n"]}
    return res


def run_stock_level(stance_stock: pd.DataFrame, videos: pd.DataFrame, prices: pd.DataFrame, out_dir: str | Path,
                    mentions: pd.DataFrame | None = None, cases: list[tuple[str, str]] | None = None,
                    make_figures: bool = True, seed: int = 0) -> dict:
    """종목-발언 단위 분석을 돌리고 결과 dict 를 돌려줍니다.

    stance_stock: code, name, video_id, stance(−2~+2, 빈칸 = 그 종목의 주가 전망 없음)
    videos: video_id, title, published_at, guest(0/1, 없으면 0)
    mentions: stock_mentions 결과(FinBERT 종목 톤). 있으면 FinBERT 기준 표도 만듭니다.
    cases: 사례 그림을 그릴 (video_id, code) 목록
    """
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    v = videos.copy()
    if "guest" not in v:
        v["guest"] = 0
    pairs = stance_stock.copy()
    if mentions is not None and len(mentions):
        pairs = pairs.merge(mentions[["code", "video_id", "finbert_stock"]], on=["code", "video_id"], how="left")
    pairs = pairs.merge(v[["video_id", "title", "guest"]], on="video_id", how="left")
    pairs["guest"] = pairs["guest"].fillna(0).astype(int)
    obs = build_observations(pairs, v, prices)
    obs.to_csv(out / "stock_observations.csv", index=False, encoding="utf-8-sig")

    main = obs[(obs["guest"] == 0) & obs["stance"].notna()].reset_index(drop=True)
    R: dict = {"n_pairs": int(len(obs)), "n_with_stance": int(len(main)),
               "by_stock": main["name"].value_counts().to_dict(),
               "stance_counts": {str(int(s)): int(c) for s, c in main["stance"].value_counts().sort_index().items()},
               "n_event_dates": int(main["event_date"].nunique())}

    tables = {}
    tables["stance_car"] = horizon_table(main, "stance", "car", seed=seed)
    tables["stance_raw"] = horizon_table(main, "stance", "raw", seed=seed)
    two = main[main["code"].isin(["005930.KS", "000660.KS"])]
    tables["stance_car_samsung_hynix"] = horizon_table(two, "stance", "car", seed=seed)
    if "finbert_stock" in obs:
        fb = obs[(obs["guest"] == 0) & (obs["n_sent"] >= 2) & obs["finbert_stock"].notna()]
        tables["finbert_car"] = horizon_table(fb, "finbert_stock", "car", seed=seed)
        R["n_finbert"] = int(len(fb))
        R["corr_stance_finbert"] = _r(main[["stance", "finbert_stock"]].corr("spearman").iloc[0, 1], 3)
    for k, t in tables.items():
        t.to_csv(out / f"horizon_{k}.csv", index=False, encoding="utf-8-sig")
    R["horizon"] = {k: t.to_dict(orient="records") for k, t in tables.items()}
    R["runup"] = runup_table(main)

    # 사례
    case_rows = []
    for vid, code in cases or []:
        o = obs[(obs["video_id"] == vid) & (obs["code"] == code)]
        if o.empty:
            continue
        o = o.iloc[0]
        case_rows.append({"video_id": vid, "name": o["name"], "event_date": str(o["event_date"]),
                          "stance": o["stance"], "title": o.get("title"), "note": o.get("note"),
                          **{f"raw_{k}_pct": _r(o[f"raw_{k}"] * 100, 1)
                             for k in ["pre60", "pre20", "pre5", "day0", "h5", "h20"]},
                          "car_h20_pct": _r(o["car_h20"] * 100, 1)})
    R["cases"] = case_rows
    pd.DataFrame(case_rows).to_csv(out / "cases.csv", index=False, encoding="utf-8-sig")

    (out / "stock_results.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str),
                                            encoding="utf-8")
    if make_figures:
        _figures(out, obs, main, prices, tables, cases or [])
    return R


def _setup_font():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    for f in ["Malgun Gothic", "AppleGothic", "NanumGothic", "Noto Sans CJK KR", "WenQuanYi Zen Hei"]:
        if any(f == x.name for x in font_manager.fontManager.ttflist):
            plt.rcParams["font.family"] = f
            break
    plt.rcParams["axes.unicode_minus"] = False
    return plt


def _figures(out: Path, obs: pd.DataFrame, main: pd.DataFrame, prices: pd.DataFrame, tables: dict,
             cases: list) -> None:
    plt = _setup_font()
    labels = {"day0": "당일", "h1": "+1일", "h3": "+3일", "h5": "+5일", "h10": "+10일", "h20": "+20일"}

    # 그림 5: 기간별 상승·하락 전망 뒤 평균 CAR
    t = tables["stance_car"]
    if len(t):
        fig, ax = plt.subplots(figsize=(8, 4))
        x = np.arange(len(t))
        ax.bar(x - 0.2, t["mean_up_pct"], 0.4, color="#2166ac", label=f"상승 전망 (n={t['n_up'].iloc[0]})")
        ax.bar(x + 0.2, t["mean_down_pct"], 0.4, color="#b2182b", label=f"하락 전망 (n={t['n_down'].iloc[0]})")
        ax.axhline(0, color="#444", lw=0.8)
        ax.set_xticks(x, [labels[h] for h in t["horizon"]])
        ax.set_ylabel("평균 누적초과수익률(%)")
        ax.set_title("종목 전망 뒤 기간별 평균 CAR (시장모형)")
        ax.legend(frameon=False)
        ax.grid(axis="y", alpha=0.25)
        fig.tight_layout()
        fig.savefig(out / "fig5_horizon_car.png", dpi=150)
        plt.close(fig)

    # 그림 6: 전망 그룹별 사건 전후 평균 누적 raw 수익률 경로(−60 ~ +20)
    prices = prices.dropna(subset=[MARKET_TICKER]).ffill()
    lp = np.log(prices)
    fig, ax = plt.subplots(figsize=(8, 4))
    for s, col, lab in [(1, "#2166ac", "상승 전망"), (-1, "#b2182b", "하락 전망"), (0, "#999999", "중립")]:
        g = main[np.sign(main["stance"]) == s]
        paths = []
        for r in g.itertuples():
            p = lp[r.code].to_numpy()
            if r.t0 - 61 < 0 or r.t0 + 20 >= len(p):
                continue
            seg = p[r.t0 - 61:r.t0 + 21]
            paths.append(seg - p[r.t0 - 1])
        if paths:
            ax.plot(np.arange(-61, 21), np.nanmean(paths, axis=0) * 100, color=col, lw=2,
                    label=f"{lab} (n={len(paths)})")
    ax.axvline(0, color="#444", ls="--", lw=0.8)
    ax.axhline(0, color="#444", lw=0.6)
    ax.set_xlabel("사건일 기준 거래일")
    ax.set_ylabel("사건 전날 대비 누적 수익률(%)")
    ax.set_title("전망 그룹별 평균 주가 경로 (종목 raw 수익률)")
    ax.legend(frameon=False)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out / "fig6_runup_paths.png", dpi=150)
    plt.close(fig)

    # 그림 7: 사례별 −60 ~ +20 주가
    cs = [(vid, code) for vid, code in cases if not obs[(obs.video_id == vid) & (obs.code == code)].empty]
    if cs:
        n = len(cs)
        ncol = 2
        nrow = int(np.ceil(n / ncol))
        fig, axes = plt.subplots(nrow, ncol, figsize=(11, 3.2 * nrow), squeeze=False)
        for ax, (vid, code) in zip(axes.flat, cs):
            o = obs[(obs.video_id == vid) & (obs.code == code)].iloc[0]
            t0 = int(o["t0"])
            lo, hi = max(0, t0 - 60), min(len(prices) - 1, t0 + 20)
            seg = prices.iloc[lo:hi + 1]
            base_i, base_m = seg[code].iloc[t0 - lo - 1], seg[market_of(code)].iloc[t0 - lo - 1]
            ax.plot(seg.index, seg[code] / base_i * 100, color="#2166ac" if o["stance"] > 0 else "#b2182b",
                    lw=1.6, label=o["name"])
            ax.plot(seg.index, seg[market_of(code)] / base_m * 100, color="#888", lw=1.0, label="지수")
            ax.axvline(prices.index[t0], color="#444", ls="--", lw=0.8)
            ax.axhline(100, color="#bbb", lw=0.6)
            ax.set_title(f"{o['event_date']} {o['name']} 전망 {int(o['stance']):+d}\n"
                         f"전60일 {o['raw_pre60'] * 100:+.0f}% · 당일 {o['raw_day0'] * 100:+.1f}% · "
                         f"후20일 {o['raw_h20'] * 100:+.0f}%", fontsize=9)
            ax.tick_params(axis="x", labelsize=7, rotation=30)
            ax.legend(fontsize=7, frameon=False, loc="upper left")
            ax.grid(alpha=0.25)
        for ax in list(axes.flat)[n:]:
            ax.axis("off")
        fig.suptitle("사례: 사건 전 60일 ~ 후 20일 주가 (사건 전날 = 100)", fontsize=11)
        fig.tight_layout()
        fig.savefig(out / "fig7_cases.png", dpi=150)
        plt.close(fig)
