import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from collector.models import Bid

# 한국은 DST가 없으므로 고정 오프셋을 쓴다. (zoneinfo는 Windows에서 tzdata가 추가로 필요하다)
KST = timezone(timedelta(hours=9))

BASE_URL = "https://apis.data.go.kr/1230000/ad/BidPublicInfoService02"
OPERATIONS = {
    "servc": "getBidPblancListInfoServc02",
    "thng": "getBidPblancListInfoThng02",
}
# 조회는 최대 7일이다. 6일 전 00:00부터 조회하면 날짜가 7일에 걸쳐 8일 제한에 걸리지 않는다.
WINDOW_DAYS = 6


class G2BError(Exception):
    """나라장터 API가 오류를 돌려준 경우. 0건으로 처리하지 않고 실행을 실패시킨다."""


def build_window(now: datetime) -> tuple[str, str]:
    begin = (now - timedelta(days=WINDOW_DAYS)).replace(hour=0, minute=0, second=0, microsecond=0)
    return begin.strftime("%Y%m%d%H%M"), now.strftime("%Y%m%d%H%M")


def _to_iso(value: str | None) -> str | None:
    if not value or not value.strip():
        return None
    parsed = datetime.strptime(value.strip(), "%Y-%m-%d %H:%M:%S")
    return parsed.replace(tzinfo=KST).isoformat()


def _to_int(value: str | None) -> int | None:
    if value is None or not str(value).strip():
        return None
    return int(float(value))


def _raise_if_error(body: dict) -> None:
    # 인증 오류(HTTP 403)
    if "OpenAPI_ServiceResponse" in body:
        header = body["OpenAPI_ServiceResponse"].get("cmmMsgHeader", {})
        raise G2BError(header.get("errMsg") or "알 수 없는 인증 오류")
    # 조회 범위 초과 등(HTTP 200이지만 정상 응답과 형식이 다르다)
    if "nkoneps.com.response.ResponseError" in body:
        header = body["nkoneps.com.response.ResponseError"].get("header", {})
        raise G2BError(f"resultCode {header.get('resultCode')}: {header.get('resultMsg')}")
    response = body.get("response")
    if not isinstance(response, dict):
        raise G2BError("알 수 없는 응답 형식")
    header = response.get("header", {})
    if header.get("resultCode") != "00":
        raise G2BError(f"resultCode {header.get('resultCode')}: {header.get('resultMsg')}")


def parse_response(body: dict, kind: str) -> tuple[list[Bid], int]:
    _raise_if_error(body)
    data = body["response"]["body"]
    items = data.get("items") or []
    if isinstance(items, dict):  # 1건일 때 객체로 내려오는 경우를 대비한다.
        items = items.get("item", [items])
        if isinstance(items, dict):
            items = [items]
    bids = [
        Bid(
            id=f"{item['bidNtceNo']}-{item['bidNtceOrd']}",
            kind=kind,
            title=item["bidNtceNm"].strip(),
            notice_org=item.get("ntceInsttNm", ""),
            demand_org=item.get("dminsttNm", ""),
            posted_at=_to_iso(item["bidNtceDt"]),
            close_at=_to_iso(item.get("bidClseDt")),
            budget=_to_int(item.get("asignBdgtAmt")),
            url=item.get("bidNtceDtlUrl", ""),
        )
        for item in items
    ]
    return bids, int(data.get("totalCount", 0))


def fetch_all(kind: str, now: datetime, fetch_page, num_of_rows: int = 100) -> list[Bid]:
    operation = OPERATIONS[kind]
    begin, end = build_window(now)
    bids: list[Bid] = []
    page_no = 1
    while True:
        params = {
            "inqryDiv": "1",
            "inqryBgnDt": begin,
            "inqryEndDt": end,
            "pageNo": page_no,
            "numOfRows": num_of_rows,
            "type": "json",
        }
        page, total = parse_response(fetch_page(operation, params), kind)
        bids.extend(page)
        if not page or len(bids) >= total:
            return bids
        page_no += 1


def fetch_page(operation: str, params: dict) -> dict:
    """실제 API를 호출한다. 서비스 키는 환경변수 G2B_SERVICE_KEY에서 읽는다."""
    key = os.environ.get("G2B_SERVICE_KEY")
    if not key:
        raise G2BError("환경변수 G2B_SERVICE_KEY가 없습니다")
    # 인코딩된 키(%2B 등)를 그대로 붙여 넣은 경우에도 이중 인코딩되지 않게 한다.
    query = urllib.parse.urlencode({**params, "serviceKey": urllib.parse.unquote(key)})
    request = urllib.request.Request(f"{BASE_URL}/{operation}?{query}")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read()
    except urllib.error.HTTPError as error:
        # 인증 오류(403)도 본문을 읽어 parse_response가 오류로 판단하게 한다.
        raw = error.read()
    try:
        return json.loads(raw.decode("utf-8"))
    except ValueError as error:
        raise G2BError(f"JSON이 아닌 응답: {raw[:200]!r}") from error
