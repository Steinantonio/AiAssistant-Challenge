import re
from datetime import time

import pytest

from emporio_assistant.application.ports import DataUnavailable
from emporio_assistant.domain.store_hours import OPENING_HOURS
from emporio_assistant.infrastructure import policy_pdf
from emporio_assistant.infrastructure.policy_index import load_policy_index
from emporio_assistant.infrastructure.policy_pdf import (
    PDF_NAME,
    SECTION_ORDER,
    read_policy_document,
    split_sections,
)


@pytest.fixture(scope="module")
def index(data_dir):
    return load_policy_index(data_dir)


@pytest.fixture(scope="module")
def sections(data_dir):
    document = read_policy_document(data_dir / PDF_NAME)
    return {section.section_id: section for section in document.sections}


def section_ids(result):
    return [passage.section_id for passage in result.passages]


def test_manual_is_split_into_the_expected_sections(sections):
    assert tuple(sections) == ("capa", *SECTION_ORDER)
    for section in sections.values():
        assert 0 < len(section.text) <= 4000
        assert "Manual de Políticas e Procedimentos" not in section.text
        assert not re.search(r"Página \d", section.text)
    pages = {section_id: sections[section_id].page for section_id in ("capa", "1", "5.2", "7.2", "10")}
    assert pages == {"capa": 1, "1": 2, "5.2": 4, "7.2": 6, "10": 8}


def test_numbered_list_does_not_become_headings(sections):
    flow = sections["7.2"].text

    assert "1. Saudação" in flow
    assert "5. Fechamento" in flow


def test_missing_section_is_an_error():
    with pytest.raises(DataUnavailable, match="Seção 1.1 não encontrada"):
        split_sections(["Capa", "1. Sobre a loja"])


def test_policy_index_reused_and_inflections(data_dir, monkeypatch):
    reads = []
    real_reader = policy_pdf.PdfReader

    def counting_reader(path):
        reads.append(path)
        return real_reader(path)

    monkeypatch.setattr(policy_pdf, "PdfReader", counting_reader)
    index = load_policy_index(data_dir)

    for query, expected in [
        ("devolver", "4.1"),
        ("devoluções", "4.1"),
        ("DEVOLUCAO", "4.1"),
        ("parcelar", "3.1"),
        ("parcelas", "3.1"),
        ("parcelamento", "3.1"),
        ("horarios", "2"),
        ("garantias", "8.1"),
    ]:
        assert expected in section_ids(index.search(query, 3)), query
    assert len(reads) == 1


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("devolver", "4.1"),
        ("parcelar", "3.1"),
        ("horário", "2"),
        ("qual o horário de vocês?", "2"),
        ("endereço", "1.2"),
        ("onde fica a loja?", "1.2"),
        ("WhatsApp", "7"),
        ("frete", "5.1"),
        ("arrependimento", "4.1"),
        ("reclamação", "7.3"),
        ("quero reclamar", "7.3"),
        ("privacidade", "9"),
        ("como rastrear a encomenda", "5.3"),
    ],
)
def test_common_questions_retrieve_the_obvious_section(index, query, expected):
    assert expected in section_ids(index.search(query, 3))


def test_warranty_retrieves_section_8(index):
    found = section_ids(index.search("garantia", 3))

    assert {"8.1", "8.2"} <= set(found)


def test_return_policy_retrieval_cites_section_4_1(index):
    result = index.search("Posso devolver um produto que comprei online?", 3)

    passage = next(p for p in result.passages if p.section_id == "4.1")
    assert passage.title == "Direito de Arrependimento (Compras Online)"
    assert (passage.page, passage.source_version) == (4, "2.1")
    assert "7 (sete) dias corridos" in passage.text


