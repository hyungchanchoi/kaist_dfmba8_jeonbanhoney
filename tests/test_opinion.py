import pandas as pd

from jeoningu.text.opinion import classify, extract_opinions, summarize


def test_classify_types():
    assert "판단추정" in classify("지금은 중립적으로 가는게 좋은 거 같아요.")["categories"]
    assert "예측" in classify("내년에는 코스피가 크게 오를 겁니다.")["categories"]
    assert "권유경고" in classify("이럴 때는 무리하게 사시면 안 됩니다.")["categories"]
    assert "1인칭" in classify("제가 보기에는 아직 바닥이 아닙니다.")["categories"]
    assert "평가" in classify("지금 반도체는 저평가 구간입니다.")["categories"]


def test_classify_excludes_facts_and_greetings():
    assert classify("어제 코스피는 3% 하락했습니다.")["categories"] == ""
    assert classify("안녕하세요, 오늘도 좋은 아침입니다.")["categories"] == ""


def test_reported_flag():
    r = classify("금리를 빨리 올려야 한다고 주장하는 사람들이 있습니다.")
    assert r["categories"] and r["reported"]


def test_extract_and_summarize():
    s = pd.DataFrame({"video_id": ["a"] * 3, "month_kst": ["2026-06"] * 3, "guest": [False] * 3,
                      "sent_idx": [0, 1, 2],
                      "sentence": ["어제 삼성전자가 올랐습니다.", "저는 더 오를 거라고 봅니다.", "감사합니다."]})
    v = pd.DataFrame({"video_id": ["a"], "title": ["t"], "published_at": ["2026-06-15T01:00:00Z"]})
    o = extract_opinions(s, v)
    assert list(o["sent_idx"]) == [1]
    assert o.loc[0, "prev_sentence"] == "어제 삼성전자가 올랐습니다."
    assert o.loc[0, "date_kst"] == "2026-06-15 10:00"
    sm = summarize(o, s)
    assert sm.loc[0, "n_opinion"] == 1 and sm.loc[0, "n_sentences"] == 3
