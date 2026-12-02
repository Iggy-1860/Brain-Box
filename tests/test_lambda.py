"""Local tests: send minimal Alexa requests to the handler with the LLM stubbed out."""

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("LLM_API_KEY", "test")
os.environ.setdefault("LLM_MODEL", "test-model")
sys.path.insert(0, str(Path(__file__).parent.parent / "lambda"))

import httpx  # noqa: E402
import lambda_function  # noqa: E402
from openai import OpenAI  # noqa: E402


def make_event(request: dict) -> dict:
    """Wrap a request body in a minimal Alexa event envelope."""
    return {
        "version": "1.0",
        "session": {"new": True, "sessionId": "s1", "application": {"applicationId": "a1"}},
        "context": {"System": {"application": {"applicationId": "a1"}, "user": {"userId": "u1"}}},
        "request": {"requestId": "r1", "timestamp": "2026-12-01T00:00:00Z", "locale": "en-US", **request},
    }


def speech_of(result: dict) -> str:
    """Extract the spoken SSML text from a handler result."""
    return result["response"]["outputSpeech"]["ssml"]


def question_event(query: str) -> dict:
    """Build an AskQuestionIntent event with the given query slot."""
    return make_event({
        "type": "IntentRequest",
        "intent": {"name": "AskQuestionIntent", "slots": {"query": {
            "name": "query", "value": query, "slotValue": {"type": "Simple", "value": query},
        }}},
    })


def test_launch():
    result = lambda_function.lambda_handler(make_event({"type": "LaunchRequest"}), None)
    assert "what is your question" in speech_of(result)


def test_question_routes_to_llm(monkeypatch):
    monkeypatch.setattr(lambda_function.llm, "ask", lambda q, h: (f"Answer to {q}", ["h1"]))
    result = lambda_function.lambda_handler(question_event("why is the sky blue"), None)
    assert "Answer to why is the sky blue" in speech_of(result)
    assert result["response"]["shouldEndSession"] is False
    assert result["sessionAttributes"] == {"history": ["h1"]}


def test_follow_up_passes_history(monkeypatch):
    calls = []
    monkeypatch.setattr(lambda_function.llm, "ask", lambda q, h: calls.append(h) or ("ok", h + ["h2"]))
    event = question_event("and why is it red at sunset")
    event["session"]["attributes"] = {"history": ["h1"]}
    result = lambda_function.lambda_handler(event, None)
    assert calls == [["h1"]]
    assert result["sessionAttributes"] == {"history": ["h1", "h2"]}


def test_llm_ask_sends_history_and_returns_it(monkeypatch):
    sent = []

    def fake_api(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json={
            "id": "c1", "object": "chat.completion", "created": 0, "model": "test-model",
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": "He was born in 1564."}}],
        })

    client = OpenAI(api_key="test", base_url="https://llm.example/v1",
                    http_client=httpx.Client(transport=httpx.MockTransport(fake_api)))
    monkeypatch.setattr(lambda_function.llm, "client", client)
    history = [{"role": "user", "content": "who wrote hamlet"},
               {"role": "assistant", "content": "Shakespeare."}]

    answer, new_history = lambda_function.llm.ask("when was he born", history)

    assert answer == "He was born in 1564."
    assert [m["role"] for m in sent[0]["messages"]] == ["system", "user", "assistant", "user"]
    assert sent[0]["model"] == "test-model"
    assert new_history == history + [{"role": "user", "content": "when was he born"},
                                     {"role": "assistant", "content": "He was born in 1564."}]


def test_llm_error_is_spoken(monkeypatch):
    def fail(q, h):
        raise RuntimeError("boom")

    monkeypatch.setattr(lambda_function.llm, "ask", fail)
    result = lambda_function.lambda_handler(question_event("anything"), None)
    assert "could not get an answer" in speech_of(result)


def test_stop():
    event = make_event({"type": "IntentRequest", "intent": {"name": "AMAZON.StopIntent", "slots": {}}})
    result = lambda_function.lambda_handler(event, None)
    assert "Goodbye" in speech_of(result)
    assert result["response"]["shouldEndSession"] is True
