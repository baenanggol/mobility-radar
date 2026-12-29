"use client";

import { type ReactNode, useMemo, useState } from "react";
import { DEFAULT_FILTERS, type Filters, type KindFilter, countByKind, filterBids } from "@/lib/filter";
import { isNew } from "@/lib/format";
import type { Bid } from "@/lib/types";
import { BidRow } from "./BidRow";
import { NewBidCarousel } from "./NewBidCarousel";

const TABS: { id: KindFilter; label: string }[] = [
  { id: "all", label: "전체" },
  { id: "servc", label: "용역" },
  { id: "thng", label: "물품" },
];

const MAX_CAROUSEL = 12;

interface Props {
  bids: Bid[];
  newSince: string;
  generatedAt: string;
  hero: ReactNode;
}

export function BidExplorer({ bids, newSince, generatedAt, hero }: Props) {
  const [filters, setFilters] = useState<Filters>(DEFAULT_FILTERS);

  const shown = useMemo(() => filterBids(bids, filters, newSince), [bids, filters, newSince]);
  const counts = useMemo(() => countByKind(bids, filters, newSince), [bids, filters, newSince]);
  const newBids = useMemo(
    () => bids.filter((bid) => isNew(bid.posted_at, newSince)).slice(0, MAX_CAROUSEL),
    [bids, newSince],
  );

  return (
    <>
      <div className="tabbar" role="tablist" aria-label="공고 종류">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            type="button"
            role="tab"
            id={`tab-${tab.id}`}
            aria-selected={filters.kind === tab.id}
            aria-controls="results"
            className="tab"
            onClick={() => setFilters({ ...filters, kind: tab.id })}
          >
            {tab.label} <span className="tab-count">{counts[tab.id]}</span>
          </button>
        ))}
      </div>

      {hero}

      <NewBidCarousel bids={newBids} generatedAt={generatedAt} />

      <section id="results" className="results" aria-label="공고 검색 결과">
        <div className="results-head">
          <p className="total">총 {shown.length}건</p>
          <div className="search">
            <label htmlFor="query" className="sr-only">
              공고명 검색
            </label>
            <input
              id="query"
              type="search"
              placeholder="공고명 검색"
              value={filters.query}
              onChange={(event) => setFilters({ ...filters, query: event.target.value })}
            />
          </div>
        </div>
        <div className="results-body">
          <aside className="filter-panel" aria-label="필터">
            <div className="filter-head">
              <h2>필터</h2>
              <button type="button" className="text-button" onClick={() => setFilters(DEFAULT_FILTERS)}>
                필터 초기화
              </button>
            </div>
            <label className="check">
              <input
                type="checkbox"
                checked={filters.newOnly}
                onChange={(event) => setFilters({ ...filters, newOnly: event.target.checked })}
              />
              신규만 보기
            </label>
          </aside>
          <div>
            <ul className="bid-list" aria-label="공고 목록">
              {shown.map((bid) => (
                <BidRow key={bid.id} bid={bid} newSince={newSince} />
              ))}
            </ul>
            {shown.length === 0 && <p className="empty">조건에 맞는 공고가 없습니다.</p>}
          </div>
        </div>
      </section>
    </>
  );
}
