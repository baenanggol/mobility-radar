import {
  daysUntilClose,
  formatBudget,
  formatDateTime,
  formatMonthDay,
  isNew,
  kindLabel,
} from "@/lib/format";

describe("formatBudget", () => {
  it("천 단위 쉼표와 원을 붙인다", () => {
    expect(formatBudget(1583721160)).toBe("1,583,721,160원");
    expect(formatBudget(950)).toBe("950원");
  });

  it("없거나 0원이면 미정으로 보인다", () => {
    expect(formatBudget(null)).toBe("예산 미정");
    expect(formatBudget(0)).toBe("예산 미정");
  });
});

describe("날짜 표시", () => {
  it("KST 문자열을 시간대 변환 없이 그대로 보인다", () => {
    expect(formatDateTime("2026-12-22T06:56:01+09:00")).toBe("2026-12-22 06:56");
    expect(formatMonthDay("2026-12-22T06:56:01+09:00")).toBe("12-22 06:56");
  });

  it("마감이 없으면 대시로 보인다", () => {
    expect(formatDateTime(null)).toBe("-");
    expect(formatMonthDay(null)).toBe("-");
  });
});

describe("isNew", () => {
  const since = "2026-12-22T07:00:00+09:00";

  it("기준 시각 정각은 신규다", () => {
    expect(isNew("2026-12-22T07:00:00+09:00", since)).toBe(true);
  });

  it("기준 시각 이전은 신규가 아니다", () => {
    expect(isNew("2026-12-22T06:59:59+09:00", since)).toBe(false);
  });
});

describe("daysUntilClose", () => {
  const now = "2026-12-23T07:00:00+09:00";

  it("날짜 기준으로 남은 일수를 센다", () => {
    expect(daysUntilClose("2026-12-23T10:00:00+09:00", now)).toBe(0);
    expect(daysUntilClose("2026-12-26T18:00:00+09:00", now)).toBe(3);
    expect(daysUntilClose("2026-12-22T10:00:00+09:00", now)).toBe(-1);
  });

  it("마감이 없으면 null", () => {
    expect(daysUntilClose(null, now)).toBeNull();
  });
});

describe("kindLabel", () => {
  it("종류를 한글로 바꾼다", () => {
    expect(kindLabel("servc")).toBe("용역");
    expect(kindLabel("thng")).toBe("물품");
  });
});
