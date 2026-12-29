import json
import urllib.request

from collector.models import Bid

MAX_LISTED = 10


def build_summary_message(bids: list[Bid], site_url: str) -> dict:
    lines = [f"모빌리티 신규 입찰공고 {len(bids)}건"]
    for bid in bids[:MAX_LISTED]:
        lines.append(f"• {bid.title}\n  {site_url}/bids/{bid.id}")
    if len(bids) > MAX_LISTED:
        lines.append(f"외 {len(bids) - MAX_LISTED}건")
    return {"text": "\n".join(lines)}


def build_failure_message(error: Exception) -> dict:
    return {"text": f"모빌리티 레이더 수집 실패: {error}"}


def _send(url: str, payload: dict) -> None:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    with urllib.request.urlopen(request, timeout=30):
        pass


def post_slack(url: str, payload: dict, sender=_send) -> None:
    sender(url, payload)
