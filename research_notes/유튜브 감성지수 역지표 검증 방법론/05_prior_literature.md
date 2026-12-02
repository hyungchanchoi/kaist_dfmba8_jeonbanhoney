# 선행연구: 금융 미디어 인물, 소셜미디어, 핀플루언서의 수익률 예측력과 역지표(contrarian) 증거

> 작성일 2026-12-02. 표기 규칙
> - **[검증]**: 이번 조사에서 검색 결과(초록, 서지 DB, 저자 페이지, 보도)로 서지와 핵심 결과를 확인함
> - **[부분검증]**: 서지는 확인했으나 세부 수치나 방법은 2차 요약 또는 학습지식에 의존함
> - **[미검증]**: 학습지식(기억)에만 근거함. 인용 전 원문 확인 필요
> - 조사 환경 제약: 세션 네트워크에서 core.ac.uk, sfi.ch, arxiv.org 원문 PDF 직접 열람이 차단되어 대부분 검색 스니펫과 서지 DB(RePEc/IDEAS)로 확인함. 원문 표의 수치는 별도 확인 권장.

---

## 1. Jim Cramer / Mad Money 연구와 Inverse Cramer ETF

### Takeaway
Cramer 추천은 방송 직후(익일 시가) 큰 양(+)의 비정상수익을 만들지만, 이는 주로 개인투자자 주목(attention) 충격에 따른 가격압력이며 이후 되돌림(reversal)이 일어나고 위험조정 장기성과는 시장과 비슷하거나 없다. 반면 "Cramer 반대로 하기"를 상품화한 SJIM ETF는 10개월 만에 -15%(S&P 500 +25%)로 청산되어, 단순 역추종 전략도 유효하지 않았다. 즉 "유명인 = 역지표"는 밈으로는 강하지만 실증적으로는 **단기 과잉반응 후 되돌림**이 정확한 표현이다.

