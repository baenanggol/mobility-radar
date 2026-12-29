import json
from datetime import datetime, timedelta
from pathlib import Path

from collector.models import Bid
from collector.sources.g2b import KST


def write_bids(path: Path, bids: list[Bid], now: datetime) -> None:
    unique = {bid.id: bid for bid in bids}
    ordered = sorted(unique.values(), key=lambda bid: bid.posted_at, reverse=True)
    data = {
        "generated_at": now.isoformat(),
        # 웹의 "신규" 표시 기준. Slack 요약의 신규 기준(select_new)과 같은 값이다.
        "new_since": _previous_run(now).isoformat(),
        "bids": [bid.to_dict() for bid in ordered],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_bids(path: Path) -> tuple[list[Bid], datetime]:
    """write_bids가 저장한 JSON을 읽어 공고 목록과 신규 기준 시각을 돌려준다."""
    data = json.loads(path.read_text(encoding="utf-8"))
    bids = [Bid(**item) for item in data["bids"]]
    return bids, datetime.fromisoformat(data["new_since"])


def _previous_run(now: datetime) -> datetime:
    """직전 평일 07:00(KST). 월요일이면 금요일이다."""
    day = now.astimezone(KST) - timedelta(days=1)
    while day.weekday() >= 5:
        day -= timedelta(days=1)
    return day.replace(hour=7, minute=0, second=0, microsecond=0)


def select_since(bids: list[Bid], since: datetime) -> list[Bid]:
    return [bid for bid in bids if datetime.fromisoformat(bid.posted_at) >= since]


def select_new(bids: list[Bid], now: datetime) -> list[Bid]:
    return select_since(bids, _previous_run(now))
