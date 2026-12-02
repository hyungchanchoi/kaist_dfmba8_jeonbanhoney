# 텍스트 감성지수의 역지표(contrarian) 예측력 검증: 계량·통계 방법론 가이드

> 범위: 가설검정 단계만 다룬다 (텍스트 추출·감성 점수화·지수 구축은 다른 노트에서 다룸).
> 대상 설계: 월 t 톤 → 월 t+1 초과수익, 톤 상·하위 포트폴리오 H−L CAPM 알파, 시장 톤 → 다음 달 KOSPI 초과수익, pre-trend 점검, 검정력 분석, 결정 규칙(지지 / 기각 / 판단 보류).
> 표기: S_t = 감성지수(양수 = 낙관), r_{t+h} = h기 후 (초과)수익. **역지표 가설은 H1: b < 0** (낙관 후 저조한 수익).
> 조사 환경 메모: 이번 세션에서는 웹 검색만 가능했고 columbia.edu, statsmodels.org, bashtage.github.io(linearmodels 문서) 등 원문 페이지 fetch가 네트워크 정책으로 차단되었다. 아래 수식 중 원문 검색 스니펫으로 확인한 것과 표준 교과서 지식에 근거한 것을 구분해 표시했다("[표준식]" = 이번 세션에서 원문 대조는 못 한 표준 결과).

---

## 1. 예측 회귀 r_{t+h} = a + b·S_t + controls + e : HAC 표준오차, 중첩 구간, Stambaugh 편의, IVX/ARM, 부트스트랩

### Takeaway
기본식은 OLS + Newey-West(HAC) SE로 추정하되, 감성지수가 지속성(persistence)이 높고 그 혁신(innovation)이 수익 혁신과 상관되면 OLS 계수는 소표본에서 편의(Stambaugh bias)가 생기고 t검정의 크기(size)가 왜곡된다. 월간 소표본(수십 개월 수준)인 이 프로젝트에서는 (i) Amihud-Hurvich 편의 보정 또는 IVX, (ii) 귀무가설 하의 잔차 부트스트랩(wild/block)으로 p-value를 재계산하는 것이 필수에 가깝다.