### Cited Findings
- **Engelberg, Sasseville & Williams (2012), "Market Madness? The Case of Mad Money", *Management Science* 58(2), 351–364** [부분검증]. 서지: Management Science 2012, vol. 58, no. 2, pp. 351–364 (흔히 JF로 잘못 인용되므로 주의). Mad Money 추천을 다수 개인 시청자에게 가해지는 attention shock으로 보고 주목이론과 차익거래 한계를 검정함 — [RePEc](https://econpapers.repec.org/RePEc:inm:ormnsc:v:58:y:2012:i:2:p:351-364), [IDEAS](https://ideas.repec.org/a/inm/ormnsc/v58y2012i2p351-364.html)
  - 초기 working paper 기준 추천 후 평균 overnight 비정상수익 3% 이상, 시가총액 최소 5분위에서 6.7%. 방송이 장 마감 후 방영되므로 가격반응이 익일 개장 전에 나타남 — [core.ac.uk PDF (검색 스니펫)](https://core.ac.uk/download/482072019.pdf)
  - [미검증] 데이터: 2005–2008년 Mad Money 추천(Lightning Round 포함), Nielsen 시청률. 방법: 이벤트스터디(overnight vs. 이후 일별 누적 비정상수익), 시청률(특히 고소득 시청자 비율)과 반응 크기의 회귀, 공매도 비용/유동성으로 차익거래 한계 검정. 결과: overnight 급등이 이후 수십 거래일(약 12일 내외에서 시작해 장기로) 동안 상당 부분 되돌려짐. 시청자가 많은 날 반응이 크고, 차익거래 비용이 높은 종목에서 되돌림이 느림.
- **Keasler & McNeil (2010), "Mad Money stock recommendations: market reaction and performance", *Journal of Economics and Finance* 34(1), 1–22** (온라인 2008) [부분검증]. Cramer 추천에 대한 유의한 시장반응, 특히 소형주에서 큼. 장기 양(+)의 비정상수익 증거는 없음 — [Springer](https://link.springer.com/article/10.1007/s12197-008-9033-7), [IDEAS](https://ideas.repec.org/a/spr/jecfin/v34y2010i1p1-22.html), 장기성과 요약은 [Minneapolis Fed 학생논문 인용](https://www.minneapolisfed.org/-/media/files/mea/contest/2017papers/dakkenmatthew.pdf)
- **Bolster, Trahan & Venkateswaran (2012), "How Mad Is Mad Money? Jim Cramer as a Stock Picker and Portfolio Manager", *Journal of Investing* (Summer 2012)** [부분검증]. 표본 2005-07-28(방송 시작)~2008-12-31의 매수/매도 추천. 추천 시 거래량 급증, 가격 이동. 관련 2009년 연구 보도: 원수익률은 연 12%(S&P 500 7%)였으나 위험조정 후 시장과 비슷, 즉 "특별히 잘하지도 못하지도 않음" — [Journal of Investing 인용정보](https://joi.iijournals.com/highwire/citation/1382/refworks-tagged), [NPR 2009](https://www.npr.org/2009/05/22/104415896/study-says-jim-cramer-beat-the-market-sort-of)
- **Hartley & Olson (2016/2018), Jim Cramer Charitable Trust 성과와 팩터 분해** [부분검증]: Cramer가 실제 운용한 포트폴리오를 팩터모형으로 평가(시장 대비 초과성과 없음이 일반적 요약) — [PDF](https://static1.squarespace.com/static/568f03c8841abaff89043b9d/t/5734f6e2c2ea51b32cf53885/1463088868550/HartleyOlson2016%20Jim%20Cramer%20Charitable%20Trust%20Performance%20and%20Factor%20Attribution.pdf), [molson2 사본](https://molson2.github.io/assets/cramer.pdf) (세부 수치 미확인)
- **Inverse Cramer Tracker ETF (SJIM)** [검증]: Tuttle Capital, 2023년 3월 상장. 2024-01-25 청산 발표, 2024-02-13 거래 종료. 상장 이후 총수익 약 -15%로 같은 기간 S&P 500 +25%, 롱/숏 주식 ETF +19% 대비 크게 부진. 운용자산 약 240만 달러. 자매 펀드 LJIM(Long Cramer)은 2023년에 먼저 청산(자산 130만 달러, 수익 +2.2%). 운용사는 "Magnificent 7 관련 타이밍이 맞지 않았다"고 설명 — [Bloomberg](https://www.bloomberg.com/news/articles/2024-01-26/sjim-etf-shorting-stock-picks-from-cnbc-s-jim-cramer-is-shuttering), [WealthManagement](https://www.wealthmanagement.com/etfs/jim-cramer-etfs-are-history-closure-struggling-short-fund), [etf.com](https://www.etf.com/sections/news/inverse-jim-cramer-etf-shuttered), [InvestmentNews](https://www.investmentnews.com/etfs/second-etf-inspired-by-jim-cramer-closing/248532)

### Inferences
- 전반꿀 가설을 "언급 직후 매수하면 손해"로 정의하면 Cramer 문헌과 직접 비교 가능하다. 다만 Cramer 효과는 "유명인이 가격을 움직인 뒤(attention) 되돌림"이고, 전인구 사례는 "가격을 움직이지 않고 이미 오른 것을 뒤늦게 낙관(late-cycle bullishness)"일 가능성도 있다. 두 메커니즘을 구분하는 설계(언급 **이전** 수익률 run-up 측정 + 언급 **이후** 수익률)가 필요하다.
- SJIM 사례는 밈 기반 역지표가 실전에서 실패한 대표 사례로, 결과 해석 시 "통계적 유의성 ≠ 거래 가능한 알파"라는 반례로 인용 가능하다. 단 10개월, 소형 펀드, Magnificent 7 랠리 국면이라는 표본 한계가 있다.
- 시청 시점이 장 마감 후인지 장중인지가 반응 측정 창(overnight vs. intraday)을 결정한다. YouTube 업로드 시각(KST)을 기록해 t=0을 정의해야 한다.

### Gaps
- Engelberg et al.의 정확한 되돌림 기간과 크기(원문 Table)는 core.ac.uk 접근 차단으로 확인하지 못함. 저자 페이지 [UCSD Engelberg CV](https://rady.ucsd.edu/faculty/directory/engelberg/pub/portfolios/CV.pdf) 또는 Management Science 원문에서 확인 필요.
- Bolster et al. 2012의 최종 위험조정 알파 수치 미확인.

---

## 2. 핀플루언서와 소셜미디어 (StockTwits, Seeking Alpha, Twitter, 게시판, YouTube)

### Takeaway
소셜미디어 의견의 예측력은 플랫폼·작성자 숙련도에 따라 부호가 갈린다. Seeking Alpha 글(Chen et al. 2014)과 실적 발표 직전 트윗(Bartov et al. 2018)은 **정(+)의 예측력**을 보인 반면, StockTwits 핀플루언서의 다수는 "antiskilled"로 그 반대 포지션이 월 약 1.2%의 out-of-sample 비정상수익을 냈다(Kakhbod et al.). YouTube 영상에 특화된 연구(VideoConviction, 2025)에서도 추천의 반대 전략이 S&P 500을 연 6.8% 앞섰으나 위험이 더 컸다. **개별 인플루언서 단위 역지표 가설의 가장 직접적인 선례는 Kakhbod et al.과 VideoConviction**이다.

### Cited Findings
- **Kakhbod, Kazempour, Livdan & Schürhoff, "Finfluencers"** (SFI Research Paper No. 23-30, 2023; CEPR DP 20204; AEA 2025 발표) [부분검증, 게재 학술지 미확인]
  - 데이터: StockTwits 29,000명 이상 finfluencer의 트윗 단위 데이터(약 7,200만 트윗), 뉴스 데이터로 통제 — [SFI](https://sfi.ch/en/publications/n-23-30-finfluencers), [IDEAS CEPR DP](https://ideas.repec.org/p/cpr/ceprdp/20204.html), [IDEAS SFI](https://ideas.repec.org/p/chf/rpseri/rp2330.html)
  - 방법: 작성자별 추천 성과로 skilled/unskilled/antiskilled 분류(혼합모형, 다중검정 고려). AEA 2025 슬라이드 추정치 약 55% antiskilled, 29% skilled, 16% unskilled — [AEA 슬라이드](https://www.aeaweb.org/conference/2025/program/powerpoint/fDynKkk6), [AEA 프로그램](https://www.aeaweb.org/conference/2025/program/paper/i3ry3n4t)
  - 결과: 대다수가 unskilled/antiskilled이며 음(-)의 비정상수익. antiskilled가 팔로워와 개인 거래에 대한 영향력이 더 큼. antiskilled 조언의 반대 포지션이 out-of-sample 비정상수익(요약 기준 월 1.2%). skilled는 수익률·소셜 감성·뉴스에 역행(contrarian)하고 활동이 적으며 팔로워가 적음. antiskilled는 긍정적 게시, 긍정 감성에 herding, 수익률 추종(return chasing) — [Quantpedia 요약](https://quantpedia.com/what-can-we-extract-from-the-financial-influencers-advice/), [Sherwood News](https://sherwood.news/markets/your-favorite-social-media-guru-is-probably-a-bad-stock-picker-study-shows/), [CUHK RAPS 컨퍼런스 PDF](https://cuhk.edu.hk/fin/event/CUHK-RAPS-RCFS-Conference2024/Papers/CUHK-RAPS-086.pdf)
  - 2차 보도에서는 antiskilled 추종 시 월 -2.3% 비정상수익으로도 요약됨 — [Georgia Tech 보도 등 검색 요약](https://www.scheller.gatech.edu/news/2025/georgia-tech-research-ai-financial-influencers.html) (원문 대조 필요)
- **VideoConviction (Georgia Tech, 2025, arXiv 2507.08104)** [부분검증]: YouTube 등 핀플루언서 영상을 멀티모달 LLM으로 분석해 추천과 확신도(conviction)를 추출한 벤치마크. 고확신 추천이 저확신 추천보다 낫지만 S&P 500 인덱스펀드에는 못 미침. **추천의 반대(inverse) 전략이 S&P 500을 연 6.8% 상회**했으나 위험이 더 큼(Sharpe 0.41 vs 0.65). 모델이 일반 논평을 확정적 추천으로 오분류하는 문제 보고 — [arXiv](https://arxiv.org/html/2507.08104v1), [Georgia Tech 보도](https://www.scheller.gatech.edu/news/2025/georgia-tech-research-ai-financial-influencers.html)
- **Chen, De, Hu & Hwang (2014), "Wisdom of Crowds: The Value of Stock Opinions Transmitted Through Social Media", *RFS* 27(5), 1367–1403** [검증]. Seeking Alpha 기사와 댓글, 2005–2012, 7,000개 이상 기업. 기사와 댓글의 부정어 비율(Loughran-McDonald 계열 사전 기반 [미검증])이 향후 수익률과 이익 서프라이즈를 예측(정(+)의 정보력) — [IDEAS](https://ideas.repec.org/a/oup/rfinst/v27y2014i5p1367-1403..html), [Alpha Architect](https://alphaarchitect.com/academic-research-insight-surprise-seeking-alpha-opinions-have-investment-value/)
- **Bartov, Faurel & Mohanram (2018), "Can Twitter Help Predict Firm-Level Earnings and Stock Returns?", *The Accounting Review* 93(3)** [부분검증: 권호는 미검증]. 2009–2012, 실적 발표 직전 개인 트윗 약 100만 건의 집계 의견이 분기 이익과 발표 수익률을 예측 — [저자 최종본 PDF](https://www.bayes.citystgeorges.ac.uk/__data/assets/pdf_file/0005/373154/Bartov-Faurel-Mohanram-July-18-2017-TAR-FINAL-VERSION.pdf), [NYU Stern](https://www.stern.nyu.edu/experience-stern/faculty-research/bartov-twitter-corporate-earnings)
- **Antweiler & Frank (2004), "Is All That Talk Just Noise? The Information Content of Internet Stock Message Boards", *JF* 59(3), 1259–1294** [부분검증]. Yahoo! Finance, Raging Bull, Dow 구성 45개 기업(2000년), Naive Bayes로 메시지를 buy/sell/hold 분류 후 bullishness 지수 구성. 메시지 활동이 변동성·거래량을 예측. 수익률 예측력은 통계적으로 유의하나 경제적으로 작고 **다음 거래일 반전** — [저자 PDF](https://wernerantweiler.ca/public/noise-a.pdf), [요약](https://www.investmentexecutive.com/news/good-stock-advice-or-online-noise). 게시판 감성은 긍정 쪽으로 강하게 치우침 — 같은 출처
- **Cookson & Engelberg 계열 StockTwits 연구** [미검증, 이번 검색에서 확인 실패]: Cookson, Engelberg & Mullins, "Does Partisanship Shape Investor Beliefs? Evidence from the COVID-19 Pandemic" (*RAPS* 2020); Cookson, Engelberg & Mullins, "Echo Chambers" (*RFS* 2023). StockTwits 사용자가 자기 견해와 일치하는 정보만 팔로우(echo chamber)하고, 이는 거래량 증가·의견 극단화와 연관. Cookson 관련 자료 위치: [Rutgers 세미나 자료](https://business.rutgers.edu/sites/default/files/documents/tony-cookson.pdf)
- **기타 핀플루언서 연구** [부분검증]: 네덜란드 핀플루언서 21명 추천 453건 분석에서 추천 후 수익률이 대체로 음(-) — [검색 요약, UNSW BusinessThink 등](https://businessthink.unsw.edu.au/articles/financial-influencers-investment-advice-risk); *Finance Research Letters* 인스타그램 핀플루언서 44명 추천 1,056건은 단기 주가 영향은 있으나 장기 초과성과 없음 — [헤럴드경제 보도](https://www.heraldk.com/article/2026091220471417872) (원 논문 서지 미확인); YouTube 프로모션 영상 전후 비정상수익 석사논문 — [Leiden thesis](https://theses.liacs.nl/pdf/2022-2023-OostingJ.pdf)

### Inferences
- 전인구 단일 채널 연구는 Kakhbod et al.의 "개인 finfluencer 숙련도 분류" 틀을 그대로 빌릴 수 있다: (a) 언급 종목별 추천 방향(+/-)과 이후 비정상수익의 부호를 계산하고, (b) hit ratio가 50%보다 유의하게 낮은지(antiskilled), (c) 반대 포지션 포트폴리오의 팩터조정 알파를 out-of-sample로 확인.
- VideoConviction은 "영상 → LLM으로 추천/확신도 추출 → 수익률 백테스트" 파이프라인의 직접적 선례이며, 일반 논평을 추천으로 오분류하는 문제를 경고한다. 영상 전체 감성(FinBERT)과 **명시적 종목 추천**을 분리해 라벨링해야 한다.
- 유의할 점: 같은 소셜미디어라도 집계된 군중 의견(Seeking Alpha, Twitter 집계)은 정(+)의 정보력을 보인다. 따라서 결과가 "역지표 아님"으로 나와도 문헌과 모순되지 않으며, 개인 인플루언서와 군중을 구분해 위치시키는 것이 기여점이 될 수 있다.

### Gaps
- Kakhbod et al.의 최종 게재지와 정확한 수치(월 1.2% vs 기타 수치) 미확인(sfi.ch 원문 접근 차단).
- Cookson & Engelberg 논문 서지 미검증.
- YouTube 자막/음성 기반 감성을 사용한 동료심사 학술지 논문은 찾지 못함. VideoConviction은 arXiv 프리프린트 단계로 확인됨.

---

## 3. 미디어 감성과 수익률: 과잉반응 후 되돌림(reversal) 증거

### Takeaway
시장 전체 수준의 미디어 비관(pessimism)은 단기 하락 압력 후 **되돌림**을 예측하며(Tetlock 2007; Garcia 2013; Da, Engelberg & Gao 2015 FEARS), 개인 주목(검색량) 증가는 단기 가격 상승 후 반전을 낳는다(Da et al. 2011). 이것이 "감성 → 과잉반응 → 반전", 즉 역지표 가설의 경제적 메커니즘이다. 반면 기업 특정 뉴스의 부정어는 반전이 아니라 지속적 하락(정보 과소반응)을 예측해(Tetlock et al. 2008), **시장 수준(KOSPI) 지수와 종목 수준 분석의 예측 부호가 다를 수 있음**을 시사한다.

### Cited Findings
- **Tetlock (2007), "Giving Content to Investor Sentiment: The Role of Media in the Stock Market", *JF* 62(3), 1139–1168** [검증]. WSJ "Abreast of the Market" 칼럼 일별 내용, 1984–1999. Harvard GI 사전 단어 범주를 주성분분석해 pessimism 지수 구성 [방법 세부는 부분검증]. VAR 회귀. 높은 비관은 다음 날 시장가격 하락 압력 후 **펀더멘털로의 회귀(reversal)**를 예측(대체로 1주 이내 [미검증]). 비정상적으로 높거나 낮은 비관은 거래량 증가를 예측. 새로운 펀더멘털 정보라는 가설은 기각, 감성 대리변수로 해석. 2007 Smith-Breeden Prize — [저자 PDF](https://www.columbia.edu/~pt2238/papers/Tetlock_Media_Sentiment_JF.pdf), [RePEc](https://econpapers.repec.org/RePEc:bla:jfinan:v:62:y:2007:i:3:p:1139-1168), [SSRN](https://papers.ssrn.com/abstract=685145)
- **Tetlock, Saar-Tsechansky & Macskassy (2008), "More Than Words: Quantifying Language to Measure Firms' Fundamentals", *JF* 63(3), 1437–1467** [미검증: 이번 검색에서 확인 실패]. S&P 500 기업 관련 WSJ·DJNS 뉴스의 부정어 비율이 낮은 이익과 낮은 미래 수익률을 예측. 가격이 부정어 정보에 **과소반응**(반전 아님). 저자 논문 목록: [Tetlock papers](https://www.columbia.edu/~pt2238/papers/papers.html)
- **Garcia (2013), "Sentiment during Recessions", *JF* 68(3), 1267–1300, DOI 10.1111/jofi.12027** [검증]. NYT 금융 칼럼 2개의 긍정·부정어 비율, 1905–2005. 뉴스 내용의 수익률 예측력이 **경기침체기에 집중**됨. 침체기 1 표준편차 충격은 다음 날 DJIA 조건부 평균수익률을 12bp 변화시킴. 예측 효과는 이후 반전(Tetlock 재현) — [CU Boulder](https://vivo-cub.colorado.edu/display/pubid_138060), [working paper](https://leeds-faculty.colorado.edu/garcia/media_v33.pdf)
- **Da, Engelberg & Gao (2011), "In Search of Attention", *JF* 66(5), 1461–1499** [부분검증: 서지 권호는 미검증]. Google 검색량(SVI)으로 개인투자자 주목 측정. SVI 증가 시 향후 2주간 주가 상승, 1년 내 반전(원문 기준 [미검증]). 후속 문헌 요약: 개인 주목이 높은 종목은 일시적 양(+)의 가격압력 후 반전을 겪으며, 이는 소형주에서만 유의 — [저자 NBER 버전](https://projects.nber.org/confer/2009/mms09/Da_Engelberg_Gao.pdf), [UCSD PDF](https://rady.ucsd.edu/faculty/directory/engelberg/pub/portfolios/GOOGLE.pdf)
- **Da, Engelberg & Gao (2015), "The Sum of All FEARS: Investor Sentiment and Asset Prices", *RFS* 28(1), 1–32** [검증: 서지]. "recession", "unemployment", "bankruptcy" 등 가계 걱정 관련 검색량을 집계한 FEARS 지수. FEARS 상승(비관) 시 당일 시장수익률 하락 후 이후 수일간 반전(약 2일 내 [미검증]), 변동성 증가, 뮤추얼펀드 주식→채권 자금 이동 — [저자 PDF](https://www3.nd.edu/%7Epgao/papers/Rev.%20Financ.%20Stud.-2015-Da-1-32.pdf), [RePEc](https://econpapers.repec.org/RePEc:oup:rfinst:v:28:y:2015:i:1:p:1-32.)
- **Dougal et al. (2012), "Journalists and the Stock Market", *RFS*** [부분검증]: WSJ 칼럼 담당 기자 순환(rotation)을 외생 변이로 사용해 미디어의 인과효과 식별. 기자마다 문체와 비관/낙관 정도가 다름 — [Garcia 논문 내 인용](https://leeds-faculty.colorado.edu/garcia/paper86v12.pdf)

### Inferences
- 설계 대응: (1) 일별 감성지수 St로 KOSPI 수익률 r(t+k), k=1…20을 예측하는 VAR/누적 회귀(Tetlock 식)를 하고, 단기 음(-)의 계수 뒤 양(+)의 계수(반전)가 나타나는지 확인한다. (2) 종목 수준에서는 Tetlock et al. 2008처럼 지속(underreaction) 가능성도 열어두고 부호를 사전에 단정하지 않는다.
- Garcia (2013)의 국면 의존성 → 하락장/상승장(또는 KOSPI 고점 대비 drawdown 국면)별로 계수를 분리 추정하면 전반꿀의 "특정 국면에서만 작동" 여부를 검정할 수 있다.
- Tetlock (2007)은 감성 지수를 만들 때 "비정상" 수준(이동평균 대비 편차, 표준화)을 사용했다. 유튜브 감성도 채널 고유의 낙관 편향을 제거하기 위해 rolling 표준화가 필요하다.
- 거래량도 종속변수로 포함(Tetlock, Antweiler-Frank)하면 attention 메커니즘을 보조적으로 검정할 수 있다.

### Gaps
- Tetlock et al. (2008)과 Da et al. (2011) 권호는 이번 조사에서 직접 확인하지 못함(학습지식).
- Tetlock (2007), FEARS의 정확한 반전 시계(일수)는 원문 표 확인 필요.

---

## 4. 투자자 감성의 역지표 성격 (Baker-Wurgler, AAII, Fisher-Statman)

### Takeaway
설문·시장기반 투자자 감성은 고전적으로 **역지표**다. 감성이 높을 때 이후 수익률(특히 평가가 주관적이고 차익거래가 어려운 소형·고변동성·무배당 주식)이 낮다(Baker & Wurgler 2006). 개인투자자·뉴스레터·전략가 감성 모두 미래 수익률과 음(-)의 관계를 보인다(Fisher & Statman 2000). AAII 자체 분석은 극단적 비관이 바닥과 더 잘 맞는다고 보고한다.

### Cited Findings
- **Baker & Wurgler (2006), "Investor Sentiment and the Cross-Section of Stock Returns", *JF* 61(4), 1645–1680** [검증]. 1963–2001 월별. 기초 감성 대리변수(폐쇄형 펀드 할인율, 거래회전율, IPO 수와 첫날 수익률, 신규발행 주식 비중, 배당 프리미엄)를 주성분으로 합성한 감성지수. 기초 감성이 낮을 때 이후 소형·신생·고변동성·적자·무배당·극단 성장·부실 주식의 수익률이 상대적으로 높고, 감성이 높을 때 반대. 체계적 위험 보상으로는 설명되기 어려움 — [RePEc](https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:4:p:1645-1680), [NBER WP](https://nber.org/papers/w10449)
- **Baker & Wurgler (2007), "Investor Sentiment in the Stock Market", *Journal of Economic Perspectives* 21(2), 129–151** [미검증]: 감성지수 개관, 감성 상승기 이후 투기적 주식의 낮은 수익률.
- **Fisher & Statman (2000), "Investor Sentiment and Stock Returns", *Financial Analysts Journal* 56(2), 16–23** [검증: 서지]. 대형(월가 전략가), 중형(뉴스레터 작성자), 소형(개인투자자) 3집단의 감성과 미래 S&P 500 수익률이 모두 음(-)의 관계, 전략가에서 통계적으로 유의. 전략가 감성은 개인·뉴스레터 감성과 무관하지만 후 두 집단은 밀접히 연관 — [IDEAS](https://ideas.repec.org/a/taf/ufajxx/v56y2000i2p16-23.html), [CFA Institute](https://rpc.cfainstitute.org/research/financial-analysts-journal/2000/investor-sentiment-and-stock-returns), 결과 요약은 [Livewire 인용](https://www.livewiremarkets.com/wires/why-we-mostly-ignore-market-sentiment). [미검증] 개인투자자 감성은 AAII 설문으로 측정.
- **AAII Sentiment Survey** [검증]: 회원에게 향후 6개월 시장을 bullish/neutral/bearish로 질문. AAII 분석상 낮은 낙관 수준이 시장 반전과 가장 높은 상관 — [AAII Journal](https://www.aaii.com/journal/article/is-the-aaii-sentiment-survey-a-contrarian-indicator). 바닥 판단에는 유용하나 고점 판단은 약하다는 평가 — [Fortune 2023](https://fortune.com/2023/09/14/investors-suddenly-feeling-bullish-about-stock-market-shorting-finance-michael-joseph/)

### Inferences
- 전인구 감성지수를 기존 감성 프록시(한국판 Baker-Wurgler 지수, 고객예탁금, 신용융자잔고, 개인 순매수, VKOSPI)에 회귀해 **잔차(직교화된) 감성**이 추가 예측력을 갖는지 보면 "단순히 시장 분위기를 반영할 뿐인지 vs 고유 정보인지"를 구분할 수 있다. 이것이 핵심 기여 포인트가 될 수 있다.
- AAII 증거처럼 비대칭성(극단 낙관 vs 극단 비관)을 분리해 검정할 것(감성 상·하위 분위 더미).
- Baker-Wurgler 함의: 역지표 효과는 소형·고변동성·개인 비중 높은 종목에서 더 클 것. 언급 종목을 시가총액/개인 거래비중으로 나눠 이질성 분석.

### Gaps
- 한국판 Baker-Wurgler 감성지수의 구체적 국내 논문 서지는 이번 조사에서 확인하지 못함.

---

## 5. 한국 증거 (개인투자자, 네이버 종목토론방, 뉴스 감성, 유튜브, 전인구/전반꿀)

### Takeaway
네이버 종목토론방 기반 국내 연구는 다수가 소표본·단기간 예측(머신러닝 정확도) 위주이며, 역지표(반전)를 경제학적으로 검정한 연구는 드물다. 국내 유튜브 주식 채널의 추천 종목 수익률을 학술적으로 검정한 동료심사 논문은 이번 조사에서 찾지 못했다. 전반꿀 밈이나 junbankkullab GitHub 분석도 검색으로 확인되지 않았다. 따라서 **한국 단일 금융 유튜버의 역지표 성격을 체계적으로 검정하는 것 자체가 공백이자 기여**다.

### Cited Findings
- **네이버 종목토론실 활성도와 애널리스트 보고서 반응 (2023, 재무와회계정보저널)** [부분검증]: 종목토론실 게시글 수가 보고서 발표일 초과수익률과 양(+)의 관계 — [교보 스콜라](https://scholar.kyobobook.co.kr/article/detail/4010068535279)
- **Lee 외 (2014), 종목토론방 게시물과 주가** [부분검증]: KOSPI200 57개 종목, 게시글 양과 주가 간 유의한 상관은 없으나 상관 강도는 수익률과 관련 — [KoreaScience PDF](https://koreascience.kr/article/JAKO201433552233987.pdf)
- **Kim 외 (2020), SNS 댓글 감성 기반 주가 방향 예측** [부분검증]: 20개 종목 6개월 댓글, LSTM/CNN으로 1시간 후 방향 예측, 13개 종목에서 정확도 50% 초과 — [KoreaScience](https://koreascience.kr/article/JAKO202034965718425.page?lang=ko)
- **소셜 감성의 비대칭 효과 (2020, Information Systems Review)** [부분검증]: 기아차·아모레퍼시픽·포스코·한국전력 4개사, 긍정/부정 의견이 수익률에 미치는 비대칭 효과 — [KoreaScience PDF](https://koreascience.or.kr/article/JAKO202015036542995.pdf)
- **종목토론방 + 뉴스 감성사전 기반 트레이딩 (2022, 한국통신학회)** [부분검증] — [KICS PDF](https://engjournal.kics.or.kr/digital-library/manuscript/file/38081/202208-181-0-SE.pdf)
- **ChatGPT 감성분석 기반 네이버 금융 뉴스와 한국 주식시장 수익률 (서강대 학위논문)** [부분검증: 결과 미확인] — [서강대 dCollection](https://dcollection.sogang.ac.kr/dcollection/srch/srchDetail/000000079223)
- **한국 핀플루언서 관련 정책·설문**: 자본시장연구원 보고서(2024 펀드투자자조사 분석) — 피해 인식 응답자 중 51.3%가 향후에도 핀플루언서 추천 상품 투자 의향; 서울신문 설문(30–40대 1,005명)에서 주식 정보 경로 1위가 유튜브; 유튜버 추천 종목 정보 출처가 결국 증권사 보고서라는 보도 — [헤럴드경제](https://www.heraldk.com/article/2026091220471417872), [서울신문](https://seoul.co.kr/news/2026/09/14/20260914008001) (2차 보도)
- **전인구경제연구소 채널 기본 정보**: 운영자 전인구, 머니도(Moneydo) CEO, 채널 핸들 @moneydo — [IQ.wiki](https://iq.wiki/kr/wiki/ingu-jun) (위키형 출처, 신뢰도 낮음)
- **전반꿀 밈 / junbankkullab**: "전인구 전반꿀 역지표", "junbankkullab github" 검색에서 관련 기사나 저장소를 찾지 못함. 커뮤니티 게시글 후보(클리앙 등)만 존재 — [클리앙 검색 결과 링크](https://www.clien.net/service/board/park/18920008) (내용 미확인)

### Inferences
- 한국 시장 특유 요소: 개인투자자 거래 비중이 높아 attention-driven 가격압력과 되돌림이 미국보다 클 가능성(Baker-Wurgler, Da et al.의 소형주·개인 비중 결과와 일관). 개인 순매수 데이터(KRX)를 매개변수로 넣어 "영상 → 개인 순매수 → 가격 → 반전" 경로를 검정하면 메커니즘을 보여줄 수 있다.
- 한국어 감성 측정에는 KR-FinBERT 등 한국어 금융 특화 모델이 국내 연구에서 이미 사용되고 있어(검색 요약), 영어 FinBERT 번역 접근보다 국내 모델을 주 측정치로, 사전 기반(KNU 감성사전 등)을 강건성 검정으로 쓰는 것이 자연스럽다.

### Gaps
- KCI/DBpia 직접 검색이 불가하여 한국 개인투자자 역지표(개인 순매수의 미래 수익률 예측력) 관련 국내 학술논문의 서지를 확보하지 못함. 팀이 KCI에서 "개인투자자 순매수 역지표", "투자자 심리지수 KOSPI" 키워드로 추가 확인 권장.
- 전반꿀 밈의 기원과 언론 보도, junbankkullab 저장소 존재 여부는 확인 실패. 팀 내부에서 원출처(커뮤니티 게시글, 영상 댓글) 링크를 직접 확보해야 함.

---

## 6. 경제적 메커니즘과 연구 설계 교훈 (종합)

### Takeaway
역지표 현상을 설명하는 메커니즘은 (1) 주목 기반 매수(attention-driven buying)로 인한 일시적 가격압력과 반전, (2) 개인투자자 과잉반응, (3) 미디어가 대중 감성에 영합(pandering)하여 고점 근처에서 낙관, (4) 이미 가격이 오른 인기 주제를 뒤늦게 선택(selection after run-up, return chasing)이다. 설계상 이 넷을 구분하려면 언급 **전** 수익률과 언급 **후** 수익률, 거래량, 개인 순매수를 함께 봐야 한다.

### Cited Findings
- 주목 충격 → overnight 급등 → 반전, 차익거래 한계: Mad Money — [RePEc](https://econpapers.repec.org/RePEc:inm:ormnsc:v:58:y:2012:i:2:p:351-364)
- 개인 주목 → 일시적 양(+)의 가격압력 → 반전(소형주 집중): Da et al. 2011 — [NBER 버전](https://projects.nber.org/confer/2009/mms09/Da_Engelberg_Gao.pdf)
- 감성 대리변수로서의 미디어 → 하락 압력 → 펀더멘털로 회귀: Tetlock 2007 — [저자 PDF](https://www.columbia.edu/~pt2238/papers/Tetlock_Media_Sentiment_JF.pdf)
- antiskilled 인플루언서는 긍정적 게시, 긍정 감성 herding, 수익률 추종 → 반대 포지션 수익: Kakhbod et al. — [Quantpedia](https://quantpedia.com/what-can-we-extract-from-the-financial-influencers-advice/)
- 핀플루언서가 이미 과열된(hyped) 종목에 올라탄 뒤 그 종목이 부진; 광고·스폰서 수익 구조상 일관된 성과보다 시청자 참여 유지가 우선 — [UNSW BusinessThink](https://businessthink.unsw.edu.au/articles/financial-influencers-investment-advice-risk)
- 미디어 영합/공급측 설명 [미검증]: Mullainathan & Shleifer (2005, *AER*) "The Market for News" — 미디어는 독자의 기존 신념에 맞춘 보도를 하는 경향. Barber & Odean (2008, *RFS*) "All That Glitters" — 개인은 주목받는 종목(뉴스, 이상 거래량, 극단 수익률)의 순매수자. Barber, Huang, Odean & Schwarz (2022, *JF*) "Attention-Induced Trading and Returns: Evidence from Robinhood Users" — Robinhood 주목 집중 종목의 이후 음(-)의 수익률.

### Inferences — 본 프로젝트가 빌릴 설계 요약표

| 선행연구 | 데이터 | 분석 단위 | 감성/신호 측정 | 검정 방법 | 시계 | 주요 결과(부호) | 본 연구 차용점 |
|---|---|---|---|---|---|---|---|
| Engelberg et al. 2012 (MS) | Mad Money 추천 2005–08 [미검증], Nielsen | 추천-종목 이벤트 | 매수/매도 추천(이진) | 이벤트스터디 CAR, 시청률 회귀 | overnight ~ 수십 일 | overnight +3%(소형 6.7%) 후 반전 | 업로드 시각 기준 t=0, 언급 전후 CAR, 반전 검정 |
| Keasler & McNeil 2010 (JEF) | Mad Money 추천 | 추천 이벤트 | 추천 | 단기·장기 비정상수익 | 단기~장기 | 단기 +, 장기 초과성과 없음 | 장기 BHAR 병행 |
| Bolster et al. 2012 (JOI) | 2005-07~2008-12 매수/매도 | 추천 | 추천 | 위험조정 수익률, 거래량 | 단기~보유기간 | 거래량 급증, 위험조정 성과 ≈ 시장 | 거래량을 2차 종속변수로 |
| SJIM ETF | 2023-03~2024-02 실전 | 포트폴리오 | Cramer 추천 반대 | 실제 NAV | 10개월 | -15% vs S&P +25% | 실전 거래 가능성 한계의 반례 |
| Kakhbod et al. (WP) | StockTwits 29,000명+, 약 7,200만 트윗 | 인플루언서-트윗 | 게시 감성/추천 방향 | 작성자별 숙련도 분류, 반대 포트폴리오 OOS 알파 | 일~월 | 다수 antiskilled, 반대 전략 월 ~1.2% | 단일 유튜버의 hit ratio, 반대 포트폴리오 알파 |
| VideoConviction 2025 (arXiv) | 핀플루언서 영상(YouTube 포함) | 영상-추천 | 멀티모달 LLM 추천/확신도 | 백테스트, Sharpe | 장기 | inverse가 S&P +6.8%/년, Sharpe 열위 | 영상 → LLM 추천 추출 파이프라인, 오분류 경고 |
| Chen et al. 2014 (RFS) | Seeking Alpha 2005–12, 7,000+ 기업 | 기사/댓글-종목 | 부정어 비율 | 패널 회귀 | 단기~3개월 [미검증] | 정(+) 정보력 | 대조군: 군중 의견은 역지표 아님 |
| Bartov et al. 2018 (TAR) | 트윗 ~100만, 2009–12 | 기업-분기 | 트윗 집계 의견 | 회귀 | 실적발표 창 | 정(+) 예측력 | 이벤트(실적 발표) 결합 설계 |
| Antweiler & Frank 2004 (JF) | Yahoo/Raging Bull, Dow 45종목 | 종목-일/15분 | Naive Bayes bullishness | 회귀 | 1일 | 수익률 예측 미미, 다음 날 반전; 변동성·거래량 예측 | 텍스트 분류 → bullishness 지수 구성법 |
| Tetlock 2007 (JF) | WSJ 칼럼 1984–99 | 시장-일 | GI 사전 PCA pessimism | VAR | 1~5일+ | 비관 → 하락 후 반전 | KOSPI 일별 VAR, 반전 검정 |
| Tetlock et al. 2008 (JF) [미검증] | WSJ/DJNS 기업 뉴스 | 기업-일 | 부정어 비율 | 패널 회귀 | 1일~ | 부정어 → 낮은 이익·수익(과소반응) | 종목 수준 부호 사전 단정 금지 |
| Garcia 2013 (JF) | NYT 1905–2005 | 시장-일 | 긍·부정어 비율 | 국면별 회귀 | 1일~ | 침체기 집중, 1σ → 12bp | 상승/하락 국면 분리 |
| Da et al. 2011 (JF) | Google SVI, Russell 3000 [미검증] | 종목-주 | 검색량 | 패널 회귀 | 2주 / 1년 | 단기 +, 이후 반전 | 영상 조회수를 attention 척도로 |
| Da et al. 2015 (RFS) | 가계 검색어 | 시장-일 | FEARS 지수 | 시계열 회귀 | 0~수일 | 비관 → 하락 후 반전 | 지수 구성: 단어 선택, 표준화 |
| Baker & Wurgler 2006 (JF) | 1963–2001 월별 | 포트폴리오-월 | 6개 프록시 PCA | 조건부 수익률 | 월~연 | 고감성 → 투기주 저수익(역지표) | 기존 감성 프록시로 직교화, 이질성 |
| Fisher & Statman 2000 (FAJ) | 전략가·뉴스레터·개인 감성 | 시장-월 | 설문 | 회귀 | 월 | 모두 음(-) | 비교 벤치마크(설문 감성) |

**추가 설계 교훈**
1. **두 단계 검정**: (i) 시장 수준: 일·주별 감성지수 → KOSPI 미래 수익률(1, 5, 20, 60거래일), Newey-West 표준오차, 중첩 수익률의 경우 Hodrick(1992) 보정 [미검증 권고], (ii) 종목 수준: 언급 종목 이벤트스터디(시장모형 또는 Fama-French/한국형 팩터 조정 CAR/BHAR), 사전 run-up(-20~-1일)과 사후(+1~+60일) 분리.
2. **역포지션 포트폴리오**: 긍정 언급 종목 short / 부정 언급 종목 long의 calendar-time 포트폴리오 알파(Kakhbod et al., SJIM 반례 함께 제시).
3. **통제변수**: 과거 수익률(모멘텀/반전), 거래량, 뉴스 감성, 기존 감성 프록시, 변동성. 특히 과거 수익률 통제가 없으면 "뒤늦은 낙관"이 역지표처럼 보이는 착시를 구분할 수 없다.
4. **다중검정과 선택편향**: 밈은 기억에 남는 실패 사례로 형성된다(생존·확증편향). 전수 영상을 대상으로, 사전등록 형태의 가설과 표본기간 분할(in-sample/out-of-sample)을 둘 것.
5. **감성 측정 타당성**: LLM/FinBERT 라벨을 소규모 수작업 라벨로 검증(정확도, Cohen's kappa), 영상 전체 톤과 종목별 추천을 분리(VideoConviction 경고).
6. **attention 대리변수**: 조회수, 좋아요, 댓글 수를 Da et al.의 SVI처럼 사용해 "많이 본 영상일수록 반전이 큰가"를 검정하면 attention 메커니즘을 직접 보여줄 수 있다(Engelberg et al.의 Nielsen 시청률 설계와 대응).

### Gaps
- Mullainathan & Shleifer (2005), Barber & Odean (2008), Barber et al. (2022)은 이번 조사에서 검색으로 서지를 확인하지 못했으므로 인용 전 확인 필요.
- 한국 개인투자자 attention/반전 관련 국내 실증(KCI) 서지 미확보.
