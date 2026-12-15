from recallwatch.ingest.fetch import fetch_recalls

#integration test -> interacts with the api
def test_fetch_recalls():
    data = fetch_recalls(limit = 5)

    assert isinstance(data, dict)
    assert "results" in data
    assert len(data["results"]) == 5