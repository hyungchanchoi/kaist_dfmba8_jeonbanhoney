# 문장/영상 단위 감성점수 → 시계열 감성지수 구축 방법론 (종목별·시장 전체)

> 범위: 지수 구축(집계, 빈도, 표준화, 시계열 진단, 종목-월 패널)만 다룸. 수익률 예측 검정 자체는 제외.
>
> **작업 환경 제약(보고서 작성자 참고):** 이 세션에서는 WebFetch가 원문 PDF 호스트(frbsf.org, fraser.stlouisfed.org, nd.edu, policyuncertainty.com, seo-beomseok.github.io)에 접속하지 못했다(네트워크 허용 목록 밖). 따라서 아래 "Cited Findings"는 **검색 결과 요약/스니펫으로 확인된 내용**만 담았다. 원 논문의 세부 수식(예: SF Fed 감쇠가중치 모수, EPU 표준화 단계, 한은 NSI 산출식)은 저자의 사전지식에 기반한 것이며 **"Inferences"에 '미검증'으로 표시**했다. 최종 보고서에 수식을 인용하려면 원문 확인이 필요하다.

---

## 1. 집계 공식(Aggregation formulas)과 공백일/공백월 처리

### Takeaway
문장 단위 점수를 기간(일/주/월) 단위로 집계할 때 표준 선택지는 (a) 평균 점수, (b) 순 톤 (pos−neg)/(pos+neg), (c) Antweiler & Frank(2004)의 bullishness index ln((1+pos)/(1+neg))이며, (c)는 극성과 "메시지 양"을 함께 반영한다는 특징(동시에 결함)이 있다. 영상이 없는 기간은 0으로 채우지 말고 결측으로 두거나, SF Fed 방식처럼 기하급수적으로 감쇠하는 후행 가중평균으로 "정보 이월"하는 것이 문헌상 정당화된다.

