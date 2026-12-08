"""영상 단위 파일럿 분석: 영상별 전망 점수를 거래일에 맞춰 코스피·종목 일별 수익률과 비교합니다.

월 단위 본 분석(analyze)과 달리, 자막이 몇 달치뿐일 때 쓰는 탐색용 분석입니다.

  1. 발언 수치화
     - LLM 전망: 영상별 코스피 단기 방향 전망 −2~+2 (사람/LLM 이 채운 CSV, pilot/llm_stance.csv)
     - FinBERT 톤: snunlp/KR-FinBert-SC 의 P(긍정) − P(부정), 시장 언급 문장 평균
     - 사전 톤: lexicon_ko 의 (긍정 − 부정)/(긍정 + 부정)
  2. 거래일 정렬: 15:30(KST) 이후·휴장일 업로드는 다음 거래일을 사건일(day 0)로 둡니다.
  3. 비교
     - 리드-래그 상관(과거 20·5일, 당일, 다음 1·5·20일)
     - 예측 회귀  fwd_h = a + b·전망 + c·과거5일 (Newey-West) + 순열·순환이동 플라시보
     - 반응성 회귀  전망 = a + b·과거5일 + c·과거20일
     - 방향 적중률과 Pesaran-Timmermann 검정
     - 주간 전망지수 → 다음 주 수익률
     - 종목 이벤트 스터디(시장모형 CAR, 사건일 군집 표준오차)

결과는 out_dir 에 video_scores.csv, event_study.csv, results.json, fig*.png 로 저장합니다.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

from ..text.tone import score_dictionary
from .stats import ols

MARKET_RE = re.compile(
    r"코스피|코스닥|증시|주식\s?시장|지수|하락장|상승장|반등|폭락|급락|조정|바닥|고점|저점|사이드카")
# 이벤트 스터디 대상 종목. 자동 자막의 흔한 오인식(삼성자, 하이니스)도 함께 잡습니다.
EVENT_STOCKS = {
    "005930.KS": ("삼성전자", re.compile(r"삼성전자|삼전|삼성자")),
    "000660.KS": ("SK하이닉스", re.compile(r"하이닉스|하닉|하이니스")),
}
MARKET_TICKER = "^KS11"
WINDOWS = {"past20": (-20, -1), "past5": (-5, -1), "day0": (0, 0),
           "fwd1": (1, 1), "fwd5": (1, 5), "fwd20": (1, 20)}
FINBERT_MODEL = "snunlp/KR-FinBert-SC"


# ------------------------------------------------------------------ 거래일 정렬


def event_day_index(published_utc: pd.Timestamp, trading_days: pd.DatetimeIndex,
                    close_hm: tuple[int, int] = (15, 30)) -> int:
    """업로드 시각(UTC)이 처음 거래에 반영될 수 있는 거래일의 위치를 돌려줍니다.

    한국 시간으로 정규장 마감(15:30) 전에 올라왔고 그날이 거래일이면 그날, 아니면 다음 거래일입니다.
    표본 끝을 넘으면 len(trading_days) 를 돌려줍니다.
    """
    ts = pd.Timestamp(published_utc)
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts
    kst = ts.tz_convert("Asia/Seoul")
    day = pd.Timestamp(kst.date())
    pos = int(trading_days.searchsorted(day))
    if pos < len(trading_days) and trading_days[pos] == day and (kst.hour, kst.minute) < close_hm:
        return pos
    return int(trading_days.searchsorted(day + pd.Timedelta(days=1)))


def window_return(log_price: np.ndarray, t0: int, a: int, b: int) -> float:
    """사건일 t0 기준 [t0+a, t0+b] 의 누적 로그수익률(종가 t0+a−1 → 종가 t0+b). 범위를 벗어나면 NaN."""
    lo, hi = t0 + a - 1, t0 + b
    if lo < 0 or hi >= len(log_price):
        return np.nan
    return float(log_price[hi] - log_price[lo])


# ------------------------------------------------------------------ 검정 도구


def pesaran_timmermann(pred_up, actual_up) -> dict:
    """방향 예측 검정(Pesaran & Timmermann 1992). 적중률을 '우연히 맞출 확률'과 비교합니다."""
    pred, act = np.asarray(pred_up, dtype=float), np.asarray(actual_up, dtype=float)
    n = len(pred)
    hit = float((pred == act).mean())
    py, px = act.mean(), pred.mean()
    p_star = py * px + (1 - py) * (1 - px)
    v_hat = p_star * (1 - p_star) / n
    v_star = ((2 * py - 1) ** 2 * px * (1 - px) / n + (2 * px - 1) ** 2 * py * (1 - py) / n
              + 4 * py * px * (1 - py) * (1 - px) / n ** 2)
    stat = (hit - p_star) / np.sqrt(v_hat - v_star) if v_hat > v_star else np.nan
    p = float(2 * sps.norm.sf(abs(stat))) if stat == stat else np.nan
    return {"n": n, "hit_rate": hit, "expected_by_chance": float(p_star), "pt_stat": float(stat), "p": p}


def _slope(y: np.ndarray, x: np.ndarray, ctrl: np.ndarray) -> float:
    X = np.column_stack([np.ones(len(x)), x, ctrl])
    return float(np.linalg.lstsq(X, y, rcond=None)[0][1])


def placebo_pvalues(y, x, ctrl=None, n_perm: int = 5000, seed: int = 0) -> dict:
    """y = a + b·x + c·ctrl 의 b 에 대한 두 가지 플라시보 p-value(양측).

    - perm: x 를 무작위로 섞음(독립 가정, 겹치는 수익률 창이 있으면 과소평가될 수 있음)
    - circular: 시간 순서 그대로 x 를 k 칸 밀어 붙임(자기상관 보존). 3 ≤ k ≤ n−3
    입력은 시간 순으로 정렬돼 있어야 합니다.
    """
    df = pd.concat([pd.Series(y), pd.Series(x)] + ([pd.Series(ctrl)] if ctrl is not None else []),
                   axis=1).dropna()
    yy, xx = df.iloc[:, 0].to_numpy(float), df.iloc[:, 1].to_numpy(float)
    cc = df.iloc[:, 2:].to_numpy(float) if ctrl is not None else np.empty((len(df), 0))
    b0 = _slope(yy, xx, cc)
    rng = np.random.default_rng(seed)
    perm = np.array([_slope(yy, rng.permutation(xx), cc) for _ in range(n_perm)])
    shifts = range(3, len(xx) - 2)
    circ = np.array([_slope(yy, np.roll(xx, k), cc) for k in shifts])
    return {"b": b0, "p_perm": float((np.abs(perm) >= abs(b0)).mean()),
            "p_circular": float((np.abs(circ) >= abs(b0)).mean()) if len(circ) else np.nan,
            "n_shifts": len(circ), "n": len(xx)}


def cluster_ols(y, X, groups) -> dict:
    """군집(사건일) 강건 표준오차 OLS. X 는 절편 없이 넣습니다. 반환: coef, se, t, p (절편 포함)."""
    y = np.asarray(y, float)
    X = np.column_stack([np.ones(len(y)), np.asarray(X, float)])
    n, k = X.shape
    xtx_inv = np.linalg.inv(X.T @ X)
    beta = xtx_inv @ X.T @ y
    e = y - X @ beta
    g_codes, uniq = pd.factorize(pd.Series(groups))
    G = len(uniq)
    meat = np.zeros((k, k))
    for g in range(G):
        s = X[g_codes == g].T @ e[g_codes == g]
        meat += np.outer(s, s)
    adj = G / (G - 1) * (n - 1) / (n - k) if G > 1 else 1.0
    se = np.sqrt(np.diag(xtx_inv @ meat @ xtx_inv) * adj)
    t = beta / se
    p = 2 * sps.t.sf(np.abs(t), max(G - 1, 1))
    return {"coef": beta, "se": se, "t": t, "p": p, "n": n, "n_clusters": G}


# ------------------------------------------------------------------ 발언 점수


def finbert_sentence_scores(sentences: pd.DataFrame, cache_path: Path | None = None,
                            batch_size: int = 64, only: pd.Series | None = None) -> pd.DataFrame:
    """문장마다 KR-FinBert-SC 의 긍정·중립·부정 확률.

    cache_path 가 있으면 문장 원문을 열쇠로 재사용하고, 캐시에 없는 문장만 새로 계산해 캐시에 더합니다.
    only(불리언 마스크)를 주면 그 문장만 새로 계산합니다(나머지는 캐시에 없으면 빈칸). CPU 에서 수만 문장을
    모두 돌리면 몇 시간이 걸리므로, 분석에 쓰는 시장·종목 언급 문장만 계산할 때 씁니다.
    transformers, torch 가 필요합니다(pip install -e ".[nlp]").
    """
    labels = ["negative", "neutral", "positive"]
    cache = pd.DataFrame(columns=["sentence", *labels])
    if cache_path is not None and Path(cache_path).exists():
        cache = pd.read_csv(cache_path)
        if "sentence" not in cache.columns:  # 옛 캐시(video_id, sent_idx 열쇠)는 쓰지 않습니다.
            cache = pd.DataFrame(columns=["sentence", *labels])
    cache = cache.drop_duplicates("sentence")[["sentence", *labels]]
    pool = sentences if only is None else sentences[only.to_numpy()]
    todo = sorted(set(pool["sentence"].astype(str)) - set(cache["sentence"].astype(str)), key=len)
    if todo:
        try:
            from transformers import pipeline
        except ImportError as exc:  # pragma: no cover - 선택 의존성
            raise RuntimeError('FinBERT 에는 transformers, torch 가 필요합니다: pip install -e ".[nlp]"') from exc
        clf = pipeline("text-classification", model=FINBERT_MODEL, top_k=None, truncation=True, max_length=256)
        res = clf(todo, batch_size=batch_size)
        new = pd.DataFrame([{d["label"]: d["score"] for d in r} for r in res])
        new.insert(0, "sentence", todo)
        cache = pd.concat([cache, new[["sentence", *labels]]], ignore_index=True)
        if cache_path is not None:
            Path(cache_path).parent.mkdir(parents=True, exist_ok=True)
            cache.to_csv(cache_path, index=False)
    s = sentences[["video_id", "sent_idx", "sentence"]].astype({"sentence": str})
    return s.merge(cache, on="sentence", how="left")[["video_id", "sent_idx", *labels]]


def video_tone_table(sentences: pd.DataFrame, finbert: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """문장 점수를 영상 단위로 묶습니다. 반환: (영상 표, 점수가 붙은 문장 표)."""
    s = sentences.merge(finbert, on=["video_id", "sent_idx"])
    s["finbert"] = s["positive"] - s["negative"]
    d = score_dictionary(s["sentence"])
    s["dict"] = ((d["pos"] - d["neg"]) / (d["pos"] + d["neg"]).replace(0, np.nan)).to_numpy()
    s["is_market"] = s["sentence"].astype(str).str.contains(MARKET_RE)
    mkt = s[s.is_market].groupby("video_id").agg(finbert_mkt=("finbert", "mean"), dict_mkt=("dict", "mean"),
                                                 n_mkt_sent=("finbert", "size"))
    allv = s.groupby("video_id").agg(finbert_all=("finbert", "mean"), dict_all=("dict", "mean"),
                                     n_sent=("finbert", "size"))
    return mkt.join(allv, how="outer").reset_index(), s


# ------------------------------------------------------------------ 메인


def _r(x, nd=4):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), nd)


def run_pilot(videos: pd.DataFrame, sentences: pd.DataFrame, stance: pd.DataFrame, prices: pd.DataFrame,
              out_dir: str | Path, finbert: pd.DataFrame, make_figures: bool = True, seed: int = 0) -> dict:
    """파일럿 분석을 돌리고 결과 dict 를 돌려줍니다.

    videos: 수집 결과(video_id, title, published_at, transcript_status)
    sentences: preprocess 결과(video_id, sent_idx, sentence)
    stance: video_id, stance(−2~+2, 빈칸=시장 전망 없음), guest(0/1)
    prices: 일별 종가(열: ^KS11 와 EVENT_STOCKS 티커), 인덱스 = 거래일
    finbert: finbert_sentence_scores 결과
    """
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    v = videos[videos["transcript_status"] == "success"].drop(columns=["transcript", "description"],
                                                             errors="ignore").copy()
    v = v.merge(stance[["video_id", "stance", "guest"]], on="video_id", how="left")
    v["guest"] = v["guest"].fillna(0).astype(int)
    tone, scored = video_tone_table(sentences, finbert)
    v = v.merge(tone, on="video_id", how="left")

    prices = prices.dropna(subset=[MARKET_TICKER]).ffill()
    days = pd.DatetimeIndex(prices.index)
    logp = np.log(prices)
    v["t0"] = [event_day_index(t, days) for t in v["published_at"]]
    v = v[v["t0"] < len(days)].copy()
    v["event_date"] = [days[i].date() for i in v["t0"]]
    v["published_kst"] = pd.to_datetime(v["published_at"], utc=True).dt.tz_convert("Asia/Seoul").dt.strftime(
        "%Y-%m-%d %H:%M")
    k = logp[MARKET_TICKER].to_numpy()
    for name, (a, b) in WINDOWS.items():
        v[f"k_{name}"] = [window_return(k, t, a, b) for t in v["t0"]]
    v = v.sort_values("published_at").reset_index(drop=True)
    v.to_csv(out / "video_scores.csv", index=False, encoding="utf-8-sig")

    main = v[(v["guest"] == 0) & v["stance"].notna()].reset_index(drop=True)
    R: dict = {"n_videos": int(len(v)), "n_main": int(len(main)),
               "period": [str(v["event_date"].min()), str(v["event_date"].max())],
               "stance_counts": {str(int(s)): int(c) for s, c in main["stance"].value_counts().sort_index().items()},
               "finbert_label_share": {c: _r(x, 3) for c, x in scored[["positive", "neutral", "negative"]]
                                       .dropna().idxmax(axis=1).value_counts(normalize=True).items()}}
    signals = ["stance", "finbert_mkt"]
    R["method_corr_spearman"] = main[["stance", "finbert_mkt", "dict_mkt", "finbert_all", "dict_all"]].corr(
        "spearman").round(2).to_dict()

    # 리드-래그
    R["leadlag_corr"] = {w: {s: _r(main[s].corr(main[f"k_{w}"]), 3) for s in signals} for w in WINDOWS}

    # 예측 회귀 + 플라시보
    pred = {}
    for w, lags in [("fwd1", 0), ("fwd5", 4), ("fwd20", 19)]:
        for s in signals:
            d = main[[f"k_{w}", s, "k_past5"]].dropna()
            res = ols(d[f"k_{w}"], d[[s, "k_past5"]], hac_lags=lags)
            pl = placebo_pvalues(d[f"k_{w}"].to_numpy(), d[s].to_numpy(), d["k_past5"].to_numpy(), seed=seed)
            pred[f"{w}~{s}"] = {"b": _r(res.coef[1], 5), "t_hac": _r(res.t[1], 2), "p_hac": _r(res.p[1], 3),
                                "p_perm": _r(pl["p_perm"], 3), "p_circular": _r(pl["p_circular"], 3),
                                "n": res.n}
    R["predictive"] = pred

    # 반응성 회귀
    react = {}
    for s in signals:
        d = main[[s, "k_past5", "k_past20"]].dropna()
        res = ols(d[s], d[["k_past5", "k_past20"]], hac_lags=4)
        react[s] = {"b_past5": _r(res.coef[1], 2), "t_past5": _r(res.t[1], 2),
                    "b_past20": _r(res.coef[2], 2), "t_past20": _r(res.t[2], 2), "r2": _r(res.r2, 3)}
    R["reaction"] = react

    # 하위기간
    half = main["event_date"].astype(str) < "2026-10-01"
    R["subperiod_corr_fwd5"] = {lab: {s: _r(main[m][s].corr(main[m]["k_fwd5"]), 3) for s in signals}
                                | {"n": int(m.sum())}
                                for lab, m in [("before_2026-10", half), ("from_2026-10", ~half)]}

    # 방향
    nz = main[(main["stance"] != 0) & main["k_fwd5"].notna()]
    pt = pesaran_timmermann((nz["stance"] > 0).astype(int), (nz["k_fwd5"] > 0).astype(int))
    pt.update({"inverse_hit_rate": 1 - pt["hit_rate"], "share_bearish_calls": float((nz["stance"] < 0).mean()),
               "share_up_windows": float((nz["k_fwd5"] > 0).mean())})
    R["direction_fwd5"] = {kk: _r(x, 3) if isinstance(x, float) else x for kk, x in pt.items()}

    # 그룹 평균
    grp = main.assign(group=np.sign(main["stance"]).map({-1: "bearish", 0: "neutral", 1: "bullish"}))
    gm = grp.groupby("group")[[f"k_{w}" for w in ["past20", "past5", "day0", "fwd5", "fwd20"]]].mean() * 100
    R["group_mean_pct"] = gm.round(2).to_dict(orient="index")
    R["group_n"] = grp["group"].value_counts().to_dict()

    # 주간 지수
    wk = main.assign(week=pd.to_datetime(main["event_date"]).dt.to_period("W-FRI"))
    S = wk.groupby("week").agg(S=("stance", "mean"), N=("stance", "size"))
    kw = logp[MARKET_TICKER].resample("W-FRI").last().diff()
    kw.index = kw.index.to_period("W-FRI")
    wdf = pd.DataFrame({"r": kw}).join(S, how="left")
    wdf = wdf[(wdf.index >= S.index.min()) & (wdf.index <= S.index.max() + 1)]
    wdf["r_next"], wdf["r_prev"] = wdf["r"].shift(-1), wdf["r"].shift(1)
    wv = wdf.dropna(subset=["S", "r_next"])
    res = ols(wv["r_next"], wv[["S", "r"]], hac_lags=2)
    sd_r = float(wdf["r"].std())
    R["weekly"] = {"n_weeks": int(len(wv)), "corr_S_next": _r(wv["S"].corr(wv["r_next"]), 3),
                   "corr_S_same": _r(wv["S"].corr(wv["r"]), 3), "corr_S_prev": _r(wv["S"].corr(wv["r_prev"]), 3),
                   "b_S": _r(res.coef[1], 4), "t_S": _r(res.t[1], 2), "p_S": _r(res.p[1], 3),
                   "kospi_weekly_sd_pct": _r(sd_r * 100, 2),
                   "mde_per_1sd_pct": _r((1.645 + 0.842) * sd_r / np.sqrt(len(wv)) * 100, 2)}

    # 종목 이벤트 스터디
    rets = logp.diff()
    rm = rets[MARKET_TICKER].to_numpy()
    rows = []
    for code, (nm, rx) in EVENT_STOCKS.items():
        if code not in rets:
            continue
        ri = rets[code].to_numpy()
        st = scored[scored["sentence"].astype(str).str.contains(rx)]
        tn = st.groupby("video_id").agg(tone=("finbert", "mean"), n=("finbert", "size"))
        for vid, r in tn[tn["n"] >= 2].iterrows():
            vv = v[v["video_id"] == vid]
            if vv.empty or vv["guest"].iloc[0] == 1:
                continue
            t0 = int(vv["t0"].iloc[0])
            est = slice(max(1, t0 - 120), t0 - 20)
            ok = ~(np.isnan(ri[est]) | np.isnan(rm[est]))
            if ok.sum() < 30:
                continue
            b_, a_ = np.polyfit(rm[est][ok], ri[est][ok], 1)
            ar = ri - (a_ + b_ * rm)

            def car(lo, hi):
                return np.nan if t0 + lo < 1 or t0 + hi >= len(ar) else float(np.nansum(ar[t0 + lo:t0 + hi + 1]))

            rows.append({"video_id": vid, "stock": nm, "event_date": vv["event_date"].iloc[0], "tone": r["tone"],
                         "n_sent": int(r["n"]), "car_pre": car(-20, -1), "car_0_1": car(0, 1),
                         "car_post10": car(2, 10), "car_post": car(2, 20)})
    ev = pd.DataFrame(rows)
    ev.to_csv(out / "event_study.csv", index=False, encoding="utf-8-sig")
    evr = {"n_events": int(len(ev)), "by_stock": ev["stock"].value_counts().to_dict() if len(ev) else {}}
    for y in ["car_post10", "car_post"]:
        e = ev.dropna(subset=[y, "car_pre"]) if len(ev) else ev
        if len(e) > 5:
            c = cluster_ols(e[y], e[["tone", "car_pre"]], e["event_date"])
            evr[y] = {"b_tone": _r(c["coef"][1]), "t": _r(c["t"][1], 2), "p": _r(c["p"][1], 3),
                      "n": c["n"], "clusters": c["n_clusters"]}
    R["event_study"] = evr

    (out / "results.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    if make_figures:
        _figures(out, prices, main, wdf, ev, R)
    return R


def _figures(out: Path, prices: pd.DataFrame, main: pd.DataFrame, wdf: pd.DataFrame, ev: pd.DataFrame,
             R: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    for f in ["Malgun Gothic", "AppleGothic", "NanumGothic", "Noto Sans CJK KR", "WenQuanYi Zen Hei"]:
        if any(f == x.name for x in font_manager.fontManager.ttflist):
            plt.rcParams["font.family"] = f
            break
    plt.rcParams["axes.unicode_minus"] = False
    colors = {-2: "#b2182b", -1: "#ef8a62", 0: "#999999", 1: "#67a9cf", 2: "#2166ac"}

    start = pd.Timestamp(min(main["event_date"])) - pd.Timedelta(days=14)
    kp = prices[MARKET_TICKER][prices.index >= start]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.plot(kp.index, kp.values, color="#444", lw=1.4, label="KOSPI")
    for s, g in main.groupby("stance"):
        dts = pd.to_datetime(g["event_date"])
        ax.scatter(dts, prices[MARKET_TICKER].reindex(dts).values, color=colors[int(s)], s=40, zorder=3,
                   label=f"전망 {int(s):+d}", edgecolor="white", lw=0.5)
    ax.set_title("코스피와 영상별 시장 전망")
    ax.legend(ncol=6, fontsize=8, loc="upper right", frameon=False)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out / "fig1_kospi_stance.png", dpi=150)
    plt.close(fig)

    ll = R["leadlag_corr"]
    names = list(WINDOWS)
    lbl = ["과거 20일", "과거 5일", "당일", "다음 1일", "다음 5일", "다음 20일"]
    xx = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.bar(xx - 0.2, [ll[n]["stance"] or 0 for n in names], 0.4, label="LLM 전망", color="#2166ac")
    ax.bar(xx + 0.2, [ll[n]["finbert_mkt"] or 0 for n in names], 0.4, label="FinBERT 톤", color="#ef8a62")
    ax.axhline(0, color="#333", lw=0.8)
    ax.axvline(2.5, color="#999", ls="--", lw=0.8)
    ax.set_xticks(xx, lbl)
    ax.set_ylabel("상관계수")
    ax.set_title("영상 전망과 코스피 구간 수익률의 상관 (왼쪽: 과거, 오른쪽: 미래)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out / "fig2_leadlag.png", dpi=150)
    plt.close(fig)

    wp = wdf.copy()
    wp.index = wp.index.to_timestamp(how="end").normalize()
    fig, ax1 = plt.subplots(figsize=(11, 4.2))
    ax1.bar(wp.index, wp["S"], width=5, color=np.where(wp["S"].fillna(0) >= 0, "#67a9cf", "#ef8a62"))
    ax1.set_ylabel("주간 평균 전망(−2~+2)")
    ax1.axhline(0, color="#666", lw=0.6)
    ax2 = ax1.twinx()
    kw = prices[MARKET_TICKER].resample("W-FRI").last()
    kw = kw[(kw.index >= wp.index.min()) & (kw.index <= wp.index.max())]
    ax2.plot(kw.index, kw.values, color="#333", lw=1.5)
    ax2.set_ylabel("KOSPI")
    ax1.set_title("주간 전망지수(막대)와 코스피(선)")
    fig.tight_layout()
    fig.savefig(out / "fig3_weekly.png", dpi=150)
    plt.close(fig)

    if len(ev):
        fig, axs = plt.subplots(1, 3, figsize=(12, 3.8))
        cmap = {"삼성전자": "#2166ac", "SK하이닉스": "#b2182b"}
        for a_, col, t in zip(axs, ["car_pre", "car_0_1", "car_post"],
                              ["영상 전 [−20,−1]", "직후 [0,+1]", "이후 [+2,+20]"]):
            a_.scatter(ev["tone"], ev[col] * 100, c=ev["stock"].map(cmap), s=22)
            e = ev[["tone", col]].dropna()
            if len(e) > 2:
                z = np.polyfit(e["tone"], e[col] * 100, 1)
                xs = np.linspace(e["tone"].min(), e["tone"].max(), 10)
                a_.plot(xs, np.polyval(z, xs), color="#333", lw=1)
            a_.axhline(0, color="#999", lw=0.6)
            a_.set_title(t)
            a_.set_xlabel("FinBERT 톤(종목 언급 문장 평균)")
        axs[0].set_ylabel("누적 비정상수익률 CAR (%)")
        fig.suptitle("종목 이벤트 스터디: 삼성전자(파랑)·SK하이닉스(빨강)")
        fig.tight_layout()
        fig.savefig(out / "fig4_event.png", dpi=150)
        plt.close(fig)
