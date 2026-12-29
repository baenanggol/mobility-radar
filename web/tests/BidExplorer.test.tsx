import path from "node:path";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach } from "vitest";
import { BidExplorer } from "@/components/BidExplorer";
import { loadBids } from "@/lib/bids";

const data = loadBids(path.join(__dirname, "fixtures", "bids.json"));
const total = data.bids.length;
const servcCount = data.bids.filter((b) => b.kind === "servc").length;
const newCount = data.bids.filter((b) => Date.parse(b.posted_at) >= Date.parse(data.new_since))
  .length;

function setup() {
  render(
    <BidExplorer
      bids={data.bids}
      newSince={data.new_since}
      generatedAt={data.generated_at}
      hero={<h1>소개</h1>}
    />,
  );
}

function listItems() {
  return within(screen.getByRole("list", { name: "공고 목록" })).queryAllByRole("listitem");
}

afterEach(cleanup);

describe("BidExplorer", () => {
  it("처음에는 전체 공고를 보인다", () => {
    setup();
    expect(listItems()).toHaveLength(total);
    expect(screen.getByText(`총 ${total}건`)).toBeTruthy();
  });

  it("신규 공고 캐러셀을 보인다", () => {
    setup();
    expect(screen.getByRole("region", { name: "신규 공고" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "이전 공고" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "다음 공고" })).toBeTruthy();
  });

  it("공고명 검색으로 목록을 줄인다", () => {
    setup();
    const title = data.bids[0].title;
    fireEvent.change(screen.getByRole("searchbox", { name: "공고명 검색" }), {
      target: { value: title },
    });
    const items = listItems();
    expect(items.length).toBeGreaterThanOrEqual(1);
    expect(items.length).toBeLessThan(total);
    expect(within(items[0]).getByText(title)).toBeTruthy();
  });

  it("종류 탭을 누르면 해당 종류만 보인다", () => {
    setup();
    fireEvent.click(screen.getByRole("tab", { name: /^용역/ }));
    expect(listItems()).toHaveLength(servcCount);
    expect(screen.getByRole("tab", { name: /^용역/ }).getAttribute("aria-selected")).toBe("true");
  });

  it("신규만 보기를 켜면 신규 공고만 보인다", () => {
    setup();
    fireEvent.click(screen.getByRole("checkbox", { name: "신규만 보기" }));
    expect(listItems()).toHaveLength(newCount);
  });

  it("조건에 맞는 공고가 없으면 안내 문구를 보인다", () => {
    setup();
    fireEvent.change(screen.getByRole("searchbox", { name: "공고명 검색" }), {
      target: { value: "zzzz-없는-검색어" },
    });
    expect(listItems()).toHaveLength(0);
    expect(screen.getByText("조건에 맞는 공고가 없습니다.")).toBeTruthy();
  });

  it("필터 초기화는 검색어와 필터를 되돌린다", () => {
    setup();
    fireEvent.click(screen.getByRole("tab", { name: /^용역/ }));
    fireEvent.click(screen.getByRole("checkbox", { name: "신규만 보기" }));
    fireEvent.change(screen.getByRole("searchbox", { name: "공고명 검색" }), {
      target: { value: "zzzz" },
    });
    fireEvent.click(screen.getByRole("button", { name: "필터 초기화" }));
    expect(listItems()).toHaveLength(total);
  });

  it("각 공고는 상세 페이지로 연결된다", () => {
    setup();
    const first = data.bids[0];
    const link = within(listItems()[0]).getByRole("link");
    // 끝의 슬래시는 next.config의 trailingSlash가 빌드 때 붙인다(빌드 산출물로 따로 확인).
    expect(link.getAttribute("href")).toMatch(new RegExp(`^/bids/${first.id}/?$`));
  });
});
