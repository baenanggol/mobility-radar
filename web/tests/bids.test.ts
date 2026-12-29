import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { EMPTY_PLACEHOLDER_ID, findBid, loadBids, staticBidIds } from "@/lib/bids";

const FIXTURE = path.join(__dirname, "fixtures", "bids.json");

function tempFile(content: string): string {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "bids-"));
  const file = path.join(dir, "bids.json");
  fs.writeFileSync(file, content, "utf-8");
  return file;
}

describe("loadBids", () => {
  it("실제 응답 기반 fixture를 읽는다", () => {
    const data = loadBids(FIXTURE);
    expect(data.bids).toHaveLength(12);
    expect(data.new_since).toBe("2026-12-22T07:00:00+09:00");
    expect(data.bids[0].id).toMatch(/^R\d+[A-Z]+\d+-\d{3}$/);
  });

  it("파일이 없으면 0건으로 넘기지 않고 예외를 던진다", () => {
    expect(() => loadBids(path.join(os.tmpdir(), "없는-파일.json"))).toThrow();
  });

  it("JSON이 아니면 예외를 던진다", () => {
    expect(() => loadBids(tempFile("not json"))).toThrow();
  });

  it("필수 필드가 없으면 예외를 던진다", () => {
    const noSince = { generated_at: "x", bids: [] };
    expect(() => loadBids(tempFile(JSON.stringify(noSince)))).toThrow(/new_since/);
    const broken = { generated_at: "x", new_since: "y", bids: [{ id: "A-000" }] };
    expect(() => loadBids(tempFile(JSON.stringify(broken)))).toThrow(/bids\[0\]/);
  });

  it("공고가 0건이어도 형식이 맞으면 통과한다", () => {
    const empty = { generated_at: "x", new_since: "y", bids: [] };
    expect(loadBids(tempFile(JSON.stringify(empty))).bids).toEqual([]);
  });
});

describe("staticBidIds", () => {
  it("공고 id 목록을 돌려준다", () => {
    const data = loadBids(FIXTURE);
    expect(staticBidIds(data)).toEqual(data.bids.map((bid) => bid.id));
  });

  it("0건이어도 빈 배열이 아니다 (정적 export는 경로가 최소 1개 필요하다)", () => {
    const empty = { generated_at: "x", new_since: "y", bids: [] };
    expect(staticBidIds(empty)).toEqual([EMPTY_PLACEHOLDER_ID]);
  });

  it("자리표시 id로는 공고를 찾을 수 없다", () => {
    const empty = { generated_at: "x", new_since: "y", bids: [] };
    expect(findBid(empty, EMPTY_PLACEHOLDER_ID)).toBeUndefined();
  });
});

describe("findBid", () => {
  it("id로 공고를 찾고 없으면 undefined", () => {
    const data = loadBids(FIXTURE);
    const first = data.bids[0];
    expect(findBid(data, first.id)).toEqual(first);
    expect(findBid(data, "없음-000")).toBeUndefined();
  });
});
