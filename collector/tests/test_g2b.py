import http.client
import io
import json
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

import pytest

from collector.sources import g2b
from collector.sources.g2b import (
    KST,
    G2BError,
    build_window,
    fetch_all,
    fetch_page,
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


class FakeResponse:
    """urlopen이 돌려주는 응답을 흉내 낸다. 실제 네트워크는 쓰지 않는다."""

    def __init__(self, raw: bytes):
        self._raw = raw

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def raw_fixture(name):
    return (FIXTURES / name).read_bytes()


def test_fetch_page_정상_응답을_JSON으로_돌려준다(monkeypatch):
    monkeypatch.setenv("G2B_SERVICE_KEY", "key")
    raw = raw_fixture("g2b_servc_ok.json")
    monkeypatch.setattr(urllib.request, "urlopen", lambda request, timeout: FakeResponse(raw))
    body = fetch_page("getBidPblancListInfoServc02", {"pageNo": 1})
    bids, _ = parse_response(body, "servc")
    assert len(bids) == 50


def test_fetch_page_HTTP_403도_본문을_읽어_오류로_판단한다(monkeypatch):
    monkeypatch.setenv("G2B_SERVICE_KEY", "key")
    raw = raw_fixture("g2b_error_invalid_key.json")

    def forbidden(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", {}, io.BytesIO(raw))

    monkeypatch.setattr(urllib.request, "urlopen", forbidden)
    body = fetch_page("getBidPblancListInfoServc02", {"pageNo": 1})
    with pytest.raises(G2BError, match="SERVICE_KEY_IS_NOT_REGISTERED_ERROR"):
        parse_response(body, "servc")


def test_fetch_page_JSON이_아닌_응답은_예외(monkeypatch):
    monkeypatch.setenv("G2B_SERVICE_KEY", "key")
    monkeypatch.setattr(
        urllib.request, "urlopen", lambda request, timeout: FakeResponse(b"<html>error</html>")
    )
    with pytest.raises(G2BError, match="JSON이 아닌 응답"):
        fetch_page("getBidPblancListInfoServc02", {"pageNo": 1})


def test_fetch_page_서비스_키가_없으면_예외(monkeypatch):
    monkeypatch.delenv("G2B_SERVICE_KEY", raising=False)
    monkeypatch.setattr(
        urllib.request, "urlopen", lambda request, timeout: pytest.fail("호출하면 안 됨")
    )
    with pytest.raises(G2BError, match="G2B_SERVICE_KEY"):
        fetch_page("getBidPblancListInfoServc02", {"pageNo": 1})


def test_fetch_page_인코딩된_키도_이중_인코딩하지_않는다(monkeypatch):
    monkeypatch.setenv("G2B_SERVICE_KEY", "abc%2Bdef")
    urls = []

    def capture(request, timeout):
        urls.append(request.full_url)
        return FakeResponse(raw_fixture("g2b_empty.json"))

    monkeypatch.setattr(urllib.request, "urlopen", capture)
    fetch_page("getBidPblancListInfoServc02", {"pageNo": 1})
    assert "serviceKey=abc%2Bdef" in urls[0]
    assert "%252B" not in urls[0]


@pytest.fixture
def sleeps(monkeypatch):
    """재시도 대기를 실제로 하지 않고 기록만 한다."""
    recorded = []
    monkeypatch.setattr(g2b.time, "sleep", recorded.append)
    return recorded


def flaky_urlopen(failures, raw, calls):
    """앞의 failures번은 연결을 끊고, 그 뒤에는 raw를 돌려준다."""

    def fake(request, timeout):
        calls.append(request)
        if len(calls) <= failures:
            raise http.client.RemoteDisconnected("Remote end closed connection without response")
        return FakeResponse(raw)

    return fake


def test_fetch_page_User_Agent_헤더를_보낸다(monkeypatch):
    monkeypatch.setenv("G2B_SERVICE_KEY", "key")
    calls = []
    monkeypatch.setattr(
        urllib.request, "urlopen", flaky_urlopen(0, raw_fixture("g2b_empty.json"), calls)
    )
    fetch_page("getBidPblancListInfoServc02", {"pageNo": 1})
    assert "Python-urllib" not in calls[0].get_header("User-agent")
    assert calls[0].get_header("User-agent")


def test_fetch_page_연결이_끊기면_재시도해서_성공한다(monkeypatch, sleeps):
    monkeypatch.setenv("G2B_SERVICE_KEY", "key")
    calls = []
    monkeypatch.setattr(
        urllib.request, "urlopen", flaky_urlopen(2, raw_fixture("g2b_servc_ok.json"), calls)
    )
    body = fetch_page("getBidPblancListInfoServc02", {"pageNo": 1})
    assert len(parse_response(body, "servc")[0]) == 50
    assert len(calls) == 3
    assert len(sleeps) == 2  # 실패한 두 번 뒤에만 대기한다.


def test_fetch_page_재시도를_모두_실패하면_어디서_실패했는지_담아_예외(monkeypatch, sleeps):
    monkeypatch.setenv("G2B_SERVICE_KEY", "key")
    calls = []
    monkeypatch.setattr(urllib.request, "urlopen", flaky_urlopen(99, b"", calls))
    with pytest.raises(G2BError) as info:
        fetch_page("getBidPblancListInfoThng02", {"pageNo": 4})
    message = str(info.value)
    assert "getBidPblancListInfoThng02" in message
    assert "pageNo=4" in message
    assert "3회" in message
    assert "RemoteDisconnected" in message
    assert len(calls) == 3
    assert len(sleeps) == 2  # 마지막 실패 뒤에는 대기하지 않는다.


def test_fetch_page_서버_오류_5xx도_재시도한다(monkeypatch, sleeps):
    monkeypatch.setenv("G2B_SERVICE_KEY", "key")
    calls = []

    def fake(request, timeout):
        calls.append(request)
        if len(calls) == 1:
            raise urllib.error.HTTPError(request.full_url, 503, "Unavailable", {}, io.BytesIO(b""))
        return FakeResponse(raw_fixture("g2b_empty.json"))

    monkeypatch.setattr(urllib.request, "urlopen", fake)
    body = fetch_page("getBidPblancListInfoServc02", {"pageNo": 1})
    assert parse_response(body, "servc")[1] == 0
    assert len(calls) == 2


def test_fetch_page_인증_오류_403은_재시도하지_않는다(monkeypatch, sleeps):
    monkeypatch.setenv("G2B_SERVICE_KEY", "key")
    raw = raw_fixture("g2b_error_invalid_key.json")
    calls = []

    def forbidden(request, timeout):
        calls.append(request)
        raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", {}, io.BytesIO(raw))

    monkeypatch.setattr(urllib.request, "urlopen", forbidden)
    fetch_page("getBidPblancListInfoServc02", {"pageNo": 1})
    assert len(calls) == 1
    assert sleeps == []


def test_API_오류는_0건으로_처리하지_않고_실패():
    def fake_fetch_page(operation, params):
        return load("g2b_error_invalid_key.json")

    now = datetime(2026, 12, 28, 7, 0, tzinfo=KST)
    with pytest.raises(G2BError):
        fetch_all("servc", now, fake_fetch_page)
