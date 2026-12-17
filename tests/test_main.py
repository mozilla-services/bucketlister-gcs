import pytest

import main


class FakeCache:
    def __init__(self, values=None, error=None):
        self.values = values or {}
        self.error = error
        self.set_calls = []

    def get_many(self, keys):
        if self.error:
            raise self.error
        return {key: self.values[key] for key in keys if key in self.values}

    def set(self, key, value, expire):
        self.set_calls.append((key, value, expire))


@pytest.fixture
def client():
    main.app.config.update(TESTING=True)
    return main.app.test_client()


def test_root_renders_html_from_cache(client, monkeypatch):
    monkeypatch.setattr(
        main,
        "cache",
        FakeCache({"_dirs": ["release/"], "_files": {"README.txt": {"size": 42, "updated": "today"}}}),
    )
    monkeypatch.setattr(main, "list_blobs_with_prefix", lambda *_: pytest.fail("unexpected GCS request"))

    response = client.get("/")

    assert response.status_code == 200
    assert "release/" in response.get_data(as_text=True)
    assert response.headers["Vary"] == "Accept"
    assert response.headers["ETag"]


def test_root_returns_json(client, monkeypatch):
    monkeypatch.setattr(main, "cache", FakeCache({"_dirs": [], "_files": {}}))
    monkeypatch.setattr(main, "list_blobs_with_prefix", lambda *_: pytest.fail("empty cache is a hit"))

    response = client.get("/", headers={"Accept": "application/json"})

    assert response.status_code == 200
    assert response.mimetype == "application/json"
    assert response.get_json() == {"prefixes": [], "files": []}
    assert response.headers["Vary"] == "Accept"


def test_root_fetches_from_gcs_after_cache_error(client, monkeypatch):
    monkeypatch.setattr(main, "cache", FakeCache(error=ConnectionRefusedError()))
    monkeypatch.setattr(main, "list_blobs_with_prefix", lambda *_: (["release/"], {}))

    response = client.get("/")

    assert response.status_code == 200
    assert "release/" in response.get_data(as_text=True)


def test_pregenerated_directory_cache_miss_is_fetched_and_cached(client, monkeypatch):
    cache = FakeCache()
    monkeypatch.setattr(main, "cache", cache)
    monkeypatch.setattr(main.local_config, "pregenerated_paths", ["releases/"])
    monkeypatch.setattr(main, "list_blobs_with_prefix", lambda *_: (["latest/"], {}))

    response = client.get("/releases/")

    assert response.status_code == 200
    assert [call[0] for call in cache.set_calls] == ["releases/_dirs", "releases/_files"]
    assert all(call[2] == 600 for call in cache.set_calls)


def test_directory_request_without_trailing_slash_is_not_found(client):
    response = client.get("/releases")

    assert response.status_code == 404


def test_empty_uncached_directory_is_not_found(client, monkeypatch):
    monkeypatch.setattr(main, "cache", FakeCache())
    monkeypatch.setattr(main, "list_blobs_with_prefix", lambda *_: ([], {}))

    response = client.get("/missing/")

    assert response.status_code == 404
