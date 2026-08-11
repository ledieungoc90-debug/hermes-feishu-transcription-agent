import json

import httpx
import pytest

from transcription_agent.hermes_client import HermesClient, HermesClientError


def test_chat_sends_session_headers_and_returns_content() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["headers"] = request.headers
        captured["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"role": "assistant", "content": "answer"}}
                ]
            },
        )

    client = HermesClient(
        base_url="http://127.0.0.1:8643/v1",
        api_key="local-api-key",
        model_id="audio-video-transcription",
        transport=httpx.MockTransport(handler),
    )

    result = client.chat("session-1", "memory-1", "hello")

    headers = captured["headers"]
    body = captured["body"]
    assert isinstance(headers, httpx.Headers)
    assert isinstance(body, dict)
    assert headers["Authorization"] == "Bearer local-api-key"
    assert headers["X-Hermes-Session-Id"] == "session-1"
    assert headers["X-Hermes-Session-Key"] == "memory-1"
    assert body == {
        "model": "audio-video-transcription",
        "messages": [{"role": "user", "content": "hello"}],
        "stream": False,
    }
    assert result == "answer"


def test_timeout_is_wrapped() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("slow", request=request)

    client = HermesClient(
        "http://127.0.0.1:8643/v1",
        "key",
        "model",
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(HermesClientError, match="timed out"):
        client.chat("session", "memory", "hello")


def test_unauthorized_response_is_wrapped_without_body() -> None:
    client = HermesClient(
        "http://127.0.0.1:8643/v1",
        "key",
        "model",
        transport=httpx.MockTransport(
            lambda request: httpx.Response(401, text="secret upstream body")
        ),
    )

    with pytest.raises(HermesClientError, match="HTTP 401") as error:
        client.chat("session", "memory", "hello")

    assert "secret upstream body" not in str(error.value)


def test_malformed_response_is_rejected() -> None:
    client = HermesClient(
        "http://127.0.0.1:8643/v1",
        "key",
        "model",
        transport=httpx.MockTransport(
            lambda request: httpx.Response(200, json={"choices": []})
        ),
    )

    with pytest.raises(HermesClientError, match="malformed"):
        client.chat("session", "memory", "hello")
