# 유튜브 영상 텍스트 추출과 전처리 (한국어 금융 유튜브 → 감성 분석용 문장)

> 범위: 전인구경제연구소 영상을 텍스트로 가져와 정제하고, 종목/지수에 연결된 문장으로 만드는 단계까지만 다룸. 감성 점수화와 역지표 검정은 다루지 않음.
> 조사 환경 제약: 이 세션에서는 developers.google.com, arxiv.org를 직접 열 수 없었음(네트워크 허용 목록 밖). 해당 출처는 검색 결과의 요약/스니펫으로만 확인했으므로, 최종 보고서에 쓰기 전에 원문을 다시 확인할 것.

## 1. 자막 확보: YouTube Data API v3, youtube-transcript-api, yt-dlp, ASR(Whisper)

### Takeaway
메타데이터(영상 ID, 제목, 설명, 게시 시각 UTC)는 YouTube Data API v3로 수집함. 공식 `captions.download`는 영상 소유자의 OAuth 권한이 있어야 하므로 제3자 채널 자막은 사실상 받을 수 없음. 자막 본문은 youtube-transcript-api나 yt-dlp로 한국어 자동 자막(`ko`)을 받고, 자막이 없거나 품질이 나쁜 영상만 Whisper 계열 ASR로 보완하는 하이브리드 방식이 현실적임. 유튜브 자동 자막과 Whisper를 같은 한국어 데이터에서 CER로 직접 비교한 공개 연구는 찾지 못했으므로, 팀이 직접 소표본을 만들어 비교해야 함.

