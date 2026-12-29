import json
from datetime import datetime

from collector.models import Bid
from collector.sources.g2b import KST
from collector.store import read_bids, select_new, write_bids


def make_bid(bid_id, posted_at, kind="servc"):
    return Bid(
        id=bid_id,
        kind=kind,
        title=f"공고 {bid_id}",
        notice_org="기관",
        demand_org="수요기관",
        posted_at=posted_at,
        close_at=None,
        budget=None,
        url=f"https://example.com/{bid_id}",
    )


def test_최신순으로_정렬하고_중복을_제거한다(tmp_path):
    bids = [
        make_bid("A-000", "2026-12-22T09:00:00+09:00"),
        make_bid("B-000", "2026-12-24T09:00:00+09:00"),
        make_bid("A-000", "2026-12-22T09:00:00+09:00"),
    ]
    path = tmp_path / "bids.json"
    now = datetime(2026, 12, 28, 7, 0, tzinfo=KST)
    write_bids(path, bids, now)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert [b["id"] for b in data["bids"]] == ["B-000", "A-000"]
    assert data["generated_at"] == "2026-12-28T07:00:00+09:00"


def test_JSON은_한글을_그대로_저장한다(tmp_path):
    path = tmp_path / "bids.json"
    now = datetime(2026, 12, 28, 7, 0, tzinfo=KST)
    write_bids(path, [make_bid("A-000", "2026-12-22T09:00:00+09:00")], now)
    assert "공고 A-000" in path.read_text(encoding="utf-8")


def test_JSON에_신규_기준_시각을_기록한다(tmp_path):
    path = tmp_path / "bids.json"
    # 2026-12-25(금) 07:00 실행: 직전 평일은 12-24(목)
    write_bids(path, [], datetime(2026, 12, 25, 7, 0, tzinfo=KST))
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["new_since"] == "2026-12-24T07:00:00+09:00"


def test_월요일_실행의_신규_기준은_금요일_07시(tmp_path):
    path = tmp_path / "bids.json"
    write_bids(path, [], datetime(2026, 12, 28, 7, 0, tzinfo=KST))
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["new_since"] == "2026-12-25T07:00:00+09:00"


def test_저장한_JSON을_다시_읽는다(tmp_path):
    path = tmp_path / "bids.json"
    bids = [make_bid("B-000", "2026-12-24T09:00:00+09:00", kind="thng")]
    write_bids(path, bids, datetime(2026, 12, 28, 7, 0, tzinfo=KST))
    loaded, new_since = read_bids(path)
    assert loaded == bids
    assert new_since == datetime(2026, 12, 25, 7, 0, tzinfo=KST)


def test_신규_기준은_직전_평일_07시_이후():
    bids = [
        make_bid("OLD", "2026-12-24T06:59:59+09:00"),
        make_bid("NEW1", "2026-12-24T07:00:00+09:00"),
        make_bid("NEW2", "2026-12-25T10:00:00+09:00"),
    ]
    # 2026-12-25(금) 07:00 실행: 직전 평일은 12-24(목)
    now = datetime(2026, 12, 25, 7, 0, tzinfo=KST)
    assert [b.id for b in select_new(bids, now)] == ["NEW1", "NEW2"]


def test_월요일은_금요일_07시부터():
    bids = [
        make_bid("OLD", "2026-12-25T06:59:00+09:00"),
        make_bid("NEW", "2026-12-26T12:00:00+09:00"),
    ]
    # 2026-12-28(월) 07:00 실행: 직전 평일은 12-25(금)
    now = datetime(2026, 12, 28, 7, 0, tzinfo=KST)
    assert [b.id for b in select_new(bids, now)] == ["NEW"]
