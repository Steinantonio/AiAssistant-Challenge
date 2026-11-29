"""Tools sobre os dados reais do case, ligadas pela composição, com modelo falso."""

import json

import pytest

from emporio_assistant.application.answer_message import Conversation
from emporio_assistant.presentation.composition import build_assistant
from emporio_assistant.presentation.config import Settings
from tests.application.builders import calls, say
from tests.fakes import FakeLLM

SETTINGS = Settings("https://provider.test/v1", "chave-falsa", "modelo", 20, 1, 2, "2026-03-25T10:00:00")


def consult(root, name, arguments, customer_id=2, reply="ok"):
    """Executa uma tool real pelo caso de uso e devolve o resultado enviado ao modelo."""
    llm = FakeLLM(calls((name, arguments)), say(reply))
    settings = Settings(**{**SETTINGS.__dict__, "customer_id": customer_id})
    answer = build_assistant(settings, root, llm=llm).answer(Conversation(), "pergunta")
    return json.loads(llm.requests[1][0][-1].content), answer


def test_search_filters_violins_up_to_1000(root):
    arguments = {"category": "Violões", "max_price_brl": 1000, "only_available": True}
    payload, answer = consult(root, "search_products", arguments)
    ids = sorted(item["product_id"] for item in payload["items"])
    assert payload["total_matches"] == 12
    assert ids == [81, 82, 83, 84, 85, 86, 87, 88, 89, 91, 107, 112]
    assert len(answer.sources) == 12


@pytest.mark.parametrize(
    ("query", "product_id", "state"),
    [
        ("Takamine GD20", 95, "available"),
        ("Giannini GF-3D", 96, "out_of_stock"),
        ("Shelby SN-7C", 113, "discontinued"),
        ("saxofone tenor", 204, "out_of_stock"),
        ("contrabaixo acústico", 213, "coming_soon"),
    ],
)
def test_products_named_in_the_evaluation(root, query, product_id, state):
    payload, _ = consult(root, "search_products", {"query": query})
    found = {item["product_id"]: item["availability"] for item in payload["items"]}
    assert found[product_id] == state


def test_active_promotions(root):
    payload, _ = consult(root, "search_products", {"only_promotions": True})
    finals = {i["product_id"]: i["promotion"]["promotional_price_brl"] for i in payload["items"]}
    assert finals == {90: 1967.18, 94: 5519.08, 121: 439.2, 127: 323.1}


def test_dispatcher_blocks_foreign_data(root):
    foreign, answer = consult(root, "lookup_order", {"order_id": 1})
    assert foreign == {"orders": [], "not_found": True}
    assert answer.sources == ()
    own, _ = consult(root, "lookup_order", {})
    assert [order["order_id"] for order in own["orders"]] == [8, 21]
    assert not any(key in json.dumps(own) for key in ("email", "phone", "city", "notes"))


@pytest.mark.parametrize(
    ("customer_id", "order_id", "status"),
    [(2, 21, "within_window"), (2, 8, "not_delivered"), (3, 1, "expired"), (3, 22, "not_online")],
)
def test_withdrawal_on_case_data(root, customer_id, order_id, status):
    payload, _ = consult(root, "lookup_order", {"order_id": order_id}, customer_id)
    order = payload["orders"][0]
    assert order["withdrawal"]["status"] == status
    assert order["data_warnings"] == []


def test_policy_search_returns_corrected_email_and_conflicts(root):
    payload, answer = consult(root, "search_policy", {"query": "e-mail de contato e telefone"})
    text = json.dumps(payload, ensure_ascii=False)
    assert "contato@emporiodamusica.com.br" in text
    assert "contato@empóriodamusica.com.br" not in text
    assert any(source.startswith("policy:1.2:") for source in answer.sources)
    installments, _ = consult(root, "search_policy", {"query": "parcelamento no cartão"})
    assert "installments" in [conflict["conflict_id"] for conflict in installments["conflicts"]]
    amounts = json.dumps(installments, ensure_ascii=False)
    assert "80,00" in amounts and "100,00" in amounts
