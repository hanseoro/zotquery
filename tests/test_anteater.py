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
