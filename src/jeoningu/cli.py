"""명령줄 진입점.  python -m jeoningu <명령>   (또는 pip install -e . 후 jeoningu <명령>)

단계:  collect, prices(Yahoo 수익률) → preprocess → mentions → tone → analyze → report   (한 번에: all)
점검:  demo (합성 데이터), label-sample / validate (사람 라벨 검증), pilot (영상 단위 일별 파일럿), pilot-stock (종목-발언 단위)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .config import Config, load_config


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig")


def _write(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"저장: {path} ({len(df):,}행)")


# ------------------------------------------------------------------ 단계별 함수


def cmd_collect(cfg: Config, args) -> None:
    from .collect import collect_channel, resolve_api_key

    c = cfg["collect"]
    key = resolve_api_key(key_file=args.key_file)
    collect_channel(
        cfg["channel"]["id"], key, cfg.path("raw_videos"), c["start_date"], c["end_date"],
        max_videos=args.max_videos if args.max_videos is not None else c["max_videos"],
        languages=c["transcript_languages"], sleep_seconds=c["sleep_seconds"],
        checkpoint_every=c["checkpoint_every"], max_retries=c["max_retries"])


def _load_videos(cfg: Config, path: str | None) -> pd.DataFrame:
    return _read(Path(path) if path else cfg.path("raw_videos"))


def cmd_import_transcripts(cfg: Config, args) -> None:
    """외부에서 받은 자막 CSV(video_id, published_kst, title, url, status, transcript_ko)를 수집 표에 합칩니다.

    - 이미 있는 영상: 자막이 비었거나 --overwrite 면 새 자막으로 채우고 transcript_status 를 success 로 바꿉니다.
    - 없는 영상: 새 행으로 추가합니다(published_at 은 한국 시간을 UTC 로 바꿔 넣습니다).
    """
    src = _read(Path(args.file))
    src = src[(src["status"] == "ok") & src["transcript_ko"].notna()]
    path = Path(args.videos) if args.videos else cfg.path("raw_videos")
    videos = _read(path) if path.exists() else pd.DataFrame(columns=["video_id"])
    videos = videos.set_index("video_id")
    n_new = n_fill = 0
    for r in src.itertuples(index=False):
        if r.video_id in videos.index:
            old = videos.at[r.video_id, "transcript"] if "transcript" in videos else None
            if args.overwrite or not isinstance(old, str) or not old.strip():
                videos.at[r.video_id, "transcript"] = r.transcript_ko
                videos.at[r.video_id, "transcript_status"] = "success"
                videos.at[r.video_id, "transcript_language"] = "ko"
                n_fill += 1
        else:
            videos.loc[r.video_id, ["title", "published_at", "url", "playlist_id", "transcript",
                                    "transcript_status", "transcript_language"]] = [
                r.title, pd.Timestamp(r.published_kst).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
                r.url, r.playlist_id, r.transcript_ko, "success", "ko"]
            n_new += 1
    videos = videos.reset_index()
    print(f"자막 채움 {n_fill}편, 새 영상 {n_new}편 → 자막 있는 영상 {int((videos['transcript_status'] == 'success').sum())}편")
    _write(videos, path)


def cmd_preprocess(cfg: Config, args) -> None:
    from .text.clean import build_sentence_table

    videos = _load_videos(cfg, args.videos)
    sentences = build_sentence_table(videos)
    n_guest = sentences.drop_duplicates("video_id")["guest"].sum()
    print(f"영상 {sentences['video_id'].nunique()}편 (게스트 영상 {int(n_guest)}편), 문장 {len(sentences):,}개")
    _write(sentences, cfg.path("sentences"))


def cmd_opinions(cfg: Config, args) -> None:
    from .text.opinion import extract_opinions, summarize

    sentences = _read(cfg.path("sentences"))
    videos = _load_videos(cfg, args.videos)
    ops = extract_opinions(sentences, videos)
    summ = summarize(ops, sentences)
    out = Path(args.out)
    _write(ops, out / "opinion_sentences.csv")
    _write(summ, out / "opinion_summary.csv")
    with pd.ExcelWriter(out / "opinion_sentences.xlsx") as xw:
        summ.to_excel(xw, sheet_name="영상별 요약", index=False)
        ops.to_excel(xw, sheet_name="견해 문장", index=False)
    print(f"영상 {ops['video_id'].nunique()}편, 견해 문장 {len(ops):,}개 (전체의 {len(ops) / len(sentences):.1%})")


def cmd_mentions(cfg: Config, args) -> None:
    from .pipeline import make_mentions
    from .returns.data import load_universe

    videos = _load_videos(cfg, args.videos)
    universe = load_universe(cfg.path("universe"))
    print(f"종목 사전: {len(universe)}개 종목 ({cfg.path('universe')})")
    mentions = make_mentions(videos, universe, cfg)
    print(mentions.groupby(["target_type", mentions["guest"]]).size().to_string())
    _write(mentions, cfg.path("mentions"))


def cmd_prices(cfg: Config, args) -> None:
    """Yahoo Finance 에서 종목과 코스피 지수의 일별 가격을 받아 월 수익률 CSV 로 저장합니다."""
    from .months import month_str_to_ym
    from .returns.data import (build_returns_table, date_window, download_daily, load_universe,
                               save_csv, to_monthly)

    universe = load_universe(cfg.path("universe"))
    rcfg = cfg["returns"]
    start, end = date_window(month_str_to_ym(cfg["sample"]["start_month"]),
                             month_str_to_ym(cfg["sample"]["end_month"]))
    tickers = universe["code"].tolist()
    if args.max_tickers:
        tickers = tickers[:args.max_tickers]
    market = rcfg["market_ticker"]
    print(f"다운로드: 종목 {len(tickers)}개 + 시장({market}), 기간 {start} ~ {end}")
    daily, failed = download_daily(tickers + [market], start, end,
                                   sleep_seconds=float(rcfg["sleep_seconds"]),
                                   retries=int(rcfg["max_retries"]))
    if market not in daily:
        raise RuntimeError(f"시장 지수({market}) 를 받지 못했습니다. 잠시 후 다시 시도하세요.")
    market_df = to_monthly(daily.pop(market))
    returns = build_returns_table(daily)
    _write(returns, cfg.path("returns_monthly"))
    _write(market_df[["ym", "ret"]], cfg.path("market_monthly"))
    ok = returns["code"].nunique() if len(returns) else 0
    print(f"성공 {ok}개, 실패 {len(failed)}개" + (f": {', '.join(failed)}" if failed else ""))
    # 액면분할·분할상장 등을 Yahoo 가 제대로 반영하지 않으면 월 수익률이 비정상적으로 크게 나옵니다.
    odd = returns[returns["ret"].abs() > 0.4]
    if len(odd):
        print(f"주의: 월 수익률 절댓값이 40% 를 넘는 달 {len(odd)}개(액면분할·분할 미반영 가능성). 확인하세요:")
        print(odd.head(10)[["code", "ym", "ret"]].to_string(index=False))
    if not cfg.has_path("rf_monthly"):
        print(f"무위험수익률 파일이 없어서 연 {rcfg['rf_annual']:.2%} 상수를 씁니다(config 의 returns.rf_annual).")


def cmd_tone(cfg: Config, args) -> None:
    from .pipeline import score

    mentions = _read(cfg.path("mentions"))
    scored = score(mentions, cfg, method=args.method)
    _write(scored, cfg.path("scored"))


def _load_returns(cfg: Config):
    from .returns.data import load_panel

    return load_panel(cfg)


def cmd_analyze(cfg: Config, args):
    from .analysis.run import run_analysis
    from .report import write_report

    scored = _read(cfg.path("scored"))
    method = args.method or cfg["tone"]["method"]
    panel, ff = _load_returns(cfg)
    res = run_analysis(scored, panel, ff, sample_cfg=cfg["sample"], tone_method=method,
                       mentions_cfg=cfg["mentions"], analysis_cfg=cfg["analysis"])
    path = write_report(res, cfg.path("outputs"), ff=ff, meaningful=cfg["analysis"]["meaningful_alpha"])
    for k, d in res.decisions.items():
        print(f"{k}: {d.label} — {d.reason}")
    print(f"보고서: {path}")


def cmd_all(cfg: Config, args) -> None:
    cmd_preprocess(cfg, args)
    cmd_mentions(cfg, args)
    cmd_tone(cfg, args)
    cmd_analyze(cfg, args)


def cmd_demo(cfg: Config, args) -> None:
    from .demo import run_demo

    res = run_demo(args.out, args.planted_alpha, args.planted_market, args.seed, cfg)
    for k, d in res.decisions.items():
        print(f"{k}: {d.label} — {d.reason}")
    if len(res.alpha):
        print(res.alpha[["portfolio", "alpha", "t_alpha", "p_alpha", "n"]].to_string(index=False))
    print(f"보고서: {Path(args.out) / 'report.md'}")


def _finbert(cfg: Config, sentences: pd.DataFrame) -> pd.DataFrame:
    """시장·종목 언급 문장만 FinBERT 로 점수화합니다(캐시 재사용). 나머지 문장은 빈칸입니다."""
    from .analysis.pilot import MARKET_RE, finbert_sentence_scores
    from .analysis.stock_level import stock_patterns

    text = sentences["sentence"].astype(str)
    mask = text.str.contains(MARKET_RE)
    for _, (_, pat) in stock_patterns(pd.read_csv(cfg.root / "config/universe.csv")).items():
        mask |= text.str.contains(pat)
    fb = finbert_sentence_scores(sentences, cache_path=cfg.root / "data/interim/finbert_sentences.csv", only=mask)
    fb.loc[~mask.to_numpy(), ["negative", "neutral", "positive"]] = np.nan  # 모든 영상에 같은 기준을 적용
    return fb


def cmd_pilot(cfg: Config, args) -> None:
    import json

    from .analysis.pilot import EVENT_STOCKS, MARKET_TICKER, finbert_sentence_scores, run_pilot
    from .returns.data import download_daily

    videos = _load_videos(cfg, args.videos)
    sentences = _read(cfg.path("sentences"))
    stance = _read(Path(args.stance))
    finbert = _finbert(cfg, sentences)

    # 시장모형 추정(사건 전 120거래일)을 위해 첫 영상보다 약 250일 앞에서부터 받습니다.
    pub = pd.to_datetime(videos["published_at"], utc=True)
    start = (pub.min() - pd.Timedelta(days=250)).strftime("%Y-%m-%d")
    end = (pd.Timestamp.now() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    daily, failed = download_daily([MARKET_TICKER, *EVENT_STOCKS], start, end)
    if MARKET_TICKER in failed:
        raise RuntimeError("코스피 지수(^KS11) 가격을 받지 못했습니다. 인터넷 연결을 확인하세요.")
    prices = pd.DataFrame({t: d["Close"] for t, d in daily.items()})
    prices.index = pd.DatetimeIndex(prices.index).tz_localize(None).normalize()
    res = run_pilot(videos, sentences, stance, prices, args.out, finbert)
    print(json.dumps({k: res[k] for k in ["n_main", "period", "leadlag_corr", "direction_fwd5", "weekly"]},
                     ensure_ascii=False, indent=1, default=str))
    print(f"결과: {Path(args.out)}")


# 사례 분석 대상(영상, 종목): 상승 전망을 낸 대표 사례
STOCK_CASES = [("4A85vVs_-nc", "000660.KS"), ("RCKfTBlfOXk", "005930.KS"), ("LyFvZgS3zsA", "000660.KS"),
               ("gZ_gqNms9JQ", "000660.KS"), ("gkleSMwnyjw", "000660.KS"), ("HRs6rImaAcA", "005930.KS")]


def cmd_pilot_stock(cfg: Config, args) -> None:
    import json

    from .analysis.pilot import MARKET_TICKER, finbert_sentence_scores, video_tone_table
    from .analysis.stock_level import KOSDAQ_TICKER, run_stock_level, stock_mentions, stock_patterns
    from .returns.data import download_daily

    videos = _load_videos(cfg, args.videos)
    videos = videos[videos["transcript_status"] == "success"].drop(columns=["transcript", "description"],
                                                                     errors="ignore")
    vstance = _read(Path(args.video_stance))
    videos = videos.merge(vstance[["video_id", "guest"]], on="video_id", how="left")
    stance = _read(Path(args.stance))
    sentences = _read(cfg.path("sentences"))
    finbert = _finbert(cfg, sentences)
    _, scored = video_tone_table(sentences, finbert)
    universe = pd.read_csv(cfg.root / "config/universe.csv")
    mentions = stock_mentions(scored, stock_patterns(universe))

    codes = sorted(set(stance.loc[stance["stance"].notna(), "code"]) | set(mentions["code"]))
    pub = pd.to_datetime(videos["published_at"], utc=True)
    start = (pub.min() - pd.Timedelta(days=250)).strftime("%Y-%m-%d")
    end = (pd.Timestamp.now() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    daily, failed = download_daily([MARKET_TICKER, KOSDAQ_TICKER, *codes], start, end)
    if MARKET_TICKER in failed:
        raise RuntimeError("코스피 지수(^KS11) 가격을 받지 못했습니다. 인터넷 연결을 확인하세요.")
    prices = pd.DataFrame({t: d["Close"] for t, d in daily.items()})
    prices.index = pd.DatetimeIndex(prices.index).tz_localize(None).normalize()
    res = run_stock_level(stance, videos, prices, args.out, mentions=mentions, cases=STOCK_CASES)
    print(json.dumps({k: res[k] for k in ["n_pairs", "n_with_stance", "by_stock", "stance_counts", "runup"]},
                     ensure_ascii=False, indent=1, default=str))
    for k, rows in res["horizon"].items():
        print(f"\n[{k}]")
        print(pd.DataFrame(rows).to_string(index=False))
    print(f"결과: {Path(args.out)}")


def _load_ohlc(cfg: Config, videos: pd.DataFrame, codes, refresh: bool = False) -> dict:
    """일별 OHLC(코스피·코스닥·종목). data/interim/ohlc_daily.csv 에 캐시합니다."""
    cache = cfg.root / "data/interim/ohlc_daily.csv"
    tickers = sorted({"^KS11", "^KQ11", *codes})
    if cache.exists() and not refresh:
        raw = pd.read_csv(cache, parse_dates=["Date"])
    else:
        import yfinance as yf

        pub = pd.to_datetime(videos["published_at"], utc=True)
        start = (pub.min() - pd.Timedelta(days=120)).strftime("%Y-%m-%d")
        end = (pd.Timestamp.now() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
        parts = []
        for tic in tickers:
            h = yf.Ticker(tic).history(start=start, end=end, auto_adjust=True)[["Open", "High", "Low", "Close"]]
            h.index = pd.DatetimeIndex(h.index).tz_localize(None).normalize()
            parts.append(h.rename_axis("Date").reset_index().assign(ticker=tic))
        raw = pd.concat(parts)
        _write(raw, cache)
    return {t: g.set_index("Date")[["Open", "High", "Low", "Close"]].sort_index() for t, g in raw.groupby("ticker")}


def cmd_osc_text(cfg: Config, args) -> None:
    """발언 시점·텍스트 데이터 ↔ 과매수·과매도 지표. pilot, pilot-stock, opinions 결과를 읽습니다."""
    import json

    from .analysis.osc_text import run_osc_text

    videos = _load_videos(cfg, args.videos)
    videos = videos[videos["transcript_status"] == "success"].drop(columns=["transcript", "description"],
                                                                     errors="ignore")
    scores = _read(Path(args.scores))
    opinions = _read(Path(args.opinions)) if Path(args.opinions).exists() else None
    stock = _read(Path(args.stock_obs)) if Path(args.stock_obs).exists() else None
    codes = stock["code"].dropna().unique() if stock is not None else []
    ohlc = _load_ohlc(cfg, videos, codes, args.refresh)
    if stock is not None:
        stock = stock[stock["code"].isin(ohlc)]
    res = run_osc_text(videos, scores, opinions, stock, ohlc, args.out)
    with open(Path(args.out) / "osc_text_results.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print(pd.DataFrame(res["upload"]["states"]).to_string(index=False))
    print(pd.DataFrame(res["upload"]["levels"]).to_string(index=False))
    print(res["upload"]["weekly"])
    print(f"결과: {Path(args.out)}")


def cmd_pilot_osc(cfg: Config, args) -> None:
    """과매수·과매도 지표 기준 분석. OHLC 는 data/interim/ohlc_daily.csv 에 캐시합니다."""
    import json

    from .analysis.oscillators import run_oscillator

    videos = _load_videos(cfg, args.videos)
    videos = videos[videos["transcript_status"] == "success"].drop(columns=["transcript", "description"],
                                                                     errors="ignore")
    mstance, sstance = _read(Path(args.stance)), _read(Path(args.stock_stance))
    ohlc = _load_ohlc(cfg, videos, sstance.loc[sstance["stance"].notna(), "code"], args.refresh)
    res = run_oscillator(mstance, sstance, videos, ohlc, args.out)
    with open(Path(args.out) / "osc_results.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for name in ("market", "stock"):
        print(name, json.dumps(res[name]["timing"], ensure_ascii=False))
    print(f"결과: {Path(args.out)}")


def cmd_label_sample(cfg: Config, args) -> None:
    from .analysis.validation import make_label_sample

    scored = _read(cfg.path("scored"))
    make_label_sample(scored, n=args.n, seed=args.seed, out_path=cfg.path("labels"))
    print(f"라벨링 표 저장: {cfg.path('labels')} — label_a, label_b 열에 −2~+2 를 채우세요.")


def cmd_validate(cfg: Config, args) -> None:
    from .analysis.validation import compare_to_human

    scored = _read(cfg.path("scored"))
    labels = _read(cfg.path("labels"))
    col = "llm_sentiment" if "llm_sentiment" in scored else "pos"
    if col == "pos":
        scored["pos_net"] = scored["pos"] - scored["neg"]
        col = "pos_net"
    for k, v in compare_to_human(scored, labels, model_col=col).items():
        print(f"{k}: {v}")


# ------------------------------------------------------------------ 파서


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="jeoningu", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="설정 파일 경로(기본: config/config.toml)")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("collect", help="유튜브 영상과 자막 수집(YOUTUBE_API_KEY 필요)")
    s.add_argument("--key-file", help="API 키가 든 텍스트 파일(없으면 환경변수 사용)")
    s.add_argument("--max-videos", type=int, help="시험용으로 개수 제한")
    s.set_defaults(fn=cmd_collect)

    s = sub.add_parser("prices", help="Yahoo Finance 에서 월 수익률 받기(config/universe.csv 의 종목, 네트워크 필요)")
    s.add_argument("--max-tickers", type=int, help="시험용으로 종목 수 제한")
    s.set_defaults(fn=cmd_prices)

    for name, fn, h in [("preprocess", cmd_preprocess, "자막 정리와 문장 분리"),
                        ("mentions", cmd_mentions, "종목·시장 언급 문장 추출(config/universe.csv 의 종목명 사용)"),
                        ("all", cmd_all, "preprocess → mentions → tone → analyze")]:
        s = sub.add_parser(name, help=h)
        s.add_argument("--videos", help="수집 결과 CSV(기본: paths.raw_videos)")
        s.add_argument("--method", choices=["dictionary", "llm"], help="톤 방법(all 에서만 사용)")
        s.set_defaults(fn=fn)

    s = sub.add_parser("import-transcripts", help="외부 자막 CSV(transcript_ko 열)를 수집 표에 합치기")
    s.add_argument("file", help="video_id, published_kst, title, url, status, transcript_ko 열이 있는 CSV")
    s.add_argument("--videos", help="합칠 수집 표(기본: paths.raw_videos)")
    s.add_argument("--overwrite", action="store_true", help="이미 자막이 있는 영상도 새 자막으로 덮어쓰기")
    s.set_defaults(fn=cmd_import_transcripts)

    s = sub.add_parser("opinions", help="영상별 개인 견해 문장 추출(규칙 기반, preprocess 결과 필요)")
    s.add_argument("--videos", help="수집 결과 CSV(기본: paths.raw_videos)")
    s.add_argument("--out", default="outputs/opinions")
    s.set_defaults(fn=cmd_opinions)

    s = sub.add_parser("tone", help="언급 문장 톤 점수화")
    s.add_argument("--method", choices=["dictionary", "llm"], help="기본: config tone.method")
    s.set_defaults(fn=cmd_tone)

    s = sub.add_parser("analyze", help="H1·H2 분석과 보고서 생성(prices 로 받은 수익률 필요)")
    s.add_argument("--method", choices=["dictionary", "llm"])
    s.set_defaults(fn=cmd_analyze)

    s = sub.add_parser("demo", help="합성 데이터로 전체 파이프라인 점검")
    s.add_argument("--out", default="demo_outputs")
    s.add_argument("--planted-alpha", type=float, default=0.0, help="심어 둘 H−L 알파(예: -0.03)")
    s.add_argument("--planted-market", type=float, default=0.0, help="심어 둘 시장 효과(톤 부호당)")
    s.add_argument("--seed", type=int, default=0)
    s.set_defaults(fn=cmd_demo)

    s = sub.add_parser("pilot", help="영상 단위 파일럿: 영상별 전망 vs 코스피·종목 일별 수익률(FinBERT, 네트워크 필요)")
    s.add_argument("--videos", help="수집 결과 CSV(기본: paths.raw_videos)")
    s.add_argument("--stance", default="pilot/llm_stance.csv", help="영상별 전망 점수 CSV(video_id, stance, guest)")
    s.add_argument("--out", default="outputs/pilot")
    s.set_defaults(fn=cmd_pilot)

    s = sub.add_parser("pilot-stock", help="종목-발언 단위 파일럿: 종목별 전망 vs 그 종목의 기간별 수익률(네트워크 필요)")
    s.add_argument("--videos", help="수집 결과 CSV(기본: 설정의 videos 경로)")
    s.add_argument("--stance", default="pilot/llm_stance_stock.csv",
                   help="종목-영상별 전망 CSV(code, name, video_id, stance)")
    s.add_argument("--video-stance", default="pilot/llm_stance.csv", help="게스트 여부(guest)를 읽을 영상별 CSV")
    s.add_argument("--out", default="outputs/pilot_stock")
    s.set_defaults(fn=cmd_pilot_stock)

    s = sub.add_parser("pilot-osc", help="과매수·과매도 지표(RSI·스토캐스틱·%%B·이격도) 기준 파일럿(네트워크 필요)")
    s.add_argument("--videos", help="수집 결과 CSV(기본: paths.raw_videos)")
    s.add_argument("--stance", default="pilot/llm_stance.csv")
    s.add_argument("--stock-stance", default="pilot/llm_stance_stock.csv")
    s.add_argument("--out", default="outputs/pilot_osc")
    s.add_argument("--refresh", action="store_true", help="캐시를 무시하고 가격을 다시 받기")
    s.set_defaults(fn=cmd_pilot_osc)

    s = sub.add_parser("osc-text", help="발언 시점·텍스트(톤·견해 문장)를 과매수·과매도 지표와 비교")
    s.add_argument("--videos", help="수집 결과 CSV(기본: paths.raw_videos)")
    s.add_argument("--scores", default="outputs/pilot/video_scores.csv", help="pilot 의 영상별 점수")
    s.add_argument("--opinions", default="outputs/opinions/opinion_summary.csv", help="opinions 의 영상별 요약")
    s.add_argument("--stock-obs", default="outputs/pilot_stock/stock_observations.csv", help="pilot-stock 관측치")
    s.add_argument("--out", default="outputs/osc_text")
    s.add_argument("--refresh", action="store_true", help="캐시를 무시하고 가격을 다시 받기")
    s.set_defaults(fn=cmd_osc_text)

    s = sub.add_parser("label-sample", help="사람 라벨링용 문장 표본 만들기")
    s.add_argument("--n", type=int, default=100)
    s.add_argument("--seed", type=int, default=0)
    s.set_defaults(fn=cmd_label_sample)

    s = sub.add_parser("validate", help="모델 점수와 사람 라벨의 일치도")
    s.set_defaults(fn=cmd_validate)
    return p


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):   # 윈도우 콘솔(cp949)에서도 한글·기호가 깨지거나 죽지 않게
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    args = build_parser().parse_args(argv)
    cfg = load_config(args.config)
    try:
        args.fn(cfg, args)
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
