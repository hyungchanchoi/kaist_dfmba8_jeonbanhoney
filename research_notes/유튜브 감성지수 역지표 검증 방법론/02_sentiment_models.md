# 감성 측정 단계: 한국어 금융 구어체 텍스트(유튜브 주식 해설)의 감성 점수화 방법 비교

> 범위: 문장/영상 → 감성 점수 단계만 다룸(자막 추출, 지수화, 역지표 회귀는 다른 노트).
> 작성일: 2026-12-02. 표기 규칙: **[검증]** 이번 조사에서 검색 결과/원문 스니펫으로 확인한 사실, **[사전지식]** 이번 세션에서 원문 재확인을 못 한 연구자 사전지식(보고서 인용 전 원문 확인 필요).
> 조사 제약: 이번 세션 네트워크에서 huggingface.co, arxiv.org 직접 열람이 차단되어(DNS 실패), 모델카드·논문 수치는 검색 엔진 스니펫으로만 확인함. 정확한 수치는 최종 보고서 작성 전 원문 확인 권장.

---

## Q1. FinBERT 계열(Araci 2019 / ProsusAI, Huang·Wang·Yang 2023 / yiyanghkust): 출력, 학습 데이터, 한계

### Takeaway
"FinBERT"라는 이름의 모델이 최소 두 개 존재하며 서로 다르다: (1) Araci(2019) = ProsusAI/finbert, Reuters TRC2로 추가 사전학습 후 Financial PhraseBank(영문 뉴스 문장)로 3분류 미세조정, (2) Huang·Wang·Yang(2023, CAR) = yiyanghkust/finbert-tone, 대규모 재무 텍스트로 사전학습 후 애널리스트 리포트 문장으로 3분류 미세조정. 둘 다 영어 전용이며 문서체(뉴스·공시·리포트) 학습이라 한국어 구어체 유튜브에 직접 적용 불가.

