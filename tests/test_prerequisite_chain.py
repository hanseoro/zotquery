from zotquery.prerequisites import prerequisite_chain, required_courses


def course(course_id):
    return {"prereqType": "course", "coreq": False, "courseId": course_id}


def entry(tree, text=""):
    return {"prerequisiteTree": tree, "prerequisiteText": text}


def test_required_courses_skips_exams_and_not_groups():
    tree = {
        "AND": [
            {"OR": [course("A 1"), {"prereqType": "exam", "examName": "AP TEST"}]},
            {"NOT": [course("B 2")]},
            course("C 3"),
        ]
    }
    assert required_courses(tree) == ["A 1", "C 3"]
    assert required_courses({}) == []


def test_chain_follows_every_level():
    catalog = {
        "C 3": entry({"AND": [course("B 2")]}),
        "B 2": entry({"AND": [course("A 1")]}),
        "A 1": entry({}),
    }
    assert prerequisite_chain("C 3", catalog.__getitem__) == {
        "C 3": "B 2",
        "B 2": "A 1",
        "A 1": "none",
    }


def test_shared_course_is_fetched_once():
    catalog = {
        "D 4": entry({"AND": [course("B 2"), course("C 3")]}),
        "B 2": entry({"AND": [course("A 1")]}),
        "C 3": entry({"AND": [course("A 1")]}),
        "A 1": entry({}),
    }
    fetched = []

    def fetch(name):
        fetched.append(name)
        return catalog[name]

    prerequisite_chain("D 4", fetch)
    assert sorted(fetched) == ["A 1", "B 2", "C 3", "D 4"]


def test_loop_does_not_run_forever():
    catalog = {
        "A 1": entry({"AND": [course("B 2")]}),
        "B 2": entry({"AND": [course("A 1")]}),
    }
    assert list(prerequisite_chain("A 1", catalog.__getitem__)) == ["A 1", "B 2"]


def test_empty_tree_falls_back_to_text():
    catalog = {"A 1": entry({}, text="Placement exam")}
    chain = prerequisite_chain("A 1", catalog.__getitem__)
    assert chain == {"A 1": 'text only: "Placement exam"'}
