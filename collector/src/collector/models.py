from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Bid:
    """출처와 무관한 공통 입찰공고 형식. 담당자 정보는 담지 않는다."""

    id: str
    kind: str  # "servc"(용역) 또는 "thng"(물품)
    title: str
    notice_org: str
    demand_org: str
    posted_at: str  # ISO 8601, +09:00
    close_at: str | None
    budget: int | None
    url: str

    def to_dict(self) -> dict:
        return asdict(self)