### Cited Findings
- Antweiler & Frank(2004, *Journal of Finance* 59(3), 1259–1294)는 기간 t의 강세·약세 메시지 수를 M_t^BUY, M_t^SELL로 두고, bullishness index를 **B*_t = ln[(1+M_t^BUY)/(1+M_t^SELL)]** 로 정의했다. 방향성 메시지 총수는 M_t = M_t^BUY + M_t^SELL. — [Frontiers in Psychology (2022) 해설](https://www.frontiersin.org/articles/10.3389/fpsyg.2022.957323); [EconBiz 서지](https://www.econbiz.de/Record/is-all-that-talk-just-noise-the-information-content-of-internet-stock-message-boards/10005214323)
- Antweiler–Frank는 같은 카운트로 의견 불일치(agreement) 지수도 만들었다. Liu, Zhou & Zhao(2022)는 두 지수가 **공식 구조상 기계적으로 상관**되며, 메시지 수가 많아질수록 그 상관이 커진다는 시뮬레이션 결과를 제시했다(즉 bullishness와 상관된 변수는 agreement와도 상관될 수밖에 없음). — [Frontiers in Psychology (2022)](https://www.frontiersin.org/articles/10.3389/fpsyg.2022.957323)
- 한국은행 (구)NSI는 경제기사에서 표본 문장을 뽑아 긍정/부정/중립을 기계학습으로 분류한 뒤 **긍정 문장 수와 부정 문장 수의 차이**를 지수화한다(문장 카운트 기반 순 톤). — [KDI 경제정보센터 자료](https://eiec.kdi.re.kr/policy/materialView.do?num=223434); [뉴시스 2021](https://mobile.newsis.com/view/NISX20210401_0001391198)
- SF Fed Daily News Sentiment Index(Shapiro, Sudhof & Wilson)는 기사 점수를 일별로 집계하되 **기사 게재 이후 경과 시간에 따라 기하급수적으로 감소하는 가중치를 쓰는 후행 가중평균(trailing weighted average)** 이다. 일별 변동이 노이즈가 커서 평활화 시리즈(이동평균)도 제공한다. — [SF Fed Daily News Sentiment Index](https://www.frbsf.org/research-and-insights/data-and-indicators/daily-news-sentiment-index/); [SF Fed Economic Letter 2017-10](https://www.frbsf.org/economic-research/publications/economic-letter/2017/april/measuring-economic-sentiment-in-news/)
- SSW 워킹페이퍼 버전은 각 240개월 표본마다 별도의 가중치 벡터를 교차검증(cross-validation)으로 산출한다. — [Shapiro et al., Journal of Econometrics 228 (2022) 221–243](https://www.sciencedirect.com/science/article/abs/pii/S0304407620303535); [FRBSF WP 2017-01](https://www.frbsf.org/wp-content/uploads/sites/4/wp2017-01.pdf)
- SSW는 시간에 따른 신문 표본 구성 변화(composition)를 통계적으로 보정한 뒤 일별 시계열로 집계한다. — [SF Fed Daily News Sentiment Index](https://www.frbsf.org/research-and-insights/data-and-indicators/daily-news-sentiment-index/)
- Chen, De, Hu & Hwang(2014, *RFS* 27(5))는 종목 단위로 Seeking Alpha 글·댓글의 **부정어 비율(부정어 수 / 전체 단어 수)** 을 사용했고, 기사 부정어 비율 1%p 증가 시 향후 초과수익률이 약 0.38% 낮았다(댓글은 0.19%). — [CFA Institute 요약](https://rpc.cfainstitute.org/research/cfa-digest/2014/10/wisdom-of-crowds-the-value-of-stock-opinions-transmitted-through-social-media-digest-summary); [SSRN 원고](https://retirementincomejournal.com/wp-content/uploads/2019/02/SSRN-id1807265.pdf)
- Garcia(2013, *JF* 68(3))는 NYT 금융 칼럼 두 개의 **긍정어·부정어 비율**을 감성 대리변수로 사용(1905–2005). — [Duivenvoorden 재현 논문](https://thesis.eur.nl/pub/36948/Duivenvoorden-B.-348874-.pdf); [Garcia 워킹페이퍼](https://leeds-faculty.colorado.edu/garcia/media_v33.pdf)

### Inferences
- **권장 집계식(영상 v, 기간 t, 문장 s):**
  - 영상 점수: S_v = (1/N_v)·Σ_s (p_pos,s − p_neg,s) (FinBERT 확률 차이의 평균; 확률 자체를 confidence 가중으로 쓰는 셈) 또는 순 톤 T_v = (N_pos − N_neg)/(N_pos + N_neg).
  - 기간 지수(평균형): S_t = Σ_{v∈t} w_v S_v / Σ_{v∈t} w_v, w_v ∈ {1, N_v(문장 수), log(1+조회수)}.
  - 기간 지수(카운트형, Antweiler–Frank): B*_t = ln[(1+N_pos,t)/(1+N_neg,t)]. Antweiler–Frank 원문은 B_t=(M^BUY−M^SELL)/(M^BUY+M^SELL)와 B*_t ≈ B_t·ln(1+M_t) 관계를 제시하고 agreement A_t = 1 − sqrt(1 − B_t²)를 정의한 것으로 기억됨(**미검증**, 원문 확인 필요). 따라서 B*는 "톤×발언량"을 섞으므로, **발언량(영상/문장 수)과 톤을 분리하고 싶으면 B_t(순 톤) + 별도 volume 변수**를 쓰는 것이 깔끔하다.
- **가중치:** 조회수/좋아요는 사후적으로 누적되는 값이라 **수집 시점의 누적 조회수를 쓰면 look-ahead**가 생긴다(영상 게시 후 수주간 증가). 사용하려면 게시 후 고정 시점(예: 24시간/7일) 조회수를 쓰거나, 로그 변환해 극단치 영향을 줄여야 한다. 강건성 검정용으로만 쓰고 기본 지수는 동일가중을 권장.
- **공백 기간 처리 세 가지:**
  1. 결측(NaN): 회귀에서 해당 기간 제외. 가장 보수적. 월간 시장지수에서는 공백이 거의 없을 것.
  2. 0 대체: 순 톤에서 0은 "중립"을 의미하므로 **"말을 안 함"과 "중립적으로 말함"을 혼동** → 지양. 단, B* 공식은 카운트가 0이면 자동으로 0이 됨에 유의.
  3. 이월/감쇠: 마지막 관측값 carry-forward 또는 지수가중 S̃_t = Σ_{k≥0} λ^k Σ_{v∈t−k} S_v / Σ_{k≥0} λ^k n_{t−k} (반감기 h이면 λ = 0.5^{1/h}). "투자자는 최근 영상의 메시지를 계속 기억한다"는 가정과 부합하며 SF Fed 방식의 선례가 있다. 단, 이월은 지수의 **자기상관(지속성)을 인위적으로 높여** 이후 예측회귀에서 Stambaugh 편의를 키운다(4절).
- 조회수 가중은 "영향력" 가설(많이 본 영상일수록 역지표 효과가 크다)을 직접 검정하는 변형 지수로 쓸 수 있다.

### Gaps
- SSW의 감쇠 모수(반감기)와 신문 고정효과 회귀식의 정확한 형태는 원문 접근 불가로 확인 못함.
- Antweiler–Frank agreement 지수의 정확한 식은 검색 결과에서 깨져 확인 불가(위 식은 기억 기반).
- FinBERT 확률을 confidence 가중으로 쓰는 표준적 선례 논문은 찾지 못함.

---

## 2. 빈도 선택(일/주/월)과 KRX 거래일 정렬

### Takeaway
주당 몇 편 수준의 영상이면 일별 지수는 대부분 결측/노이즈이므로 **주간(기본)·월간(강건성)** 이 현실적이다. 문헌상 일별 텍스트 지수는 평활(이동평균·감쇠가중)을 거쳐 사용되며, 장 마감 후 게시물은 다음 거래일에 귀속시키는 정렬이 필수다.

### Cited Findings
- 한은 신NSI(2026년 9월~)는 **일별·월별 지수를 작성해 매주 월요일 16시 ECOS에 공표**(휴일이면 다음 영업일). 기존 NSI는 폐지 예정. — [아시아경제 영문](https://view.asiae.co.kr/en/article/2026090111480285166); [SBS Biz](https://biz.sbs.co.kr/amp/article/20000331956)
- 신NSI는 소비자심리지수·경제심리지수와 1개월, 기업심리지수와 2개월 선행 시차에서 상관이 가장 높았다고 한은이 보고. — [SBS Biz](https://biz.sbs.co.kr/amp/article/20000331956)
- SF Fed 지수는 일별로 산출되지만 일별 변동이 노이즈가 커서 이동평균 평활 시리즈를 함께 제공하며, 주 단위로 업데이트된다. — [SF Fed Daily News Sentiment Index](https://www.frbsf.org/research-and-insights/data-and-indicators/daily-news-sentiment-index/)
- FEARS 지수(Da, Engelberg & Gao 2015)는 일별 지수로, 검색량 변화가 **주초(월·화)에 높아지는 요일 패턴**이 있어 요일 계절성 조정이 필요하다. 2004–2011년 단기 수익률 반전, 일시적 변동성 증가, 주식형 펀드 유출을 예측. — [Da et al. FEARS (워킹페이퍼)](https://academicweb.nd.edu/~zda/FEARS.pdf); [IDEAS 서지](https://ideas.repec.org/a/oup/rfinst/v28y2015i1p1-32..html)
- Tetlock(2007)은 WSJ "Abreast of the Market" 일별 칼럼(1984–1999)을 사용 — 일별 빈도 선례(단, 칼럼이 매 거래일 존재하는 데이터). — [Tetlock 2007 JF](https://www.columbia.edu/~pt2238/papers/Tetlock_Media_Sentiment_JF.pdf)

### Inferences
- **빈도 트레이드오프:** 일별 = 검정력·사건 해상도↑, 그러나 무게시일 다수·노이즈↑·요일효과. 주간 = 영상 2~5편이 묶여 점수 안정, 관측치 수(5년이면 약 260주) 확보, 단기 반전(FEARS류) 효과 포착 가능. 월간 = 매크로/KOSPI 월수익률과 정합, 관측치 적음(5년 60개)→ 검정력 낮음·Stambaugh 편의↑.
- **KRX 정렬 규칙(권장):** KRX 정규장 09:00–15:30 KST. 게시시각(유튜브 API의 publishedAt은 UTC → KST 변환 필수) 기준으로
  - 거래일 d의 15:30 이후 ~ 다음 거래일 09:00 이전 게시 → **다음 거래일 d+1의 정보**로 귀속.
  - 장중 게시 → 보수적으로 다음 거래일 귀속(장중 반응을 따로 볼 게 아니면).
  - 주말·공휴일 게시 → 다음 거래일. KRX 휴장일 캘린더(예: `pandas_market_calendars`의 XKRX, `exchange_calendars`) 사용.
- **주간 정의:** "금요일 장 마감 후 ~ 다음 금요일 장 마감"처럼 수익률 측정 구간과 겹치지 않도록 정의하고, 지수 S_w를 다음 주 수익률 r_{w+1}에 매칭.
- 라이브 방송/쇼츠는 게시시각과 실제 발언시각이 다를 수 있으므로 별도 플래그.
- 한은 신NSI가 일별 지수를 주 1회 공표하는 구조는 "일별 산출 + 주간 활용"이 실무적 표준임을 시사.

### Gaps
- 유튜브 영상 단위 감성에 대한 최적 빈도를 실증 비교한 문헌은 찾지 못함.

---

## 3. 표준화·추세 제거·직교화 (look-ahead 방지 포함)

### Takeaway
문헌의 표준 절차는 (1) 극단치 winsorize → (2) 계절성(요일·월) 제거 → (3) 표준화(z-score) → (4) 필요 시 매크로 변수에 직교화 또는 PCA 결합이다. 표본 전체 평균·표준편차로 표준화하면 look-ahead가 생기므로 예측 검정용 지수는 **확장창(expanding) 또는 롤링창 표준화**를 써야 한다.

### Cited Findings
- **FEARS:** 118개 검색어의 일별 로그 차분을 계산하고, 각 검색어 시리즈를 **5% 수준(양쪽 2.5%)으로 winsorize**, 요일·월 계절성을 제거하고 표준화한 뒤, 과거 데이터로 선정한 **동적 30개 검색어의 변화를 평균**하여 FEARS 지수를 만든다. — [Da et al. FEARS 워킹페이퍼](https://academicweb.nd.edu/~zda/FEARS.pdf); [Engelberg 사본](https://rady.ucsd.edu/faculty/directory/engelberg/pub/portfolios/FEARS.pdf)
- FEARS를 차용한 후속 연구는 winsorize된 시리즈를 **요일·월 더미에 회귀한 잔차**를 사용해 계절성을 제거한다. — [PMC: Pandemic-induced fear (China)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9620495/)
- **Baker & Wurgler(2006):** 6개 감성 프록시(폐쇄형 펀드 할인율, NYSE 회전율 등)의 상관행렬에 대한 **제1주성분**으로 합성지수를 만들고, 각 프록시를 **산업생산 증가율, 내구재·비내구재·서비스 소비 증가율, NBER 경기침체 더미에 회귀한 잔차**로 직교화한 지수(SENT⊥)도 만든다. — [Baker & Wurgler NBER w13189](https://www.nber.org/system/files/working_papers/w13189/w13189.pdf); [NYU archive](https://archive.nyu.edu/jspui/bitstream/2451/31359/2/wurgler_baker_investor_sentiment.pdf); [Alpha Architect 요약](https://alphaarchitect.com/2013/11/predicting-stock-returns-with-investor-sentiment/)
- 재현 연구에서 직교화 지수와 원지수의 상관은 0.97로 매우 높았다. — [NUS RMI WP](https://rmi.nus.edu.sg/wp-content/uploads/2020/10/74.-Jun-Tu_Updated.pdf)
- B&W 지수는 6개 프록시의 공통 노이즈까지 PC1에 포함할 수 있어 예측력을 과소평가한다는 비판(Huang, Jiang, Tu & Zhou의 PLS 방식 계열). — [NUS RMI WP](https://rmi.nus.edu.sg/wp-content/uploads/2020/10/74.-Jun-Tu_Updated.pdf)
- **Tetlock(2007):** Harvard IV-4 사전의 77개 General Inquirer 범주에 **PCA를 적용한 제1요인**을 "pessimism factor"로 정의; 부정어(Negative)·약함(Weak) 범주가 가장 높게 적재되며, 이 범주만으로 만든 단순 지표로도 결과가 재현됨. — [Tetlock 2007 JF](https://www.columbia.edu/~pt2238/papers/Tetlock_Media_Sentiment_JF.pdf); [UTS 사본](https://www.uts.edu.au/globalassets/sites/default/files/adg_cons2015_tetlock-journal-of-finance-2007.pdf)
- **EPU(Baker, Bloom & Davis 2016, QJE 131(4)):** 경제·불확실성·정책 3종 용어를 모두 포함한 기사의 상대 빈도로 만들며, 미국 지수는 **1985–2009년 평균 = 100으로 정규화**(예: 2019년 1월 284 = 해당 기간 평균의 2.84배). 12,000건 기사 수작업 판독으로 검증. — [Davis 2019 Global EPU (NBER w26243)](https://www.nber.org/papers/w26243.pdf); [NBER w21633](https://www.nber.org/papers/w21633)
- **한은 (구)NSI:** 100을 기준으로 장기평균 대비 낙관/비관을 판단(100 초과 = 장기평균보다 낙관 우세). 실험적 통계로 분류. — [KDI 경제정보센터](https://eiec.kdi.re.kr/policy/materialView.do?num=223434); [이투데이](https://www.etoday.co.kr/news/view/2103603)
- **한은 신NSI:** 광고·홍보성 기사를 제외하고 국내 경제활동 관련성이 높은 기사만 선별. 한국어 특화 사전학습 언어모형이 ①경제정보 포함 여부 ②시점 분류 ③감성분석 3개 과제를 수행하며, 직원들이 약 5개월간 2만5천여 기사를 판독해 만든 가이드라인으로 학습. — [SBS Biz](https://biz.sbs.co.kr/amp/article/20000331956); [아시아경제](https://view.asiae.co.kr/en/article/2026090111480285166)

### Inferences
- **(미검증, 사전지식) 한은 구NSI 산출식:** 일별 D_t = (긍정문장수 − 부정문장수)/(긍정문장수 + 부정문장수)를 계산 → 과거 7일 이동평균 → 기준기간 평균 100, 표준편차 10이 되도록 표준화: NSI_t = 10·(X_t − μ_base)/σ_base + 100. 원문(서범석 외, 한국은행 BOK 이슈노트 등) 확인 필요.
- **(미검증, 사전지식) EPU 표준화:** 신문별 월간 EPU 기사 수 ÷ 해당 신문 월간 총 기사 수 → 신문별로 기준기간 단위표준편차로 표준화 → 신문 간 평균 → 기준기간 평균 100으로 재정규화. "총 기사 수로 나누기"는 **우리 프로젝트에선 '주간 감성 문장 수 / 주간 총 문장 수'** 로 그대로 응용 가능(채널 업로드량 변화 통제).
- **(미검증) SSW 구성 보정:** 기사 점수 s_{i,j,t}를 신문 j 고정효과·기사유형 고정효과·일자 고정효과에 회귀하고, 추정된 일자 고정효과를 지수로 쓰는 방식으로 기억됨. 유튜브에선 **영상 유형(라이브/쇼츠/일반, 게스트 유무) 고정효과**를 넣고 기간 고정효과를 지수로 추출하는 방식으로 응용 가능: S_v = α_t + γ_type(v) + ε_v → 지수 = α̂_t.
- **look-ahead 없는 표준화 공식(권장):**
  - 확장창: z_t = (S_t − mean(S_1..S_{t−1})) / sd(S_1..S_{t−1}), 최소 버닝(예: 26주/12개월) 이후부터 사용.
  - 롤링창: 창 길이 L(예: 52주) 평균·표준편차 사용 — 채널 성향의 구조적 변화(톤 드리프트)를 흡수하지만 장기 수준 정보 손실.
  - FinBERT 모델은 고정(사전학습)이므로 점수 산출 자체엔 look-ahead가 없지만, **표본 내 데이터로 파인튜닝/임계값을 정하면** 그 역시 look-ahead.
- **추세 제거:** 채널 성장·말투 변화로 톤에 추세가 있을 수 있음 → (a) 확장창/롤링 z-score, (b) 선형추세 회귀 잔차(전체표본이면 look-ahead 주의), (c) 1차 차분 ΔS_t. FEARS·Antweiler–Frank 계열은 **변화(차분)** 를, B&W·Tetlock은 **수준**을 사용. 수준은 지속성이 높아 Stambaugh 편의 위험, 변화는 노이즈↑. 두 버전 모두 보고 권장.
- **직교화(시장 반응 통제):** 유튜버 감성이 과거 수익률을 "따라가는" 것(추세추종 발언)이라면 역지표 효과가 단순 반전(reversal)과 구분되지 않음. 따라서 S_t = a + Σ_k b_k r_{KOSPI,t−k} + c·VKOSPI_t + d·(한은 NSI_t) + e_t 를 **해당 시점까지 데이터로(확장창) 추정**한 잔차 ê_t를 "순수 유튜버 감성(S⊥)"으로 구성 — B&W SENT⊥의 응용. 한은 NSI(일별)를 통제변수로 쓰면 "일반 뉴스 심리와 다른 부분"만 남는다.
- **복수 지표 결합:** FinBERT 점수, 사전(KNU 한국어 감성사전 등) 점수, LLM 점수 등 여러 측정치를 만든 경우 Tetlock/B&W처럼 PCA 제1주성분으로 결합 가능(측정오차 감소). 단 PCA 로딩도 확장창으로 추정해야 look-ahead 없음.

### Gaps
- 한은 구NSI·신NSI의 정확한 산출식(이동평균 창, 표준편차 10 여부, 기준기간)은 원문 접근 실패로 확인 못함. 검색 결과는 장기평균 기준기간을 "2004.12.25~2025.12.31"로 언급(신NSI 기준인지 불명확) — [KDI 경제정보센터](https://eiec.kdi.re.kr/policy/materialView.do?num=223434).
- Tetlock 요인의 표준화 방식, Garcia(2013)의 표준화 창은 확인 못함.

---

## 4. 텍스트 감성지수 선행사례 구축 단계 요약

### Takeaway
선행 지수들은 공통적으로 "문서 선별 → 문서 단위 톤 측정 → 기간 집계(구성 보정·가중) → 극단치/계절성 처리 → 정규화(평균 100 또는 z)" 순서를 따른다. 우리 프로젝트는 단일 화자라는 점에서 Tetlock(단일 칼럼)과 가장 유사하다.

### Cited Findings
| 지수 | 원자료 | 문서 단위 측정 | 집계/정규화 | 출처 |
|---|---|---|---|---|
| Tetlock (2007) media pessimism | WSJ "Abreast of the Market" 일별 칼럼 1984–1999 | GI Harvard IV-4 77개 범주 단어비율 | PCA 제1요인 = pessimism; Negative/Weak 범주로도 재현 | [Tetlock JF](https://www.columbia.edu/~pt2238/papers/Tetlock_Media_Sentiment_JF.pdf) |
| Garcia (2013) | NYT 금융 칼럼 2개, 1905–2005 | 긍정·부정 단어 비율 | 일별; 경기침체기에 예측력 집중(침체기 1SD 충격 → DJIA 일수익 12bp) | [Garcia WP](https://nbs.rs/export/sites/NBS_site/documents/seminari/2011/DiegoGarcia_wp2.pdf); [Duivenvoorden](https://thesis.eur.nl/pub/36948/Duivenvoorden-B.-348874-.pdf) |
| FEARS (Da, Engelberg & Gao 2015) | Google SVI, 118개 후보어 | 일별 로그차분 | 5% winsorize → 요일·월 계절성 제거 → 표준화 → 동적 30개어 평균 | [FEARS WP](https://academicweb.nd.edu/~zda/FEARS.pdf) |
| EPU (Baker, Bloom & Davis 2016) | 미국 주요 신문 | 경제+불확실성+정책 용어 동시 포함 기사 여부 | 상대빈도; 1985–2009 평균 = 100; 1.2만 건 수작업 검증 | [Davis 2019](https://www.nber.org/papers/w26243.pdf) |
| SF Fed News Sentiment (Shapiro, Sudhof & Wilson) | 24개 미국 신문 경제기사(200단어 이상, 주제=경제, 국가=미국) | 공개 사전 + 자체 뉴스 특화 사전 결합 | 신문 구성 보정 → 기하급수 감쇠 후행 가중평균; 미시간대 소비자심리·컨퍼런스보드 지수와 높은 상관 | [SF Fed](https://www.frbsf.org/research-and-insights/data-and-indicators/daily-news-sentiment-index/); [EL 2017-10](https://www.frbsf.org/economic-research/publications/economic-letter/2017/april/measuring-economic-sentiment-in-news/) |
| 한은 NSI(구, 2022.2 공표) | 포털 경제기사 표본 문장 | 기계학습 긍정/부정/중립 분류 | 긍정−부정 문장 수 차이 지수화, 100 = 장기평균 | [KDI](https://eiec.kdi.re.kr/policy/materialView.do?num=223434) |
| 한은 신NSI(2026.9~) | 광고·홍보 제외, 국내경제 관련 기사 선별 | 한국어 PLM: 경제정보 여부·시점·감성 3과제 | 일별·월별 작성, 매주 월 공표 | [SBS Biz](https://biz.sbs.co.kr/amp/article/20000331956) |
| Baker & Wurgler (2006) (비텍스트) | 6개 시장 프록시 | — | 매크로 직교화 → PC1 | [NBER w13189](https://www.nber.org/system/files/working_papers/w13189/w13189.pdf) |

- SF Fed 자료 출처 표기 불일치: 한 페이지는 Factiva, 이전 Economic Letter는 LexisNexis로 기재. — [SF Fed](https://www.frbsf.org/research-and-insights/data-and-indicators/daily-news-sentiment-index/); [EL 2020-08](https://www.frbsf.org/wp-content/uploads/sites/4/el2020-08.pdf)

### Inferences
- **신NSI의 "시점 분류" 과제는 우리 프로젝트에 직접 시사점**: 유튜버 발언 중 과거 회고("지난주 폭락했죠")와 미래 전망("앞으로 오른다")을 구분하지 않으면 감성이 과거 수익률을 반영(후행)하게 됨. 미래지향 문장만으로 만든 지수를 별도 구성 권장.
- 신NSI의 "경제정보 포함 여부" 필터 ↔ 유튜브 광고·잡담·구독 독려 문장 제거 필터.
- Tetlock처럼 단일 출처 지수이므로, 지수 수준보다 **"평소 대비 이례적 비관/낙관"(z-score 극단값)** 이 더 정보적일 수 있음(Tetlock은 이례적으로 높거나 낮은 비관이 거래량을 예측한다고 보고).

### Gaps
- Garcia(2013)·Tetlock(2007)의 정확한 표준화 절차는 원문 미확인.

---

## 5. 지수의 시계열 진단 (정상성·자기상관·구조변화·지속성·사건 검증)

### Takeaway
예측회귀 전 지수에 대해 ADF/KPSS(정상성), ACF/AR(1) 계수(지속성), 구조변화 검정, 사건 대조를 수행해야 한다. 특히 지속성이 높고 혁신이 수익률 혁신과 상관되면 Stambaugh(1999) 편의가 발생하므로 AR(1) 계수 ρ를 반드시 보고해야 한다.

### Cited Findings
- Stambaugh(1999): 예측변수가 AR(1)이고 그 혁신이 수익률 혁신과 상관될 때 OLS 기울기가 편의되며, 예측변수 지속성이 높을수록 편의가 커진다. 편의 보정 추정치는 대략 β̂ + (상관 항)·(1+3ρ̂)/n 형태. — [arXiv 2212.02239](https://arxiv.org/pdf/2212.02239); [Amihud & Hurvich (NYU)](https://archive.nyu.edu/bitstream/2451/26463/2/02-19.pdf)
- Campbell & Yogo(2006)는 지속성 높은 예측변수(예시: ρ=0.975, 혁신 상관 −0.9)에서도 유효한 검정을 제안. — [Campbell & Yogo 2006 JFE](https://www.bauer.uh.edu/rsusmel/phd/Campbell-Yogo_2006_JFE.pdf)
- Amihud–Hurvich는 다변수 예측변수로 축소편의(reduced-bias) 방법을 확장. — [Amihud & Hurvich (NYU)](https://archive.nyu.edu/bitstream/2451/26463/2/02-19.pdf)
- 지수 타당성 검증 선례: SSW 지수는 설문기반 소비자심리지수들과 높은 상관, EPU는 1.2만 건 수작업 판독, 신NSI는 설문 심리지수에 대한 선행성 확인. — [SF Fed](https://www.frbsf.org/research-and-insights/data-and-indicators/daily-news-sentiment-index/); [Davis 2019](https://www.nber.org/papers/w26243.pdf); [SBS Biz](https://biz.sbs.co.kr/amp/article/20000331956)
- 한은 NSI는 2022년 10월 81.25로 급락(연준 긴축 우려, 코로나 초기 이후 최저) — 사건 대조 검증용 외부 벤치마크 예시. — [이코노미스트](https://economist.co.kr/article/view/ecn202211030009); [이투데이](https://www.etoday.co.kr/news/view/2188225)

### Inferences
- **진단 체크리스트:**
  1. 기술통계: 기간별 영상 수·문장 수, 평균·SD·왜도·첨도, 공백 기간 비율.
  2. 정상성: ADF(H0: 단위근)와 KPSS(H0: 정상)를 **함께** 사용 — ADF 기각 & KPSS 비기각이면 정상. 둘 다 기각/비기각이면 "근-단위근(near unit root)"으로 보고 차분 버전 병행. 표본이 짧으면(월 60개) 검정력이 매우 낮다는 점 명시.
  3. 자기상관: ACF/PACF, Ljung–Box, AR(1) ρ̂. 감쇠가중·이동평균 지수는 구조적으로 ρ가 높아짐(7일 MA면 인접일 겹침 6/7) → **예측회귀에는 비평활(raw) 지수 사용 또는 비중첩 표본** 권장.
  4. 구조변화: Bai–Perron 다중 구조변화, Chow(알려진 시점: 예 채널 구독자 급증, 진행 방식 변경, 2020 코로나, 2021 동학개미), CUSUM. 채널 성장기에 톤 수준이 바뀌었다면 롤링 표준화나 구간 더미 고려.
  5. Stambaugh 위험 평가: ρ̂와 corr(ε_S, ε_r)를 보고; ρ̂가 크고(>0.9) 상관이 크면 Amihud–Hurvich 보정 또는 Campbell–Yogo 검정 필요(검정은 별도 담당 범위).
  6. 외부 타당성: 한은 NSI(일별·월별, ECOS), VKOSPI, KOSPI 수익률과의 동시·시차 상관; 알려진 사건(2020.3 코로나 폭락, 2022 긴축, 2024.8.5 폭락, 2025–26 '오천피' 랠리 등) 주변에서 지수가 기대 방향으로 움직이는지 시각화.
  7. 수작업 검증: EPU처럼 무작위 문장 수백 개를 팀원이 라벨링해 FinBERT 정확도 및 지수 상관 확인.
- 유튜버 감성이 **과거 수익률에 반응**하는지(ρ와 함께 S_t on r_{t−1..t−k} 회귀)를 먼저 확인해야 역지표 해석이 가능.

### Gaps
- 텍스트 감성지수 자체의 전형적 AR(1) 계수 값을 체계적으로 보고한 출처는 찾지 못함.

---

## 6. 종목-월(또는 종목-주) 감성 패널 구축 (희소 언급)

### Takeaway
종목 언급은 매우 희소하므로 "종목-기간에 언급이 있을 때만 관측치"로 두는 불균형 패널이 기본이며, 최소 언급 기준(예: 문장 ≥ N개 또는 영상 ≥ 1편)과 언급 여부 더미를 분리해 "언급 효과(주의/attention)"와 "톤 효과"를 구분해야 한다. Chen et al.(2014)은 종목 단위 글 톤을 이벤트(글 게시) 기준으로 측정한 선례다.

### Cited Findings
- Chen, De, Hu & Hwang(2014)은 2005–2012년 7,000개 이상 기업에 대해 Seeking Alpha 글·댓글의 부정어 비율로 종목 단위 의견을 측정하고, 이후 초과수익률을 예측(글 1%p ↑ → −0.38%, 댓글 −0.19%). — [CFA Institute 요약](https://rpc.cfainstitute.org/research/cfa-digest/2014/10/wisdom-of-crowds-the-value-of-stock-opinions-transmitted-through-social-media-digest-summary); [RePEc](https://econpapers.repec.org/RePEc:oup:rfinst:v:27:y:2014:i:5:p:1367-1403.)
- Antweiler–Frank bullishness 지수는 카운트 기반이라 메시지 수가 적은 종목·기간에서 값이 0 근처로 수축하고, 메시지 수 증가 시 agreement와의 기계적 상관이 커짐. — [Frontiers in Psychology (2022)](https://www.frontiersin.org/articles/10.3389/fpsyg.2022.957323)

### Inferences
- **패널 구축 절차(권장):**
  1. 종목 식별: 문장 단위 NER + KRX 종목명/약칭/티커 사전 매칭(예: "삼전"→삼성전자), 동음이의 수동 검토.
  2. 종목-문장 감성: 해당 종목이 언급된 문장(±1문장 문맥) 점수만 사용(aspect-based). 영상 전체 톤을 종목에 귀속시키지 말 것.
  3. 종목-기간 집계: S_{i,t} = 순 톤 또는 평균 확률차; N_{i,t} = 언급 문장 수; D_{i,t} = 1[N_{i,t} ≥ k].
  4. 최소 기준: k=1(영상 1편 이상 or 문장 3개 이상) 기본, k=3/5로 강건성. 기준 미달은 결측(0 아님).
  5. 수축 추정(shrinkage): 언급이 적은 종목-기간 점수를 시장 평균 쪽으로 당김 — S̃_{i,t} = (N_{i,t}·S_{i,t} + m·S̄_t)/(N_{i,t} + m) (베이지안 평균, m은 사전 강도). Antweiler–Frank의 "+1"도 같은 직관(라플라스 스무딩).
  6. 이벤트 방식 대안: 패널 대신 "언급 영상 게시일 = 이벤트일"로 두고 이후 [+1, +5], [+1, +20] 거래일 누적초과수익률(CAR)을 보는 이벤트 스터디 구조가 희소 데이터에 더 적합(Chen et al. 방식과 유사).
  7. 종목 내 표준화: 종목별로 톤 기준선이 다르면(예: 유튜버가 특정 종목을 늘 칭찬) 종목 내 확장창 demeaning을 고려하되, 언급 횟수가 적으면 불안정하므로 전 종목 풀링 표준화가 현실적.
- 시장 지수와 종목 패널의 관계: 시장 지수 = 시장/거시 관련 문장 톤(종목 언급 문장 제외 버전 포함)으로 별도 구성해 KOSPI 검정에 사용, 종목 패널은 종목별 수익률 검정에 사용.

### Gaps
- 유튜브/소셜미디어 종목 감성 연구에서 최소 언급 기준을 표준으로 제시한 문헌은 확인하지 못함(통상 연구별 임의 선택으로 보임).
- Chen et al.(2014)의 종목-기간 집계 세부(기사 간 평균 방식)는 원문 미확인.
