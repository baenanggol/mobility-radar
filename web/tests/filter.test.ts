import { countByKind, filterBids } from "@/lib/filter";
import type { Bid } from "@/lib/types";

const NEW_SINCE = "2026-12-22T07:00:00+09:00";

function bid(id: string, kind: Bid["kind"], title: string, postedAt: string): Bid {
  return {
    id,
    kind,
    title,
    notice_org: "기관",
    demand_org: "수요기관",
    posted_at: postedAt,
    close_at: null,
    budget: null,
    url: `https://example.com/${id}`,
  };
}

const bids = [
  bid("A-000", "servc", "자율주행 셔틀 운영 용역", "2026-12-22T08:00:00+09:00"),
  bid("B-000", "thng", "전기차 충전기 구매", "2026-12-22T06:00:00+09:00"),
  bid("C-000", "servc", "광역 ITS 고도화", "2026-12-22T09:00:00+09:00"),
];

const base = { query: "", kind: "all", newOnly: false } as const;

describe("filterBids", () => {
  it("조건이 없으면 전부 돌려준다", () => {
    expect(filterBids(bids, base, NEW_SINCE)).toHaveLength(3);
  });

  it("공고명 검색은 대소문자를 무시하고 앞뒤 공백을 지운다", () => {
    const result = filterBids(bids, { ...base, query: "  its " }, NEW_SINCE);
    expect(result.map((b) => b.id)).toEqual(["C-000"]);
  });

  it("종류로 거른다", () => {
    const result = filterBids(bids, { ...base, kind: "thng" }, NEW_SINCE);
    expect(result.map((b) => b.id)).toEqual(["B-000"]);
  });

  it("신규만 보기는 기준 시각 이후 공고만 남긴다", () => {
    const result = filterBids(bids, { ...base, newOnly: true }, NEW_SINCE);
    expect(result.map((b) => b.id)).toEqual(["A-000", "C-000"]);
  });

  it("조건을 함께 적용한다", () => {
    const result = filterBids(bids, { query: "고도화", kind: "servc", newOnly: true }, NEW_SINCE);
    expect(result.map((b) => b.id)).toEqual(["C-000"]);
  });
});

describe("countByKind", () => {
  it("종류 필터는 무시하고 검색·신규 조건만 적용해 센다", () => {
    expect(countByKind(bids, { ...base, kind: "thng" }, NEW_SINCE)).toEqual({
      all: 3,
      servc: 2,
      thng: 1,
    });
    expect(countByKind(bids, { ...base, newOnly: true }, NEW_SINCE)).toEqual({
      all: 2,
      servc: 2,
      thng: 0,
    });
  });
});
