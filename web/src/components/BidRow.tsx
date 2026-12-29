import Link from "next/link";
import { formatBudget, formatMonthDay, isNew, kindLabel } from "@/lib/format";
import type { Bid } from "@/lib/types";

export function bidHref(id: string): string {
  return `/bids/${id}`;
}

export function BidRow({ bid, newSince }: { bid: Bid; newSince: string }) {
  return (
    <li>
      <Link href={bidHref(bid.id)} className="bid-row">
        <div className="bid-row-main">
          <div className="tags">
            <span className={`tag tag-${bid.kind}`}>{kindLabel(bid.kind)}</span>
            {isNew(bid.posted_at, newSince) && <span className="tag-new">신규</span>}
          </div>
          <span className="bid-title">{bid.title}</span>
          <span className="bid-org">{bid.notice_org}</span>
        </div>
        <div className="bid-row-side">
          <span className="bid-budget">{formatBudget(bid.budget)}</span>
          <span>공고 {formatMonthDay(bid.posted_at)}</span>
          <span>마감 {formatMonthDay(bid.close_at)}</span>
        </div>
      </Link>
    </li>
  );
}
