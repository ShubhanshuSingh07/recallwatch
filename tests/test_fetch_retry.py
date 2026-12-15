import httpx
from unittest.mock import patch

from recallwatch.ingest.fetch import fetch_recalls


def test_fetch_retries_on_request_error():
    successful_response = httpx.Response(
                            200,
                            json={"results": []},
                            request=httpx.Request(
                            "GET",
                            "https://api.fda.gov/food/enforcement.json",                        ),
                            
            )
    
    server_error_response = httpx.Response(
        503,
        request=httpx.Request(
            "GET",
            "https://api.fda.gov/food/enforcement.json"
        )
    )
    #creating mock failures to test retry loops
    with patch(
        "recallwatch.ingest.fetch.httpx.get",
        side_effect = [
            server_error_response,
            server_error_response,
            successful_response,

        ],
    ) as mock_get:

        data = fetch_recalls(limit = 5, retries = 3, retry_delay = 0.0)

        assert data == {"results" : []}
        assert mock_get.call_count == 3