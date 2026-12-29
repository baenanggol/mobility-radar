import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

from collector.matcher import load_keywords, matches
from collector.notify import build_failure_message, build_summary_message, post_slack
from collector.sources import g2b
from collector.sources.g2b import KST, fetch_all
from collector.store import read_bids, select_since, write_bids

DEFAULT_KEYWORDS = Path(__file__).resolve().parents[2] / "keywords.toml"
DEFAULT_OUT = Path("data/bids.json")


def run(
    now: datetime,
    out_path: Path,
    keywords_path: Path,
    fetch_page,
    post,
    webhook_url: str | None,
    site_url: str,
) -> None:
    try:
        keywords = load_keywords(keywords_path)
        bids = [bid for kind in ("servc", "thng") for bid in fetch_all(kind, now, fetch_page)]
        matched = [bid for bid in bids if matches(bid.title, keywords)]
    except Exception as error:
        # API 오류를 0건으로 처리하지 않는다. 저장하지 않고 실패를 알린 뒤 다시 던진다.
        if webhook_url:
            post(webhook_url, build_failure_message(error))
        raise

    # 요약은 여기서 보내지 않는다. 웹 배포가 끝난 뒤 notify_summary로 보내야 링크가 열린다.
    write_bids(out_path, matched, now)


def notify_summary(bids_path: Path, post, webhook_url: str | None, site_url: str) -> bool:
    """저장된 JSON에서 신규 공고를 골라 Slack 요약 1건을 보낸다. 보냈으면 True.

    전송 실패는 경고만 남기고 예외를 던지지 않는다. 이미 끝난 수집·배포를 실패로 만들지 않기 위해서다.
    """
    if not webhook_url:
        return False
    if not site_url:
        # 링크가 상대 경로로 나가면 쓸 수 없으므로 설정 오류로 실패시킨다.
        raise ValueError("SITE_URL이 비어 있습니다")
    bids, new_since = read_bids(bids_path)
    new_bids = select_since(bids, new_since)
    try:
        post(webhook_url, build_summary_message(new_bids, site_url))
    except OSError as error:  # urllib의 URLError·HTTPError·타임아웃은 모두 OSError의 하위 클래스다.
        print(f"::warning::Slack 요약 전송 실패: {error}", file=sys.stderr)
        return False
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="나라장터 모빌리티 입찰공고 수집")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--keywords", type=Path, default=DEFAULT_KEYWORDS)
    parser.add_argument(
        "--notify",
        action="store_true",
        help="수집하지 않고 저장된 --out 파일로 Slack 요약만 보낸다(웹 배포 후 실행)",
    )
    args = parser.parse_args()
    if args.notify:
        notify_summary(
            bids_path=args.out,
            post=post_slack,
            webhook_url=os.environ.get("SLACK_WEBHOOK_URL"),
            site_url=os.environ.get("SITE_URL", "").rstrip("/"),
        )
        return
    run(
        now=datetime.now(KST),
        out_path=args.out,
        keywords_path=args.keywords,
        fetch_page=g2b.fetch_page,
        post=post_slack,
        webhook_url=os.environ.get("SLACK_WEBHOOK_URL"),
        site_url=os.environ.get("SITE_URL", "").rstrip("/"),
    )


if __name__ == "__main__":
    main()
