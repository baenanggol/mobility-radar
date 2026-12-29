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


def test_실제_keywords_파일_로드():
    from pathlib import Path

    loaded = load_keywords(Path(__file__).parent.parent / "keywords.toml")
    assert "ITS" in loaded.include
    assert "자율주행" in loaded.include
