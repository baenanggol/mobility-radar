import type { BidKind } from "./types";

export function kindLabel(kind: BidKind): string {
  return kind === "servc" ? "용역" : "물품";
}

export function formatBudget(budget: number | null): string {
  // 나라장터는 예산이 정해지지 않은 공고를 0원으로 내려주기도 한다.
  if (budget === null || budget === 0) return "예산 미정";
  return `${String(budget).replace(/\B(?=(\d{3})+(?!\d))/g, ",")}원`;
}

// 데이터는 항상 KST(+09:00) 문자열이므로 빌드 머신의 시간대와 무관하게 문자열 그대로 자른다.
export function formatDateTime(iso: string | null): string {
  if (!iso) return "-";
  return iso.slice(0, 16).replace("T", " ");
}

export function formatMonthDay(iso: string | null): string {
  if (!iso) return "-";
  return iso.slice(5, 16).replace("T", " ");
}

export function isNew(postedAt: string, newSince: string): boolean {
  return Date.parse(postedAt) >= Date.parse(newSince);
}

function dayNumber(iso: string): number {
  const [year, month, day] = iso.slice(0, 10).split("-").map(Number);
  return Date.UTC(year, month - 1, day) / 86_400_000;
}

// 기준 시각(수집 시각)의 날짜에서 마감 날짜까지 남은 일수. 마감이 없으면 null.
export function daysUntilClose(closeAt: string | null, nowIso: string): number | null {
  if (!closeAt) return null;
  return dayNumber(closeAt) - dayNumber(nowIso);
}

export function dDayLabel(days: number | null): string {
  if (days === null) return "마감일 미정";
  if (days < 0) return "마감";
  return days === 0 ? "D-day" : `D-${days}`;
}
