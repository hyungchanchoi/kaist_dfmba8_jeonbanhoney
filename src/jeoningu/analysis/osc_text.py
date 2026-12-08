"""발언 시점과 텍스트 데이터를 과매수·과매도 지표와 비교합니다.

oscillators.py 가 'LLM 전망 점수 ↔ 지표'를 봤다면, 여기서는 세 가지를 더 봅니다.

  A. 발언 시점(업로드 타이밍)
     영상은 과매수·과매도 구간에 더 자주 올라오는가? 업로드 직전 거래일의 코스피 상태 분포를
     같은 기간 전체 거래일의 분포와 비교합니다(카이제곱 적합도, 순환이동 placebo).
     업로드 날짜를 통째로 k 거래일 밀어도 같은 결과가 나오는지 보는 순환이동 검정은
     영상이 몰려 올라오는 시기(군집)를 보존합니다.

  B. 텍스트 데이터
     LLM 전망 외에 FinBERT 톤(시장 문장·전체 문장), 감성 사전 톤, 견해 문장 비중(전체·예측·권유경고)이
     발언 시점 지표와 어떤 관계인지(Spearman, 순열 p) 봅니다. 종목은 FinBERT 종목 톤과
     그 종목의 지표를 비교합니다.

  C. 구간 안에서의 전망
     같은 과매수(과매도) 구간 안에서 낙관 발언 뒤와 비관 발언 뒤 수익률이 다른가?
     과매수·과매도 기계적 역발상 규칙(과매수 → 매도, 과매도 → 매수)과 전망을 따르는/거꾸로 하는
     규칙의 방향 적중률도 같은 관측치에서 비교합니다.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

from .oscillators import INDICATORS, LABELS, _perm_corr, build_obs, indicator_table, state
from .pilot import MARKET_TICKER, event_day_index

STATES = ["과매도", "중립", "과매수"]
TEXT_LABELS = {
    "stance": "LLM 전망",
    "finbert_mkt": "FinBERT 톤(시장 문장)",
    "finbert_all": "FinBERT 톤(전체 문장)",
    "dict_mkt": "사전 톤(시장 문장)",
    "dict_all": "사전 톤(전체 문장)",
    "opinion_share": "견해 문장 비중(%)",
    "predict_share": "예측 문장 비중(%)",
    "warn_share": "권유·경고 문장 비중(%)",
}


# ------------------------------------------------------------------ A. 업로드 타이밍


def day_states(ohlc: pd.DataFrame) -> pd.DataFrame:
    """거래일별 지표와 상태(과매도·중립·과매수)."""
    t = indicator_table(ohlc)
    for k in INDICATORS:
        t[f"state_{k}"] = [state(v, k) for v in t[k]]
    return t


def upload_positions(videos: pd.DataFrame, days: pd.DatetimeIndex) -> np.ndarray:
    """각 영상의 '발언 시점 지표' 위치(t0 − 1)."""
    pos = [event_day_index(pd.Timestamp(p), days) - 1 for p in videos["published_at"]]
    return np.array([p for p in pos if 0 <= p < len(days) - 1])


def upload_timing(videos: pd.DataFrame, ohlc: pd.DataFrame, n_shift_min: int = 20) -> dict:
    """업로드 직전 거래일의 상태 분포 vs 같은 기간 전체 거래일 분포."""
    days = pd.DatetimeIndex(ohlc.index)
    tab = day_states(ohlc)
    pos = upload_positions(videos, days)
    lo, hi = pos.min(), pos.max()
    base = tab.iloc[lo:hi + 1]
    rows, shift_rows = [], []
    for k in INDICATORS:
        col = f"state_{k}"
        valid = base[col] != ""
        p_base = base.loc[valid, col].value_counts(normalize=True).reindex(STATES).fillna(0)
        obs = tab[col].iloc[pos]
        obs = obs[obs != ""]
        cnt = obs.value_counts().reindex(STATES).fillna(0)
        exp = p_base * cnt.sum()
        chi = sps.chisquare(cnt.to_numpy(), exp.to_numpy())
        rows.append({"indicator": k, "label": LABELS[k],
                     **{f"base_{s}": round(p_base[s] * 100, 1) for s in STATES},
                     **{f"video_{s}": round(cnt[s] / cnt.sum() * 100, 1) for s in STATES},
                     **{f"n_{s}": int(cnt[s]) for s in STATES},
                     "chi2": round(float(chi.statistic), 2), "p_chi2": round(float(chi.pvalue), 3),
                     "n_videos": int(cnt.sum()), "n_days": int(valid.sum())})
    # 연속값: 업로드 시점 평균 vs 전체 평균, 순환이동 placebo(업로드 날짜 전체를 k 거래일 이동)
    span = hi - lo + 1
    for k in INDICATORS + ["osc"]:
        v = tab[k].to_numpy()
        m_obs = np.nanmean(v[pos])
        m_base = np.nanmean(v[lo:hi + 1])
        sh = []
        for s in range(n_shift_min, span - n_shift_min):
            q = lo + (pos - lo + s) % span
            sh.append(np.nanmean(v[q]) - m_base)
        sh = np.array(sh)
        d = m_obs - m_base
        shift_rows.append({"indicator": k, "label": LABELS[k], "mean_upload": round(m_obs, 3),
                           "mean_all_days": round(m_base, 3), "diff": round(d, 3),
                           "p_circular": round(float((np.abs(sh) >= abs(d)).mean()), 3), "n_shifts": len(sh)})
    # 주별 업로드 수 vs 주 평균 과열지수
    wk = pd.Series(1, index=days[pos + 1]).groupby(pd.Grouper(freq="W")).sum()
    wosc = tab["osc"].iloc[lo:hi + 1].groupby(pd.Grouper(freq="W")).mean()
    w = pd.concat([wk.rename("n"), wosc.rename("osc")], axis=1).dropna()
    w["n"] = w["n"].fillna(0)
    r, p = _perm_corr(w["osc"], w["n"], n_perm=3000)
    wosc_abs = w["osc"].abs()
    r2, p2 = _perm_corr(wosc_abs, w["n"], n_perm=3000)
    return {"states": pd.DataFrame(rows), "levels": pd.DataFrame(shift_rows),
            "weekly": {"n_weeks": len(w), "spearman_osc": round(r, 3), "p_osc": round(p, 3),
                       "spearman_abs_osc": round(r2, 3), "p_abs_osc": round(p2, 3)},
            "positions": pos, "range": (lo, hi)}


# ------------------------------------------------------------------ B. 텍스트 ↔ 지표


def text_measures(scores: pd.DataFrame, opinions: pd.DataFrame | None) -> pd.DataFrame:
    keep = ["video_id", "guest", "stance", "finbert_mkt", "finbert_all", "dict_mkt", "dict_all"]
    d = scores[[c for c in keep if c in scores.columns]].copy()
    if opinions is not None and len(opinions):
        o = opinions.copy()
        n = o["n_sentences"].replace(0, np.nan)
        o["opinion_share"] = o["share_pct"]
        o["predict_share"] = 100 * o["예측"] / n
        o["warn_share"] = 100 * o["권유경고"] / n
        d = d.merge(o[["video_id", "opinion_share", "predict_share", "warn_share"]], on="video_id", how="left")
    return d


def text_osc_table(obs: pd.DataFrame, measures: list[str], n_perm: int = 3000) -> pd.DataFrame:
    rows = []
    for m in measures:
        if m not in obs.columns:
            continue
        for k in INDICATORS + ["osc"]:
            d = obs[[m, f"{k}_pre"]].dropna()
            if len(d) < 15:
                continue
            r, p = _perm_corr(d[m], d[f"{k}_pre"], n_perm=n_perm)
            rows.append({"measure": m, "measure_label": TEXT_LABELS.get(m, m), "indicator": k,
                         "indicator_label": LABELS[k], "spearman": round(r, 3), "p_perm": round(p, 3), "n": len(d)})
    return pd.DataFrame(rows)


def text_state_means(obs: pd.DataFrame, measures: list[str], key: str = "rsi") -> pd.DataFrame:
    """발언 시점 상태(과매도·중립·과매수)별 텍스트 측정치 평균과 Kruskal-Wallis p."""
    rows = []
    for m in measures:
        if m not in obs.columns:
            continue
        d = obs[[m, f"state_{key}"]].dropna()
        d = d[d[f"state_{key}"] != ""]
        g = [d.loc[d[f"state_{key}"] == s, m] for s in STATES]
        g_ok = [x for x in g if len(x) >= 3]
        p = sps.kruskal(*g_ok).pvalue if len(g_ok) >= 2 else np.nan
        rows.append({"measure": m, "measure_label": TEXT_LABELS.get(m, m),
                     **{f"mean_{s}": round(x.mean(), 3) if len(x) else np.nan for s, x in zip(STATES, g)},
                     **{f"n_{s}": len(x) for s, x in zip(STATES, g)}, "p_kruskal": round(float(p), 3)})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ C. 구간 안에서의 전망


def zone_returns(obs: pd.DataFrame, key: str = "rsi", h: str = "h5", signal: str = "stance") -> pd.DataFrame:
    """상태 × 전망 그룹별 이후 수익률 평균(%)과 n."""
    d = obs.dropna(subset=[f"ret_{h}", signal]).copy()
    d = d[d[f"state_{key}"] != ""]
    d["grp"] = np.sign(d[signal]).map({-1: "하락", 0: "중립", 1: "상승"})
    m = d.pivot_table(index=f"state_{key}", columns="grp", values=f"ret_{h}", aggfunc="mean") * 100
    n = d.pivot_table(index=f"state_{key}", columns="grp", values=f"ret_{h}", aggfunc="size")
    out = []
    for s in STATES:
        row = {"state": s}
        for g in ["상승", "중립", "하락"]:
            row[f"ret_{g}"] = round(m.loc[s, g], 2) if s in m.index and g in m.columns and pd.notna(m.loc[s, g]) else np.nan
            row[f"n_{g}"] = int(n.loc[s, g]) if s in n.index and g in n.columns and pd.notna(n.loc[s, g]) else 0
        sub = d[d[f"state_{key}"] == s]
        if sub[signal].nunique() > 1 and len(sub) >= 8:
            rr = sps.spearmanr(sub[signal], sub[f"ret_{h}"])
            row["spearman_in_zone"], row["p_in_zone"] = round(float(rr.statistic), 3), round(float(rr.pvalue), 3)
        else:
            row["spearman_in_zone"], row["p_in_zone"] = np.nan, np.nan
        row["ret_all"] = round(sub[f"ret_{h}"].mean() * 100, 2) if len(sub) else np.nan
        row["n_all"] = len(sub)
        out.append(row)
    return pd.DataFrame(out)


def rule_hit_rates(obs: pd.DataFrame, h: str = "h5") -> pd.DataFrame:
    """방향 적중률: 기계적 역발상 규칙(과매수 매도·과매도 매수) vs 전망 추종 vs 전망 역행."""
    d = obs.dropna(subset=[f"ret_{h}"]).copy()
    up = np.sign(d[f"ret_{h}"])
    rules = {}
    for k in INDICATORS:
        rules[f"{LABELS[k]} 역발상"] = d[f"state_{k}"].map({"과매수": -1, "과매도": 1, "중립": 0, "": 0})
    rules["과열지수 역발상(|z|≥1)"] = np.where(d["osc_pre"] >= 1, -1, np.where(d["osc_pre"] <= -1, 1, 0))
    rules["과열지수 추세(|z|≥1)"] = -rules["과열지수 역발상(|z|≥1)"]
    if "stance" in d:
        rules["전망 추종"] = np.sign(d["stance"]).fillna(0)
        rules["전망 역행(전반꿀)"] = -np.sign(d["stance"]).fillna(0)
    if "finbert" in d:
        rules["FinBERT 톤 역행"] = -np.sign(d["finbert"]).fillna(0)
    rows = []
    for name, sig in rules.items():
        sig = pd.Series(np.asarray(sig, float), index=d.index)
        act = sig != 0
        n = int(act.sum())
        if n < 5:
            continue
        hit = (sig[act] == up[act]).mean()
        # 우연 기대치: 신호 방향 비중 × 실제 방향 비중
        p_up = (up[act] > 0).mean()
        q_up = (sig[act] > 0).mean()
        chance = p_up * q_up + (1 - p_up) * (1 - q_up)
        bt = sps.binomtest(int((sig[act] == up[act]).sum()), n, chance)
        avg = (sig[act] * d.loc[act, f"ret_{h}"]).mean() * 100
        rows.append({"rule": name, "n_signals": n, "hit_rate": round(hit * 100, 1), "chance": round(chance * 100, 1),
                     "p_binom": round(float(bt.pvalue), 3), "mean_signed_ret_pct": round(avg, 2)})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ 실행


def run_osc_text(videos: pd.DataFrame, scores: pd.DataFrame, opinions: pd.DataFrame | None,
                 stock_obs: pd.DataFrame | None, ohlc: dict[str, pd.DataFrame], out_dir: str | Path,
                 make_figures: bool = True) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    days = pd.DatetimeIndex(ohlc[MARKET_TICKER].index)
    kospi = ohlc[MARKET_TICKER].reindex(days).ffill()
    res: dict = {}

    # A
    vids = videos[videos["video_id"].isin(scores["video_id"])]
    ut = upload_timing(vids, kospi)
    ut["states"].to_csv(out / "upload_states.csv", index=False, encoding="utf-8-sig")
    ut["levels"].to_csv(out / "upload_levels.csv", index=False, encoding="utf-8-sig")
    res["upload"] = {"states": ut["states"].to_dict("records"), "levels": ut["levels"].to_dict("records"),
                     "weekly": ut["weekly"], "n_videos": int(len(ut["positions"]))}

    # B (시장)
    tm = text_measures(scores, opinions)
    tm = tm[tm["guest"].fillna(0) == 0]
    mk = build_obs(tm, videos, ohlc)
    mk.to_csv(out / "market_text_obs.csv", index=False, encoding="utf-8-sig")
    measures = [m for m in TEXT_LABELS if m in mk.columns]
    tt = text_osc_table(mk, measures)
    sm = text_state_means(mk, measures)
    tt.to_csv(out / "market_text_osc.csv", index=False, encoding="utf-8-sig")
    sm.to_csv(out / "market_text_by_rsi_state.csv", index=False, encoding="utf-8-sig")
    res["market_text"] = {"n": len(mk), "corr": tt.to_dict("records"), "by_rsi_state": sm.to_dict("records")}

    # B (종목)
    st = None
    if stock_obs is not None and len(stock_obs):
        so = stock_obs[stock_obs["guest"].fillna(0) == 0] if "guest" in stock_obs else stock_obs
        so = so[["video_id", "code", "stance", "finbert_stock"]].rename(columns={"finbert_stock": "finbert"})
        st = build_obs(so, videos, ohlc, ticker_col="code")
        st.to_csv(out / "stock_text_obs.csv", index=False, encoding="utf-8-sig")
        stt = text_osc_table(st, ["stance", "finbert"])
        ssm = text_state_means(st, ["stance", "finbert"])
        stt.to_csv(out / "stock_text_osc.csv", index=False, encoding="utf-8-sig")
        ssm.to_csv(out / "stock_text_by_rsi_state.csv", index=False, encoding="utf-8-sig")
        res["stock_text"] = {"n": len(st), "corr": stt.to_dict("records"), "by_rsi_state": ssm.to_dict("records")}

    # C
    zr = {}
    for name, obs in [("market", mk), ("stock", st)]:
        if obs is None:
            continue
        d = obs.dropna(subset=["stance"])
        for h in ["h5", "h10"]:
            z = zone_returns(d, "rsi", h)
            z.to_csv(out / f"{name}_zone_returns_rsi_{h}.csv", index=False, encoding="utf-8-sig")
            zr[f"{name}_{h}"] = z.to_dict("records")
        hr = rule_hit_rates(d if name == "stock" else obs.assign(finbert=obs["finbert_mkt"]), "h5")
        hr.to_csv(out / f"{name}_rule_hits_h5.csv", index=False, encoding="utf-8-sig")
        res[f"{name}_rules_h5"] = hr.to_dict("records")
    res["zone_returns"] = zr

    if make_figures:
        _figures(out, ut, kospi, tt, mk, st)
    return res


# ------------------------------------------------------------------ 그림


def _figures(out: Path, ut: dict, kospi: pd.DataFrame, tt: pd.DataFrame, mk: pd.DataFrame,
             st: pd.DataFrame | None) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from .stock_level import _setup_font
    _setup_font()

    # 그림 A: 상태 분포 비교
    s = ut["states"]
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.6), sharey=True)
    colors = {"과매도": "#4a90d9", "중립": "#bdbdbd", "과매수": "#d9534f"}
    for ax, r in zip(axs, s.to_dict("records")):
        x = np.arange(2)
        bottom = np.zeros(2)
        for st_ in STATES:
            v = np.array([r[f"base_{st_}"], r[f"video_{st_}"]])
            ax.bar(x, v, bottom=bottom, color=colors[st_], width=0.6, label=st_)
            for i in range(2):
                if v[i] >= 6:
                    ax.text(x[i], bottom[i] + v[i] / 2, f"{v[i]:.0f}%", ha="center", va="center", fontsize=8)
            bottom += v
        ax.set_xticks(x, ["전체 거래일", "업로드 직전일"])
        ax.set_title(f"{r['label']}\nχ² p = {r['p_chi2']:.2f}", fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_ylabel("비중(%)")
    axs[-1].legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1, 1))
    fig.suptitle("발언 시점: 영상은 과매수·과매도 구간에 더 자주 올라오는가? (코스피)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(out / "fig_ot1_upload_states.png", dpi=150)
    plt.close(fig)

    # 그림 B: 텍스트 측정치 × 지표 상관 히트맵
    pv = tt.pivot(index="measure_label", columns="indicator_label", values="spearman")
    pp = tt.pivot(index="measure_label", columns="indicator_label", values="p_perm")
    order_r = [TEXT_LABELS[m] for m in TEXT_LABELS if TEXT_LABELS[m] in pv.index]
    order_c = [LABELS[k] for k in INDICATORS + ["osc"]]
    pv, pp = pv.reindex(index=order_r, columns=order_c), pp.reindex(index=order_r, columns=order_c)
    fig, ax = plt.subplots(figsize=(8.4, 0.5 * len(pv) + 1.6))
    im = ax.imshow(pv.to_numpy(), cmap="RdBu_r", vmin=-0.4, vmax=0.4, aspect="auto")
    for i in range(pv.shape[0]):
        for j in range(pv.shape[1]):
            v, p = pv.iat[i, j], pp.iat[i, j]
            if pd.notna(v):
                star = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""
                ax.text(j, i, f"{v:+.2f}{star}", ha="center", va="center", fontsize=8.5)
    ax.set_xticks(range(len(order_c)), order_c, fontsize=9)
    ax.set_yticks(range(len(order_r)), order_r, fontsize=9)
    ax.set_title("텍스트 측정치와 발언 직전 코스피 과매수·과매도 지표의 Spearman 상관\n(* p<.05, ** p<.01, *** p<.001, 순열 검정)",
                 loc="left", fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    fig.savefig(out / "fig_ot2_text_osc_heatmap.png", dpi=150)
    plt.close(fig)

    # 그림 C: RSI 구간 × 전망 그룹별 이후 5일 수익률
    panels = [("시장(코스피)", mk.dropna(subset=["stance"]))]
    if st is not None:
        panels.append(("종목", st.dropna(subset=["stance"])))
    fig, axs = plt.subplots(1, len(panels), figsize=(5.6 * len(panels), 3.8))
    axs = np.atleast_1d(axs)
    gcol = {"상승": "#2166ac", "중립": "#9e9e9e", "하락": "#b2182b"}
    for ax, (ttl, d) in zip(axs, panels):
        z = zone_returns(d, "rsi", "h5")
        x = np.arange(3)
        for i, g in enumerate(["상승", "중립", "하락"]):
            ax.bar(x + (i - 1) * 0.26, z[f"ret_{g}"], width=0.26, color=gcol[g], label=f"{g} 전망")
            for xi, (v, n) in enumerate(zip(z[f"ret_{g}"], z[f"n_{g}"])):
                if pd.notna(v):
                    ax.text(xi + (i - 1) * 0.26, v + (0.15 if v >= 0 else -0.15), f"n={n}", ha="center",
                            va="bottom" if v >= 0 else "top", fontsize=7)
        ax.axhline(0, color="#555", lw=0.8)
        ax.set_xticks(x, [f"{s}\n(RSI {'≤30' if s == '과매도' else '≥70' if s == '과매수' else '30~70'})" for s in STATES])
        ax.set_ylabel("다음 5거래일 수익률 평균(%)")
        ax.set_title(f"{ttl}: 발언 시점 RSI 구간 × 전망", loc="left", fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(out / "fig_ot3_zone_returns.png", dpi=150)
    plt.close(fig)

    # 그림 D: 코스피 RSI 와 업로드 밀도
    lo, hi = ut["range"]
    tab = indicator_table(kospi).iloc[lo:hi + 1]
    pos = ut["positions"]
    idx = pd.DatetimeIndex(kospi.index)[pos]
    fig, ax = plt.subplots(figsize=(12, 3.4))
    ax.plot(tab.index, tab["rsi"], color="#444", lw=1)
    ax.axhspan(70, 100, color="#fde0dd", lw=0)
    ax.axhspan(0, 30, color="#deebf7", lw=0)
    ax2 = ax.twinx()
    wk = pd.Series(1, index=idx).groupby(pd.Grouper(freq="W")).sum()
    ax2.bar(wk.index, wk.values, width=5, color="#f0a500", alpha=0.55)
    ax2.set_ylabel("주별 영상 수", color="#b07800")
    ax.set_ylim(0, 100)
    ax.set_ylabel("코스피 RSI(14)")
    ax.set_title("코스피 RSI와 주별 업로드 수", loc="left", fontsize=10)
    ax.spines[["top"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "fig_ot4_rsi_uploads.png", dpi=150)
    plt.close(fig)
