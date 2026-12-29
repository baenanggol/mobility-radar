import json
from datetime import datetime
from pathlib import Path

import pytest

from collector.sources.g2b import (
    KST,
    G2BError,
    build_window,
    fetch_all,
    parse_response,
)

FIXTURES = Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_조회_구간은_6일_전_00시부터():
    now = datetime(2026, 12, 28, 7, 5, tzinfo=KST)
    begin, end = build_window(now)
    assert begin == "202612220000"
    assert end == "202612280705"


def test_조회_구간은_8일에_걸치지_않는다():
    now = datetime(2026, 12, 28, 23, 59, tzinfo=KST)
    begin, end = build_window(now)
    assert (begin[:8], end[:8]) == ("20261222", "20261228")


def test_용역_응답을_공통_형식으로_변환():
    bids, total = parse_response(load("g2b_servc_ok.json"), "servc")
    assert total == 3425
    assert len(bids) == 50
    first = bids[0]
    assert first.id == "R26BK01916282-000"
    assert first.kind == "servc"
    assert first.title == "2027~2028년 수산물안전관리시스템 통합 유지관리"
    assert first.posted_at == "2026-12-22T06:56:01+09:00"
    assert first.url.startswith("https://www.g2b.go.kr/")
    assert first.notice_org == "조달청 부산지방조달청"
    assert first.demand_org == "해양수산부 국립수산물품질관리원"
    assert first.budget == 1583721160


def test_물품_응답을_공통_형식으로_변환():
    bids, total = parse_response(load("g2b_thng_ok.json"), "thng")
    assert total == 1436
    assert len(bids) == 50
    assert all(bid.kind == "thng" for bid in bids)


def test_변환된_공고에_담당자_정보가_없다():
    bids, _ = parse_response(load("g2b_servc_ok.json"), "servc")
    dumped = json.dumps([bid.to_dict() for bid in bids], ensure_ascii=False)
    assert "070-" not in dumped
    assert "@" not in dumped


def test_0건_응답():
    bids, total = parse_response(load("g2b_empty.json"), "servc")
    assert bids == []
    assert total == 0


def test_인증_오류는_예외():
    with pytest.raises(G2BError, match="SERVICE_KEY_IS_NOT_REGISTERED_ERROR"):
        parse_response(load("g2b_error_invalid_key.json"), "servc")


def test_조회_범위_초과는_HTTP_200이어도_예외():
    with pytest.raises(G2BError, match="07"):
        parse_response(load("g2b_error_range_8days.json"), "servc")


def test_페이지네이션으로_전체를_가져온다():
    page = load("g2b_servc_ok.json")
    total = 120
    page["response"]["body"]["totalCount"] = total
    calls = []

    def fake_fetch_page(operation, params):
        calls.append(params["pageNo"])
        body = json.loads(json.dumps(page))
        remaining = total - (params["pageNo"] - 1) * params["numOfRows"]
        body["response"]["body"]["items"] = body["response"]["body"]["items"][: max(0, remaining)]
        return body

    now = datetime(2026, 12, 28, 7, 0, tzinfo=KST)
    bids = fetch_all("servc", now, fake_fetch_page, num_of_rows=50)
    assert calls == [1, 2, 3]
    assert len(bids) == 50 + 50 + 20


def test_API_오류는_0건으로_처리하지_않고_실패():
    def fake_fetch_page(operation, params):
        return load("g2b_error_invalid_key.json")

    now = datetime(2026, 12, 28, 7, 0, tzinfo=KST)
    with pytest.raises(G2BError):
        fetch_all("servc", now, fake_fetch_page)
