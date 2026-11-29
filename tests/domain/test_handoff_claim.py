import pytest

from emporio_assistant.domain.handoff_claim import claims_handoff


@pytest.mark.parametrize(
    "reply",
    [
        "Já registrei a sua reclamação.",
        "Vou registrar um encaminhamento para a gerência.",
        "Encaminhei o seu caso.",
        "Abri um chamado para você.",
        "Seu caso foi encaminhado.",
        "Estou acionando a equipe.",
    ],
)
def test_claims_are_detected(reply):
    assert claims_handoff(reply)


@pytest.mark.parametrize(
    "reply",
    [
        "Posso encaminhar o seu caso, se quiser.",
        "Quer que eu registre a reclamação?",
        "Estes são os seus pedidos registrados.",
        "O pedido foi enviado.",
        "Seu pedido 21 foi registrado em 16/03 e entregue em 20/03.",
        "Se quiser, vou encaminhar para a equipe.",
        "Caso prefira, vou registrar a reclamação.",
    ],
)
def test_offers_and_unrelated_words_are_not_claims(reply):
    assert not claims_handoff(reply)
