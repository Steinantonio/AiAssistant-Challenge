"""Normalização de texto em português para busca."""

import re
import unicodedata


def normalize(text: str) -> str:
    """Minúsculas, sem acentos e sem pontuação, com espaços simples."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(re.findall(r"[a-z0-9]+", plain))


def singular(token: str) -> str:
    """Reduz os plurais mais comuns de um token já normalizado."""
    if len(token) <= 3 or token.endswith("ss"):
        return token
    for plural, replacement in (("oes", "ao"), ("aes", "ao"), ("ais", "al"), ("eis", "el")):
        if token.endswith(plural):
            return token[: -len(plural)] + replacement
    return token[:-1] if token.endswith("s") else token


def search_tokens(text: str) -> list[str]:
    return [singular(token) for token in normalize(text).split()]
