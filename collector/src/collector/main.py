import argparse
import os
from datetime import datetime
from pathlib import Path

from collector.matcher import load_keywords, matches
from collector.notify import build_failure_message, build_summary_message, post_slack
from collector.sources import g2b
from collector.sources.g2b import KST, fetch_all
from collector.store import select_new, write_bids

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

    write_bids(out_path, matched, now)
    if webhook_url:
        post(webhook_url, build_summary_message(select_new(matched, now), site_url))


def main() -> None:
    parser = argparse.ArgumentParser(description="나라장터 모빌리티 입찰공고 수집")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--keywords", type=Path, default=DEFAULT_KEYWORDS)
    args = parser.parse_args()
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
