import fs from "node:fs";
import path from "node:path";
import type { Bid, BidsFile } from "./types";

export const DEFAULT_BIDS_PATH = path.join(process.cwd(), "data", "bids.json");

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function assertBid(value: unknown, index: number): asserts value is Bid {
  const where = `bids[${index}]`;
  if (!isRecord(value)) throw new Error(`${where}: 객체가 아닙니다`);
  for (const key of ["id", "title", "notice_org", "demand_org", "posted_at", "url"]) {
    if (typeof value[key] !== "string") throw new Error(`${where}.${key}: 문자열이 아닙니다`);
  }
  if (value.kind !== "servc" && value.kind !== "thng") {
    throw new Error(`${where}.kind: servc 또는 thng이어야 합니다`);
  }
  if (value.close_at !== null && typeof value.close_at !== "string") {
    throw new Error(`${where}.close_at: 문자열 또는 null이어야 합니다`);
  }
  if (value.budget !== null && typeof value.budget !== "number") {
    throw new Error(`${where}.budget: 숫자 또는 null이어야 합니다`);
  }
}

// 빌드 시점에 수집기가 만든 JSON을 읽는다. 없거나 형식이 틀리면 0건으로 넘기지 않고 실패시킨다.
export function loadBids(filePath: string = DEFAULT_BIDS_PATH): BidsFile {
  const data: unknown = JSON.parse(fs.readFileSync(filePath, "utf-8"));
  if (!isRecord(data)) throw new Error("bids.json: 객체가 아닙니다");
  if (typeof data.generated_at !== "string") throw new Error("bids.json: generated_at이 없습니다");
  if (typeof data.new_since !== "string") throw new Error("bids.json: new_since가 없습니다");
  if (!Array.isArray(data.bids)) throw new Error("bids.json: bids가 배열이 아닙니다");
  data.bids.forEach(assertBid);
  return data as unknown as BidsFile;
}

// 정적 export는 동적 경로가 최소 1개 있어야 빌드된다. 모빌리티 공고가 0건인 날에도 빌드가
// 실패하지 않도록 자리표시 id를 하나 둔다(이 경로는 notFound로 404가 된다).
export const EMPTY_PLACEHOLDER_ID = "none";

export function staticBidIds(data: BidsFile): string[] {
  return data.bids.length > 0 ? data.bids.map((bid) => bid.id) : [EMPTY_PLACEHOLDER_ID];
}

export function findBid(data: BidsFile, id: string): Bid | undefined {
  return data.bids.find((bid) => bid.id === id);
}
