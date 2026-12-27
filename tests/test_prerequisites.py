import pytest

from zotquery.prerequisites import describe_tree


def course(course_id, **extra):
    return {"prereqType": "course", "coreq": False, "courseId": course_id, **extra}


def test_empty_tree():
    assert describe_tree({}) == "none"


def test_single_course_with_minimum_grade():
    tree = {"AND": [course("MATH 140A", minGrade="C-")]}
    assert describe_tree(tree) == "MATH 140A (min C-)"


def test_or_group():
    tree = {"AND": [{"OR": [course("EECS 10"), course("EECS 12")]}]}
    assert describe_tree(tree) == "EECS 10 or EECS 12"


def test_or_inside_and_gets_parentheses():
    tree = {"AND": [{"OR": [course("MATH 2D"), course("MATH H2D")]}, course("MATH 13")]}
    assert describe_tree(tree) == "(MATH 2D or MATH H2D) and MATH 13"


def test_parentheses_survive_extra_nesting():
    inner = {"AND": [{"OR": [course("A 1"), course("B 2")]}]}
    assert describe_tree({"AND": [course("C 3"), inner]}) == "C 3 and (A 1 or B 2)"


def test_exam_and_standing_are_kept():
    tree = {
        "OR": [
            {"prereqType": "exam", "examName": "PLACEMENT EXAM"},
            {
                "prereqType": "standing",
                "standing": {
                    "type": "writingRequirement",
                    "value": "ENTRY LEVEL WRITING",
                },
            },
        ]
    }
    assert describe_tree(tree) == "PLACEMENT EXAM or ENTRY LEVEL WRITING"


def test_unknown_group_is_an_error():
    with pytest.raises(ValueError):
        describe_tree({"XOR": [course("A 1"), course("B 2")]})
