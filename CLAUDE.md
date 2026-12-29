## 프로젝트 목적과 범위
나라장터 공고 중 모빌리티 관련 건을 모아 정적 웹과 Slack으로 제공한다. MVP의 완료 기준과 포함/제외 범위, 시작 키워드는 @docs/mvp.md 를 기준으로 하며, 범위가 바뀌면 이 파일이 아니라 `docs/mvp.md`를 먼저 수정합니다. 

## 기술 스택
- 수집기는 Python(`collector/`), 웹은 Next.js 정적 export(`web/`)다.
- 수집 결과는 JSON 파일로 저장해 웹 빌드에는 최근 7일치만 포함한다. 서버와 DB는 쓰지 않는다.
- 평일 07:00(KST)에 스케줄로 실행하고 정적 호스팅(GitHub Actions + GitHub Pages)에 배포한다. cron은 UTC 기준이라 `0 22 * * 0-4`(일~목)로 설정한다.

## 작업 방식
1. 요구사항을 `docs/mvp.md`에 정리한다.
2. 구현 전에 계획 모드로 파일 구조와 범위를 정하고 사용자 승인을 받는다.
3. 테스트를 먼저 작성한다. 테스트는 저장해 둔 **실제 응답 샘플**을 입력으로 사용한다.
4. 테스트가 통과할 때까지 구현한다.
5. 검토는 사용자가 Cursor에서 변경 내용을 읽고, 새 세션에서 요구사항과 비교해 진행한다.

## 구현 시 주의사항
- 키워드 매칭에서 `ITS`처럼 짧은 영문 키워드는 다른 단어 안에서도 걸리므로 단어 경계를 확인하는 규칙이 필요합니다.
- MVP 데이터는 입찰공고(용역, 물품)뿐입니다. 사전규격, 발주계획, 조달요청, 점수화, AI 요약은 2차 이후 범위이므로 요청 없이 추가하지 않습니다.
- 입찰공고 API는 `https://apis.data.go.kr/1230000/ad/BidPublicInfoService02`를 쓴다. 용역은 `getBidPblancListInfoServc02`, 물품은 `getBidPblancListInfoThng02`다. 조회는 최대 7일이다.
- 인증 오류는 HTTP 403(`SERVICE_KEY_IS_NOT_REGISTERED_ERROR`), 조회 범위 초과는 HTTP 200이지만 본문이 `resultCode` `07`이다. 응답 형식이 정상 응답과 다르므로 HTTP 상태만 보지 말고 본문도 검사한다.
- 조회 시작 시각은 00:00으로 맞춘다. 날짜 8일에 걸치면 오류가 난다.
- API 오류를 0건으로 처리하지 않는다. 실행을 실패시킨다.
- 날짜와 시간은 Asia/Seoul 기준이다.

## 명령
- 수집기 검사: cd collector && uv run ruff check . && uv run pytest
- 화면 검사: cd web && npm run lint && npm test && npm run build

## 규칙
- 상시 서버와 DB를 추가하지 않는다. 필요하면 먼저 제안한다.
- API 응답은 sources/에서 공통 형식으로 바꾼 뒤에만 사용한다.
- 테스트에서 실제 API와 Slack을 호출하지 않는다. fixtures를 쓴다.
- 새 라이브러리는 이유를 설명하고 승인받은 뒤 추가한다.