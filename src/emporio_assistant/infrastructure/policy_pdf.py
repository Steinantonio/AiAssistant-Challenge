"""Extração do manual de políticas em PDF, dividido por seção."""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

from ..application.ports import DataUnavailable

PDF_NAME = "políticas_da_loja.pdf"
RUNNING_HEADER = "Empório da Música Manual de Políticas e Procedimentos"
COVER_ID = "capa"
# Títulos só são aceitos nesta ordem: assim a lista "1. ... 5." da §7.2 não vira seção.
SECTION_ORDER = (
    "1", "1.1", "1.2",
    "2",
    "3", "3.1",
    "4", "4.1", "4.2", "4.3", "4.4",
    "5", "5.1", "5.2", "5.3",
    "6", "6.1", "6.2",
    "7", "7.1", "7.2", "7.3",
    "8", "8.1", "8.2", "8.3",
    "9",
    "10",
)  # fmt: skip


@dataclass(frozen=True)
class PolicySection:
    section_id: str
    title: str
    page: int  # página em que a seção começa
    text: str


@dataclass(frozen=True)
class PolicyDocument:
    version: str
    sections: tuple[PolicySection, ...]


def read_policy_document(path: Path) -> PolicyDocument:
    try:
        pages = [page.extract_text(extraction_mode="layout") for page in PdfReader(path).pages]
    except Exception as error:  # o pypdf levanta vários tipos para arquivo ausente ou corrompido
        raise DataUnavailable(f"Não foi possível ler o manual {path.name}.") from error
    sections = split_sections(pages)
    version = re.search(r"Versão (\d+(?:\.\d+)*)", sections[0].text)
    if version is None:
        raise DataUnavailable("Versão do manual não encontrada na capa.")
    return PolicyDocument(version.group(1), sections)


def split_sections(pages: Sequence[str]) -> tuple[PolicySection, ...]:
    """Recebe o texto de cada página. A primeira seção é a capa."""
    sections = []
    section_id, title, start_page, lines = COVER_ID, "Capa", 1, []
    expected = list(SECTION_ORDER)
    for page_number, page_text in enumerate(pages, start=1):
        for line in _clean_lines(page_text):
            heading = _match_heading(line, expected[0]) if expected else None
            if heading is not None:
                sections.append(PolicySection(section_id, title, start_page, "\n".join(lines)))
                section_id, title, start_page, lines = expected.pop(0), heading, page_number, []
            lines.append(line)
    if expected:
        raise DataUnavailable(f"Seção {expected[0]} não encontrada no manual.")
    sections.append(PolicySection(section_id, title, start_page, "\n".join(lines)))
    return tuple(sections)


def _clean_lines(page_text: str) -> list[str]:
    """Remove linhas vazias, o cabeçalho repetido, o rodapé e os espaços do layout."""
    lines = (" ".join(line.split()) for line in page_text.splitlines())
    return [
        line for line in lines if line and line != RUNNING_HEADER and not re.fullmatch(r"Página \d+", line)
    ]


def _match_heading(line: str, section_id: str) -> str | None:
    """Devolve o título quando a linha é o cabeçalho da seção esperada."""
    # Seções principais têm ponto ("4. Título"); subseções não ("4.1 Título").
    dot = "" if "." in section_id else "."
    match = re.fullmatch(rf"{re.escape(section_id + dot)} (\D.*)", line)
    return match.group(1) if match else None
