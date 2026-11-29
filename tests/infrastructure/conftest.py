import shutil
from collections.abc import Callable
from pathlib import Path

import pytest


@pytest.fixture
def data_copy(data_dir: Path, tmp_path: Path) -> Path:
    """Cópia descartável de ``data/``: os testes quebram a cópia, nunca os originais."""
    return Path(shutil.copytree(data_dir, tmp_path / "data"))


@pytest.fixture
def edit(data_copy: Path) -> Callable[[str, str, str], None]:
    """Troca um trecho de um arquivo da cópia e falha se o trecho não existir."""

    def replace_once(name: str, old: str, new: str) -> None:
        path = data_copy / name
        # Em bytes para preservar as quebras de linha do arquivo.
        content = path.read_bytes().decode("utf-8")
        assert old in content, f"{old!r} não está em {name}"
        path.write_bytes(content.replace(old, new, 1).encode("utf-8"))

    return replace_once
