import json
from datetime import datetime
from pathlib import Path

import pytest

from collector.main import notify_summary, run
from collector.sources.g2b import KST, G2BError

FIXTURES = Path(__file__).parent / "fixtures"
KEYWORDS = Path(__file__).parent.parent / "keywords.toml"

# 2026-12-23(수) 07:00 실행: 직전 평일 07:00은 12-22(화) 07:00이라 fixtures에 신규 공고가 생긴다.
NOW = datetime(2026, 12, 23, 7, 0, tzinfo=KST)
WEBHOOK = "https://hooks.example/x"
SITE = "https://site.example"


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


# 실제 응답 샘플의 제목에는 모빌리티 키워드가 없다. 응답 구조는 그대로 두고
# 일부 공고의 제목과 공고일만 바꿔 일치·불일치, 신규·기존 사례를 명시적으로 만든다.
# (용역/물품, 항목 위치) -> (제목, 공고일시)
OVERRIDES = {
    ("servc", 0): ("자율주행 셔틀 운영 용역", "2026-12-23 06:00:00"),  # 일치, 신규
    ("servc", 1): ("ITS 교통정보 시스템 구축", "2026-12-21 10:00:00"),  # 일치, 기존
    ("servc", 2): ("청사 청소 용역", "2026-12-23 05:00:00"),  # 불일치
    ("thng", 0): ("전기차 충전 설비 구매", "2026-12-22 09:00:00"),  # 일치, 신규
}
EXPECTED_IDS = {
    "new": [("servc", 0), ("thng", 0)],
    "old": [("servc", 1)],
}


def fixture_body(kind):
    body = load("g2b_servc_ok.json" if kind == "servc" else "g2b_thng_ok.json")
    items = body["response"]["body"]["items"]
    for (override_kind, index), (title, posted) in OVERRIDES.items():
        if override_kind == kind:
            items[index]["bidNtceNm"] = title
            items[index]["bidNtceDt"] = posted
    # 한 페이지만 있는 것으로 취급
    body["response"]["body"]["totalCount"] = len(items)
    return body


def bid_id(kind, index):
    item = fixture_body(kind)["response"]["body"]["items"][index]
    return f"{item['bidNtceNo']}-{item['bidNtceOrd']}"


def fake_fetch_factory():
    def fake(operation, params):
        return fixture_body("servc" if "Servc" in operation else "thng")

    return fake


def collect(out, sent):
    run(
        now=NOW,
        out_path=out,
        keywords_path=KEYWORDS,
        fetch_page=fake_fetch_factory(),
        post=lambda url, body: sent.append((url, body)),
        webhook_url=WEBHOOK,
        site_url=SITE,
    )


def test_수집_결과는_키워드에_일치한_공고만_저장한다(tmp_path):
    out = tmp_path / "bids.json"
    collect(out, [])
    data = json.loads(out.read_text(encoding="utf-8"))
    expected = {
        bid_id(kind, index): kind for kind, index in EXPECTED_IDS["new"] + EXPECTED_IDS["old"]
    }
    # 키워드에 일치한 공고만 남고, 용역과 물품이 모두 반영된다.
    assert {b["id"]: b["kind"] for b in data["bids"]} == expected
    assert data["generated_at"] == "2026-12-23T07:00:00+09:00"
    assert data["new_since"] == "2026-12-22T07:00:00+09:00"


def test_수집은_저장만_하고_요약은_보내지_않는다(tmp_path):
    sent = []
    collect(tmp_path / "bids.json", sent)
    assert sent == []


def test_요약은_저장된_JSON의_신규_공고_링크를_보낸다(tmp_path):
    out = tmp_path / "bids.json"
    collect(out, [])
    new_ids = [bid_id(kind, index) for kind, index in EXPECTED_IDS["new"]]
    old_ids = [bid_id(kind, index) for kind, index in EXPECTED_IDS["old"]]

    sent = []
    result = notify_summary(out, lambda url, body: sent.append((url, body)), WEBHOOK, SITE)

    assert result is True
    assert len(sent) == 1
    assert sent[0][0] == WEBHOOK
    text = sent[0][1]["text"]
    assert "신규 입찰공고 2건" in text
    for new_id in new_ids:
        assert f"{SITE}/bids/{new_id}" in text
    # 기준 시각 이전 공고는 요약에 들어가지 않는다.
    for old_id in old_ids:
        assert old_id not in text


def test_Slack_전송이_실패해도_예외를_던지지_않는다(tmp_path):
    out = tmp_path / "bids.json"
    collect(out, [])

    def broken(url, body):
        raise OSError("Slack 장애")

    assert notify_summary(out, broken, WEBHOOK, SITE) is False


def test_웹훅이_없으면_요약을_보내지_않는다(tmp_path):
    out = tmp_path / "bids.json"
    collect(out, [])
    result = notify_summary(out, lambda url, body: pytest.fail("전송하면 안 됨"), None, SITE)
    assert result is False


def test_사이트_주소가_비어_있으면_실패한다(tmp_path):
    out = tmp_path / "bids.json"
    collect(out, [])
    with pytest.raises(ValueError, match="SITE_URL"):
        notify_summary(out, lambda url, body: pytest.fail("전송하면 안 됨"), WEBHOOK, "")


@pytest.mark.parametrize(
    "fixture, expected",
    [
        ("g2b_error_invalid_key.json", "SERVICE_KEY_IS_NOT_REGISTERED_ERROR"),
        ("g2b_error_range_8days.json", "07"),
    ],
)
def test_API_오류면_실패_알림을_보내고_예외를_다시_던진다(tmp_path, fixture, expected):
    out = tmp_path / "bids.json"
    sent = []

    def failing(operation, params):
        return load(fixture)

    with pytest.raises(G2BError):
        run(
            now=NOW,
            out_path=out,
            keywords_path=KEYWORDS,
            fetch_page=failing,
            post=lambda url, body: sent.append((url, body)),
            webhook_url=WEBHOOK,
            site_url=SITE,
        )
    assert not out.exists()
    assert len(sent) == 1
    assert "실패" in sent[0][1]["text"]
    assert expected in sent[0][1]["text"]


def test_웹훅이_없으면_알림_없이_저장만(tmp_path):
    out = tmp_path / "bids.json"
    run(
        now=NOW,
        out_path=out,
        keywords_path=KEYWORDS,
        fetch_page=fake_fetch_factory(),
        post=lambda url, body: pytest.fail("전송하면 안 됨"),
        webhook_url=None,
        site_url=SITE,
    )
    assert out.exists()
