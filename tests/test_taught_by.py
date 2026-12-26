from zotquery.gpa import taught_by


def test_keeps_solo_and_cotaught_sections():
    solo = {"instructors": ["LEE, A."]}
    cotaught = {"instructors": ["KIM, B.", "LEE, A."]}
    other = {"instructors": ["KIM, B."]}
    assert taught_by([solo, cotaught, other], "LEE, A.") == [solo, cotaught]


def test_name_must_match_exactly():
    assert taught_by([{"instructors": ["LEE, AMY"]}], "LEE, A") == []
