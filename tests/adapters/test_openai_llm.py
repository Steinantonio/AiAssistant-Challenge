import json

import httpx2
import pytest

from emporio_assistant.application.llm import ChatMessage, LLMError
from emporio_assistant.infrastructure.openai_llm import OpenAICompatibleLLM, provider_schema
from tests.application.builders import SCHEMAS


def completion(message):
    return {
        "id": "x",
        "object": "chat.completion",
        "created": 0,
        "model": "m",
        "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", **message}}],
    }


def client(handler):
    seen = []

    def record(request):
        seen.append(json.loads(request.content))
        return handler(request)

    llm = OpenAICompatibleLLM(
        "https://provider.test/v1",
        "chave-falsa",
        "modelo",
        http_client=httpx2.Client(transport=httpx2.MockTransport(record)),
    )
    return llm, seen


def ask(llm, tools=()):
    return llm.complete([ChatMessage("user", "oi")], tools)


def test_sends_tools_and_parses_tool_calls_keeping_provider_fields():
    call = {
        "id": "a",
        "type": "function",
        "function": {"name": "lookup_order", "arguments": "{}"},
        "extra_content": {"google": {"thought_signature": "assinatura"}},
    }
    llm, seen = client(
        lambda _: httpx2.Response(200, json=completion({"content": None, "tool_calls": [call]}))
    )
    response = ask(llm, SCHEMAS)
    assert response.tool_calls[0].name == "lookup_order"
    assert response.raw["tool_calls"][0]["extra_content"] == call["extra_content"]
    assert seen[0]["max_tokens"] == 1000
    assert [tool["function"]["name"] for tool in seen[0]["tools"]][0] == "search_products"

    llm.complete([ChatMessage("assistant", "", response.tool_calls, raw=response.raw)], ())
    assert seen[1]["messages"][0]["tool_calls"][0]["extra_content"] == call["extra_content"]
    assert "tools" not in seen[1]


def test_provider_schema_drops_unsupported_words_and_makes_optionals_nullable():
    published = provider_schema(SCHEMAS[0].input_schema)
    text = json.dumps(published)
    assert not any(word in text for word in ("$schema", "anyOf", "additionalProperties", "default"))
    assert published["properties"]["category"]["type"] == ["string", "null"]
    assert None in published["properties"]["category"]["enum"]
    handoff = provider_schema(SCHEMAS[3].input_schema)
    assert handoff["properties"]["reason"]["type"] == "string"


@pytest.mark.parametrize(
    ("status", "kind", "attempts"),
    [(429, "rate_limit", 1), (401, "auth", 1), (400, "provider", 1), (503, "provider", 2)],
)
def test_errors_are_mapped_and_only_transient_ones_retried(status, kind, attempts):
    llm, seen = client(
        lambda _: httpx2.Response(status, json={"error": {"message": "corpo com chave-falsa"}})
    )
    with pytest.raises(LLMError) as raised:
        ask(llm)
    assert raised.value.kind == kind
    assert len(seen) == attempts
    assert "chave-falsa" not in str(raised.value)


def test_timeout_is_retried_once():
    def slow(request):
        raise httpx2.ReadTimeout("lento", request=request)

    llm, seen = client(slow)
    with pytest.raises(LLMError) as raised:
        ask(llm)
    assert raised.value.kind == "timeout"
    assert len(seen) == 2
