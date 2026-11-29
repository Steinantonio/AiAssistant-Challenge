"""Lê o catálogo de tools do contrato, que é a única fonte dos schemas."""

import json
from pathlib import Path

from ..application.context import ToolSchema
from ..application.ports import DataUnavailable


def load_tool_schemas(path: Path) -> tuple[ToolSchema, ...]:
    try:
        catalog = json.loads(path.read_text(encoding="utf-8"))
        return tuple(
            ToolSchema(tool["name"], tool["description"], tool["input_schema"], tool["output_schema"])
            for tool in catalog["tools"]
        )
    except (OSError, KeyError, ValueError) as error:
        raise DataUnavailable("contrato de tools indisponível") from error
