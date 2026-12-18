import pytest
import requests

import ai_intelligence_platform.ingestion.http as http
from ai_intelligence_platform.ingestion.http import get_source_response


connection_error = requests.exceptions.ConnectionError()

responses = iter([
    connection_error,
    connection_error,
    connection_error,])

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

def should_retry(error):
    return True

def test_get_source_response_raise_error(monkeypatch):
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

    with pytest.raises(requests.exceptions.ConnectionError):
        get_source_response(
            URL,
            MAX_RETRIES,
            RETRY_DELAY_SECONDS,
            should_retry,
            params,
        )

        assert len(request_calls) == MAX_RETRIES
        assert sleep_calls == [RETRY_DELAY_SECONDS] * (MAX_RETRIES - 1)

