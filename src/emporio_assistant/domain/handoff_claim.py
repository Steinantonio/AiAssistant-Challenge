"""Detecta quando a resposta afirma que um encaminhamento foi ou está sendo feito."""

import re

# Afirmações de ação. Ofertas como "posso encaminhar?" não entram.
_CLAIM = re.compile(
    r"\b(registrei|encaminhei|abri (um |o )?(chamado|ticket|registro)"
    r"|vou (registrar|encaminhar|acionar|abrir)"
    r"|estou (registrando|encaminhando|acionando)"
    r"|(foi|est[aá]) (registrad[oa]|encaminhad[oa]))\b",
    re.IGNORECASE,
)


def claims_handoff(reply: str) -> bool:
    return _CLAIM.search(reply) is not None