### Cited Findings
- **[검증]** Araci(2019) "FinBERT: Financial Sentiment Analysis with Pre-trained Language Models"(arXiv:1908.10063): BERT를 Reuters TRC2 금융 부분으로 추가 사전학습한 뒤 Financial PhraseBank로 미세조정. Financial PhraseBank·FiQA 두 데이터셋에서 기존 SOTA 대비 개선을 보고. 학습 세트가 작고 모델 일부만 미세조정해도 기존 ML 방법을 능가한다고 주장 — [arXiv 1908.10063](https://arxiv.org/abs/1908.10063v1), [ar5iv 전문](https://ar5iv.labs.arxiv.org/html/1908.10063)
- **[검증]** Araci 논문은 Financial PhraseBank가 불균형 데이터(약 60%가 neutral)임을 지적하고 accuracy·cross-entropy loss·macro F1을 함께 보고 — [ar5iv 전문](https://ar5iv.labs.arxiv.org/html/1908.10063)
- **[검증, 2차 출처]** TRC2-financial은 약 46,000 문서, 약 40만 문장(Reuters) 규모라는 2차 요약 — [METU 블로그 요약](https://blog.metu.edu.tr/alevatak/?p=74) (원문 수치 미확인)
- **[사전지식]** ProsusAI/finbert 출력: softmax 3클래스(positive / negative / neutral) 확률. 실무에서는 연속 점수로 P(positive) − P(negative)를 흔히 사용 — [HF 모델카드](https://huggingface.co/ProsusAI/finbert) (이번 세션 직접 열람 불가)
- **[검증]** Huang, Wang & Yang (2023) "FinBERT: A Large Language Model for Extracting Information from Financial Text", *Contemporary Accounting Research* 40(2), pp.806–841. 연구자가 라벨링한 애널리스트 리포트 문장으로 학습; Loughran-McDonald 사전 및 naïve Bayes, SVM, random forest, CNN, LSTM, 그리고 원본 BERT 대비 우수. 학습 표본이 작을수록 우위가 두드러짐. 다른 방법은 실적 컨퍼런스콜의 텍스트 정보량을 최소 18% 과소평가 — [HKUST 소식](https://acct.hkust.edu.hk/about-department/news-highlights/congratulations-prof-allen-huang-paper-contemporary-accounting), [SUFE 학술뉴스레터](https://academicnewsletter.sufe.edu.cn/info/410757), [HKUST BizInsight](https://bm.hkust.edu.hk/bizinsight/2026/01/finbert-large-language-model-extracting-information-financial-text)
- **[검증, 2차 출처 — 원문 확인 필요]** 한 2026 arXiv 프리프린트는 FinBERT(Huang et al.) 정확도 88.2% vs Loughran-McDonald 사전 62.1%로 인용 — [arXiv 2604.13260](https://arxiv.org/html/2604.13260v1)
- **[사전지식]** yiyanghkust/finbert-tone: 10-K/10-Q, 실적 콜 녹취록, 애널리스트 리포트 등 약 49억 토큰 코퍼스로 사전학습, 애널리스트 리포트 문장 약 1만 개로 tone 미세조정; 라벨 Positive/Negative/Neutral — [HF 모델카드](https://huggingface.co/yiyanghkust/finbert-tone) (이번 세션 직접 열람 불가)
- **[검증]** Financial PhraseBank에서 미세조정 FinBERT 정확도: 50% 합의 분할 0.86, 100% 합의 분할 0.97(Li et al. 2023 기준선) — [arXiv 2305.05862](https://arxiv.org/html/2305.05862v2); 다른 실험에서 0.88 — [arXiv 2410.01987](https://arxiv.org/pdf/2410.01987); 50%-agree 약 0.89, all-agree 0.97 — [arXiv 2606.12210](https://arxiv.org/pdf/2606.12210)

### Inferences
- 한계 정리: (a) 영어 전용, (b) 문서체·뉴스 헤드라인 학습 → 반어·과장·구어("떡락", "줍줍", "물타기") 처리 취약, (c) 문장 단위 512토큰 제한 → 영상 단위 점수는 문장 점수 집계 필요, (d) "감성(tone)"을 측정하지 "방향성 예측(stance)"을 측정하지 않음(Q6 참조), (e) 수치가 높은 100%-agree 분할은 쉬운 문장 위주라 실전 성능을 과대표시.
- 본 프로젝트에서 영문 FinBERT는 "번역 후 적용" 형태의 비교군(robustness check)으로만 의미가 있음.

### Gaps
- ProsusAI/finbert, finbert-tone 모델카드의 정확한 학습 표본 수·보고 정확도는 HF 접근 차단으로 이번 세션에서 재확인하지 못함.
- Araci 원 논문 표의 정확한 accuracy 수치(흔히 0.86/0.97로 인용)는 원문 표에서 직접 확인하지 못함.

---

## Q2. 한국어 금융 감성 모델과 데이터셋 (HF 모델 ID, 보고 성능)

### Takeaway
즉시 사용 가능한 한국어 금융 감성 분류기는 사실상 **snunlp/KR-FinBert-SC** 하나가 대표적이며(보고 정확도 0.963), 대상(aspect) 단위 데이터로는 **amphora/KorFin-ASC**(CC-BY-SA-4.0)가 있다. KLUE-RoBERTa·KoELECTRA·KB-ALBERT의 "금융 감성" 공개 미세조정 체크포인트는 확인되지 않아, 이를 쓰려면 KorFin-ASC 또는 자체 라벨로 직접 미세조정해야 한다.

### Cited Findings
- **[검증]** `snunlp/KR-FinBert` / `snunlp/KR-FinBert-SC`(서울대 NLP): KR-BERT-MEDIUM 기반, 금융 코퍼스로 추가 사전학습 후 감성분석 미세조정. 사전학습 데이터에 뉴스 제목+본문 440,067건, 애널리스트 리포트 11,237건 포함 — [HF KR-FinBert-SC](https://huggingface.co/snunlp/KR-FinBert-SC), [HF KR-FinBert README](https://huggingface.co/snunlp/KR-FinBert/raw/main/README.md)
- **[검증]** KR-FinBert-SC 모델카드의 다운스트림 표(라벨 데이터 50,000건): KR-FinBert 0.963, KR-BERT-MEDIUM 0.958, KcBert-large 0.955, KcBert-base 0.953, KoBert 0.817. 단, 평가 데이터셋의 출처/구성(번역 PhraseBank인지 등)은 카드에 명시돼 있지 않음 — [HF KR-FinBert-SC](https://huggingface.co/snunlp/KR-FinBert-SC); 2차 요약 [PromptLayer](https://www.promptlayer.com/models/kr-finbert-sc)
- **[사전지식]** KR-FinBert-SC 라벨은 negative/neutral/positive 3클래스 — [HF](https://huggingface.co/snunlp/KR-FinBert-SC) (직접 재확인 못함)
- **[검증]** `amphora/KorFin-ASC`: KorFin-ABSA의 확장판, (aspect, polarity) 쌍 8,818개. 문장 출처는 KLUE-TC(연합뉴스 제목)와 네이버 금융 애널리스트 리포트. 라이선스 CC-BY-SA-4.0, 표준 train/test 분할 없음. 카드가 최고 성능 모델로 XLM-RoBERTa 기반 KorFinASC-XLM-RoBERTa를 링크 — [HF KorFin-ASC README](https://huggingface.co/datasets/amphora/korfin-asc/blob/main/README.md)
- **[검증]** 원 논문(Son et al., "Removing Non-Stationary Knowledge From Pre-Trained Language Models for Entity-Level Sentiment Classification in Finance", AAAI 2023, arXiv:2301.03136): 사람 라벨 12,613개 한국어 aspect-level 금융 감성 데이터(POS/NEG/NEU); 사전학습 LM이 보유한 '비정상(non-stationary) 지식'(시점에 따라 바뀌는 기업 지식)이 엔티티 감성 분류를 왜곡한다고 지적, 제안 방법이 KorFinASC에서 단독 모델 대비 정확도 22.63% 개선 — [arXiv 2301.03136](https://arxiv.org/pdf/2301.03136)
- **[검증]** `nlp04/korean_sentiment_analysis_dataset3`: klue/roberta-large 미세조정, micro-F1 74.90 / accuracy 0.749, 학습 데이터 미기재 — 금융 특화 아님 — [HF](https://huggingface.co/nlp04/korean_sentiment_analysis_dataset3)
- **[검증]** TWICE / KorFinMTEB(2025, arXiv:2502.07131): 한국 금융 텍스트용 임베딩 벤치마크. "단순 번역은 저자원 환경의 도메인 특화 모델 평가에 부적절"하다고 결론; KorFin-ASC를 pair-classification 과제 소스로 포함 — [arXiv 2502.07131](https://arxiv.org/html/2502.07131v3)
- **[검증]** KB-ALBERT(KB국민은행) 기반 금융 감성분류 정확도를 보고한 공개 자료는 이번 검색에서 찾지 못함 — [검색 결과 근거: koreascience 등](https://koreascience.kr/article/CFKO202220859291219.pdf)
- **[검증]** 한국어 유튜브 자막에 KoBERT를 적용한 감정분류(7개 감정) 시도(서울여대, 2022 한국정보처리학회 학술대회) — 기존 KoBERT 연구는 댓글·리뷰 중심이었다고 서술 — [KoreaScience CFKO202220859291219](https://koreascience.kr/article/CFKO202220859291219.page?lang=en)
- **[검증]** 유튜브 주식채널의 감성으로 코스피 수익률 등락을 예측한 연구(2023, 대한산업공학회/산업시스템공학회지 계열) — 본 프로젝트의 가장 직접적 선행연구 후보 — [KoreaScience JAKO202320757623831](https://koreascience.or.kr/article/JAKO202320757623831.page?&lang=ko)

### Inferences
- 권장 1차 모델: `snunlp/KR-FinBert-SC`(즉시 추론 가능, 3클래스 확률 → P(pos)−P(neg) 연속 점수). 단 학습 도메인이 뉴스·리포트라 구어체 자막에서는 성능 하락 가능성이 높으므로 반드시 자체 라벨 표본으로 검증.
- 권장 2차(여력 시): `klue/roberta-base` 또는 `monologg/koelectra-base-v3-discriminator`를 KorFin-ASC + 자체 라벨 유튜브 문장(수백~1천 문장)으로 미세조정 → 도메인 적응 효과 비교.
- KorFin-ASC는 대상(종목) 단위 감성이라 "언급 종목별 감성" 분석(Q6)에 특히 유용.
- KR-FinBert-SC의 0.963은 평가셋 정체가 불명확하므로 보고서에서 "모델카드 자기보고 수치"로 명시해야 함.

### Gaps
- KR-FinBert-SC 평가셋(50,000건)의 구성·출처, 구어체 텍스트에서의 성능 — 공개 자료 없음.
- 번역 Financial PhraseBank 한국어판(공개 여부·HF ID)은 이번 검색에서 확인하지 못함.
- KB-ALBERT, KoELECTRA의 금융 감성 미세조정 공개 체크포인트·정확도 — 찾지 못함.
- 2023 유튜브 주식채널-코스피 논문의 모델·성능 세부는 초록 수준에서도 확인 못함(원문 확인 필요).

---

## Q3. 번역 후 영어 FinBERT 적용 접근 & VADER 적합성

### Takeaway
금융 도메인에서 "기계번역 → 영어 감성모델"이 정확도를 얼마나 잃는지에 대한 직접(FinBERT, 한국어) 비교 연구는 찾지 못했다. 일반 도메인에서는 손실이 작다는 결과가 있으나, 금융 용어 오역 위험이 지적되며 저자원 금융 도메인에서는 번역 평가가 부적절하다는 2025년 결과가 있다. VADER는 소셜미디어용 일반 사전이라 금융에는 부적합(LM 2011의 Harvard 사전 오분류 논리와 동일 문제).

### Cited Findings
- **[검증]** Lionbridge 사례연구(MT Summit 2017): 금융처럼 기술적 도메인에서는 번역 데이터 품질이 낮아질 수 있음; Google/Google NMT 엔진 사용 시 감성 전이가 성공적일 수 있으나, MT가 영어 용어를 다른 도메인에서만 동의어인 단어로 체계적으로 매핑할 위험 존재 — [ACL Anthology 2017.mtsummit-commercial.7](https://aclanthology.org/2017.mtsummit-commercial.7.xml), [Zenodo PDF](https://zenodo.org/records/1228942/files/A-Case-Study-of-Machine-Translation-in-Financial-Sentiment-Analysis.pdf)
- **[검증]** 일반 도메인(트윗) 다국어 연구(2023): Google 번역 후 감성 정확도 감소는 1% 미만, 영어로 번역 시 중앙값 정확도가 오히려 4.95% 상승; 단 언어별 편차 존재 — [arXiv 2301.08416](https://arxiv.org/pdf/2301.08416)
- **[검증]** KorFinMTEB(2025): 한국 금융 도메인에서 단순 번역 벤치마크는 도메인 특화 모델 평가에 부적절 — [arXiv 2502.07131](https://arxiv.org/html/2502.07131v3)
- **[검증]** 영문 금융 뉴스에서 규칙 기반 라이브러리(VADER/TextBlob류) 정확도 50–60%, 토크나이저 기반 모델 약 73% — [arXiv 2312.14978 "On Quantifying Sentiments of Financial News"](https://arxiv.org/pdf/2312.14978)
- **[검증]** Loughran & McDonald(2011): 일반 사전(Harvard GI)의 부정어 카운트 중 73.8%가 금융 맥락에서 부정이 아닌 단어(tax, cost, capital, board, liability, foreign, vice)에서 발생 → 일반 목적 사전의 금융 적용 문제 — [SSRN 1331573](https://papers.ssrn.com/abstract=1331573)
- **[사전지식]** VADER(Hutto & Gilbert 2014, ICWSM)는 소셜미디어 텍스트용 규칙+사전 기반 감성 도구, 영어 전용 — [GitHub cjhutto/vaderSentiment](https://github.com/cjhutto/vaderSentiment)

### Inferences
- 번역 경로는 (i) 번역 오류(예: "물렸다", "개미", "존버" 등 은어), (ii) 영어 FinBERT 자체의 문서체 편향 두 단계 오류가 누적됨. 주 측정법이 아니라 robustness check(예: DeepL/GPT 번역 → ProsusAI/finbert)로만 권장.
- VADER는 한국어 미지원 + 금융 부적합으로 본 프로젝트에서 사용 비권장(대조군으로 "왜 일반 사전을 안 쓰는지" 설명할 때만 언급).

### Gaps
- 한국어 금융 텍스트를 번역해 영어 FinBERT로 점수화했을 때와 한국어 모델의 정확도 차이를 직접 측정한 연구는 찾지 못함 → 프로젝트 내에서 자체 라벨셋으로 직접 측정하는 것이 기여 포인트가 될 수 있음.

---

## Q4. 사전(dictionary) 기반: Loughran-McDonald와 한국어 금융 감성사전

### Takeaway
LM(2011)은 10-K에서 금융 특화 부정어 2,337개 등 단어 목록을 만들어 "일반 사전 오분류" 문제를 보였다. 한국어에는 KOSELF(수작업 금융 감성사전), 주식 게시판 기반 도메인 사전, Word2Vec 확장 사전 등이 KCI 논문으로 존재하나, 공개·재사용 가능한 표준 사전은 확인되지 않았다. 사전법은 투명하지만 FinBERT/LLM 대비 정확도가 낮다는 증거가 일관된다.

### Cited Findings
- **[검증]** Loughran & McDonald (2011), *Journal of Finance* 66(1): 1994–2008 10-K 대규모 표본; Harvard 부정어 카운트의 73.8%가 금융상 비부정 단어; 금융 특화 부정어 2,337개 목록 구축; 단어 목록을 10-K 공시 수익률, 거래량, 변동성, 사기, 내부통제 취약, 이익 서프라이즈와 연결 — [SSRN 1331573](https://papers.ssrn.com/abstract=1331573), [UTS PDF](https://www.uts.edu.au/globalassets/sites/default/files/adg_cons2015_loughran-mcdonald-je-2011.pdf)
- **[사전지식]** LM 사전은 Negative, Positive, Uncertainty, Litigious, Strong/Weak Modal, Constraining 범주 제공; 점수는 보통 (Pos−Neg)/(Pos+Neg) 또는 비율/tf-idf 가중 — [Notre Dame SRAF](https://sraf.nd.edu/loughranmcdonald-master-dictionary/) (직접 재확인 못함)
- **[사전지식]** Loughran & McDonald (2016) "Textual Analysis in Accounting and Finance: A Survey", *Journal of Accounting Research* 54(4) — 사전법·tf-idf·ML 방법 개관 — [SSRN 2504147](https://papers.ssrn.com/abstract=2504147); Gentzkow, Kelly & Taddy (2019) "Text as Data", *Journal of Economic Literature* 57(3) — [AEA](https://www.aeaweb.org/articles?id=10.1257/jel.20181020)
- **[검증]** KOSELF(Korean Sentiment Lexicon for Finance): 연구자가 수작업으로 감성어를 추가해 구축한 한국어 금융 감성사전; Cho·Lee·Yang(단국대, 2023, 대한산업공학회지 계열)은 이런 사전이 구축 비용이 크고 갱신이 어렵다고 지적하며 자동 감성 학습 알고리즘을 제안 — [KoreaScience JAKO202312433818906](https://www.koreascience.or.kr/article/JAKO202312433818906.pdf), [KoreaScholar 420444](https://db.koreascholar.com/Article/Detail/420444)
- **[검증]** 김재봉·김형중(2017) "주가지수 방향성 예측을 위한 도메인 맞춤형 감성사전 구축방안": 증권 전문 사이트 게시글 기반 주식시장 특화 사전 — [KoreaScience JAKO201720636501224](https://www.koreascience.or.kr/article/JAKO201720636501224.pdf)
- **[검증]** 2013 지능정보연구: "주가지수 상승"이라는 한정된 주제에 대해 어휘 극성을 판별한 주제지향 감성사전을 뉴스 분석에 적용 — [KoreaScience JAKO201323965810660](https://koreascience.kr/article/JAKO201323965810660.pdf)
- **[검증]** 2018 한국빅데이터학회지: 2015–2017 증시 뉴스 약 25,000건으로 Word2Vec 기반 문맥 반영 감성사전 구축, KOSPI 종가 예측에 활용 — [KoreaScience JAKO201831960581443](https://koreascience.kr/article/JAKO201831960581443.page)
- **[검증]** Kim(arXiv 2304.00468): 한국 경제뉴스 약 45,000건, KNU 감성사전을 "위기" 관련어로 확장해 KOSPI200 영향 분석 — [arXiv 2304.00468](https://arxiv.org/abs/2304.00468v2)
- **[검증]** 한국은행 Cho(2024, Korean Economic Review): 온라인 뉴스 텍스트로 일별 뉴스심리지수 구축, 선행지표 성격 — [EconPapers](https://econpapers.repec.org/RePEc:kea:keappr:ker-20240101-40-1-05)
- **[검증]** 한국 뉴스 금융 감성지수(KNFSI) 제안 및 KOSPI 200 연관성 평가(2025, 한국자료분석학회지) — [교보 스콜라](https://scholar.kyobobook.co.kr/article/detail/4010070811013)

### Inferences
- 사전법은 (a) 투명성·재현성, (b) 구어체 신조어 커버리지 부족, (c) 부정어·반어 처리 불가가 특징. 본 프로젝트에서는 "해석 가능한 베이스라인"으로 1개(예: KNU 감성사전 + 주식 은어 소규모 수작업 확장) 정도를 두고 모델 결과와 상관을 보고하는 용도가 적절.
- 한국어는 교착어라 형태소 분석(Kiwi, Mecab 등) 후 매칭 필요 — 사전법 구현 비용이 영어보다 큼.

### Gaps
- KOSELF의 규모·공개 여부·라이선스 미확인.
- 한국어 금융 사전법 vs KR-FinBert 정확도 직접 비교 수치는 찾지 못함.

---

## Q5. LLM 기반 점수화(GPT-4급, Claude): 성능 증거, look-ahead bias, 비용

### Takeaway
GPT-4급 LLM은 few-shot 시 Financial PhraseBank에서 미세조정 FinBERT와 대등(0.85–0.86 vs 0.88), 수익률 예측력 측면에서는 Lopez-Lira & Tang이 전통 방법보다 우수하다고 보고. 단 LLM은 학습 시점 이후 정보를 아는 look-ahead bias와 기업명이 주는 "distraction effect"가 있어(Glasserman & Lin), 백테스트 기간이 모델 knowledge cutoff 이전이면 결과 해석에 주의가 필요하다. 한국어 구어체·은어 이해와 "방향성 예측(stance)" 추출 능력은 LLM이 소형 분류기보다 유리할 가능성이 크다.

### Cited Findings
- **[검증]** Lopez-Lira & Tang, "Can ChatGPT Forecast Stock Price Movements? Return Predictability and Large Language Models" (arXiv:2304.07619): 헤드라인에 대한 ChatGPT의 good/bad/neutral 판정 점수가 다음날 수익률과 양(+)의 관계, 전통 감성 방법보다 우수; GPT-1/GPT-2/BERT 등 기본 모델은 수익률 예측 불가 → "복잡한 LLM의 창발적 능력". 예측력은 소형주·악재에서 더 강함(차익거래 한계와 일치) — [arXiv 2304.07619 v4](https://arxiv.org/abs/2304.07619v4)
- **[검증]** 같은 논문 초기판: 롱숏 전략 누적수익 500% 이상(2021.10–2022.12), GPT-3.5 전략 Sharpe 3.1, GPT-4에서 예측력 최고 — [arXiv v4 PDF](https://arxiv.org/pdf/2304.07619v4.pdf). 최신판(v6, 2025.10): knowledge cutoff 이후 헤드라인에서 GPT-4가 초기 시장반응을 포트폴리오-일 기준 약 90% 적중(거래 불가능한 초기 반응), LLM 채택 증가에 따라 전략 수익 감소 → 가격 효율성 개선과 일치 — [arXiv 2304.07619 v6](https://arxiv.org/abs/2304.07619v6). 버전 간 수치·강조점이 달라 인용 시 버전 명시 필요.
- **[검증]** Glasserman & Lin (2023), "Assessing Look-Ahead Bias in Stock Return Predictions Generated by GPT Sentiment Analysis" (arXiv:2309.17322, Columbia): look-ahead bias = 뉴스 직후 가격 반응을 모델이 알고 있는 문제; distraction effect = 기업명이 있는 헤드라인과 익명화 헤드라인에 대한 응답 차이(look-ahead 제외). GPT-3.5로 원본 vs 익명화 헤드라인 전략 비교(인샘플 2015.1–2021.9, 아웃샘플 2021.10–2022.12): 익명화가 인샘플 수익이 더 높음 → distraction effect가 음(−), 대형주에서 강함; 아웃샘플에서는 차이가 유의하지 않음 → 인샘플 차이 대부분이 "미래 지식" 때문. 원인으로 모델의 과신(overconfidence) 지적 — [arXiv HTML 2309.17322v1](https://arxiv.org/html/2309.17322v1), [Columbia 포스터](https://datascience.columbia.edu/wp-content/uploads/2024/01/P021_FB_PosterSession_Fall2023.pdf)
- **[검증]** Financial PhraseBank 비교: zero-shot GPT-4o 0.85, few-shot GPT-4o 0.86, 미세조정 FinBERT 0.88, GPT-3.5-turbo zero-shot 0.78(단일 실행) — [arXiv 2410.01987](https://arxiv.org/pdf/2410.01987)
- **[검증]** Li et al.(2023): few-shot 강화 시 GPT-4가 미세조정 FinBERT와 대등 — [arXiv 2305.05862](https://arxiv.org/html/2305.05862v2)
- **[검증]** Fatouros et al.(2023): 외환 뉴스 헤드라인에서 ChatGPT-3.5가 FinBERT보다 약 35% 우수(상대 개선, 데이터셋 상이) — [arXiv 2308.07935](https://arxiv.org/abs/2308.07935)
- **[검증]** 금융 뉘앙스 벤치마크: GPT-4o 77.6%, Copilot 기반 82.0%; FinBERT는 금융 특화 사례에서 특히 효과적이라 언급 — [arXiv 2505.16090](https://arxiv.org/html/2505.16090v1)
- **[검증]** Son et al.(AAAI 2023)도 사전학습 LM의 시점 의존적 기업 지식이 엔티티 감성 분류를 왜곡함을 한국어 금융 데이터로 보임(LLM look-ahead 문제의 한국어 측 근거) — [arXiv 2301.03136](https://arxiv.org/pdf/2301.03136)

### Inferences
- **look-ahead 대응(본 프로젝트 적용)**: 유튜브 텍스트 감성은 "유튜버의 발화 톤"을 측정하는 것이지 미래 수익을 예측하는 것이 아니므로 LM 자체 예측보다 위험은 작으나, 프롬프트가 "이 발언 후 주가가 오를지"처럼 미래를 묻거나 종목명이 노출되면 모델 지식이 섞일 수 있음. 대응: (1) 종목명·날짜 마스킹(예: "[종목A]"), (2) "화자의 견해만 판단하라, 실제 주가 결과를 추론하지 마라" 지시, (3) 가능하면 knowledge cutoff 이후 구간에서 서브샘플 비교, (4) 결정론적 설정(temperature=0) 및 모델 버전 고정 기록.
- **프롬프트 설계 예(사전 설계안, 출처 없음)**: 입력=문장/구간 자막, 출력 JSON {sentiment: -1/0/1 또는 −1~1 실수, stance: bullish/bearish/neutral/none, target: 종목·지수명, horizon: 단기/장기/불명, uncertainty: 0–1, rationale: 짧은 근거}. few-shot 예시 5–10개를 자체 라벨셋에서 선정.
- **비용**: 영상당 자막 약 수천~1만 토큰 가정 시 수백~수천 개 영상은 API 비용이 MBA 프로젝트 예산 내에서 감당 가능한 수준일 가능성이 크나, 정확한 단가는 공급사 최신 가격표로 확인 필요(이번 조사에서 가격 미확인). 오픈 가중치 LLM(로컬 추론)도 대안.

### Gaps
- 한국어 금융 구어체에서 LLM vs KR-FinBert 정확도 직접 비교 연구 — 찾지 못함.
- 현행(2026) GPT/Claude/Gemini API 단가 — 이번 조사 범위에서 확인하지 않음.
- Glasserman & Lin 후속 버전(v2 이후) 결과 — v1만 확인.

---

## Q6. 감성(sentiment) vs 방향성 예측/스탠스(bullish/bearish) vs 불확실성; 대상 의존(aspect-based) 감성

### Takeaway
"역지표" 가설은 유튜버의 **시장 전망(stance: 상승/하락 예측)**이 반대로 맞는지를 묻는 것이므로, 단순 톤(긍·부정 어휘)보다 stance 라벨이 가설에 더 직접적이다. 또한 한 영상에서 여러 종목·지수가 언급되므로 대상별(aspect/entity-level) 감성이 필요하며, 한국어에는 KorFin-ASC가 이에 해당하는 공개 데이터다.

### Cited Findings
- **[검증]** KorFin-ASC/ABSA: 문장+aspect(대상) 쌍마다 POSITIVE/NEGATIVE/NEUTRAL 라벨 → 동일 문장 내 대상별 극성이 다를 수 있음을 전제 — [HF KorFin-ASC](https://huggingface.co/datasets/amphora/korfin-asc/blob/main/README.md), [arXiv 2301.03136](https://arxiv.org/pdf/2301.03136)
- **[검증]** Lopez-Lira & Tang는 "이 헤드라인이 해당 기업 주가에 좋은가/나쁜가"라는 대상·방향 지향 질문으로 점수화(단순 톤이 아님) — [arXiv 2304.07619](https://arxiv.org/abs/2304.07619v4)
- **[사전지식]** LM 사전은 Positive/Negative와 별도로 Uncertainty 범주를 둠 → 감성과 불확실성은 별개 차원 — [Notre Dame SRAF](https://sraf.nd.edu/loughranmcdonald-master-dictionary/)
- **[검증]** 2013 지능정보연구의 주제지향 감성사전은 "주가지수 상승"이라는 주제에 대한 극성을 판별 → 같은 단어도 주제(방향 예측)에 따라 극성이 달라짐을 반영 — [KoreaScience](https://koreascience.kr/article/JAKO201323965810660.pdf)

### Inferences
- 권장 측정 차원(3축): (1) **Tone**(긍·부정 정서: 문장 감성), (2) **Stance/Forecast**(시장·종목의 향후 방향 예측: bullish/bearish/neutral), (3) **Uncertainty/Hedging**(확신 정도). 예: "지금 너무 무섭지만 저는 여기서 삽니다" → tone 부정, stance 강세. 역지표 검정의 주변수는 stance, tone은 보조/robustness.
- 대상 처리: 종목/지수 NER(사전 매칭 + LLM) → 문장별 target 태깅 → KOSPI 지수용 시장 전체 stance와 종목별 stance를 분리해 지수화.
- FinBERT/KR-FinBert-SC는 tone만 출력 → stance는 LLM 프롬프트 또는 자체 라벨 미세조정 필요.

### Gaps
- 한국어 금융 "stance/forecast direction" 공개 라벨 데이터셋은 찾지 못함 → 자체 구축 필요.
- 불확실성(hedging)용 한국어 금융 리소스 미확인.

---

## Q7. 검증(validation): 사람 라벨 표본, 평가자 간 일치도, 지표, 다중 모델 robustness

### Takeaway
자체 사람 라벨 골드셋(예: 2–3명 독립 라벨, Krippendorff α≥0.80 목표/0.667 하한)을 만들어 모든 후보 방법의 accuracy·macro-F1을 비교하고, 영상·일 단위로 집계한 지수 간 상관을 보고하며, 최종 역지표 회귀를 여러 측정법으로 반복하는 것이 표준적 검증 설계다.

### Cited Findings
- **[검증]** Krippendorff 관례: α≥0.800이면 신뢰, 0.667–0.800은 잠정적 결론만, 0.667 미만은 폐기; 이는 도출된 값이 아니라 관례 — [Wikipedia: Krippendorff's alpha](https://en.wikipedia.com/wiki/Krippendorff%27s_alpha), [Krippendorff & Hayes 원문(UPenn)](https://www.asc.upenn.edu/sites/default/files/2021-03/Answering%20the%20Call%20for%20a%20Standard%20Reliability%20Measure%20for%20Coding%20Data.pdf)
- **[검증]** 자동 내용분석에서 ML 학습 결과가 만족스러우려면 α≥0.8이 바람직하다는 주장 — [Mannheim madoc PDF](https://madoc.bib.uni-mannheim.de/67922/1/2192-4007-2023-4-289.pdf)
- **[검증]** Landis & Koch(1977) κ 구간: 0–0.20 slight, 0.21–0.40 fair, 0.41–0.60 moderate, 0.61–0.80 substantial, 0.81–1.00 almost perfect — 근거 없는 개인 의견 기반이라는 비판 존재 — [Wikipedia: Cohen's kappa](https://Www.wikipedia.org/wiki/Cohen%27s_kappa), [Artstein & Poesio 서베이](https://www.cl.cam.ac.uk/teaching/1516/R216/Artstein.pdf)
- **[검증]** 감성 라벨링 연구는 κ≈0.7 수준을 흔히 보고(예: Wilson et al. 2009 κ=0.72) — [Artstein & Poesio](https://www.cl.cam.ac.uk/teaching/1516/R216/Artstein.pdf); 강의자료 기준 표준 감성 κ>0.70, 고주관 과제 κ>0.40(출처 불명, 참고용) — [COSI 230B 강의](https://jinzhao3611.github.io/cosi230b/lectures/COSI-230B-2025-Lecture-8-IAA-I.pdf)
- **[검증]** ATLAS.ti 문서: ICA(코더 간 일치) 표본 크기와 의사결정 규칙 가이드 — [ATLAS.ti](https://doc.atlasti.com/ManualWin.v9/ICA/ICASampleSizeAndDecisionRules.html)
- **[검증]** Financial PhraseBank는 annotator 합의율별(50%/66%/75%/100%) 분할을 제공하며, 합의율 높은 분할일수록 정확도가 높게 나옴(FinBERT 0.86 vs 0.97) → 라벨 모호성이 성능 상한을 결정 — [arXiv 2305.05862](https://arxiv.org/html/2305.05862v2)
- **[검증]** 불균형 클래스(PhraseBank 약 60% neutral) 때문에 Araci는 accuracy와 macro-F1을 함께 보고 — [ar5iv 1908.10063](https://ar5iv.labs.arxiv.org/html/1908.10063)
- **[검증]** Huang et al.(2023): 학습 표본이 작을 때 FinBERT의 우위가 커짐 → 소규모 라벨로도 도메인 사전학습 모델 미세조정이 유효 — [SUFE](https://academicnewsletter.sufe.edu.cn/info/410757)

### Inferences (권장 검증 프로토콜, 본 프로젝트용 설계안)
1. **골드셋 구축**: 영상을 시기·시장 국면별로 층화 추출하여 문장(또는 30초 구간) 약 500–1,000개. 2–3명이 코딩북(tone/stance/target/uncertainty 정의, 경계 사례 예시)에 따라 독립 라벨. 먼저 50–100개 파일럿으로 코딩북 보정.
2. **일치도**: 3명 이상·결측 허용이면 Krippendorff α(서열형 −1/0/1은 ordinal α), 2명이면 Cohen's κ도 병기; bootstrap 95% CI 보고. 목표 α≥0.80, 최소 0.667. 불일치는 다수결/조정회의로 골드 라벨 확정.
3. **방법 비교표**: KR-FinBert-SC, (미세조정) KLUE-RoBERTa/KoELECTRA, 번역+ProsusAI/finbert, 사전법, LLM zero-shot / few-shot(GPT·Claude 등)을 동일 골드셋 테스트 분할에서 accuracy, macro-F1, 클래스별 F1, 혼동행렬로 비교. 미세조정 모델은 골드셋과 학습셋을 분리(데이터 누수 방지).
4. **LLM-사람 일치**: LLM을 "추가 코더"로 보고 사람과의 κ/α 산출 → 사람 간 일치도와 비슷하면 대규모 라벨링 대체 근거.
5. **집계 수준 타당성**: 영상/일/주 단위 지수 간 Pearson·Spearman 상관(방법 간 수렴 타당도), 외부 지표(예: 한국은행 뉴스심리지수, KOSPI 수익률)와의 동시 상관 확인.
6. **Robustness**: 최종 역지표 회귀를 (a) 각 모델 점수, (b) 다수 모델 평균/첫 주성분 앙상블, (c) tone vs stance 버전으로 반복; 결과 부호·유의성 일관성 보고. LLM은 종목명 마스킹 버전과 비교해 look-ahead 민감도 점검.

### Gaps
- 금융 감성 라벨링에 필요한 최소 표본 수에 대한 정량적 권고(검정력 기반)는 찾지 못함 — 위 500–1,000은 연구자 설계안이며 출처 없음.
- 한국어 유튜브 금융 발화에 대한 사람 간 일치도 기존 보고치 없음.

---

## 부록: 후보 방법 한눈에 비교 (위 근거 요약, 수치는 각 출처 참조)

| 방법 | 대표 ID/자료 | 언어 | 출력 | 장점 | 한계 |
|---|---|---|---|---|---|
| KR-FinBert-SC | `snunlp/KR-FinBert-SC` | 한국어 | neg/neu/pos 확률 | 즉시 사용, 금융 사전학습, 자기보고 acc 0.963 | 뉴스·리포트 도메인, 평가셋 불명, tone만 |
| 직접 미세조정 | `klue/roberta-base`, KoELECTRA + `amphora/KorFin-ASC` + 자체 라벨 | 한국어 | 사용자 정의(tone/stance) | 도메인 적응, stance 학습 가능 | 라벨 비용 |
| 번역+영문 FinBERT | `ProsusAI/finbert`, `yiyanghkust/finbert-tone` | 영어 | 3클래스 | 검증된 영문 벤치마크 | 이중 오류, 은어 오역 |
| 사전법 | LM(2011), KOSELF, KNU 사전 확장 | 영/한 | 단어 카운트 비율 | 투명·재현 | 구어·부정·반어 취약, 정확도 낮음 |
| LLM zero/few-shot | GPT-4급, Claude 등 | 다국어 | 프롬프트 정의(JSON) | 구어 이해, stance/target/uncertainty 동시 추출 | look-ahead·distraction, 비용, 재현성(버전 고정 필요) |
