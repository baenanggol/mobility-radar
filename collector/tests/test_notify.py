from collector.models import Bid
from collector.notify import build_failure_message, build_summary_message, post_slack


def make_bid(i):
    return Bid(
        id=f"R{i}-000",
        kind="servc",
        title=f"자율주행 공고 {i}",
        notice_org="기관",
        demand_org="수요기관",
        posted_at="2026-12-28T06:00:00+09:00",
        close_at=None,
        budget=None,
        url=f"https://example.com/{i}",
    )


def test_요약은_건수와_공고명과_상세_링크를_담는다():
    payload = build_summary_message([make_bid(1), make_bid(2)], "https://site.example")
    text = payload["text"]
    assert "2건" in text
    assert "자율주행 공고 1" in text
    assert "https://site.example/bids/R1-000" in text


def test_요약은_최대_10건만_나열하고_나머지는_건수로_표시():
    payload = build_summary_message([make_bid(i) for i in range(15)], "https://site.example")
    text = payload["text"]
    assert "15건" in text
    assert "자율주행 공고 9" in text
    assert "자율주행 공고 10" not in text
    assert "외 5건" in text


def test_신규가_없어도_요약_1건을_보낸다():
    payload = build_summary_message([], "https://site.example")
    assert "0건" in payload["text"]


def test_실패_알림():
    payload = build_failure_message(RuntimeError("API 오류"))
    assert "실패" in payload["text"]
    assert "API 오류" in payload["text"]


def test_slack_전송은_주입된_함수로_payload를_보낸다():
    sent = []
    post_slack("https://hooks.example/x", {"text": "hi"}, sender=lambda url, body: sent.append((url, body)))
    assert sent == [("https://hooks.example/x", {"text": "hi"})]
