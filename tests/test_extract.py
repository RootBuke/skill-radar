import json

import httpx
import pytest
from tenacity import wait_none

from skill_radar.extract import extract, fetch_page


def make_client(pages, fail_first=0):
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] <= fail_first:
            return httpx.Response(503)
        page = int(request.url.params.get("page", 1))
        nxt = f"https://api.test/jobs?page={page + 1}" if page < len(pages) else None
        return httpx.Response(200, json={"data": pages[page - 1], "links": {"next": nxt}})

    return httpx.Client(transport=httpx.MockTransport(handler)), calls


def test_follows_next_links_and_saves_raw_pages(tmp_path):
    client, _ = make_client([[{"slug": "a"}], [{"slug": "b"}], []])
    batch = extract(
        max_pages=5, pause=0, out_dir=tmp_path, url="https://api.test/jobs", client=client
    )
    files = sorted(batch.glob("page_*.json"))
    assert [f.name for f in files] == ["page_0001.json", "page_0002.json", "page_0003.json"]
    assert json.loads(files[0].read_text())["data"] == [{"slug": "a"}]


def test_respects_max_pages(tmp_path):
    client, calls = make_client([[{"slug": "a"}], [{"slug": "b"}], [{"slug": "c"}]])
    extract(max_pages=2, pause=0, out_dir=tmp_path, url="https://api.test/jobs", client=client)
    assert calls["n"] == 2


def test_retries_server_errors(monkeypatch):
    monkeypatch.setattr(fetch_page.retry, "wait", wait_none())
    client, calls = make_client([[{"slug": "a"}]], fail_first=2)
    assert fetch_page(client, "https://api.test/jobs").status_code == 200
    assert calls["n"] == 3


def test_does_not_retry_client_errors():
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(404)))
    with pytest.raises(httpx.HTTPStatusError):
        fetch_page(client, "https://api.test/jobs")
