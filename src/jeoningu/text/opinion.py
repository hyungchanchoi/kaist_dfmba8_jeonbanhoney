"""개인 견해 문장 추출: 자막 문장 중 화자의 판단·예측·권유·평가가 드러나는 문장을 규칙으로 골라냅니다.

목적
  영상별로 '이 사람이 무엇을 어떻게 본다고 말했는가'를 한눈에 보고, 사람 라벨링이나 LLM 채점의
  후보 문장 목록으로 씁니다. 사실 서술(어제 코스피가 3% 내렸다)과 진행 멘트(안녕하세요)는 뺍니다.

로직 (문장마다 정규식 5종, 하나라도 맞으면 견해 문장)
  1인칭    : 저는, 제가 볼 때, 제 생각, 개인적으로, 솔직히 ...
  판단추정 : 생각합니다, ~것 같아요, ~다고 봅니다, 예상합니다, ~지 않을까 ...
  예측     : 오를 겁니다, 떨어질 거예요, 가능성이 높다 ...
  권유경고 : 사세요, 하셔야, 하시면 안 됩니다, ~면 좋겠습니다, 조심 ...
  평가     : 저평가, 고평가, 거품, 과열, 기회입니다, 위험합니다 ...
  - 인사·구독·광고 멘트는 제외합니다.
  - '~라고 주장하는 사람들' 같은 남의 말 전달은 reported=True 로 표시만 하고 남겨 둡니다.

한계
  규칙 기반이라 자동 자막의 구어체 변형을 놓치거나(재현율), 서술 문장을 잘못 잡을(정밀도) 수 있습니다.
  게스트 영상은 화자를 구분하지 못하므로 guest 열로 표시합니다.
"""
from __future__ import annotations

import re

import pandas as pd

# 받침이 ㄹ 인 한글 음절(갈, 될, 올, 받을 ...). '~ㄹ 거예요' 같은 미래 추정 어미를 동사와 상관없이 잡는 데 씁니다.
RIEUL = "".join(chr(c) for c in range(0xAC00, 0xD7A4) if (c - 0xAC00) % 28 == 8)

PATTERNS: dict[str, re.Pattern] = {
    "1인칭": re.compile(
        r"(제가\s*(보기|볼\s*때|봤을\s*때|생각|판단|느끼)|제\s*(생각|의견|판단|입장|개인적|관점|예상)|저는|저도|"
        r"저\s*같은\s*경우|저\s*같으면|저라면|개인적으로|솔직히|확실히\s*말씀)"),
    "판단추정": re.compile(
        r"(생각(을\s*)?(합니다|해요|하는데|하고|하면서|됩니다|돼요|이\s*듭|이\s*들)|"
        r"(것|거)\s*같(습니다|아요|아|다|은데|네요|더라)|(?<!도록\s)(?<!도록)겠(죠|네요|네|구나|지요)|(다|라)고?\s*(봅니다|봐요|보고\s*있|봐야|보거든|본다)|"
        r"(것|거)(으로|라고|라)\s*(봅니다|봐요|보고|예상|판단|생각)|예상(합니다|해요|됩니다|돼요|을\s*해요)|"
        r"전망(합니다|해요)|판단(합니다|해요|됩니다|돼요|이\s*됩니다)|확신|틀림없|"
        r"지\s*않을까|(지\s*않나|나|까)\s*싶(습니다|어요|네요|다))"),
    "예측": re.compile(
        rf"([{RIEUL}]\s*(겁니다|거예요|거에요|것입니다|것이다|거다|거야|거라고|것으로|가능성)|"
        r"가능성이\s*(높|크|많|있습니다|있어요)|가능(해요|합니다))"),
    "권유경고": re.compile(
        r"((?<!안녕하)(사|파|하|마|보|기다리|조심하|주의하|피하|버티|담으)세요|하시기\s*바랍니다|추천(합니다|해요|드)|"
        r"하셔야|면\s*안\s*(됩|돼|된다)|야\s*(합니다|해요|돼|됩니다|된다|한다|하죠)|면\s*좋겠|필요가\s*있|"
        r"조심(하|해)|주의(하|해)|하지\s*마)"),
    "평가": re.compile(
        r"(저평가|고평가|거품|과열|과도(하|한)|(?<!부)과(하다|합니다|해요)|말이\s*안\s*(돼|됩|되)|"
        r"기회(입니다|예요|라고|다)|위험(합니다|해요|하다|한\s*상황)|어리석|비정상)"),
}

BOILERPLATE = re.compile(r"(안녕하세요|구독|좋아요|출근|알림\s*설정|멤버십|촬영|강의|영상에서\s*뵙|다음\s*영상|링크|댓글\s*(달|남))")
REPORTED = re.compile(r"((라|다)고\s*(하더라|하네|하면서|해\s*가지고|주장|말하|얘기하|표현|전했|밝혔|발표|하는\s*사람)|"
                      r"라는\s*얘기|랍니다|래요|사람들이|분들이\s*(많|있))")


def classify(sentence: str) -> dict:
    """한 문장의 견해 유형을 돌려줍니다. categories 가 빈 문자열이면 견해 문장이 아닙니다."""
    s = str(sentence)
    if BOILERPLATE.search(s):
        return {"categories": "", "reported": False}
    cats = [k for k, p in PATTERNS.items() if p.search(s)]
    return {"categories": ";".join(cats), "reported": bool(cats) and bool(REPORTED.search(s))}


def extract_opinions(sentences: pd.DataFrame, videos: pd.DataFrame | None = None) -> pd.DataFrame:
    """문장 표(build_sentence_table 결과)에서 견해 문장만 골라 영상 정보와 앞 문장(맥락)을 붙입니다.

    반환 열: video_id, date_kst, title, guest, sent_idx, sentence, prev_sentence, categories, reported
    """
    d = sentences.sort_values(["video_id", "sent_idx"]).copy()
    d["prev_sentence"] = d.groupby("video_id")["sentence"].shift(1).fillna("")
    c = d["sentence"].map(classify).apply(pd.Series)
    d = pd.concat([d, c], axis=1)
    d = d[d["categories"] != ""]
    if videos is not None and len(videos):
        v = videos[["video_id", "title", "published_at"]].copy()
        v["date_kst"] = pd.to_datetime(v["published_at"], utc=True).dt.tz_convert("Asia/Seoul").dt.strftime("%Y-%m-%d %H:%M")
        d = d.merge(v[["video_id", "title", "date_kst"]], on="video_id", how="left")
    else:
        d["title"], d["date_kst"] = "", ""
    cols = ["video_id", "date_kst", "title", "guest", "sent_idx", "sentence", "prev_sentence", "categories", "reported"]
    return d.sort_values(["date_kst", "video_id", "sent_idx"])[cols].reset_index(drop=True)


def summarize(opinions: pd.DataFrame, sentences: pd.DataFrame) -> pd.DataFrame:
    """영상별 문장 수, 견해 문장 수와 비율, 유형별 개수."""
    tot = sentences.groupby("video_id").size().rename("n_sentences")
    g = opinions.groupby(["video_id", "date_kst", "title", "guest"])
    out = g.size().rename("n_opinion").reset_index()
    for k in PATTERNS:
        out[k] = g["categories"].apply(lambda s, k=k: s.str.contains(k).sum()).to_numpy()
    out = out.merge(tot, on="video_id", how="left")
    out["share_pct"] = (out["n_opinion"] / out["n_sentences"] * 100).round(1)
    return out.sort_values("date_kst").reset_index(drop=True)
