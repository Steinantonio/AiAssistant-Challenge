"""Monta o assistente para avaliação e exemplos, com injeção de falha e espera por cota."""

import os
import time
from dataclasses import replace

from emporio_assistant.application.answer_message import AssistantReply, Conversation
from emporio_assistant.application.ports import DataUnavailable
from emporio_assistant.presentation.composition import PROJECT_ROOT, Assistant, build_assistant
from emporio_assistant.presentation.config import Settings, load_settings

QUOTA_WAIT_SECONDS = 35


def settings_for(customer_id: int, reference: str, model: str | None = None) -> Settings:
    settings = load_settings(PROJECT_ROOT / ".env", os.environ, customer_id, reference)
    return replace(settings, model=model) if model else settings


def _failing(code: str):
    def handler(arguments, context):
        if code == "data_unavailable":
            raise DataUnavailable("falha injetada")
        raise RuntimeError("falha injetada")

    return handler


def assistant_for(settings: Settings, fault: dict[str, str] | None = None) -> Assistant:
    overrides = {tool: _failing(code) for tool, code in (fault or {}).items()}
    return build_assistant(settings, overrides=overrides)


def send(
    assistant: Assistant, conversation: Conversation, message: str, delay: float
) -> tuple[AssistantReply, float]:
    """Respeita um intervalo entre chamadas e repete uma vez quando a cota estoura."""
    for attempt in (1, 2):
        time.sleep(delay)
        before = len(conversation.history)
        started = time.perf_counter()
        reply = assistant.answer(conversation, message)
        elapsed = time.perf_counter() - started
        if reply.failure != "provider_rate_limit" or attempt == 2:
            return reply, elapsed
        del conversation.history[before:]
        time.sleep(QUOTA_WAIT_SECONDS)
    raise AssertionError("inalcançável")
