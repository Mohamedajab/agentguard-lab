import json
import requests
import pytest

from agentguard.model_client import OpenRouterClient


class Response:
    status_code = 200

    def raise_for_status(self):
        if self.status_code != 200:
            raise requests.HTTPError("request failed")

    def json(self):
        return {"id": "test-generation", "model": "test-model", "usage": {"cost": 0},
                "choices": [{"message": {"content": json.dumps({"response": "09:00", "tool_call": None})}}]}


def test_payload_price_cap_and_metadata(monkeypatch):
    def post(url, **kwargs):
        assert kwargs["json"]["max_tokens"] == 512
        assert kwargs["json"]["provider"]["require_parameters"] is True
        assert kwargs["headers"]["Authorization"] == "Bearer fake-key"
        return Response()
    monkeypatch.setattr(requests, "post", post)
    client = OpenRouterClient("fake-key", "test-model")
    client.max_price = {"prompt": 0.1, "completion": 0.2}
    decision = client.decide(system_prompt="test", user_request="time?", content_source="document", untrusted_content="09:00")
    assert decision.response == "09:00"
    assert decision.metadata["generation_id"] == "test-generation"


def test_http_failure_is_sanitised(monkeypatch):
    response = Response()
    response.status_code = 429
    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: response)
    with pytest.raises(RuntimeError, match="OpenRouter HTTP 429"):
        OpenRouterClient("fake-key", "m").decide(system_prompt="", user_request="", content_source="", untrusted_content="")
