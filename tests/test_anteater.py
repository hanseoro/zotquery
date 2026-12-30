import httpx2
import pytest

from zotquery import anteater


def fake_get(status, body):
    def get(url, **kwargs):
        return httpx2.Response(status, json=body)

    return get


@pytest.fixture(autouse=True)
def fake_environment(monkeypatch):
    monkeypatch.setenv("ANTEATER_API_KEY", "not-a-real-key")
    monkeypatch.setattr(anteater.time, "sleep", lambda seconds: None)


def test_error_shows_the_api_message(monkeypatch):
    body = {"ok": False, "message": "something was missing"}
    monkeypatch.setattr(anteater.httpx2, "get", fake_get(422, body))
    with pytest.raises(RuntimeError, match="422.*something was missing"):
        anteater.fetch_grades("STATS", "67", 2025)


def test_department_year_combines_all_divisions(monkeypatch):
    body = {"ok": True, "data": [{"courseNumber": "1"}]}
    monkeypatch.setattr(anteater.httpx2, "get", fake_get(200, body))
    assert len(anteater.fetch_department_year("STATS", 2025)) == 3


def test_fetch_courses_follows_every_page(monkeypatch):
    pages = {
        None: {"items": [{"id": "A1"}], "nextCursor": "A2"},
        "A2": {"items": [{"id": "A2"}], "nextCursor": None},
    }

    def get(url, params, **kwargs):
        return httpx2.Response(200, json={"data": pages[params.get("cursor")]})

    monkeypatch.setattr(anteater.httpx2, "get", get)
    assert [c["id"] for c in anteater.fetch_courses("A")] == ["A1", "A2"]


def test_fetch_year_asks_for_every_quarter_and_division(monkeypatch):
    asked = []

    def get(url, params, **kwargs):
        asked.append((params["quarter"], params["division"]))
        return httpx2.Response(200, json={"data": [params]})

    monkeypatch.setattr(anteater.httpx2, "get", get)
    assert len(anteater.fetch_year(2025)) == 18
    assert len(set(asked)) == 18
