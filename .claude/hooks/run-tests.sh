#!/bin/bash
# 작업 종료(Stop) 전에 CLAUDE.md의 검사 명령을 실행한다.
# 실패하면 exit 2로 종료를 막고, 실패 내용을 Claude에게 전달한다.

input=$(cat)

# 훅이 이미 한 번 종료를 막은 뒤 다시 호출된 경우 무한 반복을 막기 위해 통과시킨다.
if echo "$input" | grep -Eq '"stop_hook_active"[[:space:]]*:[[:space:]]*true'; then
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

fail=0
output=""

# 수집기 검사 (collector/pyproject.toml이 있을 때만. fixtures만 있는 단계에서는 건너뛴다)
if [ -f collector/pyproject.toml ]; then
  out=$(cd collector && uv run ruff check . && uv run pytest 2>&1) || { fail=1; output+=$'\n[collector 검사 실패]\n'"$out"; }
fi

# 화면 검사 (web/package.json이 있을 때만)
if [ -f web/package.json ]; then
  out=$(cd web && npm run lint && npm test && npm run build 2>&1) || { fail=1; output+=$'\n[web 검사 실패]\n'"$out"; }
fi

if [ "$fail" -ne 0 ]; then
  echo "테스트/검사가 실패했습니다. 수정 후 다시 종료하세요." >&2
  echo "$output" | tail -n 60 >&2
  exit 2
fi

exit 0
