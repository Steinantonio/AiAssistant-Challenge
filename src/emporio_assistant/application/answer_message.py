"""Caso de uso principal: uma mensagem da pessoa vira uma resposta com fontes."""

import json
from dataclasses import dataclass, field
from decimal import Decimal

from ..domain.value_guard import (
    amounts_in_evidence,
    amounts_in_user_text,
    dates_in,
    tracking_codes,
    ungrounded_values,
)
from .context import DemoCustomerContext, TurnContext
from .dispatcher import HANDOFF_ERRORS, ToolDispatcher, ToolOutcome
from .llm import ChatMessage, LLMClient, LLMError
from .ports import Clock
from .prompt import store_status, system_prompt

MAX_MODEL_ROUNDS = 4
HISTORY_MESSAGES = 10

PROVIDER_FAILURE_REPLY = (
    "Poxa, não consegui processar sua mensagem agora. Tente de novo em instantes ou fale com a nossa equipe."
)
GUARD_REPLY = (
    "Não consegui confirmar essa informação com segurança. Prefiro encaminhar para a equipe verificar."
)
LIMIT_REPLY = "Não consegui concluir essa consulta. Vou deixar sinalizado para a equipe verificar."


@dataclass
class Conversation:
    """Memória de uma conversa, somente enquanto o processo existir."""

    history: list[ChatMessage] = field(default_factory=list)
    amounts: set[Decimal] = field(default_factory=set)
    tracking: set[str] = field(default_factory=set)
    dates: set[tuple[int, int]] = field(default_factory=set)


@dataclass(frozen=True)
class AssistantReply:
    reply: str
    sources: tuple[str, ...]
    handoff_required: bool
    tool_calls: tuple[str, ...] = ()
    failure: str | None = None


class AnswerMessage:
    def __init__(
        self, llm: LLMClient, dispatcher: ToolDispatcher, clock: Clock, customer: DemoCustomerContext
    ) -> None:
        self._llm = llm
        self._dispatcher = dispatcher
        self._clock = clock
        self._customer = customer

    def __call__(self, conversation: Conversation, user_text: str) -> AssistantReply:
        context = TurnContext(self._customer, self._clock.now())
        conversation.amounts |= amounts_in_user_text(user_text)
        conversation.tracking |= tracking_codes(user_text)
        question = ChatMessage("user", user_text)
        instructions = system_prompt(context)
        # Datas que o servidor informou (hoje, reabertura) ou que a pessoa escreveu.
        conversation.dates |= dates_in(user_text) | dates_in(instructions)
        messages = [
            ChatMessage("system", instructions),
            *conversation.history[-HISTORY_MESSAGES:],
            question,
        ]
        outcomes: list[ToolOutcome] = []
        failure = None
        try:
            text = self._run_tools(conversation, messages, context, outcomes)
            if text is None:
                text, failure = LIMIT_REPLY, "limit_exceeded"
            elif self._unknown_values(conversation, text):
                text, failure = self._rewrite(conversation, messages, text)
        except LLMError as error:
            text, failure = PROVIDER_FAILURE_REPLY, f"provider_{error.kind}"

        if failure and store_status(context.now).startswith("A loja está fechada"):
            text = f"{text} {store_status(context.now)}"
        conversation.history += [question, ChatMessage("assistant", text)]
        handoff = failure is not None or any(
            outcome.error_code in HANDOFF_ERRORS
            or (outcome.name == "request_handoff" and outcome.error_code is None)
            for outcome in outcomes
        )
        sources = dict.fromkeys(ref for outcome in outcomes for ref in outcome.source_refs)
        return AssistantReply(
            reply=text,
            sources=tuple(sources),
            handoff_required=handoff,
            tool_calls=tuple(outcome.name for outcome in outcomes),
            failure=failure,
        )

    def _run_tools(
        self,
        conversation: Conversation,
        messages: list[ChatMessage],
        context: TurnContext,
        outcomes: list[ToolOutcome],
    ) -> str | None:
        """Loop limitado. Devolve o texto final ou ``None`` se as rodadas acabarem."""
        for _ in range(MAX_MODEL_ROUNDS):
            response = self._llm.complete(messages, self._dispatcher.tools)
            if not response.tool_calls:
                if not response.content.strip():
                    raise LLMError("provider", "resposta vazia")
                return response.content.strip()
            messages.append(ChatMessage("assistant", response.content, response.tool_calls, raw=response.raw))
            for call in response.tool_calls:
                outcome = self._dispatcher.call(call.name, call.arguments_json, context, len(outcomes))
                outcomes.append(outcome)
                body = json.dumps(outcome.payload, ensure_ascii=False)
                if outcome.error_code is None:
                    conversation.amounts |= amounts_in_evidence(outcome.payload)
                    conversation.tracking |= tracking_codes(body)
                    conversation.dates |= dates_in(body)
                messages.append(ChatMessage("tool", body, tool_call_id=call.id))
        return None

    def _unknown_values(self, conversation: Conversation, text: str) -> set[str]:
        return ungrounded_values(text, conversation.amounts, conversation.tracking, conversation.dates)

    def _rewrite(
        self, conversation: Conversation, messages: list[ChatMessage], text: str
    ) -> tuple[str, str | None]:
        """Uma única reescrita, sem tools; persistindo o valor sem origem, resposta segura."""
        listed = ", ".join(sorted(self._unknown_values(conversation, text)))
        request = (
            "[verificação do servidor] Sua resposta contém valores sem origem nas consultas: "
            f"{listed}. Reescreva-a sem esses valores e sem calcular novos."
        )
        retry = self._llm.complete(
            [*messages, ChatMessage("assistant", text), ChatMessage("user", request)], ()
        )
        rewritten = retry.content.strip()
        if rewritten and not retry.tool_calls and not self._unknown_values(conversation, rewritten):
            return rewritten, None
        return GUARD_REPLY, "ungrounded_value"