### Cited Findings
- Stambaugh(1999): 수익 오차 u와 예측변수 AR(1) 오차 v의 공분산 σ_uv ≠ 0이면 유한표본에서 OLS β̂는 편의를 가지며 E(β̂ − β) = φ·E(ρ̂ − ρ), φ = σ_uv/σ_v² 이다. 원 논문: Journal of Financial Economics 54 (1999), 375–421 — [Amihud & Hurvich 워킹페이퍼(NYU)](https://archive.nyu.edu/bitstream/2451/26463/2/02-19.pdf); [Amihud-Hurvich 2004 JFQA](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/predictive-regressions-a-reducedbias-estimation-method/AA5196B4F2DB341EF37D20A9D592770F)
- [표준식] AR(1) 계수의 Kendall 편의 E(ρ̂ − ρ) ≈ −(1+3ρ)/T 를 대입하면 E(β̂ − β) ≈ −(σ_uv/σ_v²)(1+3ρ)/T. (검색 결과는 φ·E(ρ̂−ρ) 구조만 확인, (1+3ρ)/T 항은 원문 대조 필요) — [NYU archive](https://archive.nyu.edu/bitstream/2451/26345/2/02-07.pdf)
- 장기(horizon J) 버전의 편의도 ρ, 상관, T 및 J의 함수이며 J=1일 때 단기 공식으로 환원된다 — [NBER w27410](https://nber.org/system/files/working_papers/w27410/w27410.pdf)
- Amihud & Hurvich(2004) "Predictive Regressions: A Reduced-Bias Estimation Method", JFQA 39(4) 813–841: 예측변수 AR 오차의 프록시(v̂^c_t)를 회귀식에 추가하는 방식으로 편의를 줄이고, OLS와 보정추정량의 편의식 및 휴리스틱 SE를 제시; 다중 예측변수로 확장. 실증에서 OLS로 유의하던 일부 예측변수가 보정 후 비유의해졌다 — [Cambridge](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/predictive-regressions-a-reducedbias-estimation-method/AA5196B4F2DB341EF37D20A9D592770F); [NYU WP](https://archive.nyu.edu/bitstream/2451/26317/2/04-01.pdf)
- Amihud, Hurvich & Wang(2005)은 이를 augmented regression method(ARM)라 부르고 가설검정에 사용 — [NYU "Hypothesis Testing in Predictive Regressions"](https://archive.nyu.edu/bitstream/2451/26555/2/FIN-04-030.pdf)
- IVX(Magdalinos & Phillips 2009; Kostakis, Magdalinos & Stamatogiannis 2015): 지속적·내생적 예측변수에서도 단기·장기 예측회귀 계수에 대해 혼합정규(mixed normal) 극한분포를 갖는 검정을 제공하며 다중 회귀변수를 수용 — [Essex repository](https://repository.essex.ac.uk/35206/1/1-s2.0-S0304407622000586-main.pdf); [Banco de Portugal WP](https://www.bportugal.pt/sites/default/files/anexos/papers/wp201605.pdf)
- IVX 한계: 매우 지속적·내생적 회귀변수에서 단측 대립가설 검정은 2015년 보정 후에도 크기 왜곡이 크며, 2015 정칙조건은 무조건부 동분산을 가정 — [Essex repository (2022 JoE)](https://repository.essex.ac.uk/35206/1/1-s2.0-S0304407622000586-main.pdf)
- Phillips & Lee(2013)은 IVX를 장기(long-horizon) 예측으로 확장 — [UW Econ PDF](https://econ.washington.edu/sites/econ/files/documents/research/phillipslee_2013_joe.pdf)
- R 패키지 `ivx`가 KMS(2015) IVX를 구현 (Python 공식 구현은 확인 못 함) — [CRAN ivx README](https://search.r-project.org/CRAN/packages/ivx/readme/README.html)

### Inferences
**(a) 기본 추정식과 HAC SE**
- 식: r^e_{i,t+1} = a + b·S_t + γ'X_t + ε_{t+1}. 시장 수준: r^e_{KOSPI,t+1} = a + b·Tone_t + γ'X_t + ε.
- [표준식] Newey-West(1987) 분산: Ŝ = Γ̂_0 + Σ_{j=1}^{L} (1 − j/(L+1))(Γ̂_j + Γ̂_j'), Bartlett 커널. 대역폭 경험칙 L = floor(4(T/100)^{2/9}) 또는 floor(0.75·T^{1/3}).
- statsmodels: `sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": L, "use_correction": True})`. 소표본에서는 `use_t=True`로 t분포 사용 권장.
- **중첩 구간(overlapping horizon)**: h>1개월 누적수익 r_{t→t+h}를 월간 샘플링하면 오차가 MA(h−1)를 가지므로 maxlags ≥ h−1 필요. 그러나 NW는 h가 T에 비해 클 때 과대기각하는 것으로 알려져 있어(Hodrick 1992, Ang-Bekaert 2007 계열 문헌의 표준 결론 — 이번 세션 원문 미확인), (i) Hodrick(1992) 1B SE, (ii) 비중첩 표본 병행, (iii) 부트스트랩을 함께 보고한다. 이 프로젝트의 핵심 검정은 h=1(비중첩)이므로 중첩 문제는 보조 분석(h=3,6)에서만 발생.

**(b) Stambaugh 편의의 방향 — 역지표 가설에 특히 중요**
- 감성지수는 대개 수익과 같은 방향으로 움직인다(좋은 수익 → 낙관 증가)이므로 σ_uv > 0 일 가능성이 높다. ρ̂의 하방편의(E(ρ̂−ρ)<0)와 결합하면 E(β̂−β) = φ·E(ρ̂−ρ) < 0, 즉 **OLS가 b를 음(−)의 방향으로 편향** → 역지표 결론을 거짓으로 강화할 위험. (배당수익률 예측의 경우 σ_uv<0이라 양의 편의가 생기는 것과 반대.) 따라서 이 프로젝트에서 Stambaugh 보정은 "보수적 방향"의 핵심 robustness다.
- 진단: (1) S_t의 AR(1) ρ̂와 반감기; (2) 잔차 상관 corr(û_t, v̂_t). ρ̂ < 0.5 이고 corr이 작으면 편의는 무시 가능한 수준.

**(c) Amihud-Hurvich ARM 구현 단계 (Python, 직접 구현)**
1. S_t = θ + ρ S_{t−1} + v_t 를 OLS로 추정 → ρ̂.
2. 편의보정 ρ̂^c = ρ̂ + (1+3ρ̂)/T + 3(1+3ρ̂)/T² [표준식, AH 2004의 보정식 — 원문 대조 권장].
3. v̂^c_t = S_t − θ̂^c − ρ̂^c S_{t−1}.
4. r_{t+1} = a + b S_t + φ v̂^c_{t+1} + e 를 OLS → b̂^c. SE는 AH의 공식(φ̂² 항을 반영) 사용.

**(d) IVX 구현**: Python에는 성숙한 패키지가 없어 (i) R `ivx` 패키지를 rpy2로 호출하거나 (ii) KMS(2015) 식을 직접 구현. 단측검정(b<0)에서의 크기 왜곡 문헌을 고려해 **양측 Wald 결과를 주로 보고**하고 부호는 점추정치로 판단.

**(e) 소표본 부트스트랩 (권장 주 검정)**
- 귀무 하 잔차 부트스트랩(Nelson-Kim 1993 / Kothari-Shanken 방식, 표준 기법): H0: b=0 하에서 r_t = a + u_t, S_t = θ + ρS_{t−1} + v_t 를 추정하고 (û_t, v̂_t)를 **쌍으로** 재표본(상관 유지)하여 인공 데이터 생성 → b̂*의 분포 → p = Pr(t* ≤ t_obs). 이분산·군집 변동성이 있으면 wild bootstrap(Rademacher), 계열상관이 남으면 stationary/moving block bootstrap(`arch.bootstrap.StationaryBootstrap`).
- T가 작을 때(예: 36~60개월) 점근 p-value보다 이 부트스트랩 p-value를 결정 규칙의 기준으로 삼는 것을 권장.

### Gaps
- Newey-West 원문(Econometrica 1987)과 Hodrick(1992), Ang-Bekaert(2007)의 과대기각 수치는 이번 세션에서 원문 확인 못 함.
- AH(2004) 보정식의 정확한 2차항과 SE 공식은 원문 PDF 확인 필요(fetch 차단).
- Python IVX 구현체의 존재·품질은 확인 못 함.

---

## 2. 역지표(contrarian) 예측 vs 반응적(reactive)/추세추종 구분: 역방향 회귀, 리드-래그, Granger, VAR/IRF (Tetlock 2007), 모멘텀·반전 통제

### Takeaway
"낙관 후 하락"은 (i) 감성이 미래를 거꾸로 예측(진정한 역지표), (ii) 감성이 과거 상승에 반응했고 이후 단기 반전/평균회귀가 일어난 것(반응+반전), 두 경우 모두에서 관찰될 수 있다. 구분하려면 S_t를 과거 수익에 회귀(반응성 측정)하고, 수익 예측식에 과거 수익(모멘텀·반전)을 통제한 뒤에도 b<0이 남는지 확인하며, Tetlock(2007)식 VAR과 충격반응함수(IRF)로 "가격압력 → 반전" 패턴을 본다.

### Cited Findings
- Tetlock(2007, JF 62(3) 1139–1168)은 WSJ 칼럼에서 만든 미디어 비관도와 VAR 모형으로, 높은 비관도가 시장 가격의 하방 압력을 예측하고 이후 펀더멘털로 회귀(반전)함을 보였다; 비관도의 극단값은 높은 거래량을 예측; 미디어 내용이 펀더멘털에 대한 새 정보를 담는다는 가설은 기각되어 투자자 감성/비정보 거래의 프록시로 해석 — [Columbia Business School 요약](https://business.columbia.edu/faculty/research/giving-content-investor-sentiment-role-media-stock-market); [SSRN 685145](https://papers.ssrn.com/abstract=685145); [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:62:y:2007:i:3:p:1139-1168)
- Tetlock의 결과는 비관도 공개와 수익 측정 창 사이에 상당한 시차를 두어도 유지된다 — [Columbia 요약](https://business.columbia.edu/faculty/research/giving-content-investor-sentiment-role-media-stock-market)
- 원문 PDF(대체 호스팅) — [UTS 사본](https://www.uts.edu.au/globalassets/sites/default/files/adg_cons2015_tetlock-journal-of-finance-2007.pdf)
- Garcia의 연구: 뉴스 효과가 이후 며칠간 부분 반전되어 비정보적 영향과 부합 — [Garcia, media paper](https://leeds-faculty.colorado.edu/garcia/media_v33.pdf)

### Inferences
**(a) 반응성(reactivity) 회귀** — 감성이 과거 수익을 따라가는가?
- S_t = c + Σ_{k=1}^{K} δ_k r_{t−k} + η_t (월간 K=1~3, 또는 r_{t−12→t−1}). δ>0 유의 → 유튜버가 추세를 따라간다(trend-chasing).
- 이 자체는 역지표 가설과 양립 가능하다. 핵심은 **과거 수익을 통제한 뒤에도 S_t가 r_{t+1}을 음으로 예측하는가**.

**(b) 통제된 예측회귀**
- r_{t+1} = a + b S_t + c_1 r_t + c_2 r_{t−12→t−2} (모멘텀) + c_3 r_{t}(단기 반전, 개별주) + γ'X + e.
- b가 통제 후 0으로 수렴 → "역지표"는 모멘텀/반전의 재포장일 뿐. b<0 유지 → 감성의 고유(incremental) 정보.
- 대안: S_t를 과거 수익에 회귀한 잔차 S^⊥_t(직교화된 감성, "abnormal tone")를 예측변수로 사용. 프로젝트의 **pre-trend check**를 이 틀로 공식화할 것: 영상 공개 전 [−20,−1]일 누적수익이 톤과 상관되는지.

**(c) Granger 인과 및 VAR (Tetlock식)**
- [표준식, Tetlock 2007 구조] r_t = α_1 + β_1·L5(r_t) + γ_1·L5(S_t) + δ_1·L5(r²_t) + λ_1·Exog_{t−1} + ε_{1t}; S_t = α_2 + β_2·L5(r_t) + γ_2·L5(S_t) + δ_2·L5(r²_t) + λ_2·Exog_{t−1} + ε_{2t}. (일별 5개 시차; Exog = 요일·1월 더미, 거래량, 변동성 등. 정확한 사양은 원문 미확인.)
- 검정: H0: γ_1 = 0 (감성 → 수익 Granger 비인과), H0: β_2 = 0 (수익 → 감성). 역지표 패턴: γ_1의 첫 시차 계수 음(−)이고 이후 시차 합이 0 근처면 "일시적 가격압력+반전"(Tetlock식 감성), 합이 유의한 음이면 지속적 역예측.
- 월간 데이터에서는 시차 1~3, 표본이 작아 자유도 손실이 크다 → 일·주 단위 VAR을 보조로.
- statsmodels: `from statsmodels.tsa.api import VAR; res = VAR(df[["ret","tone"]]).fit(maxlags=5, ic="aic"); res.test_causality("ret", ["tone"], kind="f"); irf = res.irf(10); irf.plot(orth=True)`. 외생변수는 `VAR(endog, exog=...)`. 단일 방정식 Granger: `statsmodels.tsa.stattools.grangercausalitytests`.
- 주의: (i) 직교화 IRF는 변수 순서(Cholesky)에 의존 → 감성 먼저/수익 먼저 둘 다 보고, 또는 generalized IRF; (ii) 비정상성 점검(ADF/KPSS) 후 수준 VAR; (iii) Granger 인과 ≠ 경제적 인과.

**(d) 리드-래그 상관 그림**: corr(S_t, r_{t+k}), k = −6…+6을 신뢰구간(부트스트랩)과 함께 그리면 "과거 수익에 반응(k<0 양수) + 미래 수익 역예측(k>0 음수)" 패턴을 한눈에 보여 발표용으로 유용.

### Gaps
- Tetlock(2007)의 VAR 정확한 계수(예: 비관도 1σ당 다음날 다우 수익 bp)와 반전 기간은 원문 접근 차단으로 확인 못 함.
- 한국 유튜브/개인투자자 대상 동일 VAR 적용 사례는 조사하지 못함.

---

## 3. 영상 공개일 기준 이벤트 스터디

### Takeaway
개별 종목 언급 영상에 대해 시장모형(KOSPI 벤치마크)으로 비정상수익(AR)을 구하고, 단기 반응 창 [0,+1]과 사후 표류/반전 창 [+2,+20]을 분리해 CAR·BHAR을 계산한 뒤, CAR을 감성 점수에 회귀해 "긍정 톤일수록 사후 CAR이 낮은가"를 검정한다. 한 영상이 여러 종목을 언급하거나 같은 날 여러 영상이 겹치는 **사건일 군집(event-date clustering)**은 횡단면 상관을 유발하여 표준 검정을 과대기각시키므로 Kolari-Pynnönen 보정(Adj-BMP) 또는 calendar-time 포트폴리오로 대응해야 한다.

### Cited Findings
- Kolari & Pynnönen(2010, RFS 23(11) 3996–4025)은 BMP(1991) t통계량을 비정상수익 간 횡단면 상관을 반영하도록 수정(Adj-BMP)했고, 이 통계량이 포트폴리오 방법 등 대안보다 우수하다고 보고 — [SSRN 1830364](https://papers.ssrn.com/abstract=1830364); [IDEAS](https://ideas.repec.org/a/oup/rfinst/v23y2010i11p3996-4025.html)
- 비교적 낮은 횡단면 상관도 귀무가설 과대기각을 심각하게 유발; 0.05 수준의 사소한 상관도 검정을 크게 과대기각 쪽으로 편향시킬 수 있다 — [core.ac.uk](https://core.ac.uk/download/270104385.pdf); [core.ac.uk](https://core.ac.uk/download/237670625.pdf)
- 같은 저자들의 워킹페이퍼는 Patell 및 BMP 통계량 모두에 대한 횡단면 상관 보정을 도출 — [core.ac.uk 33737431](https://core.ac.uk/download/33737431.pdf); [Univ. of Vaasa repository](https://osuva.uwasa.fi/items/fc17bfa6-99b7-4422-8557-58db2191ef1a/full)
- KP 보정은 사건일이 완전 군집인 경우에 유용하며, 부분 군집 상황은 Kolari et al.(2018)의 추가 보정이 다룸 — [core.ac.uk 521286344](https://core.ac.uk/download/521286344.pdf)
- Barber & Lyon(1997): 장기 검정의 세 가지 편의 = 신규상장(new listing), 리밸런싱, 왜도(skewness, 장기 AR이 양의 왜도); 통제기업(control firm) 방식이 잘 규정된 검정통계량을 낸다 — [Barber-Lyon 1997 PDF](https://trevcan.duckdns.org/files/trevor/papers/emintham-Papers/Barber%2CLyon-%20Detecting%20long-run%20abnormal%20stock%20returns.pdf); [Exeter](https://ore.exeter.ac.uk/rest/bitstreams/40771/retrieve)
- Lyon, Barber & Tsai(1999): 왜도조정 t통계량 또는 경험적(부트스트랩) 분포 기반 추론, 그리고 calendar-time 포트폴리오의 시계열 t통계량; 무작위 표본에서는 둘 다 잘 작동하나 비무작위 표본에서는 오설정이 만연 — [IDEAS](https://ideas.repec.org/a/bla/jfinan/v54y1999i1p165-201.html)
- Fama(1998), Mitchell & Stafford(2000)는 calendar-time 포트폴리오 접근을 지지; 단 포트폴리오 내 기업 수의 시간변화가 문제될 수 있음; Loughran & Ritter(2000)는 가치가중·calendar-time 방식의 편의를 비판 — [Exeter](https://ore.exeter.ac.uk/rest/bitstreams/40771/retrieve); [Kothari & Warner, BU](https://www.bu.edu/econ/files/2011/01/KothariWarner2.pdf)

### Inferences
**(a) 비정상수익** [표준식, MacKinlay 1997 J. Econ. Lit.]
- 추정창 예: [−250,−31] 거래일(영상 이전, 사건창과 겹치지 않게; 다른 언급 영상이 추정창에 있으면 제외/더미 처리).
- 시장모형: R_{i,τ} = α_i + β_i R_{KOSPI,τ} + ε_{i,τ}; AR_{i,τ} = R_{i,τ} − α̂_i − β̂_i R_{m,τ}. 코스닥 종목은 KOSDAQ 지수를 벤치마크로, 대안으로 시장조정모형(AR = R_i − R_m), 규모·BM 매칭 포트폴리오.
- CAR_i(τ1,τ2) = Σ_{τ=τ1}^{τ2} AR_{i,τ}; BHAR_i = Π(1+R_{i,τ}) − Π(1+R_{bench,τ}).
- 창: [−5,−1](pre-trend/정보유출), [0,+1](즉각 반응; 업로드 시각이 장 마감 이후면 사건일 0 = 다음 거래일로 정렬), [+2,+20](사후 반전/표류 — 역지표 가설의 핵심 창), [+2,+60](장기, BHAR 권장).

**(b) 검정통계량** [표준식]
- 횡단면 t: t = mean(CAR)/(s(CAR)/√N).
- Patell(1976): SAR_{i,τ} = AR_{i,τ}/s_i(예측오차 보정 포함), Z = Σ_i SCAR_i / √(Σ_i (L_i−2)/(L_i−4)).
- BMP(1991): 표준화 CAR의 횡단면 분산을 사용 → 사건유발 분산 증가에 강건. t_BMP = mean(SCAR)·√N / s(SCAR).
- Adj-BMP(KP 2010): t_adj = t_BMP · √((1 − r̄)/(1 + (N−1) r̄)), r̄ = 추정창 잔차의 평균 횡단면 상관.
- Corrado(1989) 순위검정 / Corrado-Zivney 부호·순위: 비정규·이상치에 강건 → 개별 소형주 언급이 많은 경우 필수 병행.
- Python: 전용 패키지가 빈약하므로 pandas로 직접 구현 권장 (`eventstudy` 등 서드파티 패키지는 품질 미확인).

**(c) 감성–CAR 횡단면 회귀 (역지표의 직접 검정)**
- CAR_i[+2,+20] = a + b·Tone_i + c·CAR_i[−20,−1] + d·CAR_i[0,+1] + γ'(size, BM, 변동성, 거래량, 언급 빈도) + 월/연 FE + e_i.
- H1: b<0. 사전 수익(CAR[−20,−1]) 통제는 섹션 2의 반응성 문제를, CAR[0,+1] 통제는 "즉각 반응 후 반전" 구조를 분리.
- SE는 **사건일(또는 영상 ID)·종목 이중 군집** (`linearmodels` 또는 statsmodels `cov_type="cluster", cov_kwds={"groups": g}`; 이중군집은 statsmodels에서 groups에 2열 배열 전달).

**(d) 군집 대응**: 같은 영상이 여러 종목 언급 → 동일 사건일 완전 군집 → Adj-BMP, 또는 영상 단위로 동일가중 포트폴리오 CAR을 만들어 영상을 관측 단위로 사용, 또는 calendar-time 포트폴리오(섹션 4).

### Gaps
- MacKinlay(1997), Patell(1976), BMP(1991), Corrado(1989) 원문 수식은 이번 세션에서 원문 대조하지 못했다([표준식]으로 표기).
- 한국 시장 이벤트 스터디에서 KOSPI vs. KOSDAQ 벤치마크 선택에 관한 연구 근거는 찾지 못함.

---

## 4. 포트폴리오 접근: 롱숏 감성 포트폴리오, CAPM/FF/Carhart 알파, 한국 팩터 데이터, calendar-time

### Takeaway
매월 직전 월 톤으로 언급 종목을 정렬해 상위(H)·하위(L) 포트폴리오를 만들고 H−L 수익을 팩터 모형에 회귀한 절편(알파)이 음(−)인지 검정한다(calendar-time 방식이므로 사건 군집 문제를 자동 흡수). 한국 팩터는 Ken French 라이브러리의 신흥시장 데이터에 한국이 포함되나 지역(Emerging) 단위·USD 기준이어서, KOSPI 원화 기준 SMB/HML/UMD는 FnGuide/DataGuide 또는 KRX 데이터로 직접 구성하는 것이 일반적이다.

### Cited Findings
- Ken French Data Library의 신흥시장 Fama/French 5팩터 데이터는 한국(South Korea)을 포함 국가 목록에 두며, 매년 6월 말 국가별로 시가총액 2그룹 × B/M·OP·INV 3그룹으로 정렬해 구성; 수익은 USD 기준이고 시장 = 지역 가치가중 시장 − 미국 1개월 T-bill; 페이지 표시 기간은 1989년 7월–2024년 3월(갱신 여부 확인 필요) — [French: Emerging 5 Factors](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_5emerging.html); [Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.French/data_library.html)
- 한국은 French 선진시장(Developed) 국가 목록에 포함되지 않는다 — [French: Developed](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_developed.html)
- Mitchell & Stafford(2000), Fama(1998)는 calendar-time 포트폴리오 접근을 지지 — [Exeter](https://ore.exeter.ac.uk/rest/bitstreams/40771/retrieve)

### Inferences
- [표준식] H−L_t = α + β_MKT·MKT_t + s·SMB_t + h·HML_t + m·UMD_t + e_t; H0: α=0, H1(역지표): α<0. NW SE (lags 3~6).
- 한국 팩터 구성 실무: FnGuide DataGuide에서 시가총액·장부가·수익률을 받아 6월 말 기준 2×3 정렬(Fama-French 1993 절차). 무위험수익률: CD 91일물 또는 통안채 (한국은행 ECOS). KRX 정보데이터시스템에서도 지수·시총 획득 가능. 일부 국내 학계(예: 한국증권학회지 논문들)가 자체 구성 팩터를 쓰지만 공개 다운로드 가능한 "공식" 한국 FF 팩터는 이번 조사에서 찾지 못함.
- 프로젝트 함의: French의 Emerging 팩터는 한국 비중이 일부일 뿐이고 USD 기준이므로, 최소한 **KOSPI 초과수익 CAPM**을 주결과로, 자체 구성 SMB/HML/UMD를 robustness로 두는 것이 현실적.
- 포트폴리오 설계 주의: (i) 월별 언급 종목 수가 적으면 H·L이 1~3종목 → 개별 노이즈 지배; 3분위나 중앙값 분할, 또는 톤 가중(rank-weighted) 롱숏으로 대체. (ii) 언급 종목이 없는 달은 포트폴리오 공백 → 그 달은 0이 아니라 결측 처리하고 유효 개월 수 보고. (iii) 동일가중/가치가중 모두 보고 (Loughran-Ritter 비판 고려). (iv) 보유기간 1개월 이외 3·6개월 중첩(Jegadeesh-Titman식) 포트폴리오는 calendar-time으로 평균.
- Python: `statsmodels.formula.api.ols("hl ~ mkt + smb + hml + umd", df).fit(cov_type="HAC", cov_kwds={"maxlags":4})`; French 데이터는 `pandas_datareader.famafrench` 로 로드 가능.

### Gaps
- 공개 다운로드 가능한 한국(원화, KOSPI) Fama-French/Carhart 팩터 데이터셋의 존재를 확인하지 못함 (FnGuide 유료 제공 여부 미확인).
- French 신흥시장 데이터의 최신 갱신 시점(2024년 3월 이후)은 미확인.

---

## 5. 패널 회귀(종목 FE·시간 FE, 군집 SE)와 Fama-MacBeth

### Takeaway
종목-월 패널에서 r_{i,t+1} = α_i + λ_t + b·Tone_{i,t} + γ'X_{i,t} + e를 추정하면 시간 FE(λ_t)가 시장 전체 움직임을 제거해 "같은 달 다른 종목 대비 상대적" 역예측을 검정하게 된다(시장 수준 역지표 검정과는 다른 질문). SE는 종목·시간 이중군집, 또는 Fama-MacBeth + NW로 보고한다.

### Cited Findings
- linearmodels `PanelOLS.fit`은 `cov_type="clustered"`로 1·2방향 군집을 지원하며 예시는 `mod.fit(cov_type="clustered", cluster_entity=True)` (entity_effects=True 모형) — [PanelOLS.fit 문서](https://bashtage.github.io/linearmodels/panel/panel/linearmodels.panel.model.PanelOLS.fit.html); [PanelOLS](https://bashtage.github.io/linearmodels/panel/panel/linearmodels.panel.model.PanelOLS.html)
- 효과와 같은 변수로 군집할 경우(예: entity FE + entity cluster) 효과 추정 자유도는 소표본 보정에서 차감되지 않는다 — [linearmodels Formulas](https://bashtage.github.io/linearmodels/panel/mathematical-formula.html)
- PanelOLS는 최대 2개의 효과(entity, time)를 허용 — [linearmodels 예제](https://bashtage.github.io/linearmodels/panel/examples/examples.html)
- linearmodels.panel은 FamaMacBeth 모형과 FamaMacBethCovariance를 포함 — [linearmodels source](https://bashtage.github.io/linearmodels/_modules/linearmodels/panel/model.html)

### Inferences
- 코드: `from linearmodels.panel import PanelOLS, FamaMacBeth; df = df.set_index(["ticker","month"]); PanelOLS.from_formula("ret_f1 ~ tone + mom + rev + size + EntityEffects + TimeEffects", df).fit(cov_type="clustered", cluster_entity=True, cluster_time=True)`.
- **Nickell 편의 주의**: 종목 FE + 짧은 T 패널에서 종속변수 시차(r_{i,t})를 통제하면 편의 발생. 개별 종목의 월 수가 적으면 종목 FE 대신 산업 FE나 FE 없는 모형을 병행.
- **불균형/희소 패널**: 유튜버가 언급한 종목만 들어가므로 선택편의(관심 종목 = 최근 급등주). 비언급 종목을 Tone=0(또는 결측+언급더미)으로 포함한 전체 유니버스 패널을 대안으로 → "언급 자체 효과"와 "톤 효과" 분리: r = … + b1·Mention + b2·Mention×Tone.
- Fama-MacBeth [표준식]: 매월 횡단면 회귀 r_{i,t+1} = a_t + b_t Tone_{i,t} + … → b̄ = (1/T)Σb_t, SE = s(b_t)/√T (NW 보정 가능: `FamaMacBeth.from_formula(...).fit(cov_type="kernel", kernel="bartlett")` — 옵션명은 문서 fetch 차단으로 미확인). 월별 언급 종목 수가 적으면(예: <10) 횡단면 회귀가 불안정하므로 최소 종목 수 미달 월은 제외.
- 시간 FE 패널의 b는 Fama-MacBeth b̄와 개념적으로 유사(횡단면 변동만 사용)하나 가중치가 다름; 두 결과가 같은 부호인지 확인.

### Gaps
- linearmodels FamaMacBeth.fit의 정확한 cov_type 인자(kernel/bandwidth)는 문서 접근 차단으로 확인 못 함.

---

## 6. 방향 적중률 검정: 이항검정, Pesaran-Timmermann, 기준률 비교

### Takeaway
"역으로 하면 X% 맞았다"는 원시 적중률은 시장의 상승 기준률(base rate)과 신호의 낙관 비율에 크게 좌우된다. 예컨대 상승장에서 유튜버가 대부분 비관적이었다면 역신호(=대부분 매수)는 아무 정보 없이도 높은 적중률을 얻는다. 따라서 p₀=0.5 이항검정이 아니라 독립성 하의 기대적중률과 비교하는 Pesaran-Timmermann(PT) 검정을 써야 한다.

### Cited Findings
- PT(1992) 통계량: 관측 적중률 p̂ = n⁻¹Σ1{sign(y_t)=sign(ŷ_t)}, 독립성 하 기대 적중률 p̂* = p̂_y p̂_ŷ + (1−p̂_y)(1−p̂_ŷ), S_n = (p̂ − p̂*)/√(v̂ − ŵ), v̂ = p̂*(1−p̂*)/n, ŵ는 주변비율 추정 보정항; 귀무(방향 예측력 없음) 하 N(0,1) — [statsmodels pesaran_timmermann (dev)](https://www.statsmodels.org/dev/generated/statsmodels.stats.diagnostic.pesaran_timmermann.html); [Real Statistics](https://real-statistics.com/time-series-analysis/forecasting-accuracy/pesaran-timmermann-test/)
- 상단 단측검정(표준정규 상단꼬리) — [Real Statistics](https://real-statistics.com/time-series-analysis/forecasting-accuracy/pesaran-timmermann-test/)
- 원 논문: Pesaran & Timmermann, "A Simple Nonparametric Test of Predictive Performance", JBES 10(4) (1992) — [IDEAS](https://ideas.repec.org/a/bes/jnlbes/v10y1992i4p561-65.html)
- R 구현: rugarch `DACTest`(PT 및 Anatolyev-Gerko) — [rugarch DACTest](https://search.r-project.org/CRAN/refmans/rugarch/html/DACTest.html); Python 예제 — [vpekar blog](https://vpekar.github.io/directional-accuracy-score-and-pesaran-timmermann-test-in-python.html)

### Inferences
- [표준식] ŵ = [(2p̂_y−1)² p̂_ŷ(1−p̂_ŷ) + (2p̂_ŷ−1)² p̂_y(1−p̂_y) + 4 p̂_y p̂_ŷ(1−p̂_y)(1−p̂_ŷ)/n]/n. (원 논문에서는 V(p̂*) 로 표기; 검색 결과도 원문 대조 권장이라 명시)
- statsmodels `pesaran_timmermann`은 dev 문서에만 확인됨 → 설치 버전에 없으면 위 식을 직접 구현(10줄).
- 역지표 적용: ŷ_t = −sign(S_t − median(S)) (중앙값 기준 이진화로 신호 비율을 50%로 고정하면 기준률 문제 일부 완화). 이항검정은 p₀ = p̂*(기대적중률)로 설정하면 PT와 근사적으로 일치 (`scipy.stats.binomtest(k, n, p=p_star, alternative="greater")`).
- 원시 적중률이 오도하는 이유: (1) 상승 개월 비율이 60%면 "항상 매수"도 60% 적중; (2) 적중률은 크기를 무시 — 작은 상승은 맞추고 큰 하락을 놓치면 수익은 음수 → 적중률과 함께 Anatolyev-Gerko(2005) 방향+크기 검정 또는 신호 전략의 평균수익 t검정을 병행; (3) 중첩 관측(일별 신호, 20일 수익)은 독립성 가정 위반 → 블록 부트스트랩 p-value.
- 혼동행렬(2×2)과 Fisher exact / χ² 독립성 검정도 동등한 대안(PT ≈ 2×2 표 독립성 검정).

### Gaps
- Anatolyev-Gerko 검정 및 PT 원문 ŵ 식은 원문 대조 못 함.

---

## 7. 강건성: 플라시보, 표본외 검정, 다중검정 보정, 하위표본/국면, TOST, 검정력/MDE

### Takeaway
단일 유튜버·짧은 표본·다수 사양(시계, 창, 감성모델, 가중방식) 조합은 데이터 스누핑 위험이 크다. 플라시보(날짜 섞기·다른 채널), 표본외 R²_OS와 Clark-West 검정, Harvey-Liu-Zhu의 t>3 기준 또는 BH/Bonferroni 보정, 그리고 "효과 없음"을 주장할 때는 비유의가 아니라 TOST 동등성 검정과 MDE를 제시해야 결정 규칙(지지/기각/보류)이 정당화된다.

### Cited Findings
- Welch & Goyal 계열: 예측회귀는 표본외에서 과거평균 예측을 거의 이기지 못한다; Campbell & Thompson(2008, RFS 21(4) 1509–1531)은 계수와 예측치의 부호 제약을 가하면 많은 예측회귀가 과거평균을 이기며, 표본외 예측력은 작지만 평균-분산 투자자에게 경제적으로 의미 있다고 보고; 표본내 R²와 비교 가능한 표본외 R²를 계산 — [NBER w11468](https://nber.org/papers/w11468); [Harvard DASH](https://dash.harvard.edu/bitstream/handle/1/2622619/Campbell_Predicting.pdf;jsessionid=3C649EB58CFE71919F96C88DB7C1313B?sequence=2); [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:21:y:2008:i:4:p:1509-1531)
- Clark & West: 큰(nested) 모형이 추가하는 노이즈를 반영해 MSPE 차이를 조정한 "MSPE-adjusted" 통계량을 West(1996) 방법으로 검정 — [NBER t0326](https://www.nber.org/papers/t0326); [KC Fed RWP05-05](https://www.kansascityfed.org/documents/5368/pdf-RWP05-05.pdf); [ECB conference PDF](https://www.ecb.europa.eu/events/pdf/conferences/ftworkshop05/Clark_West.pdf)
- 선호하는 기술조건 하에서 MSPE-adjusted 통계량은 점근정규가 아니나 표준정규 임계값 사용 시 근사적으로 잘 작동하며, 48개 시뮬레이션 세트에서 중앙값 크기 약 0.11(명목 0.10 대비)로 좋은 크기조정 검정력 — [ECB conference PDF](https://www.ecb.europa.eu/events/pdf/conferences/ftworkshop05/Clark_West.pdf)
- CW 검정은 표본외 예측 비교의 표준이 되었으며, 이후 연구가 검정력 향상 보정을 제안 — [arXiv 2008.08387](https://arxiv.org/pdf/2008.08387v3.pdf); [Econometric Theory](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0B4D706CDA6D4A2C883C3BDF397DCB18/S0266466623000154a.pdf/novel_approach_to_predictive_accuracy_testing_in_nested_environments.pdf)
- Harvey, Liu & Zhu(2016, RFS 29(1) 5–68): 다중검정 틀에서 새로 발견된 팩터는 t > 3.0을 넘어야 하며, 금융경제학의 주장된 발견 다수가 거짓일 가능성 — [NBER w20592](https://nber.org/papers/w20592); [IDEAS](https://ideas.repec.org/a/oup/rfinst/v29y2016i1p5-68..html)
- HLZ 기준은 논쟁 중이며 Jensen-Kelly-Pedersen(2023)의 베이지안 접근은 다른 결론 — [NBER w34898](https://www.nber.org/system/files/working_papers/w34898/w34898.pdf)
- Lakens(2017) TOST: 전통적 검정의 비유의는 효과 부재를 입증하지 않음; 최소관심효과(SESOI)에 기반해 상·하한 동등성 경계(−Δ_L, Δ_U)를 설정해 두 단측검정 수행; 이론적 경계가 없으면 충분한 검정력을 가진 최소효과를 경계로 설정하는 방안 — [PMC5502906](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906); [Lakens, Statistical Inferences ch.9](https://lakens.github.io/statistical_inferences/09-equivalencetest.html); [Lakens et al. 2018 tutorial](https://www.psychologicalscience.org/journals/ampps/2515245918770963/)

### Inferences
**(a) 플라시보**
- 날짜 셔플(permutation): 톤 시계열을 무작위로 재배열(또는 블록 순환이동으로 자기상관 유지)해 b̂ 분포를 1,000~10,000회 생성 → 순열 p-value. 순환이동(circular shift)은 감성의 지속성을 유지하므로 단순 셔플보다 정직.
- 가짜 이벤트일: 동일 종목에서 영상이 없던 임의 날짜로 CAR 회귀 반복.
- 다른 채널: 다른 경제 유튜버/뉴스 톤으로 동일 분석 → 전인구 채널만 b<0이면 "채널 특이적", 모두 b<0이면 "시장 감성 일반 현상"(Tetlock식 미디어 감성).
- 미래 감성 플라시보: r_t 를 S_{t+1}에 회귀했을 때 유의하면 역인과(섹션 2 반응성).

**(b) 표본외(OOS)** [표준식]
- 확장창(expanding)으로 r̂_{t+1} = â_t + b̂_t S_t 생성, 벤치마크 r̄_t(과거평균). R²_OS = 1 − Σ(r_{t+1} − r̂_{t+1})² / Σ(r_{t+1} − r̄_t)².
- Campbell-Thompson 제약: b̂_t 부호가 이론(역지표면 음)과 반대면 b̂_t=0, 예측 초과수익이 음이면 0으로 절단 — 단, 역지표 전략에서 "예측 음수=0" 절단은 숏 불가 투자자 가정이므로 목적에 맞게 선택.
- Clark-West: f_{t+1} = (r − r̄)² − [(r − r̂)² − (r̄ − r̂)²]; f를 상수에 회귀해 t>1.282(10% 단측) / 1.645(5%) 시 기각. NW SE.
- 표본이 짧으면 초기 훈련창(예: 24~36개월)이 결과를 좌우 → 여러 시작점의 R²_OS 곡선 보고. 누적 SSE 차이 그림(Goyal-Welch 스타일)이 발표에 효과적.

**(c) 다중검정**
- 사양 수(K)를 사전에 기록(사전등록 형태로 config에 고정). Bonferroni: α/K. BH(FDR): `statsmodels.stats.multitest.multipletests(pvals, method="fdr_bh")`; Holm은 `method="holm"`. 의존적 검정에는 `fdr_by`.
- HLZ t>3.0은 "새 팩터 발견" 맥락의 기준으로, 사전 정의된 단일 주가설(H−L 알파)에는 과보수적일 수 있다 → 주가설은 사전 지정 α=5%(단측), 탐색적 사양은 BH 보정 + t>3 참고치 병기 권장.

**(d) 하위표본/국면**: 상승장/하락장(KOSPI 12개월 수익 부호), 고변동성 국면(VKOSPI 상위), 채널 구독자 급증 전후(영향력 변화), 코로나 개인투자자 급증기(2020–2021) 더미 상호작용: r = a + b S + c D + d (S×D). 하위표본은 검정력이 급감하므로 "차이 검정(d=0)"을 명시적으로 수행하고 하위표본별 비유의를 "효과 없음"으로 해석하지 말 것.

**(e) TOST — "역지표 아님"을 결론 내릴 때**
- 경계 설정 예: 톤 1σ 변화당 다음 달 초과수익 ±Δ (Δ = 경제적으로 의미 있는 최소 효과, 예: 월 0.5%p — 이 수치는 프로젝트 팀이 정할 값이며 문헌 근거 아님).
- 두 단측검정: H01: b ≤ −Δ, H02: b ≥ Δ; 둘 다 기각되면 "실질적으로 0과 동등". 동등하게, b의 90% 신뢰구간이 (−Δ, Δ) 안에 있으면 동등성 결론.
- 구현: 회귀 계수와 HAC SE로 직접 계산: t1 = (b̂+Δ)/se, t2 = (b̂−Δ)/se; p = max(1−F(t1), F(t2)). statsmodels `statsmodels.stats.weightstats.ttost_ind/ttost_paired`는 평균 비교용.
- **결정 규칙 매핑**: (1) b<0 유의(부트스트랩·Stambaugh 보정 후에도) → 지지; (2) TOST로 |b|<Δ 동등성 성립 또는 b>0 유의 → 기각; (3) 둘 다 아님(CI가 0과 ±Δ를 모두 포함) → 판단 보류(inconclusive, 검정력 부족).

**(f) 검정력/MDE** [표준식]
- 단순회귀 근사: MDE(b) ≈ (z_{1−α} + z_{1−β})·σ_ε / (σ_S √T). 표준화(S를 1σ로) 시 MDE ≈ (z_{1−α}+z_{1−β})·σ_r/√T. 예: 월 KOSPI 초과수익 σ≈5~6%, T=60, 단측 α=5%, 검정력 80% → (1.645+0.842)×5.5%/√60 ≈ 1.8%p/월 (톤 1σ당). 이는 문헌상 감성 예측 효과 크기보다 훨씬 크므로 **시장 수준 월간 검정은 검정력이 매우 낮을 가능성이 높다**는 점을 미리 명시해야 함(수치는 가정 기반 계산, σ값은 팀이 실제 데이터로 대체).
- 대응: 일·주 빈도 사용(T 증가), 종목 패널(N×T)로 효과 풀링, 시뮬레이션 기반 검정력(감성의 AR(1) 지속성·σ_uv를 반영한 몬테카를로)이 해석식보다 정확.

### Gaps
- Goyal-Welch(2008 RFS) 원문의 구체 수치와 Campbell-Thompson의 "월 R²_OS 수준이 경제적으로 의미 있다"는 정량 기준(예: 0.5%)은 이번 검색으로 확인 못 함.
- 한국 시장에서의 감성지수 예측 효과 크기(MDE 비교 기준)를 다룬 실증 연구는 조사하지 못함.

---

## 8. 역신호 단순 트레이딩 전략 백테스트 (거래비용 포함)

### Takeaway
통계적 유의성과 별개로, 역신호 전략(낙관 시 KOSPI 비중 축소/언급 종목 숏 또는 회피, 비관 시 매수)이 거래비용·세금·공매도 제약 후에도 매수후보유 대비 위험조정 성과를 내는지 보여야 한다. 신호는 반드시 정보 이용 가능 시점 이후(영상 업로드 후 다음 거래일 시가 등)에 체결해 look-ahead bias를 배제한다.

### Cited Findings
- Campbell & Thompson(2008)은 작은 표본외 예측력도 평균-분산 투자자에게 경제적으로 의미 있을 수 있다고 주장 — [NBER w11468](https://nber.org/papers/w11468)
- 신호 수익률의 알파·왜도 문제 등 장기 수익 평가의 편의(신규상장, 리밸런싱, 왜도) — [Barber-Lyon 1997](https://trevcan.duckdns.org/files/trevor/papers/emintham-Papers/Barber%2CLyon-%20Detecting%20long-run%20abnormal%20stock%20returns.pdf)

### Inferences
- 전략 정의 예 (시장 수준): w_{t+1} = 1 − k·z(S_t) 를 [0, 1] (롱온리) 또는 [−1, 1](선물 이용)로 절단; 개별종목: 긍정 톤 언급 종목 회피/숏, 부정 톤 언급 종목 매수, 보유 20거래일.
- 거래비용 모형(한국 실무 가정 — 이번 세션에서 현행 세율 원문 확인 못 함, 팀이 KRX/증권사 고지로 확인 필요): 위탁수수료 + 증권거래세(매도 시 부과, 최근 수년간 단계 인하) + 슬리피지(소형주 bid-ask 절반). 비용 = Σ|Δw|×c. 회전율과 손익분기 비용(break-even cost = 총초과수익/총회전율) 보고.
- 공매도 제약: 한국은 2023년 11월~2025년 3월 공매도 전면 금지 기간이 있었으므로(팀이 날짜 확인 필요) 숏 레그는 이 기간 실현 불가 → 롱온리 "회피" 버전을 주 전략으로.
- 성과지표: 연환산 초과수익, Sharpe, KOSPI 대비 CAPM 알파(NW SE), 최대낙폭, 적중률(+PT). Sharpe 차이 검정은 Ledoit-Wolf(2008) HAC 방식 또는 부트스트랩.
- 스누핑 방지: 파라미터(k, 보유기간, 임계값)는 훈련기간에서 결정 후 고정, 나머지 기간에서만 평가(walk-forward). 여러 파라미터 시도 시 White Reality Check / Hansen SPA(`arch.bootstrap.SPA`)로 보정.
- 구현: pandas 벡터화 백테스트로 충분; 체결 시점: 업로드 시각 기준 다음 거래일 시가(또는 종가) — 업로드 시각 메타데이터 필수.

### Gaps
- 한국 현행 증권거래세율·수수료 및 공매도 금지 기간의 정확한 날짜는 이번 세션에서 출처로 확인하지 못함(팀 확인 필요).
- Ledoit-Wolf Sharpe 검정, White Reality Check, Hansen SPA 원문은 이번 세션에서 검색하지 않음(표준 방법으로만 언급).
