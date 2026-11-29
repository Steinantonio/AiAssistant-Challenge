"""Porta do modelo de linguagem, independente de provedor."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal, Protocol

from .context import ToolSchema


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments_json: str


@dataclass(frozen=True)
class ChatMessage:
    role: Literal["system", "user", "assistant", "tool"]
    content: str
    tool_calls: tuple[ToolCall, ...] = ()
    tool_call_id: str | None = None
    # Mensagem original do provedor; alguns exigem recebê-la de volta sem alteração.
    raw: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class LLMResponse:
    content: str
    tool_calls: tuple[ToolCall, ...] = ()
    raw: Mapping[str, Any] | None = None


class LLMError(Exception):
    """Falha do provedor. A mensagem não deve conter chave, prompt ou corpo de resposta."""

    def __init__(self, kind: Literal["timeout", "rate_limit", "auth", "provider"], detail: str = "") -> None:
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind = kind


class LLMClient(Protocol):
    def complete(self, messages: Sequence[ChatMessage], tools: Sequence[ToolSchema]) -> LLMResponse: ...
