import { isNew } from "./format";
import type { Bid } from "./types";

export type KindFilter = "all" | Bid["kind"];

export interface Filters {
  query: string;
  kind: KindFilter;
  newOnly: boolean;
}

export const DEFAULT_FILTERS: Filters = { query: "", kind: "all", newOnly: false };

function matchesBase(bid: Bid, filters: Filters, newSince: string): boolean {
  const query = filters.query.trim().toLowerCase();
  if (query && !bid.title.toLowerCase().includes(query)) return false;
  if (filters.newOnly && !isNew(bid.posted_at, newSince)) return false;
  return true;
}

export function filterBids(bids: Bid[], filters: Filters, newSince: string): Bid[] {
  return bids.filter(
    (bid) =>
      matchesBase(bid, filters, newSince) && (filters.kind === "all" || bid.kind === filters.kind),
  );
}

// 종류 탭에 붙는 건수. 종류 필터는 무시하고 검색·신규 조건만 적용한다.
export function countByKind(
  bids: Bid[],
  filters: Filters,
  newSince: string,
): Record<KindFilter, number> {
  const base = bids.filter((bid) => matchesBase(bid, filters, newSince));
  return {
    all: base.length,
    servc: base.filter((bid) => bid.kind === "servc").length,
    thng: base.filter((bid) => bid.kind === "thng").length,
  };
}
