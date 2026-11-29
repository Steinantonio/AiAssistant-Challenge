"""Adaptador para qualquer API compatível com a da OpenAI (Gemini, Groq e outras)."""

from collections.abc import Mapping, Sequence
from typing import Any

import openai

from ..application.context import ToolSchema
from ..application.llm import ChatMessage, LLMError, LLMResponse, ToolCall

# Palavras do JSON Schema que nem todo provedor aceita; o servidor valida o schema completo.
_UNSUPPORTED = {"$schema", "anyOf", "additionalProperties", "const", "pattern", "default"}


def provider_schema(schema: Mapping[str, Any]) -> dict[str, Any]:
    """Versão publicada ao modelo: subconjunto aceito e opcionais anuláveis."""
    published = _strip(schema)
    required = set(published.get("required", []))
    for name, prop in published.get("properties", {}).items():
        if name in required or "type" not in prop:
            continue
        prop["type"] = [prop["type"], "null"]
        if "enum" in prop:
            prop["enum"] = [*prop["enum"], None]
    return published


def _strip(node: Any) -> Any:
    if isinstance(node, Mapping):
        return {key: _strip(value) for key, value in node.items() if key not in _UNSUPPORTED}
    if isinstance(node, list):
        return [_strip(item) for item in node]
    return node


def _wire(message: ChatMessage) -> dict[str, Any]:
    if message.raw is not None:
        return dict(message.raw)
    wire: dict[str, Any] = {"role": message.role, "content": message.content}
    if message.tool_calls:
        wire["tool_calls"] = [
            {"id": c.id, "type": "function", "function": {"name": c.name, "arguments": c.arguments_json}}
            for c in message.tool_calls
        ]
    if message.tool_call_id:
        wire["tool_call_id"] = message.tool_call_id
    return wire


class OpenAICompatibleLLM:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float = 20,
        max_retries: int = 1,
        temperature: float = 0.2,
        max_tokens: int = 1000,
        http_client: Any = None,
    ) -> None:
        # As tentativas são controladas aqui: 429 não pode ser repetido.
        self._client = openai.OpenAI(
            base_url=base_url, api_key=api_key, timeout=timeout, max_retries=0, http_client=http_client
        )
        self._model = model
        self._max_retries = max_retries
        self._options = {"temperature": temperature, "max_tokens": max_tokens}

    def complete(self, messages: Sequence[ChatMessage], tools: Sequence[ToolSchema]) -> LLMResponse:
        request: dict[str, Any] = {
            "model": self._model,
            "messages": [_wire(message) for message in messages],
            **self._options,
        }
        if tools:
            request["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": provider_schema(tool.input_schema),
                    },
                }
                for tool in tools
            ]
        for attempt in range(self._max_retries + 1):
            try:
                return _parse(self._client.chat.completions.create(**request))
            except openai.APITimeoutError:
                failure = LLMError("timeout")
            except (openai.APIConnectionError, openai.InternalServerError):
                failure = LLMError("provider", "indisponível")
            except openai.RateLimitError:
                raise LLMError("rate_limit") from None
            except (openai.AuthenticationError, openai.PermissionDeniedError):
                raise LLMError("auth", "chave recusada") from None
            except openai.APIStatusError as error:
                raise LLMError("provider", f"HTTP {error.status_code}") from None
            except openai.OpenAIError as error:
                raise LLMError("provider", type(error).__name__) from None
            if attempt == self._max_retries:
                break
        raise failure


def _parse(response: Any) -> LLMResponse:
    if not response.choices:
        raise LLMError("provider", "resposta sem conteúdo")
    message = response.choices[0].message
    calls = tuple(
        ToolCall(call.id, call.function.name, call.function.arguments or "{}")
        for call in message.tool_calls or ()
    )
    return LLMResponse(message.content or "", calls, raw=message.model_dump(exclude_none=True))
