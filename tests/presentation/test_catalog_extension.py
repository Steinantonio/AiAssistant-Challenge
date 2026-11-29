"""SPEC-002: acrescentar categoria, produto e promoção só mudando ``data/curated``."""

import shutil

import pytest

from emporio_assistant.application.answer_message import Conversation
from emporio_assistant.application.ports import DataUnavailable
from emporio_assistant.infrastructure.curation import load_dataset
from emporio_assistant.presentation.composition import build_assistant
from tests.application.builders import calls, say
from tests.fakes import FakeLLM
from tests.presentation.test_composition import SETTINGS

CATEGORY = "10,Gaitas,Gaitas diatônicas e cromáticas\n"
PRODUCT = '301,150.00,Gaita Hering Sopro Livre,10,Gaita diatônica em Dó,4,active,"{}",2025-09-10\n'
PROMOTION = "301,301,10,Semana da Gaita,1\n"


@pytest.fixture
def project(root, tmp_path):
    """Cópia dos dados e do contrato: os testes nunca alteram o repositório."""
    shutil.copytree(root / "data", tmp_path / "data")
    shutil.copytree(root / "docs" / "contracts", tmp_path / "docs" / "contracts")
    return tmp_path


def add(project, name, line):
    path = project / "data" / "curated" / name
    path.write_text(path.read_text(encoding="utf-8") + line, encoding="utf-8", newline="\n")


def search(project, arguments):
    llm = FakeLLM(calls(("search_products", arguments)), say("ok"))
    build_assistant(SETTINGS, project, llm=llm).answer(Conversation(), "pergunta")
    return llm.requests[1][0][-1].content


def test_added_category_is_searchable_without_code_change(project):
    add(project, "categories_added.csv", CATEGORY)
    add(project, "products_added.csv", PRODUCT)
    found = search(project, {"category": "Gaitas"})
    assert '"product_id": 301' in found and '"availability": "available"' in found
    assert "invalid_arguments" in search(project, {"category": "Acordeões"})


def test_added_category_and_promotion(project):
    add(project, "categories_added.csv", CATEGORY)
    add(project, "products_added.csv", PRODUCT)
    add(project, "promotions_added.csv", PROMOTION)
    assert '"promotional_price_brl": 135.0' in search(project, {"query": "gaita"})


def test_header_only_files_add_nothing(project):
    assert len(load_dataset(project / "data").catalog.categories()) == 9


@pytest.mark.parametrize(
    ("name", "line", "column"),
    [
        ("categories_added.csv", "1,Outra,descrição\n", "category_id"),
        ("categories_added.csv", "10,violões,descrição\n", "name"),
        ("categories_added.csv", "dez,Gaitas,descrição\n", "category_id"),
        ("promotions_added.csv", "1,95,10,Repetida,1\n", "promotion_id"),
        ("promotions_added.csv", "301,999,10,Sem produto,1\n", "product_id"),
    ],
)
def test_broken_added_files_block_loading(project, name, line, column):
    add(project, name, line)
    with pytest.raises(DataUnavailable) as raised:
        load_dataset(project / "data")
    assert name in str(raised.value) and column in str(raised.value)


@pytest.mark.parametrize("name", ["categories_added.csv", "promotions_added.csv"])
def test_added_file_without_a_column_blocks_loading(project, name):
    (project / "data" / "curated" / name).write_text("coluna_errada\n", encoding="utf-8")
    with pytest.raises(DataUnavailable, match=name):
        load_dataset(project / "data")
