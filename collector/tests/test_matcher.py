from pathlib import Path

import pytest

from collector.matcher import Keywords, load_keywords, matches


def kw(include, exclude=()):
    return Keywords(include=tuple(include), exclude=tuple(exclude))


def test_한글_키워드는_부분_일치():
    assert matches("2027년 자율주행 셔틀 실증 용역", kw(["자율주행"]))


def test_키워드가_없으면_불일치():
    assert not matches("수산물안전관리시스템 통합 유지관리", kw(["자율주행", "ITS"]))


def test_영문_키워드는_단어_안에서_걸리지_않는다():
    assert not matches("FACILITIES 관리 용역", kw(["ITS"]))
    assert not matches("TRANSITS 개선", kw(["ITS"]))


def test_영문_키워드는_한글과_붙어_있어도_일치():
    assert matches("ITS구축 사업", kw(["ITS"]))
    assert matches("광역 ITS 고도화", kw(["ITS"]))


def test_하이픈_키워드():
    assert matches("C-ITS 구축", kw(["C-ITS"]))


def test_대소문자_무시():
    assert matches("maas 플랫폼 구축", kw(["MaaS"]))


def test_제외_키워드가_있으면_제외():
    assert not matches("주차장 도색 공사", kw(["주차"], ["도색"]))


def test_제외_키워드가_없으면_포함():
    assert matches("스마트 주차 시스템 구축", kw(["주차"], ["도색"]))


def test_load_keywords(tmp_path):
    path = tmp_path / "keywords.toml"
    path.write_text('include = ["ITS", "자율주행"]\nexclude = ["도색"]\n', encoding="utf-8")
    loaded = load_keywords(path)
    assert loaded.include == ("ITS", "자율주행")
    assert loaded.exclude == ("도색",)


REAL_KEYWORDS = Path(__file__).parent.parent / "keywords.toml"


@pytest.mark.parametrize(
    "title",
    [
        "2027~2028년 동부권 공영주차장 청소관리용역(장기계속계약 2년)",
        "부석사 관광지구(주차장 및 부대시설) 청소 용역",
        "2027학년도 홍익대학교사범대학부속초등학교 용역(유인경비, 청소, 주차관리) 업체선정 입찰 공고",
        "2027 ~ 2028년도 유인노상 공영주차장(영천동 등 6개소) 청소관리용역 (장기계속계약 2년)",
        "평내동 물놀이장 공영주차장 건립사업 건설폐기물처리용역",
    ],
)
def test_실제_keywords_파일은_주차장_청소_폐기물_오탐을_제외한다(title):
    assert not matches(title, load_keywords(REAL_KEYWORDS))


@pytest.mark.parametrize(
    "title",
    [
        "2027년 이기종 연동 주차시스템 유지보수 용역",
        "2027년 공영주차장 주차관제시스템(H/W) 유지보수 용역 재공고",
        "2027년 김제시 지능형교통시스템(ITS) 유지보수 용역",
        "홍천군 공공 및 생활거점시설 전기차 충전 Infra 구축 사업",
        "2027년 울산광역시 자율주행버스 운영 용역(수의시담)",
        "2027년 김대중컨벤션센터 주차안내 보조인력 운영 용역",
    ],
)
def test_실제_keywords_파일은_정상_공고를_계속_포함한다(title):
    assert matches(title, load_keywords(REAL_KEYWORDS))


def test_실제_keywords_파일_로드():
    from pathlib import Path

    loaded = load_keywords(Path(__file__).parent.parent / "keywords.toml")
    assert "ITS" in loaded.include
    assert "자율주행" in loaded.include
