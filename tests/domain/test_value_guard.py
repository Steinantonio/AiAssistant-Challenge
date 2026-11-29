from decimal import Decimal

import pytest

from emporio_assistant.domain.value_guard import (
    amounts_in_evidence,
    amounts_in_user_text,
    dates_in,
    tracking_codes,
    ungrounded_values,
)

RESULT = {"items": [{"product_id": 95, "price_brl": 2199.0, "pix_price_brl": 2089.05, "stock_quantity": 5}]}


@pytest.mark.parametrize(
    "reply", ["Custa R$ 2.199,00.", "R$2199.00 à vista", "No PIX, R$ 2.089,05", "2199 reais"]
)
def test_values_from_tool_results_are_allowed(reply):
    assert ungrounded_values(reply, amounts_in_evidence(RESULT), set()) == set()


def test_output_guard_blocks_ungrounded_values():
    amounts = amounts_in_evidence(RESULT)
    assert ungrounded_values("Sai por R$ 1.999,00", amounts, set()) == {"R$ 1.999,00"}
    # product_id e estoque não são valores em reais
    assert ungrounded_values("Custa R$ 95", amounts, set()) == {"R$ 95"}
    assert ungrounded_values("Rastreio BRZZ2100021BR", amounts, set()) == {"BRZZ2100021BR"}


def test_policy_text_and_user_numbers_are_evidence():
    amounts = amounts_in_evidence({"passages": [{"text": "taxa fixa de R$ 35,00"}]})
    amounts |= amounts_in_user_text("Tem violão até 1.000?")
    assert ungrounded_values("Até R$ 1.000, e o frete é R$ 35,00.", amounts, set()) == set()
    assert Decimal("1000.00") in amounts


def test_guard_blocks_dates_without_source():
    dates = dates_in('{"deadline": "2026-03-27"} Semana do Músico: 22 de novembro')
    assert ungrounded_values("Até 27/03/2026, ou 27 de março. Dia 22/11.", set(), set(), dates) == set()
    assert ungrounded_values("O prazo vai até 21/03/2026.", set(), set(), dates) == {"21/03/2026"}
    assert ungrounded_values("até 21 de março", set(), set(), dates) == {"21 de março"}
    # tamanhos de instrumento e proporções não são datas
    assert ungrounded_values("Violino 4/4, baixo 3/4, captadores 85/15", set(), set(), set()) == set()


def test_tracking_code_format_follows_the_manual():
    assert tracking_codes("códigos BR4K7M2X9P1BR e BRZZ2100021BR") == {"BR4K7M2X9P1BR", "BRZZ2100021BR"}


def test_money_without_symbol_is_checked_but_percentages_are_not():
    amounts = amounts_in_evidence(RESULT)
    assert ungrounded_values("No PIX sai por 1.999,00", amounts, set()) == {"1.999,00"}
    assert ungrounded_values("Sai por 2.089,05, com 5,00% de desconto", amounts, set()) == set()


def test_year_and_short_dates_are_checked():
    dates = dates_in('{"deadline": "2026-03-27"} Semana do Músico: 22/11')
    assert ungrounded_values("até 27/03/2025", set(), set(), dates) == {"27/03/2025"}
    assert ungrounded_values("até 5/4/2026", set(), set(), dates) == {"5/4/2026"}
    assert ungrounded_values("27/3/2026 e 22/11/2026", set(), set(), dates) == set()
