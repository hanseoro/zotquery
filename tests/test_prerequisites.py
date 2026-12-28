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


def test_not_with_one_course_keeps_the_not():
    assert describe_tree({"NOT": [course("MATH H2D")]}) == "not MATH H2D"


def test_not_with_several_courses_means_none_of_them():
    tree = {"NOT": [course("MATH H3A"), course("I&C SCI 6N")]}
    assert describe_tree(tree) == "not (MATH H3A or I&C SCI 6N)"


def test_not_inside_and():
    tree = {
        "AND": [
            {"OR": [course("MATH 2B"), course("MATH 5B")]},
            {"NOT": [course("MATH H2D", minGrade="C")]},
        ]
    }
    expected = "(MATH 2B or MATH 5B) and not MATH H2D (min C)"
    assert describe_tree(tree) == expected


def test_node_with_two_groups_is_an_error():
    with pytest.raises(ValueError):
        describe_tree({"AND": [course("A 1")], "OR": [course("B 2"), course("C 3")]})
