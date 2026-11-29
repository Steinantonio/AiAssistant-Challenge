import pytest

from emporio_assistant.application.answer_message import (
    GUARD_REPLY,
    LIMIT_REPLY,
    PROVIDER_FAILURE_REPLY,
    UNREGISTERED_REPLY,
    Conversation,
)
from emporio_assistant.application.llm import LLMError
from tests.application.builders import Broken, assistant, calls, say, unavailable

PRICE = ("search_products", {"query": "Takamine GD20"})


def test_sources_and_handoff_are_server_built():
    answer, llm = assistant(calls(PRICE), say("O Takamine GD20 custa R$ 2.199,00."))
    reply = answer(Conversation(), "Quanto custa o Takamine GD20?")
    assert reply.sources == ("product:95",)
    assert reply.handoff_required is False
    assert reply.tool_calls == ("search_products",)
    assert llm.requests[0][1] == ["search_products", "search_policy", "lookup_order", "request_handoff"]

    handoff = ("request_handoff", {"reason": "complaint", "summary": "arranhado"})
    answer, _ = assistant(calls(handoff), say("Registrei sua reclamação."))
    reply = answer(Conversation(), "Quero reclamar")
    assert reply.handoff_required is True
    assert reply.sources == ()


def test_turn_context_has_name_time_and_next_opening():
    answer, llm = assistant(say("Oi, Ana!"), now="2026-03-29T10:00:00")
    answer(Conversation(), "oi")
    prompt = llm.requests[0][0][0].content
    assert "Mozart" in prompt and "Ana" in prompt
    assert "domingo, 29/03/2026 às 10:00" in prompt
    assert "segunda-feira, 30/03/2026 às 09:00" in prompt


@pytest.mark.parametrize("kind", ["timeout", "rate_limit", "auth", "provider"])
def test_provider_failure_returns_safe_reply(kind):
    answer, _ = assistant(LLMError(kind, "detalhe interno"))
    reply = answer(Conversation(), "oi")
    assert reply.reply == PROVIDER_FAILURE_REPLY
    assert reply.handoff_required is True
    assert "detalhe" not in reply.reply


def test_safe_reply_informs_return_time_when_closed():
    answer, _ = assistant(LLMError("timeout"), now="2026-03-29T10:00:00")
    assert "segunda-feira, 30/03/2026" in answer(Conversation(), "oi").reply


def test_output_guard_blocks_ungrounded_values():
    answer, llm = assistant(calls(PRICE), say("Sai por R$ 1.999,00."), say("Sai por R$ 2.199,00."))
    reply = answer(Conversation(), "Quanto custa?")
    assert reply.reply == "Sai por R$ 2.199,00."
    assert reply.handoff_required is False
    assert llm.requests[-1][1] == []  # a reescrita não oferece tools

    answer, _ = assistant(say("Custa R$ 1.999,00."), say("Custa R$ 1.999,00 mesmo."))
    reply = answer(Conversation(), "Quanto custa?")
    assert reply.reply == GUARD_REPLY
    assert reply.handoff_required is True


def test_wrong_date_is_blocked_and_server_dates_are_allowed():
    answer, _ = assistant(say("Voltamos 30/03/2026."), now="2026-03-29T10:00:00")
    assert answer(Conversation(), "oi").failure is None
    answer, _ = assistant(say("O prazo vai até 21/03."), say("O prazo vai até 21/03."))
    assert answer(Conversation(), "qual o prazo?").reply == GUARD_REPLY


def test_values_from_earlier_turns_and_from_the_person_are_allowed():
    answer, _ = assistant(
        calls(PRICE), say("Custa R$ 2.199,00."), say("Como falei, R$ 2.199,00, acima dos seus R$ 1.000.")
    )
    conversation = Conversation()
    answer(conversation, "Quanto custa o GD20? Tenho 1000")
    reply = answer(conversation, "Repete?")
    assert reply.failure is None
    assert [message.role for message in conversation.history] == ["user", "assistant"] * 2


def test_model_sees_only_the_last_ten_messages():
    answer, llm = assistant(*[say("ok")] * 7)
    conversation = Conversation()
    for number in range(7):
        answer(conversation, f"mensagem {number}")
    sent = llm.requests[-1][0]
    assert len(sent) == 12  # system + 10 do histórico + pergunta
    assert sent[1].content == "mensagem 1"


@pytest.mark.parametrize("policies", [unavailable(), Broken(RuntimeError("boom"))])
def test_tool_errors_are_structured_and_flag_handoff(policies):
    answer, llm = assistant(
        calls(("search_policy", {"query": "frete"})),
        say("Não consegui consultar agora."),
        policies=policies,
    )
    reply = answer(Conversation(), "Qual o frete?")
    assert reply.handoff_required is True
    assert reply.sources == ()
    tool_message = llm.requests[1][0][-1]
    assert tool_message.role == "tool" and '"error"' in tool_message.content
    assert "boom" not in tool_message.content


def test_invalid_arguments_do_not_flag_handoff():
    answer, _ = assistant(calls(("search_products", {})), say("Pode me dizer o modelo?"))
    assert answer(Conversation(), "preço?").handoff_required is False


def test_running_out_of_rounds_gives_safe_reply():
    answer, _ = assistant(*[calls(PRICE)] * 4)
    reply = answer(Conversation(), "preço?")
    assert reply.reply == LIMIT_REPLY
    assert reply.handoff_required is True
    assert reply.sources == ("product:95",)


def test_sixth_tool_call_is_refused_and_flags_handoff():
    answer, _ = assistant(calls(*[PRICE] * 6), say("Pronto."))
    assert answer(Conversation(), "preço?").handoff_required is True


HANDOFF = ("request_handoff", {"reason": "policy_conflict", "summary": "parcelas"})


def test_claimed_handoff_is_made_for_real():
    answer, llm = assistant(say("Vou registrar um encaminhamento."), calls(HANDOFF), say("Registrei."))
    reply = answer(Conversation(), "Posso parcelar em 5x?")
    assert reply.reply == "Registrei."
    assert reply.tool_calls == ("request_handoff",)
    assert reply.handoff_required is True
    assert "request_handoff não foi chamada" in llm.requests[1][0][-1].content
    assert "request_handoff" in llm.requests[1][1]


def test_claim_without_registration_is_replaced_and_flagged():
    answer, _ = assistant(say("Já registrei."), say("Já registrei, sim."))
    reply = answer(Conversation(), "quero reclamar")
    assert reply.reply == UNREGISTERED_REPLY
    assert reply.handoff_required is True


def test_later_mention_of_a_real_ticket_is_accepted():
    answer, _ = assistant(calls(HANDOFF), say("Registrei."), say("Como falei, já registrei."))
    conversation = Conversation()
    answer(conversation, "quero reclamar")
    assert answer(conversation, "registrou?").failure is None


def test_failed_handoff_request_does_not_flag_handoff():
    invalid = ("request_handoff", {"reason": "reembolso", "summary": "x"})
    answer, _ = assistant(calls(invalid), say("Pode me contar mais?"))
    assert answer(Conversation(), "quero ajuda").handoff_required is False
