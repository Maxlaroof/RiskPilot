import io
import json

import pytest
import llm_client


def test_local_comment_request(monkeypatch):
    def fake_urlopen(request, timeout):
        payload = json.loads(request.data)
        assert request.full_url == "http://127.0.0.1:11434/api/generate"
        assert payload["prompt"] == "Test"
        assert payload["stream"] is False
        assert timeout == 120
        return io.BytesIO(
            b'{"response":" Bonjour ","done":true,"done_reason":"stop"}'
        )

    monkeypatch.setattr(llm_client, "urlopen", fake_urlopen)
    assert llm_client.generate_local_comment("Test") == "Bonjour"


@pytest.mark.parametrize("body", [
    b"invalid JSON",
    b"[]",
    b'{"response":"","done":true,"done_reason":"stop"}',
    b'{"response":"Partial","done":true,"done_reason":"length"}',
])
def test_local_comment_rejects_invalid_response(monkeypatch, body):
    monkeypatch.setattr(
        llm_client, "urlopen",
        lambda *args, **kwargs: io.BytesIO(body),
    )
    with pytest.raises(RuntimeError):
        llm_client.generate_local_comment("Test")


def test_local_comment_handles_timeout(monkeypatch):
    def fake_urlopen(*args, **kwargs):
        raise TimeoutError("Timed out")

    monkeypatch.setattr(llm_client, "urlopen", fake_urlopen)
    with pytest.raises(RuntimeError, match="unavailable"):
        llm_client.generate_local_comment("Test")


def test_local_comment_rejects_empty_prompt():
    with pytest.raises(ValueError):
        llm_client.generate_local_comment(" ")