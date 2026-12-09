import json
import threading
import urllib.error
import urllib.request

from app import create_server
from jobfeed.feed import is_fresher, load, search


def test_search_filters_and_sorts_newest_first():
    jobs = load("data/jobs.json")
    results = search(jobs, city="PUNE", role_contains="analyst")
    assert len(results) > 0
    assert all(j["city"] == "Pune" for j in results)
    assert all("analyst" in j["title"].lower() for j in results)
    assert all(is_fresher(j) for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)


def test_search_city_alias_and_fresher_only_false():
    jobs = load("data/jobs.json")
    fresher_bengaluru = search(jobs, city="bangalore", fresher_only=True)
    all_bengaluru = search(jobs, city="Bangalore", fresher_only=False)
    assert len(all_bengaluru) > len(fresher_bengaluru) > 0
    assert all(j["city"] == "Bengaluru" for j in all_bengaluru)


def test_http_get_jobs_endpoint():
    server = create_server(host="127.0.0.1", port=0)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{port}/jobs?city=Pune&q=analyst"
        with urllib.request.urlopen(url, timeout=5) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
        assert isinstance(data, list) and len(data) > 0
        assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data)
        dates = [j["posted_on"] for j in data]
        assert dates == sorted(dates, reverse=True)

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as resp:
            assert resp.status == 200
            health = json.loads(resp.read().decode("utf-8"))
            assert health["status"] == "ok"

        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/missing", timeout=5)
            assert False, "Expected 404"
        except urllib.error.HTTPError as err:
            assert err.code == 404
    finally:
        server.shutdown()
        server.server_close()
