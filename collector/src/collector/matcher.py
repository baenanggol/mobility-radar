import re
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Keywords:
    include: tuple[str, ...]
    exclude: tuple[str, ...] = ()


def load_keywords(path: Path) -> Keywords:
    with open(path, "rb") as file:
        data = tomllib.load(file)
    return Keywords(
        include=tuple(data.get("include", [])),
        exclude=tuple(data.get("exclude", [])),
    )


def _found(keyword: str, text: str) -> bool:
    if keyword.isascii():
        # ITS가 FACILITIES, TRANSITS 안에서 걸리지 않도록 영문·숫자 경계를 확인한다.
        # 한글과 붙은 경우(ITS구축)는 영문·숫자가 아니므로 일치한다.
        pattern = rf"(?<![A-Za-z0-9]){re.escape(keyword)}(?![A-Za-z0-9])"
        return re.search(pattern, text, re.IGNORECASE) is not None
    return keyword in text


def matches(title: str, keywords: Keywords) -> bool:
    if any(_found(word, title) for word in keywords.exclude):
        return False
    return any(_found(word, title) for word in keywords.include)
