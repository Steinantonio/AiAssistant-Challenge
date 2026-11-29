"""Busca BM25 sobre as seções do manual, com os grupos de conflito conhecidos."""

import math
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

import snowballstemmer

from ..application.ports import DataUnavailable, PolicyConflict, PolicyPassage, PolicySearchResult
from ..domain.text import search_tokens
from .curation import read_corrections
from .policy_pdf import PDF_NAME, read_policy_document

# Parâmetros usuais do BM25: peso da repetição de um termo e do tamanho do trecho.
K1 = 1.5
B = 0.75
MAX_PASSAGES = 8
MAX_PASSAGE_CHARS = 4000

CONFLICT_GROUPS = (
    PolicyConflict(
        "installments",
        ("3", "3.1"),
        "A §3 informa parcela mínima de R$ 100,00 no cartão de crédito, mas a §3.1 define mínimos "
        "por faixa de parcelas. Apresente as duas regras e confirme com a gerência (§10).",
    ),
    PolicyConflict(
        "defect_warranty",
        ("4.2", "8.1"),
        "A §4.2 prevê troca por defeito em até 30 dias após a compra e a §8.1 garante 90 dias de "
        "garantia legal a partir do recebimento. Apresente as duas, sem concluir qual prevalece.",
    ),
    PolicyConflict(
        "phone",
        ("capa", "1.2", "7"),
        "O manual traz dois números: (67) 3341-4444 na capa e na §1.2 (Telefone / WhatsApp) e "
        "(67) 3321-4500 na §7 (canal de WhatsApp). Informe cada número com o seu rótulo.",
    ),
)
# Palavras comuns que não ajudam a escolher uma seção.
STOPWORDS = frozenset(
    search_tokens(
        "a o as os um uma de da do das dos em no na nos nas ao aos e ou que qual quais como com "
        "para por pelo pela se me meu minha eu você vocês é são ser está tem ter posso pode quero mais"
    )
)
# Palavra da pergunta -> palavra do manual que o radical sozinho não alcança.
SYNONYMS = {
    "devolver": "devolução",
    "reclamar": "reclamação",
    "dividir": "parcelamento",
    "rastrear": "rastreamento",
    "email": "e-mail",
    "localização": "endereço",
    "fica": "endereço",
    "abre": "horário",
    "abrir": "horário",
    "aberto": "horário",
}


def load_policy_index(data_dir: Path) -> "BM25PolicyIndex":
    """Lê o PDF uma única vez, aplica as correções do manual e monta o índice."""
    document = read_policy_document(data_dir / PDF_NAME)
    texts = {section.section_id: section.text for section in document.sections}
    for correction in read_corrections(data_dir / "curated"):
        if correction.table != "policy":
            continue
        text = texts.get(correction.record_id, "")
        if correction.field != "text" or correction.original_value not in text:
            raise DataUnavailable(
                f"corrections.csv: valor original não confere (manual, seção {correction.record_id})."
            )
        texts[correction.record_id] = text.replace(correction.original_value, correction.new_value)
    if any(len(text) > MAX_PASSAGE_CHARS for text in texts.values()):
        raise DataUnavailable(f"Há seção do manual com mais de {MAX_PASSAGE_CHARS} caracteres.")
    return BM25PolicyIndex(
        [
            PolicyPassage(s.section_id, s.title, s.page, texts[s.section_id], document.version)
            for s in document.sections
        ]
    )


class BM25PolicyIndex:
    def __init__(self, passages: Sequence[PolicyPassage]) -> None:
        self._stemmer = snowballstemmer.stemmer("portuguese")
        self._passages = {passage.section_id: passage for passage in passages}
        # O texto já começa pelo título; somá-lo de novo dá mais peso a ele.
        self._term_counts = {
            passage.section_id: Counter(self._terms(f"{passage.title} {passage.text}"))
            for passage in passages
        }
        self._average_length = sum(c.total() for c in self._term_counts.values()) / len(passages)
        self._document_frequency = Counter(term for counts in self._term_counts.values() for term in counts)
        self._synonyms = {
            term: self._terms(related) for word, related in SYNONYMS.items() for term in self._terms(word)
        }

    def search(self, query: str, max_results: int) -> PolicySearchResult:
        """Trechos mais relevantes; um grupo conflitante pode ultrapassar ``max_results``."""
        terms = set(self._terms(query))
        for term in list(terms):
            terms.update(self._synonyms.get(term, ()))
        # Seção que é só um título não ajuda a responder: fica fora da ordenação.
        scores = {
            section_id: self._score(terms, counts)
            for section_id, counts in self._term_counts.items()
            if "\n" in self._passages[section_id].text.strip()
        }
        # sorted() é estável: no empate vale a ordem do manual.
        ranked = sorted((i for i in scores if scores[i] > 0), key=lambda i: -scores[i])
        limit = max(1, min(max_results, MAX_PASSAGES))
        return self._with_conflicts(ranked[:limit])

    def _terms(self, text: str) -> list[str]:
        """Sem acentos, no singular e reduzido ao radical, igual na pergunta e no manual."""
        tokens = [token for token in search_tokens(text) if token not in STOPWORDS]
        return self._stemmer.stemWords(tokens)

    def _score(self, terms: set[str], counts: Counter[str]) -> float:
        length_factor = 1 - B + B * counts.total() / self._average_length
        score = 0.0
        for term in terms:
            frequency = counts[term]
            if frequency:
                found_in = self._document_frequency[term]
                rarity = math.log(1 + (len(self._passages) - found_in + 0.5) / (found_in + 0.5))
                score += rarity * frequency * (K1 + 1) / (frequency + K1 * length_factor)
        return score

    def _with_conflicts(self, hits: Sequence[str]) -> PolicySearchResult:
        """Completa cada grupo conflitante, sem passar de ``MAX_PASSAGES`` trechos."""
        selected: list[str] = []
        conflicts = []
        for hit in hits:
            if hit in selected:
                continue
            group = next((g for g in CONFLICT_GROUPS if hit in g.section_ids), None)
            section_ids = group.section_ids if group else (hit,)
            # Um grupo entra inteiro ou não entra.
            if len(selected) + len(section_ids) > MAX_PASSAGES:
                continue
            selected.extend(section_ids)
            if group:
                conflicts.append(group)
        return PolicySearchResult(tuple(self._passages[i] for i in selected), tuple(conflicts))
