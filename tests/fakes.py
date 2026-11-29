"""Substitutos determinísticos de relógio e modelo."""

from collections.abc import Sequence
from datetime import datetime
from zoneinfo import ZoneInfo

from emporio_assistant.application.context import ToolSchema
from emporio_assistant.application.llm import ChatMessage, LLMError, LLMResponse

TIMEZONE = ZoneInfo("America/Campo_Grande")


def moment(value: str = "2026-03-25T10:00:00") -> datetime:
    return datetime.fromisoformat(value).replace(tzinfo=TIMEZONE)


class FakeClock:
    def __init__(self, value: str = "2026-03-25T10:00:00") -> None:
        self.value = moment(value)

    def now(self) -> datetime:
        return self.value


class FakeLLM:
    """Devolve respostas roteirizadas e guarda o que recebeu."""

    def __init__(self, *steps: LLMResponse | LLMError) -> None:
        self.steps = list(steps)
        self.requests: list[tuple[list[ChatMessage], list[str]]] = []

    def complete(self, messages: Sequence[ChatMessage], tools: Sequence[ToolSchema]) -> LLMResponse:
        self.requests.append((list(messages), [tool.name for tool in tools]))
        step = self.steps.pop(0)
        if isinstance(step, LLMError):
            raise step
        return step
