import json

from grading import encouragement


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode()


def test_generates_varied_encouragement_through_responses_api_without_personal_data(monkeypatch) -> None:
    requests = []

    def fake_urlopen(request, timeout):
        requests.append((request, timeout))
        return FakeResponse({"output": [{"content": [{"type": "output_text", "text": "다음 목표를 향해 한 걸음씩 나아가 봐요!"}]}]})

    monkeypatch.setenv("FACTCHAT_API_KEY", "test-api-key")
    monkeypatch.setattr(encouragement, "urlopen", fake_urlopen)

    result = encouragement.generate_encouragement(
        "B",
        {
            "total": 78,
            "mid": 30,
            "fin": 32,
            "att": 8,
            "hw": 8,
            "name": "가상학생",
            "sid": "TEST-001",
            "dept": "가상학과",
        },
        "기본 격려 메시지",
    )

    assert result == "다음 목표를 향해 한 걸음씩 나아가 봐요!"
    request, timeout = requests[0]
    payload = json.loads(request.data)
    assert request.full_url == "https://factchat-cloud.mindlogic.ai/v1/gateway/responses"
    assert request.get_header("Authorization") == "Bearer test-api-key"
    assert timeout > 0
    assert payload["model"] == "gpt-6-luna"
    assert payload["temperature"] >= 0.7
    prompt = payload["input"]
    assert '"total": 78' in prompt
    assert "응원 관점:" in prompt
    assert "학생 이름" not in prompt
    assert "학번" not in prompt
    assert "가상학생" not in prompt
    assert "TEST-001" not in prompt
    assert "가상학과" not in prompt


def test_uses_existing_message_when_api_key_is_missing(monkeypatch) -> None:
    monkeypatch.delenv("FACTCHAT_API_KEY", raising=False)
    monkeypatch.setattr(encouragement, "urlopen", lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("API should not be called")))

    result = encouragement.generate_encouragement("A", {"total": 95}, "기존 메시지")

    assert result == "기존 메시지"


def test_uses_existing_message_when_api_request_fails(monkeypatch) -> None:
    monkeypatch.setenv("FACTCHAT_API_KEY", "test-api-key")
    monkeypatch.setattr(encouragement, "urlopen", lambda *args, **kwargs: (_ for _ in ()).throw(OSError("offline")))

    result = encouragement.generate_encouragement("F", {"total": 25}, "기존 메시지")

    assert result == "기존 메시지"
