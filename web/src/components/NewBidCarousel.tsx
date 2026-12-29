"use client";

import Link from "next/link";
import { useRef } from "react";
import { dDayLabel, daysUntilClose, formatBudget, formatMonthDay, kindLabel } from "@/lib/format";
import type { Bid } from "@/lib/types";
import { bidHref } from "./BidRow";

export function NewBidCarousel({ bids, generatedAt }: { bids: Bid[]; generatedAt: string }) {
  const scroller = useRef<HTMLUListElement>(null);

  function scrollBy(direction: 1 | -1) {
    const element = scroller.current;
    if (!element) return;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    element.scrollBy({
      left: direction * element.clientWidth * 0.8,
      behavior: reduce ? "auto" : "smooth",
    });
  }

  return (
    <section className="carousel" aria-label="신규 공고">
      <div className="section-head">
        <h2>신규 공고</h2>
        <div className="arrows">
          <button type="button" className="icon-button" aria-label="이전 공고" onClick={() => scrollBy(-1)}>
            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M15 6l-6 6 6 6" />
            </svg>
          </button>
          <button type="button" className="icon-button" aria-label="다음 공고" onClick={() => scrollBy(1)}>
            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M9 6l6 6-6 6" />
            </svg>
          </button>
        </div>
      </div>
      {bids.length === 0 ? (
        <p className="muted">직전 평일 07:00 이후 새로 올라온 공고가 없습니다.</p>
      ) : (
        <ul className="carousel-track" ref={scroller} aria-label="신규 공고 카드">
          {bids.map((bid, index) => (
            <li key={bid.id}>
              <Link href={bidHref(bid.id)} className="card">
                <div className={`card-thumb tint-${index % 3}`}>
                  <span className="card-dday">{dDayLabel(daysUntilClose(bid.close_at, generatedAt))}</span>
                  <span className="card-budget">{formatBudget(bid.budget)}</span>
                </div>
                <div className="card-body">
                  <div className="tags">
                    <span className={`tag tag-${bid.kind}`}>{kindLabel(bid.kind)}</span>
                    <span className="muted small">마감 {formatMonthDay(bid.close_at)}</span>
                  </div>
                  <span className="card-title">{bid.title}</span>
                  <span className="bid-org">{bid.notice_org}</span>
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