@pytest.mark.parametrize(
    ("query", "conflict_id", "expected"),
    [
        ("parcelar", "installments", ("3", "3.1")),
        ("troca por defeito", "defect_warranty", ("4.2", "8.1")),
        ("garantia legal", "defect_warranty", ("4.2", "8.1")),
        ("telefone da empresa", "phone", ("capa", "1.2", "7")),
    ],
)
def test_conflict_group_returns_all_sections(index, query, conflict_id, expected):
    result = index.search(query, 1)

    assert section_ids(result) == list(expected)
    assert [(c.conflict_id, c.section_ids) for c in result.conflicts] == [(conflict_id, expected)]
    # Os valores citados na nota vêm dos próprios trechos.
    manual_text = " ".join(passage.text for passage in result.passages)
    for value in re.findall(r"R\$ [\d.]+,\d\d|\(67\) \d{4}-\d{4}", result.conflicts[0].note):
        assert value in manual_text


def test_never_returns_more_than_eight_passages(index):
    result = index.search("parcelar defeito garantia telefone frete horário privacidade devolver", 50)

    assert len(result.passages) == len(set(section_ids(result))) <= 8
    for conflict in result.conflicts:
        assert set(conflict.section_ids) <= set(section_ids(result))


def test_max_results_limits_sections_without_conflict(index):
    result = index.search("privacidade", 1)

    assert section_ids(result) == ["9"]
    assert result.conflicts == ()


@pytest.mark.parametrize("query", ["", "xyzzy", "de a o que"])
def test_query_without_match_returns_nothing(index, query):
    result = index.search(query, 3)

    assert (result.passages, result.conflicts) == ((), ())


def test_email_typo_is_corrected(index, sections):
    result = index.search("e-mail da empresa", 8)
    passage = next(p for p in result.passages if p.section_id == "1.2")

    assert "contato@empóriodamusica.com.br" in sections["1.2"].text  # Bronze (Q16)
    assert "contato@emporiodamusica.com.br" in passage.text
    assert "empóriodamusica" not in passage.text


def test_policy_gaps_are_kept_as_written(sections):
    freight = sections["5.1"].text  # Q17: R$ 500,00 exatos não são cobertos
    preference = sections["4.3"].text  # Q18: sem marco inicial para os 7 dias

    assert "acima de R$ 500,00" in freight and "abaixo de R$ 500,00" in freight
    assert "em até 7 dias, mediante" in preference


def test_store_hours_match_the_manual(sections):
    text = sections["2"].text

    def window(label):
        hours = re.search(rf"{label} (\d\d:\d\d) às (\d\d:\d\d)", text).groups()
        return tuple(time.fromisoformat(hour) for hour in hours)

    weekdays = {weekday: window("Segunda a Sexta-feira") for weekday in range(5)}
    assert {**weekdays, 5: window("Sábado")} == OPENING_HOURS
    assert "Domingo e Feriados Fechado" in text


@pytest.mark.parametrize("name", [PDF_NAME, "curated/corrections.csv"])
def test_missing_source_makes_policy_unavailable(data_copy, name):
    (data_copy / name).unlink()

    with pytest.raises(DataUnavailable):
        load_policy_index(data_copy)


def test_corrupted_pdf_makes_policy_unavailable(data_copy):
    (data_copy / PDF_NAME).write_bytes(b"isto nao e um PDF")

    with pytest.raises(DataUnavailable, match="Não foi possível ler o manual"):
        load_policy_index(data_copy)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("contato@empóriodamusica.com.br", "outro@exemplo.com"),
        ("policy,1.2,text", "policy,99,text"),
        ("policy,1.2,text", "policy,1.2,title"),
    ],
)
def test_policy_correction_mismatch_blocks_loading(data_copy, edit, old, new):
    edit("curated/corrections.csv", old, new)

    with pytest.raises(DataUnavailable, match="valor original não confere"):
        load_policy_index(data_copy)


def test_return_policy_includes_refund_and_freight_conditions(data_dir):
    result = load_policy_index(data_dir).search("devolver compra online", 3)
    section = next(p.text for p in result.passages if p.section_id == "4.1")
    flat = " ".join(section.split())
    assert "10 dias úteis" in flat and "mesma forma de pagamento" in flat
    assert "frete de devolução é por conta da loja" in flat