### Cited Findings
**YouTube Data API v3 (메타데이터와 쿼터)**
- 기본 쿼터는 프로젝트당 하루 10,000 units. `search.list`는 호출당 100 units, `videos.list` 같은 목록 조회는 대체로 1 unit임 — [YouTube Data API Quota Calculator](https://developers.google.com/youtube/v3/determine_quota_cost), [API Overview](https://developers.google.com/youtube/v3/getting-started) (검색 스니펫으로 확인)
- 공식 쿼터표에 `captions.list`는 50 units로 나옴. 제3자 블로그는 `captions.download`가 200 units이고 영상 소유자의 OAuth가 필요하다고 함(공식표로는 미확인) — [Quota Calculator](https://developers.google.com/youtube/v3/determine_quota_cost); [DEV Community 블로그](https://dev.to/qcrao/what-i-learned-squeezing-the-youtube-data-api-v3-quota-for-a-side-project-3304)
- 실무 팁(추론에 가까움): 채널의 업로드 재생목록(`channels.list` → `contentDetails.relatedPlaylists.uploads`)을 `playlistItems.list`(1 unit)로 넘기면, 100 units짜리 `search.list` 없이 전체 영상 목록을 저비용으로 얻을 수 있음. 위 목록 조회 1 unit 원칙에 근거함 — [API Overview](https://developers.google.com/youtube/v3/getting-started)

**youtube-transcript-api (jdepoix)**
- 자동 생성 자막도 지원함. `languages` 인자에 우선순위 목록을 넘김(기본값은 영어). 한국어는 `languages=['ko']`. 기본 동작은 수동 자막을 자동 자막보다 우선함. `list(video_id)`로 자막 목록을 보고 `find_generated_transcript()`로 자동 자막만 고를 수 있음 — [GitHub README](https://github.com/jdepoix/youtube-transcript-api)
- 반환값은 snippet 리스트이고 각 snippet에 `text`, `start`, `duration`이 있음. `to_raw_data()`를 쓰거나 JSON/WebVTT/SRT formatter로 내보낼 수 있음 — [GitHub README](https://github.com/jdepoix/youtube-transcript-api)
- IP 차단: README는 "YouTube has started blocking most IPs that are known to belong to cloud providers"라고 경고함. 이 경우 `RequestBlocked`/`IpBlocked` 예외가 남. 자체 서버도 요청이 많으면 차단될 수 있음. 정적 프록시보다 회전형 residential 프록시를 권장하며(Webshare 연동 클래스 제공, 링크는 리퍼럴), "using a proxy doesn't guarantee that you won't be blocked"라고 덧붙임 — [GitHub README](https://github.com/jdepoix/youtube-transcript-api)
- 쿠키 인증(연령 제한 영상용)은 최근 YouTube 변경으로 "currently not available" — [GitHub README](https://github.com/jdepoix/youtube-transcript-api)

**yt-dlp**
- 한국어 자동 자막만 받기: `yt-dlp --write-auto-sub --sub-lang ko --skip-download "URL"`. 결과는 `*.ko.vtt` 등으로 저장됨 — [NoteLM 한국어 가이드](https://www.notelm.ai/blog/youtube-transcript-korean)
- 포맷 선호는 `--sub-format`(예: `"ass/srt/best"`)으로, 변환은 `--convert-subs srt`로 지정함. `vtt`, `json3` 등을 `--sub-format`으로 고르는 예시가 있음 — [yt-dlp help (wikidocs)](https://wikidocs.net/381132), [gist 예시](https://gist.github.com/arlm/0cc2419ef2260bb896ecd389803f9719), [agent-skills 예시](https://agent-skills.md/skills/jung3fun/claude/youtube-transcript)
- 권장 형태(미검증): `yt-dlp --write-auto-subs --sub-langs ko --sub-format "json3/vtt" --skip-download URL`. 먼저 `--list-subs`로 실제 제공 포맷을 확인할 것 — 위 출처를 종합

**ASR: Whisper / faster-whisper / 한국어 파인튜닝 모델**
- 자동 자막과 Whisper의 한국어 CER을 직접 비교한 학술 수치는 찾지 못함. 블로그들은 "유튜브 자동 자막의 한국어 인식률이 들쭉날쭉하고 Whisper large-v3가 체감상 낫다"고 하지만 측정 근거는 없음 — [khiopost 블로그](https://khiopost.pages.dev/whisper-youtube-subtitle-2), [brunch 비교글](https://brunch.co.kr/@sukistory/145)
- 벤더 벤치마크(이해 상충 있음): Soniox의 2023 한국어 벤치마크는 실제 YouTube 영상을 테스트셋으로 썼고, OpenAI(호스팅 API) CER 12.10%, Soniox 6.07%를 보고함. YouTube 자막 열은 없음 — [Soniox Korean Benchmarks 2023 (PDF)](https://soniox.com/media/SonioxKoreanBenchmarks2023.pdf), [Soniox vs OpenAI Korean](https://soniox.com/compare/soniox-vs-openai/korean)
- Whisper large-v3 원본의 KsponSpeech eval_clean CER은 모델 카드마다 다름(약 12% 대 17.03%). 같은 카드에서 파인튜닝 모델은 6.83%를 보고함. 평가 설정이 달라 직접 비교하기 어렵고 모두 자가 보고 수치임 — [batiai/batisay-ko-base](https://huggingface.co/batiai/batisay-ko-base), [batiai/batisay-ko-large-GGUF](https://huggingface.co/batiai/batisay-ko-large-GGUF)
- BuzzASR 한국어 모델: FLEURS와 Common Voice를 합친 셋에서 CER 4.61, zero-shot large-v3는 5.72(자가 보고) — [BuzzASR/korean](https://huggingface.co/BuzzASR/korean)
- 한국어 데이터로 Whisper를 파인튜닝하면 CER이 크게 개선되고 모델이 클수록 좋아진다는 국내 연구가 있음 — [koreascience JAKO202330043250854](https://koreascience.kr/article/JAKO202330043250854.page)
- 한국어처럼 교착어인 언어에서는 형태 변화와 띄어쓰기 오류의 영향을 덜 받는 CER이 WER보다 전사 충실도를 잘 반영함 — [GNU scholarworks, Whisper 한국어 원격진료 연구](https://scholarworks.gnu.ac.kr/item/e79f88fa-3eea-48cf-81dc-c918ff865d30)
- Whisper의 환각과 반복: 30초 창 단위로 이전 창의 출력을 문맥으로 쓰기 때문에 오류가 다음 구간으로 번질 수 있음. 긴 침묵이 많은 장시간 오디오에서 특히 심함. faster-whisper는 `vad_filter=True`(Silero VAD)를 지원함. 이전 텍스트 조건화를 끄면 반복 루프가 줄지만 창 사이 일관성은 떨어짐 — [Whisper-CD 논문 arXiv 2603.06193](https://arxiv.org/html/2603.06193v1), [popularai 블로그](https://www.popularai.org/p/whisper-hallucinations-during-silence), [OpenAI community](https://community.openai.com/t/whisper-hallucination-how-to-recognize-and-solve/218307)
- WER류 지표는 구두점과 숫자 형식 오류를 무시하고, Whisper 환각을 충분히 벌주지 못한다는 비판이 있음 — [3Play Media 2024 State of ASR](https://go.3playmedia.com/hubfs/WP%20PDFs/The%202024%20State%20of%20Automatic%20Speech%20Recognition%20Report_Final_Remediated-1.pdf), [speakerdeck](https://speakerdeck.com/player/722546bdacd944eab9951d033c5c9229)

**선행연구의 데이터 구축 예시**
- VideoConviction(2025): 미국 주식 핀플루언서 YouTube 영상의 전체 transcript와 전문가 주석으로 데이터셋을 구축함. 핀플루언서 추천의 반대로 베팅하면 S&P 500 대비 연 6.8% 초과수익이 나지만 위험이 더 큼(Sharpe 0.41 대 0.65). 본 프로젝트의 역지표 가설과 가장 가까운 YouTube 기반 선행연구임 — [arXiv 2507.08104](https://arxiv.org/html/2507.08104v1) (검색 요약으로 확인, transcript 획득 방식은 미확인)

### Inferences
- 권장 파이프라인: (1) Data API로 업로드 재생목록 전체의 `videoId`, `publishedAt`, `title`, `description`, `duration`을 수집 → (2) youtube-transcript-api로 `ko` 자동 자막을 받고, 실패하면 yt-dlp를 시도 → (3) 둘 다 실패하거나 품질 점검에 걸린 영상은 yt-dlp로 오디오만 받아 faster-whisper(large-v3 또는 한국어 파인튜닝 모델, `vad_filter=True`, `language="ko"`)로 전사.
- 이 세션도 클라우드 환경이므로 차단될 가능성이 높음. 수집은 연구원 개인 PC(가정용 IP)에서 요청 간 지연을 두고 천천히 돌리는 편이 프록시 구매보다 ToS 측면에서도 덜 문제적임.
- 품질 검증: 영상 20~30개에서 1~2분 구간을 무작위로 뽑아 사람이 정답 전사를 만들고, 자동 자막과 Whisper의 CER을 직접 계산할 것. 특히 종목명, 숫자, 영어 약어(예: "엔비디아", "HBM", "PER")의 오인식률을 따로 세는 것이 감성/타깃 링크 정확도에 더 중요함.
- 자동 자막은 구두점이 없고 snippet이 2~5초 단위로 쪼개져 있음. 문장 분리 전에 snippet을 이어 붙이되 `start` 시각을 보존해야 문장↔영상 시각 매핑이 가능함.

### Gaps
- 유튜브 한국어 자동 자막의 CER/WER 공식 수치: Google이 공개한 자료를 찾지 못함.
- `captions.download` 쿼터 비용과 권한 요건을 공식 문서 원문으로 확인하지 못함(developers.google.com 접근 불가).
- VideoConviction이 자막을 어떻게 얻었는지(YouTube 자막인지 ASR인지): arXiv 원문 접근 불가로 미확인.
- faster-whisper의 한국어 속도/정확도 벤치마크: 신뢰할 만한 출처를 찾지 못함.

## 2. 한국어 전처리: 문장 분리, 구두점 복원, 형태소 분석, 정규화, 불용어/필러

### Takeaway
구두점이 없는 자동 자막은 (a) 구두점 복원 모델로 마침표를 넣은 뒤 분리하거나, (b) kss처럼 형태소 기반으로 종결어미를 인식하는 분리기를 바로 쓰는 두 방법이 있음. 형태소 분석은 설치가 쉽고 빠른 Kiwi(kiwipiepy)나 Mecab-ko를 권장하고, Okt는 SNS 단문용으로 쓰는 편이 적절함. FinBERT류 감성 모델의 입력은 원문 문장을 그대로 쓰고, 형태소/불용어 처리는 사전 기반 감성이나 키워드 분석에만 적용할 것.

### Cited Findings
- kss(현재 이름은 "Korean String processing Suite", hyunwoongko). v6.0.0부터 `Kss` 클래스 인터페이스를 쓰고, 문장 분리 backend로 `mecab`, `pecab`, `punct`를 지원함. 예전 함수형 `split_sentences`도 하위 호환됨 — [kss v6.0.0 release (미러)](https://github-users.yhajoa.workers.dev/hyunwoongko/kss/releases/tag/v6.0.0), [GitHub repo](https://github.com/hyunwoongko/kss)
- 현재 README 기준 `split_sentences` backend는 `mecab`, `pecab`, `punct`, `fast`이고, `strip`, `return_morphemes`, `ignores`, `num_workers`(리스트 입력 시 병렬 처리) 옵션이 있음. 그 밖에 `split_morphemes`, `normalize`, `preprocess`, `correct_spacing`, `summarize_sentences`, `extract_keywords` 모듈을 제공함. mecab을 설치하면 훨씬 빠름 — [kss README](https://raw.githubusercontent.com/hyunwoongko/kss/main/README.md)
- 4.x 벤치마크 표에서 pecab과 mecab backend의 분리 성능은 거의 같았음 — [PyPI kss 4.x](https://pypi.org/project/kss/4.5.2)
- 구두점 복원: `whooray/koen_punctuation`(gte-multilingual-mlm-base 기반, 한·영 구어 텍스트용)은 평가셋 accuracy 0.9797, macro F1 0.8256을 보고함. 다만 학습 데이터 정보가 "None"으로 비어 있음. PyPI `spokentxt-punctuation-restoration` 패키지로 CPU/GPU에서 실행할 수 있음 — [HF whooray/koen_punctuation](https://huggingface.co/whooray/koen_punctuation), [PyPI spokentxt-punctuation-restoration](https://pypi.org/project/spokentxt-punctuation-restoration/)
- NVIDIA Riva에 한국어 BERT 구두점/대소문자 복원 모델이 있음(쉼표, 마침표, 물음표. NVIDIA 스택 필요) — [NGC catalog](https://catalog.ngc.nvidia.com/orgs/nvidia/teams/riva/models/punctuationcapitalization_ko_kr_bert_base)
- 띄어쓰기 교정: PyKoSpacing — [GitHub haven-jeon/PyKoSpacing](https://github.com/haven-jeon/pykospacing). kss에도 `correct_spacing`이 있음 — [kss README](https://raw.githubusercontent.com/hyunwoongko/kss/main/README.md)
- Kiwi: 저자(Kakao)의 2024 논문은 모호성 해소 평균 정확도 86.7%로, 딥러닝 기반 오픈소스 분석기(50~70%)보다 높다고 보고함. 속도도 더 빠르다고 하며, 미등록어(OOV)와 방언에는 한계가 있다고 밝힘. 자가 평가이고 모호성 해소에 한정된 지표임 — [Kiwi 논문 (KJDH)](https://accesson.kr/kjdh/assets/pdf/43508/journal-1-1-109.pdf)
- KoNLPy는 Java 기반이라 느리고, Kiwi는 C++ 기반이라 설치가 쉬움. Kiwi는 KoNLPy보다 더 잘게 분석하며 품사 태그 체계도 Okt와 다름 — [wikidocs 313963](https://wikidocs.net/313963), [wikidocs 302542](https://wikidocs.net/302542)
- Okt는 SNS 단문에 강하고 Mecab은 빠르고 정확하다는 정성 평가가 있음(정량 벤치마크는 없음) — [wikidocs 302542](https://wikidocs.net/302542)

### Inferences
- 추천 순서: snippet 결합 → 정규화(반복 문자, 공백, 전각/반각, "[음악]"·"[박수]" 같은 자막 태그 제거) → 구두점 복원 또는 kss `split_sentences(backend="mecab"|"pecab")` → 너무 긴 문장(예: 150자 초과)은 kss로 다시 분리 → 너무 짧은 문장(예: 5어절 미만)은 앞뒤 문장과 병합.
- 금융 용어 OOV 대응: Kiwi의 사용자 사전(`add_user_word`)이나 Mecab 사용자 사전에 종목명, 상품명, 신조어("떡상", "물타기", "불장", "줍줍" 등)를 등록하면 형태소 분해 오류가 줄어듦(일반적 기능으로 알려져 있으나 이번 조사에서 별도 문서는 확인하지 않음).
- 필러/불용어: 구어 필러("어", "음", "그", "이제", "뭐", "약간", "진짜", "그러니까", "자 여러분", 구독·좋아요 요청, 광고 고지)는 감성 점수에 노이즈가 됨. 다만 "진짜 위험합니다"의 "진짜"는 강도 부사이므로 BERT 입력에서는 필러를 지우지 말고, 인트로·아웃트로·광고 문장만 규칙으로 제거하는 편이 안전함.
- 감성 모델이 문장 단위 분류기(KR-FinBert-SC 등)라면 형태소화된 토큰이 아니라 정규화만 한 원문 문장을 넣어야 함(모델 토크나이저가 따로 있음).

### Gaps
- 구두점이 없는 한국어 ASR 출력에서 kss와 구두점 복원 모델의 분리 정확도를 비교한 공개 벤치마크를 찾지 못함.
- Kiwi, Mecab, Okt를 같은 금융/구어 코퍼스에서 정량 비교한 독립 연구를 찾지 못함.
- kss README의 최신 벤치마크 수치는 문서가 길어 일부만 확인함.

## 3. 타깃(종목/지수) 연결: 사전 매칭, NER, LLM 추출, 상호참조, 복수 타깃

### Takeaway
한국어 종목 링크는 KRX 상장 종목 마스터와 별칭 사전으로 1차 매칭하고, 모호하거나 대명사로 지칭된 문장은 LLM으로 2차 추출하는 하이브리드 방식이 표준적임. 감성은 "문장 × 타깃" 쌍(aspect/target-based) 단위로 매겨야 한 문장에 상반된 평가가 섞여도 처리할 수 있음.

### Cited Findings
- 한국어 금융 감성용 공개 모델: KR-FinBert(금융 추가 사전학습)와 KR-FinBert-SC(감성 분류). 경제 뉴스 72개 매체, 증권사 16곳의 애널리스트 리포트로 학습했고, 50,000문장 라벨셋에서 accuracy 0.963을 자가 보고함(KcBert-large 0.955, KoBert 0.817) — [HF snunlp/KR-FinBert-SC](https://huggingface.co/snunlp/KR-FinBert-SC), [README](https://huggingface.co/snunlp/KR-FinBert-SC/blob/main/README.md?code=true)
- GPT-3.5/4는 한국어 감성 분석에서 별도 학습 없이도 KoBERT 등과 견줄 만한 성능을 보였다는 2024 JKSCI 연구 — [koreascience JAKO202419773498885](https://koreascience.kr/article/JAKO202419773498885.pdf)
- 자본시장연구원 자본시장 심리지수는 범용 트랜스포머 LLM을 한국어 뉴스에 적용해 시장 참여자의 시각을 수치화함 — [KCMI report 2227](https://www.kcmi.re.kr/en/report/report_view?report_no=2227)
- 국내 선행연구 "Stock Market Prediction Using Sentiment on YouTube Channels"(2023, 대한산업공학회지 계열) — [koreascience JAKO202320757623831](https://koreascience.kr/article/JAKO202320757623831.pdf)
- VideoConviction은 영상별로 종목 티커와 추천 방향, 확신도(conviction)를 전문가가 주석했음 — [arXiv 2507.08104](https://arxiv.org/html/2507.08104v1) (요약 기준)

### Inferences
- **사전 구축**: KRX 정보데이터시스템/`pykrx`/`FinanceDataReader`로 KOSPI·KOSDAQ 종목명과 코드를 받은 뒤, 별칭을 직접 추가함. 예: 삼성전자 = {삼전, 삼성, 005930}, SK하이닉스 = {하이닉스, 하닉}, LG에너지솔루션 = {엘지엔솔, 엔솔}, 지수 = {코스피, 코스닥, 나스닥, S&P, 미장, 국장}, 해외 종목 한글 표기 = {엔비디아, 테슬라, 애플}. 다만 "삼성"처럼 그룹명과 겹치는 별칭은 모호하므로 별도 처리가 필요함.
- **매칭 기법**: Aho–Corasick 같은 다중 문자열 매칭 + Kiwi 사용자 사전 등록으로 형태소 경계를 확인함(예: "LG화학적"처럼 부분 문자열이 오탐되는 것을 방지). ASR 오인식(예: "하이닉스"가 "하이 닉스"로 끊김)에 대비해 공백 제거 후 매칭과 편집거리 기반 퍼지 매칭을 함께 씀.
- **상호참조/생략**: 한국어 구어에서는 "이 회사", "얘는", "여기" 같은 지시어나 주어 생략이 잦음. 규칙 기반으로는 직전 N문장(예: 3문장) 안에서 마지막으로 언급된 타깃을 상속하고, 정확도가 중요하면 LLM에 문맥 창(앞 5문장)과 함께 "이 문장이 평가하는 종목/지수와 각각의 방향(상승/하락/중립), 예측인지 여부"를 JSON으로 출력하게 함. LLM 결과는 100~200문장을 사람이 라벨링해 정밀도/재현율로 검증할 것.
- **복수 타깃**: "삼성전자는 빠지는데 하이닉스는 오른다" 같은 문장은 (문장, 타깃) 쌍으로 펼치고, 타깃별 절(clause)을 쉼표나 대조 연결어미("-는데", "-지만", "반면")로 나눠 감성을 매기는 ABSA 프레임이 적합함.
- **시장 전체 vs 종목**: 역지표 가설이 KOSPI 대상이라면 "시장/지수" 타깃 문장과 개별 종목 문장을 분리 집계해야 함. 거시 키워드(금리, 환율, 경기침체)는 별도 "macro" 타깃으로 태깅하는 방안을 고려할 것.

### Gaps
- 한국어 종목명 NER 전용 공개 모델/데이터셋은 이번 검색에서 확인하지 못함(KLUE-NER 등 일반 NER은 ORG만 구분함. 이 부분은 미검증).
- 'junbankkullab' GitHub 프로젝트는 검색으로 찾지 못함. 저장소명이나 URL을 직접 확인해야 함.

## 4. 필터링: 예측(미래지향) 문장 vs 과거 서술, 게스트 영상, 분석 단위, 제목/썸네일

### Takeaway
역지표 검정의 대상은 "앞으로 오른다/내린다"는 예측·권유 발언이므로, 미래지향 문장(FLS) 필터를 두고 과거 시황 서술과 분리해야 함. 영어에는 FinBERT-FLS가 있지만 한국어 FLS 분류기는 찾지 못했으므로, 시제·양태 어미 규칙과 LLM 라벨링을 조합하는 것이 현실적임. 분석 단위는 문장 단위로 점수를 매긴 뒤 영상 단위로 집계하고, 제목·썸네일은 별도 신호로 병행하는 것을 권장함.

### Cited Findings
- FinBERT-FLS: 미국 Russell 3000 기업 연차보고서 MD&A 문장 3,500개를 수작업 주석해 학습함. 3분류(Specific FLS, Non-specific FLS, Not-FLS) — [HF yiyanghkust/finbert-fls](https://huggingface.co/yiyanghkust/finbert-fls)
- FLS-RoBERTa: 10-K, 10-Q, 8-K, 실적발표 transcript, 뉴스 등으로 학습한 이진(FLS/Non-FLS) 분류기 — [HF soleimanian/fls-roberta](https://huggingface.co/soleimanian/fls-roberta)
- John Snow Labs의 상용 FLS 분류기는 accuracy 0.92, macro F1 0.91을 보고함 — [JSL finclf_bert_fls](https://nlp.johnsnowlabs.com/2022/09/06/finclf_bert_fls_en.html)
- 트윗 기반 연구(Kakhbod 외, AEA 2025): 핀플루언서의 56%가 음(-)의 스킬(월 -2.3% 비정상수익)을 보였음. 반면 숙련된 핀플루언서는 수익률에 역행(contrarian)하는 경향, 즉 하락 후 긍정 발언을 하는 경향이 있었음. 과거 수익률에 대한 반응(서술)과 예측을 분리해야 하는 이유를 보여줌 — [AEA 2025 program](https://www.aeaweb.org/conference/2025/program/paper/i3ry3n4t)

### Inferences
- **한국어 미래지향 규칙(1차 필터)**: 미래·추측·권유 표지. 예: "-ㄹ 것이다/-ㄹ 겁니다", "-겠-", "-ㄹ 수 있다", "-ㄹ 가능성", "전망", "예상", "오를/떨어질", "사세요/파세요/담으세요/조심하세요", "하반기/내년/다음 주", "목표가". 과거 서술 표지. 예: "-었/았-", "어제", "지난주", "기록했다", "마감했다". 규칙 결과를 LLM이나 사람 라벨 300~500문장으로 검증한 뒤, 필요하면 KR-FinBert에 한국어 FLS 분류 헤드를 파인튜닝함.
- **조건부·가정 발언**: "만약 금리가 내리면 오를 수 있다"처럼 조건이 붙은 예측은 약한 예측으로 가중치를 낮추고, 위험 고지성 문장(Non-specific FLS에 해당)은 제외하는 방안이 있음.
- **게스트 영상 분리**: 제목·설명의 "(ft. OOO)", "초대석", "인터뷰", "대담" 키워드로 1차 식별함. 화자 분리(pyannote 등 diarization)로 진행자 발언만 남기는 방법도 있음. 가설이 '전인구 본인'의 역지표라면 게스트 영상은 제외하거나 별도 더미로 통제할 것.
- **분석 단위**: (a) 문장×타깃 점수 → (b) 영상×타깃 평균(또는 예측 문장만의 평균, 문장 수 가중) → (c) 일/주 단위 지수. 영상 단위 LLM 요약 판정("이 영상의 KOSPI 전망: 강세/약세/중립")도 강건성 확인용으로 병행할 것.
- **제목/썸네일**: 클릭을 유도하는 제목("폭락 온다", "지금 당장 사라")은 본문보다 극단적이어서 별도 지표로 쓸 가치가 있음. 썸네일 텍스트는 Data API의 `snippet.thumbnails` URL로 이미지를 받아 OCR(EasyOCR, PaddleOCR 등 한국어 지원 도구)로 추출할 수 있음. 이번 조사에서 OCR 정확도 근거는 확인하지 않음.

### Gaps
- 한국어 금융 FLS(미래지향 문장) 분류 데이터셋/모델: 찾지 못함.
- 한국어 유튜브에서 화자 분리 정확도에 관한 근거: 조사하지 못함.

## 5. 타임스탬프: UTC→KST 변환과 거래일 매핑(look-ahead bias 방지)

### Takeaway
Data API의 `publishedAt`(UTC, ISO 8601)을 KST(UTC+9)로 바꾼 뒤, KRX 정규장 종료(15:30 KST) 이후나 휴장일에 올라온 영상은 "다음 거래일"에 귀속시켜야 look-ahead bias를 막을 수 있음. 2025년 이후 대체거래소(넥스트레이드)와 시간외 거래 확대로 거래시간 규칙이 바뀌고 있으므로, 기준(정규장 종가 기준인지 등)을 명시해야 함.

### Cited Findings
- KRX 정규장은 09:00–15:30. 휴장일은 토요일, 공휴일, 근로자의 날(5/1), 연말 마지막 날 — [KRX Global Trading Hours](https://global.krx.co.kr/contents/GLB/06/0602/0602020204/GLB0602020204T1.jsp)
- Wikipedia는 2026년 9월 14일부터 KOSPI·KOSDAQ에 16:00–20:00 시간외 세션이 확대된다고 기술함(2차 출처라 KRX 공지로 확인 필요). 일부 사이트는 종료를 15:20으로 잘못 표기함 — [Wikipedia Korea Exchange](https://en.wikipedia.org/wiki/Korea_Exchange), [tradinghours.com](https://www.tradinghours.com/exchanges/krx/trading-hours)
- 파이썬 `exchange_calendars`가 XKRX(한국거래소) 휴장일 캘린더를 제공함. 구 `trading_calendars`(Quantopian)는 유지보수가 중단됨 — [jooojub 블로그](https://jooojub.github.io/en/snippets/content/2026-03-03-stash-check-trading-holidays-using-exchange_calendars), [awesome.ecosyste.ms trading_calendars](https://awesome.ecosyste.ms/projects/github.com%2Fquantopian%2Ftrading_calendars)

### Inferences
- 구현: `pd.to_datetime(publishedAt, utc=True).tz_convert("Asia/Seoul")` → `cal = xcals.get_calendar("XKRX")` → 게시 시각이 세션 종료 전이면 당일, 이후면 `cal.next_session(date)`에 귀속함. 장중(09:00–15:30) 게시분은 보수적으로 다음 거래일에 귀속시키거나, 당일 종가 대비 수익률을 쓰지 않도록 처리함.
- `publishedAt`은 업로드 시각이 아니라 공개 시각이지만, 예약 공개·프리미어·라이브 영상은 시각이 다를 수 있음. 라이브는 `liveStreamingDetails.actualStartTime`을 함께 확인할 것.
- 미국장 관련 발언(나스닥, 엔비디아)은 미국 거래일(XNYS)에 따로 매핑해야 함. KST 아침 영상이 직전 미국장 결과를 서술하는 경우가 많아 과거 서술 오염에 주의할 것.
- 휴장일 캘린더는 KRX 공지와 교차 검증할 것(임시공휴일, 선거일 등).

### Gaps
- `exchange_calendars` XKRX 캘린더가 2025년 이후 넥스트레이드 및 시간외 확대를 어떻게 반영하는지 확인하지 못함.
- 넥스트레이드 거래시간을 1차 출처로 확인하지 못함.

## 6. 법적·윤리적 유의사항

### Takeaway
YouTube 이용약관은 사전 서면 허가 없이 로봇이나 스크레이퍼 같은 자동화 수단으로 서비스에 접근하는 것을 금지함. youtube-transcript-api와 yt-dlp는 비공식 경로이므로 ToS상 회색지대이거나 위반 소지가 있음. 공식 경로는 Data API(메타데이터)와 YouTube Researcher Program임. 수업 프로젝트에서는 소량·저빈도 수집, 원문 비공개(재배포 금지), 파생 지표만 공개하는 원칙을 명시하는 것이 바람직함.

### Cited Findings
- YouTube ToS: "access the Service using any automated means (such as robots, botnets or scrapers) except (a) ... public search engines ... robots.txt ... or (b) with YouTube's prior written permission" — [YouTube Terms of Service](https://www.youtube.com/terms)
- YouTube Researcher Program은 자격 있는 기관 소속 연구자를 대상으로 하며, Program ToS와 Developer API ToS를 모두 지켜야 함 — [YouTube Researcher Program Terms](https://research.youtube.com/policies/terms)
- API 서비스 약관상 YouTube는 접근을 정지·종료하고 사용을 감사할 수 있음 — [YouTube API Services Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- youtube-transcript-api README 자체도 클라우드 IP 차단과 프록시 사용을 다루고 있음. 이는 이 경로가 YouTube가 막으려 하는 비공식 접근이라는 점을 보여줌 — [GitHub README](https://github.com/jdepoix/youtube-transcript-api)

### Inferences
- 실무 원칙: (1) 전사 원문은 비공개 저장소에만 두고 GitHub 공개 저장소에 커밋하지 않음(`.gitignore` 처리). (2) 보고서에는 통계와 짧은 인용만 포함함(저작권법상 공정이용 범위). (3) 오디오 파일은 ASR 후 삭제함. (4) 수집 방법과 한계를 보고서에 투명하게 밝힘. (5) 특정 유튜버를 "역지표"로 단정하는 표현은 명예 문제를 피하기 위해 통계적 검정 결과로 한정해 서술함.
- KAIST 소속이면 Researcher Program 신청이 가능할 수 있지만, 승인 기간과 transcript 포함 여부는 불확실함(Gaps 참조).

### Gaps
- Researcher Program 데이터에 자막/transcript가 포함되는지 확인하지 못함.
- 한국 저작권법상 연구 목적의 텍스트·데이터 마이닝(TDM) 면책 조항 현황(개정안 진행 상황)을 조사하지 못함.
