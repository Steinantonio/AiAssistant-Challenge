"""Detecta quando a resposta afirma que um encaminhamento foi ou está sendo feito."""

import re

# Afirmações de ação. A voz passiva só vale quando se refere ao caso, não a um pedido.
_CLAIM = re.compile(
    r"\b(registrei|encaminhei|abri (um |o )?(chamado|ticket|registro)"
    r"|vou (registrar|encaminhar|acionar|abrir)"
    r"|estou (registrando|encaminhando|acionando)"
    r"|(caso|reclama[çc][ãa]o|solicita[çc][ãa]o|chamado|encaminhamento)\b[^.!?]{0,60}?"
    r"\b(foi|est[aá]|ficou) (registrad[oa]|encaminhad[oa]))\b",
    re.IGNORECASE,
)
_CONDITIONAL = re.compile(r"\b(se (quiser|preferir|desejar|precisar)|caso (queira|prefira|deseje))\b", re.I)


def claims_handoff(reply: str) -> bool:
    """Ofertas como "se quiser, vou encaminhar" ou "posso encaminhar?" não contam."""
    return any(
        _CLAIM.search(sentence) and not _CONDITIONAL.search(sentence)
        for sentence in re.split(r"(?<=[.!?])\s+|\n", reply)
    )
