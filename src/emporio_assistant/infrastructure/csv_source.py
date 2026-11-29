"""Leitura dos CSVs, guardando a origem de cada linha e convertendo os tipos."""

import csv
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from pathlib import Path

from ..application.ports import DataUnavailable


@dataclass(frozen=True)
class Row:
    """Uma linha de CSV. As mensagens de erro citam arquivo e linha, nunca o valor lido."""

    source: str
    line: int
    values: Mapping[str, str]

    def error(self, column: str, problem: str) -> DataUnavailable:
        return DataUnavailable(f"{self.source}, linha {self.line}, coluna {column}: {problem}.")

    def replace(self, column: str, value: str) -> "Row":
        return Row(self.source, self.line, {**self.values, column: value})

    def optional_text(self, column: str) -> str | None:
        return self.values[column] or None

    def text(self, column: str) -> str:
        if not self.values[column]:
            raise self.error(column, "valor obrigatório vazio")
        return self.values[column]

    def integer(self, column: str, minimum: int = 0) -> int:
        try:
            number = int(self.text(column))
        except ValueError:
            raise self.error(column, "número inteiro inválido") from None
        if number < minimum:
            raise self.error(column, f"número menor que {minimum}")
        return number

    def decimal(self, column: str) -> Decimal:
        """Número não negativo, sem passar por ``float``."""
        try:
            number = Decimal(self.text(column))
        except InvalidOperation:
            raise self.error(column, "número decimal inválido") from None
        if not number.is_finite() or number < 0:
            raise self.error(column, "número decimal inválido")
        return number

    def calendar_date(self, column: str) -> date:
        try:
            return date.fromisoformat(self.text(column))
        except ValueError:
            raise self.error(column, "data inválida (use AAAA-MM-DD)") from None

    def optional_date(self, column: str) -> date | None:
        return self.calendar_date(column) if self.values[column] else None

    def choice[EnumValue: StrEnum](self, column: str, options: type[EnumValue]) -> EnumValue:
        try:
            return options(self.text(column))
        except ValueError:
            raise self.error(column, "opção desconhecida") from None

    def flag(self, column: str) -> bool:
        if self.values[column] not in ("0", "1"):
            raise self.error(column, "use 0 ou 1")
        return self.values[column] == "1"

    def string_map(self, column: str) -> dict[str, str]:
        """Objeto JSON cujos valores são todos textos."""
        try:
            data = json.loads(self.text(column))
        except json.JSONDecodeError:
            raise self.error(column, "JSON inválido") from None
        if not isinstance(data, dict) or not all(isinstance(value, str) for value in data.values()):
            raise self.error(column, "esperado um objeto JSON com valores em texto")
        return data


def read_csv(path: Path, columns: Sequence[str]) -> list[Row]:
    """Lê só as colunas pedidas: as demais (como dados pessoais) são descartadas aqui."""
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            header = reader.fieldnames or []
            missing = [column for column in columns if column not in header]
            if missing:
                raise DataUnavailable(f"{path.name}: coluna ausente: {', '.join(missing)}.")
            rows = []
            for record in reader:
                # O DictReader usa None para colunas sobrando (chave) ou faltando (valor).
                if None in record or None in record.values():
                    raise DataUnavailable(f"{path.name}, linha {reader.line_num}: número de colunas errado.")
                values = {column: record[column].strip() for column in columns}
                rows.append(Row(path.name, reader.line_num, values))
            return rows
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise DataUnavailable(f"Não foi possível ler o arquivo {path.name}.") from error
