import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { findBid, loadBids, staticBidIds } from "@/lib/bids";
import { dDayLabel, daysUntilClose, formatBudget, formatDateTime, isNew, kindLabel } from "@/lib/format";

export const dynamicParams = false;

export function generateStaticParams() {
  return staticBidIds(loadBids()).map((id) => ({ id }));
}

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }): Promise<Metadata> {
  const { id } = await params;
  const bid = findBid(loadBids(), id);
  return { title: bid ? `${bid.title} | 모빌리티 레이더` : "모빌리티 레이더" };
}

export default async function BidPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const data = loadBids();
  const bid = findBid(data, id);
  if (!bid) notFound();

  const dDay = dDayLabel(daysUntilClose(bid.close_at, data.generated_at));

  return (
    <article className="detail">
      <Link href="/" className="back-link">
        ← 목록으로
      </Link>
      <div className="detail-card">
        <div className="tags">
          <span className={`tag tag-${bid.kind}`}>{kindLabel(bid.kind)}</span>
          {isNew(bid.posted_at, data.new_since) && <span className="tag-new">신규</span>}
        </div>
        <h1>{bid.title}</h1>
        <dl className="detail-grid">
          <div>
            <dt>공고기관</dt>
            <dd>{bid.notice_org}</dd>
          </div>
          <div>
            <dt>수요기관</dt>
            <dd>{bid.demand_org}</dd>
          </div>
          <div>
            <dt>공고일시</dt>
            <dd>{formatDateTime(bid.posted_at)}</dd>
          </div>
          <div>
            <dt>입찰 마감</dt>
            <dd>
              {formatDateTime(bid.close_at)} <span className="muted small">({dDay})</span>
            </dd>
          </div>
          <div>
            <dt>배정예산</dt>
            <dd className="strong">{formatBudget(bid.budget)}</dd>
          </div>
          <div>
            <dt>공고번호</dt>
            <dd>{bid.id}</dd>
          </div>
        </dl>
        <div className="detail-actions">
          <a className="primary-button" href={bid.url} target="_blank" rel="noopener noreferrer">
            나라장터 원문 보기
          </a>
          <span className="muted small">제안요청서 등 첨부파일은 원문에서 확인합니다.</span>
        </div>
      </div>
    </article>
  );
}
