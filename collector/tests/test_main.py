import json
from datetime import datetime
from pathlib import Path

import pytest

from collector.main import run
from collector.sources.g2b import KST, G2BError, parse_response

FIXTURES = Path(__file__).parent / "fixtures"
KEYWORDS = Path(__file__).parent.parent / "keywords.toml"


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def fake_fetch_factory():
    def fake(operation, params):
        name = "g2b_servc_ok.json" if "Servc" in operation else "g2b_thng_ok.json"
        body = load(name)
        # 한 페이지만 있는 것으로 취급
        body["response"]["body"]["totalCount"] = len(body["response"]["body"]["items"])
        return body

    return fake


def test_수집_매칭_저장_알림(tmp_path):
    out = tmp_path / "bids.json"
    sent = []
    now = datetime(2026, 12, 28, 7, 0, tzinfo=KST)
    run(
        now=now,
        out_path=out,
        keywords_path=KEYWORDS,
        fetch_page=fake_fetch_factory(),
        post=lambda url, body: sent.append((url, body)),
        webhook_url="https://hooks.example/x",
        site_url="https://site.example",
    )
    data = json.loads(out.read_text(encoding="utf-8"))
    all_bids = parse_response(load("g2b_servc_ok.json"), "servc")[0]
    assert len(data["bids"]) <= 100
    assert all_bids  # fixtures가 비어 있지 않은지 확인
    assert len(sent) == 1
    assert sent[0][0] == "https://hooks.example/x"


def test_API_오류면_실패_알림을_보내고_예외를_다시_던진다(tmp_path):
    out = tmp_path / "bids.json"
    sent = []

    def failing(operation, params):
        return load("g2b_error_invalid_key.json")

    now = datetime(2026, 12, 28, 7, 0, tzinfo=KST)
    with pytest.raises(G2BError):
        run(
            now=now,
            out_path=out,
            keywords_path=KEYWORDS,
            fetch_page=failing,
            post=lambda url, body: sent.append((url, body)),
            webhook_url="https://hooks.example/x",
            site_url="https://site.example",
        )
    assert not out.exists()
    assert len(sent) == 1
    assert "실패" in sent[0][1]["text"]


def test_웹훅이_없으면_알림_없이_저장만(tmp_path):
    out = tmp_path / "bids.json"
    now = datetime(2026, 12, 28, 7, 0, tzinfo=KST)
    run(
        now=now,
        out_path=out,
        keywords_path=KEYWORDS,
        fetch_page=fake_fetch_factory(),
        post=lambda url, body: pytest.fail("전송하면 안 됨"),
        webhook_url=None,
        site_url="https://site.example",
    )
    assert out.exists()
