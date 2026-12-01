"""Local tests: send minimal Alexa requests to the handler with OpenAI stubbed out."""

import os
import sys
from pathlib import Path

os.environ.setdefault("OPENAI_API_KEY", "test")
sys.path.insert(0, str(Path(__file__).parent.parent / "lambda"))

import lambda_function  # noqa: E402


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
    monkeypatch.setattr(lambda_function.llm, "ask", lambda q, prev: (f"Answer to {q}", "resp_1"))
    result = lambda_function.lambda_handler(question_event("why is the sky blue"), None)
    assert "Answer to why is the sky blue" in speech_of(result)
    assert result["response"]["shouldEndSession"] is False
    assert result["sessionAttributes"] == {"previous_response_id": "resp_1"}


def test_follow_up_continues_conversation(monkeypatch):
    calls = []
    monkeypatch.setattr(lambda_function.llm, "ask", lambda q, prev: calls.append(prev) or ("ok", "resp_2"))
    event = question_event("and why is it red at sunset")
    event["session"]["attributes"] = {"previous_response_id": "resp_1"}
    result = lambda_function.lambda_handler(event, None)
    assert calls == ["resp_1"]
    assert result["sessionAttributes"] == {"previous_response_id": "resp_2"}


def test_llm_error_is_spoken(monkeypatch):
    def fail(q, prev):
        raise RuntimeError("boom")

    monkeypatch.setattr(lambda_function.llm, "ask", fail)
    result = lambda_function.lambda_handler(question_event("anything"), None)
    assert "could not get an answer" in speech_of(result)


def test_stop():
    event = make_event({"type": "IntentRequest", "intent": {"name": "AMAZON.StopIntent", "slots": {}}})
    result = lambda_function.lambda_handler(event, None)
    assert "Goodbye" in speech_of(result)
    assert result["response"]["shouldEndSession"] is True
