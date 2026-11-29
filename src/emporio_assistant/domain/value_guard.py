"""Guarda de saída: valores em reais, rastreios e datas precisam ter origem (AC-001-15)."""

import re
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from typing import Any

_NUMBER = r"\d(?:[\d.,]*\d)?"
# Com "R$", com "reais" ou com centavos e sem símbolo (percentuais ficam de fora).
_MONEY = re.compile(
    rf"R\$\s*({_NUMBER})|({_NUMBER})\s*reais|(?<![\d.,])(\d{{1,3}}(?:\.\d{{3}})*,\d{{2}})(?![\d%])",
    re.IGNORECASE,
)
_TRACKING = re.compile(r"\bBR[A-Z0-9]{9}BR\b")
_MONTHS = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)
# Dia e mês com dois dígitos, para não confundir com tamanhos de instrumento como 4/4.
# Sem ano, exige dois dígitos em dia e mês; com ano, um dígito também vale.
_NUMERIC_DATE = re.compile(r"(?<![\d/])(?:(\d{1,2})/(\d{1,2})/(\d{4})|(\d{2})/(\d{2}))(?![\d/])")
_WRITTEN_DATE = re.compile(rf"\b(\d{{1,2}})º?\s+de\s+({'|'.join(_MONTHS)})\b", re.IGNORECASE)
_ISO_DATE = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")


def parse_amount(raw: str) -> Decimal | None:
    """Aceita ``2.199,00``, ``2199.00``, ``1.000`` e ``1000``."""
    if "," in raw:
        raw = raw.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", raw):
        raw = raw.replace(".", "")
    try:
        return Decimal(raw).quantize(Decimal("0.01"))
    except InvalidOperation:
        return None


def amounts_in_reply(text: str) -> dict[str, Decimal | None]:
    return {
        match.group(0): parse_amount(match.group(1) or match.group(2) or match.group(3))
        for match in _MONEY.finditer(text)
    }


def amounts_in_user_text(text: str) -> set[Decimal]:
    """A pessoa pode escrever o valor sem ``R$``: todo número dela é repetível."""
    return {amount for raw in re.findall(_NUMBER, text) if (amount := parse_amount(raw)) is not None}


def amounts_in_evidence(value: Any) -> set[Decimal]:
    """Campos ``*_brl`` de um resultado de tool e valores em reais escritos em textos."""
    found: set[Decimal] = set()
    if isinstance(value, Mapping):
        for key, item in value.items():
            if str(key).endswith("_brl") and isinstance(item, int | float | Decimal):
                found.add(Decimal(str(item)).quantize(Decimal("0.01")))
            else:
                found |= amounts_in_evidence(item)
    elif isinstance(value, list | tuple):
        for item in value:
            found |= amounts_in_evidence(item)
    elif isinstance(value, str):
        found |= {amount for amount in amounts_in_reply(value).values() if amount is not None}
    return found


def tracking_codes(text: str) -> set[str]:
    return set(_TRACKING.findall(text))


def _dates_shown(text: str) -> dict[str, tuple[int, ...]]:
    """Datas em português (``27/03``, ``5/4/2026``, ``27 de março``): texto -> (dia, mês[, ano])."""
    found: dict[str, tuple[int, ...]] = {}
    for match in _NUMERIC_DATE.finditer(text):
        day, month = int(match.group(1) or match.group(4)), int(match.group(2) or match.group(5))
        if 1 <= day <= 31 and 1 <= month <= 12:
            year = match.group(3)
            found[match.group(0)] = (day, month, int(year)) if year else (day, month)
    for match in _WRITTEN_DATE.finditer(text):
        found[match.group(0)] = (int(match.group(1)), _MONTHS.index(match.group(2).lower()) + 1)
    return found


def dates_in(text: str) -> set[tuple[int, ...]]:
    """Datas de uma evidência: cada uma com e, quando houver, sem o ano."""
    full = {(int(day), int(month), int(year)) for year, month, day in _ISO_DATE.findall(text)}
    shown = set(_dates_shown(text).values())
    return full | shown | {date[:2] for date in full | shown}


def _date_is_known(date: tuple[int, ...], evidence: frozenset | set) -> bool:
    if date in evidence:
        return True
    # Ano só é aceito sem conferência quando a evidência não informa ano para esse dia.
    has_year = any(len(known) == 3 and known[:2] == date[:2] for known in evidence)
    return len(date) == 3 and date[:2] in evidence and not has_year


def ungrounded_values(
    reply: str, amounts: set[Decimal], codes: set[str], dates: frozenset | set = frozenset()
) -> set[str]:
    """Trechos da resposta sem origem em tool, manual, contexto ou mensagem da pessoa."""
    unknown = {shown for shown, amount in amounts_in_reply(reply).items() if amount not in amounts}
    unknown |= {shown for shown, date in _dates_shown(reply).items() if not _date_is_known(date, dates)}
    return unknown | (tracking_codes(reply) - codes)
