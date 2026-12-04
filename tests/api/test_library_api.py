from time import time
from uuid import UUID, uuid4

import pytest
import requests


def checked_json(response, status):
    assert response.status_code == status, response.text
    return response.json()


@pytest.fixture
def api_request(api_url):
    with requests.Session() as session:
        def send(method, path, **kwargs):
            return session.request(
                method, f"{api_url}{path}", timeout=10, allow_redirects=False, **kwargs
            )

        yield send


@pytest.fixture
def remove_series_after_test(api_request, request):
    def register(series_id):
        def remove():
            response = api_request("DELETE", f"/series/{series_id}")
            assert checked_json(response, 200)["success"] is True

        # A exclusão da série também remove os metadados dos seus capítulos.
        request.addfinalizer(remove)

    return register


@pytest.fixture
def create_series(api_request, remove_series_after_test):
    def create():
        series_id = str(uuid4())
        series = {"id": series_id, "title": f"Série de teste UEA {series_id}"}
        response = api_request("POST", "/series", json=series)
        result = checked_json(response, 201)
        remove_series_after_test(series["id"])
        assert result["success"] is True
        assert result["id"] == series["id"]
        return series

    return create


def chapter_metadata(series_id):
    chapter_id = str(uuid4())
    return {
        "id": chapter_id,
        "series_id": series_id,
        "chapter_number": 1,
        "file_path": f"/library/{series_id}/{chapter_id}/capitulo.html",
        "added_date": int(time() * 1000),
    }


@pytest.fixture
def create_chapter(api_request):
    def create(series_id):
        chapter = chapter_metadata(series_id)
        response = api_request("POST", "/chapters", json=chapter)
        result = checked_json(response, 201)
        assert result["success"] is True
        assert result["id"] == chapter["id"]
        return chapter

    return create


def test_api_01_create_series(api_request, remove_series_after_test):
    response = api_request("POST", "/series", json={"title": f"Série de teste UEA {uuid4()}"})
    result = checked_json(response, 201)
    series_id = result["id"]
    assert isinstance(series_id, str) and series_id
    assert str(UUID(series_id)) == series_id
    remove_series_after_test(series_id)
    assert result["success"] is True


def test_api_02_get_series(api_request, create_series):
    series = create_series()

    response = api_request("GET", f"/series/{series['id']}")
    result = checked_json(response, 200)
    assert result["success"] is True
    assert result["series"]["id"] == series["id"]
    assert result["series"]["title"] == series["title"]


def test_api_03_create_chapter(api_request, create_series):
    series = create_series()
    chapter = chapter_metadata(series["id"])

    response = api_request("POST", "/chapters", json=chapter)
    result = checked_json(response, 201)
    assert result["success"] is True
    assert result["id"] == chapter["id"]


def test_api_04_list_chapters_by_series(api_request, create_series, create_chapter):
    series = create_series()
    other_series = create_series()
    chapter = create_chapter(series["id"])
    other_chapter = create_chapter(other_series["id"])

    response = api_request("GET", "/chapters", params={"series_id": series["id"]})
    result = checked_json(response, 200)
    assert result["success"] is True
    chapter_ids = {item["id"] for item in result["chapters"]}
    assert chapter["id"] in chapter_ids
    assert other_chapter["id"] not in chapter_ids
    assert all(item["series_id"] == series["id"] for item in result["chapters"])


def test_api_05_get_chapter(api_request, create_series, create_chapter):
    series = create_series()
    chapter = create_chapter(series["id"])

    response = api_request("GET", f"/chapters/{chapter['id']}")
    result = checked_json(response, 200)
    assert result["success"] is True
    assert result["chapter"]["id"] == chapter["id"]
    assert result["chapter"]["series_id"] == series["id"]


def test_api_06_reject_series_without_title(api_request):
    response = api_request("POST", "/series", json={})
    result = checked_json(response, 400)
    assert result["success"] is False
    assert result["error"] == "Missing field: title"
