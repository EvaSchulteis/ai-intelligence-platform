import requests
from collections.abc import Callable

import ai_intelligence_platform.ingestion.http as http
from ai_intelligence_platform.ingestion.http import get_source_response


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {
            "name": "test",
            "website": "https://example.com",
            "founded_year": 2021,
        }

connection_error = requests.exceptions.ConnectionError()

responses = iter([connection_error, FakeResponse()])

request_calls = []
sleep_calls = []

def fake_get(*args, **kwargs):
    request_calls.append((args, kwargs))
    response = next(responses)

    if isinstance(response,Exception):
        raise response
    return response

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2
URL = "https://example.com"
params={"name": "test"}

def always_retry(error):
    return True

def test_get_source_response_retries_then_succeeds(monkeypatch):
    monkeypatch.setattr(
        http.requests,
        "get",
        fake_get,
    )

    monkeypatch.setattr(
        http.time,
        "sleep",
        lambda seconds: sleep_calls.append(seconds),
    )

    response = get_source_response(
        url=URL,
        max_retries=MAX_RETRIES,
        retry_delay_seconds=RETRY_DELAY_SECONDS,
        should_retry=always_retry,
        params=params,
    )

    assert response["name"] == "test"
    assert len(request_calls) == 2
    assert sleep_calls == [RETRY_DELAY_SECONDS]
    