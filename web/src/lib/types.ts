// 수집기(collector/models.py의 Bid.to_dict())와 같은 키를 쓴다. 담당자 정보는 없다.
export type BidKind = "servc" | "thng";

export interface Bid {
  id: string;
  kind: BidKind;
  title: string;
  notice_org: string;
  demand_org: string;
  posted_at: string; // ISO 8601, +09:00
  close_at: string | null;
  budget: number | null;
  url: string;
}

export interface BidsFile {
  generated_at: string;
  new_since: string; // 신규 표시 기준(직전 평일 07:00). 수집기가 계산한다.
  bids: Bid[];
}
